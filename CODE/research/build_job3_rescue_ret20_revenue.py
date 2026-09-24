"""Bounded decision-time MOPS revenue confirmation overlay for ret20 priority."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.research.build_job3_i_revenue_inventory import attach_latest_revenue


def apply_ret20_revenue_priority(
    rows: pd.DataFrame, *, confirmed_multiplier: float, unconfirmed_multiplier: float
) -> pd.DataFrame:
    """Apply a fixed, decision-time revenue overlay to an existing ret20 score.

    The supplied score is the ret20-only score.  This function never reads any
    outcome column; the resulting score is normalized solely within each signal
    timestamp under the frozen daily-cap semantics.
    """
    required = {"signal_date", "current_cap", "m_score", "i_revenue_available", "i_revenue_confirmed"}
    if missing := required.difference(rows.columns):
        raise ValueError(f"rows missing {sorted(missing)}")
    if any(column.lower().startswith("future_") for column in rows.columns):
        raise ValueError("future outcome field supplied to decision-time scorer")
    if not 0 < confirmed_multiplier and 0 < unconfirmed_multiplier:
        raise ValueError("revenue multipliers must be positive")
    output = rows.copy()
    output["i_revenue_available"] = output.i_revenue_available.fillna(False).astype(bool)
    output["i_revenue_confirmed"] = output.i_revenue_confirmed.fillna(False).astype(bool)
    output["revenue_priority_multiplier"] = 1.0
    output.loc[output.i_revenue_confirmed, "revenue_priority_multiplier"] = confirmed_multiplier
    output.loc[output.i_revenue_available & ~output.i_revenue_confirmed, "revenue_priority_multiplier"] = unconfirmed_multiplier
    output["m_score"] = output.m_score * output.revenue_priority_multiplier
    output["signal_date"] = pd.to_datetime(output.signal_date, errors="raise").dt.normalize()
    output["current_cap"] = pd.to_numeric(output.current_cap, errors="raise")
    if output.groupby("signal_date").current_cap.nunique().gt(1).any():
        raise ValueError("a signal-day must have one frozen G cap")
    score_total = output.groupby("signal_date").m_score.transform("sum")
    output["allocation_fraction"] = output.current_cap * output.m_score / score_total
    output["max_position_share"] = 1.0
    output["position_cap_fraction"] = output.current_cap
    output["sized_allocation_fraction"] = output.allocation_fraction
    output["allocation_candidate_id"] = "RET20_PRIORITY_X_MOPS_REVENUE"
    output["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    output["ret20_revenue_variant"] = (
        f"RET20_X_REVENUE__CONF_{confirmed_multiplier:.2f}__UNCONF_{unconfirmed_multiplier:.2f}"
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--revenue-panel", type=Path, required=True)
    parser.add_argument("--confirmed-multiplier", type=float, required=True)
    parser.add_argument("--unconfirmed-multiplier", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = pd.read_csv(args.trades, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False)
    if rows[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")
    panel = pd.read_csv(args.revenue_panel, parse_dates=["available_at"], low_memory=False)
    annotated = attach_latest_revenue(rows, panel)
    annotated["i_revenue_available"] = annotated.revenue_available_at.notna()
    annotated["i_revenue_confirmed"] = (
        annotated.i_revenue_available
        & annotated.positive_yoy.fillna(False).astype(bool)
        & annotated.accelerating_yoy.fillna(False).astype(bool)
    )
    result = apply_ret20_revenue_priority(
        annotated,
        confirmed_multiplier=args.confirmed_multiplier,
        unconfirmed_multiplier=args.unconfirmed_multiplier,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")


if __name__ == "__main__":
    main()
