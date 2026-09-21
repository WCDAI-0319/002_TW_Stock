"""Build the bounded Job3 revision benchmark/failure/repair evidence tables."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
FOCAL = {
    2017: "ZERO_TRADE_COVERAGE_BOUNDARY",
    2018: "DEFENSIVE_OUTCOME_WITH_HIGH_MDD",
    2019: "BULL_PARTICIPATION_DEFICIT",
    2020: "POSITIVE_EXCESS_RETURN",
    2021: "POSITIVE_EXCESS_RETURN_WITH_HIGHER_MDD",
    2022: "DOWNSIDE_PROTECTION_POSITIVE_CONTROL",
    2023: "MODEST_BULL_PARTICIPATION_DEFICIT",
    2024: "BULL_PARTICIPATION_DEFICIT",
    2025: "ALPHA_LIQUIDITY_EXECUTION_INTERACTION_WEAKNESS",
}


def _annual(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    return frame.rename(columns={"year_end_value": "strategy_year_end_value", "yearly_return": "strategy_return", "mdd": "strategy_mdd"})


def build(benchmark_path: Path, portfolio_root: Path, reentry_root: Path, output_dir: Path) -> dict[str, object]:
    benchmark = pd.read_csv(benchmark_path).rename(columns={"year_end_value_ntd": "benchmark_year_end_value", "total_return": "benchmark_return", "mdd": "benchmark_mdd"})
    candidates = {
        "FROZEN_OBSERVABLE_10D": portfolio_root / "portfolio_nav_forced_exit_obs10_20260921_v1" / "yearly_reset_portfolio_profit_sum.csv",
        "LIQUIDITY_NO_FILTER": portfolio_root / "portfolio_nav_forced_exit_nofilter_20260921_v1" / "yearly_reset_portfolio_profit_sum.csv",
        "LIQUIDITY_OBSERVABLE_5D": portfolio_root / "portfolio_nav_forced_exit_obs5_20260921_v1" / "yearly_reset_portfolio_profit_sum.csv",
        "LIQUIDITY_OBSERVABLE_20D": portfolio_root / "portfolio_nav_forced_exit_obs20_20260921_v1" / "yearly_reset_portfolio_profit_sum.csv",
    }
    for days in range(4):
        candidates[f"REENTRY_CONFIRM_{days}D"] = reentry_root / f"reentry_confirmation_{days}d_20260921_v1" / "yearly_reset_portfolio_profit_sum.csv"
    rows = []
    for candidate_id, path in candidates.items():
        annual = _annual(path).merge(benchmark, on="year", how="inner", validate="one_to_one")
        annual["candidate_id"] = candidate_id
        annual["excess_return"] = annual.strategy_return - annual.benchmark_return
        annual["excess_ending_wealth_ntd"] = annual.strategy_year_end_value - annual.benchmark_year_end_value
        annual["failure_mode"] = annual.year.map(FOCAL)
        annual["benchmark_floor_evaluable"] = annual.year.ne(2017)
        annual["meets_0050_floor_evaluable"] = annual.benchmark_floor_evaluable & annual.excess_return.ge(0)
        rows.append(annual)
    matrix = pd.concat(rows, ignore_index=True).sort_values(["candidate_id", "year"], kind="mergesort")
    baseline = matrix.loc[matrix.candidate_id.eq("FROZEN_OBSERVABLE_10D")].copy()
    comparison = (
        matrix.groupby("candidate_id", as_index=False)
        .agg(mean_year_end_value_ntd=("strategy_year_end_value", "mean"), profit_sum_ntd=("strategy_year_end_value", lambda x: float((x - 1_000_000).sum())), mean_excess_return=("excess_return", "mean"), mean_excess_ending_wealth_ntd=("excess_ending_wealth_ntd", "mean"), years_meeting_0050_floor_evaluable=("meets_0050_floor_evaluable", "sum"), evaluable_years=("benchmark_floor_evaluable", "sum"), worst_mdd=("strategy_mdd", "min"), mean_mdd=("strategy_mdd", "mean"), mean_utilization=("mean_gross_utilization", "mean"), mean_idle_cash=("mean_idle_cash", "mean"))
        .sort_values("mean_excess_ending_wealth_ntd", ascending=False, kind="mergesort")
    )
    interactions = pd.DataFrame([
        {"pair": "Alpha x G", "test_basis": "job81r yearly alpha stability plus G ledger", "finding": "Native alpha exists by lane/tier/year, but no row-level native-label x G counterfactual is retained; a year-level join is ecological only.", "causal_status": "UNIDENTIFIED"},
        {"pair": "Alpha x liquidity", "test_basis": "OBS10 selected ledger and candidate summary", "finding": "OBS10 retains 496,969 and excludes 18,119 identities; selected ledger has no excluded rows, so no inclusion-versus-exclusion alpha differential is identifiable.", "causal_status": "UNIDENTIFIED"},
        {"pair": "G x liquidity", "test_basis": "frozen-G no-filter/5D/10D/20D portfolio replays", "finding": "OBS10 beats no-filter mean year-end by NT$27,068.81 but loses NT$25,194.49 in 2025; this is policy comparison, not a state-conditioned causal estimate.", "causal_status": "EVIDENCE_BACKED_POLICY_COMPARISON"},
        {"pair": "G x Allocation/Sizing", "test_basis": "selected OBS10 ledger and frozen allocation/sizing modules", "finding": "Structural mapping only: m_score=max_position_share=1 and G caps allocation (GREEN to 1.0, YELLOW to .8, ORANGE to .5, RED to 0).", "causal_status": "MECHANICAL_NOT_CAUSAL"},
        {"pair": "G x Execution", "test_basis": "cap-reduction ledger and 0D/1D/2D/3D replay", "finding": "NT$69.5143m/NT$175.3945m turnover (39.63%) is cap reduction; 99.04% occurs on 232 lower-cap days. Delayed re-risking still loses wealth.", "causal_status": "ACCOUNTING_ATTRIBUTION_AND_FALSIFIED_REPAIR"},
        {"pair": "liquidity x Allocation/utilization", "test_basis": "cross-candidate execution matrix", "finding": "OBS10 utilization/idle cash .60528/.39472 versus no-filter .61013/.38987; lower utilization accompanies higher wealth, but economic causality is not identified.", "causal_status": "MECHANICAL_NOT_CAUSAL"},
        {"pair": "Profit/Exit x regime", "test_basis": "frozen Job1 exit ledger and G ledger", "finding": "No exit-regime field is retained. Signal-time G state must not be relabelled as exit regime.", "causal_status": "UNIDENTIFIED"},
        {"pair": "Select/Entry x regime", "test_basis": "OBS10 selected ledger at signal-time", "finding": "Signal-time lane/tier/G descriptive splits exist, but regime conditions opportunity set and no randomized counterfactual exists.", "causal_status": "DESCRIPTIVE_ONLY"},
    ])
    output_dir.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(output_dir / "yearly_benchmark_failure_mode_matrix.csv", index=False)
    comparison.to_csv(output_dir / "repair_candidate_comparison.csv", index=False)
    interactions.to_csv(output_dir / "cross_module_interaction_matrix.csv", index=False)
    result = {"status": "JOB3_REVISION_ATTRIBUTION_AND_REPAIR_EVIDENCE_COMPLETE", "uses_2026_outcomes": False, "benchmark_status": "FORMAL_SOURCE_BACKED_0050_TOTAL_RETURN", "market_pit_status": "PIT_PROXY_RESEARCH_ONLY", "candidate_count": int(len(comparison)), "baseline_years_meeting_0050_floor_evaluable": int(comparison.loc[comparison.candidate_id.eq('FROZEN_OBSERVABLE_10D'), 'years_meeting_0050_floor_evaluable'].iloc[0]), "baseline_evaluable_years": int(comparison.loc[comparison.candidate_id.eq('FROZEN_OBSERVABLE_10D'), 'evaluable_years'].iloc[0])}
    (output_dir / "job3_revision_evidence_manifest.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark-path", type=Path, default=ROOT / "DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv")
    parser.add_argument("--portfolio-root", type=Path, default=ROOT / "DATA/derived/job2_block_g")
    parser.add_argument("--reentry-root", type=Path, default=ROOT / "DATA/derived/job3_attribution")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "DATA/derived/job3_revision/attribution_repair_20260921")
    args = parser.parse_args()
    print(json.dumps(build(**vars(args)), indent=2))
