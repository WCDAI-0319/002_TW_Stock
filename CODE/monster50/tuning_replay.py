"""Observed-path diagnostics and bounded early-exit research helpers."""

from __future__ import annotations

import pandas as pd


REQUIRED_TRADE_COLUMNS = {"code", "entry_date", "entry_price", "exit_date", "exit_price", "realized_return"}
REQUIRED_MARKET_COLUMNS = {"date", "code", "open", "high", "low", "close"}


def compute_path_diagnostics(trades: pd.DataFrame, market_rows: pd.DataFrame) -> pd.DataFrame:
    """Attach diagnostics derived only from prices observed before each actual exit."""
    prepared, market_by_code = _prepare(trades, market_rows)
    records = []
    for trade in prepared.itertuples(index=False):
        path = _path_between(market_by_code.get(trade.code), trade.entry_date, trade.exit_date)
        if path.empty:
            continue
        entry_price = float(trade.entry_price)
        high_returns = path["high"] / entry_price - 1.0
        low_returns = path["low"] / entry_price - 1.0
        mfe = float(high_returns.max())
        mae = float(low_returns.min())
        realized = float(trade.realized_return)
        record = {
            **trade._asdict(),
            "mfe": mfe,
            "mae": mae,
            "upside_capture_efficiency": realized / mfe if mfe > 0 else None,
            "peak_to_exit_giveback": mfe - realized,
            "time_to_mfe_bd": int(high_returns.to_numpy().argmax()),
        }
        for horizon in (2, 3, 5, 10, 20):
            record[f"mfe_d{horizon}"] = (
                float(path.iloc[:horizon + 1]["high"].max() / entry_price - 1.0)
                if len(path) > horizon
                else None
            )
        records.append(record)
    return pd.DataFrame(records)


def apply_early_failure_exit(
    trades: pd.DataFrame,
    market_rows: pd.DataFrame,
    *,
    check_bd: int,
    min_mfe: float,
    max_drawdown: float,
) -> pd.DataFrame:
    """Exit next open after a predeclared observed-path failure state.

    A baseline trade that has already exited by the decision date is untouched.
    """
    if check_bd < 1:
        raise ValueError("check_bd must be positive")
    prepared, market_by_code = _prepare(trades, market_rows)
    records = []
    for trade in prepared.itertuples(index=False):
        row = trade._asdict()
        code_market = market_by_code.get(trade.code)
        entry_position = _date_position(code_market, trade.entry_date)
        if entry_position is None:
            records.append(row)
            continue
        decision_position = entry_position + check_bd
        execution_position = decision_position + 1
        exit_position = _date_position(code_market, trade.exit_date)
        if exit_position is None or execution_position >= len(code_market) or execution_position >= exit_position:
            records.append(row)
            continue
        observed = code_market.iloc[entry_position + 1:decision_position + 1]
        entry_price = float(trade.entry_price)
        mfe = float(observed["high"].max() / entry_price - 1.0)
        drawdown = float(observed["low"].min() / entry_price - 1.0)
        if mfe >= min_mfe and drawdown > max_drawdown:
            records.append(row)
            continue
        exit_row = code_market.iloc[execution_position]
        row.update(
            {
                "exit_date": exit_row.date,
                "exit_price": float(exit_row.open),
                "holding_bd": int(execution_position - entry_position),
                "exit_reason": f"TUNE_EARLY_FAILURE_D{check_bd}",
                "realized_return": float(exit_row.open) / entry_price - 1.0,
            }
        )
        records.append(row)
    return pd.DataFrame(records, columns=prepared.columns)


def _prepare(trades: pd.DataFrame, market_rows: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    _require_columns(trades, REQUIRED_TRADE_COLUMNS, "trade")
    _require_columns(market_rows, REQUIRED_MARKET_COLUMNS, "market")
    prepared = trades.copy()
    prepared["code"] = prepared["code"].astype(str).str.zfill(4)
    prepared["entry_date"] = pd.to_datetime(prepared["entry_date"], errors="raise")
    prepared["exit_date"] = pd.to_datetime(prepared["exit_date"], errors="raise")
    market = market_rows.copy()
    market["code"] = market["code"].astype(str).str.zfill(4)
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    for field in ("open", "high", "low", "close"):
        market[field] = pd.to_numeric(market[field], errors="raise")
    grouped = {code: block.sort_values("date").reset_index(drop=True) for code, block in market.groupby("code", sort=False)}
    return prepared, grouped


def _path_between(market: pd.DataFrame | None, entry_date: object, exit_date: object) -> pd.DataFrame:
    if market is None:
        return pd.DataFrame()
    return market.loc[market["date"].between(pd.Timestamp(entry_date), pd.Timestamp(exit_date), inclusive="both")]


def _date_position(market: pd.DataFrame | None, date: object) -> int | None:
    if market is None:
        return None
    matched = market.index[market["date"].eq(pd.Timestamp(date))]
    return int(matched[0]) if len(matched) else None


def _require_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{label} rows missing columns: {missing}")
