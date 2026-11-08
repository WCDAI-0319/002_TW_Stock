"""Continue the saved funded research accounts under the pinned passive-delivery treatment."""

import argparse
from bisect import bisect_right
from collections import Counter
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import subprocess

import pandas as pd

from CODE.job5.common_ledger_batch import PRIOR, PRIOR_SHA, SAVED, restore
from CODE.job5.common_ledger_extension import (
    DELIVERY_POLICY, DELIVERY_SHA, RIGHTS_POLICY, RIGHTS_SHA, STOCK_POLICY, STOCK_SHA,
    TDCC, DeliveryBook, bind_basis, read_exact, require,
)
from CODE.job5.execution import ExecutionPolicy, Order
from CODE.job5.replay_v5_2049_distribution_continuation import CASH_SUPPLEMENT, DistributionBook
from CODE.job5.replay_v5_4976_rights_continuation import session
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, digest, read
from CODE.job5.replay_v5_preopen_35bps import MODELS, SPEC, TERMS, calendars, frames, market_actions, metrics, write
from CODE.job5.v5_preopen_execution import InputGap, LOT, ZERO, limit_at_close, money
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_metrics import _benchmark
from CODE.research.job4_rotation_replay import verified_sources
from tools.job_authority import markdown_contract


EVIDENCE = Path("RESULTS/JOB5-V5-T2-PASSIVE-DELIVERY-COMMON-LEDGER-20261109/EVIDENCE")
POLICY = EVIDENCE / "preregistered-passive-policy.json"
POLICY_SHA = "37383de56769109f33ae789e6696e3de9bff0faeedba8f730ff229c0788d230a"
PREVIOUS = DELIVERY_POLICY.with_name("common-ledger-extension.json")
CHECKPOINTS = Path("DATA/local/job5-v5-t2-common-ledger-final")
OUT = Path("DATA/local/job5-v5-t2-passive-delivery")
CASH_2018 = EVIDENCE / "admitted-cash-2018.json"
CASH_2018_SHA = "9674b9efcf62f02c2ca608c4048358773683385f9c686ee629475f0a2fc56caa"
AS_OF = "2017-09-06"
FIRST = "2017-09-07"
SCENARIOS = ("first_eligible", "delay_one_optional_session")


class PassiveBook(DeliveryBook):
    def __init__(self, *args, scenario, **kwargs):
        super().__init__(*args, **kwargs)
        self.scenario = scenario
        self.exit_only = set()

    def custody_value(self):
        return sum((money(self.marks[c]) * row["shares"] for c, row in self.credited.items()), ZERO)

    def allocation_cap(self, cap):
        if not self.credited:
            return cap
        ordinary = sum((money(self.marks[c]) * q for c, q in self.shares().items()), ZERO)
        nav = self.economic() + ordinary
        require(nav > ZERO, "NONPOSITIVE_CUSTODY_NAV")
        return max(0., cap - float(self.custody_value() / nav))

    def buy_block_reason(self, code):
        if code in self.credited:
            return "PASSIVE_SALE_ONLY_INSTRUMENT"
        if self.credited and len(self.shares().keys() | self.credited.keys()) > 15:
            return "PASSIVE_OVERFLOW_NEW_BUYS_DEFERRED"
        return None

    def remove_claim(self, code):
        if code == "4976":
            self.claim = ZERO
        else:
            self.stock_units, self.stock_mark = 0, ZERO

    def set_remaining_claim(self, code, shares):
        value = shares * money(self.marks[code])
        if code == "4976":
            self.claim = value
        else:
            self.stock_units, self.stock_mark = shares, value

    def delivery_lot(self, code, row):
        acquisition = money(self.deliveries[code]["basis"])
        return dict(
            lot_id=f"CORPORATE_ACTION::{row['kind']}::{row['credit_date']}::{self.name}::{code}",
            accepted=deepcopy(self.basis[code]), fill_date=row["credit_date"], quantity=row["shares"],
            cost_basis=float(acquisition or money(self.marks[code])), acquisition_cash_per_share=acquisition,
            current_pool="ACTIVATION", lifecycle_state="OPEN", delivered_instrument=row["kind"],
        )

    def release_to_wallet(self, signal, day):
        for code, row in sorted(self.credited.copy().items()):
            if row["credit_date"] >= day or code in self.exit_only:
                continue
            require(self.mark_dates.get(code) == signal, "DELIVERY_PRIOR_CLOSE_MARK_MISSING:" + code)
            if len(self.shares().keys() | {code}) > 15:
                self.exit_only.add(code)
                self.delivery_events.append(row | {"event": "PASSIVE_EXIT_ONLY", "date": day})
                continue
            before = self.economic() + sum(money(self.marks[c]) * q for c, q in self.shares().items())
            lot = self.delivery_lot(code, row)
            self.wallet["lots"].append(lot)
            self.known.setdefault(lot["accepted"]["identity"], lot["accepted"])
            self.remove_claim(code)
            self.released.add(code)
            del self.credited[code]
            after = self.economic() + sum(money(self.marks[c]) * q for c, q in self.shares().items())
            require(before == after, "DELIVERY_RECLASSIFICATION_NAV_MISMATCH:" + code)
            self.delivery_events.append(row | {"event": "ORDER_ELIGIBLE_PREOPEN", "date": day,
                                                "nav_before": before, "nav_after": after})

    def additional_sells(self, signal, day, fresh, excess, g_cap):
        ordinary = sum((money(self.marks[c]) * q for c, q in self.shares().items()), ZERO)
        nav = self.economic() + ordinary
        uncovered = max(ZERO, money(max(0., excess)),
                        self.custody_value() - money(g_cap) * nav)
        for code in sorted(self.credited.keys() & self.exit_only):
            row = self.credited[code]
            marked = row["shares"] * money(self.marks[code])
            forced = uncovered > Decimal(".00001")
            first = self.calendar[bisect_right(self.calendar, row["credit_date"])]
            delayed = self.scenario == SCENARIOS[1] and day == first and not forced
            block = ("PASSIVE_DELAY_SENSITIVITY" if delayed else None if code in fresh
                     else "STALE_OR_NONTRADABLE_PASSIVE_PRIOR_CLOSE")
            if not block:
                uncovered -= marked
            yield Order(code, "SELL", row["shares"], limit_at_close(fresh[code], "SELL") if not block else None,
                        LOT, forced=forced, preopen_block_reason=block)

    def execute(self, ready, quotes, events):
        # Stage custody only in the fill ledger. The native wallet never plans or ranks it.
        staged = {}
        for code in sorted(self.credited.keys() & self.exit_only):
            require(code not in self.shares(), "PASSIVE_CUSTODY_DUPLICATES_ORDINARY_WALLET:" + code)
            lot = self.delivery_lot(code, self.credited[code])
            staged[lot["lot_id"]] = (code, lot["quantity"])
            self.wallet["lots"].append(lot)
            self.remove_claim(code)
        fees, checks = super().execute(ready, quotes, events)
        remaining = {lot["lot_id"]: lot["quantity"] for lot in self.wallet["lots"] if lot["lot_id"] in staged}
        self.wallet["lots"][:] = [lot for lot in self.wallet["lots"] if lot["lot_id"] not in staged]
        for lot_id, (code, old) in staged.items():
            left = remaining.get(lot_id, 0)
            if old != left:
                self.delivery_events.append(dict(code=code, event="PASSIVE_SALE_FILL", date=ready["day"],
                                                 shares=old-left, residual=left, due=ready["due"]))
            if left:
                self.credited[code] = self.credited[code] | {"shares": left}
                self.set_remaining_claim(code, left)
            else:
                del self.credited[code]
                self.released.add(code)
        return fees, checks

    def preopen(self, frame, signal, day):
        # The predecessor's unknown-delivery guard is superseded only for the pinned 2049 date.
        return super(DistributionBook, self).preopen(frame, signal, day)

    def mark_claim(self, day, close):
        if "4976" in self.credited:
            self.claim = self.credited["4976"]["shares"] * close

    def close(self, ready, frame, fees, checks, cash_actions):
        super().close(ready, frame, fees, checks, cash_actions)
        self.recognize_delivery(ready["day"])
        for code, row in self.credited.items():
            row["mark"] = money(self.marks[code]) * row["shares"]
        holdings = self.shares()
        exposures = {code: money(self.marks[code]) * q for code, q in holdings.items()}
        for code, row in self.credited.items():
            exposures[code] = exposures.get(code, ZERO) + row["mark"]
        total = sum(exposures.values(), ZERO)
        ranked = sorted(exposures.values(), reverse=True)
        concentration = [amount / total for amount in ranked] if total else []
        self.daily[-1].update(
            ordinary_names=len(holdings), economic_names=len(exposures),
            custody={code: row.copy() for code, row in self.credited.items()},
            effective_holdings=1 / sum(w*w for w in concentration) if concentration else ZERO,
            top1_stock_weight=sum(concentration[:1], ZERO),
            top3_stock_weight=sum(concentration[:3], ZERO),
            economic_stock_fraction=total / self.daily[-1]["nav"],
            G_stock_residual=max(ZERO, total - money(ready["cap"]) * self.daily[-1]["nav"]),
            allocation_cap=ready["allocation_cap"],
        )


def load_saved(repo, name, preceding, prior):
    sources = dict(preceding["inputs_sha256"])
    path = CHECKPOINTS / f"{name}-extension.json"
    sources[path.as_posix()] = preceding["ledger_sha256"]
    rows = {p: read_exact(repo / p, sha, "SAVED_PREFIX_HASH_MISMATCH:" + p) for p, sha in sources.items()}
    prefix, segment = sorted((rows[p] for p in prior["inputs_sha256"]), key=lambda row: -len(row["daily"]))
    day165 = rows[(SAVED / f"{name}-extension.json").as_posix()]
    day166 = rows[path.as_posix()]
    pieces = [part["daily"] for part in (prefix, segment, day165, day166)]
    require([len(days) for days in pieces] == [148, 2, 15, 1], "SAVED_PREFIX_SESSION_MISMATCH")
    require(pieces[-1][-1] == preceding["last"], "SAVED_DAY_166_RECEIPT_MISMATCH")
    return sum(pieces, []), sources, day166["checkpoint"], bind_basis(prefix, segment)


def pack(account, last, next_day):
    facts = account.previous_facts.astype(object).where(account.previous_facts.notna(), None)
    return dict(
        last_close=last["date"], next_execution=next_day, bank=account.bank,
        wallet=account.wallet | {"cash": float(account.economic())}, pending_trade=account.pending,
        dividends=[dict(payment_date=d, symbol=c, amount=a) for (d,c),a in sorted(account.dividends.items())],
        marks=account.marks, mark_dates=account.mark_dates, promotions=account.promotions, known=account.known,
        previous_facts=facts.to_dict("records"), previous_cap=account.previous_cap,
        rights_4976=dict(eligible=account.eligible, whole=account.whole, paid=account.paid, mark=account.claim),
        distribution_2049=dict(whole_pending=account.stock_units, stock_mark=account.stock_mark,
                               fraction_cash_proxy=account.fraction_cash),
        custody=account.credited, released_deliveries=sorted(account.released), exit_only=sorted(account.exit_only),
    )


def opening(book, saved, receipt):
    require(saved["last_close"] == AS_OF and saved["next_execution"] == FIRST, "SAVED_166_CURSOR_MISMATCH")
    restore(book, saved, receipt, cursor=(AS_OF, FIRST))
    book.credited = {code: row | {"mark": money(row["mark"])} for code, row in saved["custody"].items()}
    book.released = set(saved["released_deliveries"])
    require(set(book.credited) == {"4976"} and not book.released, "SAVED_CUSTODY_IDENTITY_MISMATCH")
    require(book.credited["4976"]["shares"] == book.whole and
            book.credited["4976"]["mark"] == book.claim, "SAVED_CUSTODY_VALUE_MISMATCH")


def admitted_inputs(repo, config, previous, old, cash_extension):
    for path, oid in config["authority_blobs"].items():
        actual = subprocess.check_output(["git", "rev-parse", config["source_commit"] + ":" + path],
                                         cwd=repo, text=True).strip()
        require(actual == oid, "PINNED_AUTHORITY_BLOB_MISMATCH:" + path)
    policy = read_exact(repo / DELIVERY_POLICY, DELIVERY_SHA, "DELIVERY_POLICY_HASH", normalize=True)
    tdcc = read_exact(repo / TDCC, policy["tdcc_receipts_sha256"], "TDCC_HASH", normalize=True)
    delivery = policy["delivery"]
    require({row["row"][0]: row["query_date"].replace("/", "-") for row in tdcc} ==
            {c: row["date"] for c,row in delivery.items()}, "DELIVERY_SOURCE_MISMATCH")
    stock = read_exact(repo / STOCK_POLICY, STOCK_SHA, "STOCK_POLICY_HASH", normalize=True)
    rights = read_exact(repo / RIGHTS_POLICY, RIGHTS_SHA, "RIGHTS_POLICY_HASH", normalize=True)
    require(digest(repo / CASH_SUPPLEMENT, normalize=True) == old["cash_supplement_sha256"],
            "CASH_TERMS_HASH_MISMATCH")
    records, native, bindings, _ = verified_sources(repo)
    definition = read(repo / DEFINITION)
    case, = [r["cell"] for r in definition["protocol"]["cases"] if r["cell"]["identity"] == IDENTITY and r["cost_bps"] == 10]
    require(not definition["uses_2026_outcomes"] and not case["repeat"], "CONTROL_IDENTITY_MISMATCH")
    require(bindings[2017][1] == previous["book_sha256"], "PREVIOUS_BOOK_HASH_MISMATCH")
    for path, sha in bindings.values():
        require(digest(repo / path) == sha, "OPPORTUNITY_SOURCE_HASH_MISMATCH:" + str(path))
    dates, calendar = calendars(repo)
    exec_policy = ExecutionPolicy.from_spec(markdown_contract(repo / SPEC, "project-governance"), "JOB5")
    require((exec_policy.friction_bps_per_side, exec_policy.settlement_sessions, exec_policy.daily_ticket_target)
            == (35, 2, 15), "EXECUTION_POLICY_MISMATCH")
    actions, paths = market_actions(repo)
    for p in paths:
        require(digest(p, normalize=True) == old["market_actions_sha256"][p.relative_to(repo).as_posix()],
                "ACTION_SOURCE_HASH_MISMATCH")
    event_days = actions.groupby("event_date").code.agg(set).to_dict()
    cash = {}
    for r in read(repo / TERMS) + read(repo / CASH_SUPPLEMENT) + cash_extension:
        ex, code, pay = r["ex_date"], r["symbol"], r["payment_date"]
        day = cash.setdefault(ex, {})
        require(code in event_days.get(ex, set()) and ex < pay <= dates[-1]
                and money(r["gross_cash_per_share"]) > ZERO and code not in day,
                "INVALID_CASH_TERMS:" + code)
        day[code] = r
    book_args = (case, causal_exit_records(records), native, bindings, calendar, exec_policy, rights["issuer_terms"])
    return dates, event_days, cash, book_args, dict(distribution=stock, deliveries=delivery)


def restore_current_batch(book, repo, preceding, paths):
    receipt = preceding["scenarios"][book.scenario][book.name]
    path = OUT / f"{book.scenario}-{book.name}.json"
    sha = receipt["ledger_sha256"]
    ledger = read_exact(repo / path, sha, "IN_BATCH_PREFIX_HASH_MISMATCH")
    saved = ledger["checkpoint"]
    cursor = (receipt["last"]["date"], receipt["gap"]["date"])
    require(len(ledger["daily"]) == receipt["sessions"] and ledger["daily"][-1] == receipt["last"],
            "IN_BATCH_PREFIX_LENGTH_OR_CLOSE_MISMATCH")
    restore(book, saved, receipt, cursor=cursor)
    book.credited = {code: row | {"mark": money(row["mark"])} for code, row in saved["custody"].items()}
    book.released, book.exit_only = set(saved["released_deliveries"]), set(saved["exit_only"])
    for attr, key in (("daily", "daily"), ("tickets", "tickets"), ("settlements", "settlements"),
                      ("rights", "cash_rights"), ("delivery_events", "deliveries"), ("intent_changes", "intent_changes")):
        setattr(book, attr, ledger[key])
    return cursor, paths | {path.as_posix(): sha}


def run(repo, out, *, continue_cash=False):
    require(out.is_relative_to(repo / "DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    config = read_exact(repo / POLICY, POLICY_SHA, "PREREGISTRATION_HASH_MISMATCH", normalize=True)
    previous = read_exact(repo / PREVIOUS, config["source_receipt_sha256"], "PREVIOUS_RECEIPT_HASH", normalize=True)
    old = read_exact(repo / PRIOR, PRIOR_SHA, "PRIOR_RECEIPT_HASH", normalize=True)
    supplement = read_exact(repo / CASH_2018, CASH_2018_SHA, "CASH_2018_HASH", normalize=True) if continue_cash else None
    preceding = (read_exact(repo / OUT / "passive-delivery-summary.json", supplement["opening_receipt_sha256"],
                            "IN_BATCH_RECEIPT_HASH") if supplement else None)
    dates, event_days, cash, book_args, book_kw = admitted_inputs(
        repo, config, previous, old, supplement["events"] if supplement else [])
    accounts, histories, checksums, cursors = {}, {}, {}, {}
    for name in MODELS:
        receipt = previous["modes"][name]
        history, paths, saved, basis = load_saved(repo, name, receipt, old["modes"][name])
        histories[name] = history
        for scenario in SCENARIOS:
            book = PassiveBook(name, *book_args, **book_kw, basis=basis, scenario=scenario)
            opening(book, deepcopy(saved), receipt)
            key = (scenario, name)
            accounts[key] = book
            cursors[key], checksums[key] = (restore_current_batch(book, repo, preceding, paths)
                                           if preceding else ((AS_OF, FIRST), paths))
    first_date = min(date for date, _ in cursors.values())
    source = frames(repo, dates, first_index=dates.index(first_date))
    as_of, prior = next(source)
    require(as_of == first_date and all(dates[dates.index(a)+1] == b for a,b in cursors.values()),
            "SOURCE_CLOCK_MISMATCH")
    stopped = {}
    for day, frame in source:
        signal = prior.date.iloc[0].date().isoformat()
        for key, book in accounts.items():
            if key in stopped or day < cursors[key][1]:
                continue
            try:
                require(prior.source_cutoff.eq("DATE_CLOSE").all() and
                        prior.earliest_executable_date.eq(pd.Timestamp(day)).all(), "PRIOR_CLOSE_CLOCK_MISMATCH")
                action = event_days.get(day, set())
                cash_terms = cash.get(day, {})
                unknown = (book.shares().keys() | book.credited.keys()) & action
                unknown = (unknown - cash_terms.keys()) | (book.credited.keys() & action)
                require(not unknown, "HELD_CORPORATE_ACTION_TERMS:" + ",".join(sorted(unknown)))
                fields = ("wallet", "claim", "stock_units", "stock_mark", "credited", "released", "exit_only")
                before = {name: deepcopy(getattr(book, name)) for name in fields}
                event_count = len(book.delivery_events)
                known = set(book.known)
                try:
                    book.release_to_wallet(signal, day)
                    session(book, prior, frame, day, action, cash_terms)
                except InputGap:
                    for attr, value in before.items():
                        setattr(book, attr, value)
                    for added in set(book.known) - known:
                        del book.known[added]
                    del book.delivery_events[event_count:]
                    raise
            except InputGap as exc:
                stopped[key] = dict(date=day, field=str(exc), holdings=book.shares(),
                                    custody=book.credited, buying_power="UNKNOWN_AFTER_BOUNDARY")
        if len(stopped) == len(accounts):
            break
        prior = frame
    out.mkdir(parents=True)
    benchmark = _benchmark(repo, dates)
    common = min(len(book.daily) for book in accounts.values())
    result = dict(policy_sha256=POLICY_SHA, preserved_sessions=166, source_commit=config["source_commit"],
                  common_extension_sessions=common, uses_2026_outcomes=False, scenarios={})
    if supplement:
        result["cash_supplement_sha256"] = CASH_2018_SHA
        result["in_batch_opening_sha256"] = supplement["opening_receipt_sha256"]
    for (scenario, name), book in accounts.items():
        inputs = checksums[scenario, name]
        for path, sha in inputs.items():
            require(digest(repo / path) == sha, "PREFIX_BYTES_CHANGED:" + path)
        history = histories[name]
        last = book.daily[-1] if book.daily else history[-1]
        stop = stopped.get((scenario,name))
        ledger = dict(checkpoint=pack(book, last, stop["date"] if stop else None),
                      daily=book.daily, tickets=book.tickets, settlements=book.settlements,
                      cash_rights=book.rights, deliveries=book.delivery_events, intent_changes=book.intent_changes)
        sha = write(out / f"{scenario}-{name}.json", ledger)
        first = book.daily[0] if book.daily else None
        result["scenarios"].setdefault(scenario, {})[name] = dict(
            preserved_inputs_sha256=inputs, ledger_sha256=sha, sessions=len(book.daily),
            first=first, last=last, gap=stop, deliveries=book.delivery_events, cash_rights=book.rights,
            matched=metrics(history + book.daily[:common], benchmark),
            supported=metrics(history + book.daily, benchmark),
            ticket_counts=dict(Counter(ticket["status"] for ticket in book.tickets)),
            first_tickets=[row for row in book.tickets if row["date"] == FIRST],
            pending_trade=book.pending,
        )
    print(write(out / "passive-delivery-summary.json", result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--continue-cash", action="store_true")
    args = parser.parse_args()
    repo = args.repo.resolve()
    try:
        run(repo, (repo / args.out).resolve(), continue_cash=args.continue_cash)
    except InputGap as exc:
        print(f"STOP {exc}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
