"""Continue the paired 002 books from the published June 11 checkpoint."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from dataclasses import asdict
from decimal import Decimal as D
import gzip
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

import pandas as pd

from CODE.job5.bounded_checkpoint import load_journals
from CODE.job5.bounded_continuity import context, prepare_pair
from CODE.job5.bounded_execution import ContinuityBook
from CODE.job5.bounded_market import ROOT, cash_and_stock, precision_quotes, read_market
from CODE.job5.causal_industry_extension import close_input
from CODE.job5.execution import Order, plan_tickets
from CODE.job5.isolated_exit_clock import ExitClock, HeldClock
from CODE.job5.isolated_source_gate import check, digest, exact_pin
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.proxy_pair_replay import QUOTES, ARMS, MODELS
from CODE.job5.reference_outage_source import PRIOR, REG, rebuild_sources
from CODE.job5.replay_v5_preopen_35bps import frames, read, write
from CODE.job5.required_exit_continuation import required_order
from CODE.job5.v5_preopen_execution import InputGap, LOT, limit_at_close

OPEN, END = "2025-06-11", "2025-12-31"
VERSIONS = ("retained", "recovery_anchor")
REG_SHA = "195b8c4778dd091472e3020e842754188d1c483ac46f9caf7c5ce4103a9d04ee"
ZERO = D(0)


def fingerprint(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False)
    return sha256(raw.encode("ascii")).hexdigest()


def opening_archive(version, key, early):
    evidence = PRIOR / "EVIDENCE"
    suffix = "" if version == "retained" else "-recovery_anchor"
    audit = read(evidence / f"bounded-continuation-audit{suffix}.json")
    row = audit["reconciliation"]["/".join(key)]
    path = evidence / row["ledger"]
    raw = gzip.decompress(path.read_bytes())
    check(digest(path) == row["gzip_sha256"] and sha256(raw).hexdigest() == row["raw_sha256"],
          f"archived checkpoint integrity: {key}/{version}")
    tail = json.loads(raw)
    combined = {k: early[k] + tail[k] for k in ("daily", "tickets", "held_clock")}
    combined["archived_intent_changes"] = tail["intent_changes"]
    check(len(combined["daily"]) == 1808 and combined["daily"][-1]["date"] == OPEN
          and combined["daily"][0]["date"] == "2018-01-02", "opening prefix span")
    return tail, combined, row["raw_sha256"]


def restore(book, raw, last, frame):
    c = deepcopy(raw)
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
    book.stock_fractions = {(day, code): row | {"fraction": D(row["fraction"]), "value": D(row["value"])}
                            for day, code, row in c["stock_fractions"]}
    for row in book.options.values():
        row["value"] = D(row["value"])
    opening_digest = fingerprint(c)
    check(fingerprint(book.checkpoint()) == opening_digest, "opening checkpoint round trip")
    check(book.shares() == last["holdings"] and set(book.required) == {"5205"}, "opening G inventory")
    check(book.shares()["5205"] == (2000 if (book.arm, book.name) == (ARMS[0], MODELS[0]) else 1000),
          "opening 5205 quantity")
    exact(book.marks["5205"], "33.95", "opening 5205 mark")
    check(book.mark_dates["5205"] == OPEN, "opening 5205 mark date")
    for row in frame.loc[frame.close.gt(0)].itertuples():
        check(book.mark_dates[row.code] == OPEN, "opening archived mark clock")
        exact(book.marks[row.code], row.close, "opening archived mark")
    exact(book.bank, last["bank"], "opening cash")
    exact(book.economic(), last["economic_cash"], "opening economic cash")
    exact(sum(r for r, _ in book.pending.values()), last["trade_receivable"], "opening due credit")
    exact(sum(p for _, p in book.pending.values()), last["trade_payable"], "opening due debit")
    stocks = sum(D(str(book.marks[code])) * qty for code, qty in book.shares().items())
    exact(stocks, last["marked_holdings"], "opening held marks")
    exact(book.stock_claim_value(), last["nonspendable_stock_claim"], "opening stock claim")
    exact(sum(book.fractions.values()), last["nonspendable_fraction_claim"], "opening fraction")
    exact(stocks + book.economic() + book.stock_claim_value() + sum(book.fractions.values()), last["nav"],
          "opening net assets")
    exact(book.previous_cap, last["G_cap"], "opening fixed G cap")
    exact(last["reserved_buying_power"], 0, "opening buy reserve")
    check({lot["lot_id"]: lot["quantity"] for lot in book.wallet["lots"]}
          == {key: clock.lot_shares for key, clock in book.exit_clocks.items()}, "opening lot clock shares")
    check(sorted(key for key, clock in book.exit_clocks.items() if clock.pending_since)
          == last["candidate_exit_pending"], "opening Exit triggers")
    return opening_digest


class OutageBook(ContinuityBook):
    def __init__(self, *args):
        super().__init__(*args)
        self.outage = []

    def prepare_outage(self, frame, day, signal, known):
        self.prior_route_blocks = known
        self.events, self.records = {}, {}
        for code, row in sorted(self.options.items()):
            if row["state"] == "OPTION" and day > row["term"]["end"]:
                row.update(state="EXPIRED", value=ZERO)
                self.elections.append(dict(day=day, code=code, result="WINDOW_EXPIRED_UNELECTED"))
        cap = float(frame.G_deployable_cap.iloc[0])
        allocation_cap = self.allocation_cap(cap)
        inventory = self.shares()
        if cap == 0 and frame.G_state.eq("RED").all():
            for code in inventory:
                self.required.setdefault(code, day)
        released = self.released_lots(day)
        causal = Counter()
        for lot in self.wallet["lots"]:
            if lot["lot_id"] in released:
                causal[lot["accepted"]["code"]] += lot["quantity"]
        before_open, due, bank, power = self.preopen_funding(day)
        self.wallet["cash"] = float(self.economic())
        fresh = {row.code: self.marks[row.code] for row in frame.itertuples()
                 if row.observed_tradability_proxy and self.mark_dates.get(row.code) == signal
                 and row.code not in known}
        stocks = sum(D(str(self.marks[c])) * q for c, q in inventory.items())
        nav = stocks + self.economic() + self.stock_claim_value() + sum(self.fractions.values(), ZERO)
        needs = sum(D(str(self.marks[c])) * q for c, q in inventory.items() if c in self.required)
        excess = stocks + self.stock_claim_value() - D(str(cap)) * nav
        # A larger cap reduction would require an unsupported allocation rule.
        if cap and excess > needs * (1 - D(".0035") * D(str(cap))) + D(".00001"):
            raise InputGap(f"OUTAGE_FIXED_G_REDUCTION_NOT_INDEPENDENTLY_DEFINED {signal}/{day}")
        reasons, intents, orders = {}, {}, []
        for code, opened in sorted(self.required.items()):
            blocked = ("PREANNOUNCED_ROUTE_RESTRICTION" if code in known
                       else "STALE_PRIOR_CLOSE" if code not in fresh else None)
            orders.append(required_order(code, inventory[code], fresh.get(code), blocked))
            reasons[code] = "G_REQUIRED_EXIT_CARRY"
            intents[code] = dict(shares=inventory[code], opened=opened, block=blocked,
                                 last_mark=self.marks[code], mark_date=self.mark_dates[code],
                                 eligible_prior_close=fresh.get(code))
        for code in sorted(causal.keys() - self.required.keys()):
            blocked = ("PREANNOUNCED_ROUTE_RESTRICTION" if code in known
                       else "STALE_PRIOR_CLOSE" if code not in fresh else None)
            orders.append(Order(code, "SELL", causal[code],
                                None if blocked else limit_at_close(fresh[code], "SELL"), LOT,
                                preopen_block_reason=blocked))
            reasons[code] = "EXIT"
        return dict(day=day, signal=signal, due=due, power=power, cap=cap, allocation_cap=allocation_cap,
                    plan=plan_tickets(self.policy, orders, power), accepted={}, released=released, choices={},
                    facts=None, reasons=reasons, pools={}, promotion_codes=set(), routing="REFERENCE_OUTAGE_RISK_ONLY",
                    bank_before=bank, before_open=before_open, prior_marks=fresh, required_intent=intents,
                    freeze_held_epoch=True)

    def finish_session(self, ready, frame, quotes, events, cash, joint, restricted):
        before = self.held_clock
        super().finish_session(ready, frame, quotes, events, cash, joint, restricted)
        if ready.get("freeze_held_epoch"):
            check(before == self.held_clock, "outage advanced the held-only clock")
            self.outage.append(dict(day=ready["day"], signal=ready["signal"],
                                    reference="UNEVALUATED_BENCHMARK_SUSPENDED", merged="UNKNOWN",
                                    held_before=asdict(before), held_after=asdict(self.held_clock),
                                    required=ready["required_intent"], released_lots=sorted(ready["released"])))

    def record_funding_clip(self, day, code, requested, count, limit, cash_before_buy):
        super().record_funding_clip(day, code, requested, count, limit, cash_before_buy)
        self.intent_changes[-1]["cash_before_buy"] = cash_before_buy

    def journal(self):
        return dict(daily=self.daily, tickets=self.tickets, settlements=self.settlements, rights=self.rights,
                    deliveries=self.deliveries, held_clock=self.held_journal, residuals=self.residuals,
                    intent_changes=self.intent_changes, elections=self.elections, pending=self.pending,
                    checkpoint=self.checkpoint(), outage=self.outage)


def continue_version(version, winners, ready, calendar, tape, environment, previous, policy_context, reg):
    cell, policy, settlement, bindings = policy_context
    known, actual, events, checked, cash, joint = environment
    books, prefix, start = {}, {}, {}
    for key, early in previous.items():
        ledger, prefix[key], archived = opening_archive(version, key, early)
        book = books[key] = OutageBook(key[1], key[0], cell, bindings, settlement, policy)
        state = restore(book, ledger["checkpoint"], ledger["daily"][-1], tape[OPEN])
        if key[0] == "held250-rule":
            check(book.held_clock.epoch == len(prefix[key]["held_clock"])
                  and book.held_clock.reset == prefix[key]["held_clock"][-1]["reset"], "opening held epoch")
        start[key] = dict(fingerprint=state, prefix_sha256=archived, state=ledger["checkpoint"])
    boundary = {}
    for signal, day in zip(calendar, calendar[1:]):
        prior, market = tape[signal], tape[day]
        check(prior.source_cutoff.eq("DATE_CLOSE").all()
              and prior.earliest_executable_date.eq(pd.Timestamp(day)).all(), "prior-close execution clock")
        outage = signal in reg["suspended_closes"]
        chosen = winners.get(signal, {})
        for mode in MODELS:
            if mode in boundary:
                continue
            pair = {key: books[key] for key in books if key[1] == mode}
            missing = {"/".join(key): {c: n for c, n in book.shares().items() if c in events[day]
                                      and c not in cash[day] and c not in joint[day]} for key, book in pair.items()}
            if any(missing.values()):
                boundary[mode] = dict(day=day, reason="HELD_RIGHTS_NOT_ADMITTED",
                                      holdings=missing, source={c: events[day][c] for m in missing.values() for c in m})
                continue
            if not all((day, venue) in checked for venue in ("TWSE", "TPEx")) or (not outage and signal not in ready):
                boundary[mode] = dict(day=day, signal=signal, reason="ROUTE_OR_DECISION_SOURCE_NOT_ADMITTED")
                continue
            quotes = precision_quotes(day, market.set_index("code")[QUOTES].to_dict("index"))
            if outage:
                try:
                    plans = {}
                    for key, book in pair.items():
                        book.validate_day(day, market, joint[day])
                        plans[key] = book.prepare_outage(prior, day, signal, known[day])
                except InputGap as exc:
                    boundary[mode] = dict(day=day, reason=str(exc))
                    continue
            else:
                source_id = fingerprint({"signal": signal, "selected": chosen})
                plans, stop = prepare_pair(pair, close_input(prior, chosen), day, signal,
                                           chosen, source_id, known[day], joint[day])
                if stop:
                    boundary[mode] = stop
                    continue
            for key, book in pair.items():
                book.finish_session(plans[key], market, quotes, set(events[day]), list(cash[day].values()),
                                    joint[day], actual[day])
    return books, prefix, start, boundary


def run(out, runtime, old, overall, raw_root):
    check(exact_pin(REG, REG_SHA), "preregistration drift")
    reg = read(REG)
    cell, policy, dates, settle, bindings = context()
    winners, ready, source = rebuild_sources(raw_root, runtime)
    known, actual, events, checked, _ = read_market(runtime, old, overall, dates)
    cash, joint = cash_and_stock(runtime, old, overall, events)
    _, prefix = load_journals()
    calendar = dates[dates.index(OPEN):]
    tape = dict(frames(ROOT, dates, first_index=dates.index(OPEN)))
    check(list(tape) == calendar and len(calendar) == 141 and calendar[-1] == END, "tail market calendar")
    report = {}
    environment = known, actual, events, checked, cash, joint
    policy_context = cell, policy, settle, bindings
    for version in VERSIONS:
        books, earlier, start, boundary = continue_version(version, winners[version], ready, calendar, tape,
                                                           environment, prefix, policy_context, reg)
        from CODE.job5.reference_outage_audit import audit_version, compare_versions
        report[version] = audit_version(out, version, books, earlier, start, boundary, tape, calendar, settle,
                                        environment, winners[version], ready, reg)
        print(version, boundary, {"/".join(k): len(b.daily) for k, b in books.items()}, flush=True)
    write(out / "outage-study.json", dict(preregistration_sha256=REG_SHA, source=source, versions=report,
                                        version_comparison=compare_versions(report, out),
                                        uses_2026_outcomes=False, formal="UNKNOWN"))


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("out", "runtime", "old-runtime", "overall-runtime", "raw-root"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    check(args.out.resolve().is_relative_to(ROOT / "DATA/local"), "replay output outside DATA/local")
    args.out.mkdir(exist_ok=True)
    run(args.out, args.runtime, args.old_runtime, args.overall_runtime, args.raw_root)


if __name__ == "__main__":
    main()
