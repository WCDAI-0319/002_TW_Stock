"""Build the Job3A reproducible attribution package from frozen Job1/Job2 evidence.

The 0050 series available to this repository is reconstructed OHLC only.  It
therefore supports an explicitly diagnostic price-return comparison, never a
formal 0050 Total Return claim: dividend and corporate-action reconciliation
are absent.  This runner does not tune a rule or consume 2026 observations.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def yearly_benchmark_proxy(benchmark: pd.DataFrame, *, years: list[int]) -> pd.DataFrame:
    """Return a price-only benchmark comparison with its non-formal status."""
    rows: list[dict[str, object]] = []
    benchmark = benchmark.copy()
    benchmark["date"] = pd.to_datetime(benchmark["date"])
    for year in years:
        values = benchmark.loc[benchmark.date.dt.year.eq(year), ["date", "close"]].dropna().sort_values("date")
        if len(values) < 2:
            rows.append({
                "year": year,
                "start_close": None,
                "end_close": None,
                "price_return": None,
                "benchmark_status": "UNAVAILABLE_PRICE_PROXY",
                "formal_total_return_parity_available": False,
            })
            continue
        start, end = float(values.iloc[0].close), float(values.iloc[-1].close)
        rows.append({
            "year": year,
            "start_close": start,
            "end_close": end,
            "price_return": end / start - 1.0,
            "benchmark_status": "DIAGNOSTIC_PRICE_RETURN_PROXY",
            "formal_total_return_parity_available": False,
        })
    return pd.DataFrame(rows)


def run_one_contribution(trades: pd.DataFrame) -> pd.DataFrame:
    """Summarize frozen Run One trade outcomes without reinterpreting identity."""
    required = {"signal_date", "lane", "tier", "realized_return"}
    missing = required.difference(trades.columns)
    if missing:
        raise ValueError(f"missing frozen-ledger columns: {sorted(missing)}")
    frame = trades.copy()
    frame["signal_date"] = pd.to_datetime(frame["signal_date"])
    if (frame.signal_date > pd.Timestamp("2025-12-31")).any():
        raise ValueError("sealed 2026 rows in frozen ledger")
    return (
        frame.groupby(["lane", "tier"], as_index=False)
        .agg(trade_count=("realized_return", "size"), mean_return=("realized_return", "mean"), profit_sum=("realized_return", "sum"))
        .sort_values(["lane", "tier"], kind="mergesort")
    )


def _yearly_run_one_contribution(trades: pd.DataFrame) -> pd.DataFrame:
    frame = trades.copy()
    frame["signal_date"] = pd.to_datetime(frame["signal_date"])
    frame["year"] = frame.signal_date.dt.year
    return (
        frame.groupby(["year", "lane", "tier"], as_index=False)
        .agg(trade_count=("realized_return", "size"), mean_return=("realized_return", "mean"), profit_sum=("realized_return", "sum"))
        .sort_values(["year", "lane", "tier"], kind="mergesort")
    )


def _g_interaction(daily_nav: pd.DataFrame, daily_g: pd.DataFrame) -> pd.DataFrame:
    nav = daily_nav.copy()
    nav["date"] = pd.to_datetime(nav["date"])
    g = daily_g.copy()
    g["decision_date"] = pd.to_datetime(g["decision_date"])
    state_column = "state" if "state" in g else "g_state"
    cap_column = "current_cap"
    merged = nav.merge(g[["decision_date", state_column, cap_column]], left_on="date", right_on="decision_date", how="left")
    merged["year"] = merged.date.dt.year
    if "gross_utilization" in merged:
        value_column = "gross_utilization"
    elif {"gross_open", "opening_nav"}.issubset(merged.columns):
        merged["gross_utilization"] = merged.gross_open / merged.opening_nav
        value_column = "gross_utilization"
    else:
        raise ValueError("daily NAV lacks a gross-utilization-compatible field")
    return (
        merged.groupby(["year", state_column], dropna=False, as_index=False)
        .agg(sessions=("date", "size"), mean_execution_measure=(value_column, "mean"), mean_cap=(cap_column, "mean"))
        .rename(columns={state_column: "g_state"})
        .sort_values(["year", "g_state"], kind="mergesort")
    )


def build(
    *,
    frozen_trade_ledger: Path,
    yearly_nav: Path,
    daily_nav: Path,
    d5_features: Path,
    daily_g: Path,
    output_dir: Path,
) -> dict[str, object]:
    """Materialize reproducible Job3A baseline reports from the frozen inputs."""
    output_dir.mkdir(parents=True, exist_ok=True)
    trades = pd.read_csv(frozen_trade_ledger, compression="gzip", parse_dates=["signal_date"])
    nav = pd.read_csv(yearly_nav)
    daily = pd.read_csv(daily_nav, compression="gzip")
    d5 = pd.read_csv(d5_features, parse_dates=["date"])
    g = pd.read_csv(daily_g, parse_dates=["decision_date"])
    years = list(range(2017, 2026))
    nav = nav.loc[nav.year.isin(years)].copy()
    benchmark = yearly_benchmark_proxy(d5[["date", "tw50_close"]].rename(columns={"tw50_close": "close"}), years=years)
    annual = nav.merge(benchmark, on="year", how="left", validate="one_to_one")
    annual["relative_comparison_status"] = "NOT_COMPARABLE_TO_0050_TOTAL_RETURN"
    # A raw reconstructed close cannot be subtracted from strategy return as if
    # it were a matched total-return benchmark.  Preserve the raw diagnostic
    # column for source reconciliation only and fail closed on relative alpha.
    annual["strategy_minus_price_return_proxy"] = None
    annual.to_csv(output_dir / "job3_annual_strategy_vs_0050_price_proxy.csv", index=False)
    run_one_contribution(trades).to_csv(output_dir / "job3_run_one_lane_tier_contribution.csv", index=False)
    _yearly_run_one_contribution(trades).to_csv(output_dir / "job3_run_one_yearly_lane_tier_contribution.csv", index=False)
    _g_interaction(daily, g).to_csv(output_dir / "job3_g_execution_interaction.csv", index=False)
    bridge = pd.DataFrame([
        {
            "stage": "RUN_ONE",
            "identity": "FROZEN_JOB1_RETAINED_POLICY_TRADE_LEDGER",
            "accounting": "INDEPENDENT_TRADE_PROFIT_SUM__NOT_PORTFOLIO_NAV",
            "row_count": int(len(trades)),
            "semantic_boundary": "selection/entry/profit/exit identity only; no cash, overlap, cap or execution accounting",
        },
        {
            "stage": "RUN_TWO_JOB2_FREEZE",
            "identity": "COMPOSITION_027__LIGHT_SWITCH_015__EQUAL_SCORE_BASELINE__UNCAPPED_EQUAL_M_BASELINE__OBSERVABLE_10D__FIRST_TRADABLE_OPEN_FORCED_EXIT",
            "accounting": "TRUE_STATEFUL_DAILY_MARK_TO_MARKET_YEARLY_RESET_PORTFOLIO_NAV__FRACTIONAL_ZERO_COST_RESEARCH_EXECUTION",
            "row_count": int(nav.frozen_trade_identities_in_year.sum()),
            "semantic_boundary": "same frozen identities after decision-time liquidity eligibility, G cap, allocation, sizing and execution reconciliation; not a formal performance release",
        },
    ])
    bridge.to_csv(output_dir / "job3_run_one_to_run_two_semantic_bridge.csv", index=False)
    result = {
        "status": "JOB3A_BASELINE_ATTRIBUTION_COMPLETE__BENCHMARK_TOTAL_RETURN_PARITY_BLOCKED",
        "uses_2026_outcomes": False,
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "formal_0050_total_return_parity": "BLOCKED_MISSING_DIVIDEND_AND_CORPORATE_ACTION_RECONCILIATION",
        "diagnostic_benchmark": "0050_RECONSTRUCTED_PRICE_RETURN_ONLY",
        "frozen_baseline": "COMPOSITION_027__LIGHT_SWITCH_015__EQUAL_SCORE_BASELINE__UNCAPPED_EQUAL_M_BASELINE__OBSERVABLE_10D__FIRST_TRADABLE_OPEN_FORCED_EXIT",
        "input_sha256": {str(path) if not path.is_relative_to(ROOT) else str(path.relative_to(ROOT)): sha256(path) for path in [frozen_trade_ledger, yearly_nav, daily_nav, d5_features, daily_g]},
        "years": years,
        "note": "This package is attribution evidence only. It does not tune, promote, alter Job2 history, or assert formal PIT-certified performance.",
    }
    (output_dir / "job3_attribution_manifest.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frozen-trade-ledger", type=Path, default=ROOT / "DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz")
    parser.add_argument("--yearly-nav", type=Path, default=ROOT / "DATA/derived/job2_block_g/portfolio_nav_forced_exit_obs10_20260921_v1/yearly_reset_portfolio_profit_sum.csv")
    parser.add_argument("--daily-nav", type=Path, default=ROOT / "DATA/derived/job2_block_g/portfolio_nav_forced_exit_obs10_20260921_v1/daily_mark_to_market_nav.csv.gz")
    parser.add_argument("--d5-features", type=Path, default=ROOT / "DATA/derived/job2_block_c/d5_materialization_20260920/d5_features_2017_2025.csv")
    parser.add_argument("--daily-g", type=Path, default=ROOT / "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(**vars(args)), indent=2))
