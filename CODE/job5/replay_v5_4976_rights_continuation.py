"""Continue the saved V5-derived accounts at the 4976 rights boundary."""

import argparse
from bisect import bisect_right
from collections import Counter
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.job5.execution import ExecutionPolicy
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, digest, read
from CODE.job5.replay_v5_preopen_35bps import (
    FEATURE_FIELDS, MODELS, QUOTES, SPEC, TERMS, calendars, frames, market_actions, metrics, write,
)
from CODE.job5.v5_preopen_execution import InputGap, PreopenBook, ZERO, valid_price
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_metrics import _benchmark
from CODE.research.job4_rotation_replay import score_observations, verified_sources
from tools.job_authority import markdown_contract


PRIOR = Path("RESULTS/JOB5-V5-35BPS-T2-PREOPEN-REPLAY-20261109/EVIDENCE/preopen-replay-summary.json")
POLICY = Path("RESULTS/JOB5-V5-T2-4976-RIGHTS-CONTINUATION-20261109/EVIDENCE/preregistered-rights-policy.json")
POLICY_SHA = "2159b0d7dbeb5b4d135d2b1866073792f7081bf9e2f39b3d46fb33494b40db25"
PREFIX_DIR = Path("DATA/local/job5-v5-35bps-t2-preopen-four-rights")
OUT = Path("DATA/local/job5-v5-t2-4976-rights-continuation")
PREFIX_SHA = "030587bee063c6fe60a986ec38d69d20ef6c85593de8d4f8f79cbf2c9cc84bc4"
ANCHOR = {"confirmed_preopen": 1194, "settled_cash": 1653}
ACTIVATION = "TRUE_MAIN_EMPTY_ACTIVATION"


def require(condition, reason):
    if not condition:
        raise InputGap(reason)


def observed_close(frame, code):
    close = frame.loc[frame.code.eq(code), "close"]
    if len(close) != 1 or not valid_price(close.iloc[0]):
        raise InputGap("4976_REQUIRED_OBSERVED_COMMON_CLOSE")
    return Decimal(str(close.iloc[0]))


class RightsBook(PreopenBook):
    def __init__(self, name, case, records, events, bindings, calendar, execution, terms):
        super().__init__(name, case, records, events, bindings, calendar, execution)
        self.terms = terms
        self.strike = Decimal(terms["price"])
        self.eligible, self.whole = 0, 0
        self.paid = False
        self.claim = ZERO
        self.subscription_events = []

    def economic(self):
        return super().economic() + self.claim

    def prepare_election(self, day, previous):
        t = self.terms
        if day >= t["certificate_first_listed"]:
            raise InputGap("4976_CERTIFICATE_CREDIT_AND_EXECUTABLE_PATH_UNKNOWN")
        if day > t["ordinary_payment_through"] and not self.paid:
            raise InputGap("4976_UNPAID_AFTER_REGULAR_WINDOW_DISPOSITION_UNKNOWN")
        if self.paid or day < t["ordinary_payment_from"]:
            return
        prior = observed_close(previous, "4976")
        due = self.whole * self.strike
        free = self.bank - sum((debit for _, debit in self.pending.values()), ZERO)
        if prior > self.strike and free >= due:
            economic_before = self.economic()
            self.bank -= due
            self.paid = True
            self.claim = self.whole * prior
            require(self.economic() == economic_before, "4976_ELECTION_RECLASSIFICATION_MISMATCH")
            self.subscription_events.append(dict(
                date=day, kind="ELECT_AND_PAY_PREOPEN", debit=due, shares=self.whole,
                prior_close=prior, settled_cash_net_of_debits=free, pending_certificate_mark=self.claim,
            ))
        else:
            self.subscription_events.append(dict(
                date=day, kind="ELECTION_DEFERRED", prior_close=prior, due=due,
                settled_cash_net_of_debits=free,
            ))

    def validate_close(self, frame):
        return observed_close(frame, "4976")

    def mark_claim(self, day, close):
        if day == self.terms["ex_date"]:
            self.eligible = self.shares().get("4976", 0)
            require(self.eligible == ANCHOR[self.name], "4976_ELIGIBLE_POSITION_MISMATCH")
            raw = self.eligible * Decimal(self.terms["eligible_new_per_thousand"]) / 1000
            self.whole = int(raw)
            self.subscription_events.append(dict(
                date=day, kind="EX_RIGHT_ENTITLEMENT", eligible_shares=self.eligible,
                raw_entitlement=raw, whole_shares=self.whole, fractional_residue=raw-self.whole,
            ))
        self.claim = self.whole * (close if self.paid else max(close-self.strike, ZERO))
        self.subscription_events.append(dict(
            date=day, kind="PAID_CLAIM_CLOSE" if self.paid else "RIGHT_CLOSE",
            observed_common_close=close, mark=self.claim, buying_power_contribution=ZERO,
        ))


def restore(account, saved, receipt, dates, previous, decision_frame):
    last = saved["daily"][-1]
    require(len(saved["daily"]) == 148 and last == receipt["end"], "PREFIX_ENDPOINT_MISMATCH")
    require(last["date"] == dates[147] and last["decision_date"] == dates[146], "PREFIX_CLOCK_MISMATCH")
    require(all(row.get("routing_phase") == ACTIVATION for row in saved["daily"][1:]),
            "PREFIX_PROMOTION_STATE_NOT_SERIALIZED")
    require(not last["stale_held_marks"], "PREFIX_STALE_MARK_STATE_NOT_SERIALIZED")
    require(saved["pending_at_end"] == receipt["pending_at_end"], "PREFIX_PENDING_MISMATCH")
    account.bank = Decimal(last["bank"])
    account.pending = {due: tuple(map(Decimal, pair)) for due, pair in saved["pending_at_end"].items()}
    paid = {r["symbol"] for r in saved["rights"] if r["kind"] == "DIVIDEND_PAYMENT"}
    account.dividends = {
        (r["payment_date"], r["symbol"]): Decimal(r["amount"])
        for r in saved["rights"] if r["kind"] == "EX_DATE_RECEIVABLE" and r["symbol"] not in paid
    }
    account.wallet["lots"] = deepcopy(saved["remaining_lots"])
    require(all(lot["accepted"]["origin_pool"] == lot["current_pool"] == "ACTIVATION"
                for lot in account.wallet["lots"]), "PREFIX_ACTIVE_LOT_IDENTITY_MISMATCH")
    account.known = {lot["accepted"]["identity"]: lot["accepted"] for lot in account.wallet["lots"]}
    buys = [t for t in saved["tickets"] if t["side"] == "BUY" and t["filled"]]
    account.wallet["fill_sequence"] = len(buys)
    require(int(buys[-1]["lots"][0][0].rsplit("::", 1)[1]) == len(buys), "PREFIX_FILL_SEQUENCE_MISMATCH")
    account.mark(previous, last["date"])
    require(account.shares() == last["holdings"] and account.shares()["4976"] == ANCHOR[account.name],
            "PREFIX_POSITION_MISMATCH")
    prior_holdings = saved["daily"][-2]["holdings"]
    require(set(prior_holdings) <= set(decision_frame.code), "PREFIX_PRIOR_FACT_PLACEHOLDERS_UNAVAILABLE")
    # The serialized activation phase proves no MAIN flag survived its causal
    # gate. All held identities use the neutral activation tier. This recovers
    # the final facts vector from one immutable observation, without a decision
    # replay or reconstruction of trades from the preceding 148 sessions.
    facts = decision_frame[FEATURE_FIELDS].copy()
    facts["tier_identity"] = np.nan
    facts["main_entry_eligible"] = False
    facts["final_rank"] = score_observations(facts, i2=account.cell["i2"]).rank(method="min", ascending=False)
    account.previous_facts = facts[["code", "M_ret20", "i_revenue_confirmed", "final_rank", "main_entry_eligible"]]
    account.previous_cap = float(last["G_cap"])
    account.wallet["cash"] = float(account.economic())
    marked = sum(Decimal(str(account.marks[c])) * q for c, q in account.shares().items())
    require(marked == Decimal(last["marked_holdings"]) and marked + account.economic() == Decimal(last["nav"]),
            "PREFIX_NAV_MISMATCH")
    require(sum(account.dividends.values(), ZERO) == Decimal(last["dividend_receivable"]),
            "PREFIX_DIVIDEND_MISMATCH")
    return {
        "bank": account.bank, "positions": account.shares(), "pending_trade": account.pending.copy(),
        "dividend_receivable": {f"{due}/{code}": amount for (due, code), amount in account.dividends.items()},
        "fill_sequence": account.wallet["fill_sequence"], "nav": last["nav"],
        "last_decision": last["decision_date"], "next_decision": last["date"], "next_execution": dates[148],
    }


def session(account, previous, frame, day, actions, cash_terms):
    signal = previous.date.iloc[0].date().isoformat()
    other_held = (set(account.shares()) & actions) - cash_terms.keys() - (
        {"4976"} if day == account.terms["ex_date"] else set()
    )
    require(not other_held, "HELD_CORPORATE_ACTION_TERMS:" + ",".join(sorted(other_held)))
    prior = (account.bank, account.paid, account.claim)
    count = len(account.subscription_events)
    intent_count = len(account.intent_changes)
    try:
        account.prepare_election(day, previous)
        ready = account.preopen(previous[FEATURE_FIELDS], signal, day)
        # Current-session quotes enter only after its ticket plan has frozen.
        close = account.validate_close(frame)
    except InputGap:
        account.bank, account.paid, account.claim = prior
        del account.subscription_events[count:]
        del account.intent_changes[intent_count:]
        raise
    quotes = frame.set_index("code")[QUOTES].to_dict("index")
    fees, checks = account.execute(ready, quotes, actions)
    account.mark_claim(day, close)
    account.close(ready, frame, fees, checks, cash_terms.values())
    account.daily[-1].update(
        subscription_asset=account.claim, subscription_paid=account.paid,
        subscription_whole_shares=account.whole,
    )


def run(repo, out):
    require(out.is_relative_to(repo / "DATA/local"), "EXTENSION_OUTPUT_REQUIRES_IGNORED_DATA_LOCAL")
    require(not out.exists(), "EXTENSION_OUTPUT_ALREADY_EXISTS")
    require(digest(repo / POLICY, normalize=True) == POLICY_SHA, "PREREGISTERED_POLICY_SHA_MISMATCH")
    require(digest(repo / PRIOR, normalize=True) == PREFIX_SHA, "PREFIX_SUMMARY_SHA_MISMATCH")
    prior = read(repo / PRIOR)
    for path, expected in prior["source_sha256"].items():
        full_path = repo / path
        require(digest(full_path) == expected or digest(full_path, normalize=True) == expected,
                "PREFIX_SOURCE_SHA_MISMATCH:" + path)
    terms = read(repo / POLICY)["issuer_terms"]
    definition = read(repo / DEFINITION)
    case, = [row["cell"] for row in definition["protocol"]["cases"]
             if row["cell"]["identity"] == IDENTITY and row["cost_bps"] == 10]
    require(not definition["uses_2026_outcomes"] and not case["repeat"], "PREFIX_CONTROL_IDENTITY_MISMATCH")
    records, events, bindings, _ = verified_sources(repo)
    records = causal_exit_records(records)
    dates, calendar = calendars(repo)
    source = frames(repo, dates, first_index=146)
    decision_date, decision = next(source)
    date, previous = next(source)
    require((decision_date, date) == ("2017-08-10", "2017-08-11"), "PREFIX_NEXT_DECISION_BOUNDARY_MISMATCH")
    execution = ExecutionPolicy.from_spec(markdown_contract(repo / SPEC, "project-governance"), "JOB5")
    require((execution.friction_bps_per_side, execution.settlement_sessions, execution.daily_ticket_target)
            == (35, 2, 15), "PREFIX_EXECUTION_POLICY_MISMATCH")
    rights, rights_paths = market_actions(repo)
    actions = rights.groupby("event_date").code.agg(set).to_dict()
    require("4976" in actions.get(terms["ex_date"], set()), "4976_EX_DATE_SOURCE_MISMATCH")
    cash_terms = {}
    for row in read(repo / TERMS):
        cash_terms.setdefault(row["ex_date"], {})[row["symbol"]] = row
    accounts, opened, prefixes = {}, {}, {}
    for name in MODELS:
        receipt = prior["modes"][name]
        path = repo / PREFIX_DIR / receipt["ledger"]
        require(digest(path) == receipt["ledger_sha256"], "PREFIX_LEDGER_SHA_MISMATCH:" + name)
        saved = read(path)
        account = RightsBook(name, case, records, events, bindings, calendar, execution, terms)
        opened[name] = restore(account, saved, receipt, dates, previous, decision)
        prefixes[name] = saved
        accounts[name] = account
    stopped = {}
    for day, frame in source:
        for name, account in accounts.items():
            if name in stopped:
                continue
            try:
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "RETAINED_INPUT_CLOCK")
                session(account, previous, frame, day, actions.get(day, set()), cash_terms.get(day, {}))
            except InputGap as error:
                stopped[name] = {"date": day, "field": str(error), "holdings": account.shares()}
        if len(stopped) == len(accounts):
            break
        previous = frame
    benchmark = _benchmark(repo, dates)
    out.mkdir(parents=True)
    result = {"prefix_sha256": PREFIX_SHA, "policy_sha256": POLICY_SHA, "prefix_sessions": 148,
              "prefix_source_sha256": prior["source_sha256"],
              "market_action_sha256": {p.relative_to(repo).as_posix(): digest(p, normalize=True) for p in rights_paths},
              "uses_2026_outcomes": False, "modes": {}}
    common_count = min(len(a.daily) for a in accounts.values())
    result["common_extension_sessions"] = common_count
    for name, account in accounts.items():
        receipt = prior["modes"][name]
        require(digest(repo / PREFIX_DIR / receipt["ledger"]) == receipt["ledger_sha256"], "PREFIX_CHANGED:" + name)
        extension = dict(daily=account.daily, tickets=account.tickets, settlements=account.settlements,
                         rights=account.rights, subscription_events=account.subscription_events,
                         remaining_lots=account.wallet["lots"], pending_trade=account.pending)
        base = prefixes[name]["daily"]
        matched = metrics(base + account.daily[:common_count], benchmark)
        result["modes"][name] = dict(
            prefix_ledger_sha256=receipt["ledger_sha256"], restored=opened[name], gap=stopped.get(name),
            extension_ledger_sha256=write(out / f"{name}-extension.json", extension),
            extension_sessions=len(account.daily), first=account.daily[0] if account.daily else None,
            last=account.daily[-1] if account.daily else None,
            matched=matched, matched_incremental_return=matched["terminal_wealth"] / float(base[-1]["nav"]) - 1,
            matched_0050_incremental_return=matched["0050_terminal_multiple"] /
            prior["common_interval"][name]["0050_terminal_multiple"] - 1,
            tickets=dict(Counter(t["status"] for t in account.tickets)),
            subscription_events=account.subscription_events, settlements=account.settlements,
            pending_trade=account.pending, opening_prefix_untouched=True,
        )
    print(write(out / "continuation-summary.json", result), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    repo = args.repo.resolve()
    try:
        run(repo, (repo / args.out).resolve())
    except InputGap as error:
        print(f"STOP {error}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
