"""Resume the four required-exit ledgers and run a separate fixed-G recovery comparison."""

import argparse
from collections import defaultdict
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
import subprocess

import pandas as pd

from CODE.job5.execution import Order, plan_tickets
from CODE.job5.mixed_rights_continuation import MixedBook
from CODE.job5.required_exit_continuation import (
    AS_OF, FIRST, LIQUIDITY_SHA, MIXED_ROOT, OPENING_CODE, OUT, POLICY_SHA, ROOT as PREVIOUS,
    RequiredExitBook, read_exact, required_order, restore_books, restore_progress, source_context, tpex_months,
)
from CODE.job5.replay_v5_4976_rights_continuation import require, session
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import frames, metrics, write
from CODE.job5.passive_delivery_continuation import pack
from CODE.job5.v5_preopen_execution import InputGap, LOT, ZERO, limit_at_close, money
from CODE.research.job4_rotation_metrics import _benchmark


ROOT = Path("RESULTS/JOB5-V5-T2-TRADING-RESUMPTION-COMMON-LEDGER-20261109/EVIDENCE")
PREVIOUS_LEDGER = OUT.with_name(OUT.name + "-suspension")
BASE_INCREMENT = Path("DATA/local/job5-v5-t2-trading-resumption")
RECOVERY_INCREMENT = Path("DATA/local/job5-v5-t2-recovery-sensitivity")
HELD_EVENTS_SHA256 = "b745ca0301c9b728526a51b9a31c2de071c13bec228c3204d5fb1e8a6ebeec6f"
POLICY_SHA256 = "89b931c904e3cd64de3b6309d98c7687981d365d63c48d4f3dd803bf787023b8"
CASH_BATCH_SHA256 = "0fb6d41409831dbd9650e5acb86c0900266cc48c9e513d03c0bf6d4d0fdc6e13"
RECOVERY_COVERAGE = "2019-12-31"


def exact_quote(row):
    if row is None or not int(row[8].replace(",", "")):
        return None
    return dict(open=money(row[4]), high=money(row[5]), low=money(row[6]), close=money(row[2]),
                volume=int(row[8].replace(",", "")))


class ResumptionBook(RequiredExitBook):
    def __init__(self, *args, market, restricted, **kwargs):
        super().__init__(*args, **kwargs)
        self.market = tpex_months(market)
        self.exact_market = {day: exact_quote(data["rows"][0] if data["rows"] else None)
                             for day, data in market["exact_daily"].items() if "rows" in data}
        self.restriction = restricted
        self.disposal = market["disposal"]["entries"]
        self.venue_events = []
        self.rights_market = {}

    def preopen(self, frame, signal, day):
        ready = super().preopen(frame, signal, day)
        intent = ready.get("required_intent", {}).get(OPENING_CODE)
        if intent is None:
            return ready
        restricted = self.restriction["first"] <= day <= self.restriction["last"]
        if day == self.restriction["halt"]:
            reason = "DOCUMENTED_SUSPENSION"
        elif restricted:
            reason = "SELL_BROKER_PRECOLLECTION_NOT_VERIFIED"
        elif any(r["start"] <= day <= r["through"] for r in self.disposal):
            reason = "SPECIAL_MATCHING_ROUTE_NOT_VERIFIED"
        elif signal != intent["mark_date"]:
            reason = "NO_EXECUTABLE_PREVIOUS_CLOSE"
        else:
            require(day in self.exact_market, "ORDINARY_3219_EXACT_EXECUTION_TAPE_REQUIRED")
            reason = None
        order = required_order(OPENING_CODE, intent["required_shares"], intent["mark"], reason)
        plan = plan_tickets(self.policy, [order], ready["power"])
        # The restored four accounts hold only 3219 while the original exit is outstanding.
        require(set(ready["required_intent"]) == {OPENING_CODE}, "UNEXPECTED_ADDITIONAL_ORDERS_DURING_3219_RESUMPTION")
        intent.update(preopen_block=reason, order_reference_date=None if reason else signal,
                      order_reference=None if reason else intent["mark"])
        if reason is None:
            ready["prior_marks"][OPENING_CODE] = intent["mark"]
        self.venue_events.append(dict(date=day, preopen_status=reason or "ORDINARY_BOARD_ORDER_ELIGIBLE",
                                      reference_date=intent["order_reference_date"], reference=intent["order_reference"],
                                      held_shares=intent["required_shares"]))
        return ready | {"plan": plan}

    def validate_close(self, frame):
        close = super().validate_close(frame)
        day = frame.date.iloc[0].date().isoformat()
        if OPENING_CODE not in self.shares():
            return close
        require(day in self.market, "OFFICIAL_3219_MARK_MISSING")
        official = self.market[day]
        if day in self.exact_market:
            exact = self.exact_market[day]
            require((exact is None and official["close"] is None) or
                    (exact is not None and official["close"] == exact["close"]),
                    "3219_DAILY_MONTHLY_MARK_CONFLICT")
        return close

    def mark(self, frame, day):
        if OPENING_CODE not in self.exit_opened:
            return super().mark(frame, day)
        super().mark(frame.loc[~frame.code.eq(OPENING_CODE)], day)
        quote = self.market[day]["close"]
        if quote is not None:
            self.marks[OPENING_CODE], self.mark_dates[OPENING_CODE] = float(quote), day

    def execute(self, ready, quotes, events):
        if OPENING_CODE in ready.get("required_intent", {}):
            if ready["required_intent"][OPENING_CODE]["preopen_block"] is None:
                quote = self.exact_market[ready["day"]]
                quotes = quotes | {OPENING_CODE: quote}
        if ready["day"] in self.rights_market:
            quotes = quotes | {"2641": self.rights_market[ready["day"]]}
        return super().execute(ready, quotes, events)


class RecoveryBook(RequiredExitBook):
    """Research-only headroom sensitivity, preserving the incumbent G clock."""

    def preopen(self, frame, signal, day):
        ready = self.required_preopen(frame, signal, day, carry_other_inventory=True)
        if not ready.get("required_intent") or not ready["cap"]:
            return ready
        intent = ready["required_intent"]
        inventory_value = sum((q * money(self.marks[c]) for c, q in self.shares().items()), ZERO)
        nav = self.economic() + inventory_value
        preopen_exposure = inventory_value + self.custody_value()
        headroom = max(ZERO, nav * money(ready["cap"]) - preopen_exposure)
        if not headroom:
            return ready | {"recovery_headroom": ZERO}
        proposal = MixedBook.preopen(self, frame, signal, day)
        base = ready["plan"]
        base_symbols = set(intent)
        by_symbol = {}
        for ticket in (*proposal["plan"].tickets,
                       *(t for t, why in proposal["plan"].deferred
                         if why in {"G_EXIT_PRIORITY", "TICKET_TARGET", "CONFIRMED_BUYING_POWER"})):
            if ticket.symbol in base_symbols:
                continue
            if ticket.symbol not in by_symbol:
                by_symbol[ticket.symbol] = (ticket, 0)
            by_symbol[ticket.symbol] = (by_symbol[ticket.symbol][0], by_symbol[ticket.symbol][1] + ticket.shares)
        usable = []
        limit_room = self.policy.daily_ticket_target - len(base.tickets)
        budget = min(ready["power"], headroom)
        original_budget = budget
        for ticket, amount in by_symbol.values():
            # Additional G reductions retain priority even in the recovery arm.
            if ticket.forced:
                usable.append(Order(ticket.symbol, "SELL", amount, ticket.limit, LOT, forced=True))
                limit_room -= int(amount >= LOT) + int(amount % LOT != 0)
                continue
            if limit_room <= 0:
                continue
            if ticket.side == "BUY":
                unit = ticket.limit + self.policy.fee(ticket.limit)
                amount = min(amount, int(budget // unit))
                if not amount:
                    continue
            if limit_room == 1 and amount >= LOT:
                amount = amount // LOT * LOT
            limit_room -= int(amount >= LOT) + int(amount % LOT != 0)
            if ticket.side == "BUY":
                budget -= unit * amount
            usable.append(Order(ticket.symbol, ticket.side, amount, ticket.limit, LOT))
        additional = plan_tickets(self.policy, usable, original_budget)
        forced = tuple(t for t in additional.tickets if t.forced)
        discretionary = tuple(t for t in additional.tickets if not t.forced)
        plan = replace(base, tickets=base.tickets + forced + discretionary, deferred=base.deferred + additional.deferred,
                       required_g_tickets=base.required_g_tickets + additional.required_g_tickets,
                       reserved_buying_power=additional.reserved_buying_power)
        return ready | dict(plan=plan, accepted=proposal["accepted"], choices=proposal["choices"],
                            pools=proposal["pools"], promotion_codes=proposal["promotion_codes"],
                            reasons=proposal["reasons"] | ready["reasons"],
                            prior_marks=proposal["prior_marks"] | ready["prior_marks"],
                            routing="FIXED_G_REENTRY_WHILE_EXIT_OPEN", recovery_headroom=headroom,
                            recovery_preopen_exposure=preopen_exposure, recovery_preopen_nav=nav)

    def close(self, ready, frame, fees, checks, cash_actions):
        super().close(ready, frame, fees, checks, cash_actions)
        self.daily[-1]["recovery_headroom"] = ready.get("recovery_headroom")
        self.daily[-1]["recovery_preopen_exposure"] = ready.get("recovery_preopen_exposure")
        self.daily[-1]["recovery_preopen_nav"] = ready.get("recovery_preopen_nav")


def validated_policy(repo):
    policy = read_exact(repo / ROOT / "preregistered-resumption-policy.json", POLICY_SHA256, "RESUMPTION_POLICY_HASH",
                        normalize=True)
    for path, sha in policy["authority_blobs"].items():
        actual = subprocess.check_output(["git", "rev-parse", policy["previous_source"] + ":" + path],
                                         cwd=repo, text=True).strip()
        require(actual == sha, "RESUMPTION_AUTHORITY_BLOB:" + path)
    market = read_exact(repo / ROOT / "3219-resumption-sources.json", policy["market_sha256"], "RESUMPTION_MARKET_HASH",
                        normalize=True)
    return policy, market


def open_books(repo, policy, market, recovery, *, baseline_type=ResumptionBook):
    old = read_exact(repo / PREVIOUS / "preregistered-required-exit-policy.json", POLICY_SHA,
                     "PREVIOUS_REQUIRED_EXIT_POLICY", normalize=True)
    prior = read_exact(repo / MIXED_ROOT / "mixed-rights-summary.json", old["previous_574_summary_sha256"],
                       "PREFIX_574_RECEIPT", normalize=True)
    context, pre166, rights, extra = source_context(repo, [])
    dates, event_days, cash, args, kwargs = context
    otc = defaultdict(set)
    if recovery:
        source = read_exact(repo / PREVIOUS / "3219-tpex-liquidity.json", old["tpex_market_sha256"],
                            "RECOVERY_3219_SOURCE", normalize=True)
        supplement = read_exact(repo / PREVIOUS / "liquidity-and-otc-supplement.json", LIQUIDITY_SHA,
                                "RECOVERY_OTC_SOURCE", normalize=True)
        for r in supplement["tpex_rights_rows"]:
            otc[r["date"]].add(r["symbol"])
        config = dict(tpex=tpex_months(source), allow_rounded_volume=True)
        cls = RecoveryBook
    else:
        for table in market["otc_events"]:
            for date, symbol in table["date_symbol"]:
                otc[date].add(symbol)
        config = dict(tpex={}, market=market, restricted=policy["restricted"])
        cls = baseline_type
    books, history, inputs = restore_books(repo, prior, pre166, rights, args, kwargs | extra, config,
                                           book_type=cls)
    baseline = read_exact(repo / PREVIOUS / "required-exit-summary.json", policy["previous_summary_sha256"],
                          "PREFIX_888_RECEIPT", normalize=True)
    if recovery:
        for name, row in baseline["paths"].items():
            path = PREVIOUS_LEDGER / (name + ".json")
            read_exact(repo / path, row["ledger_sha256"], "COMPARISON_BASELINE_HASH")
            inputs[name][path.as_posix()] = row["ledger_sha256"]
        start, first = AS_OF, FIRST
    else:
        restore_progress(repo, books, inputs, baseline, PREVIOUS_LEDGER)
        for name, book in books.items():
            history[name] = history[name] + book.daily
            require(len(history[name]) == 888 and history[name][-1]["date"] == policy["previous_close"],
                    "PRESERVED_888_SESSION_CLOCK")
            for attr in ("daily", "tickets", "settlements", "rights", "delivery_events", "rights_journal", "exit_events"):
                setattr(book, attr, [])
        start, first = policy["previous_close"], policy["first"]
    return books, history, inputs, baseline, dates, event_days, otc, cash, start, first


def load_event_supplement(repo, books, inputs, dates, event_days, otc, cash, recovery, cash_batch):
    extra = read_exact(repo / ROOT / "held-events-supplement.json", HELD_EVENTS_SHA256, "HELD_EVENTS_HASH",
                       normalize=True)
    location = RECOVERY_INCREMENT if recovery else BASE_INCREMENT
    side = "prior_recovery" if recovery else "prior_baseline"
    additional_cash = []
    if cash_batch:
        batch = read_exact(repo / ROOT / "cash-event-batch.json", CASH_BATCH_SHA256, "CASH_BATCH_HASH", normalize=True)
        location = Path("DATA/local/job5-v5-t2-" + ("recovery" if recovery else "trading-resumption") + "-held-events")
        expected = batch[side]
        additional_cash = [r for r in batch["cash"] if (r["ex_date"] < "2020-01-01") == recovery]
    else:
        expected = extra[side]
    stage = read_exact(repo / location / "resumption-summary.json", expected, "RESUMPTION_INCREMENT_HASH")
    converted = {"paths": {name: row | {"gap": row["stop"]} for name, row in stage["paths"].items()}}
    cursors = restore_progress(repo, books, inputs, converted, location)
    if recovery:
        additional_cash = extra["cash"] + additional_cash
    for action in additional_cash:
        day, code = action["ex_date"], action["symbol"]
        require(code in event_days.get(day, set()) | otc.get(day, set()), "CASH_TERMS_MISSING_EVENT:" + code)
        cash.setdefault(day, {})[code] = action
    if not recovery:
        terms = extra["subscription"]
        code, day = terms["code"], terms["ex"]
        exact = {d: exact_quote(v["row"]) for d, v in extra["tape"].items()}
        require(code == "2641" and money(terms["cum_close"]) == exact[dates[dates.index(day) - 1]]["close"],
                "SUBSCRIPTION_TERMS_AND_CUM_CLOSE_MISMATCH")
        for name, book in books.items():
            r = stage["paths"][name]
            ledger = read_exact(repo / location / (name + ".json"), r["ledger_sha256"], "VENUE_JOURNAL_HASH")
            book.venue_events = ledger["venue_events"]
            book.rights_market = exact
            book.joint_terms = book.joint_terms | {code: terms}
            book.tape = book.tape | {code: {d: {"close": q["close"]} for d, q in exact.items()}}
    for name, book in books.items():
        r = stage["paths"][name]
        ledger = read_exact(repo / location / (name + ".json"), r["ledger_sha256"], "INTENT_JOURNAL_HASH")
        book.intent_changes = ledger["intent_changes"]
    return cursors


def run(repo, out, recovery, supplement=False, cash_batch=False):
    require(out.is_relative_to(repo / "DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    policy, market = validated_policy(repo)
    books, history, inputs, baseline, dates, event_days, otc, cash, start, first = open_books(repo, policy, market, recovery)
    cursors = {name: (start, first) for name in books}
    if supplement:
        cursors = load_event_supplement(repo, books, inputs, dates, event_days, otc, cash, recovery, cash_batch)
        start = min(pair[0] for pair in cursors.values())
        first = dates[dates.index(start) + 1]
    clock = {day: index for index, day in enumerate(dates)}
    source = frames(repo, dates, first_index=clock[start])
    require(dates[clock[start] + 1] == first, "RESUMPTION_OPENING_CLOCK")
    last, previous = next(source)
    require(last == start, "RESUMPTION_SOURCE_CLOCK")
    stops = {}
    for day, frame in source:
        signal = previous.date.iloc[0].date().isoformat()
        for name, book in books.items():
            if name in stops or day < cursors[name][1]:
                continue
            fields = ("wallet", "joint", "bank", "claim", "stock_units", "stock_mark", "credited", "released",
                      "exit_only", "exit_opened")
            before = {k: deepcopy(getattr(book, k)) for k in fields}
            journals = ("rights_journal", "delivery_events", "intent_changes")
            if not recovery:
                journals += ("venue_events",)
            sizes = {k: len(getattr(book, k)) for k in journals}
            known = set(book.known)
            try:
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "PRIOR_CLOCK")
                coverage = RECOVERY_COVERAGE if recovery else policy["event_coverage_through"]
                require(day <= coverage, "TPEx_HELD_ACTION_INVENTORY_COVERAGE_END")
                actions = event_days.get(day, set()) | otc.get(day, set())
                cash_terms = cash.get(day, {}).copy()
                for c, terms in book.joint_terms.items():
                    if c in actions and c in book.shares() and day == terms["ex"]:
                        cash_terms.setdefault(c, {"symbol": c})
                unknown = ((book.shares().keys() | book.credited.keys()) & actions) - cash_terms.keys()
                require(not unknown, "HELD_CORPORATE_ACTION_TERMS:" + ",".join(sorted(unknown)))
                book.release_to_wallet(signal, day)
                session(book, previous, frame, day, actions, cash_terms)
            except InputGap as exc:
                for field, value in before.items():
                    setattr(book, field, value)
                for field, size in sizes.items():
                    del getattr(book, field)[size:]
                for key in set(book.known) - known:
                    del book.known[key]
                stops[name] = dict(date=day, field=str(exc), holdings=book.shares(),
                                   open_required_exits=book.exit_opened.copy(), after_boundary_buying_power="UNKNOWN")
        if len(stops) == len(books):
            break
        previous = frame

    benchmark = _benchmark(repo, dates)
    common = min(len(b.daily) for b in books.values())
    result = dict(preserved_sessions=len(next(iter(history.values()))), common_new_sessions=common,
                  policy_sha256=POLICY_SHA256, market_sha256=policy["market_sha256"], recovery_sensitivity=recovery,
                  uses_2026_outcomes=False, paths={})
    if supplement:
        result["held_events_supplement_sha256"] = HELD_EVENTS_SHA256
    if cash_batch:
        result["cash_event_batch_sha256"] = CASH_BATCH_SHA256
    out.mkdir(parents=True)
    for name, book in books.items():
        for path, sha in inputs[name].items():
            require(digest(repo / path) == sha, "PRESERVED_PREFIX_CHANGED:" + path)
        end = book.daily[-1] if book.daily else history[name][-1]
        stop = stops.get(name)
        for event in book.exit_events:
            for row in event["symbols"].values():
                row["required_age_sessions"] = clock[event["date"]] - clock[row["opened"]] + 1
        checkpoint = pack(book, end, stop["date"] if stop else None) | dict(joint_rights=book.joint,
                                                                           exit_opened=book.exit_opened)
        ledger = dict(checkpoint=checkpoint, daily=book.daily, tickets=book.tickets, settlements=book.settlements,
                      cash_rights=book.rights, deliveries=book.delivery_events, rights_journal=book.rights_journal,
                      exit_events=book.exit_events, intent_changes=book.intent_changes,
                      venue_events=getattr(book, "venue_events", []))
        base_path = PREVIOUS_LEDGER / (name + ".json")
        reference = read_exact(repo / base_path, baseline["paths"][name]["ledger_sha256"], "MATCHED_BASELINE_HASH")
        matches = [x for x in reference["daily"] if x["date"] <= end["date"]]
        filled = next((t for t in book.tickets if t["side"] == "BUY" and t["filled"]), None)
        submitted = next((t for t in book.tickets if t["side"] == "BUY" and t["status"] != "DEFERRED"), None)
        matched = metrics(history[name] + book.daily[:common], benchmark)
        base_matched = metrics(history[name] + matches[:common], benchmark) if recovery else None
        result["paths"][name] = dict(new_sessions=len(book.daily), ledger_sha256=write(out / (name + ".json"), ledger),
                                     inputs_sha256=inputs[name], opening=history[name][-1], last=end, stop=stop,
                                     first=book.daily[0] if book.daily else None, matched=matched,
                                     supported=metrics(history[name] + book.daily, benchmark),
                                     matched_conservative=base_matched, first_filled_buy=filled,
                                     first_submitted_buy=submitted, ending_pending_trade=book.pending)
        if recovery and book.daily:
            first_row = book.daily[0]
            require({k: v for k, v in first_row.items() if not k.startswith("recovery_")} ==
                    {k: v for k, v in reference["daily"][0].items()} or
                    write_equivalence(first_row, reference["daily"][0]), "PRE_DIVERGENCE_SESSION_DIFFERS")
    print(write(out / "resumption-summary.json", result))


def write_equivalence(a, b):
    """Decimals in memory serialize to strings in the saved reference."""
    import json
    stripped = {key: value for key, value in a.items() if not key.startswith("recovery_")}
    return json.loads(json.dumps(stripped, default=str)) == b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--recovery", action="store_true")
    parser.add_argument("--supplement", action="store_true")
    parser.add_argument("--cash-batch", action="store_true")
    args = parser.parse_args()
    repo = Path.cwd()
    try:
        run(repo, (repo / args.out).resolve(), args.recovery, args.supplement or args.cash_batch, args.cash_batch)
    except InputGap as exc:
        print(f"STOP {exc}")
        raise SystemExit(2)
