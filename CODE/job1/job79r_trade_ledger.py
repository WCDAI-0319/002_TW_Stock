"""Common non-portfolio diagnostics for frozen Job 1 trade replays."""

from __future__ import annotations

import math

import pandas as pd


def decorate_independent_ledger(
    trades: pd.DataFrame,
    market_rows: pd.DataFrame,
    *,
    policy_id: str,
) -> pd.DataFrame:
    """Attach held-path diagnostics without changing entry or exit mechanics."""
    required_trades = {
        "signal_date", "code", "entry_date", "entry_price", "exit_date", "exit_price", "realized_return",
    }
    if missing := sorted(required_trades - set(trades.columns)):
        raise ValueError(f"trades missing columns: {missing}")
    result = trades.copy()
    for field in ("signal_date", "entry_date", "exit_date"):
        result[field] = pd.to_datetime(result[field], errors="raise")
    if result[["signal_date", "entry_date", "exit_date"]].stack().dt.year.gt(2025).any():
        raise ValueError("2026 and later inputs are sealed from Job79R ledger replay")
    if result.empty:
        return result.assign(
            mfe=pd.Series(dtype=float), mae=pd.Series(dtype=float), peak_to_exit_giveback=pd.Series(dtype=float),
            signal_year=pd.Series(dtype=int), policy_id=pd.Series(dtype=str), independent_trade=True,
        )
    required_market = {"date", "code", "high", "low"}
    if missing := sorted(required_market - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
    market = market_rows.copy()
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    if market["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later market rows are sealed from Job79R ledger replay")
    market["code"] = market["code"].astype(str).str.zfill(4)
    for field in ("high", "low"):
        market[field] = pd.to_numeric(market[field], errors="raise")
    by_code = {code: block.sort_values("date") for code, block in market.groupby("code", sort=False)}
    diagnostics: list[dict[str, float]] = []
    for trade in result.itertuples(index=False):
        path = by_code.get(str(trade.code).zfill(4), pd.DataFrame())
        path = path.loc[path["date"].between(trade.entry_date, trade.exit_date, inclusive="both")]
        if path.empty:
            raise ValueError(f"no held market path for {trade.code} {trade.entry_date.date()}")
        entry_price = float(trade.entry_price)
        peak_return = float(path["high"].max()) / entry_price - 1.0
        exit_return = float(trade.exit_price) / entry_price - 1.0
        diagnostics.append(
            {
                "mfe": peak_return,
                "mae": float(path["low"].min()) / entry_price - 1.0,
                "peak_to_exit_giveback": max(0.0, peak_return - exit_return),
            }
        )
    diagnostic_frame = pd.DataFrame(diagnostics, index=result.index)
    result = result.join(diagnostic_frame)
    result["signal_year"] = result["signal_date"].dt.year.astype(int)
    result["policy_id"] = policy_id
    result["independent_trade"] = True
    return result


def summarize_independent_ledger(ledger: pd.DataFrame) -> dict[str, float | int | str]:
    """Return a compact, explicitly non-portfolio set of trade statistics."""
    required = {"realized_return", "holding_bd", "mfe", "mae", "peak_to_exit_giveback"}
    if missing := sorted(required - set(ledger.columns)):
        raise ValueError(f"ledger missing columns: {missing}")
    returns = pd.to_numeric(ledger["realized_return"], errors="raise")
    gains = float(returns.loc[returns.gt(0)].sum())
    losses = float(-returns.loc[returns.lt(0)].sum())
    profit_factor = math.inf if losses == 0 and gains > 0 else (gains / losses if losses else 0.0)
    def _mean(column: str) -> float:
        return float(pd.to_numeric(ledger[column], errors="raise").mean()) if len(ledger) else math.nan
    return {
        "trade_count": int(len(ledger)),
        "mean_return": _mean("realized_return"),
        "median_return": float(returns.median()) if len(returns) else math.nan,
        "win_rate": float(returns.gt(0).mean()) if len(returns) else math.nan,
        "profit_factor": profit_factor,
        "profit_sum": float(returns.sum()),
        "profit_sum_basis": "NON_PORTFOLIO_INDEPENDENT_TRADE_SUM",
        "mean_holding_bd": _mean("holding_bd"),
        "mean_mfe": _mean("mfe"),
        "mean_mae": _mean("mae"),
        "mean_peak_to_exit_giveback": _mean("peak_to_exit_giveback"),
    }
