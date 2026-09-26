"""Build the fixed-candidate Job4 final validation and decision evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research.run_job4_final_integrated_search import summarize_annual_robustness


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "DATA/derived/job4_final_integrated_20260926"


def read_nav(relative: str) -> pd.DataFrame:
    rows = pd.read_csv(ROOT / relative)
    if rows.year.max() > 2025:
        raise ValueError(f"sealed 2026 data in {relative}")
    return rows


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    paths = {
        "frozen": "DATA/derived/job4_20260925/JOB4_NOOP/yearly_reset_portfolio_profit_sum.csv",
        "ret20": "DATA/derived/job3_rescue_20260924/ret20_priority_only_v1_nav/yearly_reset_portfolio_profit_sum.csv",
        "allocation_only": "DATA/derived/job3_third_revision/t3_nav_allocation_034_20260922/yearly_reset_portfolio_profit_sum.csv",
        "ret20_allocation": "DATA/derived/job3_rescue_20260924/ret20_priority_x_allocation_034_v1_nav/yearly_reset_portfolio_profit_sum.csv",
        "revenue_strong": "DATA/derived/job3_rescue_20260924/ret20_x_allocation_034_x_revenue_strong_v1_nav/yearly_reset_portfolio_profit_sum.csv",
        "revenue_weak": "DATA/derived/job4_final_integrated_20260926/wave1_revenue_weak_nav/yearly_reset_portfolio_profit_sum.csv",
        "revenue_center": "DATA/derived/job4_final_integrated_20260926/wave1_revenue_center_nav/yearly_reset_portfolio_profit_sum.csv",
        "exit5": "DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit5_nav/yearly_reset_portfolio_profit_sum.csv",
        "finalist_exit10": "DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit10_nav/yearly_reset_portfolio_profit_sum.csv",
        "exit20": "DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit20_nav/yearly_reset_portfolio_profit_sum.csv",
        "benchmark": "DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv",
    }
    navs = {name: read_nav(path) for name, path in paths.items()}
    frozen, finalist = navs["frozen"], navs["finalist_exit10"]
    invested = frozen.year.ge(2018)

    matrix = frozen[["year"]].copy()
    for name, rows in navs.items():
        value = "total_return" if name == "benchmark" else "yearly_return"
        matrix = matrix.merge(rows[["year", value]].rename(columns={value: f"return_{name}"}), on="year")
    matrix["finalist_effect_vs_frozen_pp"] = 100 * (
        matrix.return_finalist_exit10 - matrix.return_frozen
    )
    matrix["finalist_formal_0050_excess_pp"] = 100 * (
        matrix.return_finalist_exit10 - matrix.return_benchmark
    )
    kpis = ["mdd", "mean_gross_utilization", "mean_idle_cash", "funded_entry_lots",
            "frozen_exit_lots", "turnover_notional", "maximum_cap_shortfall",
            "cap_shortfall_sessions", "g0_locked_exposure_lots", "forced_exit_lots",
            "maximum_locked_exposure", "locked_exposure_sessions",
            "maximum_locked_duration_calendar_days", "all_open_cap_invariants_pass"]
    for metric in kpis:
        matrix[f"frozen_{metric}"] = frozen[metric]
        matrix[f"finalist_{metric}"] = finalist[metric]
    matrix.to_csv(OUT / "yearly_kpi_matrix.csv", index=False)

    annual, loo = summarize_annual_robustness(frozen.loc[invested], finalist.loc[invested])
    annual.to_csv(OUT / "annual_effects.csv", index=False)
    loo.to_csv(OUT / "leave_one_year_out.csv", index=False)
    exclusions = []
    for label, years in {
        "strongest_contributing_year": [int(annual.loc[annual.effect_vs_frozen_pp.idxmax(), "year"])],
        "target_years_2019_2024_2025": [2019, 2024, 2025],
        "2019": [2019], "2024": [2024], "2025": [2025],
    }.items():
        retained = annual.loc[~annual.year.isin(years)]
        exclusions.append({"exclusion": label, "excluded_years": "|".join(map(str, years)),
                           "retained_years": len(retained),
                           "mean_effect_pp": retained.effect_vs_frozen_pp.mean(),
                           "positive_years": int(retained.effect_vs_frozen_pp.gt(0).sum()),
                           "negative_years": int(retained.effect_vs_frozen_pp.lt(0).sum())})
    pd.DataFrame(exclusions).to_csv(OUT / "fixed_candidate_exclusions.csv", index=False)

    chronology = []
    for end_year in range(2019, 2026):
        sample = annual.loc[annual.year.le(end_year)]
        chronology.append({"through_year": end_year, "years": len(sample),
                           "mean_effect_pp": sample.effect_vs_frozen_pp.mean(),
                           "positive_years": int(sample.effect_vs_frozen_pp.gt(0).sum())})
    pd.DataFrame(chronology).to_csv(OUT / "expanding_chronology.csv", index=False)

    sensitivity = []
    for family, variants in {
        "revenue_multiplier": ["revenue_weak", "revenue_center", "revenue_strong"],
        "lifecycle_extension": ["exit5", "finalist_exit10", "exit20"],
    }.items():
        for variant in variants:
            effects = 100 * (navs[variant].loc[invested, "yearly_return"].reset_index(drop=True)
                             - frozen.loc[invested, "yearly_return"].reset_index(drop=True))
            sensitivity.append({"family": family, "variant": variant, "mean_effect_pp": effects.mean(),
                                "positive_years": int(effects.gt(0).sum()), "negative_years": int(effects.lt(0).sum()),
                                "minimum_effect_pp": effects.min()})
    pd.DataFrame(sensitivity).to_csv(OUT / "adjacent_parameter_sensitivity.csv", index=False)

    cost = finalist[["year", "yearly_return", "turnover_notional"]].copy()
    for bps in (0, 10, 20):
        cost[f"return_after_{bps}bps"] = cost.yearly_return - cost.turnover_notional * (bps / 10000) / 1_000_000
        cost[f"effect_vs_frozen_after_{bps}bps_pp"] = 100 * (
            cost[f"return_after_{bps}bps"] - frozen.yearly_return
        )
    cost.to_csv(OUT / "turnover_cost_stress.csv", index=False)

    stages = ["frozen", "ret20", "ret20_allocation", "revenue_strong", "finalist_exit10"]
    waterfall = frozen[["year"]].copy()
    prior = None
    for stage in stages:
        values = navs[stage].yearly_return.reset_index(drop=True)
        waterfall[f"return_{stage}"] = values
        if prior is not None:
            waterfall[f"increment_{prior}_to_{stage}_pp"] = 100 * (values - navs[prior].yearly_return.reset_index(drop=True))
        prior = stage
    waterfall["combined_effect_pp"] = 100 * (navs["finalist_exit10"].yearly_return - frozen.yearly_return)
    waterfall.to_csv(OUT / "leakage_waterfall_declared_order.csv", index=False)

    causal = frozen[["year"]].copy()
    causal["ret20_marginal_pp"] = 100 * (navs["ret20"].yearly_return - frozen.yearly_return)
    causal["allocation_034_marginal_pp"] = 100 * (navs["allocation_only"].yearly_return - frozen.yearly_return)
    causal["ret20_x_allocation_combined_pp"] = 100 * (
        navs["ret20_allocation"].yearly_return - frozen.yearly_return
    )
    causal["ret20_x_allocation_interaction_residual_pp"] = (
        causal.ret20_x_allocation_combined_pp
        - causal.ret20_marginal_pp
        - causal.allocation_034_marginal_pp
    )
    causal["revenue_increment_pp"] = 100 * (
        navs["revenue_strong"].yearly_return - navs["ret20_allocation"].yearly_return
    )
    causal["lifecycle_increment_pp"] = 100 * (
        finalist.yearly_return - navs["revenue_strong"].yearly_return
    )
    causal.to_csv(OUT / "module_interaction_causal_table.csv", index=False)

    pd.DataFrame([
        {"rank": 1, "bottleneck": "winner_hold_exit", "repeatability": "7/8 positive after integration", "repair": "fixed +10 observable sessions", "decision": "selected"},
        {"rank": 2, "bottleneck": "funding_priority_allocation", "repeatability": "6/8 positive revenue layer", "repair": "ret20 x Allocation-034 x revenue", "decision": "selected"},
        {"rank": 3, "bottleneck": "recycle_replacement", "repeatability": "prior evidence weaker/nonincremental", "repair": "bounded Wave 3", "decision": "not activated after robust finalist"},
        {"rank": 4, "bottleneck": "entry_timing", "repeatability": "prior Job4 block did not survive", "repair": "matched delayed-entry controls", "decision": "rejected by inherited evidence"},
        {"rank": 5, "bottleneck": "G_safety_constraint", "repeatability": "locked exposure small and invariant-safe", "repair": "G conditioned controls", "decision": "no G change authorized"},
    ]).to_csv(OUT / "bottleneck_ranking.csv", index=False)

    pd.DataFrame([
        {"candidate": "revenue_weak", "wave": 1, "status": "adjacent_control", "reason": "positive but dominated by center/strong"},
        {"candidate": "revenue_center", "wave": 1, "status": "runner_up", "reason": "stable neighbour; strong has larger broad effect"},
        {"candidate": "revenue_strong", "wave": 1, "status": "survivor", "reason": "6/8 positive; strongest-year removal positive"},
        {"candidate": "exit5", "wave": 2, "status": "adjacent_control", "reason": "robust but lower mean effect"},
        {"candidate": "exit10", "wave": 2, "status": "finalist", "reason": "7/8 positive; stable neighbours; broad retained effect"},
        {"candidate": "exit20", "wave": 2, "status": "adjacent_control", "reason": "positive but decay beyond center"},
        {"candidate": "global_select_070_075_080", "wave": 3, "status": "not_activated", "reason": "preregistered only if needed; robust finalist emerged and inherited Select75 was concentrated"},
    ]).to_csv(OUT / "candidate_registry_and_rejection_ledger.csv", index=False)

    lineage = []
    for name, relative in paths.items():
        path = ROOT / relative
        lineage.append({"role": name, "relative_path": relative, "sha256": sha(path), "size": path.stat().st_size})
    for relative in [
        "DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit10.csv.gz",
        "DATA/derived/job4_final_integrated_20260926/frozen_leader_conversion_summary.csv",
        "DATA/derived/job4_final_integrated_20260926/finalist_leader_conversion_summary.csv",
        "DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_manifest.json",
    ]:
        path = ROOT / relative
        lineage.append({"role": "lineage", "relative_path": relative, "sha256": sha(path), "size": path.stat().st_size})
    pd.DataFrame(lineage).to_csv(OUT / "exact_lineage_manifest.csv", index=False)

    summary = {
        "task_id": "JOB4-FINAL-INTEGRATED-MODEL-SEARCH-20260926",
        "terminal_outcome": "JOB4_FINAL_MODEL_CANDIDATE__AWAITING_USER_FREEZE",
        "candidate": "RET20_X_ALLOCATION_034_X_REVENUE_STRONG__EXIT_PLUS_10",
        "status": "RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "invested_years": 8,
        "positive_years_vs_frozen": int(annual.effect_vs_frozen_pp.gt(0).sum()),
        "mean_effect_vs_frozen_pp": annual.effect_vs_frozen_pp.mean(),
        "strongest_year": int(annual.loc[annual.effect_vs_frozen_pp.idxmax(), "year"]),
        "mean_effect_ex_strongest_pp": annual.drop(index=annual.effect_vs_frozen_pp.idxmax()).effect_vs_frozen_pp.mean(),
        "all_cap_invariants_pass": bool(finalist.all_open_cap_invariants_pass.all()),
        "maximum_cap_shortfall": float(finalist.maximum_cap_shortfall.max()),
        "cap_shortfall_sessions": int(finalist.cap_shortfall_sessions.sum()),
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "benchmark_status": "FORMAL_0050_SOURCE_BACKED__STRATEGY_ACCOUNTING_QUALIFIED",
        "automatic_freeze": False,
    }
    (OUT / "decision_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    baseline_manifest = {
        "incumbent": paths["frozen"],
        "incumbent_sha256": sha(ROOT / paths["frozen"]),
        "benchmark": paths["benchmark"],
        "benchmark_sha256": sha(ROOT / paths["benchmark"]),
        "strategy_basis": "TRUE_STATEFUL_DAILY_MARK_TO_MARKET_YEARLY_RESET__FRACTIONAL_ZERO_COST_RESEARCH_EXECUTION",
        "benchmark_basis": "FORMAL_0050_TOTAL_RETURN_SOURCE_BACKED",
        "parity_status": "QUALIFIED_DIAGNOSTIC_ONLY__STRATEGY_MARKET_INPUT_PIT_PROXY_RESEARCH_ONLY",
        "years": "2017-2025",
        "uses_2026_outcomes": False,
    }
    (OUT / "baseline_accounting_manifest.json").write_text(
        json.dumps(baseline_manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
