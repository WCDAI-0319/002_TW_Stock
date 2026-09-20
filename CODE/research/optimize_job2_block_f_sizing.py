"""Evaluate PIT-safe Block F position-concentration candidates.

The input is the fixed Block E equal-M signal ledger.  This remains a
daily-cohort sizing proxy: it deliberately has no cash, overlap, rebalance,
fill, or executable NAV accounting.  Those mechanics belong to Block G.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


INITIAL_CAPITAL = 1_000_000.0
MATERIAL_MEAN_YEAR_END_IMPROVEMENT_NTD = 1_000.0
POSITION_CAPS = (1.00, 0.05, 0.025, 0.01, 0.005, 0.0025)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def apply_position_cap(rows: pd.DataFrame, *, max_position_share: float) -> pd.DataFrame:
    """Apply a non-predictive per-position ceiling without reallocation."""
    if not 0 < max_position_share <= 1:
        raise ValueError("max_position_share must be in (0, 1]")
    required = {"current_cap", "allocation_fraction"}
    missing = required.difference(rows.columns)
    if missing:
        raise ValueError(f"sizing rows missing columns: {sorted(missing)}")
    output = rows.copy()
    output["max_position_share"] = max_position_share
    output["position_cap_fraction"] = output.current_cap * max_position_share
    output["sized_allocation_fraction"] = output[["allocation_fraction", "position_cap_fraction"]].min(axis=1)
    if "realized_return" in output:
        output["sizing_return"] = output.sized_allocation_fraction * output.realized_return
    return output


def yearly_reset_sizing_proxy(rows: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calculate the declared, non-NAV yearly-reset daily-cohort proxy."""
    records: list[dict[str, object]] = []
    annual: list[dict[str, object]] = []
    for year, frame in rows.groupby(rows.signal_date.dt.year, sort=True):
        daily = frame.groupby("signal_date", as_index=False).agg(
            sizing_profit_points=("sizing_return", "sum"),
            gross_g_cap=("current_cap", "first"),
            sized_exposure=("sized_allocation_fraction", "sum"),
            raw_allocation=("allocation_fraction", "sum"),
        )
        daily_notional = INITIAL_CAPITAL / len(daily)
        daily["daily_profit_ntd"] = daily.sizing_profit_points * daily_notional
        daily["year"] = int(year)
        daily["starting_capital"] = INITIAL_CAPITAL
        daily["year_end_value"] = INITIAL_CAPITAL + daily.daily_profit_ntd.cumsum()
        drawdown = daily.year_end_value / daily.year_end_value.cummax() - 1.0
        annual.append(
            {
                "year": int(year),
                "starting_capital": INITIAL_CAPITAL,
                "year_end_value": float(daily.year_end_value.iloc[-1]),
                "yearly_return": float(daily.year_end_value.iloc[-1] / INITIAL_CAPITAL - 1.0),
                "mdd": float(drawdown.min()),
                "capital_utilization_proxy": float(daily.sized_exposure.mean()),
                "idle_cash_proxy": float(1.0 - daily.sized_exposure.mean()),
                "allocation_reduction_points": float((daily.raw_allocation - daily.sized_exposure).sum()),
                "accounting_basis": "YEARLY_RESET_DAILY_COHORT_SIZING_PROXY__NOT_PORTFOLIO_NAV",
            }
        )
        records.extend(daily.to_dict("records"))
    return pd.DataFrame(annual), pd.DataFrame(records)


def summarise(candidate_id: str, cap: float, annual: pd.DataFrame) -> dict[str, object]:
    return {
        "candidate_id": candidate_id,
        "max_position_share": cap,
        "mean_year_end_value": float(annual.year_end_value.mean()),
        "median_year_end_value": float(annual.year_end_value.median()),
        "mean_yearly_return": float(annual.yearly_return.mean()),
        "worst_yearly_return": float(annual.yearly_return.min()),
        "worst_mdd": float(annual.mdd.min()),
        "mean_utilization": float(annual.capital_utilization_proxy.mean()),
        "mean_idle_cash": float(annual.idle_cash_proxy.mean()),
        "allocation_reduction_points": float(annual.allocation_reduction_points.sum()),
        "profit_sum_ntd": float((annual.year_end_value - INITIAL_CAPITAL).sum()),
    }


def select_robust_sizing_candidate(metrics: pd.DataFrame) -> dict[str, object]:
    baseline = metrics.loc[metrics.candidate_id.eq("UNCAPPED_EQUAL_M_BASELINE")].iloc[0]
    valid = metrics.loc[
        (metrics.mean_year_end_value >= baseline.mean_year_end_value + MATERIAL_MEAN_YEAR_END_IMPROVEMENT_NTD)
        & (metrics.worst_yearly_return >= baseline.worst_yearly_return)
        & (metrics.worst_mdd >= baseline.worst_mdd)
    ].copy()
    if valid.empty:
        selected = baseline
    else:
        selected = valid.sort_values(
            ["mean_year_end_value", "worst_yearly_return", "worst_mdd"], ascending=False
        ).iloc[0]
    return {
        "selected": selected.to_dict(),
        "material_mean_year_end_improvement_ntd": MATERIAL_MEAN_YEAR_END_IMPROVEMENT_NTD,
        "dominating_candidate_ids": valid.candidate_id.tolist(),
    }


def run(input_path: Path, output_dir: Path) -> None:
    rows = pd.read_csv(input_path, parse_dates=["signal_date"])
    if (rows.signal_date > pd.Timestamp("2025-12-31")).any():
        raise ValueError("sealed 2026 input detected")
    all_annual: list[pd.DataFrame] = []
    all_daily: list[pd.DataFrame] = []
    metric_rows: list[dict[str, object]] = []
    candidate_rows: list[tuple[str, float]] = [("UNCAPPED_EQUAL_M_BASELINE", 1.00)]
    candidate_rows.extend((f"POSITION_CAP_{cap:.4f}", cap) for cap in POSITION_CAPS[1:])
    for candidate_id, cap in candidate_rows:
        sized = apply_position_cap(rows, max_position_share=cap)
        annual, daily = yearly_reset_sizing_proxy(sized)
        annual["candidate_id"] = candidate_id
        daily["candidate_id"] = candidate_id
        all_annual.append(annual)
        all_daily.append(daily)
        metric_rows.append(summarise(candidate_id, cap, annual))
    metrics = pd.DataFrame(metric_rows)
    choice = select_robust_sizing_candidate(metrics)
    selected_id = choice["selected"]["candidate_id"]
    output_dir.mkdir(parents=True, exist_ok=True)
    pd.concat(all_annual, ignore_index=True).to_csv(output_dir / "sizing_candidate_yearly_reset.csv", index=False)
    metrics.to_csv(output_dir / "sizing_candidate_metrics.csv", index=False)
    pd.DataFrame(
        [{"candidate_id": candidate_id, "max_position_share": cap} for candidate_id, cap in candidate_rows]
    ).to_csv(output_dir / "sizing_candidate_controls.csv", index=False)
    pd.concat(all_daily, ignore_index=True).query("candidate_id == @selected_id").to_csv(
        output_dir / "selected_sizing_daily_proxy.csv.gz", index=False, compression="gzip"
    )
    selected_cap = float(choice["selected"]["max_position_share"])
    selected_rows = apply_position_cap(rows, max_position_share=selected_cap)
    selected_rows["sizing_candidate_id"] = selected_id
    selected_rows.to_csv(output_dir / "selected_sizing_signal_ledger.csv.gz", index=False, compression="gzip")
    summary = {
        "basis": "YEARLY_RESET_DAILY_COHORT_SIZING_PROXY__NOT_PORTFOLIO_NAV",
        "status": "CANDIDATE_SELECTED_NOT_LIFECYCLE_FREEZE",
        "uses_2026_outcomes": False,
        "composition_lock": "COMPOSITION_027",
        "g_outer_cap_candidate": "LIGHT_SWITCH_015",
        "allocation_candidate": "EQUAL_SCORE_BASELINE",
        "input_sha256": sha256(input_path),
        **choice,
    }
    (output_dir / "sizing_candidate_result.json").write_text(
        json.dumps(summary, indent=2, default=float) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.input, args.output_dir)
