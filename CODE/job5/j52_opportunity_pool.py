"""Evaluate the fixed J5.2 marginal switch on the original 002 execution carrier."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from math import ceil, floor, isfinite
from pathlib import Path

import pandas as pd

from CODE.job5.bounded_checkpoint import PAIR_END
from CODE.job5.bounded_market import precision_quotes
from CODE.job5.causal_industry_extension import close_input
from CODE.job5.full_window_attribution import archive_cases, group
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.j51_factorial import (
    OPEN, QUOTES, ROOT, VERSIONS, MechanismBook, append_day, audit_summary, canonical,
    compare_day, input_context, pack, session,
)
from CODE.job5.j51_robustness import EX, ISSUE, TASK as PREDECESSOR, apply_revision, install_event
from CODE.job5.replay_v5_preopen_35bps import frames, read, write
from CODE.research.job4_rotation_execution import wallet_value

TASK = ROOT / "RESULTS/JOB5-J52-INDEPENDENT-OPPORTUNITY-POOL-20261109"
REG = TASK / "EVIDENCE/preregistered-opportunity-pool.json"
REG_SHA = "0db5dccdec66ad213567d852cca06d8e36c3b801e23f66f188e66404b579a358"
MODES = ("COST", "COST_LIQUIDITY")
EPS = 1e-10
COST = .007
CAPACITY = .01


def switch(result, protected, restrictions, nav, marks, volume, mode):
    """Alter one eligible pair, keeping the original target stock weight and count."""
    t = result["targets"]
    witness = dict(state="NO_MARGINAL_PAIR")
    if not result["routing_phase"].startswith("MAIN_") or protected:
        return result, dict(state="OUTSIDE_DISCRETIONARY_MAIN")
    viable = t.loc[t.tradable & ~t.code.isin(restrictions)]
    prior = viable.loc[viable.reason.eq("REPLACEMENT") & viable.current_pool.eq("MAIN")
                       & viable.current_weight.gt(0) & viable.target_weight.eq(0)]
    new = viable.loc[viable.reason.eq("NEW_ENTRY") & viable.current_weight.eq(0)
                     & viable.main_entry_eligible & viable.legal & viable.target_pool.eq("MAIN")
                     & viable.target_weight.ge(.01)]
    witness.update(held_candidates=len(prior), eligible_new_targets=len(new))
    if prior.empty or new.empty:
        return result, witness
    old = prior.sort_values(["original_quality_score", "code"], ascending=[False, True]).iloc[0]
    entry = new.sort_values(["original_quality_score", "code"], ascending=[True, True]).iloc[0]
    held_score = float(old.original_quality_score) * 1.2
    new_score = float(entry.original_quality_score)
    witness.update(held=old.code, entrant=entry.code, held_effective_score=held_score,
                   entrant_quality=new_score, baseline_target=float(entry.target_weight),
                   held_weight=float(old.current_weight))
    if not (0 < held_score < float("inf") and 0 < new_score < float("inf")):
        return result, witness | {"state": "UNKNOWN_SCORE"}
    if entry.target_weight > old.current_weight + EPS:
        return result, witness | {"state": "OUTSIDE_NO_ADDED_HELD_EXPOSURE"}
    edge = (new_score - held_score) / max(held_score, new_score)
    notional = float(entry.target_weight) * nav
    witness.update(quality_edge=edge, modeled_roundtrip_fee=notional * COST, matched_notional=notional)
    if mode == "COST_LIQUIDITY":
        prices = [marks.get(code, 0.) for code in (old.code, entry.code)]
        volumes = [volume.get(code, 0.) for code in (old.code, entry.code)]
        if not all(isfinite(x) and x > 0 for x in prices + volumes):
            return result, witness | {"state": "UNKNOWN_PRIOR_LIQUIDITY"}
        shares = [ceil(notional / px) for px in prices]
        capacity = [floor(CAPACITY * count) for count in volumes]
        witness.update(seller_prior_shares=volumes[0], buyer_prior_shares=volumes[1],
                       shares_required=shares, prior_capacity_shares=capacity)
        constrained = any(q > c for q, c in zip(shares, capacity, strict=True))
    else:
        constrained = False
    if edge > COST and not constrained:
        return result, witness | {"state": "SWITCH_ALLOWED"}
    targets = t.copy()
    targets.loc[old.name, ["target_weight", "delta", "reason", "target_pool", "legal"]] = [
        entry.target_weight, entry.target_weight - old.current_weight,
        "MAINTAIN" if abs(entry.target_weight - old.current_weight) <= EPS else "RANK_DEMOTION_REDUCE",
        "MAIN", True,
    ]
    targets.loc[entry.name, ["target_weight", "delta", "reason", "target_pool"]] = [
        0., 0., "CASH_WINS", "CASH_OR_UNHELD",
    ]
    check(abs(targets.target_weight.sum() - t.target_weight.sum()) <= EPS
          and targets.target_weight.gt(0).sum() == t.target_weight.gt(0).sum(),
          "switch changed original target exposure or K")
    return result | {"targets": targets}, witness | {
        "state": "RETAIN_COST" if edge <= COST else "RETAIN_LIQUIDITY",
    }


class OpportunityBook(MechanismBook):
    def __init__(self, variant, *args):
        super().__init__("00", *args)
        self.variant = variant
        self.prior_volume = {}

    def adjust_ordinary_targets(self, result, frame, signal, day, projected, cap):
        actual = wallet_value(self.wallet, self.marks)
        protected = bool(self.released_lots(day) or self.required or
                         result["targets"].reason.isin({"EXIT", "G_REDUCTION"}).any() or
                         actual["stocks"] > cap * actual["nav"] + 1e-6)
        nav = wallet_value(projected, self.marks)["nav"]
        changed, self.witness = switch(result, protected, self.prior_route_blocks, nav,
                                       self.marks, self.prior_volume, self.variant)
        return changed


def order_rows(rows):
    return [(t["symbol"], t["side"], t["lot"], t["shares"], t["limit"], t["status"] != "DEFERRED")
            for t in rows]


def fill_rows(rows):
    return [(t["symbol"], t["side"], t["lot"], t["filled"], t["price"]) for t in rows if t["filled"]]


def run(context, out, account, last):
    controls, _, _, _ = archive_cases()
    baseline = controls[account]
    base_daily = {r["date"]: r for r in baseline["daily"]}
    base_orders = group(baseline["tickets"], "date")
    base_clocks = {r["day"]: r for r in baseline["held_clock"]}
    arm, funding = account.split("/")
    c = context
    dates = c["dates"]
    fork = min(d for d in c["w"][VERSIONS[0]].keys() | c["w"][VERSIONS[1]].keys()
               if c["w"][VERSIONS[0]].get(d, {}) != c["w"][VERSIONS[1]].get(d, {}))
    books = {(VERSIONS[0], m): OpportunityBook(m, funding, arm, c["cell"], c["bindings"], c["settle"], c["policy"])
             for m in MODES}
    revisions = install_event(c, read(PREDECESSOR / "EVIDENCE/6629-source-clock.json"))
    traces, applied, stops, prechange = defaultdict(list), defaultdict(dict), {}, Counter()
    changed, order_divergent, fill_divergent = set(), set(), set()
    signal = previous = None
    for day, frame in frames(ROOT, dates, first_index=dates.index(OPEN)):
        if day > last or len(stops) == len(books) and day > fork:
            break
        if day == OPEN:
            for book in books.values():
                book.initialize(frame, day)
                book.daily[-1].update(activation="DISABLED_BY_RESEARCH_DESIGN", original_preopen="UNKNOWN")
                compare_day(book, base_daily[day], base_orders, base_clocks, account, day, 0)
            previous, signal = frame, day
            continue
        check(previous.source_cutoff.eq("DATE_CLOSE").all() and
              previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "prior close source clock")
        if signal == fork:
            for m in MODES:
                a, b = (VERSIONS[0], m), (VERSIONS[1], m)
                books[b], traces[b], applied[b] = deepcopy(books[a]), deepcopy(traces[a]), deepcopy(applied[a])
                prechange[b] = prechange[a]
                if a in stops:
                    stops[b] = stops[a]
                for visited in (changed, order_divergent, fill_divergent):
                    if a in visited:
                        visited.add(b)
        quotes = frame.set_index("code")[QUOTES].to_dict("index")
        if day > PAIR_END[funding]:
            quotes = precision_quotes(day, quotes)
        volumes = dict(zip(previous.code, previous.volume, strict=True))
        for version in tuple(dict.fromkeys(k[0] for k in books)):
            phase, selected, sha, environment, gap = session(c, funding, version, day, signal)
            source = close_input(previous, selected)
            for variant in MODES:
                key = version, variant
                if key in stops:
                    continue
                book = books[key]
                book.prior_volume = volumes
                apply_revision(book, revisions, day, applied[key])
                env = environment
                if day == EX:
                    env = (*environment[:4], dict(environment[4]) | {EX: deepcopy(environment[4][EX])})
                before = len(book.tickets)
                same_opening = book.shares() == base_daily[signal]["holdings"]
                boundary = (dict(reason=gap) if gap else
                            append_day(book, phase, source, day, signal, frame, quotes, selected,
                                       sha, env, signal in c["outage"]))
                if boundary:
                    stops[key] = dict(day=day, signal=signal, **boundary)
                    print(account, key, stops[key], flush=True)
                    continue
                fresh = canonical(book.tickets[before:])
                old = base_orders[day]
                orders_differ = order_rows(fresh) != order_rows(old)
                fills_differ = fill_rows(fresh) != fill_rows(old)
                first_target = key not in changed and book.witness["state"].startswith("RETAIN_")
                if first_target:
                    changed.add(key)
                if key not in changed:
                    compare_day(book, base_daily[day], base_orders, base_clocks, account, day, before)
                    prechange[key] += 1
                trace = dict(day=day, signal=signal, **book.witness, target_changed=book.witness["state"].startswith("RETAIN_"),
                             order_diff=orders_differ, fill_diff=fills_differ, same_opening_holdings=same_opening,
                             path_after_prior_fill_difference=key in fill_divergent)
                if first_target or (orders_differ and key not in order_divergent) or (fills_differ and key not in fill_divergent):
                    trace.update(baseline_tickets=old, candidate_tickets=fresh,
                                 candidate_preopen_power=book.daily[-1]["confirmed_preopen_buying_power"],
                                 baseline_preopen_power=base_daily[day]["confirmed_preopen_buying_power"])
                if orders_differ:
                    order_divergent.add(key)
                if fills_differ:
                    fill_divergent.add(key)
                traces[key].append(trace)
        if day.endswith("-12-31") or day == last:
            print(account, day, "cases", [(k, len(b.daily)) for k, b in books.items()], flush=True)
        previous, signal = frame, day
    if len(books) == len(MODES) and len(stops) == len(books) and last > fork:
        # Both retained variants stopped while the threshold inputs were identical.
        for m in MODES:
            a, b = (VERSIONS[0], m), (VERSIONS[1], m)
            books[b], traces[b], applied[b] = deepcopy(books[a]), deepcopy(traces[a]), deepcopy(applied[a])
            prechange[b], stops[b] = prechange[a], stops[a]
    result = {}
    for key, book in books.items():
        boundary = stops.get(key)
        journal = book.journal()
        if boundary:
            for f in ("daily", "tickets", "settlements", "rights", "deliveries", "held_clock",
                      "residuals", "intent_changes", "elections", "outage"):
                attr = "held_journal" if f == "held_clock" else f
                journal[f] = [r for r in journal[f]
                              if r.get("observed_on", r.get("date", r.get("day", ""))) < boundary["day"]]
                setattr(book, attr, journal[f])
            journal.pop("checkpoint")
            journal.pop("pending")
        trace = traces[key]
        for item in trace:
            item["transfers"] = [item["state"]] if item["target_changed"] else []
        summary = audit_summary(book, baseline, boundary, trace)
        result["/".join(key)] = dict(summary=summary, prechange_daily_and_ticket_parity=prechange[key],
            artifact=pack(out, "-".join(key), journal | {"boundary": boundary, "decisions": trace}),
            notice_clocks=applied[key], first_same_state_target=next((r for r in trace if r["target_changed"]), None),
            branch_clock=fork, attempted_through=last)
    write(out / "receipts.json", canonical(result))


def main():
    p = ArgumentParser(description=__doc__)
    for name in ("out", "runtime", "old", "overall", "raw-root"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--account", required=True,
                   choices=["/".join((a, f)) for a in ("v5-rule", "held250-rule")
                            for f in ("confirmed_preopen", "settled_cash")])
    p.add_argument("--last", default="2025-12-31")
    args = p.parse_args()
    check(digest(REG) == REG_SHA, "preregistered rule drift")
    check(args.out.resolve().is_relative_to(ROOT / "DATA/local"), "local output directory required")
    args.out.mkdir(exist_ok=True, parents=True)
    run(input_context(args.runtime, args.old, args.overall, args.raw_root), args.out, args.account, args.last)


if __name__ == "__main__":
    main()
