"""Validate the frozen D7 Crash permission against frozen pre-2026 trades."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research.optimize_job2_g_light_switch import yearly_reset_proxy


def apply_d7_permission(trades: pd.DataFrame, d7: pd.DataFrame) -> pd.DataFrame:
    required = {"signal_date", "realized_return"}
    if missing := required - set(trades.columns):
        raise ValueError(f"trade ledger lacks {sorted(missing)}")
    if pd.to_datetime(trades["signal_date"], errors="raise").dt.year.gt(2025).any():
        raise ValueError("2026 strategy outcomes are sealed")
    right = d7.loc[:, ["date", "candidate_permission", "stage", "input_status"]].copy()
    right["date"] = pd.to_datetime(right["date"], errors="raise").dt.normalize()
    if right["date"].duplicated().any():
        raise ValueError("D7 contains duplicate dates")
    left = trades.copy()
    left["signal_date"] = pd.to_datetime(left["signal_date"], errors="raise").dt.normalize()
    result = left.merge(right, left_on="signal_date", right_on="date", how="left", validate="many_to_one")
    if result["candidate_permission"].isna().any():
        raise ValueError("D7 permission is unavailable for one or more frozen trade signal dates")
    result["d7_permission"] = pd.to_numeric(result["candidate_permission"], errors="raise")
    result["current_cap"] = result["d7_permission"]
    result["realized_return"] = pd.to_numeric(result["realized_return"], errors="raise")
    result["cap_equivalent_return"] = result["realized_return"] * result["d7_permission"]
    return result


def evaluate(trade_path: Path, d7_path: Path, output_dir: Path) -> dict[str, object]:
    trades = pd.read_csv(trade_path, low_memory=False)
    d7 = pd.read_csv(d7_path, keep_default_na=False)
    capped = apply_d7_permission(trades, d7)
    annual, daily = yearly_reset_proxy(capped)
    baseline = trades.copy()
    baseline["current_cap"] = 1.0
    baseline["cap_equivalent_return"] = pd.to_numeric(baseline["realized_return"], errors="raise")
    baseline_annual, _ = yearly_reset_proxy(baseline)
    comparison = baseline_annual.loc[:, ["year", "yearly_return", "mdd", "year_end_value"]].merge(
        annual.loc[:, ["year", "yearly_return", "mdd", "year_end_value"]], on="year", suffixes=("_baseline", "_d7")
    )
    comparison["yearly_return_delta"] = comparison["yearly_return_d7"] - comparison["yearly_return_baseline"]
    comparison["mdd_delta"] = comparison["mdd_d7"] - comparison["mdd_baseline"]
    raw_sum = float(capped["realized_return"].sum())
    capped_sum = float(capped["cap_equivalent_return"].sum())
    summary = {
        "basis": "FROZEN_JOB1_INDEPENDENT_TRADES__D7_PERMISSION_ONLY__YEARLY_RESET_PROXY__NOT_PORTFOLIO_NAV",
        "uses_2026_outcomes": False,
        "trade_count": len(capped), "raw_profit_sum": raw_sum, "d7_permission_profit_sum": capped_sum,
        "profit_sum_delta": capped_sum - raw_sum,
        "zero_permission_trade_count": int(capped["d7_permission"].eq(0).sum()),
        "reduced_permission_trade_count": int(capped["d7_permission"].lt(1).sum()),
        "mean_permission": float(capped["d7_permission"].mean()),
        "mean_yearly_return": float(annual["yearly_return"].mean()),
        "worst_yearly_return": float(annual["yearly_return"].min()),
        "baseline_mean_yearly_return": float(baseline_annual["yearly_return"].mean()),
        "baseline_worst_yearly_return": float(baseline_annual["yearly_return"].min()),
        "baseline_worst_mdd": float(baseline_annual["mdd"].min()),
        "d7_worst_mdd": float(annual["mdd"].min()),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    capped.to_csv(output_dir / "d7_permission_trade_overlay.csv.gz", index=False, compression="gzip")
    annual.to_csv(output_dir / "d7_permission_yearly_reset.csv", index=False)
    comparison.to_csv(output_dir / "d7_permission_vs_baseline_yearly.csv", index=False)
    daily.to_csv(output_dir / "d7_permission_daily_proxy.csv", index=False)
    stage = capped.groupby(["stage", "d7_permission"], as_index=False).agg(trade_count=("realized_return", "size"), raw_profit_sum=("realized_return", "sum"), permission_profit_sum=("cap_equivalent_return", "sum"), mean_return=("realized_return", "mean"))
    stage.to_csv(output_dir / "d7_permission_stage_diagnostics.csv", index=False)
    (output_dir / "crash_validation_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--trades", type=Path, required=True); parser.add_argument("--d7", type=Path, required=True); parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(); print(json.dumps(evaluate(args.trades, args.d7, args.output_dir), indent=2))
