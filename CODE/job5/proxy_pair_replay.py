"""New V5-rule and held250-rule preopen books on the admitted proxy prefix."""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
from decimal import Decimal
import json
import re
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from CODE.job5.execution import ExecutionPolicy
from CODE.job5.isolated_exit_clock import ExitClock, HeldClock, ROUTINE
from CODE.job5.isolated_source_gate import check, digest, exact_pin
from CODE.job5.proxy_pair_sources import PREREG, PREREG_SHA, ROOT, TASK
from CODE.job5.replay_v5_preopen_35bps import (
    DEFINITION, FEATURE_FIELDS, IDENTITY, MODELS, QUOTES, SPEC, calendars, frames, read, write,
)
from CODE.job5.overall_baseline import disposition, event_rows, rows
from CODE.job5.overall_market_sources import inspect
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.job5.v5_preopen_execution import InputGap, PreopenBook, START, valid_price
from CODE.research.job4_rotation_execution import wallet_value
from tools.job_authority import markdown_contract


OPEN = "2018-01-02"
ARMS = ("v5-rule", "held250-rule")
VENUE = TASK/"EVIDENCE/2018-prefix-official-route-rights.zip"
VENUE_SHA = "2f782aff8b0d1edd7b1ac74496ca351710cc834a6686d2c5a5c2f430b5bf67e5"
TIERS = {"RAPID_RADAR": ("RAPID20_RADAR", 1), "RAPID_CORE": ("RAPID20_CORE", 2),
         "RAPID_HIGH": ("RAPID20_HIGH_PRECISION", 3)}


def route_evidence(dates):
    check(digest(VENUE)==VENUE_SHA,"venue evidence archive changed")
    known, actual, events = defaultdict(set), defaultdict(set), defaultdict(set)
    with ZipFile(VENUE) as archive:
        refs = json.loads(archive.read("manifest.json"))
        check(len(refs)==3+len(dates)*2,"venue reports missing")
        for key, pin in refs.items():
            raw = archive.read(key+".json")
            check(sha256(raw).hexdigest()==pin["sha256"] and inspect(raw,key)==pin["rows"], "venue report mismatch")
            data = json.loads(raw)
            if "-events-" in key:
                for day, code, _ in event_rows(data,True):
                    events[day].add(code)
            elif "-disposal-" in key:
                for code, announced, begin, end in disposition(data,key.startswith("otc")):
                    for signal,day in zip(dates,dates[1:]):
                        if begin<=day<=end:
                            actual[day].add(code)
                            if announced<=signal:
                                known[day].add(code)
            else:
                day = key[-10:]
                check(day in dates,"altered-route date outside prefix")
                for r in rows(data):
                    code = r[0].strip()
                    if re.fullmatch(r"\d{4}",code) and (key.startswith("twse") or
                        any(r[i].strip() in {"Y","Ｙ"} for i in (2,3,4,6))):
                        actual[day].add(code)
    return known,actual,events


def winner(rows):
    chosen = {}
    for r in rows.itertuples(index=False):
        tier, priority = TIERS[r.tier]
        if r.code not in chosen or priority > chosen[r.code][1]:
            chosen[r.code] = tier, priority
    return {code: value[0] for code, value in chosen.items()}


class ProxyBook(PreopenBook):
    def __init__(self, mode, arm, cell, bindings, calendar, policy):
        super().__init__(mode, cell, {}, {}, bindings, calendar, policy)
        self.arm = arm
        self.exit_clocks, self.held_clock = {}, HeldClock()
        self.held_journal = []
        self.preopen_day = None
        self.held_preview = None
        self.prior_route_blocks = set()

    def attach_new_signals(self, day, source, chosen, source_digest):
        self.events, self.records = {}, {}
        for code, tier in chosen.items():
            identity = f"J50-PROXY::{source}::{code}::{tier}"
            self.events[pd.Timestamp(source), code, tier] = identity
            # The parent metadata interface tests release_date as a pre-admission guard.
            # Infinity is a sentinel, never a dated release input. Actual release uses exit_clocks.
            self.records[identity] = {"release_date": pd.Timestamp.max, "metadata": {
                "identity": identity, "code": code, "signal_date": source, "accepted_entry_date": day,
                "native_tier": tier, "entry_tier": tier, "repeat_key": code+"::R20", "repeat_ordinal": 0,
                "origin_pool": "MAIN", "source_path": "fresh-proxy-signals", "source_sha256": source_digest,
                "lifecycle_rule": "J50-ISOLATED-CLOSE40-OBS20-V1"}}

    def released_lots(self, day):
        return {lot_id for lot_id, state in self.exit_clocks.items()
                if state.eligible_shares(day, exchange_session=True, route_known=True)}

    def route(self, frame, signal, day, projected, cap, *, facts_only=False):
        routed = super().route(frame, signal, day, projected, cap, facts_only=facts_only)
        if facts_only:
            return routed
        result, accepted, choices, facts = routed
        result = self.adjust_ordinary_targets(result, frame, signal, day, projected, cap)
        if self.arm != "held250-rule":
            return result, accepted, choices, facts
        check(self.preopen_day == day, "stale held decision")
        t = result["targets"]
        actual = wallet_value(self.wallet, self.marks)
        projected_nav = wallet_value(projected, self.marks)["nav"]
        released_symbols = {l["accepted"]["code"] for l in self.wallet["lots"]
                            if l["lot_id"] in self.released_lots(day)}
        weights = {code: actual["quantities"].get(code, 0) * self.marks.get(code, 0.) / actual["nav"]
                   for code in t.code}
        rows = [(r.code, actual["quantities"].get(r.code,0),
                 bool(r.tradable) and r.code not in released_symbols | self.prior_route_blocks, r.reason,
                 Decimal(str(r.target_weight)) - Decimal(str(weights[r.code]))) for r in t.itertuples()]
        bypass = bool(t.reason.eq("G_REDUCTION").any() or actual["stocks"] > cap * actual["nav"] + 1e-6)
        preview = self.held_clock.preview(rows, feasibility_bypass=bypass)
        eligible = {code for code, qty, tradable, reason, _ in rows if qty > 0 and tradable and reason in ROUTINE}
        suppressed = eligible - preview[1]
        if suppressed:
            adjusted = t.copy()
            select = adjusted.code.isin(suppressed)
            adjusted.loc[select, "target_weight"] = adjusted.loc[select, "code"].map(
                lambda c: actual["quantities"][c] * self.marks[c] / projected_nav)
            adjusted.loc[select, "tradable"] = False
            # Exact locked holdings must fit after costs and leave the original G vector feasible.
            fixed_weight = adjusted.loc[~adjusted.tradable, "target_weight"].sum()
            if (adjusted.target_weight.sum() > cap + 1e-10 or adjusted.target_weight.gt(0).sum() > 15
                    or fixed_weight > cap * (1 - .007)):
                bypass = True
                preview = self.held_clock.preview(rows, feasibility_bypass=True)
                suppressed = set()
            else:
                result["targets"] = adjusted
        self.held_preview = (preview, suppressed, bypass)
        return result, accepted, choices, facts

    def adjust_ordinary_targets(self, result, frame, signal, day, projected, cap):
        return result

    def prepare(self, frame, day, signal, chosen, source_digest, known_restricted):
        self.preopen_day = day
        self.held_preview = None
        self.prior_route_blocks = known_restricted
        self.attach_new_signals(day, signal, chosen, source_digest)
        ready = self.preopen(frame, signal, day)
        plan = ready["plan"]
        blocked = tuple(t for t in plan.tickets if t.symbol in known_restricted)
        if blocked:
            released = sum((t.limit*t.shares + self.policy.fee(t.limit*t.shares)
                            for t in blocked if t.side == "BUY"),Decimal(0))
            ready["plan"] = replace(plan,tickets=tuple(t for t in plan.tickets if t not in blocked),
                                    deferred=plan.deferred+tuple((t,"PREANNOUNCED_ROUTE_RESTRICTION") for t in blocked),
                                    reserved_buying_power=plan.reserved_buying_power-released)
        return ready

    def finish(self, ready, frame, quotes, events, cash, restricted):
        start = len(self.tickets)
        fees, checks = self.execute(ready, quotes, events | restricted)
        for ticket in self.tickets[start:]:
            if ticket["reason"] == "CORPORATE_ACTION_EXECUTION_BOUNDARY" and ticket["symbol"] in restricted-events:
                ticket["reason"] = "CURRENT_DAY_ROUTE_RESTRICTION"
        self.close(ready, frame, fees, checks, cash)
        for ticket in self.tickets[start:]:
            if ticket.get("filled", 0) <= 0 or ticket["side"] != "SELL":
                continue
            for lot_id, filled in ticket["lots"]:
                old = self.exit_clocks[lot_id]
                self.exit_clocks[lot_id] = replace(old, lot_shares=old.lot_shares-filled)
                check(self.exit_clocks[lot_id].lot_shares >= 0, "Exit lot sold beyond holdings")
        fresh = frame.set_index("code")
        current = {}
        red = frame.G_state.eq("RED").all()
        for lot in self.wallet["lots"]:
            lot_id, code = lot["lot_id"], lot["accepted"]["code"]
            old = self.exit_clocks.get(lot_id, ExitClock(lot["fill_date"], lot["quantity"]))
            check(lot["quantity"] == old.lot_shares, "Exit clock/lot quantity diverged")
            observed = code in fresh.index and bool(fresh.at[code,"observed_tradability_proxy"])
            mark = fresh.at[code,"close"] if observed else None
            current[lot_id] = old.close(day=ready["day"], close=Decimal(str(mark)) if valid_price(mark) else None,
                                        comparable_basis=Decimal(str(lot["cost_basis"])), observed=observed,
                                        halted=False, stale=not observed, required_g=bool(red))
        self.exit_clocks = current
        self.daily[-1]["candidate_exit_pending"] = sorted(k for k,s in current.items() if s.pending_since)
        if self.arm == "held250-rule" and not ready.get("freeze_held_epoch", False):
            preview, suppressed, bypass = self.held_preview
            actual = [(t["symbol"],t["intent_reason"],t["filled"]) for t in self.tickets[start:]
                      if t.get("filled",0)>0 and not t["forced"]]
            old = self.held_clock
            self.held_clock = old.commit(preview, actual, success=True)
            self.held_journal.append(dict(day=ready["day"], epoch=old.epoch, prior_reset=old.reset,
                                         reset=self.held_clock.reset, gross_bps=preview[2],
                                         age=preview[3], released=preview[4], eligible=sorted(preview[1]),
                                         suppressed=sorted(suppressed), defensive_bypass=bypass))


def ledger(book, boundary):
    return {"daily":book.daily,"tickets":book.tickets,"settlements":book.settlements,
            "intent_changes":book.intent_changes,"held_clock":book.held_journal,
            "rights":book.rights,"pending_at_end":book.pending,"remaining_lots":book.wallet["lots"],
            "boundary":boundary}


def run(out):
    check(exact_pin(PREREG, PREREG_SHA), "preregistration changed")
    src = read(out/"source.json")
    check(src["preregistration_sha256"] == PREREG_SHA and not src["uses_2026_outcomes"], "source receipt")
    by_day = {r[0]:r for r in src["rows"]}
    saved = pd.read_csv(out/"early_select.csv", dtype={"code":str, "date":str})
    source_sha = digest(out/"early_select.csv")
    check(source_sha == src["early_select_sha256"], "early selection inputs changed")
    winners = {d:winner(rows) for d,rows in saved.groupby("date")}
    check(src["first_evaluated_close"] == OPEN, "opening evaluation missing")
    dates, settlement = calendars(ROOT)
    start = dates.index(OPEN)
    definition = read(ROOT/DEFINITION)
    cell, = [x["cell"] for x in definition["protocol"]["cases"]
             if x["cell"]["identity"] == IDENTITY and x["cost_bps"] == 10]
    check(not definition["uses_2026_outcomes"] and not cell["repeat"], "wrong fixed V5 definition")
    bindings = {year:(f"DATA/derived/job4_capital_rotation_20261002/book_{year}.csv.gz",
                      digest(ROOT/f"DATA/derived/job4_capital_rotation_20261002/book_{year}.csv.gz"))
                for year in range(2018,2026)}
    policy = ExecutionPolicy.from_spec(markdown_contract(ROOT/SPEC,"project-governance"),"JOB5")
    check((policy.friction_bps_per_side,policy.daily_ticket_target,policy.settlement_sessions)==(35,15,2), "SPEC drift")
    rights,_ = market_actions(ROOT)
    event_codes = defaultdict(set,rights.groupby("event_date").code.agg(set).to_dict())
    prefix_dates = [d for d in dates if OPEN<=d<src["m50"]["first_affected_preopen"]]
    known_restricted, actual_restricted, otc_events = route_evidence(prefix_dates)
    for d, symbols in otc_events.items():
        event_codes[d].update(symbols)
    books = {(arm,mode):ProxyBook(mode,arm,cell,bindings,settlement,policy) for arm in ARMS for mode in MODELS}
    signal = previous = None
    active_rights = {}
    for day, frame in frames(ROOT,dates,first_index=start):
        check(frame.source_cutoff.eq("DATE_CLOSE").all() and
              frame.revenue_available_at.dropna().le(pd.Timestamp(day)).all(), f"preopen feature clock: {day}")
        if day == OPEN:
            for book in books.values():
                book.initialize(frame,day)
                book.daily[-1].update(activation="DISABLED_BY_RESEARCH_DESIGN",original_preopen="UNKNOWN")
        else:
            if day >= src["m50"]["first_affected_preopen"]:
                boundary = dict(day=day,signal=signal,reason="PROHIBITED_RETROSPECTIVE_MEMBERSHIP")
                break
            if by_day[signal][-2] == "MISSING_EVALUATION":
                boundary = dict(day=day,signal=signal,reason="MISSING_RAPID20_PROXY_EVALUATION")
                break
            check(previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "not next eligible exchange day")
            rights_hit = {f"{a}/{m}":{c:book.shares()[c] for c in book.shares().keys() & event_codes.get(day,set())
                                      if c not in active_rights.get(day,{})}
                          for (a,m),book in books.items()}
            if any(rights_hit.values()):
                boundary = dict(day=day,signal=signal,reason="UNRESOLVED_HELD_EVENT",positions=rights_hit)
                break
            # Only the preceding close frame enters the preopen freeze. No accepted old identities or ranks.
            close_input = previous[FEATURE_FIELDS].copy()
            chosen = winners.get(signal,{})
            missing = sorted(set(chosen) - set(close_input.code))
            if missing:
                boundary = dict(day=day, signal=signal, reason="MISSING_ORDINARY_PROXY_ROUTE", symbols=missing)
                break
            close_input["tier_identity"] = close_input.code.map(chosen)
            close_input["main_entry_eligible"] = close_input.tier_identity.notna() & close_input.research_feature_eligible
            before = {}
            for key,book in books.items():
                try:
                    before[key] = book.prepare(close_input,day,signal,chosen,source_sha,known_restricted[day])
                except InputGap as exc:
                    boundary = dict(day=day,signal=signal,reason="EXECUTION_PREOPEN",detail=str(exc),arm=key)
                    break
            if len(before) != len(books):
                break
            quotes = frame.set_index("code")[QUOTES].to_dict("index")
            for key,book in books.items():
                book.finish(before[key],frame,quotes,event_codes[day],active_rights.get(day,{}).values(),
                            actual_restricted[day])
                book.daily[-1]["activation"] = "ELIGIBLE_AFTER_FIRST_EVALUATED_CLOSE"
        previous,signal = frame,day
        if len(next(iter(books.values())).daily)%15==0:
            print(f"paired common step {day}",flush=True)
    else:
        boundary = None
    cases = {}
    for (arm,mode),book in books.items():
        name = f"{arm}-{mode}.json"
        cases[f"{arm}/{mode}"] = {"file":name,"sha256":write(out/name,ledger(book,boundary))}
    write(out/"replay-manifest.json",dict(preregistration_sha256=PREREG_SHA,source_sha256=digest(out/"source.json"),
                                        early_select_sha256=source_sha,venue_evidence_sha256=VENUE_SHA,cases=cases,boundary=boundary,
                                        portfolio_days=len(next(iter(books.values())).daily),
                                        versions_share_prefix=True,uses_2026_outcomes=False))
    print(json.dumps(boundary))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    a = parser.parse_args()
    check(a.out.resolve().is_relative_to(ROOT/"DATA/local"),"runtime output must stay in DATA/local")
    run(a.out)


if __name__ == "__main__":
    main()
