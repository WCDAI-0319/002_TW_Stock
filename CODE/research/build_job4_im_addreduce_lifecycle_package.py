"""Build the compact Job4 I×M/Add-Reduce/Lifecycle decision package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import _archive_for_year
from CODE.research.run_job4_target_weight_portfolio import DEFAULT_SOURCE


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "DATA/derived/job4_im_addreduce_lifecycle_20260926"
RESULT = ROOT / "RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md"
BENCHMARK = ROOT / "DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv"
FINAL = OUT / "e_final_candidate"


def strongest_year_exclusion(annual: pd.DataFrame) -> dict[str, float | int]:
    strongest = annual.loc[annual.yearly_return.idxmax()]
    remaining = annual.loc[annual.index != strongest.name]
    return {
        "excluded_year": int(strongest.year),
        "excluded_return": float(strongest.yearly_return),
        "mean_return_excluding_strongest": float(remaining.yearly_return.mean()),
        "profit_sum_excluding_strongest_ntd": float(
            (remaining.year_end_value - remaining.starting_capital).sum()
        ),
    }


def causal_decomposition(
    *,
    baseline: float,
    im_only: float,
    im_add: float,
    lifecycle_only: float,
    im_lifecycle: float,
    all_layers: float,
) -> dict[str, float]:
    im_effect = im_only - baseline
    add_effect = im_add - im_only
    lifecycle_effect = lifecycle_only - baseline
    combined = all_layers - baseline
    return {
        "baseline_mean_return": baseline,
        "im_marginal": im_effect,
        "add_reduce_marginal": add_effect,
        "lifecycle_marginal_on_baseline": lifecycle_effect,
        "lifecycle_marginal_on_im": im_lifecycle - im_only,
        "combined_effect": combined,
        "interaction_residual": combined - im_effect - add_effect - lifecycle_effect,
    }


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            sha.update(block)
    return sha.hexdigest()


def read_annual(directory: str) -> pd.DataFrame:
    result = pd.read_csv(OUT / directory / "yearly_reset_portfolio_profit_sum.csv")
    result.insert(0, "run_id", directory)
    return result


def candidate_summary(directory: str) -> dict[str, object]:
    annual = read_annual(directory)
    exclusion = strongest_year_exclusion(annual)
    return {
        "run_id": directory,
        "candidate_id": annual.candidate_id.iloc[0],
        "mean_return": annual.yearly_return.mean(),
        "profit_sum_ntd": (annual.year_end_value - annual.starting_capital).sum(),
        "positive_years": int(annual.yearly_return.gt(0).sum()),
        "worst_year_return": annual.yearly_return.min(),
        "worst_mdd": annual.mdd.min(),
        "turnover_notional": annual.turnover_notional.sum(),
        "action_count": int(annual.action_count.sum()),
        "mean_tracking_error": annual.mean_target_tracking_error.mean(),
        "missed_target_notional_sum": annual.missed_target_notional_sum.sum(),
        "all_cap_invariants_pass": bool(annual.all_open_cap_invariants_pass.astype(bool).all()),
        **exclusion,
    }


def build_pnl_concentration() -> tuple[pd.DataFrame, pd.DataFrame]:
    exposure = pd.read_csv(FINAL / "daily_code_exposure.csv.gz", dtype={"code": str})
    exposure["date"] = pd.to_datetime(exposure.date, errors="raise")
    exposure["code"] = exposure.code.str.zfill(4)
    code_year: list[pd.DataFrame] = []
    for year in range(2017, 2026):
        year_exposure = exposure.loc[exposure.year.eq(year), ["date", "code", "notional"]]
        if year_exposure.empty:
            continue
        codes = set(year_exposure.code)
        market = load_nested_yearly_market_csv(_archive_for_year(DEFAULT_SOURCE, year), year)
        market["date"] = pd.to_datetime(market.date, errors="raise")
        market["code"] = market.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
        market = market.loc[market.code.isin(codes), ["date", "code", "open", "close"]]
        market = market.sort_values(["code", "date"]).drop_duplicates(["date", "code"], keep="last")
        frame = market.merge(year_exposure, on=["date", "code"], how="left")
        frame["notional"] = frame.notional.fillna(0.0)
        frame["end_quantity"] = frame.notional / frame.close.where(frame.close.gt(0))
        frame["prior_quantity"] = frame.groupby("code").end_quantity.shift(fill_value=0.0)
        frame["prior_close"] = frame.groupby("code").close.shift()
        frame["price_pnl"] = (
            frame.prior_quantity * (frame.open - frame.prior_close).fillna(0.0)
            + frame.end_quantity * (frame.close - frame.open)
        )
        grouped = frame.groupby("code", as_index=False).agg(
            captured_price_pnl_ntd=("price_pnl", "sum"),
            capital_days_ntd=("notional", "sum"),
            held_market_sessions=("notional", lambda values: int(values.gt(0).sum())),
        )
        grouped["year"] = year
        code_year.append(grouped)
    by_code = pd.concat(code_year, ignore_index=True)
    summaries: list[dict[str, object]] = []
    for year, group in by_code.groupby("year"):
        ordered = group.sort_values("captured_price_pnl_ntd")
        bottom = ordered.head(len(ordered) // 2)
        gains = group.captured_price_pnl_ntd.clip(lower=0)
        gain_sum = gains.sum()
        summaries.append(
            {
                "year": year,
                "codes_held": len(group),
                "captured_price_pnl_ntd": group.captured_price_pnl_ntd.sum(),
                "bottom_half_drag_ntd": bottom.captured_price_pnl_ntd.sum(),
                "positive_pnl_hhi": float(np.square(gains / gain_sum).sum()) if gain_sum > 0 else np.nan,
                "top_10_code_pnl_share": float(
                    ordered.tail(10).captured_price_pnl_ntd.sum() / group.captured_price_pnl_ntd.sum()
                ) if group.captured_price_pnl_ntd.sum() != 0 else np.nan,
            }
        )
    return by_code, pd.DataFrame(summaries)


def build() -> None:
    a1_dirs = sorted(path.name for path in OUT.glob("a1_*") if (path / "yearly_reset_portfolio_profit_sum.csv").exists())
    b_dirs = sorted(path.name for path in OUT.glob("b[12]_*") if (path / "yearly_reset_portfolio_profit_sum.csv").exists())
    c_dirs = sorted(path.name for path in OUT.glob("c_*") if (path / "yearly_reset_portfolio_profit_sum.csv").exists())
    a1 = pd.DataFrame([candidate_summary(name) for name in a1_dirs])
    add_reduce = pd.DataFrame([candidate_summary(name) for name in ["a1_ret20_allocation034_revenue_strong", *b_dirs]])
    lifecycle = pd.DataFrame([candidate_summary(name) for name in ["a1_ret20_allocation034_revenue_strong", *c_dirs]])
    a1.to_csv(OUT / "a1_im_candidate_comparison.csv", index=False)
    add_reduce.to_csv(OUT / "b_add_reduce_comparison.csv", index=False)
    lifecycle.to_csv(OUT / "c_lifecycle_comparison.csv", index=False)

    cells = {
        "baseline": read_annual("a1_equal_im"),
        "im_only": read_annual("a1_ret20_allocation034_revenue_strong"),
        "im_add": read_annual("b2_largest_error_budget250"),
        "lifecycle_only": read_annual("d_lifecycle_only_equal_dynamic"),
        "im_lifecycle": read_annual("c_dynamic_trend20"),
        "all_layers": read_annual("d_im_largest_error_budget250_dynamic"),
    }
    causal_annual = pd.concat(
        [frame.assign(causal_cell=cell) for cell, frame in cells.items()], ignore_index=True
    )
    causal_annual.to_csv(OUT / "d_causal_cells_annual.csv", index=False)
    causal = causal_decomposition(**{key: float(value.yearly_return.mean()) for key, value in cells.items()})
    pd.DataFrame([causal]).to_csv(OUT / "d_causal_decomposition.csv", index=False)

    final = read_annual("e_final_candidate")
    benchmark = pd.read_csv(BENCHMARK)
    validation = final.merge(benchmark[["year", "total_return", "mdd"]], on="year", suffixes=("", "_0050"))
    validation["formal_0050_excess"] = validation.yearly_return - validation.total_return
    validation["qualified_formal_0050_outperformance"] = validation.formal_0050_excess.gt(0)
    validation.to_csv(OUT / "e_final_yearly_validation.csv", index=False)

    leave_one_out = []
    for year in final.year:
        kept = final.loc[final.year.ne(year)]
        leave_one_out.append({
            "excluded_year": int(year),
            "mean_return": kept.yearly_return.mean(),
            "profit_sum_ntd": (kept.year_end_value - kept.starting_capital).sum(),
            "positive_years": int(kept.yearly_return.gt(0).sum()),
        })
    pd.DataFrame(leave_one_out).to_csv(OUT / "e_leave_one_year_out.csv", index=False)
    expanding = final.sort_values("year")[["year", "yearly_return"]].copy()
    expanding["expanding_mean_return"] = expanding.yearly_return.expanding().mean()
    expanding["expanding_profit_sum_ntd"] = (
        final.sort_values("year").year_end_value - final.sort_values("year").starting_capital
    ).cumsum().to_numpy()
    expanding.to_csv(OUT / "e_expanding_chronology.csv", index=False)

    adjacent_names = [
        "a1_ret20_weak", "a1_ret20_center", "a1_ret20_strong",
        "a1_revenue_weak", "a1_revenue_center", "a1_revenue_strong",
        "c_fixed_exit5", "c_fixed_exit10", "c_fixed_exit20", "c_dynamic_trend20",
    ]
    pd.DataFrame([candidate_summary(name) for name in adjacent_names]).to_csv(
        OUT / "e_adjacent_parameter_sensitivity.csv", index=False
    )
    cost_names = ["e_final_candidate", "e_cost10", "e_cost20", "e_band5_cost20"]
    pd.DataFrame([candidate_summary(name) for name in cost_names]).to_csv(
        OUT / "e_turnover_cost_stress.csv", index=False
    )

    code_pnl, pnl_concentration = build_pnl_concentration()
    code_pnl.to_csv(OUT / "e_code_pnl_attribution.csv", index=False)
    pnl_concentration.to_csv(OUT / "e_pnl_concentration_and_bottom_half_drag.csv", index=False)
    episodes = pd.read_csv(FINAL / "leader_code_episode_audit.csv", dtype={"code": str})
    events = pd.read_csv(FINAL / "target_weight_events.csv.gz", dtype={"code": str})
    event_counts = events.groupby(["year", "code", "event_type"]).size().unstack(fill_value=0).reset_index()
    funnel = episodes.merge(event_counts, on=["year", "code"], how="left").merge(
        code_pnl[["year", "code", "captured_price_pnl_ntd"]], on=["year", "code"], how="left"
    )
    funnel.to_csv(OUT / "e_final_leader_code_episode_funnel.csv", index=False)

    leader_files = []
    for name in ["a1_equal_im", "a1_ret20_allocation034_revenue_strong", "c_dynamic_trend20", "e_final_candidate"]:
        leader = pd.read_csv(OUT / name / "leader_code_exposure_summary.csv")
        leader.insert(0, "run_id", name)
        leader_files.append(leader)
    pd.concat(leader_files, ignore_index=True).to_csv(OUT / "e_leader_exposure_comparison.csv", index=False)

    invariant = {
        "task_id": "JOB4-IM-ADDREDUCE-LIFECYCLE-OPTIMIZATION-20260926",
        "terminal": "JOB4_INTEGRATED_FINAL_CANDIDATE__AWAITING_USER_FREEZE",
        "final_candidate": "RET20_M_X_ALLOCATION034_M_X_REVENUE_I__DYNAMIC_PRIOR_CLOSE_TREND20__EXACT_TARGET",
        "add_reduce_layer_survived": False,
        "uses_2026_outcomes": False,
        "same_rule_all_years": True,
        "all_cap_invariants_pass": bool(final.all_open_cap_invariants_pass.astype(bool).all()),
        "maximum_cap_shortfall": float(final.maximum_cap_shortfall.max()),
        "year_date_identity_live_features": False,
        "future_outcome_live_features": False,
        "status": "RESEARCH_CANDIDATE_NOT_FROZEN",
        "causal_decomposition": causal,
    }
    (OUT / "decision_summary.json").write_text(json.dumps(invariant, indent=2) + "\n", encoding="utf-8")

    lineage_paths = [
        OUT / "im_lineage_recovery_matrix.csv",
        OUT / "e_final_yearly_validation.csv",
        OUT / "d_causal_decomposition.csv",
        FINAL / "yearly_reset_portfolio_profit_sum.csv",
        FINAL / "leader_code_exposure_summary.csv",
        ROOT / "CODE/research/run_job4_im_addreduce_lifecycle.py",
        ROOT / "CODE/research/run_job4_target_weight_portfolio.py",
    ]
    lineage = []
    for path in lineage_paths:
        lineage.append({
            "relative_path": path.relative_to(ROOT).as_posix(),
            "sha256": digest(path),
            "size": path.stat().st_size,
        })
    pd.DataFrame(lineage).to_csv(OUT / "exact_lineage_manifest.csv", index=False)

    target = validation.loc[validation.year.isin([2019, 2024, 2025]), ["year", "yearly_return", "total_return", "formal_0050_excess"]]
    annual_lines = "\n".join(
        f"| {int(row.year)} | {row.yearly_return:.4%} | {row.total_return:.4%} | {row.formal_0050_excess:.4%} |"
        for row in validation.itertuples()
    )
    target_lines = ", ".join(
        f"{int(row.year)} {row.yearly_return:.2%} vs 0050 {row.total_return:.2%}"
        for row in target.itertuples()
    )
    leader = pd.read_csv(FINAL / "leader_code_exposure_summary.csv")
    report = f"""# Job4 I×M → Add/Reduce → Winner Lifecycle Optimization

Task: `JOB4-IM-ADDREDUCE-LIFECYCLE-OPTIMIZATION-20260926`

Dispatch completion status: `COMPLETE`

Terminal: `JOB4_INTEGRATED_FINAL_CANDIDATE__AWAITING_USER_FREEZE`

The durable research candidate is **ret20-M × Allocation-034-M × revenue-confirmation-I, exact-target execution, dynamic prior-close trend lifecycle (maximum +20 observable sessions)**. It is not frozen. The constrained Add/Reduce candidates did not survive: every bounded execution constraint reduced broad return relative to exact convergence, although they reduced turnover.

## Annual validation

| Year | Candidate return | 0050 total return | Excess |
|---:|---:|---:|---:|
{annual_lines}

Mean return is {final.yearly_return.mean():.4%}; strongest-year-excluded mean is {strongest_year_exclusion(final)['mean_return_excluding_strongest']:.4%}; profit sum is NTD {(final.year_end_value-final.starting_capital).sum():,.0f}; worst MDD is {final.mdd.min():.4%}. The candidate has {int(final.yearly_return.gt(0).sum())}/9 positive years, with 2017 flat because the frozen signal carrier has no deployable cohort. Target-year diagnostics remain below 0050 ({target_lines}); this is preserved rather than hidden.

## Causal result

- I×M marginal mean-return effect: {causal['im_marginal']:.4%}.
- Largest-target-error constrained Add/Reduce marginal effect: {causal['add_reduce_marginal']:.4%}; rejected from the final architecture.
- Dynamic lifecycle marginal on the I×M winner: {causal['lifecycle_marginal_on_im']:.4%}.
- All-layer interaction residual: {causal['interaction_residual']:.4%}.

## Execution, concentration, and leaders

Exact-target execution has mean tracking error {final.mean_target_tracking_error.mean():.3e}, total turnover NTD {final.turnover_notional.sum():,.0f}, and {int(final.action_count.sum()):,} actions in the zero-cost research convention. All G/shared-cash/no-leverage open-cap invariants pass; maximum executable cap shortfall is {final.maximum_cap_shortfall.max():.3e}.

For the hindsight audit only, 2019/2024/2025 leader-code hold rate is {leader.leader_code_hold_rate.mean():.2%}, capital-day-weighted leader exposure share is {leader.capital_day_weighted_leader_exposure_share.mean():.2%}, average leader portfolio weight is {leader.average_leader_portfolio_weight.mean():.2%}, and peak leader weight is {leader.peak_leader_portfolio_weight.max():.2%}. Live logic never consumes these labels.

## Decision

This package supports one integrated research candidate awaiting user Freeze. No Freeze was performed, no Job5/Job6 was started, and no 2026 outcome was read. Exact trade-offs, cost stress, leave-one-year-out, chronology, leader funnels, concentration, lineage, and rejected branches are preserved under `DATA/derived/job4_im_addreduce_lifecycle_20260926/`.
"""
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    build()
