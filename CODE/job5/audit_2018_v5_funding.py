"""Audit the original V5 opening gate and T+2 using saved research evidence."""

import argparse
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal
import json
from pathlib import Path

import pandas as pd

from CODE.job5.execution import ExecutionPolicy, Order, plan_tickets
from CODE.job5.prepare_2018_comparison_inputs import require, read
from CODE.job5.research_35bps_foreign_flow import BOOK, CELLS, sha256
from CODE.job5.run_2018_common_ledger_pilot import PREP, build_calendar, normalized_hash
from tools.job_authority import markdown_contract


PRIOR = Path("RESULTS/JOB5-35BPS-FOREIGN-FLOW-20261108/EVIDENCE")
FY = Path("RESULTS/JOB5-2018-35BPS-COMMON-LEDGER-FY-20261109/EVIDENCE")
LOCAL = Path("DATA/local/job5-common-ledger-fy/primary-ledgers.json")
OPEN_BOOK = Path("DATA/derived/job4_capital_rotation_20261002/book_2017.csv.gz")
HELD_DEFINITION = Path("RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r5-held-cost-definition.json")
SPEC = Path("CENTRAL/SPEC.md")
OPENING = "2017-12-29"
FIRST_TRADE = "2018-01-02"
ZERO = Decimal(0)
INITIAL = Decimal(1000000)
TOLERANCE = Decimal("0.00001")


def money(value):
    return Decimal(str(value))


def match(actual, expected, label):
    require(abs(actual - money(expected)) <= TOLERANCE, label)


def opening_evidence(repo):
    prior = read(repo / PRIOR / "2018-native-reconstruction-gate.json")
    recovered = read(repo / PRIOR / "original-source-archive-recovery.json")
    source_hash = sha256(repo / OPEN_BOOK)
    require(source_hash == prior["source_sha256"][OPEN_BOOK.as_posix()], "opening book hash changed")
    columns = ["date", "main_signal_present", "main_entry_eligible", "activation_entry_eligible",
               "G_state", "G_deployable_cap", "source_cutoff", "earliest_executable_date"]
    book = pd.read_csv(repo / OPEN_BOOK, usecols=columns, low_memory=False)
    day = book.loc[book.date.eq(OPENING)]
    saved = prior["opening_gate"]
    require(len(day) == saved["saved_book_rows"] and not day.main_signal_present.any()
            and not day.main_entry_eligible.any() and not day.activation_entry_eligible.any()
            and day.G_state.eq("YELLOW").all() and day.G_deployable_cap.eq(.8).all()
            and day.source_cutoff.eq("DATE_CLOSE").all() and day.earliest_executable_date.eq(FIRST_TRADE).all(),
            "opening rows differ from the retained proof")
    require(not saved["observed_main_zero_certified"] and
            saved["decision_independent_no_trade_prefix_sessions"] == 0 and
            recovered["main_emission"]["status"] == "NO_EMITTED_SUPPRESSED_OR_EXPLICIT_ZERO_RECORD_LOCATED",
            "opening decision disposition changed")
    fixed = PRIOR / "fixed-path-35bps.json"
    return {
        "status": "BLOCKED_FIRST_ORIGINAL_DECISION",
        "identities": {name: cell for name, (_, cell) in CELLS.items()},
        "held250_definition_sha256": normalized_hash(repo / HELD_DEFINITION),
        "opening_book_sha256": source_hash,
        "opening_gate": saved,
        "saved_rank_identity_rows": prior["parent_parity"]["unique_full_identity_matches"],
        "saved_rank_opening_clock": "UNKNOWN",
        "saved_exit_validation": prior["january_retained_exit_rule_validation"],
        "fixed_fill_diagnostic_sha256": normalized_hash(repo / fixed),
        "fixed_fill_diagnostic_reused": True,
        "native_decision_status": recovered["main_emission"]["status"],
        "last_verified_state": {"date": OPENING, "bank": int(INITIAL), "holdings": 0,
                                "receivable": 0, "payable": 0, "executed_sessions": 0},
        "native_35bps_replayed": False,
        "unblocked_by": ["original MAIN emitted/suppressed/explicit-zero record before the first open",
                         "complete original Select075 population, availability and version",
                         "matching causal base Exit inputs for newly admitted positions"],
    }


def buying_power(bank, pending, due, settled=False):
    """Use only eligible receivables already known at the reservation boundary."""
    if settled:
        return max(ZERO, bank - sum((p for _, p in pending.values()), ZERO))
    balance = bank
    available = None
    for date in sorted(set(pending) | {due}):
        credit, debit = pending.get(date, (ZERO, ZERO))
        balance += credit - debit
        if balance < -TOLERANCE:
            return ZERO
        if date >= due:
            available = balance if available is None else min(available, balance)
    return max(ZERO, available)


def funding_cases(policy):
    trade_due = "2018-02-13"
    buy = Order("9958", "BUY", 1000, Decimal("10"), 1000)
    bank = Decimal(10000)
    same_due = {trade_due: (Decimal(1000), ZERO)}
    later = {"2018-02-21": (Decimal(1000), ZERO)}
    earlier_short = {"2018-02-12": (ZERO, Decimal(11000)), trade_due: (Decimal(5000), ZERO)}
    earlier_funded = {"2018-02-12": (ZERO, Decimal(2000)), trade_due: (Decimal(3000), ZERO)}
    cases = {
        "no_confirmed_receivable": ({}, False, "10000", "0"),
        "same_due_prior_confirmed": (same_due, False, "11000", "10035"),
        "settled_cash_sensitivity": (same_due, True, "10000", "0"),
        "later_credit_excluded": (later, False, "10000", "0"),
        "earlier_deficit_even_if_later_credit_covers_it": (earlier_short, False, "0", "0"),
        "earlier_obligation_paid_first": (earlier_funded, False, "11000", "10035"),
    }
    evidence = {}
    for name, (pending, settled, expected_power, expected_reserved) in cases.items():
        power = buying_power(bank, pending, trade_due, settled)
        plan = plan_tickets(policy, [buy], power)
        require(power == money(expected_power) and plan.reserved_buying_power == money(expected_reserved), name)
        evidence[name] = {"available": str(power), "reserved": str(plan.reserved_buying_power),
                          "deferrals": [reason for _, reason in plan.deferred]}
    return evidence


def post_due(pending, bank, cutoff):
    for due in sorted(date for date in pending if date <= cutoff):
        credit, debit = pending.pop(due)
        bank += credit - debit
        require(bank >= -TOLERANCE, f"unfunded settlement on {due}")
    return max(ZERO, bank)


def audit_saved_account(run, calendar, policy):
    bank, pending = INITIAL, {}
    tickets = defaultdict(list)
    for ticket in run["tickets"]:
        tickets[ticket["date"]].append(ticket)
    payments = {row["date"]: money(row["amount"]) for row in run["rights_and_exit_events"]
                if row["event"] == "DIVIDEND_PAYMENT"}
    filled = 0
    for row in run["daily"]:
        day = row["date"]
        boundary = calendar[bisect_right(calendar, day) + 1]
        require(row["settlement_due"] == boundary, f"wrong T+2 on {day}")
        earlier = [date for date in pending if date < day]
        if earlier:
            bank = post_due(pending, bank, max(earlier))
        confirmed = buying_power(bank, pending, boundary, run["funding"] == "settled")
        match(confirmed, row["confirmed_buying_power"], f"opening buying power {day}")
        reserved, fees = ZERO, ZERO
        for ticket in tickets.pop(day, []):
            is_buy = ticket["side"] == "BUY"
            if is_buy:
                notional = ticket["shares"] * money(ticket["limit"])
                reserved += notional + policy.fee(notional)
            if not ticket["filled"]:
                require(ticket["due"] is None and not ticket["fee"], f"unfilled obligation on {day}")
                continue
            filled += 1
            require(ticket["due"] == boundary, f"fill due on wrong day {day}")
            gross = ticket["filled"] * money(ticket["price"])
            fee = policy.fee(gross)
            match(fee, ticket["fee"], f"executed fee {day}")
            fees += fee
            credit, debit = pending.get(boundary, (ZERO, ZERO))
            pending[boundary] = (credit, debit + gross + fee) if is_buy else (credit + gross - fee, debit)
        match(reserved, row["reserved_buying_power"], f"limit reservation {day}")
        require(reserved <= confirmed + TOLERANCE, f"unfunded reservation {day}")
        match(fees, row["fees"], f"aggregate fee {day}")
        bank = post_due(pending, bank, day) + payments.get(day, ZERO)
        match(bank, row["bank"], f"bank at close {day}")
        match(sum((r for r, _ in pending.values()), ZERO), row["trade_receivable"], f"receivable {day}")
        match(sum((p for _, p in pending.values()), ZERO), row["trade_payable"], f"payable {day}")
    require(not tickets, "tickets outside daily audit")
    return {"days": len(run["daily"]), "tickets": len(run["tickets"]), "filled_tickets": filled,
            "funding": run["funding"], "bank_end": str(bank), "trade_buckets_end": len(pending)}


def audit_held_rights(repo, runs):
    source = repo / "DATA/raw/monster50_pit/TWSE/ex_right/2018/TWSE_2018-2018"
    manifest = read(source.with_name(source.name + "_source_manifest.json"))
    raw = source.with_name(source.name + "_TWT49U.json")
    require(sha256(raw) == manifest["source_sha256"], "2018 official rights file changed")
    rows = {(row[0].replace("/", "-"), row[1]): row for row in read(raw)["data"]}
    source_terms = Path("RESULTS/JOB5-2018-CA-CONTROL-IDENTITY-20261109/EVIDENCE/rights-source-terms.json")
    terms = read(repo / source_terms)
    checkpoints = read(repo / FY / "year-end-and-tail.json")
    covered = {}
    for name, run in runs.items():
        final = checkpoints[name]["2019_exit_tail_end"]
        require(run["known_rights_gaps"] == final["unresolved_rights"], "FY rights records differ")
        daily = {row["date"]: row for row in run["daily"]}
        rights = []
        for gap in final["unresolved_rights"]:
            day, code, shares = gap["date"], gap["symbol"], gap["shares"]
            official = rows[day, code]
            require(gap["twse_event_row"] and gap["amount"] is None and shares > 0,
                    "a held event lost its unknown accounting status")
            lead = terms["cash_terms_leads"].get(code)
            amount = None
            funding_observation = None
            if lead:
                require(lead["ex_date"] == day, "payment lead belongs to another event")
                amount = money(lead["gross_cash_per_share"]) * shares
                pay = lead["payment_date_lead"]
                if pay:
                    later = next((row for date, row in daily.items() if date > pay), None)
                    if later:
                        funding_observation = {
                            "first_session_after_reported_payment": later["date"],
                            "base_confirmed_power": later["confirmed_buying_power"],
                            "base_reserved": later["reserved_buying_power"],
                            "illustrative_gross_credit_if_confirmed": str(amount),
                        }
            rights.append({"date": day, "symbol": code, "old_shares": shares,
                           "twse_reference": {"previous_close": official[2], "event_reference": official[3]},
                           "cash_source_lead": lead, "illustrative_gross_amount": None if amount is None else str(amount),
                           "official_payment_availability": None, "booked_amount": None,
                           "funding_observation": funding_observation})
        replacements = []
        for event in final["unbooked_security_transitions"]:
            notice = terms[event["symbol"]]
            require(notice["conversion_date"] == event["conversion_and_delisting_date"], "conversion day differs")
            entitlements = event["old_shares"] * money(notice["shares_per_old_share"])
            replacements.append({
                "notice": notice, "old_shares": event["old_shares"], "old_mark": event["last_observed_mark"],
                "old_mark_placeholder_value": str(event["old_shares"] * money(event["last_observed_mark"])),
                "gross_entitlement_units": str(entitlements),
                "whole_units_before_fractional_treatment": int(entitlements),
                "fractional_units": str(entitlements % 1),
                "first_unresolved_date": event["first_missing_mark_date"],
                "valuation_and_order_replay": "BLOCKED_CERTIFICATE_PRICE_ID_AND_FRACTIONAL_SETTLEMENT",
            })
        covered[name] = {"last_continuous_pre_gap_mark": final["last_mark_before_detected_gap"],
                         "held_rights": rights, "share_conversions": replacements}
    return {"terms_sha256": normalized_hash(repo / source_terms),
            "twse_2018_sha256": manifest["source_sha256"],
            "FY_checkpoint_sha256": normalized_hash(repo / FY / "year-end-and-tail.json"),
            "profiles": covered, "booked_new_cash": False,
            "causal_replay": "BLOCKED_PENDING_EXECUTABLE_TERMS_AND_AVAILABILITY"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    repo = args.repo.resolve()
    spec = markdown_contract(repo / SPEC, "project-governance")
    policy = ExecutionPolicy.from_spec(spec, "JOB5")
    require((policy.friction_bps_per_side, policy.settlement_sessions) == (35, 2), "SPEC policy differs")
    summary = read(repo / FY / "fy-summary.json")
    source_hash = sha256(repo / LOCAL)
    require(source_hash == summary["ledger_outputs_sha256"]["primary-ledgers.json"], "saved FY primary ledger differs")
    frame = pd.read_csv(repo / BOOK / "daily.csv.gz", usecols=["cell", "cost_bps", "date"])
    dates = frame.loc[frame.cell.eq(CELLS["V5"][1]) & frame.cost_bps.eq(10), "date"]
    calendar = build_calendar(dates, read(repo / PREP)["settlement_calendar"])
    runs = read(repo / LOCAL)
    output = {
        "uses_2026_outcomes": False, "opening": opening_evidence(repo),
        "funding_scope": "FY preserved operational proxy, not native V5 or broker intraday certification",
        "calendar_sha256": summary["calendar_sha256"], "FY_primary_sha256": source_hash,
        "funding_cases": funding_cases(policy),
        "saved_FY_accounts": {name: audit_saved_account(run, calendar, policy)
                              for name, run in runs.items()},
        "held_rights": audit_held_rights(repo, runs),
    }
    print(json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
