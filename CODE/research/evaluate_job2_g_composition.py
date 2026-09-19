"""Evaluate a frozen G ledger against frozen Job1 independent trade returns.

This is deliberately not a portfolio simulation.  A signal-day G cap is applied
only as an exposure-equivalent multiplier to each already-frozen independent
trade return; no allocation, sizing, cash, overlap, or NAV state is created.
"""

from __future__ import annotations

import pandas as pd


def apply_g_cap(trades: pd.DataFrame, g_ledger: pd.DataFrame) -> pd.DataFrame:
    """Attach the same-day frozen G cap and fail closed for any unavailable cap."""
    required_trades = {"signal_date", "realized_return"}
    required_ledger = {"decision_date", "g_state", "current_cap"}
    if missing := required_trades - set(trades.columns):
        raise ValueError(f"trade ledger missing columns: {sorted(missing)}")
    if missing := required_ledger - set(g_ledger.columns):
        raise ValueError(f"G ledger missing columns: {sorted(missing)}")

    left = trades.copy()
    left["signal_date"] = pd.to_datetime(left["signal_date"], errors="raise").dt.normalize()
    right = g_ledger.loc[:, ["decision_date", "g_state", "current_cap"]].copy()
    right["decision_date"] = pd.to_datetime(right["decision_date"], errors="raise").dt.normalize()
    if right["decision_date"].duplicated().any():
        raise ValueError("G ledger has duplicate decision dates")
    output = left.merge(right, left_on="signal_date", right_on="decision_date", how="left", validate="many_to_one")
    output["current_cap"] = pd.to_numeric(output["current_cap"], errors="coerce")
    if output["current_cap"].isna().any():
        missing_dates = output.loc[output["current_cap"].isna(), "signal_date"].dt.strftime("%Y-%m-%d").unique()
        raise ValueError(f"G cap unavailable for frozen trade signal dates: {sorted(missing_dates)[:5]}")
    if (~output["current_cap"].between(0.0, 1.0)).any():
        raise ValueError("G cap falls outside the frozen [0, 1] exposure range")
    output["realized_return"] = pd.to_numeric(output["realized_return"], errors="raise")
    output["cap_equivalent_return"] = output["realized_return"] * output["current_cap"]
    return output


def independent_trade_summary(capped_trades: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return full-period and signal-year summaries without portfolio aggregation."""
    frame = capped_trades.copy()
    frame["year"] = pd.to_datetime(frame["signal_date"], errors="raise").dt.year
    raw = frame["realized_return"]
    capped = frame["cap_equivalent_return"]
    summary = pd.DataFrame(
        [
            {
                "trade_count": len(frame),
                "raw_profit_sum": raw.sum(),
                "cap_equivalent_profit_sum": capped.sum(),
                "positive_return_retained": capped.where(raw.gt(0), 0.0).sum() / raw.where(raw.gt(0), 0.0).sum(),
                "negative_return_avoided": capped.where(raw.lt(0), 0.0).sum() - raw.where(raw.lt(0), 0.0).sum(),
                "zero_cap_trade_count": int(frame["current_cap"].eq(0.0).sum()),
                "profit_sum_basis": "NON_PORTFOLIO_INDEPENDENT_TRADE_SUM__G_CAP_EQUIVALENT",
            }
        ]
    )
    yearly = (
        frame.groupby("year", as_index=False)
        .agg(
            trade_count=("realized_return", "size"),
            raw_profit_sum=("realized_return", "sum"),
            cap_equivalent_profit_sum=("cap_equivalent_return", "sum"),
            zero_cap_trade_count=("current_cap", lambda value: int(value.eq(0.0).sum())),
        )
        .sort_values("year")
    )
    return summary, yearly
