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
        "LIQUIDITY_OBSERVABLE_20D": portfolio_root / "portfolio_nav_liquidity_obs20_20260921_v1" / "yearly_reset_portfolio_profit_sum.csv",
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
        rows.append(annual)
    matrix = pd.concat(rows, ignore_index=True).sort_values(["candidate_id", "year"], kind="mergesort")
    baseline = matrix.loc[matrix.candidate_id.eq("FROZEN_OBSERVABLE_10D")].copy()
    comparison = (
        matrix.groupby("candidate_id", as_index=False)
        .agg(mean_year_end_value_ntd=("strategy_year_end_value", "mean"), profit_sum_ntd=("strategy_year_end_value", lambda x: float((x - 1_000_000).sum())), mean_excess_return=("excess_return", "mean"), mean_excess_ending_wealth_ntd=("excess_ending_wealth_ntd", "mean"), years_meeting_0050_floor=("excess_return", lambda x: int((x >= 0).sum())), worst_mdd=("strategy_mdd", "min"), mean_mdd=("strategy_mdd", "mean"), mean_utilization=("mean_gross_utilization", "mean"), mean_idle_cash=("mean_idle_cash", "mean"))
        .sort_values("mean_excess_ending_wealth_ntd", ascending=False, kind="mergesort")
    )
    interactions = pd.DataFrame([
        {"pair": "Alpha x G", "test_basis": "frozen identities plus published G state/cap", "finding": "Not independently identified: no authorized alternate Alpha candidate; report only state-conditioned utilization.", "causal_status": "UNIDENTIFIED"},
        {"pair": "Alpha x liquidity", "test_basis": "OBS10 versus no-filter/5D/20D frozen-identity portfolio replays", "finding": "OBS10 has best mean ending wealth among tested policies; no-filter improves 2025 but loses full-period wealth.", "causal_status": "EVIDENCE_BACKED_POLICY_COMPARISON"},
        {"pair": "G x liquidity", "test_basis": "same liquidity alternatives under frozen G cap schedule", "finding": "No tested liquidity alternative improves benchmark-relative mean wealth over OBS10.", "causal_status": "EVIDENCE_BACKED_POLICY_COMPARISON"},
        {"pair": "G x Allocation/Sizing", "test_basis": "frozen equal-score/uncapped-M portfolio output", "finding": "Not independently identified: allocation and sizing are not varied in this bounded evidence set.", "causal_status": "UNIDENTIFIED"},
        {"pair": "G x Execution", "test_basis": "0D/1D/2D/3D cap-raise confirmation replay", "finding": "All delayed re-risking challengers lose primary wealth; cuts remain immediate.", "causal_status": "FALSIFIED_REPAIR_PATH"},
        {"pair": "liquidity x Allocation/utilization", "test_basis": "liquidity portfolio annual utilization/idle cash", "finding": "Alternatives do not produce a compensating utilization/wealth improvement over OBS10.", "causal_status": "EVIDENCE_BACKED_POLICY_COMPARISON"},
        {"pair": "Profit/Exit x regime", "test_basis": "frozen exit identities and yearly portfolio diagnostic", "finding": "No alternate Exit policy is authorized or identified; 2022 remains downside positive control.", "causal_status": "UNIDENTIFIED"},
        {"pair": "Select/Entry x regime", "test_basis": "frozen Job1 identities and annual benchmark gaps", "finding": "2019/2024/2025 deficits diagnose participation but do not identify a causal Select/Entry alteration under frozen-source limits.", "causal_status": "UNIDENTIFIED"},
    ])
    output_dir.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(output_dir / "yearly_benchmark_failure_mode_matrix.csv", index=False)
    comparison.to_csv(output_dir / "repair_candidate_comparison.csv", index=False)
    interactions.to_csv(output_dir / "cross_module_interaction_matrix.csv", index=False)
    result = {"status": "JOB3_REVISION_ATTRIBUTION_AND_REPAIR_EVIDENCE_COMPLETE", "uses_2026_outcomes": False, "benchmark_status": "FORMAL_SOURCE_BACKED_0050_TOTAL_RETURN", "market_pit_status": "PIT_PROXY_RESEARCH_ONLY", "candidate_count": int(len(comparison)), "baseline_years_meeting_0050_floor": int(comparison.loc[comparison.candidate_id.eq('FROZEN_OBSERVABLE_10D'), 'years_meeting_0050_floor'].iloc[0])}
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
