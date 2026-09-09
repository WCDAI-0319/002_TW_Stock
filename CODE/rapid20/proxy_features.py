"""Decision-time technical features for the quarantined raw-price research proxy."""

from __future__ import annotations

import pandas as pd

from CODE.monster50.corporate_action_source import apply_post_event_quarantine


FEATURE_COLUMNS = ("ret60", "ret10", "vol20", "vol5_20", "rs20")


def build_proxy_feature_rows(
    market_rows: pd.DataFrame,
    corporate_action_events: pd.DataFrame,
    *,
    benchmark_code: str = "0050",
    quarantine_sessions: int = 60,
) -> pd.DataFrame:
    """Compute Rapid20 inputs strictly from observed raw OHLCV history.

    The output is research-only because source vintage remains unrecovered.  It
    nevertheless removes every signal whose 60-session feature window starts on
    or after a dated official ex-right/ex-dividend event.
    """
    _validate_market(market_rows)
    rows = apply_post_event_quarantine(market_rows, corporate_action_events, sessions=quarantine_sessions)
    rows["close"] = pd.to_numeric(rows["close"], errors="raise")
    rows["volume"] = pd.to_numeric(rows["volume"], errors="raise")
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from proxy feature generation")
    if (rows["close"] <= 0).any() or (rows["volume"] < 0).any():
        raise ValueError("market prices must be positive and volume nonnegative")
    rows = rows.sort_values(["code", "date"]).reset_index(drop=True)
    grouped = rows.groupby("code", sort=False)
    rows["ret60"] = grouped["close"].pct_change(60, fill_method=None)
    rows["ret10"] = grouped["close"].pct_change(10, fill_method=None)
    rows["ret20"] = grouped["close"].pct_change(20, fill_method=None)
    rows["vol20"] = grouped["close"].pct_change(fill_method=None).transform(lambda value: value.rolling(20, min_periods=20).std())
    volume5 = grouped["volume"].transform(lambda value: value.rolling(5, min_periods=5).mean())
    volume20 = grouped["volume"].transform(lambda value: value.rolling(20, min_periods=20).mean())
    rows["vol5_20"] = volume5 / volume20
    benchmark = rows.loc[rows["code"].eq(str(benchmark_code).zfill(4)), ["date", "ret20"]].rename(columns={"ret20": "benchmark_ret20"})
    if benchmark.empty:
        raise ValueError(f"market rows have no benchmark {benchmark_code}")
    rows = rows.merge(benchmark, on="date", how="left")
    rows["rs20"] = rows["ret20"] - rows["benchmark_ret20"]
    rows["decision_time_only"] = True
    return rows.dropna(subset=FEATURE_COLUMNS).reset_index(drop=True)


def _validate_market(market_rows: pd.DataFrame) -> None:
    required = {"date", "code", "close", "volume"}
    if missing := sorted(required - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
