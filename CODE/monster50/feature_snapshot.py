"""Decision-time-only technical feature snapshots for Monster50 research."""

from __future__ import annotations

import pandas as pd


FORBIDDEN_SELECT_ENTRY_COLUMNS = {
    "mfe",
    "mae",
    "pnl",
    "nav",
    "realized_pnl",
    "gross_return",
    "accepted_trade",
    "legacy_fundamental_signal",
    "candidate_fundamental_raw_score",
    "first50_day",
    "future_return",
    "route_return",
}


def build_feature_snapshot(prices: pd.DataFrame, *, lookback_sessions: int = 20) -> pd.DataFrame:
    """Return allowlisted features computable at each date close, or fail closed."""
    _validate_inputs(prices, lookback_sessions)
    rows = prices.loc[:, ["date", "code", "close", "volume"]].copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later prices are sealed from Monster50 features")
    if rows["date"].dt.year.lt(2017).any():
        raise ValueError("prices before 2017 are outside the Monster50 development window")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows["close"] = pd.to_numeric(rows["close"], errors="coerce")
    rows["volume"] = pd.to_numeric(rows["volume"], errors="coerce")
    rows = rows.dropna(subset=["date", "code", "close", "volume"])
    rows = rows[(rows["close"] > 0) & (rows["volume"] >= 0)].sort_values(["code", "date"])

    features = []
    for code, block in rows.groupby("code", sort=False):
        block = block.copy()
        block["ret10"] = block["close"].pct_change(10)
        block["ret20"] = block["close"].pct_change(lookback_sessions)
        block["daily_return"] = block["close"].pct_change()
        block["vol20"] = block["daily_return"].rolling(lookback_sessions, min_periods=lookback_sessions).std()
        block["volume_ratio_5_20"] = (
            block["volume"].rolling(5, min_periods=5).mean()
            / block["volume"].rolling(lookback_sessions, min_periods=lookback_sessions).mean()
        )
        usable = block.dropna(subset=["ret10", "ret20", "vol20", "volume_ratio_5_20"])
        for row in usable.itertuples(index=False):
            features.append(
                {
                    "date": row.date,
                    "code": code,
                    "ret10": float(row.ret10),
                    "ret20": float(row.ret20),
                    "vol20": float(row.vol20),
                    "volume_ratio_5_20": float(row.volume_ratio_5_20),
                    "decision_time_only": True,
                }
            )

    return pd.DataFrame(
        features,
        columns=["date", "code", "ret10", "ret20", "vol20", "volume_ratio_5_20", "decision_time_only"],
    )


def _validate_inputs(prices: pd.DataFrame, lookback_sessions: int) -> None:
    required = {"date", "code", "close", "volume"}
    missing = sorted(required - set(prices.columns))
    if missing:
        raise ValueError(f"missing price columns: {missing}")
    forbidden = sorted(
        column
        for column in prices.columns
        if column.lower().startswith(("label_", "d20_", "accepted_"))
        or column.lower() in FORBIDDEN_SELECT_ENTRY_COLUMNS
    )
    if forbidden:
        raise ValueError(f"future-derived or legacy columns are forbidden: {forbidden}")
    if lookback_sessions < 20:
        raise ValueError("lookback_sessions must be at least 20")
