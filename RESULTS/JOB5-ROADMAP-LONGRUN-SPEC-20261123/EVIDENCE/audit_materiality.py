"""Quantify source gaps and robustness using sealed historical ledgers only."""

from collections import defaultdict
from decimal import Decimal as D
import gzip
import hashlib
import json
from math import prod
from pathlib import Path

from benchmark_wallet import HERE, ROOT, json_read, write_json
from CODE.job5 import exit_recovery_bound as recovery
from CODE.job5.replay_v5_preopen_35bps import calendars
from tools.dispatch_002_authority import authorize_input, job5_transition_owners
from tools.job_authority import load_effective_authority

PRIOR = ROOT / "RESULTS/JOB5-J52-WIN-DRAWDOWN-HANDOFF-20261122/EVIDENCE/comparison.json"
NATIVE = ROOT / "RESULTS/JOB5-NATIVE-V5-SOURCE-FIDELITY-20261109/EVIDENCE"
PRELABEL = ROOT / "RESULTS/JOB5-NATIVE-V5-PRELABEL-ADMISSION-20261109/EVIDENCE"
ATTR = ROOT / "RESULTS/JOB5-V5-BENCHMARK-GAP-ATTRIBUTION-20261120/EVIDENCE"
OLD_ARCH = ROOT / "RESULTS/JOB5-J52-ARCHITECTURE-JEV-COMPLETION-REVIEW-20261109/EVIDENCE"
LOCAL = ROOT / "DATA/local/job5-roadmap-longrun"
FIRST_SYMBOL = "3362"
SOURCE_URL = "https://www.tpex.org.tw/www/zh-tw/afterTrading/tradingStock?code=3362&date=2017%2F03%2F01&response=json"
ODD_URL = "https://www.tpex.org.tw/www/zh-tw/afterTrading/odd?date=2017%2F03%2F14&type=Daily&response=json"
ARM_NAMES = ("v5", "fixed_off", "fixed_on_check", "conditional", "risk_cap_only", "ranking")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def zipped(path):
    with gzip.open(path, "rb") as handle:
        return json.load(handle)


def quote_number(s):
    return D(s.replace(",", ""))


def s256_text(path):
    return hashlib.sha256(path.read_text(encoding="utf-8-sig").encode()).hexdigest()


def public_quote_witness():
    board = LOCAL / "tpex-3362-201703-raw.json"
    odd = LOCAL / "tpex-odd-20170314.json"
    if not board.is_file() or not odd.is_file():
        # The admitted 3362 fields and raw fingerprints are published in
        # the evidence. Raw response bytes can also be checked on the source host.
        return json_read(HERE / "preopen-materiality.json")["venue_public"]
    month, = json_read(board)["tables"]
    auction, = json_read(odd)["tables"]
    assert month["subtitle"].startswith(FIRST_SYMBOL) and month["date"] == "20170301"
    source = {row[0]: row for row in month["data"]}
    previous, first = source["106/03/13"], source["106/03/14"]
    assert auction["date"] == first[0]
    odd_row, = [row for row in auction["data"] if row[0] == FIRST_SYMBOL]
    return dict(
        board=dict(url=SOURCE_URL, raw_sha256=digest(board), fields=month["fields"],
                   prior_close=previous, execution_day=first),
        odd=dict(url=ODD_URL, raw_sha256=digest(odd), fields=auction["fields"], execution_day=odd_row),
    )


def read_preopen(prior):
    trace_file = NATIVE / "native-clock-trace.json.gz"
    trace = {row["day"]:row for row in zipped(trace_file)}
    first = trace["2017-03-14"]
    empty = trace["2018-01-02"]
    assert (first["decision_close"], first["source_main_flags"], first["action_count"]) == ("2017-03-13", 0, 15)
    assert (empty["decision_close"], empty["source_rows"], empty["source_main_flags"]) == ("2017-12-29", 1619, 0)
    v5_path = ROOT / prior["accounts"]["v5"]["ledger"]
    assert digest(v5_path) == prior["accounts"]["v5"]["ledger_sha256"]
    original = zipped(v5_path)
    order = next(row for row in original["orders"] if row["date"] == first["day"] and row["code"] == FIRST_SYMBOL)
    first_days = [r["date"] for r in original["orders"]]
    assert min(first_days) == first["day"] and order["due"] == "2017-03-16"
    public = public_quote_witness()
    board = public["board"]["execution_day"]
    old = public["board"]["prior_close"]
    odd = public["odd"]["execution_day"]
    assert D(str(order["price"])) == quote_number(board[3])
    notional = quote_number(board[3]) * 1000
    normal_odd = int(D(str(order["filled_qty"]))) % 1000
    observed_odd_volume, observed_odd_price = quote_number(odd[2]), quote_number(odd[5])
    scope = {}
    for cap in (D(".005"), D(".01"), D(".02")):
        odd_quantity = min(normal_odd, int(observed_odd_volume * cap))
        modeled_gross = notional + observed_odd_price * odd_quantity
        scope[str(cap)] = dict(integer_board_quantity=1000, integer_odd_quantity=odd_quantity,
                              gross_ntd=modeled_gross, fees_ntd=modeled_gross * D(".0035"),
                              gross_difference_from_archived_fill_ntd=D(str(order["filled_gross"]))-modeled_gross)
    index = json_read(ATTR/"data-index.json")
    assert index["source_accounts"]["v5"]["sha256"] == digest(v5_path)
    annual = ATTR / "annual-bridge.json"
    assert digest(annual) == index["computed"]["annual-bridge.json"]
    bridge = json_read(annual)["v5"]["2019"]
    f = bridge["funding_totals"]
    gross = D(str(f["unfilled_paper_to_close"]))
    fee = D(str(f["unfilled_paper_fee"]))
    reference_loss=D(str(bridge["basis_only_cash_benchmark_check"]["gross_benchmark_break_even_nav_delta"]))
    audit = PRELABEL / "admission-audit.json"
    prelabel_clock = PRELABEL / "source-clock-manifest.json"

    return dict(
        tracks=dict(native_trace_sha256=digest(trace_file),v5_t2_ledger_sha256=digest(v5_path),
                    prelabel_sha256=s256_text(audit), source_clock_sha256=s256_text(prelabel_clock),
                    annual_bridge_sha256=digest(annual)),
        venue_public=public,
        first_action=dict(
            time="2017-03-14 OPEN", signal=first["decision_close"], retained_source_rows=first["source_rows"],
            retained_main_flags=0, archive_actions=first["action_count"], retained_opening_wallet=first["prior_state"],
            old_opening_route_evidence="UNKNOWN", quote_open_pct_over_prior_close=
            (quote_number(board[3])/quote_number(old[6])-1)*100, prior_observed_close=old[6],
            analyzed_t2_order=order, ordinary_daily_volume_unit="1000 shares",
            modeled_round_assumption="1000 at official open, if fillable; quote and daily volume do not certify opening queue",
            full_odd_request_for_integerized_archive=normal_odd, auction_volume=observed_odd_volume,
            auction_price=observed_odd_price, odd_percent_of_lane_needed=100*normal_odd/observed_odd_volume,
            sensitivity=scope, definitive_intent_and_fill="UNKNOWN"),
        bounded_2018_opening=dict(
            date=empty["day"], decision=empty["decision_close"], retained_rows=empty["source_rows"],
            retained_main_flags=empty["source_main_flags"], retained_continuous_wallet=empty["prior_state"],
            retained_continuous_actions=empty["action_count"], original_empty_wallet_intent="UNKNOWN",
            archive_disposition="Original selector full dual-lane evaluation/version/available-at/reject/suppress/evaluated-zero and first preopen ticket absent. A retained MAIN zero marker is not an evaluated-zero receipt."),
        year_2019_funding=dict(capped_decisions=int(f["unfunded_buy_tickets"]), cumulative_unfunded_ntd=f["unfunded_gross"],
                             marked_same_day_gross_difference_ntd=gross, proportional_fee_of_priced_unfunded=fee,
                             same_day_after_fee_difference_ntd=gross-fee, unpriced_base_ntd=f["unpriced_unfunded_gross"],
                             ratio_to_arithmetical_year_end_gap=(gross-fee)/reference_loss,
                             unknown_close_stock_days=bridge["unknown_quote_code_days"], unknown_rights=bridge["unknown_rights_events"],
                             cashflow_and_hold_path="UNKNOWN", rejected_preopen_population="UNKNOWN"),
        stop="New venue prices prove price/lot sensitivities but do not recover the strategy's contemporaneous decision universe or submission. A new matched portfolio replay would require a new source-admitted carrier and cannot be inferred from simulated orders."
    )


def risk_summary(episodes, nav_record):
    certified = recovery.episode_metrics(episodes)
    # Concentration is restricted to closed episodes with a separable known net.
    known = [(row["code"], D(row["net"])) for row in episodes if not row["unknown"]]
    per_code = defaultdict(D)
    for code, pnl in known:
        per_code[code] += pnl
    positives = sorted(((n, code) for code, n in per_code.items() if n > 0), reverse=True)
    denominator = sum((pnl for pnl, code in positives), D(0))
    total = sum(per_code.values(), D(0))
    best = max(known, key=lambda e:e[1])
    without_symbol = total - positives[0][0]
    gross_annual = {y:1+row["return_fraction"] for y,row in nav_record["annual"].items()}
    strongest = max(gross_annual,key=gross_annual.get)
    sensitivities = {year:prod(value for key,value in gross_annual.items() if key!=year)**(1/8)-1
                     for year in gross_annual}
    return dict(
        closed=certified, unknown_pnl_episodes=len(episodes)-len(known), closed_known_net_ntd=total,
        positive_net_ticker_denom_ntd=denominator,
        top1_share=positives[0][0]/denominator,
        top3_share=sum((pnl for pnl, code in positives[:3]), D(0))/denominator,
        top3=[dict(code=code, net_ntd=pnl) for pnl,code in positives[:3]],
        top1_removed_known_net_ntd=without_symbol,
        top3_removed_known_net_ntd=total-sum((pnl for pnl,code in positives[:3]), D(0)),
        largest_known_episode=dict(code=best[0], net_ntd=best[1]),
        largest_episode_removed_known_net_ntd=total-best[1],
        strongest_year=strongest, original_path_cagr_without_strongest_year=sensitivities[strongest],
        original_path_cagr_leave_each_year_out=sensitivities,
        original_path_2020=nav_record["annual"]["2020"], original_path_2022=nav_record["annual"]["2022"],
        interpretation="Attribution book only. Removal does not reallocate capital or establish a counterfactual NAV."
    )


def rebuild_robustness(prior):
    ledgers = {}
    days, settlement = calendars(ROOT)
    for name in ARM_NAMES:
        rec = prior["accounts"][name]
        path = ROOT / rec["ledger"]
        assert digest(path) == rec["ledger_sha256"]
        ledgers[name] = zipped(path)
    union = dict(positions=[dict(date=d,positions={}) for d in days],rights=[])
    for data in ledgers.values():
        for row, positions in zip(union["positions"],data["positions"],strict=True):
            assert row["date"] == positions["date"]
            row["positions"].update(positions["positions"])
        union["rights"].extend(data["rights"])
    market = recovery.quotes(ROOT, union, days)
    maturity = dict(zip(settlement[:-2], settlement[2:], strict=True))
    out = {}
    for name,data in ledgers.items():
        episodes, checks = recovery.trace(ROOT, data, days, maturity, market)
        assert checks["audit"] == "PASS" and checks["cap_exceedance_at_open_days"] == 0
        row = prior["accounts"][name]
        summary = risk_summary(episodes.completed,row)
        for k in ("wins","losses","ties","unknown","completed"):
            assert summary["closed"][k] == row["full"]["closed"][k], (name,k)
        out[name] = summary
        print(name, "archived episodes reconciled", summary["closed"]["completed"],flush=True)
    return out


def exact_stop(call):
    try:
        call()
    except ValueError as error:
        return str(error)
    raise AssertionError("The current gate unexpectedly allowed Job 6")


def transition_check():
    root = ROOT
    live = load_effective_authority(root)
    assert live["job"] == "JOB5" and live["job_active"] and not live["authorization"]["job6_authorized"]
    fields = {"mainline_job":"JOB6"}
    ordinary = exact_stop(lambda: authorize_input(root, fields))
    transition = exact_stop(lambda: job5_transition_owners(root, fields, base="", input_blob=""))
    assert ordinary == "JOB_AUTHORITY_MISMATCH" and transition == "JOB_TRANSITION_NOT_ALLOWED"
    receipt = OLD_ARCH / "jev-review-receipt.json"
    jev = json_read(receipt)
    assert not jev["outbound_data_sent"] and jev["service_requests"] == 0
    return dict(
        job="JOB5", stage="ACTIVE", job6_authorized=False, ordinary_guard=ordinary,
        transition_owner_guard=transition,
        existing_exact_event_verb="transition JOB4_5 JOB5",
        tested="Direct non-mutating authority functions; no transition/publish command or fake user event.",
        predecessor_gate="Existing transition also requires COMPLETE predecessor task and evidence; task COMPLETE does not close Job 5.",
        next_step="Capture Job 5 stage disposition evidence. A separately authorized governance change must add JOB5→JOB6 owner projection and exact direct user event over main, INPUT, STATE, proposed Job 6 INPUT, writer and checkout. Validate refusal and accepted cases before the coordinator presents the real authorization command.",
        prior_jev=dict(state=jev["state"],transport=jev["transport_status"],requests=jev["service_requests"],
                       sha256_utf8_lf=s256_text(receipt))
    )


def main():
    prior=json_read(PRIOR)
    assert not prior["uses_2026_outcomes"]
    write_json(HERE/"preopen-materiality.json",read_preopen(prior))
    write_json(HERE/"transition-check.json",transition_check())
    write_json(HERE/"robustness.json",rebuild_robustness(prior))


if __name__ == "__main__":
    main()
