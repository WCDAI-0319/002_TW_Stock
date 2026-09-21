"""Compare the bounded Job3 re-entry confirmation grid against frozen OBS10."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]


def select_reentry_winner(candidates: pd.DataFrame) -> str:
    """Retain baseline unless a confirmation candidate dominates wealth and MDD."""
    baseline = candidates.loc[candidates.candidate_id.eq("REENTRY_CONFIRM_0D")].iloc[0]
    challengers = candidates.loc[~candidates.candidate_id.eq("REENTRY_CONFIRM_0D")]
    dominates = challengers.loc[
        challengers.mean_year_end_value.ge(baseline.mean_year_end_value)
        & challengers.profit_sum_ntd.ge(baseline.profit_sum_ntd)
        & challengers.worst_mdd.ge(baseline.worst_mdd)
        & (
            challengers.mean_year_end_value.gt(baseline.mean_year_end_value)
            | challengers.profit_sum_ntd.gt(baseline.profit_sum_ntd)
            | challengers.worst_mdd.gt(baseline.worst_mdd)
        )
    ]
    return "REENTRY_CONFIRM_0D" if dominates.empty else str(dominates.sort_values(["mean_year_end_value", "profit_sum_ntd"], ascending=False).iloc[0].candidate_id)


def build(candidate_root: Path, output_dir: Path) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    annual_frames: list[pd.DataFrame] = []
    for sessions in range(4):
        path = candidate_root / f"reentry_confirmation_{sessions}d_20260921_v1"
        manifest = json.loads((path / "portfolio_nav_result.json").read_text(encoding="utf-8"))
        annual = pd.read_csv(path / "yearly_reset_portfolio_profit_sum.csv")
        candidate_id = str(manifest["candidate_id"])
        rows.append({
            "candidate_id": candidate_id,
            "confirmation_sessions": sessions,
            "mean_year_end_value": float(manifest["mean_year_end_value"]),
            "profit_sum_ntd": float(manifest["profit_sum_ntd"]),
            "mean_mdd": float(annual.mdd.mean()),
            "worst_mdd": float(annual.mdd.min()),
            "turnover_notional": float(annual.turnover_notional.sum()),
            "cap_reduction_notional": float(annual.cap_reduction_notional.sum()),
            "delayed_reentry_sessions": int(manifest["delayed_reentry_sessions"]),
            "all_open_cap_invariants_pass": bool(manifest["all_open_cap_invariants_pass"]),
            "cap_shortfall_sessions": int(manifest["cap_shortfall_sessions"]),
        })
        annual.insert(0, "candidate_id", candidate_id)
        annual_frames.append(annual)
    comparison = pd.DataFrame(rows).sort_values("confirmation_sessions", kind="mergesort")
    baseline = comparison.iloc[0]
    for column in ["mean_year_end_value", "profit_sum_ntd", "mean_mdd", "worst_mdd", "turnover_notional", "cap_reduction_notional"]:
        comparison[f"delta_{column}_vs_0d"] = comparison[column] - baseline[column]
    winner = select_reentry_winner(comparison)
    comparison["selection"] = comparison.candidate_id.eq(winner).map({True: "RETAIN", False: "REJECTED_DOMINATED"})
    comparison.to_csv(output_dir / "job3_reentry_confirmation_comparison.csv", index=False)
    pd.concat(annual_frames, ignore_index=True).to_csv(output_dir / "job3_reentry_confirmation_annual_matrix.csv", index=False)
    result = {
        "status": "REJECT_ALL_REENTRY_CONFIRMATION_CANDIDATES__RETAIN_FROZEN_OBS10_EXECUTION" if winner == "REENTRY_CONFIRM_0D" else "CANDIDATE_REQUIRES_FURTHER_VALIDATION",
        "winner": winner,
        "uses_2026_outcomes": False,
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "scope": "Bounded Job3B execution sensitivity only; COMPOSITION_027, LIGHT_SWITCH_015 and Job2 Freeze remain unchanged.",
        "selection_rule": "A challenger must dominate 0D on mean annual year-end value, profit sum, and worst MDD, with one strict improvement; otherwise retain 0D.",
    }
    (output_dir / "job3_reentry_confirmation_result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, default=ROOT / "DATA/derived/job3_attribution")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(**vars(args)), indent=2))
