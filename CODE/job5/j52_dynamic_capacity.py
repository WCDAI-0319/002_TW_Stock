"""Paired model-internal J5.2 fill-capacity stress with unchanged preopen decisions."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace
import pickle

import pandas as pd

from CODE.job5.bounded_checkpoint import PAIR_END
from CODE.job5.bounded_market import precision_quotes
from CODE.job5.causal_industry_extension import close_input
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.j51_factorial import OPEN, QUOTES, ROOT, VERSIONS, append_day, audit_summary, canonical, compare_day, pack, session
from CODE.job5.j51_robustness import EX, TASK as RIGHTS, apply_revision, install_event
from CODE.job5.j52_contributor_stress import ARMS, FUNDING, archived, archive_index, truncate
from CODE.job5.j52_opportunity_pool import OpportunityBook, fill_rows, order_rows
from CODE.job5.replay_v5_preopen_35bps import frames, read, write
from CODE.job5.v5_preopen_execution import CAPACITY, LOT, fill_ticket, limit_at_close

END = "2025-12-31"
STRESS = D(".005")
LOCAL = ROOT / "DATA/local/job5-dynamic-capacity"
CONTEXT = ROOT / "DATA/local/job5-j52-contributor/context.pkl"
CONTEXT_SHA = "6860575e950ddf77672502c0975f18e1647286ccd5bb2efc5c1c521b02aa3a65"
TASK = ROOT / "RESULTS/JOB5-J52-DYNAMIC-CAPACITY-STRESS-20261109"
REG = TASK / "EVIDENCE/preregistered-capacity.json"


class CapacityBook(OpportunityBook):
    def adjust_ordinary_targets(self, result, frame, signal, day, projected, cap):
        if self.variant == "00":
            return result
        return super().adjust_ordinary_targets(result, frame, signal, day, projected, cap)

    def execute(self, ready, quotes, events):
        return super().execute(ready, quotes, events, simulated_fill_capacity=STRESS)


def check_fills(rows, quotes):
    """Check recorded ticket order, total shared capacity and eligible fill counts."""
    used = Counter()
    outcomes = Counter()
    for row in rows:
        outcomes[row["status"] + "/" + row["reason"]] += 1
        code, count = row["symbol"], row["filled"]
        if row["reason"] in {"FILLED", "VOLUME_CAP"}:
            quote = quotes[code]
            remaining = max(0, int(D(str(quote["volume"])) * STRESS) - used[code])
            if row["lot"] == "ROUND":
                remaining = remaining // LOT * LOT
            check(count == min(row["shares"], remaining), f"stress shared capacity: {row['date']}/{code}")
            check(row["reason"] == ("FILLED" if count == row["shares"] else "VOLUME_CAP"), "capacity reason")
        else:
            check(count == 0, "non-fill gate yielded a fill")
        if count:
            check(row["lot"] != "ROUND" or count % LOT == 0, "noninteger round lot")
            used[code] += count
            check(used[code] <= int(D(str(quotes[code]["volume"])) * STRESS), "aggregate execution-day cap")
    return outcomes


def first_binding(old, new, quotes):
    check(order_rows(old) == order_rows(new), "initial capacity intervention changed preopen orders")
    used = Counter()
    for previous, current in zip(old, new, strict=True):
        code = current["symbol"]
        if previous["filled"] != current["filled"]:
            ticket = SimpleNamespace(lot=current["lot"], side=current["side"], shares=current["shares"],
                                     limit=D(str(current["limit"])))
            quote = quotes[code]
            mark = current["prior_close"]
            upper, lower = limit_at_close(mark, "BUY"), limit_at_close(mark, "SELL")
            default = fill_ticket(ticket, quote, used[code], upper, lower)
            explicit = fill_ticket(ticket, quote, used[code], upper, lower, capacity=CAPACITY)
            stress = fill_ticket(ticket, quote, used[code], upper, lower, capacity=STRESS)
            check(default == explicit and default[0] == previous["filled"] and stress[0] == current["filled"],
                  "first binding default and stress fill parity")
            check(stress[0] < default[0], "first changed fill is not a capacity reduction")
            return dict(symbol=code, venue_lot=ticket.lot, side=ticket.side, requested=ticket.shares,
                        execution_session_volume=str(quote["volume"]), consumed_prior=used[code],
                        default=default, stress=stress, archived=previous, stressed=current)
        used[code] += current["filled"]
    raise AssertionError("no binding ticket in differing fills")


def state_changes(old, new):
    fields = ("holdings", "nav", "bank", "trade_receivable", "trade_payable", "economic_cash",
              "confirmed_preopen_buying_power", "reserved_buying_power", "candidate_exit_pending")
    return {field: (old.get(field), new.get(field)) for field in fields if old.get(field) != new.get(field)}


def run(c, out, funding):
    baseline = archived(funding)
    indexes = {key: archive_index(record) for key, record in baseline.items()}
    dates = c["dates"]
    revisions = install_event(c, read(RIGHTS / "EVIDENCE/6629-source-clock.json"))
    v0, v1 = VERSIONS
    fork = min(d for d in c["w"][v0].keys() | c["w"][v1].keys()
               if c["w"][v0].get(d, {}) != c["w"][v1].get(d, {}))
    books = {(v0, arm): CapacityBook(arm, funding, "held250-rule", c["cell"], c["bindings"], c["settle"], c["policy"])
             for arm in ARMS}
    traces, applied = defaultdict(list), defaultdict(dict)
    verified, statuses = Counter(), defaultdict(Counter)
    stops, binding, orders, states = {}, {}, {}, {}
    previous = signal = None
    for day, frame in frames(ROOT, dates, first_index=dates.index(OPEN)):
        if day > END:
            break
        if day == OPEN:
            for key, book in books.items():
                book.initialize(frame, day)
                book.daily[-1].update(activation="DISABLED_BY_RESEARCH_DESIGN", original_preopen="UNKNOWN")
                archived_daily, archived_orders, clocks = indexes[key]
                compare_day(book, archived_daily[day], archived_orders, clocks, key, day, 0)
                verified[key] += 1
            previous, signal = frame, day
            continue
        check(previous.source_cutoff.eq("DATE_CLOSE").all() and
              previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "pinned prior-close clock")
        if signal == fork:
            for arm in ARMS:
                a, b = (v0, arm), (v1, arm)
                for store in (books, traces, applied, verified, statuses, stops, binding, orders, states):
                    if a in store:
                        store[b] = deepcopy(store[a])
        quotes = frame.set_index("code")[QUOTES].to_dict("index")
        if day > PAIR_END[funding]:
            quotes = precision_quotes(day, quotes)
        volumes = dict(zip(previous.code, previous.volume, strict=True))
        for version in tuple(dict.fromkeys(k[0] for k in books)):
            phase, chosen, sha, environment, gap = session(c, funding, version, day, signal)
            source = close_input(previous, chosen)
            for arm in ARMS:
                key = version, arm
                if key in stops:
                    continue
                book = books[key]
                book.prior_volume = volumes
                apply_revision(book, revisions, day, applied[key])
                env = environment
                if day == EX:
                    env = (*environment[:4], dict(environment[4]) | {EX: deepcopy(environment[4][EX])})
                before = len(book.tickets)
                boundary = dict(reason=gap) if gap else append_day(
                    book, phase, source, day, signal, frame, quotes, chosen, sha, env, signal in c["outage"])
                if boundary:
                    stops[key] = dict(day=day, signal=signal, **boundary)
                    truncate(book, day)
                    print(f"{funding} {key} STOP {stops[key]}", flush=True)
                    continue
                archive_daily, archive_orders, clocks = indexes[key]
                old, new = archive_orders[day], canonical(book.tickets[before:])
                statuses[key].update(check_fills(new, quotes))
                orders_differ = order_rows(old) != order_rows(new)
                fills_differ = fill_rows(old) != fill_rows(new)
                fresh_daily = canonical(book.daily[-1])
                if key not in binding:
                    if fills_differ:
                        check(archive_daily[day]["confirmed_preopen_buying_power"] ==
                              fresh_daily["confirmed_preopen_buying_power"] and
                              archive_daily[day]["reserved_buying_power"] == fresh_daily["reserved_buying_power"],
                              "first binding day changed funding before fill")
                        binding[key] = dict(day=day, signal=signal, **first_binding(old, new, quotes))
                    else:
                        compare_day(book, archive_daily[day], archive_orders, clocks, key, day, before)
                        verified[key] += 1
                if orders_differ and key not in orders:
                    orders[key] = dict(day=day, signal=signal, archived=old, stressed=new,
                                       preopen_power=(archive_daily[day]["confirmed_preopen_buying_power"],
                                                      fresh_daily["confirmed_preopen_buying_power"]))
                if key in binding and key not in states:
                    changes = state_changes(archive_daily[day], fresh_daily)
                    if changes:
                        states[key] = dict(day=day, changes=changes)
                traces[key].append(dict(day=day, signal=signal, source_sha=sha, state=book.witness.get("state", "00"),
                    transfers=["CAPACITY"] if binding.get(key, {}).get("day") == day else [],
                    order_diff=orders_differ, fill_diff=fills_differ, risk_only=signal in c["outage"]))
        previous, signal = frame, day
        if day.endswith("-12-31"):
            print(funding, day, {k: len(v.daily) for k, v in books.items()}, flush=True)
        if len(stops) == len(books) and signal >= fork:
            break
    if len(books) == len(ARMS):
        check(len(stops) == len(books), "unreached threshold fork")
        for arm in ARMS:
            a, b = (v0, arm), (v1, arm)
            for store in (books, traces, applied, verified, statuses, stops, binding, orders, states):
                if a in store:
                    store[b] = store[a]
    output = {}
    fields = ("daily", "tickets", "settlements", "rights", "deliveries", "held_clock",
              "residuals", "intent_changes", "elections", "outage")
    for key, book in books.items():
        boundary = stops.get(key)
        journal = (book.journal() if not boundary else
                   {k: getattr(book, "held_journal" if k == "held_clock" else k) for k in fields})
        summary = audit_summary(book, baseline[key], boundary, traces[key])
        receipt = dict(summary=summary, boundary=boundary, archive_1pct_exact_prefix_days=verified[key],
            first_binding=binding.get(key), first_downstream_order=orders.get(key), first_state_change=states.get(key),
            capacity_ticket_status_counts=dict(statuses[key]), threshold_source_fork=fork, notice_clocks=applied[key],
            capacity=".005", prior_session_liquidity_screen=".01", no_symbol_mask=True,
            artifact=pack(out, "-".join(key), canonical(journal | dict(boundary=boundary, decisions=traces[key]))))
        output["/".join(key)] = receipt
    write(out / "receipts.json", canonical(output))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--funding", required=True, choices=FUNDING)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    check(args.out.resolve().is_relative_to(LOCAL), "isolated same-task output required")
    check(digest(CONTEXT) == CONTEXT_SHA, "previous authorized execution context hash drift")
    reg = read(REG)
    check(reg["stress_rate"] == "0.005" and reg["decision_screen_rate"] == "0.01"
          and not reg["uses_2026_outcomes"], "registered research identity")
    with CONTEXT.open("rb") as f:
        context = pickle.load(f)
    args.out.mkdir(exist_ok=True, parents=True)
    print("Preregistration", digest(REG), "pinned reused context", CONTEXT_SHA, flush=True)
    run(context, args.out, args.funding)


if __name__ == "__main__":
    main()
