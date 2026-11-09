"""Append only the four incomplete J5.1 accounts, and verify the protected journals."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal as D
import gzip
from hashlib import sha256
from io import StringIO
from pathlib import Path

import pandas as pd

from CODE.job5.bounded_market import precision_quotes
from CODE.job5.causal_industry_extension import close_input
from CODE.job5.full_window_attribution import archive_cases, group, pinned_json
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.isolated_exit_clock import ExitClock, HeldClock
from CODE.job5.j51_factorial import (
    CELLS, QUOTES, ROOT, TASK as PRIOR, VERSIONS, MechanismBook, append_day,
    audit_summary, canonical, input_context, pack, session,
)
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.reference_outage import fingerprint
from CODE.job5.replay_v5_preopen_35bps import frames, read, write

ACCOUNT = "v5-rule/confirmed_preopen"
OPEN = "2024-09-11"
END = "2025-12-31"
EX = "2024-09-12"
ISSUE = "6629"
TASK = ROOT / "RESULTS/JOB5-J51-FULL-WINDOW-FACTORIAL-ROBUSTNESS-20261109"
REG = TASK / "EVIDENCE/preregistered-robustness.json"
REG_SHA = "2d3f67454391fc1936dc9d216dc75b190ed2a85e6b06eabd12ed7dfed053a26f"
JOURNALS = ("daily", "tickets", "settlements", "rights", "deliveries",
            "elections", "residuals", "held_clock", "outage")


def journal_attr(name):
    return "held_journal" if name == "held_clock" else name


def restore(book, ledger, frame, decision_day, decision_frame):
    c = deepcopy(ledger["checkpoint"])
    last = ledger["daily"][-1]
    check(len(ledger["daily"]) == 1631 and last["date"] == OPEN, "archive boundary")
    for name in ("wallet", "promotions", "known", "marks", "mark_dates", "required", "custody", "options"):
        setattr(book, name, c[name])
    book.bank = D(c["bank"])
    book.pending = {date: tuple(map(D, buckets)) for date, buckets in c["pending"].items()}
    book.dividends = {(day, code): D(value) for day, code, value in c["dividend"]}
    book.previous_cap = c["cap"]
    book.previous_facts = pd.read_csv(StringIO(c["facts_csv"]), dtype={"code": str}, float_precision="round_trip")
    book.held_clock = HeldClock(**c["held_clock"])
    book.exit_clocks = {lot: ExitClock(**row) for lot, row in c["exit_clocks"].items()}
    book.fractions = {(day, code): D(value) for day, code, value in c["fractions"]}
    book.stock_fractions = {
        (day, code): row | {"fraction": D(row["fraction"]), "value": D(row["value"])}
        for day, code, row in c["stock_fractions"]
    }
    for row in book.options.values():
        row["value"] = D(row["value"])
    check(canonical(book.checkpoint()) == ledger["checkpoint"], "lossless checkpoint")
    check(book.shares() == last["holdings"] and book.shares()[ISSUE] == 271, "opening positions")
    check({row["lot_id"]: row["quantity"] for row in book.wallet["lots"]}
          == {lot: clock.lot_shares for lot, clock in book.exit_clocks.items()}, "lot clocks")
    check(sorted(lot for lot, clock in book.exit_clocks.items() if clock.pending_since)
          == last["candidate_exit_pending"], "causal exit obligations")
    exact(book.bank, last["bank"], "opening cash")
    exact(book.economic(), last["economic_cash"], "opening economic cash")
    exact(sum(r for r, _ in book.pending.values()), last["trade_receivable"], "opening due credit")
    exact(sum(p for _, p in book.pending.values()), last["trade_payable"], "opening due debit")
    exact(sum(book.dividends.values()), last["dividend_receivable"], "opening dividends")
    stock = sum(D(str(book.marks[code])) * shares for code, shares in book.shares().items())
    fractions = sum(book.fractions.values())
    exact(stock, last["marked_holdings"], "opening stock")
    exact(book.stock_claim_value(), last["nonspendable_stock_claim"], "opening claims")
    exact(fractions, last["nonspendable_fraction_claim"], "opening fractions")
    exact(book.economic() + stock + book.stock_claim_value() + fractions, last["nav"], "opening NAV")
    check(decision_day == last["decision_date"], "opening decision clock")
    exact(decision_frame.G_deployable_cap.iloc[0], last["G_cap"], "opening decision G")
    reserve = sum(D(str(t["limit"])) * t["shares"] * D("1.0035") for t in ledger["tickets"]
                  if t["date"] == OPEN and t["side"] == "BUY" and t["status"] != "DEFERRED")
    exact(reserve, last["reserved_buying_power"], "opening historical reserve")
    for row in frame.loc[frame.close.gt(0)].itertuples():
        check(book.mark_dates[row.code] == OPEN, "opening market mark date")
        exact(book.marks[row.code], row.close, "opening market mark")
    for name in JOURNALS:
        setattr(book, journal_attr(name), deepcopy(ledger[name]))
    return {"checkpoint_sha256": fingerprint(ledger["checkpoint"]), "through": OPEN,
            "holdings": book.shares(), "bank": book.bank, "pending": book.pending,
            "historical_reserve": reserve, "nav": last["nav"], "lots": len(book.wallet["lots"]),
            "journal_rows": {name: len(ledger[name]) for name in (*JOURNALS, "decisions")},
            "not_serialized": "historical intent-clip diagnostic rows; absent from predecessor variant artifacts"}


def load_ledgers():
    source = read(PRIOR / "EVIDENCE/factorial-summary.json")["accounts"]
    controls, _, _, _ = archive_cases()
    ledgers, receipts = {}, {}
    for account, reference in source.items():
        for version in VERSIONS:
            for cell in CELLS:
                k = account, version, cell
                ref = reference[version]["cases"][cell]
                if cell == "00":
                    ledgers[k] = controls[account]
                else:
                    receipt = ref["artifact"]
                    ledgers[k] = pinned_json(PRIOR / "EVIDENCE" / receipt["file"], receipt)
                    receipts[k] = receipt
                expected = 1948 if ref["full_window"] == "EVALUATED" else 1631
                check(len(ledgers[k]["daily"]) == expected, f"predecessor length {k}")
    return ledgers, receipts


def pre_screen(c):
    known, actual, events, cash, joint = c["environment"]
    dates = c["dates"]
    index = dates.index(OPEN)
    suffix = dates[index+1:]
    check(len(suffix) == 317 and suffix[0] == EX and suffix[-1] == END, "continuation calendar")
    rows = []
    for signal, day in zip(dates[index:-1], suffix, strict=True):
        routes = {v: (day, v) in c["checked"] for v in ("TWSE", "TPEx")}
        rows.append(dict(day=day, signal=signal, routes=routes, preannounced_restrictions=len(known[day]),
                         actual_restrictions=len(actual[day]), evaluated=signal in c["ready"],
                         risk_only=signal in c["outage"],
                         unadmitted_events=sorted(set(events[day]) - cash[day].keys() - joint[day].keys())))
    return rows


def install_event(context, evidence):
    """Admit only hash-verified, prior-known terms and dated amendments."""
    events, joint = context["environment"][2], context["environment"][4]
    event = events[EX][ISSUE]
    term = evidence["initial"]
    check(event["sha256"] == term["source_sha256"] and term["ex"] == EX
          and term["known_at"][:10] < EX < term["start"] <= term["end"]
          and D(term["strike"]) == D(str(event["strike"]))
          and abs(D(term["ratio"]) * 1000 - D(str(event["subscription_per_1000"]))) < D("1e-10"),
          "paid subscription terms")
    check(evidence["fraction_policy"] == "whole_shares_no_pooled_election",
          "fractional treatment must be verified")
    revisions = evidence["revisions"]
    check([r["known_at"] for r in revisions] == sorted({r["known_at"] for r in revisions}),
          "unique chronological revisions")
    for receipt in evidence["sources"]:
        path = TASK / "EVIDENCE" / receipt["file"]
        raw = gzip.decompress(path.read_bytes())
        check(digest(path) == receipt["gzip_sha256"] and sha256(raw).hexdigest() == receipt["sha256"],
              "issuer source bytes")
    check(term["notice_sha256"] in {r["sha256"] for r in evidence["sources"]}
          and all(r["sha256"] in {x["sha256"] for x in evidence["sources"]} for r in revisions),
          "all clocks bind archived primary evidence")
    joint[EX][ISSUE] = {name: term[name] for name in ("ex", "source_sha256", "ratio", "strike", "start", "end")}
    joint[EX][ISSUE]["credit_close"] = "9999-12-31"
    return revisions


def apply_revision(book, revisions, day, applied):
    option = book.options.get(ISSUE)
    if not option or option["ex"] != EX:
        return
    term = option["term"]
    for revision in revisions:
        clock = revision["known_at"]
        if clock[:10] >= day or clock in applied:
            continue
        changes = revision["changes"]
        check(changes.keys() <= {"end", "credit_close"}, "unauthorized term change")
        if "credit_close" in changes:
            check(day <= changes["credit_close"] and term["end"] < changes["credit_close"],
                  "paid custody knowledge must precede credit")
        if "end" in changes:
            check(term["start"] <= changes["end"] and clock[:10] <= term["end"],
                  "window amendment cannot reactivate a lapsed option")
        term.update(changes)
        applied[clock] = day


def restore_and_continue(c, ledgers, receipts, out, evidence):
    prescreen = pre_screen(c)
    write(out / "suffix-prescreen.json", prescreen)
    revisions = install_event(c, evidence) if evidence else []
    dates = c["dates"]
    opening_index = dates.index(OPEN)
    calendar = frames(ROOT, dates, first_index=opening_index-1)
    decision_day, decision_frame = next(calendar)
    signal, previous = next(calendar)
    check(signal == OPEN, "opening frame")
    arm, funding = ACCOUNT.split("/")
    books, traces, proof = {}, {}, {}
    for k, record in ledgers.items():
        if k[0] != ACCOUNT or len(record["daily"]) != 1631:
            continue
        book = MechanismBook(k[2], funding, arm, c["cell"], c["bindings"], c["settle"], c["policy"])
        proof[k] = restore(book, record, previous, decision_day, decision_frame) | {"predecessor_archive": receipts[k]}
        books[k] = book
        traces[k] = deepcopy(record["decisions"])
    check(set(books) == {(ACCOUNT, v, f) for v in VERSIONS for f in ("10", "11")}, "exact continuation scope")
    write(out / "opening-witness.json", {"/".join(k): row for k, row in proof.items()})
    baseline = ledgers[ACCOUNT, "retained", "00"]
    prior_days = {r["date"]: r for r in baseline["daily"]}
    prior_tickets = group(baseline["tickets"], "date")
    applied, rights_trace, stops = defaultdict(dict), defaultdict(list), {}
    for day, frame in calendar:
        if day > END or len(stops) == len(books):
            break
        check(previous.source_cutoff.eq("DATE_CLOSE").all()
              and previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), f"decision clock {day}")
        quotes = precision_quotes(day, frame.set_index("code")[QUOTES].to_dict("index"))
        for version in VERSIONS:
            phase, selected, sha, environment, gap = session(c, funding, version, day, signal)
            source = close_input(previous, selected)
            for factor in ("10", "11"):
                k = ACCOUNT, version, factor
                if k in stops:
                    continue
                book = books[k]
                apply_revision(book, revisions, day, applied[k])
                env = environment
                if evidence and day == EX:
                    # Each account mutates its own option terms on the later notice clocks.
                    env = (*environment[:4], dict(environment[4]) | {EX: deepcopy(environment[4][EX])})
                before = len(book.tickets)
                option_before = deepcopy(book.options.get(ISSUE))
                custody_before = deepcopy(book.custody.get(ISSUE))
                same_holdings = book.shares() == prior_days[signal]["holdings"]
                boundary = (dict(reason=gap) if gap else
                            append_day(book, phase, source, day, signal, frame, quotes, selected,
                                       sha, env, signal in c["outage"]))
                if boundary:
                    stops[k] = dict(day=day, signal=signal, **boundary)
                    print("/".join(k), stops[k], flush=True)
                    continue
                option_after = deepcopy(book.options.get(ISSUE))
                custody_after = deepcopy(book.custody.get(ISSUE))
                if any((option_before, option_after, custody_before, custody_after)):
                    fields = ("bank", "confirmed_preopen_buying_power", "reserved_buying_power", "nav", "G_cap")
                    rights_trace[k].append(dict(day=day, before=option_before, after=option_after,
                        custody_before=custody_before, custody_after=custody_after,
                        close={name: book.daily[-1][name] for name in fields}))
                fresh = canonical(book.tickets[before:])
                old = prior_tickets[day]
                fields = ("symbol", "side", "lot", "shares", "limit")
                orders = lambda rows: [tuple(t[f] for f in fields) + (t["status"] == "DEFERRED",) for t in rows]
                fills = lambda rows: [(t["symbol"], t["side"], t["lot"], t["filled"], t["price"])
                                      for t in rows if t["filled"]]
                traces[k].append(dict(day=day, signal=signal, **book.witness, same_opening_holdings=same_holdings,
                                      inherited_path_after_prior_fill_difference=any(r["fill_diff"] for r in traces[k]),
                                      order_diff=orders(fresh) != orders(old), fill_diff=fills(fresh) != fills(old)))
        previous, signal = frame, day
    output = {}
    for k, book in books.items():
        original = ledgers[k]
        updated = {}
        for name in JOURNALS:
            rows = canonical(getattr(book, journal_attr(name)))
            check(rows[:len(original[name])] == original[name], f"protected {name} for {k}")
            if k in stops:
                clock = "date" if name in ("daily", "tickets", "rights") else "observed_on" if name == "settlements" else "day"
                rows = [r for i, r in enumerate(rows) if i < len(original[name])
                        or r.get("observed_on", r.get(clock, "")) < stops[k]["day"]]
            updated[name] = rows
            setattr(book, journal_attr(name), deepcopy(rows))
        check(traces[k][:len(original["decisions"])] == original["decisions"], f"protected decisions {k}")
        update = updated | {"decisions": traces[k], "boundary": stops.get(k)}
        if k not in stops:
            check(book.daily[-1]["date"] == END, "incomplete calendar without recorded STOP")
            update["checkpoint"] = canonical(book.checkpoint())
        elif len(book.daily) == 1631:
            update["checkpoint"] = original["checkpoint"]
        summary = audit_summary(book, baseline, stops.get(k), traces[k])
        appended = len(book.daily) - 1631
        output["/".join(k)] = proof[k] | {
            "appended_days": appended, "summary": canonical(summary),
            "amendments_applied": applied[k], "rights_trace": rights_trace[k], "protected_prefix": "PASS",
            "new_archive": pack(out, k[1] + "-" + k[2], update) if appended else None,
        }
        ledgers[k] = update
    write(out / "continuation-receipts.json", output)
    return ledgers


def audit_suffix_funding(record, opening, calendar):
    """Independently re-post the four suffixes from the archived cash buckets."""
    zero = D(0)
    pending = {day: tuple(map(D, values)) for day, values in opening["pending"].items()}
    bank = D(opening["bank"])
    tickets = group(record["tickets"], "date")
    settlements = group(record["settlements"], "observed_on")
    elections = group(record["elections"], "day")
    dividends = group((r for r in record["rights"] if r["kind"] == "DIVIDEND_PAYMENT"), "observed_on")
    count, low_power, min_slack = 0, None, None
    for row in record["daily"][1631:]:
        day = row["date"]
        due = calendar[bisect_right(calendar, day) + 1]
        check(row["due"] == due, f"T+2 {day}")
        bank -= sum((D(r["cost"]) for r in elections[day] if r["result"] == "ELECT"), zero)
        earlier = {date: pending.pop(date) for date in sorted(pending) if date < day}
        before = [item for item in settlements[day] if item["phase"] == "BEFORE_OPEN"]
        closing = [item for item in settlements[day] if item["phase"] == "CLOSE"]
        check({item["date"] for item in before} == earlier.keys(), f"prior-due postings {day}")
        for item in before:
            credit, debit = earlier[item["date"]]
            exact(item["receivable"], credit, f"before-open receipt {day}")
            exact(item["payable"], debit, f"before-open payable {day}")
            exact(item["bank_before"], bank, f"before-open bank witness {day}")
            bank += credit - debit
            exact(item["bank_after"], bank, f"before-open posting {day}")
        bank += sum((D(r["amount"]) for r in dividends[day] if r["date"] < day), zero)
        exact(bank, row["bank_preopen"], f"preopen bank {day}")
        running, after_due = bank, []
        for date in sorted(pending.keys() | {due}):
            credit, debit = pending.get(date, (zero, zero))
            running += credit - debit
            if running < -D(".00001"):
                after_due = [zero]
                break
            if date >= due:
                after_due.append(running)
        power = max(zero, min(after_due))
        exact(power, row["confirmed_preopen_buying_power"], f"preopen funding {day}")
        slack = power - D(row["reserved_buying_power"])
        check(slack >= 0, f"reserved beyond available {day}")
        low_power = power if low_power is None else min(low_power, power)
        min_slack = slack if min_slack is None else min(min_slack, slack)
        credit, debit = pending.get(due, (zero, zero))
        positive = [t for t in tickets[day] if t["filled"]]
        for ticket in positive:
            check(ticket["due"] == due, f"fill T+2 {day}")
            count += 1
            gross = D(ticket["price"]) * ticket["filled"]
            if ticket["side"] == "BUY":
                debit += gross + D(ticket["fees"])
            else:
                credit += gross - D(ticket["fees"])
        if positive:
            pending[due] = credit, debit
        check([item["date"] for item in closing] == ([day] if day in pending else []), f"closing settlement {day}")
        if closing:
            credit, debit = pending.pop(day)
            item, = closing
            exact(item["receivable"], credit, f"closing receipt {day}")
            exact(item["payable"], debit, f"closing payable {day}")
            exact(item["bank_before"], bank, f"closing bank witness {day}")
            bank += credit - debit
            exact(item["bank_after"], bank, f"closing posting {day}")
        bank += sum((D(r["amount"]) for r in dividends[day] if r["date"] == day), zero)
        exact(bank, row["bank"], f"closing bank {day}")
        exact(sum((v[0] for v in pending.values()), zero), row["trade_receivable"], f"remaining credit {day}")
        exact(sum((v[1] for v in pending.values()), zero), row["trade_payable"], f"remaining debit {day}")
    return dict(checked_sessions=len(record["daily"]) - 1631, audited_fills=count,
                minimum_confirmed_preopen_power=low_power, minimum_unreserved_power=min_slack,
                closing_bank=bank, closing_pending=pending)


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("out", "runtime", "old", "overall", "raw-root"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--terms", type=Path)
    args = parser.parse_args()
    check(digest(REG) == REG_SHA, "preregistration changed")
    check(args.out.resolve().is_relative_to(ROOT / "DATA/local"), "local output directory required")
    args.out.mkdir(parents=True, exist_ok=True)
    ledgers, receipts = load_ledgers()
    c = input_context(args.runtime, args.old, args.overall, args.raw_root)
    restore_and_continue(c, ledgers, receipts, args.out, read(args.terms) if args.terms else None)


if __name__ == "__main__":
    main()
