"""Materialize the terminal Job3 Rescue candidate registry from fixed NAV outputs."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


FORMAL_0050 = {2019: .361301, 2024: .492776, 2025: .380523}


def collect(candidate_specs: list[tuple[str, str, Path]]) -> pd.DataFrame:
    """Load one annual NAV table per fixed candidate, rejecting sealed years."""
    frames: list[pd.DataFrame] = []
    for candidate_id, family, directory in candidate_specs:
        annual_path = directory / "yearly_reset_portfolio_profit_sum.csv"
        annual = pd.read_csv(annual_path)
        if "year" not in annual or "yearly_return" not in annual:
            raise ValueError(f"invalid annual result: {annual_path}")
        annual["year"] = pd.to_numeric(annual.year, errors="raise").astype(int)
        if annual.year.gt(2025).any():
            raise ValueError("sealed 2026 annual result detected")
        annual["candidate_id"] = candidate_id
        annual["family"] = family
        annual["nav_directory"] = directory.as_posix()
        annual["formal_0050_return"] = annual.year.map(FORMAL_0050)
        annual["formal_0050_excess_pp"] = (annual.yearly_return - annual.formal_0050_return) * 100
        frames.append(annual)
    return pd.concat(frames, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.root
    rescue = root / "DATA/derived/job3_rescue_20260924"
    corrective = root / "DATA/derived/job3_corrective_20260923"
    third = root / "DATA/derived/job3_third_revision"
    specs = [
        ("ALLOCATION_034_ONLY", "sizing", third / "t3_nav_allocation_034_20260922"),
        ("RET20_PRIORITY_ONLY", "ranking", rescue / "ret20_priority_only_v1_current_input_nav"),
        ("RET20_X_ALLOCATION_034", "ranking_x_sizing", rescue / "ret20_priority_x_allocation_034_v1_nav"),
        ("RET20_WEAK_TILT", "ranking_neighbour", rescue / "ret20_priority_weak_tilt_v1_nav"),
        ("RET20_STRONG_TILT", "ranking_neighbour", rescue / "ret20_priority_strong_tilt_v1_nav"),
        ("RET20_ADD_25", "add_reduce", rescue / "ret20_priority_add_second_high_25_nav"),
        ("RET20_ADD_50", "add_reduce", rescue / "ret20_priority_add_second_high_50_nav"),
        ("RET20_ADD_100", "add_reduce", rescue / "ret20_priority_add_second_high_100_nav"),
        ("RET20_REPLACEMENT_M10", "replacement", rescue / "ret20_priority_replacement_m10_nav"),
        ("RET20_REPLACEMENT_M25", "replacement", rescue / "ret20_priority_replacement_m25_nav"),
        ("RET20_REPLACEMENT_M50", "replacement", rescue / "ret20_priority_replacement_m50_nav"),
        ("RET20_LIFECYCLE_PLUS_5", "winner_lifecycle", rescue / "ret20_winner_extension_5_v1_nav"),
        ("RET20_LIFECYCLE_PLUS_10", "winner_lifecycle", rescue / "ret20_winner_extension_10_v1_nav"),
        ("RET20_LIFECYCLE_PLUS_20", "winner_lifecycle", rescue / "ret20_winner_extension_20_v1_nav"),
        ("CONVICTION_V2_RET20_RET10", "conviction", rescue / "conviction_v2_ret20_ret10_v1_nav"),
        ("CONVICTION_V2_RET20_RET10_VOL20", "conviction", rescue / "conviction_v2_ret20_ret10_vol20_v1_nav"),
        ("CONVICTION_V2_FULL", "conviction", rescue / "conviction_score_v2_current_source_v1_nav"),
        ("RET20_X_REVENUE_WEAK", "revenue", rescue / "ret20_x_revenue_weak_v1_nav"),
        ("RET20_X_REVENUE_CENTER", "revenue", rescue / "ret20_x_revenue_center_v1_nav"),
        ("RET20_X_REVENUE_STRONG", "revenue", rescue / "ret20_x_revenue_strong_v1_nav"),
        ("RET20_X_ALLOCATION_034_X_REVENUE_STRONG", "combined", rescue / "ret20_x_allocation_034_x_revenue_strong_v1_nav"),
        ("REVENUE_X_ALLOCATION_034_WEAK", "historical_combined", corrective / "nav_i110_090_x_allocation_034"),
        ("REVENUE_X_ALLOCATION_034_CENTER", "historical_combined", corrective / "nav_i125_075_x_allocation_034"),
        ("REVENUE_X_ALLOCATION_034_STRONG", "historical_combined", corrective / "nav_i140_060_x_allocation_034"),
    ]
    registry = collect(specs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    registry.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
