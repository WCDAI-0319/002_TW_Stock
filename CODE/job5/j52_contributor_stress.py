"""Paired research-only unavailability stress on the pinned J5.2 carrier."""
from argparse import ArgumentParser
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
import pickle
from unittest.mock import patch

import pandas as pd

from CODE.job5 import v5_preopen_execution as execution
from CODE.job5.bounded_checkpoint import PAIR_END
from CODE.job5.bounded_market import precision_quotes
from CODE.job5.causal_industry_extension import close_input
from CODE.job5.full_window_attribution import archive_cases, group, pinned_json
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.j51_factorial import OPEN, QUOTES, ROOT, VERSIONS, append_day, audit_summary, canonical, compare_day, pack, session
from CODE.job5.j51_robustness import EX, TASK as PRIOR, apply_revision, install_event
from CODE.job5.j52_opportunity_pool import OpportunityBook, TASK as J52, fill_rows, order_rows
from CODE.job5.replay_v5_preopen_35bps import frames, read, write

END = "2025-12-31"
NAMES = ("3081", "4909")
ARMS = ("00", "COST_LIQUIDITY")
FUNDING = ("confirmed_preopen", "settled_cash")
TASK = ROOT / "RESULTS/JOB5-J52-PAIRED-CONTRIBUTOR-ROBUSTNESS-20261109"
REG = TASK / "EVIDENCE/preregistered-stress.json"
INTEGRATED = execution.integrated_targets


def signature(result):
    rows = result["targets"]
    watched = rows.loc[rows.current_weight.gt(0) | rows.target_weight.gt(0)]
    return (result["routing_phase"], tuple(sorted(result["promotion_codes"])),
            tuple(sorted(watched[["code", "target_weight", "reason", "target_pool"]]
                         .itertuples(index=False, name=None))))


class StressBook(OpportunityBook):
    def __init__(self, mask, variant, *args):
        super().__init__(variant, *args)
        self.mask = mask
        self.mask_witness = None
        self.first_auction = None

    def auction(self, frame, **params):
        targeted = frame.code.eq(self.mask) & frame.current_weight.eq(0) & frame.legal
        if not targeted.any():
            return INTEGRATED(frame, **params)
        eligible = frame.copy()
        eligible.loc[targeted, "legal"] = False
        result = INTEGRATED(eligible, **params)
        mask_main = bool(frame.loc[targeted, "main_entry_eligible"].any())
        source_main = int(frame.main_entry_eligible.sum())
        held_main = bool((frame.current_weight.gt(0) & frame.current_pool.eq("MAIN")).any())
        check(result["true_main_empty"] == (not source_main and not held_main), "mask changed global Activation predicate")
        check(not result["targets"].loc[result["targets"].code.eq(self.mask), "target_weight"].gt(0).any(),
              "unheld stress name remained eligible")
        self.mask_witness = dict(source_main_count=source_main, stress_main_flag=mask_main,
                                 raw_universe_rows=len(frame), true_main_empty=result["true_main_empty"])
        if self.first_auction is None:
            original = INTEGRATED(frame, **params)
            a, b = signature(original), signature(result)
            if a != b:
                self.mask_witness.update(before=a, after=b)
        return result

    def route(self, frame, signal, day, projected, cap, *, facts_only=False):
        if facts_only:
            return super().route(frame, signal, day, projected, cap, facts_only=True)
        with patch.object(execution, "integrated_targets", self.auction):
            return super().route(frame, signal, day, projected, cap)

    def adjust_ordinary_targets(self, result, frame, signal, day, projected, cap):
        if self.variant == "00":
            return result
        return super().adjust_ordinary_targets(result, frame, signal, day, projected, cap)

    def buy_block_reason(self, code):
        if code == self.mask:
            return "STRESS_UNAVAILABLE_FOR_VOLUNTARY_BUY"
        return super().buy_block_reason(code)


def archived(funding):
    controls, _, _, _ = archive_cases()
    account = "held250-rule/" + funding
    folder = J52 / "EVIDENCE/ledgers" / account.replace("/", "-")
    receipts = read(folder / "receipts.json")
    result = {}
    for version in VERSIONS:
        item = receipts[version + "/COST_LIQUIDITY"]["artifact"]
        result[version, "00"] = controls[account]
        result[version, "COST_LIQUIDITY"] = pinned_json(folder / item["file"], item)
    return result


def archive_index(record):
    return ({row["date"]: row for row in record["daily"]},
            group(record["tickets"], "date"),
            {row["day"]: row for row in record["held_clock"]})


def truncate(book, day):
    names = ("daily", "tickets", "settlements", "rights", "deliveries", "held_journal",
             "residuals", "intent_changes", "elections", "outage")
    for name in names:
        rows = getattr(book, name)
        setattr(book, name, [r for r in rows if r.get("observed_on", r.get("date", r.get("day", ""))) < day])


def run(context, out, funding, mask):
    c = context
    dates = c["dates"]
    baseline = archived(funding)
    index = {key: archive_index(record) for key, record in baseline.items()}
    revisions = install_event(c, read(PRIOR / "EVIDENCE/6629-source-clock.json"))
    v0, v1 = VERSIONS
    fork = min(d for d in c["w"][v0].keys() | c["w"][v1].keys()
               if c["w"][v0].get(d, {}) != c["w"][v1].get(d, {}))
    books = {(v0, arm): StressBook(mask, arm, funding, "held250-rule", c["cell"], c["bindings"], c["settle"], c["policy"])
             for arm in ARMS}
    traces, applied, stops, parity = defaultdict(list), defaultdict(dict), {}, defaultdict(int)
    first_order, first_fill = {}, {}
    previous = signal = None
    for day, frame in frames(ROOT, dates, first_index=dates.index(OPEN)):
        if day > END:
            break
        if day == OPEN:
            for key, book in books.items():
                book.initialize(frame, day)
                book.daily[-1].update(activation="DISABLED_BY_RESEARCH_DESIGN", original_preopen="UNKNOWN")
                old, orders, clocks = index[key]
                compare_day(book, old[day], orders, clocks, key, day, 0)
                parity[key] += 1
            previous, signal = frame, day
            continue
        check(previous.source_cutoff.eq("DATE_CLOSE").all() and
              previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "pinned prior-close clock")
        if signal == fork:
            for arm in ARMS:
                a, b = (v0, arm), (v1, arm)
                books[b], traces[b], applied[b], parity[b] = deepcopy(books[a]), deepcopy(traces[a]), deepcopy(applied[a]), parity[a]
                for store in (stops, first_order, first_fill):
                    if a in store:
                        store[b] = deepcopy(store[a])
        quotes = frame.set_index("code")[QUOTES].to_dict("index")
        if day > PAIR_END[funding]:
            quotes = precision_quotes(day, quotes)
        volumes = dict(zip(previous.code, previous.volume, strict=True))
        for version in tuple(dict.fromkeys(k[0] for k in books)):
            phase, chosen, source_sha, environment, gap = session(c, funding, version, day, signal)
            source = close_input(previous, chosen)
            for arm in ARMS:
                key = version, arm
                if key in stops:
                    continue
                book = books[key]
                book.prior_volume = volumes
                book.mask_witness = None
                apply_revision(book, revisions, day, applied[key])
                env = environment
                if day == EX:
                    env = (*env[:4], dict(env[4]) | {EX: deepcopy(env[4][EX])})
                old_daily, old_tickets, old_clocks = index[key]
                old = old_tickets[day]
                before = len(book.tickets)
                same_holdings = book.shares() == old_daily[signal]["holdings"]
                boundary = dict(reason=gap) if gap else append_day(
                    book, phase, source, day, signal, frame, quotes, chosen, source_sha, env, signal in c["outage"])
                if boundary:
                    stops[key] = dict(day=day, signal=signal, **boundary)
                    truncate(book, day)
                    print(f"{funding} {mask} {key} STOP {stops[key]}", flush=True)
                    continue
                new = canonical(book.tickets[before:])
                check(not any(t["symbol"] == mask and t["side"] == "BUY"
                              and (t["filled"] or t["status"] != "DEFERRED") for t in new), "voluntary stress-name buy")
                order_diff, fill_diff = order_rows(new) != order_rows(old), fill_rows(new) != fill_rows(old)
                mask_data = book.mask_witness or {}
                auction_change = "before" in mask_data
                if auction_change and book.first_auction is None:
                    book.first_auction = dict(day=day, signal=signal, **mask_data)
                if book.first_auction is None:
                    compare_day(book, old_daily[day], old_tickets, old_clocks, key, day, before)
                    parity[key] += 1
                trace = dict(day=day, signal=signal, state=book.witness.get("state", "NOT_ORDINARY_ROUTE"),
                             transfers=["ELIGIBILITY"] if auction_change else [], order_diff=order_diff,
                             fill_diff=fill_diff, same_opening_holdings=same_holdings, mask=mask_data,
                             source_sha=source_sha, risk_only=signal in c["outage"])
                if (order_diff and key not in first_order) or (fill_diff and key not in first_fill):
                    trace.update(archive_tickets=old, stressed_tickets=new,
                                 archive_preopen_power=old_daily[day]["confirmed_preopen_buying_power"],
                                 stress_preopen_power=book.daily[-1]["confirmed_preopen_buying_power"])
                if order_diff:
                    first_order.setdefault(key, trace)
                if fill_diff:
                    first_fill.setdefault(key, trace)
                traces[key].append(trace)
        if day.endswith("-12-31"):
            print(f"{funding} {mask} {day} " + str({k:len(b.daily) for k,b in books.items()}), flush=True)
        previous, signal = frame, day
        if len(stops) == len(books) and signal >= fork:
            break
    if len(books) == len(ARMS):
        check(len(stops) == len(books), "missing threshold branch")
        for arm in ARMS:
            a, b = (v0, arm), (v1, arm)
            books[b], traces[b], applied[b], parity[b] = books[a], traces[a], applied[a], parity[a]
            for store in (stops, first_order, first_fill):
                if a in store:
                    store[b] = store[a]
    result = {}
    for key, book in books.items():
        boundary = stops.get(key)
        if boundary:
            # The failed day is excluded from all cash/fill/rights metrics.
            journal = {name: getattr(book, "held_journal" if name == "held_clock" else name)
                       for name in ("daily", "tickets", "settlements", "rights", "deliveries", "held_clock",
                                    "residuals", "intent_changes", "elections", "outage")}
        else:
            journal = book.journal()
        summary = audit_summary(book, baseline[key], boundary, traces[key])
        result["/".join(key)] = dict(summary=summary, before_first_auction_archive_days=parity[key],
            first_auction=book.first_auction, first_order=first_order.get(key), first_fill=first_fill.get(key),
            shared_threshold_through_signal_before=fork, boundary=boundary,
            notice_clocks=applied[key], stress_name=mask, voluntary_buy_tickets=0,
            residual_exposure_days=sum(mask in r["holdings"] for r in book.daily),
            artifact=pack(out, "-".join(key), canonical(journal | dict(boundary=boundary, decisions=traces[key]))))
    write(out / "receipts.json", canonical(result))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--funding", required=True, choices=FUNDING)
    p.add_argument("--mask", required=True, choices=NAMES)
    p.add_argument("--context", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    local = ROOT / "DATA/local/job5-j52-contributor"
    check(args.context.resolve() == local / "context.pkl" and args.out.resolve().is_relative_to(local),
          "only the same-task locally generated input context and output are allowed")
    reg = read(REG)
    check(reg["scenarios"] == list(NAMES) and reg["arms"] == list(ARMS) and not reg["uses_2026_outcomes"],
          "registered scenario identity")
    print("Preregistration", digest(REG), flush=True)
    with args.context.open("rb") as f:
        context = pickle.load(f)
    args.out.mkdir(parents=True, exist_ok=True)
    run(context, args.out, args.funding, args.mask)


if __name__ == "__main__":
    main()
