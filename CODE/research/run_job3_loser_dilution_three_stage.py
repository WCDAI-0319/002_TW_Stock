"""Run the bounded Job3 FRONT/MIDDLE/BACK continuation on one matched engine.

All candidate cells share the frozen 2017-2025 trade carrier, current G ledger,
full-cohort target-weight replay, next-observable-open execution and yearly
reset semantics. Hindsight labels are fixed from the unmodified carrier and
are emitted only as diagnostics.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from CODE.rapid20.d62_proxy_failure_exit import apply_d62_failure_exit
from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job4_im_addreduce_lifecycle as im
from CODE.research.build_job4_target_weight_evidence import label_leaders
from CODE.research.run_job2_block_g_portfolio_nav import INITIAL_CAPITAL


TASK_ID = "JOB3-LOSER-DILUTION-THREE-STAGE-CONTINUATION-20260927"
OUTPUT_ROOT = Path("DATA/derived/job3_loser_dilution_three_stage_20260927")
FRONT_FACTORS = (0.50, 0.75)
BACK_VARIANT = "D62-F1-D1-CLOSE-DOWN-NEXTOPEN"
BACK_SCOPE = "I_REVENUE_UNCONFIRMED_AND_NOT_HIGH_PRECISION"
CELL_ORDER = (
    "BASE",
    "FRONT_ONLY",
    "MIDDLE_ONLY",
    "BACK_ONLY",
    "FRONT_MIDDLE",
    "MIDDLE_BACK",
    "FRONT_BACK",
    "FRONT_MIDDLE_BACK",
)


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalized_trades(path: Path) -> pd.DataFrame:
    trades = pd.read_csv(path, dtype={"code": str}, low_memory=False)
    for column in ("signal_date", "entry_date", "exit_date", "yearly_reset_eligibility_exit_date"):
        if column in trades:
            trades[column] = pd.to_datetime(trades[column], errors="raise")
            if trades[column].dt.year.gt(2025).any():
                raise ValueError(f"sealed 2026 date detected in {column}")
    trades["code"] = trades.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    if trades.empty or trades[["signal_date", "entry_date", "exit_date"]].isna().any().any():
        raise ValueError("trade carrier is empty or has missing chronology")
    if (trades.entry_date <= trades.signal_date).any():
        raise ValueError("carrier does not preserve signal-close then next-open chronology")
    if (trades.exit_date < trades.entry_date).any():
        raise ValueError("carrier contains exit before entry")
    required = {"tier_identity", "m_score", "current_cap", "i_revenue_confirmed", "tier"}
    if missing := required.difference(trades.columns):
        raise ValueError(f"carrier missing decision-time fields: {sorted(missing)}")
    return trades


def build_back_overlay(trades: pd.DataFrame, markets: dict[int, pd.DataFrame]) -> tuple[pd.DataFrame, dict[str, Any]]:
    base = trades.copy().reset_index(drop=True)
    base["_job3_row_id"] = np.arange(len(base), dtype=np.int64)
    base["holding_bd"] = pd.to_numeric(base.holding_sessions, errors="raise").astype(int)
    confirmed = base.i_revenue_confirmed.fillna(False).astype(bool)
    if {"positive_yoy", "accelerating_yoy"}.issubset(base.columns):
        replicated = base.positive_yoy.fillna(False).astype(bool) & base.accelerating_yoy.fillna(False).astype(bool)
        disagreement = int(confirmed.ne(replicated).sum())
    else:
        disagreement = None
    scope = ~confirmed & ~base.tier.astype(str).eq("HIGH_PRECISION")
    eligible = base.loc[scope].copy()
    market = pd.concat(markets.values(), ignore_index=True)
    market = market.loc[:, ["date", "code", "open", "high", "close"]].copy()
    market["date"] = pd.to_datetime(market.date, errors="raise")
    if market.date.dt.year.gt(2025).any():
        raise ValueError("sealed 2026 market row detected before BACK replay")
    overlay = apply_d62_failure_exit(eligible, market, BACK_VARIANT)
    applied = overlay.loc[overlay.failure_exit_applied.fillna(False).astype(bool)].copy()
    if not applied.empty:
        applied["exit_date"] = pd.to_datetime(applied.exit_date, errors="raise")
        by_id = applied.set_index("_job3_row_id")
        base = base.set_index("_job3_row_id", drop=False)
        for column in ("exit_date", "exit_price", "realized_return", "holding_sessions"):
            base.loc[by_id.index, column] = by_id[column]
        base = base.reset_index(drop=True)
    if (base.exit_date < base.entry_date).any():
        raise AssertionError("BACK overlay created exit before entry")
    if "yearly_reset_eligibility_exit_date" in base:
        eligibility_year = base.yearly_reset_eligibility_exit_date.dt.year
        exit_year = base.exit_date.dt.year
        if not eligibility_year.equals(exit_year):
            raise AssertionError("BACK overlay changed YEARLY_RESET frozen eligibility")
    by_year = applied.assign(year=applied.exit_date.dt.year).groupby("year").size().astype(int).to_dict() if not applied.empty else {}
    metadata = {
        "variant": BACK_VARIANT,
        "scope": BACK_SCOPE,
        "decision": "entry-session close below entry price; exit at following observable session open",
        "mfe_mae_or_future_labels_used_as_inputs": False,
        "eligible_trade_rows": int(scope.sum()),
        "applied_exit_rows": int(len(applied)),
        "applied_exit_rows_by_exit_year": {str(year): count for year, count in by_year.items()},
        "i_revenue_flag_crosscheck_disagreements": disagreement,
        "annual_eligibility_preserved": True,
    }
    return base.drop(columns=["_job3_row_id", "holding_bd"]), metadata


def make_scores(
    rows: pd.DataFrame,
    *,
    front_factor: float | None,
    middle_power: float,
    candidate_id: str,
) -> pd.DataFrame:
    scored = im.build_im_scores(rows, family=gxm.CURRENT_IM_FAMILY, ret20_tilt=1.0)
    if middle_power != 1.0:
        scored = gxm.concentration_scores(scored, candidate_id=candidate_id, power=middle_power)
    radar = scored.tier_identity.astype(str).str.endswith("_RADAR")
    if front_factor is not None:
        if front_factor not in FRONT_FACTORS:
            raise ValueError(f"unsupported FRONT factor: {front_factor}")
        if not radar.any():
            raise ValueError("no RADAR identities available for FRONT attribution")
        scored.loc[radar, "m_score"] *= float(front_factor)
    denom = scored.groupby("signal_date").m_score.transform("sum")
    if (~np.isfinite(denom) | denom.le(0)).any():
        raise ValueError("non-positive cross-sectional target denominator")
    scored["allocation_fraction"] = scored.current_cap * scored.m_score / denom
    scored["sized_allocation_fraction"] = scored.allocation_fraction
    scored["allocation_candidate_id"] = candidate_id
    scored["im_candidate_id"] = candidate_id
    return scored


def save_input_state(scored: pd.DataFrame, path: Path, *, front_factor: float | None, middle_power: float, back: bool) -> dict[str, Any]:
    columns = [
        "signal_date", "code", "lane", "tier", "tier_identity", "selector_id",
        "entry_date", "entry_price", "exit_date", "exit_price", "exit_reason",
        "current_cap", "m_score", "i_revenue_available", "i_revenue_confirmed",
        "d69_block", "d72_weak_repeat_pressure",
    ]
    state = scored.loc[:, [column for column in columns if column in scored.columns]].copy()
    path.parent.mkdir(parents=True, exist_ok=True)
    state.to_csv(path, index=False, compression="gzip", date_format="%Y-%m-%d")
    return {
        "path": str(path).replace("\\", "/"),
        "sha256": file_sha256(path),
        "rows": int(len(state)),
        "front_radar_multiplier": front_factor,
        "middle_im_score_power": middle_power,
        "back_rule_applied": back,
    }


def summarize_loser_capital_days(pnl_by_cell: dict[str, pd.DataFrame], output_root: Path) -> pd.DataFrame:
    baseline = pnl_by_cell["BASE"].copy()
    loser_rows = []
    for year, block in baseline.groupby("year", sort=True):
        ordered = block.sort_values(["captured_price_pnl_ntd", "code"], kind="mergesort")
        selected = ordered.head(len(ordered) // 2)
        for code in selected.code.astype(str).str.zfill(4):
            loser_rows.append({"year": int(year), "code": code})
    labels = pd.DataFrame(loser_rows).drop_duplicates(["year", "code"])
    records: list[dict[str, Any]] = []
    for cell in CELL_ORDER:
        path = output_root / "replays" / cell / "target_exposure_daily.csv.gz"
        exposure = pd.read_csv(path, dtype={"code": str}, compression="gzip", low_memory=False)
        exposure["code"] = exposure.code.astype(str).str.zfill(4)
        tagged = exposure.merge(labels.assign(baseline_bottom_half=True), on=["year", "code"], how="left", validate="many_to_one")
        loser = tagged.loc[tagged.baseline_bottom_half.fillna(False) & tagged.notional.gt(0)]
        records.append({
            "cell": cell,
            "frozen_label_basis": "CURRENT_G_CURRENT_IM_BASELINE_CODE_PNL_BOTTOM_HALF_BY_YEAR__DIAGNOSTIC_ONLY",
            "loser_code_days": int(loser[["year", "date", "code"]].drop_duplicates().shape[0]),
            "loser_capital_day_ntd_sessions": float(loser.notional.clip(lower=0).sum()),
            "loser_capital_day_million_ntd_sessions": float(loser.notional.clip(lower=0).sum() / INITIAL_CAPITAL),
        })
    result = pd.DataFrame(records)
    base_value = float(result.loc[result.cell.eq("BASE"), "loser_capital_day_ntd_sessions"].iloc[0])
    result["reduction_vs_base_ntd_sessions"] = base_value - result.loser_capital_day_ntd_sessions
    result["reduction_vs_base_pct"] = np.where(base_value > 0, 1.0 - result.loser_capital_day_ntd_sessions / base_value, np.nan)
    return result


def interaction_table(annual: pd.DataFrame) -> pd.DataFrame:
    lookup = {(row.candidate_id, int(row.year)): row for row in annual.itertuples(index=False)}
    ids = {
        "BASE": "BASE",
        "FRONT_ONLY": "FRONT_ONLY",
        "MIDDLE_ONLY": "MIDDLE_ONLY",
        "BACK_ONLY": "BACK_ONLY",
        "FRONT_MIDDLE": "FRONT_MIDDLE",
        "MIDDLE_BACK": "MIDDLE_BACK",
        "FRONT_BACK": "FRONT_BACK",
        "FRONT_MIDDLE_BACK": "FRONT_MIDDLE_BACK",
    }
    rows: list[dict[str, Any]] = []
    years = sorted(annual.year.unique())
    for year in years:
        r = {key: lookup[(candidate, int(year))] for key, candidate in ids.items()}
        for metric in ("yearly_return", "formal_0050_excess"):
            b = float(getattr(r["BASE"], metric))
            f = float(getattr(r["FRONT_ONLY"], metric))
            m = float(getattr(r["MIDDLE_ONLY"], metric))
            back = float(getattr(r["BACK_ONLY"], metric))
            fm = float(getattr(r["FRONT_MIDDLE"], metric))
            mb = float(getattr(r["MIDDLE_BACK"], metric))
            fb = float(getattr(r["FRONT_BACK"], metric))
            fmb = float(getattr(r["FRONT_MIDDLE_BACK"], metric))
            rows.append({
                "year": int(year), "metric": metric, "unit": "percentage_points",
                "front_marginal_pp": (f - b) * 100,
                "middle_marginal_pp": (m - b) * 100,
                "back_marginal_pp": (back - b) * 100,
                "front_middle_interaction_pp": (fm - f - m + b) * 100,
                "middle_back_interaction_pp": (mb - m - back + b) * 100,
                "front_back_interaction_pp": (fb - f - back + b) * 100,
                "triple_interaction_residual_pp": (fmb - fm - mb - fb + f + m + back - b) * 100,
                "triple_minus_additive_pp": (fmb - (f + m + back - 2 * b)) * 100,
            })
    return pd.DataFrame(rows)


def run(args: argparse.Namespace) -> None:
    args.output_root.mkdir(parents=True, exist_ok=True)
    source_trade_hash = file_sha256(args.trades)
    trades = normalized_trades(args.trades)
    market_manifest = json.loads(gxm.DEFAULT_OUTPUT.joinpath("input_manifest.json").read_text(encoding="utf-8"))
    expected_trade_hash = market_manifest["sources"]["candidate_trade_sha256"]
    if source_trade_hash != expected_trade_hash:
        raise ValueError(f"candidate trade source hash mismatch: {source_trade_hash} != {expected_trade_hash}")
    for required in (args.g_ledger, args.source / "01_Raw_Market_2017_2021.zip", args.source / "02_Raw_Market_2022_2025.zip", gxm.BENCHMARK, gxm.CODE_PNL_REFERENCE):
        if not required.exists():
            raise FileNotFoundError(required)
    g_hash = file_sha256(args.g_ledger)
    g = pd.read_csv(args.g_ledger)
    g["decision_date"] = pd.to_datetime(g.decision_date, errors="raise")
    if g.decision_date.dt.year.gt(2025).any():
        raise ValueError("sealed 2026 G date detected")
    original_g = gxm.make_g_profile(g, "CURRENT")
    markets = gxm.load_markets(args.source)
    diagnostic_labels = label_leaders(trades)
    back_trades, back_metadata = build_back_overlay(trades, markets)
    base_scores = make_scores(trades, front_factor=None, middle_power=1.0, candidate_id="BASE")

    cases: dict[str, tuple[pd.DataFrame, float | None, float, bool]] = {}
    for factor in FRONT_FACTORS:
        cases[f"FRONT_RADAR_{int(factor * 100):03d}"] = (trades, factor, 1.0, False)
    definitions = {
        "BASE": (None, 1.0, False),
        "FRONT_ONLY": (0.50, 1.0, False),
        "MIDDLE_ONLY": (None, 1.20, False),
        "BACK_ONLY": (None, 1.0, True),
        "FRONT_MIDDLE": (0.50, 1.20, False),
        "MIDDLE_BACK": (None, 1.20, True),
        "FRONT_BACK": (0.50, 1.0, True),
        "FRONT_MIDDLE_BACK": (0.50, 1.20, True),
    }
    scored_by_cell: dict[str, pd.DataFrame] = {"BASE": base_scores}
    for cell, (factor, power, back) in definitions.items():
        row_source = back_trades if back else trades
        scored_by_cell[cell] = make_scores(row_source, front_factor=factor, middle_power=power, candidate_id=cell)

    outputs: dict[str, pd.DataFrame] = {}
    pnl_by_cell: dict[str, pd.DataFrame] = {}
    lineage: dict[str, dict[str, Any]] = {}
    for cell in (*cases.keys(), *CELL_ORDER):
        if cell in outputs:
            continue
        if cell.startswith("FRONT_RADAR_"):
            factor = int(cell.rsplit("_", 1)[1]) / 100.0
            scored = make_scores(trades, front_factor=factor, middle_power=1.0, candidate_id=cell)
            back = False
        else:
            factor, power, back = definitions[cell]
            scored = scored_by_cell[cell]
        state_info = save_input_state(
            scored,
            args.output_root / "candidate_states" / f"{cell.lower()}_input_state.csv.gz",
            front_factor=factor, middle_power=(power if not cell.startswith("FRONT_RADAR_") else 1.0), back=back,
        )
        replay_id = cell
        annual, _state, pnl = gxm.replay_candidate(
            candidate_id=replay_id,
            scored_trades=scored,
            g=original_g,
            g_profile="CURRENT",
            markets=markets,
            source=args.source,
            original_g=g,
            output_root=args.output_root,
            diagnostic_labels=diagnostic_labels,
            capture_exposure=cell in CELL_ORDER,
        )
        outputs[cell] = annual
        pnl_by_cell[cell] = pnl
        lineage[cell] = state_info
        print(f"COMPLETED {cell}", flush=True)

    annual_matrix = pd.concat([outputs[cell] for cell in CELL_ORDER], ignore_index=True)
    annual_matrix.to_csv(args.output_root / "matched_seven_cell_annual_metrics.csv", index=False)
    interactions = interaction_table(annual_matrix)
    interactions.to_csv(args.output_root / "matched_seven_cell_interactions.csv", index=False)
    loser_metrics = summarize_loser_capital_days(pnl_by_cell, args.output_root)
    loser_metrics.to_csv(args.output_root / "matched_loser_capital_days.csv", index=False)

    summary_rows = []
    for cell, rows in annual_matrix.groupby("candidate_id", sort=False):
        invested = rows.loc[rows.year.between(2018, 2025)]
        without_strongest = invested.loc[invested.year.ne(2020)]
        summary_rows.append({
            "cell": cell,
            "mean_return_2018_2025": float(invested.yearly_return.mean()),
            "mean_0050_excess_2018_2025": float(invested.formal_0050_excess.mean()),
            "mean_excess_excluding_2020": float(without_strongest.formal_0050_excess.mean()),
            "worst_mdd_2018_2025": float(invested.mdd.min()),
            "mean_gross_utilization": float(invested.mean_gross_utilization.mean()),
            "mean_effective_holdings": float(invested.mean_effective_holdings.mean()),
            "mean_top_decile_capital_day_share": float(invested.top_decile_capital_day_share.mean()),
            "mean_top_quartile_capital_day_share": float(invested.top_quartile_capital_day_share.mean()),
            "mean_turnover_notional": float(invested.turnover_notional.mean()),
            "mean_2022_return": float(invested.loc[invested.year.eq(2022), "yearly_return"].iloc[0]),
            "2022_mdd": float(invested.loc[invested.year.eq(2022), "mdd"].iloc[0]),
            "max_cap_shortfall": float(invested.maximum_cap_shortfall.max()),
            "max_gross_pnl_reconciliation_abs_ntd": float(invested.gross_code_pnl_reconciliation_ntd.abs().max()),
            "all_cap_invariants_pass": bool(invested.all_open_cap_invariants_pass.all()),
        })
    summaries = pd.DataFrame(summary_rows).merge(loser_metrics, on="cell", how="left", validate="one_to_one")
    summaries.to_csv(args.output_root / "matched_seven_cell_summary.csv", index=False)

    cost_rows = []
    selected = {"BASE": base_scores, "FRONT_MIDDLE_BACK": scored_by_cell["FRONT_MIDDLE_BACK"]}
    for cell, scored in selected.items():
        row_source = back_trades if cell == "FRONT_MIDDLE_BACK" else trades
        if cell == "FRONT_MIDDLE_BACK":
            scored = make_scores(row_source, front_factor=0.50, middle_power=1.20, candidate_id=f"{cell}_COST")
        for bps in (5.0, 10.0, 25.0):
            candidate_id = f"{cell}_COST_{int(bps)}BPS"
            scored_cost = scored.copy()
            cost_annual, _state, _pnl = gxm.replay_candidate(
                candidate_id=candidate_id,
                scored_trades=scored_cost,
                g=original_g,
                g_profile="CURRENT",
                markets=markets,
                source=args.source,
                original_g=g,
                output_root=args.output_root,
                diagnostic_labels=diagnostic_labels,
                transaction_cost_bps=bps,
                capture_exposure=False,
            )
            row = cost_annual.loc[cost_annual.year.between(2018, 2025)].copy()
            cost_rows.append({
                "cell": cell,
                "transaction_cost_bps": bps,
                "mean_return_2018_2025": float(row.yearly_return.mean()),
                "mean_0050_excess_2018_2025": float(row.formal_0050_excess.mean()),
                "worst_mdd_2018_2025": float(row.mdd.min()),
                "all_cap_invariants_pass": bool(row.all_open_cap_invariants_pass.all()),
                "max_gross_pnl_reconciliation_abs_ntd": float(row.gross_code_pnl_reconciliation_ntd.abs().max()),
                "mean_transaction_cost_ntd": float(row.transaction_cost_ntd.mean()),
            })
            print(f"COMPLETED {candidate_id}", flush=True)
    pd.DataFrame(cost_rows).to_csv(args.output_root / "matched_cost_sensitivity.csv", index=False)

    factor_summaries = []
    for cell in ("FRONT_RADAR_050", "FRONT_RADAR_075"):
        rows = outputs[cell].loc[outputs[cell].year.between(2018, 2025)]
        factor_summaries.append({
            "candidate": cell,
            "mean_0050_excess_2018_2025": float(rows.formal_0050_excess.mean()),
            "mean_0050_excess_excluding_2020": float(rows.loc[rows.year.ne(2020), "formal_0050_excess"].mean()),
            "2022_return": float(rows.loc[rows.year.eq(2022), "yearly_return"].iloc[0]),
            "worst_mdd": float(rows.mdd.min()),
            "all_cap_invariants_pass": bool(rows.all_open_cap_invariants_pass.all()),
        })
    pd.DataFrame(factor_summaries).to_csv(args.output_root / "front_adjacent_parameter_sensitivity.csv", index=False)

    manifest = {
        "task_id": TASK_ID,
        "status": "RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "data_window": "2017-01-01/2025-12-31",
        "portfolio_basis": "YEARLY_RESET",
        "execution": "NEXT_OBSERVABLE_OPEN__CORRECTED_FULL_COHORT_TARGET_WEIGHTS__SAME_CURRENT_G__ZERO_COST_MAIN_MATRIX",
        "current_g_ledger_sha256": g_hash,
        "candidate_trade_sha256": source_trade_hash,
        "market_archive_sha256": {
            "2017_2021": file_sha256(args.source / "01_Raw_Market_2017_2021.zip"),
            "2022_2025": file_sha256(args.source / "02_Raw_Market_2022_2025.zip"),
        },
        "benchmark_sha256": file_sha256(gxm.BENCHMARK),
        "code_pnl_reference_sha256": file_sha256(gxm.CODE_PNL_REFERENCE),
        "runner_sha256": file_sha256(Path(__file__)),
        "engine_sha256": file_sha256(Path(gxm.__file__)),
        "front_rule": "multiply decision-time RADAR tier identity score by 0.50, then normalize same-date full-cohort targets",
        "front_adjacent_factors": list(FRONT_FACTORS),
        "middle_rule": "CURRENT_G__IM_POWER_STRONG_120; fixed score power 1.20",
        "back_rule": back_metadata,
        "common_hindsight_labels": "fixed from unmodified carrier or CURRENT_G_CURRENT_IM code-PnL; diagnostics only",
        "matrix_cells": list(CELL_ORDER),
        "candidate_state_lineage": lineage,
        "main_matrix_all_cap_invariants_pass": bool(annual_matrix.loc[annual_matrix.year.between(2018, 2025), "all_open_cap_invariants_pass"].all()),
        "main_matrix_max_cap_shortfall": float(annual_matrix.loc[annual_matrix.year.between(2018, 2025), "maximum_cap_shortfall"].max()),
        "main_matrix_max_gross_pnl_reconciliation_abs_ntd": float(annual_matrix.loc[annual_matrix.year.between(2018, 2025), "gross_code_pnl_reconciliation_ntd"].abs().max()),
        "2022_is_mandatory_downside_control": True,
        "strongest_year_excluded_for_sensitivity": 2020,
        "market_pit_status": market_manifest.get("market_pit_status"),
        "formal_claim_status": "PIT_PROXY_RESEARCH_ONLY__NOT_PIT_CERTIFIED",
    }
    (args.output_root / "three_stage_lineage_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, default=gxm.DEFAULT_TRADES)
    parser.add_argument("--g-ledger", type=Path, default=gxm.DEFAULT_G)
    parser.add_argument("--source", type=Path, default=gxm.DEFAULT_SOURCE)
    parser.add_argument("--output-root", type=Path, default=OUTPUT_ROOT)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
