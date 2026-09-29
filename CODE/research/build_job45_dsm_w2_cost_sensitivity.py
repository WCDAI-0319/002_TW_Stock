"""Bind exact 5/10/25-bps survivor costs and matched K1 differences."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
FILES = {
    ("W2_K1_CONTROL", 5): "w2_v2_k1_cost05_guard.csv",
    ("W2_K1_CONTROL", 10): "w2_v2_guard_matrix.csv",
    ("W2_K1_CONTROL", 25): "w2_v2_k1_cost25_guard.csv",
    ("W2_K_RECENTDOWN5_WEAK2_CONTRACT", 5): "w2_v2_recent_cost05_guard.csv",
    ("W2_K_RECENTDOWN5_WEAK2_CONTRACT", 10): "w2_v2_guard_matrix.csv",
    ("W2_K_RECENTDOWN5_WEAK2_CONTRACT", 25): "w2_v2_recent_cost25_guard.csv",
    ("W2_EXPOSURE_DOWN_WEAK90", 5): "w2_cost05_guard.csv",
    ("W2_EXPOSURE_DOWN_WEAK90", 10): "w2_research_guard_matrix.csv",
    ("W2_EXPOSURE_DOWN_WEAK90", 25): "w2_cost25_guard.csv",
}


def build() -> None:
    rows = []
    for (candidate, cost), name in FILES.items():
        guard = pd.read_csv(ROOT / name)
        suffix = f"_COST{cost:02d}" if cost != 10 else ""
        row = guard.loc[guard.candidate_id.eq(candidate + suffix)]
        if len(row) != 1:
            raise SystemExit(f"cost cell missing or duplicated: {candidate}, {cost}")
        item = row.iloc[0]
        if str(item.guard_pass) != "True" or item.status != "COMPLETE" or int(item.year_count) != 9:
            raise SystemExit(f"cost hard guard failed: {candidate}, {cost}")
        rows.append({"candidate_id": candidate, "cost_bps": cost,
                     "wealth_x": float(item.wealth_x),
                     "geometric_annual": float(item.geometric_annual),
                     "worst_annual_mdd": float(item.worst_annual_mdd),
                     "max_total_actions": int(item.max_total_actions),
                     "guard_pass": True,
                     "engine_version": "W2_V1" if candidate == "W2_EXPOSURE_DOWN_WEAK90" else "W2_V2",
                     "source_guard": (ROOT / name).as_posix()})
    output = pd.DataFrame(rows).sort_values(["candidate_id", "cost_bps"])
    baseline = output.loc[output.candidate_id.eq("W2_K1_CONTROL")].set_index("cost_bps")
    output["wealth_delta_vs_k1_x"] = output.apply(
        lambda row: float(row.wealth_x - baseline.loc[row.cost_bps, "wealth_x"]), axis=1)
    output["geometric_delta_vs_k1_pp"] = output.apply(
        lambda row: float(100 * (row.geometric_annual - baseline.loc[row.cost_bps, "geometric_annual"])), axis=1)
    output.to_csv(ROOT / "w2_final_cost_sensitivity.csv", index=False)
    print(output[["candidate_id", "cost_bps", "wealth_x", "wealth_delta_vs_k1_x"]].to_string(index=False))


if __name__ == "__main__":
    build()
