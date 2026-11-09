"""Replay the pinned native V5 carrier with only prior-confirmed T+2 funding."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from inspect import getsource
from math import isclose, nextafter
from pathlib import Path
from unittest.mock import patch
import csv
import gzip
import json

from CODE.job5.audit_2018_v5_funding import buying_power, money, post_due
from CODE.job5.native_v5_fidelity import ARCHIVE, wallet_quantities
from CODE.job5.overall_baseline import event_rows
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, OUTPUT, REFERENCE, digest, read, verify_bindings
from CODE.job5.replay_v5_preopen_35bps import TERMS, calendars, write
from CODE.research import job4_rotation_replay as engine
from CODE.research.job4_rotation_execution import rebalance_wallet
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_feasible_band import FeasibleBandChain

TASK = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-ONLY-20261110")
LOCAL = Path("DATA/local/job5-native-v5-t2-only")
START = D(1000000)
ZERO = D(0)
FEE = D(".0035")


class Funding:
    def __init__(self, initial=START):
        self.bank = initial
        self.pending = {}
        self.orders = []
        self.postings = []
        self.rounding = ZERO

    def post(self, day, phase, dates):
        for date in sorted(dates):
            receivable, payable = self.pending[date]
            before = self.bank
            self.bank = post_due(self.pending, self.bank, date)
            self.postings.append(dict(date=day, phase=phase, due=date,
                                      receivable=str(receivable), payable=str(payable),
                                      bank_before=str(before), bank_after=str(self.bank)))

    def open(self, day, due):
        self.post(day, "BEFORE_OPEN", [date for date in self.pending if date < day])
        self.day, self.due = day, due
        self.preopen_bank = self.bank
        self.opening_pending = self.pending.copy()
        self.power = self.remaining = buying_power(self.bank, self.pending, due) if due else ZERO
        self.first_order = len(self.orders)
        return self.power

    def clip(self, code, planned, rate, price, *, tolerance=0.):
        if money(rate) != FEE or not self.due:
            raise ValueError("UNBOUND_NATIVE_FEE_OR_TRADE_DUE")
        before = self.remaining
        amount = planned
        if money(amount) + money(amount * rate) > before:
            amount = float(before / (1 + FEE))
            while money(amount) + money(amount * rate) > before:
                amount = nextafter(amount, 0.)
            if amount <= tolerance:
                amount = 0.
        reserved = money(amount) + money(amount * rate)
        self.remaining -= reserved
        self.orders.append(dict(date=self.day, due=self.due, code=code, price=price,
                                planned_qty=planned / price, filled_qty=amount / price,
                                planned_gross=planned, filled_gross=amount, fee=amount*rate,
                                reserved=str(reserved), before=str(before), after=str(self.remaining),
                                status="FILLED" if amount == planned else "CAPPED" if amount else "SKIPPED"))
        return amount

    def close(self, day, actions, native_cash, tolerance=D(".00001")):
        credit, debit = ZERO, ZERO
        reserved = self.power - self.remaining
        for row in actions:
            gross, fee = money(row["notional"]), money(row["fees"])
            if abs(fee - gross * FEE) > D(".0000001"):
                raise AssertionError(f"{day} trade fee")
            if row.get("direction") == "BUY":
                debit += gross + fee
            else:
                credit += gross - fee
        if debit != reserved or reserved > self.power:
            raise AssertionError(f"{day} buy reservations")
        if credit or debit:
            prior_credit, prior_debit = self.pending.get(self.due, (ZERO, ZERO))
            self.pending[self.due] = (prior_credit + credit, prior_debit + debit)
        self.post(day, "CLOSE", [date for date in self.pending if date <= day])
        receivable = sum((credit for credit, _ in self.pending.values()), ZERO)
        payable = sum((debit for _, debit in self.pending.values()), ZERO)
        economic = self.bank + receivable - payable
        rounding_delta = money(native_cash) - economic - self.rounding
        if abs(rounding_delta) > tolerance:
            raise AssertionError(f"{day} native cash delta {rounding_delta} exceeds native rounding bound")
        self.rounding += rounding_delta
        return dict(date=day, due=self.due, bank_preopen=str(self.preopen_bank),
                    confirmed_power=str(self.power), reserved=str(reserved), bank_close=str(self.bank),
                    sell_credit=str(credit), buy_debit=str(debit), receivable=str(receivable), payable=str(payable),
                    rounding_delta=str(rounding_delta), rounding_total=str(self.rounding),
                    economic_cash=str(economic+self.rounding),
                    preopen_pending=self.opening_pending, closing_pending=self.pending.copy())


def funded_rebalance(funding):
    """Bind a local copy of the native function with one insertion in the buy branch."""
    source = getsource(rebalance_wallet)
    anchor = "        else:\n            if notional+fee>out['cash']+tolerance:"
    if source.count(anchor) != 1:
        raise ValueError("NATIVE_BUY_SEAM_DRIFT")
    insertion = """        else:
            if _funding is not None:
                amount = _funding.clip(code, notional, rate, price, tolerance=tolerance)
                if not amount:
                    continue
                if amount != notional:
                    notional = delta[i] = amount
                    final[i] = current[i] + amount
                    fee = notional * rate
            if notional+fee>out['cash']+tolerance:"""
    scope = rebalance_wallet.__globals__.copy()
    scope["_funding"] = funding
    exec(compile(source.replace(anchor, insertion), "<pinned-native-v5-buy-seam>", "exec"), scope)
    return scope["rebalance_wallet"]


def load_events(repo, registration):
    known = defaultdict(dict)
    for name in registration["event_inputs"]:
        path = repo / name
        if path.suffix == ".csv":
            with path.open(encoding="utf8", newline="") as stream:
                rows = [(r["event_date"], r["code"], r) for r in csv.DictReader(stream)]
        else:
            rows = event_rows(read(path), True)
        for day, code, row in rows:
            known[day][code] = dict(source=name, row=row)
    admitted_cash = {(r["ex_date"],r["symbol"]) for r in read(repo / TERMS)}
    return known, admitted_cash


def rights_gap(day, previous, treatment, reference, events, admitted):
    """Stop a materially changed event exposure with no admitted cash or native treatment."""
    for code, event in sorted(events.get(day, {}).items()):
        changed = treatment.get(code, 0.) - reference.get(code, 0.)
        if abs(changed) <= 1e-8 or (day, code) in admitted:
            continue
        row = event["row"]
        before = money(row.get("pre_event_close", row.get("cum_close")).strip())
        after = money(row.get("reference_price", row.get("reference")).strip())
        impact = abs(money(changed) * (before - after))
        if impact >= D(".01"):
            return dict(date=day, signal=previous, reason="CHANGED_HELD_RIGHTS_NOT_ADMITTED", code=code,
                        native_position=reference.get(code, 0.), treatment_position=treatment.get(code, 0.),
                        reference_price_gap_exposure=str(impact), evidence=event,
                        reopen="Admit event type and authoritative entitlement, fractional treatment and payment or delivery clock for changed holdings. Keep native cash and price convention unchanged.")


def metrics(daily):
    initial = peak = 1000000.
    mdd = 0.
    annual = {}
    year_open = initial
    for row in daily:
        nav = row["nav"]
        peak = max(peak, nav)
        mdd = min(mdd, nav/peak-1)
        year = row["date"][:4]
        if year not in annual and annual:
            year_open = next(reversed(annual.values()))["end_nav"]
        annual[year] = dict(end_nav=nav, return_=nav/year_open-1, through=row["date"])
    return dict(days=len(daily), through=daily[-1]["date"], nav=nav, multiple=nav/initial,
                mdd=mdd, fees=sum(r["fees"] for r in daily), annual=annual,
                nine_year_cagr=(nav/initial)**(1/9)-1 if len(daily)==2194 else None)


def frame_fingerprint(frame):
    from hashlib import sha256
    from pandas.util import hash_pandas_object

    return sha256(hash_pandas_object(frame, index=True).to_numpy(dtype="<u8").tobytes()).hexdigest()


def run(repo, out, *, review=None, checkpoint=None, resume=None):
    reg_path = repo / TASK / "EVIDENCE/source-pins.json"
    reg = read(reg_path)
    for name, pin in reg["additional_sha256"].items():
        if digest(repo / name, normalize=pin["normalize_lf"]) != pin["sha256"]:
            raise ValueError(f"preregistered source differs: {name}")
    archive_path = repo / OUTPUT / "legacy-replay.json"
    if digest(archive_path) != ARCHIVE:
        raise ValueError("original archive drift")
    archive = read(archive_path)
    definition = read(repo / DEFINITION)
    case, = [r for r in definition["protocol"]["cases"] if r["cell"]["identity"] == IDENTITY and r["cost_bps"] == 10]
    binding = read(repo / engine.BINDING_PATH)
    refs = [dict(x, hash_mode="RAW_BYTES") for x in binding["book_partitions"]]
    pins = verify_bindings(repo, definition["input_references"] + binding["source_bindings"] + refs)
    pins.update({p.as_posix():digest(repo/p, normalize=True) for p in (DEFINITION, REFERENCE)})
    if pins != archive["source_sha256"] or pins != reg["legacy_source_sha256"]:
        raise ValueError("original binding set differs")
    dates, settle = calendars(repo)
    if [r["date"] for r in archive["daily"]] != dates or len(archive["actions"]) != 22256:
        raise ValueError("reference sessions or actions differ")
    session_dates = set(dates)
    due_by_day = {day:settle[i+2] for i,day in enumerate(settle[:-2]) if day in session_dates}
    events, admitted = load_events(repo, reg)
    records, admissions, books, frames = engine.verified_sources(repo)
    chain = FeasibleBandChain(case["cell"], causal_exit_records(records), admissions, books,
                              cost_bps=35., excluded_codes=case.get("excluded_codes", ()))
    funding = Funding()
    snapshots, positions = [], []
    reference_actions = defaultdict(list)
    for row in archive["actions"]:
        reference_actions[row["execution_date"]].append(row)
    first_binding = first_later = gap = previous = None
    if resume is not None:
        chain.__dict__.update(resume["chain"])
        funding.__dict__.update(resume["funding"])
        snapshots, positions = resume["snapshots"], resume["positions"]
        first_binding, first_later = resume["first_binding"], resume["first_later"]
    resume_days = len(snapshots)
    with patch.object(engine, "rebalance_wallet", funded_rebalance(funding)):
        for idx, frame in enumerate(frames()):
            day = frame.date.iloc[0].date().isoformat()
            if dates[idx] != day:
                raise ValueError("native frame calendar mismatch")
            if idx < resume_days:
                if idx == resume_days - 1:
                    if day != resume["through"] or frame_fingerprint(frame) != resume["frame_sha256"]:
                        raise ValueError("checkpoint prior frame drift")
                    previous = frame
                continue
            offset = len(chain.actions)
            due = due_by_day.get(day)
            if previous is None:
                chain.start(frame)
            else:
                prior_day = dates[idx-1]
                gap = rights_gap(day, prior_day, positions[-1]["positions"], archive["positions_by_date"][idx-1]["positions"], events, admitted)
                if review is not None:
                    day_admitted = set(admitted)
                    while gap is not None and review(gap, chain, funding, snapshots, positions):
                        day_admitted.add((day, gap["code"]))
                        gap = rights_gap(day, prior_day, positions[-1]["positions"],
                                         archive["positions_by_date"][idx-1]["positions"], events, day_admitted)
                if gap:
                    break
            if not due:
                gap = dict(date=day, signal=dates[idx-1], reason="UNBOUND_T2_SETTLEMENT_DATE")
                break
            funding.open(day, due)
            if previous is not None:
                chain.step(previous, frame)
            daily = chain.daily[-1]
            trades = chain.actions[offset:]
            mark = wallet_quantities(chain.wallet)
            position = dict(date=day, positions=mark)
            audit = funding.close(day, trades, daily["cash"], money(max(1e-5, daily["nav"]*1e-9)))
            stock_value = sum(mark[code]*chain.marks[code] for code in mark)
            if not isclose(stock_value, daily["stocks"], abs_tol=1e-6) or not isclose(
                float(audit["economic_cash"])+stock_value, daily["nav"], abs_tol=1e-6):
                raise AssertionError(f"{day} positions or NAV")
            audit.update(nav=daily["nav"], stocks=stock_value, G_cap=daily["G_cap"],
                         open_stock_fraction=daily.get("open_stock_fraction"),
                         reference_G_cap=archive["daily"][idx]["G_cap"],
                         reference_open_stock_fraction=archive["daily"][idx].get("open_stock_fraction"))
            snapshots.append(audit)
            positions.append(position)
            clipped = [r for r in funding.orders[funding.first_order:] if r["status"] != "FILLED"]
            if first_binding is None and not clipped:
                if daily != archive["daily"][idx] or position != archive["positions_by_date"][idx] or trades != reference_actions[day]:
                    raise AssertionError(f"pre-treatment native parity failed on {day}")
            elif first_binding is None:
                first_binding = dict(date=day, confirmed_power=audit["confirmed_power"], orders=clipped,
                                     reference=reference_actions[day], actual=trades, matched_prior_sessions=idx)
                print("First binding buy:", day, clipped[0]["code"], flush=True)
            elif first_later is None and trades != reference_actions[day]:
                first_later = dict(date=day, reference=reference_actions[day], actual=trades)
            previous = frame
            if (idx+1)%150 == 0:
                print(f"Reconciled {idx+1} native sessions through {day}", flush=True)
    n = len(snapshots)
    if len(chain.daily) != n or (gap is None and n != len(dates)):
        raise AssertionError("incomplete or unbalanced output")
    summary = dict(label="MODEL_INTERNAL_T2_ONLY", reference_full=metrics(archive["daily"]),
                   reference_matched=metrics(archive["daily"][:n]), treatment=metrics(chain.daily),
                   first_binding=first_binding, first_later_order_difference=first_later, boundary=gap,
                   excluded_sessions=len(dates)-n, buy_status=Counter(r["status"] for r in funding.orders),
                   terminal_pending=funding.pending, source_pins_sha256=digest(reg_path),
                   native_fee_rate=str(FEE), uses_2026_outcomes=False)
    result = dict(summary=summary, daily=snapshots, native_daily=chain.daily, positions=positions,
                  orders=funding.orders, actions=chain.actions, settlement_postings=funding.postings,
                  year_boundary_carries=chain.carries)
    if checkpoint is not None:
        state = {k:v for k,v in vars(chain).items() if k not in {"records", "events", "book_bindings"}}
        checkpoint(dict(chain=state, funding=vars(funding), snapshots=snapshots, positions=positions,
                        first_binding=first_binding, first_later=first_later, through=snapshots[-1]["date"],
                        frame_sha256=frame_fingerprint(previous)), result)
    write(out / "reconciled.json", result)
    write(out / "summary.json", summary)
    (out / "reconciled.json.gz").write_bytes(gzip.compress((out / "reconciled.json").read_bytes(), mtime=0))
    print("Saved matched window through", summary["treatment"]["through"], "boundary", gap, flush=True)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=LOCAL)
    repo = Path.cwd()
    out = p.parse_args().out.resolve()
    if not out.is_relative_to((repo / LOCAL).resolve()):
        raise ValueError("use the isolated task output")
    out.mkdir(parents=True, exist_ok=True)
    with localcontext() as context:
        context.prec = 60
        run(repo, out)


if __name__ == "__main__":
    main()
