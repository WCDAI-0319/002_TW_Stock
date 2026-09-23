"""Materialize decision-time I-confirmed repeat add orders for NAV replay."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

from CODE.research.build_job3_i_revenue_inventory import attach_latest_revenue


def build(
    events: pd.DataFrame,
    panel: pd.DataFrame,
    second_fraction: float,
    third_plus_fraction: float,
    second_only: bool,
) -> pd.DataFrame:
    """Keep only decision-time I-confirmed repeat events and assign a fixed schedule.

    ``repeat_ignition_number == 1`` is the second ignition.  The optional
    third-plus fraction is an ordinal schedule, never an outcome-based choice.
    """
    x = attach_latest_revenue(events, panel)
    confirmed = x.positive_yoy.fillna(False).astype(bool) & x.accelerating_yoy.fillna(False).astype(bool)
    x = x.loc[x.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") & confirmed].copy()
    if second_only:
        x = x.loc[x.repeat_ignition_number.eq(1)].copy()
    x["add_fraction"] = second_fraction
    x.loc[x.repeat_ignition_number.gt(1), "add_fraction"] = third_plus_fraction
    x = x.loc[x.add_fraction.gt(0)].copy()
    x["entry_kind"] = "I_CONFIRMED_REPEAT_ADD"
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--events", type=Path, required=True)
    p.add_argument("--panel", type=Path, required=True)
    p.add_argument("--fraction", type=float, required=True)
    p.add_argument("--third-plus-fraction", type=float)
    p.add_argument("--second-only", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    third_plus = a.fraction if a.third_plus_fraction is None else a.third_plus_fraction
    if not 0 < a.fraction <= 1 or not 0 <= third_plus <= 1:
        raise ValueError("add fractions must be in (0, 1], with third-plus allowed to be zero")
    x = build(
        pd.read_csv(a.events, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False),
        pd.read_csv(a.panel, parse_dates=["available_at"], low_memory=False),
        a.fraction,
        third_plus,
        a.second_only,
    )
    a.output.parent.mkdir(parents=True, exist_ok=True)
    x.to_csv(a.output, index=False, compression="gzip")


if __name__ == "__main__":
    main()
