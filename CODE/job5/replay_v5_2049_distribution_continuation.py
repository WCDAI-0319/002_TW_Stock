"""Resume the two 150-session research accounts across the 2049 distribution."""

import argparse
from collections import Counter
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.job5.execution import ExecutionPolicy
from CODE.job5.replay_v5_4976_rights_continuation import (
    ACTIVATION, ANCHOR, POLICY as RIGHTS_POLICY, POLICY_SHA as RIGHTS_SHA,
    PREFIX_DIR, PRIOR as BASE_RECEIPT, RightsBook, require, session,
)
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, digest, read
from CODE.job5.replay_v5_preopen_35bps import (
    FEATURE_FIELDS, MODELS, SPEC, TERMS, calendars, frames, market_actions, metrics, write,
)
from CODE.job5.v5_preopen_execution import InputGap, ZERO, valid_price
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_metrics import _benchmark
from CODE.research.job4_rotation_replay import score_observations, verified_sources
from tools.job_authority import markdown_contract


PRIOR = Path("RESULTS/JOB5-V5-T2-4976-RIGHTS-CONTINUATION-20261109/EVIDENCE/continuation-summary.json")
PRIOR_SHA = "3707b0ff7e3160660ae68104ed73a4e32a3002a99a0ff20d63de1682851d9192"
PRIOR_DIR = Path("DATA/local/job5-v5-t2-4976-rights-final")
POLICY = Path("RESULTS/JOB5-V5-T2-2049-DISTRIBUTION-CONTINUATION-20261109/EVIDENCE/preregistered-distribution-policy.json")
POLICY_SHA = "73c0d16e0a7a099d9bae41ba387553fb3f6aaf97e02a72093d34fadd84ec6586"
CASH_SUPPLEMENT = POLICY.with_name("admitted-cash-only-events.json")
OUT = Path("DATA/local/job5-v5-t2-2049-distribution-continuation")
HOLDINGS = {"confirmed_preopen": 261, "settled_cash": 254}


class DistributionBook(RightsBook):
    def __init__(self, *args, distribution):
        super().__init__(*args)
        self.distribution = distribution
        self.stock_units = 0
        self.stock_mark = ZERO
        self.fraction_cash = ZERO
        self.distribution_events = []

    def economic(self):
        return super().economic() + self.stock_mark + self.fraction_cash

    def preopen(self, frame, signal, day):
        if self.stock_units and day >= self.distribution["stock_reported_delivery_date"]:
            raise InputGap("2049_STOCK_CREDIT_AND_TRADABILITY_UNKNOWN")
        return super().preopen(frame, signal, day)

    def stock_close(self, frame):
        row = frame.loc[frame.code.eq("2049"), "close"]
        require(len(row) == 1 and valid_price(row.iloc[0]), "2049_PENDING_STOCK_OBSERVED_CLOSE_UNKNOWN")
        return Decimal(str(row.iloc[0]))

    def validate_close(self, frame):
        day = frame.date.iloc[0].date().isoformat()
        if self.stock_units or day == self.distribution["ex_date"]:
            self.stock_close(frame)
        return super().validate_close(frame)

    def close(self, ready, frame, fees, checks, cash_actions):
        day = ready["day"]
        terms = self.distribution
        cash_day = terms["cash_pay_date"]
        if day == terms["ex_date"]:
            eligible = self.shares().get("2049", 0)
            require(eligible == HOLDINGS[self.name], "2049_ELIGIBLE_POSITION_MISMATCH")
            raw_cash = eligible * Decimal(terms["cash_per_share"])
            raw_stock = Decimal(eligible * terms["stock_per_thousand"]) / 1000
            self.stock_units = int(raw_stock)
            fraction = raw_stock - self.stock_units
            cash = Decimal(int(raw_cash))
            self.fraction_cash = fraction * Decimal(terms["par"])
            self.dividends[cash_day, "2049"] = cash
            self.distribution_events.append(dict(
                date=day, kind="EX_DATE_DISTRIBUTION", eligible_shares=eligible,
                gross_ordinary_cash=raw_cash, rounded_cash_receivable=cash, cash_date=cash_day,
                raw_stock=raw_stock, pending_whole_stock=self.stock_units,
                stock_fraction=fraction, fractional_cash_proxy=self.fraction_cash,
            ))
        if self.stock_units:
            px = self.stock_close(frame)
            self.stock_mark = self.stock_units * px
            self.distribution_events.append(dict(
                date=day, kind="PENDING_STOCK_MARK", common_close=px, mark=self.stock_mark,
                sellable_shares=0, buying_power_contribution=ZERO,
            ))
        super().close(ready, frame, fees, checks, (item for item in cash_actions if item is not None))
        self.daily[-1].update(
            rights_4976_mark=self.claim, rights_4976_paid=self.paid, rights_4976_whole=self.whole,
            pending_2049_shares=self.stock_units, pending_2049_mark=self.stock_mark,
            pending_2049_fraction_cash_proxy=self.fraction_cash,
            cash_2049_receivable=self.dividends.get((cash_day, "2049"), ZERO),
        )


def restore(account, prefix, segment, receipt, decision, close):
    last = segment["daily"][-1]
    require(len(prefix["daily"]) == 148 and len(segment["daily"]) == 2 and last == receipt["last"],
            "150_SESSION_ENDPOINT_MISMATCH")
    require(last["date"] == "2017-08-15" and last["decision_date"] == "2017-08-14",
            "150_SESSION_DECISION_CLOCK_MISMATCH")
    require(all(r.get("routing_phase") == ACTIVATION for r in segment["daily"]),
            "AUGUST_SEGMENT_PROMOTION_STATE_UNKNOWN")
    require(segment["pending_trade"] == receipt["pending_trade"], "AUGUST_SEGMENT_PENDING_MISMATCH")
    require(not last["subscription_paid"], "4976_OPEN_RIGHT_STATE_MISMATCH")
    account.bank = Decimal(last["bank"])
    account.pending = {due: tuple(map(Decimal, pair)) for due, pair in segment["pending_trade"].items()}
    account.dividends = {}
    for row in prefix["rights"] + segment["rights"]:
        if row["kind"] == "EX_DATE_RECEIVABLE":
            account.dividends[row["payment_date"], row["symbol"]] = Decimal(row["amount"])
        else:
            require(account.dividends.pop((row["date"], row["symbol"]), None) == Decimal(row["amount"]),
                    "DIVIDEND_RECEIPT_MISMATCH")
    account.eligible = ANCHOR[account.name]
    account.whole = last["subscription_whole_shares"]
    account.claim = Decimal(last["subscription_asset"])
    require(account.whole == int(account.eligible * Decimal(account.terms["eligible_new_per_thousand"]) / 1000),
            "4976_OPEN_RIGHT_QUANTITY_MISMATCH")
    account.wallet["lots"] = deepcopy(segment["remaining_lots"])
    require(all(lot["current_pool"] == lot["accepted"]["origin_pool"] == "ACTIVATION"
                for lot in account.wallet["lots"]), "AUGUST_SEGMENT_LOT_IDENTITY_MISMATCH")
    account.known = {lot["accepted"]["identity"]: lot["accepted"] for lot in account.wallet["lots"]}
    buys = [t for t in segment["tickets"] if t["side"] == "BUY" and t["filled"]]
    sequence = receipt["restored"]["fill_sequence"] + len(buys)
    require(not buys or int(buys[-1]["lots"][0][0].rsplit("::", 1)[1]) == sequence,
            "AUGUST_SEGMENT_FILL_SEQUENCE_MISMATCH")
    account.wallet["fill_sequence"] = sequence
    account.mark(decision, "2017-08-14")
    account.mark(close, "2017-08-15")
    require(account.shares() == last["holdings"] and account.shares()["2049"] == HOLDINGS[account.name],
            "2049_CUM_RIGHT_HOLDINGS_MISMATCH")
    fills_2049 = [t for t in segment["tickets"] if t["symbol"] == "2049" and t["filled"]]
    require(all(t["due"] <= account.distribution["last_transfer"] for t in fills_2049),
            "2049_CUM_RIGHT_SETTLEMENT_AFTER_LAST_TRANSFER")
    require({c: account.mark_dates[c] for c in account.shares() if account.mark_dates[c] != last["date"]}
            == last["stale_held_marks"], "AUGUST_SEGMENT_HELD_MARK_CLOCK_MISMATCH")
    require(set(segment["daily"][-2]["holdings"]) <= set(decision.code), "PREVIOUS_DECISION_FACTS_UNAVAILABLE")
    facts = decision[FEATURE_FIELDS].copy()
    facts["tier_identity"] = np.nan
    facts["main_entry_eligible"] = False
    facts["final_rank"] = score_observations(facts, i2=account.cell["i2"]).rank(method="min", ascending=False)
    account.previous_facts = facts[["code", "M_ret20", "i_revenue_confirmed", "final_rank", "main_entry_eligible"]]
    account.previous_cap = float(last["G_cap"])
    account.wallet["cash"] = float(account.economic())
    held = sum(Decimal(str(account.marks[c])) * q for c, q in account.shares().items())
    require(held == Decimal(last["marked_holdings"]) and account.economic() + held == Decimal(last["nav"]),
            "150_SESSION_NAV_MISMATCH")
    require(sum(account.dividends.values(), ZERO) == Decimal(last["dividend_receivable"]),
            "150_SESSION_DIVIDEND_RECEIVABLE_MISMATCH")
    require(account.claim == account.whole * max(Decimal(str(account.marks["4976"]))-account.strike, ZERO),
            "4976_OPEN_RIGHT_MARK_MISMATCH")
    return dict(date=last["date"], nav=last["nav"], bank=account.bank, holdings=account.shares(),
                pending_trade=account.pending.copy(), dividend_receivable=last["dividend_receivable"],
                stale_marks=last["stale_held_marks"], fill_sequence=sequence,
                rights_4976_mark=account.claim, rights_4976_whole=account.whole,
                eligible_2049_tickets=[dict(date=t["date"], due=t["due"], shares=t["filled"]) for t in fills_2049])


def read_exact(path, expected, reason, normalize=False):
    require(digest(path, normalize=normalize) == expected, reason)
    return read(path)


def run(repo, out):
    require(out.is_relative_to(repo / "DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    terms = read_exact(repo / POLICY, POLICY_SHA, "2049_POLICY_SHA_MISMATCH", normalize=True)
    prior = read_exact(repo / PRIOR, PRIOR_SHA, "150_SESSION_RECEIPT_SHA_MISMATCH", normalize=True)
    rights_policy = read_exact(repo / RIGHTS_POLICY, RIGHTS_SHA, "4976_POLICY_SHA_MISMATCH", normalize=True)
    baseline = read_exact(repo / BASE_RECEIPT, prior["prefix_sha256"], "148_SESSION_RECEIPT_SHA_MISMATCH", normalize=True)
    require(prior["policy_sha256"] == terms["prior_4976_policy_sha256"] == RIGHTS_SHA, "4976_POLICY_BINDING_MISMATCH")
    for path, expected in prior["prefix_source_sha256"].items():
        f = repo / path
        require(digest(f) == expected or digest(f, normalize=True) == expected, "PINNED_SOURCE_CHANGED:" + path)
    definition = read(repo / DEFINITION)
    case, = [r["cell"] for r in definition["protocol"]["cases"] if r["cell"]["identity"] == IDENTITY and r["cost_bps"] == 10]
    require(not case["repeat"] and not definition["uses_2026_outcomes"], "CONTROL_IDENTITY_CHANGED")
    records, events, bindings, _ = verified_sources(repo)
    records = causal_exit_records(records)
    dates, calendar = calendars(repo)
    source = frames(repo, dates, first_index=148)
    decision_day, decision = next(source)
    prior_day, previous = next(source)
    require((decision_day, prior_day) == ("2017-08-14", "2017-08-15"), "150_SESSION_CURSOR_MISMATCH")
    execution = ExecutionPolicy.from_spec(markdown_contract(repo / SPEC, "project-governance"), "JOB5")
    require((execution.friction_bps_per_side, execution.settlement_sessions, execution.daily_ticket_target)
            == (35, 2, 15), "EXECUTION_POLICY_MISMATCH")
    market, paths = market_actions(repo)
    action_days = market.groupby("event_date").code.agg(set).to_dict()
    require("2049" in action_days.get(terms["ex_date"], set()), "2049_EX_DATE_SOURCE_MISMATCH")
    cash = {}
    for r in read(repo / TERMS) + read(repo / CASH_SUPPLEMENT):
        ex, code, pay = r["ex_date"], r["symbol"], r["payment_date"]
        bucket = cash.setdefault(ex, {})
        require(code in action_days.get(ex, set()) and ex < pay <= dates[-1]
                and Decimal(r["gross_cash_per_share"]) > ZERO and code not in bucket,
                "INVALID_CASH_DISTRIBUTION_BINDING:" + code)
        bucket[code] = r
    # This key admits the 2049 ex-date to the inherited corporate-action gate.
    # The subclass owns its accrual and no ordinary per-share handler runs twice.
    cash[terms["ex_date"]] = cash.get(terms["ex_date"], {}) | {"2049": None}
    accounts, snapshots, histories, inputs = {}, {}, {}, {}
    for name in MODELS:
        m = prior["modes"][name]
        p = repo / PREFIX_DIR / baseline["modes"][name]["ledger"]
        q = repo / PRIOR_DIR / f"{name}-extension.json"
        inputs[name] = {p: m["prefix_ledger_sha256"], q: m["extension_ledger_sha256"]}
        prefix = read_exact(p, inputs[name][p], "148_SESSION_LEDGER_CHANGED:" + name)
        segment = read_exact(q, inputs[name][q], "2_SESSION_SEGMENT_CHANGED:" + name)
        account = DistributionBook(name, case, records, events, bindings, calendar, execution,
                                   rights_policy["issuer_terms"], distribution=terms)
        snapshots[name] = restore(account, prefix, segment, m, decision, previous)
        histories[name] = prefix["daily"] + segment["daily"]
        accounts[name] = account
    stopped = {}
    for day, frame in source:
        for name, account in accounts.items():
            if name in stopped:
                continue
            try:
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "RETAINED_INPUT_CLOCK")
                session(account, previous, frame, day, action_days.get(day, set()), cash.get(day, {}))
            except InputGap as exc:
                stopped[name] = dict(date=day, field=str(exc), holdings=account.shares())
        if len(stopped) == len(accounts):
            break
        previous = frame
    out.mkdir(parents=True)
    benchmark = _benchmark(repo, dates)
    common = min(len(a.daily) for a in accounts.values())
    result = dict(prior_sha256=PRIOR_SHA, policy_sha256=POLICY_SHA, rights_policy_sha256=RIGHTS_SHA,
                  preserved_sessions=150, common_extension_sessions=common, uses_2026_outcomes=False,
                  cash_supplement_sha256=digest(repo / CASH_SUPPLEMENT, normalize=True),
                  market_actions_sha256={p.relative_to(repo).as_posix(): digest(p, normalize=True) for p in paths}, modes={})
    for name, account in accounts.items():
        for p, expected in inputs[name].items():
            require(digest(p) == expected, "SAVED_PREFIX_CHANGED:" + name)
        history = histories[name]
        matched = metrics(history + account.daily[:common], benchmark)
        opening_0050 = float(benchmark.iloc[149].normalized_nav)
        end = account.daily[-1] if account.daily else history[-1]
        facts = account.previous_facts.astype(object).where(account.previous_facts.notna(), None)
        checkpoint = dict(
            last_close=end["date"], next_execution=stopped.get(name, {}).get("date"),
            bank=account.bank, wallet=account.wallet | {"cash": float(account.economic())},
            pending_trade=account.pending, dividends=[
                dict(payment_date=due, symbol=code, amount=amount)
                for (due, code), amount in sorted(account.dividends.items())
            ], marks=account.marks, mark_dates=account.mark_dates, promotions=account.promotions,
            known=account.known, previous_facts=facts.to_dict("records"), previous_cap=account.previous_cap,
            rights_4976=dict(eligible=account.eligible, whole=account.whole, paid=account.paid, mark=account.claim),
            distribution_2049=dict(whole_pending=account.stock_units, stock_mark=account.stock_mark,
                                   fraction_cash_proxy=account.fraction_cash),
        )
        ledger = dict(checkpoint=checkpoint, daily=account.daily, tickets=account.tickets, settlements=account.settlements,
                      cash_rights=account.rights, subscription_events=account.subscription_events,
                      distribution_events=account.distribution_events, remaining_lots=account.wallet["lots"],
                      pending_trade=account.pending)
        result["modes"][name] = dict(
            inputs_sha256={p.relative_to(repo).as_posix(): h for p,h in inputs[name].items()},
            opening=snapshots[name], sessions=len(account.daily), gap=stopped.get(name),
            ledger_sha256=write(out / f"{name}-extension.json", ledger),
            first=account.daily[0] if account.daily else None, last=account.daily[-1] if account.daily else None,
            matched=matched, matched_extension_return=matched["terminal_wealth"]/float(history[-1]["nav"])-1,
            matched_0050_extension_return=matched["0050_terminal_multiple"]/opening_0050-1,
            distribution_events=account.distribution_events, subscription_events=account.subscription_events,
            cash_rights=account.rights, settlements=account.settlements, pending_trade=account.pending,
            ticket_counts=dict(Counter(t["status"] for t in account.tickets)),
        )
    print(write(out / "distribution-continuation-summary.json", result), flush=True)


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
