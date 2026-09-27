"""Aggregate bounded Job3 G×I/M replay evidence into validation tables."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path("DATA/derived/job3_general_solution_20260927")
REPLAYS = ROOT / "replays"
CELLS = {
    "CURRENT__CURRENT_IM": ("current G", "current I/M"),
    "CURRENT__IM_POWER_STRONG_120": ("current G", "ret20 score power 1.2"),
    "RELAX_005__CURRENT_IM": ("bounded relaxed G +0.05", "current I/M"),
    "RELAX_005__IM_POWER_STRONG_120": ("bounded relaxed G +0.05", "ret20 score power 1.2"),
}
ALL_CANDIDATES = [
    *CELLS,
    "RELAX_010__CURRENT_IM",
    "NO_G_CAP_UPPER_BOUND__CURRENT_IM",
    "RELAX_005__IM_POWER_WEAK_080",
    "RELAX_005__CONVICTION_SCORE_V2_CURRENT_SOURCE",
    "RELAX_005__LOW_CONVICTION_DOWNWEIGHT_050",
    "CURRENT__IM_POWER_WEAK_080",
    "CURRENT__CONVICTION_SCORE_V2_CURRENT_SOURCE",
    "CURRENT__LOW_CONVICTION_DOWNWEIGHT_050",
    "RELAX_005__IM_POWER_STRONG_120__DYNAMIC_TREND20_STRICT_001",
]
YEARS = list(range(2018, 2026))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def annual_metrics() -> pd.DataFrame:
    frames = []
    for candidate in ALL_CANDIDATES:
        path = REPLAYS / candidate / "yearly_metrics.csv"
        if path.exists():
            frames.append(pd.read_csv(path).assign(candidate_id=candidate))
    if not frames:
        raise FileNotFoundError("no completed candidate replay metrics")
    result = pd.concat(frames, ignore_index=True)
    result.to_csv(ROOT / "all_candidate_yearly_metrics.csv", index=False)
    result.to_csv(ROOT / "candidate_yearly_metrics.csv", index=False)
    return result


def causal_matrix(frame: pd.DataFrame) -> pd.DataFrame:
    pivot = frame.pivot(index="year", columns="candidate_id", values="yearly_return")
    required = list(CELLS)
    missing = set(required).difference(pivot.columns)
    if missing:
        raise ValueError(f"causal matrix cells missing: {sorted(missing)}")
    base = pivot["CURRENT__CURRENT_IM"]
    g_effect = pivot["RELAX_005__CURRENT_IM"] - base
    m_effect = pivot["CURRENT__IM_POWER_STRONG_120"] - base
    combined = pivot["RELAX_005__IM_POWER_STRONG_120"] - base
    result = pd.DataFrame({
        "year": pivot.index,
        "frozen_current_return": base,
        "relaxed_g_current_im_return": pivot["RELAX_005__CURRENT_IM"],
        "current_g_strong_im_return": pivot["CURRENT__IM_POWER_STRONG_120"],
        "relaxed_g_strong_im_return": pivot["RELAX_005__IM_POWER_STRONG_120"],
        "g_marginal_effect": g_effect,
        "im_marginal_effect": m_effect,
        "combined_effect": combined,
        "interaction_residual": combined - g_effect - m_effect,
    }).reset_index(drop=True)
    result.to_csv(ROOT / "causal_decomposition.csv", index=False)
    return result


def validation_tables(frame: pd.DataFrame) -> None:
    invest = frame.loc[frame.year.isin(YEARS)].copy()
    # Three bounded score powers form the adjacent-neighbourhood sensitivity.
    summaries = invest.groupby("candidate_id", as_index=False).agg(
        mean_annual_return=("yearly_return", "mean"),
        mean_formal_0050_excess=("formal_0050_excess", "mean"),
        worst_mdd=("mdd", "min"),
        mean_gross_utilization=("mean_gross_utilization", "mean"),
        mean_g_cap_utilization=("mean_g_cap_utilization", "mean"),
        mean_effective_holdings=("mean_effective_holdings", "mean"),
        mean_top_decile_capital_day_share=("top_decile_capital_day_share", "mean"),
        mean_top_quartile_capital_day_share=("top_quartile_capital_day_share", "mean"),
        bottom_half_pnl_drag_ntd=("bottom_half_code_pnl_drag_ntd", "sum"),
        max_cap_shortfall=("maximum_cap_shortfall", "max"),
        max_abs_pnl_reconciliation_ntd=("code_pnl_reconciliation_ntd", lambda s: float(s.abs().max())),
    )
    summaries.to_csv(ROOT / "candidate_validation_summary.csv", index=False)
    summaries.to_csv(ROOT / "candidate_summary.csv", index=False)

    strongest_year = int(invest.groupby("year").yearly_return.mean().idxmax())
    records = []
    for candidate, rows in invest.groupby("candidate_id"):
        for label, excluded in [("STRONGEST_YEAR", {strongest_year}),
                                ("EXCLUDE_2019", {2019}),
                                ("EXCLUDE_2024", {2024}),
                                ("EXCLUDE_2025", {2025})]:
            kept = rows.loc[~rows.year.isin(excluded)]
            records.append({"candidate_id": candidate, "validation": label,
                            "excluded_years": ";".join(map(str, sorted(excluded))),
                            "years_retained": len(kept),
                            "mean_return": kept.yearly_return.mean(),
                            "mean_formal_0050_excess": kept.formal_0050_excess.mean()})
        for window, mask in [
            ("EXPANDING_2018_2020", rows.year.between(2018, 2020)),
            ("EXPANDING_2018_2022", rows.year.between(2018, 2022)),
            ("EXPANDING_2018_2025", rows.year.between(2018, 2025)),
            ("CHRONOLOGY_2021_2023", rows.year.between(2021, 2023)),
            ("CHRONOLOGY_2024_2025", rows.year.between(2024, 2025)),
        ]:
            kept = rows.loc[mask]
            records.append({"candidate_id": candidate, "validation": window, "excluded_years": "",
                            "years_retained": len(kept), "mean_return": kept.yearly_return.mean(),
                            "mean_formal_0050_excess": kept.formal_0050_excess.mean()})
    pd.DataFrame(records).to_csv(ROOT / "reuse_aware_validation_windows.csv", index=False)

    # One-sided turnover-cost sensitivities are explicitly estimates, not booked fees.
    cost_rows = []
    finalist_ids = list(CELLS)
    for candidate in finalist_ids:
        rows = invest.loc[invest.candidate_id.eq(candidate)]
        for bps in (0, 5, 10, 25):
            for row in rows.itertuples(index=False):
                cost = float(row.turnover_notional) * bps / 10_000
                cost_rows.append({"candidate_id": candidate, "year": int(row.year),
                                  "one_sided_cost_sensitivity_bps": bps,
                                  "estimated_cost_ntd": cost,
                                  "estimated_return_after_cost": float(row.yearly_return) - cost / 1_000_000,
                                  "cost_status": "SENSITIVITY_ONLY_NOT_OBSERVED_EXECUTION_COST"})
    pd.DataFrame(cost_rows).to_csv(ROOT / "turnover_cost_sensitivity.csv", index=False)


def g_state_support() -> None:
    path = Path("DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay/daily_g_ledger_2017_2025.csv")
    g = pd.read_csv(path)
    g["decision_date"] = pd.to_datetime(g.decision_date, errors="raise")
    g["year"] = g.decision_date.dt.year
    g = g.loc[g.year.between(2018, 2025) & g.g_state.notna()].sort_values("decision_date").copy()
    g["next_state"] = g.groupby("year").g_state.shift(-1)
    g["run_id"] = g.g_state.ne(g.g_state.shift()).cumsum()
    episodes = g.groupby(["year", "g_state", "run_id"], as_index=False).agg(
        sessions=("decision_date", "size"), start=("decision_date", "min"), end=("decision_date", "max"),
        next_state=("next_state", "last"))
    red = episodes.loc[episodes.g_state.eq("RED")]
    support = g.groupby(["year", "g_state"], as_index=False).agg(
        sessions=("decision_date", "size"), mean_original_cap=("current_cap", "mean"))
    support["total_state_sessions_year"] = support.groupby("year").sessions.transform("sum")
    support["occupancy_fraction"] = support.sessions / support.total_state_sessions_year
    support.to_csv(ROOT / "g_state_occupancy.csv", index=False)
    episodes.to_csv(ROOT / "g_state_episodes.csv", index=False)
    transitions = g.loc[g.next_state.notna()].groupby(["g_state", "next_state"]).size().rename("count").reset_index()
    transitions.to_csv(ROOT / "g_state_transition_counts.csv", index=False)
    red.groupby(["year", "next_state"], as_index=False).agg(red_episodes=("run_id", "size"),
        mean_red_sessions=("sessions", "mean"), max_red_sessions=("sessions", "max")).to_csv(
            ROOT / "red_episode_recovery_support.csv", index=False)


def fixed_direction_diagnostics() -> None:
    path = ROOT / "feature_separability" / "decision_time_features_by_code_year.csv.gz"
    codes = pd.read_csv(path)
    rows = []
    features = ["ret20", "ret10", "vol20", "volume_ratio_5_20", "trend_efficiency",
                "revenue_confirmed_flag", "repeat_strength"]
    for feature in features:
        for year, block in codes.groupby("year"):
            valid = block[[feature, "captured_price_pnl_ntd"]].dropna()
            bottom = valid.captured_price_pnl_ntd.le(valid.captured_price_pnl_ntd.median())
            pos, neg = int(bottom.sum()), int((~bottom).sum())
            rank = valid[feature].rank(method="average")
            auc_high = (rank[bottom].sum() - pos * (pos + 1) / 2) / (pos * neg)
            rows.append({"year": int(year), "feature": feature,
                         "auc_high_value_predicts_bottom": auc_high,
                         "auc_low_value_predicts_bottom": 1 - auc_high,
                         "diagnostic_only": True})
    pd.DataFrame(rows).to_csv(ROOT / "fixed_direction_feature_auc.csv", index=False)


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    frame = annual_metrics()
    causal_matrix(frame)
    validation_tables(frame)
    g_state_support()
    fixed_direction_diagnostics()
    lineage = {
        "task_id": "JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927",
        "result_status": "JOB3_GENERAL_SOLUTION_V1__AWAITING_USER_GATE",
        "uses_2026_outcomes": False,
        "years": "2017-2025; invested-year comparative windows exclude inactive 2017",
        "candidate_ids": ALL_CANDIDATES,
        "runner_sha256": sha256(Path("CODE/research/run_job3_general_solution_gxm.py")),
        "finalizer_sha256": sha256(Path("CODE/research/finalize_job3_general_solution_gxm.py")),
        "result_report_sha256": sha256(Path("RESULTS/JOB3_GENERAL_SOLUTION_GXM_CONCENTRATION_20260927.md")),
        "input_manifest_sha256": sha256(ROOT / "input_manifest.json"),
        "g_ledger_sha256": sha256(Path("DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay/daily_g_ledger_2017_2025.csv")),
        "candidate_trade_sha256": sha256(Path("DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz")),
        "matrix_cells": list(CELLS),
        "all_replayed_cap_invariants_pass": bool(frame.all_open_cap_invariants_pass.fillna(False).all()),
        "max_cap_shortfall": float(frame.maximum_cap_shortfall.max()),
        "max_code_pnl_reconciliation_abs_ntd": float(frame.code_pnl_reconciliation_ntd.abs().max()),
    }
    pd.Series(lineage).to_json(ROOT / "final_validation_manifest.json", indent=2, force_ascii=False)


if __name__ == "__main__":
    main()
