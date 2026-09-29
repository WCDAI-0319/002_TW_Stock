"""Bind fixed V4/A10 and DSM references without hiding Action10 scope differences."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
YEARLY = Path("DATA/derived/job45_execution_abstraction_20260929/yearly_robustness_matrix.csv")
REFERENCES = {
    "PRIOR_A10_Q90_D10_ADV25": (
        Path("DATA/derived/job45_action10_reopen_20260929/replays/A10_Q90_D10_ADV25_COST10/yearly_metrics.csv"),
        "ROUTINE_ONLY_ACTION10_NOT_STRICT_TOTAL_COMPARABLE"),
    "W2_K1_CONTROL": (
        ROOT / "w2_v2_control/replays/W2_K1_CONTROL/yearly_metrics.csv", "STRICT_TOTAL_ACTION10"),
    "W2_K3_CONTROL": (
        ROOT / "w2_controls_rest/replays/W2_K3_CONTROL/yearly_metrics.csv", "STRICT_TOTAL_ACTION10"),
    "W2_K5_CONTROL": (
        ROOT / "w2_v2_k5_reference/replays/W2_K5_CONTROL/yearly_metrics.csv", "STRICT_TOTAL_ACTION10"),
    "W2_EXPOSURE_DOWN_WEAK90": (
        ROOT / "w2_state_rest/replays/W2_EXPOSURE_DOWN_WEAK90/yearly_metrics.csv", "STRICT_TOTAL_ACTION10"),
    "W2_K_RECENTDOWN5_WEAK2_CONTRACT": (
        ROOT / "w2_v2_recent/replays/W2_K_RECENTDOWN5_WEAK2_CONTRACT/yearly_metrics.csv", "STRICT_TOTAL_ACTION10"),
    "W2_INTEGRATED_RECENTDOWN5": (
        ROOT / "w2_v2_integrated/replays/W2_INTEGRATED_RECENTDOWN5/yearly_metrics.csv", "STRICT_TOTAL_ACTION10"),
}


def build() -> None:
    annual_rows, summary_rows = [], []
    fixed = pd.read_csv(YEARLY)
    fixed = fixed.loc[fixed.candidate_id.eq("EXACT_COST10")].copy()
    if set(fixed.year.astype(int)) != set(range(2017, 2026)):
        raise SystemExit("Fixed V4 yearly reference incomplete")
    sources = {"FIXED_V4_EXACT_TARGET": (fixed, YEARLY, "NOT_STRICT_TOTAL_ACTION10")}
    for cid, (path, action_scope) in REFERENCES.items():
        sources[cid] = (pd.read_csv(path), path, action_scope)
    for cid, (annual, path, action_scope) in sources.items():
        if set(annual.year.astype(int)) != set(range(2017, 2026)):
            raise SystemExit(f"reference missing year: {cid}")
        annual = annual.sort_values("year")
        wealth = float(np.prod(1 + annual.yearly_return))
        summary_rows.append({
            "candidate_id": cid, "period": "2017-2025_YEARLY_RESET_WITH_ZERO_ACTION_2017",
            "cost_bps": 10.0, "wealth_x": wealth,
            "same_chain_9yr_geometric": wealth ** (1 / 9) - 1,
            "invested_8yr_geometric": wealth ** (1 / 8) - 1,
            "worst_annual_mdd": float(annual.mdd.min()),
            "action_scope": action_scope,
            "strict_total_action10_rank_eligible": action_scope == "STRICT_TOTAL_ACTION10",
            "source": path.as_posix(),
        })
        for row in annual.itertuples(index=False):
            annual_rows.append({"candidate_id": cid, "year": int(row.year),
                                "yearly_return": float(row.yearly_return),
                                "mdd": float(row.mdd), "cost_bps": 10.0,
                                "action_scope": action_scope})
    pd.DataFrame(summary_rows).to_csv(ROOT / "w2_matched_reference_summary.csv", index=False)
    pd.DataFrame(annual_rows).to_csv(ROOT / "w2_matched_reference_annual.csv", index=False)


if __name__ == "__main__":
    build()
