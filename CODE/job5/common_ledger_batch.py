"""Execute the admitted opening accounting and diagnose the blocked common-ledger decision."""

import argparse
from collections import Counter
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

import pandas as pd

from CODE.job5.audit_2018_v5_funding import post_due
from CODE.job5.execution import ExecutionPolicy
from CODE.job5.replay_v5_2049_distribution_continuation import (
    DistributionBook, POLICY as STOCK_POLICY, POLICY_SHA as STOCK_SHA, read_exact,
)
from CODE.job5.replay_v5_4976_rights_continuation import POLICY as RIGHTS_POLICY, POLICY_SHA as RIGHTS_SHA, require
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, digest, read
from CODE.job5.replay_v5_preopen_35bps import FEATURE_FIELDS, MODELS, SPEC, calendars, frames, market_actions, write
from CODE.job5.v5_preopen_execution import InputGap, ZERO, limit_at_close
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_replay import verified_sources
from tools.job_authority import markdown_contract


PRIOR = Path("RESULTS/JOB5-V5-T2-2049-DISTRIBUTION-CONTINUATION-20261109/EVIDENCE/distribution-continuation-summary.json")
PRIOR_SHA = "e7977c94b13a86768bf3601baa7d2ea2c956a43c20b68379ea9274b71fd453e2"
SAVED = Path("DATA/local/job5-v5-t2-2049-final")
POLICY = Path("RESULTS/JOB5-V5-T2-COMMON-LEDGER-BATCH-20261109/EVIDENCE/batch-policy.json")
POLICY_SHA = "c3302bacfdf96c05ff42efcf8e606ea75745e41bb96e6be2feeb2470751d710b"
OUT = Path("DATA/local/job5-v5-t2-common-ledger-batch")
OPENING = "2017-09-05"
FIRST = "2017-09-06"
STOP = "4976_CERTIFICATE_CREDIT_AND_EXECUTABLE_PATH_UNKNOWN"


def restore(book, checkpoint, receipt, *, cursor=(OPENING, FIRST)):
    require((checkpoint["last_close"], checkpoint["next_execution"]) == cursor, "SAVED_CURSOR_MISMATCH")
    book.bank = Decimal(checkpoint["bank"])
    book.wallet = checkpoint["wallet"]
    book.pending = {d: tuple(map(Decimal, pair)) for d, pair in checkpoint["pending_trade"].items()}
    book.dividends = {(r["payment_date"], r["symbol"]): Decimal(r["amount"]) for r in checkpoint["dividends"]}
    book.marks, book.mark_dates = checkpoint["marks"], checkpoint["mark_dates"]
    book.known, book.promotions = checkpoint["known"], checkpoint["promotions"]
    book.previous_facts = pd.DataFrame(checkpoint["previous_facts"])
    book.previous_cap = checkpoint["previous_cap"]
    right = checkpoint["rights_4976"]
    stock = checkpoint["distribution_2049"]
    book.paid, book.whole, book.eligible = right["paid"], right["whole"], right["eligible"]
    book.claim = Decimal(right["mark"])
    book.stock_units = stock["whole_pending"]
    book.stock_mark = Decimal(stock["stock_mark"])
    book.fraction_cash = Decimal(stock["fraction_cash_proxy"])
    require(book.paid and book.shares() == receipt["last"]["holdings"], "SAVED_HOLDINGS_OR_RIGHT_STATE_MISMATCH")
    nav = book.economic() + sum(q*Decimal(str(book.marks[c])) for c, q in book.shares().items())
    require(nav == Decimal(receipt["last"]["nav"]), "SAVED_OPENING_BALANCE_MISMATCH")
    return nav


def settle_opening_buckets(book):
    """Replay only postings already determined by the opening checkpoint."""
    pending, bank = book.pending.copy(), book.bank
    rows = []
    for date, (receivable, payable) in sorted(book.pending.items()):
        after = post_due(pending, bank, date)
        require(after == bank + receivable - payable, "SAVED_SETTLEMENT_DOES_NOT_RECONCILE")
        rows.append(dict(date=date, bank_before=bank, receivable=receivable, payable=payable, bank_after=after))
        bank = after
    require(not pending, "SAVED_SETTLEMENT_BUCKET_NOT_CLOSED")
    return rows


def inspect_opening(book, frame):
    try:
        book.prepare_election(FIRST, frame)
    except InputGap as exc:
        reason = str(exc)
        require(reason == STOP, "UNEXPECTED_OPENING_STOP:" + reason)
    else:
        raise InputGap("CERTIFICATE_GATE_DID_NOT_STOP")
    # Freeze a shadow plan on admitted inventory only. The actual continuation
    # is stopped above. No execution-day quote, trade or settlement uses this plan.
    shadow = book.preopen(frame[FEATURE_FIELDS], OPENING, FIRST)
    return {
        "status": "NOT_SUBMITTED_DIAGNOSTIC",
        "stop": reason, "date": FIRST, "decision_date": OPENING,
        "clock": "PRIOR_CLOSE_ONLY", "due": shadow["due"], "power": shadow["power"],
        "reserved": shadow["plan"].reserved_buying_power, "G_cap": shadow["cap"],
        "required_G_tickets": shadow["plan"].required_g_tickets,
        "tickets": [asdict(t) for t in shadow["plan"].tickets],
        "deferred": [asdict(t) | {"reason": reason} for t, reason in shadow["plan"].deferred],
    }


def price_sensitivity(book, nav, benchmark):
    legs = {
        "4976": (book.whole, book.claim),
        "2049": (book.stock_units, book.stock_mark),
    }
    result = {}
    for code, (shares, marked) in legs.items():
        require(book.mark_dates[code] == OPENING, "SENSITIVITY_MARK_CLOCK:" + code)
        ref = Decimal(str(book.marks[code]))
        require(shares * ref == marked, "SENSITIVITY_MARK_RECONCILIATION:" + code)
        endpoints = {"inward_common_lower": limit_at_close(ref, "SELL"), "saved_common_mark": ref,
                     "inward_common_upper": limit_at_close(ref, "BUY")}
        rows = {}
        for label, price in endpoints.items():
            position_mark = shares * price
            changed = nav - marked + position_mark
            rows[label] = dict(
                common_proxy_price=price, claim_mark=position_mark, nav_delta=position_mark-marked,
                static_nav=changed, static_gap_to_0050=changed-benchmark,
                hypothetical_sale_net_of_35bps=position_mark-book.policy.fee(position_mark),
            )
        result[code] = dict(shares=shares, saved_mark=marked, cash_contribution=ZERO, scenarios=rows)
    return result


def inventory(repo, prior, verified_held, shadows):
    market, paths = market_actions(repo)
    for path in paths:
        relative = path.relative_to(repo).as_posix()
        require(digest(path, normalize=True) == prior["market_actions_sha256"][relative],
                "RETAINED_EVENT_FEED_SHA_MISMATCH:" + relative)
    after = market.loc[market.event_date.ge(FIRST)].sort_values(["event_date", "code"])
    early = after.loc[after.event_date.eq(FIRST)]
    exact = []
    potential = []
    for row in early.itertuples(index=False):
        modes = [name for name in MODELS if row.code in verified_held[name]]
        intent = [name for name in MODELS if row.code in shadows[name]]
        exact.append(dict(date=row.event_date, symbol=row.code, held_modes=modes, shadow_ticket_modes=intent))
    for row in after.loc[after.event_date.gt(FIRST)].itertuples(index=False):
        overlap = {name: holdings[row.code] for name, holdings in verified_held.items() if row.code in holdings}
        if overlap:
            potential.append(dict(date=row.event_date, symbol=row.code, frozen_overlap=overlap,
                                  status="HOLDINGS_AT_EVENT_UNPROVEN"))
    return {
        "source": "Pinned 2017–2025 TWSE ex-right/ex-dividend reference-price feed",
        "limits": "Reference rows do not establish terms, holdings, or complete OTC, credit, or remittance coverage.",
        "all_events": len(market), "events_from_boundary": len(after),
        "events_from_boundary_by_year": dict(Counter(date[:4] for date in after.event_date)),
        "first_session_reference_rows": exact,
        "downstream_checkpoint_symbol_overlap": potential,
    }


def run(repo, out):
    require(out.is_relative_to(repo / "DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    read_exact(repo / POLICY, POLICY_SHA, "BATCH_POLICY_SHA_MISMATCH", normalize=True)
    prior = read_exact(repo / PRIOR, PRIOR_SHA, "165_SESSION_RECEIPT_SHA_MISMATCH", normalize=True)
    stock = read_exact(repo / STOCK_POLICY, STOCK_SHA, "2049_POLICY_SHA_MISMATCH", normalize=True)
    rights = read_exact(repo / RIGHTS_POLICY, RIGHTS_SHA, "4976_POLICY_SHA_MISMATCH", normalize=True)
    require(prior["preserved_sessions"]+prior["common_extension_sessions"] == 165
            and prior["policy_sha256"] == STOCK_SHA and prior["rights_policy_sha256"] == RIGHTS_SHA,
            "SAVED_CONTROL_POLICY_MISMATCH")
    definition = read(repo / DEFINITION)
    case, = [r["cell"] for r in definition["protocol"]["cases"] if r["cell"]["identity"] == IDENTITY and r["cost_bps"] == 10]
    require(not case["repeat"] and not definition["uses_2026_outcomes"], "SEALED_OR_DIFFERENT_CONTROL")
    records, events, bindings, _ = verified_sources(repo)
    records = causal_exit_records(records)
    dates, calendar = calendars(repo)
    day, frame = next(frames(repo, dates, first_index=164))
    require(day == OPENING and dates[165] == FIRST and frame.source_cutoff.eq("DATE_CLOSE").all()
            and frame.earliest_executable_date.eq(pd.Timestamp(FIRST)).all(), "SAVED_DECISION_SOURCE_CLOCK_MISMATCH")
    execution = ExecutionPolicy.from_spec(markdown_contract(repo / SPEC, "project-governance"), "JOB5")
    require((execution.friction_bps_per_side, execution.settlement_sessions, execution.daily_ticket_target)
            == (35, 2, 15), "SAVED_EXECUTION_POLICY_MISMATCH")
    paired_0050 = Decimal(str(prior["modes"]["confirmed_preopen"]["matched"]["0050_terminal_multiple"])) * 1000000
    result = dict(policy_sha256=POLICY_SHA, prior_sha256=PRIOR_SHA, preserved_sessions=165,
                  extension_sessions=0, stop=STOP, cutoff=OPENING, first_affected_session=FIRST,
                  matching_0050_nav=paired_0050, uses_2026_outcomes=False, modes={})
    held, shadows = {}, {}
    for name in MODELS:
        receipt = prior["modes"][name]
        source = repo / SAVED / f"{name}-extension.json"
        checkpoint = read_exact(source, receipt["ledger_sha256"], "SAVED_165_SESSION_LEDGER_SHA_MISMATCH:" + name)["checkpoint"]
        for path, expected in receipt["inputs_sha256"].items():
            require(digest(repo / path) == expected, "SAVED_150_SESSION_PREFIX_SHA_MISMATCH:" + path)
        book = DistributionBook(name, case, records, events, bindings, calendar, execution,
                                rights["issuer_terms"], distribution=stock)
        nav = restore(book, checkpoint, receipt)
        held[name] = book.shares()
        shadow = inspect_opening(book, frame)
        shadows[name] = {t["symbol"] for t in shadow["tickets"]}
        result["modes"][name] = dict(
            source_ledger_sha256=receipt["ledger_sha256"], opening_nav=nav, opening_bank=book.bank,
            fixed_bucket_postings=settle_opening_buckets(book), held=held[name],
            hypothetical_new_certificate_slots=len(held[name])+1,
            paid_4976_claim=dict(shares=book.whole, mark=book.claim, sellable_shares=0, buying_power=ZERO),
            pending_2049=dict(shares=book.stock_units, mark=book.stock_mark, fraction_proxy=book.fraction_cash,
                              whole_dollar_floor_sensitivity=Decimal(int(book.fraction_cash)),
                              sellable_shares=0, buying_power=ZERO),
            fixed_cash_receivables=checkpoint["dividends"], matched=receipt["matched"],
            open_shadow=shadow, static_sensitivity=price_sensitivity(book, nav, paired_0050),
        )
    result["inventory"] = inventory(repo, prior, held, shadows)
    a, b = (result["modes"][name] for name in MODELS)
    spread = a["opening_nav"]-b["opening_nav"]
    a_leg, b_leg = (x["static_sensitivity"]["4976"] for x in (a,b))
    ref = a_leg["scenarios"]["saved_common_mark"]["common_proxy_price"]
    result["static_mode_spread"] = dict(
        saved=spread, common_4976_proxy_break_even_price=ref+spread/(b_leg["shares"]-a_leg["shares"]),
        by_proxy={k: a_leg["scenarios"][k]["static_nav"]-b_leg["scenarios"][k]["static_nav"]
                  for k in a_leg["scenarios"]},
    )
    out.mkdir(parents=True)
    print(write(out / "common-ledger-batch.json", result), flush=True)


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
