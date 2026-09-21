"""Build the fixed Job2 execution cross-candidate review from durable outputs.

This is an evaluation-only join.  Eligibility is the pre-defined, decision-time
observability flag; realized returns are used only after the fact to describe
the excluded frozen identities and are never fed back into the rule.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


CANDIDATES = {
    "NO_FILTER": ("no_filter_signal_ledger.csv.gz", "portfolio_nav_forced_exit_nofilter_20260921_v1", None),
    "OBSERVABLE_5D": ("observable_5d_signal_ledger.csv.gz", "portfolio_nav_forced_exit_obs5_20260921_v1", "eligible_obs_5d"),
    "OBSERVABLE_10D": ("observable_10d_signal_ledger.csv.gz", "portfolio_nav_forced_exit_obs10_20260921_v1", "eligible_obs_10d"),
    "OBSERVABLE_20D": ("observable_20d_signal_ledger.csv.gz", "portfolio_nav_forced_exit_obs20_20260921_v1", "eligible_obs_20d"),
}


def build(liquidity_dir: Path, portfolio_root: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_rows: list[dict[str, object]] = []
    yearly_rows: list[pd.DataFrame] = []
    exclusion_rows: list[dict[str, object]] = []
    baseline_mean: float | None = None
    baseline_2025: float | None = None
    # The per-candidate ledgers intentionally contain only eligible identities.
    # Exclusion audit must therefore start from the unfiltered frozen ledger.
    base_trades = pd.read_csv(
        liquidity_dir / "no_filter_signal_ledger.csv.gz",
        usecols=["realized_return", "allocation_return", "eligible_obs_5d", "eligible_obs_10d", "eligible_obs_20d"],
    )

    for candidate, (ledger_name, portfolio_dir, eligibility_column) in CANDIDATES.items():
        if eligibility_column is None:
            excluded = base_trades.iloc[0:0]
        else:
            excluded = base_trades.loc[~base_trades[eligibility_column].astype(bool)]
        winners = excluded.loc[excluded.realized_return > 0]
        losers = excluded.loc[excluded.realized_return <= 0]
        exclusion_rows.append({
            "candidate_id": candidate,
            "excluded_identity_dates": int(len(excluded)),
            "excluded_winners": int(len(winners)),
            "excluded_losers_or_flat": int(len(losers)),
            "excluded_raw_positive_return_sum": float(winners.realized_return.sum()),
            "excluded_raw_loss_avoided_sum": float(-losers.realized_return.sum()),
            "excluded_allocation_return_proxy": float(excluded.allocation_return.sum()),
            "proxy_note": "post-hoc frozen-identity outcome diagnostic; not funded portfolio opportunity cost",
        })
        annual = pd.read_csv(portfolio_root / portfolio_dir / "yearly_reset_portfolio_profit_sum.csv")
        result = json.loads((portfolio_root / portfolio_dir / "portfolio_nav_result.json").read_text(encoding="utf-8"))
        y2025 = annual.loc[annual.year.eq(2025)].iloc[0]
        row = {
            "candidate_id": candidate,
            "mean_year_end_value": float(result["mean_year_end_value"]),
            "profit_sum_ntd": float(result["profit_sum_ntd"]),
            "mean_mdd": float(annual.mdd.mean()),
            "worst_year_mdd": float(annual.mdd.min()),
            "mean_gross_utilization": float(annual.mean_gross_utilization.mean()),
            "mean_idle_cash": float(annual.mean_idle_cash.mean()),
            "turnover_notional": float(annual.turnover_notional.sum()),
            "cap_shortfall_sessions": int(result["cap_shortfall_sessions"]),
            "maximum_cap_shortfall": float(result["maximum_cap_shortfall"]),
            "g0_locked_exposure_lots": int(annual.g0_locked_exposure_lots.sum()),
            "forced_exit_lots": int(annual.forced_exit_lots.sum()),
            "locked_exposure_sessions": int(annual.locked_exposure_sessions.sum()),
            "maximum_locked_exposure": float(annual.maximum_locked_exposure.max()),
            "maximum_locked_duration_calendar_days": int(annual.maximum_locked_duration_calendar_days.max()),
            "gap_price_adjusted_exit_lots": int(result["gap_price_adjusted_exit_lots"]),
            "year_2025_end_value": float(y2025.year_end_value),
            "year_2025_return": float(y2025.yearly_return),
            "all_open_cap_invariants_pass": bool(result["all_open_cap_invariants_pass"]),
        }
        if baseline_mean is None:
            baseline_mean, baseline_2025 = row["mean_year_end_value"], row["year_2025_end_value"]
        row["incremental_mean_year_end_value_vs_no_filter"] = row["mean_year_end_value"] - baseline_mean
        row["incremental_2025_end_value_vs_no_filter"] = row["year_2025_end_value"] - baseline_2025
        summary_rows.append(row)
        annual.insert(0, "candidate_id", candidate)
        yearly_rows.append(annual)

    pd.DataFrame(summary_rows).to_csv(output_dir / "cross_candidate_execution_matrix.csv", index=False)
    pd.concat(yearly_rows, ignore_index=True).to_csv(output_dir / "cross_candidate_yearly_reset_matrix.csv", index=False)
    pd.DataFrame(exclusion_rows).to_csv(output_dir / "cross_candidate_exclusion_outcome_audit.csv", index=False)
    (output_dir / "review_manifest.json").write_text(json.dumps({
        "uses_2026_outcomes": False,
        "composition_lock": "COMPOSITION_027",
        "g_outer_cap_candidate": "LIGHT_SWITCH_015",
        "execution_rule": "FIRST_TRADABLE_OPEN_FORCED_EXIT",
        "basis": "FIXED_CROSS_CANDIDATE_REVIEW__PIT_PROXY_RESEARCH_ONLY__NOT_LIFECYCLE_FREEZE",
        "candidate_ids": list(CANDIDATES),
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--liquidity-dir", type=Path, required=True)
    parser.add_argument("--portfolio-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    build(args.liquidity_dir, args.portfolio_root, args.output_dir)
