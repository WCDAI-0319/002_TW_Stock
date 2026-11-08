"""Replay the common-ledger extension using admitted book-entry deliveries."""

import argparse
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

import pandas as pd

from CODE.job5.common_ledger_batch import FIRST, OPENING, OUT as BATCH_OUT, POLICY, POLICY_SHA, PRIOR, PRIOR_SHA, SAVED, restore
from CODE.job5.execution import ExecutionPolicy
from CODE.job5.replay_v5_2049_distribution_continuation import (
    CASH_SUPPLEMENT, DistributionBook, POLICY as STOCK_POLICY, POLICY_SHA as STOCK_SHA, read_exact,
)
from CODE.job5.replay_v5_4976_rights_continuation import POLICY as RIGHTS_POLICY, POLICY_SHA as RIGHTS_SHA, require, session
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, digest, read
from CODE.job5.replay_v5_preopen_35bps import MODELS, SPEC, TERMS, calendars, frames, market_actions, metrics, write
from CODE.job5.v5_preopen_execution import InputGap, ZERO
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_metrics import _benchmark
from CODE.research.job4_rotation_replay import verified_sources
from tools.job_authority import markdown_contract


DELIVERY_POLICY = POLICY.with_name("delivery-execution-policy.json")
DELIVERY_SHA = "13e83064c6864c70d24d1de2d976671982e14cab8f4e6c5152d0991476b1ebca"
TDCC = POLICY.with_name("tdcc-delivery-receipts.json")
OUT = BATCH_OUT.with_name("job5-v5-t2-common-ledger-extension")


class DeliveryBook(DistributionBook):
    def __init__(self, *args, deliveries, basis, **kwargs):
        super().__init__(*args, **kwargs)
        self.deliveries, self.basis = deliveries, basis
        self.credited = {}
        self.released = set()
        self.delivery_events = []

    def prepare_election(self, day, previous):
        require(self.paid, "4976_EXPECTED_PAID_SUBSCRIPTION_MISSING")

    def validate_close(self, frame):
        if self.stock_units:
            self.stock_close(frame)
        if "4976" not in self.released:
            return super().validate_close(frame)
        return ZERO

    def mark_claim(self, day, close):
        if "4976" not in self.released:
            super().mark_claim(day, close)

    def recognize_delivery(self, day):
        for code, terms in self.deliveries.items():
            if terms["date"] != day:
                continue
            shares = self.whole if code == "4976" else self.stock_units
            value = self.claim if code == "4976" else self.stock_mark
            require(shares > 0 and value > ZERO and self.mark_dates[code] == day,
                    "DELIVERY_CLOSING_MARK_OR_QUANTITY_MISSING:" + code)
            self.credited[code] = dict(
                code=code, credit_date=day, shares=shares, mark=value, kind=terms["kind"],
                source="TDCC_PUBLIC_BOOK_ENTRY_DATE", timing="MODELED_AFTER_CLOSE", buying_power=ZERO,
            )
            self.delivery_events.append(self.credited[code] | {"event": "CREDITED_TO_CUSTODY"})
        self.daily[-1]["credited_not_yet_orderable"] = sorted(self.credited)

    def release_to_wallet(self, signal, day):
        to_release = {code: row for code, row in self.credited.items() if row["credit_date"] < day}
        if not to_release:
            return
        require(len(set(self.shares()) | to_release.keys()) <= 15,
                "PASSIVE_DELIVERY_HOLDING_CAP_UNRESOLVED:" + ",".join(sorted(to_release)))
        require(all(self.mark_dates[code] == signal for code in to_release), "DELIVERY_PRIOR_CLOSE_MARK_MISSING")
        nav_before = self.economic() + sum(Decimal(str(self.marks[c]))*q for c,q in self.shares().items())
        for code, row in to_release.items():
            meta = deepcopy(self.basis[code])
            self.wallet["lots"].append(dict(
                lot_id=f"CORPORATE_ACTION::{row['kind']}::{row['credit_date']}::{self.name}::{code}",
                accepted=meta, fill_date=row["credit_date"], quantity=row["shares"],
                cost_basis=float(self.deliveries[code]["basis"]), current_pool="ACTIVATION",
                lifecycle_state="OPEN", delivered_instrument=row["kind"],
            ))
            self.known.setdefault(meta["identity"], meta)
            if code == "4976":
                self.claim = ZERO
            else:
                self.stock_mark, self.stock_units = ZERO, 0
            self.released.add(code)
            del self.credited[code]
            self.delivery_events.append(row | {"event": "ORDER_ELIGIBLE_PREOPEN", "date": day})
        nav_after = self.economic() + sum(Decimal(str(self.marks[c]))*q for c,q in self.shares().items())
        require(nav_after == nav_before, "DELIVERY_RECLASSIFICATION_NAV_MISMATCH")


def bind_basis(prefix, segment):
    result = {}
    for code, source in (("4976", prefix), ("2049", segment)):
        eligible = [lot for lot in source["remaining_lots"] if lot["accepted"]["code"] == code]
        require(eligible and all(lot["current_pool"] == lot["accepted"]["origin_pool"] == "ACTIVATION"
                                and lot["accepted"] == eligible[0]["accepted"] for lot in eligible),
                "DELIVERY_SOURCE_LOT_IDENTITY_MISSING:" + code)
        result[code] = eligible[0]["accepted"]
    return result


def run(repo, out):
    require(out.is_relative_to(repo / "DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    read_exact(repo / POLICY, POLICY_SHA, "BATCH_POLICY_SHA_MISMATCH", normalize=True)
    spec = read_exact(repo / DELIVERY_POLICY, DELIVERY_SHA, "DELIVERY_POLICY_SHA_MISMATCH", normalize=True)
    primary = read_exact(repo / TDCC, spec["tdcc_receipts_sha256"], "TDCC_SOURCE_SHA_MISMATCH", normalize=True)
    observed = {r["row"][0]: r["query_date"].replace("/", "-") for r in primary}
    delivery = spec["delivery"]
    require(observed == {c:r["date"] for c,r in delivery.items()}, "TDCC_DELIVERY_ROUTE_MISMATCH")
    prior = read_exact(repo / PRIOR, PRIOR_SHA, "165_SESSION_RECEIPT_SHA_MISMATCH", normalize=True)
    stock = read_exact(repo / STOCK_POLICY, STOCK_SHA, "2049_POLICY_SHA_MISMATCH", normalize=True)
    rights = read_exact(repo / RIGHTS_POLICY, RIGHTS_SHA, "4976_POLICY_SHA_MISMATCH", normalize=True)
    require(digest(repo / CASH_SUPPLEMENT, normalize=True) == prior["cash_supplement_sha256"],
            "OPENING_CASH_SOURCE_SHA_MISMATCH")
    definition = read(repo / DEFINITION)
    case, = [r["cell"] for r in definition["protocol"]["cases"] if r["cell"]["identity"] == IDENTITY and r["cost_bps"] == 10]
    require(not case["repeat"] and not definition["uses_2026_outcomes"], "SEALED_OR_DIFFERENT_CONTROL")
    records, events, bindings, _ = verified_sources(repo)
    records = causal_exit_records(records)
    partition, checksum = bindings[2017]
    require(digest(repo / partition) == checksum, "EXTENSION_BOOK_SHA_MISMATCH")
    dates, calendar = calendars(repo)
    source = frames(repo, dates, first_index=164)
    day, previous = next(source)
    require(day == OPENING and dates[165] == FIRST, "EXTENSION_OPENING_CLOCK_MISMATCH")
    execution = ExecutionPolicy.from_spec(markdown_contract(repo / SPEC, "project-governance"), "JOB5")
    require((execution.friction_bps_per_side, execution.settlement_sessions, execution.daily_ticket_target)
            == (35, 2, 15), "EXTENSION_EXECUTION_POLICY_MISMATCH")
    market, paths = market_actions(repo)
    for p in paths:
        require(digest(p, normalize=True) == prior["market_actions_sha256"][p.relative_to(repo).as_posix()],
                "EXTENSION_EVENT_SOURCE_SHA_MISMATCH")
    event_days = market.groupby("event_date").code.agg(set).to_dict()
    cash = {}
    for r in read(repo / TERMS) + read(repo / CASH_SUPPLEMENT):
        ex, code, pay = r["ex_date"], r["symbol"], r["payment_date"]
        bucket = cash.setdefault(ex, {})
        require(code in event_days.get(ex, set()) and ex < pay <= dates[-1]
                and Decimal(r["gross_cash_per_share"]) > ZERO and code not in bucket,
                "INVALID_CASH_DISTRIBUTION_BINDING:" + code)
        bucket[code] = r
    accounts, history, inputs = {}, {}, {}
    for name in MODELS:
        m = prior["modes"][name]
        preceding = {}
        for path, expected in m["inputs_sha256"].items():
            preceding[path] = read_exact(repo / path, expected, "SAVED_PREFIX_LEDGER_SHA_MISMATCH:" + path)
        prefix, segment = sorted(preceding.values(), key=lambda x: -len(x["daily"]))
        require((len(prefix["daily"]),len(segment["daily"])) == (148,2), "SAVED_PRECEDING_SESSION_COUNTS_MISMATCH")
        path = SAVED / f"{name}-extension.json"
        saved = read_exact(repo / path, m["ledger_sha256"], "SAVED_165_SESSION_LEDGER_SHA_MISMATCH:" + name)
        require(len(saved["daily"]) == 15, "SAVED_165_SESSION_COUNT_MISMATCH")
        inputs[name] = m["inputs_sha256"] | {path.as_posix():m["ledger_sha256"]}
        account = DeliveryBook(name, case, records, events, bindings, calendar, execution,
                               rights["issuer_terms"], distribution=stock, deliveries=delivery,
                               basis=bind_basis(prefix, segment))
        restore(account, deepcopy(saved["checkpoint"]), m)
        history[name] = prefix["daily"] + segment["daily"] + saved["daily"]
        accounts[name] = account
    stopped = {}
    for day, frame in source:
        signal = previous.date.iloc[0].date().isoformat()
        for name, account in accounts.items():
            if name in stopped:
                continue
            try:
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "RETAINED_INPUT_CLOCK")
                action_codes = event_days.get(day, set())
                holdings = set(account.shares()) | account.credited.keys()
                unknown = (holdings & action_codes) - cash.get(day, {}).keys()
                require(not unknown, "HELD_CORPORATE_ACTION_TERMS:" + ",".join(sorted(unknown)))
                account.release_to_wallet(signal, day)
                session(account, previous, frame, day, action_codes, cash.get(day, {}))
                account.recognize_delivery(day)
            except InputGap as exc:
                stopped[name] = dict(date=day, field=str(exc), holdings=account.shares())
        if len(stopped) == len(accounts):
            break
        previous = frame
    benchmark = _benchmark(repo, dates)
    common = min(len(a.daily) for a in accounts.values())
    out.mkdir(parents=True)
    result = dict(delivery_policy_sha256=DELIVERY_SHA, tdcc_sha256=spec["tdcc_receipts_sha256"],
                  preserved_sessions=165, common_extension_sessions=common, uses_2026_outcomes=False,
                  book_sha256=checksum, modes={})
    for name, account in accounts.items():
        for path, expected in inputs[name].items():
            require(digest(repo / path) == expected, "PRESERVED_PREFIX_CHANGED:" + path)
        last = account.daily[-1] if account.daily else history[name][-1]
        facts = account.previous_facts.astype(object).where(account.previous_facts.notna(), None)
        checkpoint = dict(
            last_close=last["date"], next_execution=stopped.get(name, {}).get("date"),
            bank=account.bank, wallet=account.wallet | {"cash": float(account.economic())},
            pending_trade=account.pending, dividends=[
                dict(payment_date=due, symbol=code, amount=amount)
                for (due, code), amount in sorted(account.dividends.items())
            ], marks=account.marks, mark_dates=account.mark_dates, promotions=account.promotions,
            known=account.known, previous_facts=facts.to_dict("records"), previous_cap=account.previous_cap,
            rights_4976=dict(eligible=account.eligible, whole=account.whole, paid=account.paid, mark=account.claim),
            distribution_2049=dict(whole_pending=account.stock_units, stock_mark=account.stock_mark,
                                   fraction_cash_proxy=account.fraction_cash),
            custody=account.credited, released_deliveries=sorted(account.released),
        )
        ledger = dict(checkpoint=checkpoint, daily=account.daily, tickets=account.tickets, settlements=account.settlements,
                      deliveries=account.delivery_events, cash_rights=account.rights, paid_claim_marks=account.subscription_events,
                      remaining_lots=account.wallet["lots"], pending_trade=account.pending, credited=account.credited)
        matched = metrics(history[name] + account.daily[:common], benchmark)
        result["modes"][name] = dict(
            inputs_sha256=inputs[name], sessions=len(account.daily), last=last,
            gap=stopped.get(name), deliveries=account.delivery_events, matched=matched,
            extension_return=matched["terminal_wealth"]/float(history[name][-1]["nav"])-1,
            benchmark_extension_return=matched["0050_terminal_multiple"]/float(benchmark.iloc[164].normalized_nav)-1,
            ledger_sha256=write(out / f"{name}-extension.json", ledger),
            settlements=account.settlements, cash_rights=account.rights, pending_trade=account.pending,
            credited=account.credited,
        )
    print(write(out / "common-ledger-extension.json", result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    repo = args.repo.resolve()
    try:
        run(repo, (repo / args.out).resolve())
    except InputGap as exc:
        print(f"STOP {exc}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
