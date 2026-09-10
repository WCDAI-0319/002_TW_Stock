"""Research-only Monster50 proxy features and fixed downstream replay.

This module never certifies a source or a model.  It exists to test the
outcome-safe D31-style generator against the available quarantined proxy data
while the formal market/benchmark and adjusted-price dependencies remain open.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


REQUIRED_MARKET_COLUMNS = {"date", "code", "open", "high", "low", "close", "volume", "ca_quarantine60"}
REQUIRED_INTERVAL_COLUMNS = {"code", "industry_code", "valid_from", "valid_to"}
REQUIRED_CANDIDATE_COLUMNS = {"date", "code", "entry_tier"}
TRADE_COLUMNS = [
    "signal_date", "code", "entry_tier", "entry_date", "entry_price", "exit_date", "exit_price",
    "holding_bd", "exit_reason", "realized_return", "research_only", "source_pit_status",
]
TRIGGER_COLUMNS = [
    "signal_date", "code", "entry_tier", "signal_status", "active_entry_date", "active_exit_date",
    "suppressed_trigger_index", "research_only", "source_pit_status",
]


def filter_ordinary_equity_rows(rows: pd.DataFrame) -> pd.DataFrame:
    """Match the protected ordinary-equity universe used for dated intervals."""
    if "code" not in rows.columns:
        raise ValueError("market rows missing columns: ['code']")
    result = rows.copy()
    result["code"] = result["code"].astype(str).str.zfill(4)
    return result.loc[result["code"].str.fullmatch(r"\d{4}") & ~result["code"].str.startswith("00")].copy()


def build_research_proxy_snapshot(market_rows: pd.DataFrame, intervals: pd.DataFrame) -> pd.DataFrame:
    """Build dated-industry technical features from a corporate-action-safe proxy.

    Industry and broad-market returns are equal-weight research proxies, not a
    replacement for the required certified 0050 benchmark.  Every source row
    must have a valid interval; the function does not infer or backfill one.
    """
    _require_columns(market_rows, REQUIRED_MARKET_COLUMNS, "market")
    _require_columns(intervals, REQUIRED_INTERVAL_COLUMNS, "interval")
    market = market_rows.copy()
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    market["code"] = market["code"].astype(str).str.zfill(4)
    if market["date"].dt.year.lt(2017).any() or market["date"].dt.year.gt(2025).any():
        raise ValueError("research proxy market rows must remain within 2017-2025")
    for column in ("open", "high", "low", "close", "volume"):
        market[column] = pd.to_numeric(market[column], errors="raise")
    if market[["open", "high", "low", "close"]].le(0).any().any() or market["volume"].lt(0).any():
        raise ValueError("market prices and volume must be non-negative with positive prices")

    chronological = _attach_dated_industry(market, intervals).sort_values(["code", "date"])
    chronological["ret20"] = chronological.groupby("code", sort=False)["close"].pct_change(
        20, fill_method=None
    )
    chronological["ret60"] = chronological.groupby("code", sort=False)["close"].pct_change(
        60, fill_method=None
    )
    daily_return = chronological.groupby("code", sort=False)["close"].pct_change(fill_method=None)
    chronological["vol20"] = daily_return.groupby(chronological["code"], sort=False).transform(
        lambda values: values.rolling(20, min_periods=20).std()
    )
    volume_mean5 = chronological.groupby("code", sort=False)["volume"].transform(
        lambda values: values.rolling(5, min_periods=5).mean()
    )
    volume_mean20 = chronological.groupby("code", sort=False)["volume"].transform(
        lambda values: values.rolling(20, min_periods=20).mean()
    )
    chronological["vol5_20"] = volume_mean5 / volume_mean20
    feature_columns = ["ret20", "ret60", "vol20", "vol5_20"]
    feature_valid = chronological[feature_columns].replace([np.inf, -np.inf], np.nan).notna().all(axis=1)
    clean = chronological.loc[
        ~chronological["ca_quarantine60"].fillna(True).astype(bool) & feature_valid
    ].copy()
    clean["industry_ret20"] = clean.groupby(["date", "industry_code"], sort=False)["ret20"].transform("mean")
    clean["market_ret20"] = clean.groupby("date", sort=False)["ret20"].transform("mean")
    clean["industry_rs20"] = clean["industry_ret20"] - clean["market_ret20"]
    clean["stock_vs_ind20"] = clean["ret20"] - clean["industry_ret20"]
    output = clean.dropna(subset=["industry_rs20", "stock_vs_ind20"]).loc[
        :, ["date", "code", "industry_rs20", "stock_vs_ind20", "vol20", "ret60", "vol5_20", "ret20"]
    ]
    output["decision_time_only"] = True
    return output.sort_values(["date", "code"], ignore_index=True)


def replay_fixed_research_proxy_trades(candidates: pd.DataFrame, market_rows: pd.DataFrame) -> pd.DataFrame:
    """Replay D44 and D42 priors with next-open execution on independent trades.

    This legacy diagnostic intentionally keeps every independently executable
    signal as a trade so historical Job 1 evidence remains reproducible.  Use
    replay_active_suppressed_research_proxy_trades for position-realistic
    performance and trigger-state research.
    """
    candidates, market_by_code = _prepare_replay_inputs(candidates, market_rows)
    records: list[dict[str, object]] = []
    for code, candidate_rows in candidates.groupby("code", sort=False):
        code_market = market_by_code.get(code)
        if code_market is None:
            continue
        date_positions = pd.Series(code_market.index.to_numpy(), index=code_market["date"])
        for candidate in candidate_rows.itertuples(index=False):
            trade, _ = _replay_candidate(candidate, code_market, date_positions)
            if trade is not None:
                records.append(trade)
    return pd.DataFrame(records, columns=TRADE_COLUMNS)


def replay_active_suppressed_research_proxy_trades(
    candidates: pd.DataFrame,
    market_rows: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Replay one live position per code while retaining every trigger signal.

    A signal is suppressed only when it occurs before the active position's
    exit date.  An exit executes at that date's open, so a new signal observed
    at the close of the same exit date is eligible for a next-open re-entry.
    Suppressed signals remain in the trigger ledger for future scale-in/out
    research and are never silently discarded.
    """
    candidates, market_by_code = _prepare_replay_inputs(candidates, market_rows)
    trade_records: list[dict[str, object]] = []
    trigger_records: list[dict[str, object]] = []

    for code, candidate_rows in candidates.groupby("code", sort=False):
        code_market = market_by_code.get(code)
        candidate_rows = candidate_rows.sort_values("date")
        if code_market is None:
            for candidate in candidate_rows.itertuples(index=False):
                trigger_records.append(_trigger_record(candidate, "NO_MARKET_ROW"))
            continue

        date_positions = pd.Series(code_market.index.to_numpy(), index=code_market["date"])
        active_entry_date: pd.Timestamp | None = None
        active_exit_date: pd.Timestamp | None = None
        suppressed_trigger_index = 0

        for candidate in candidate_rows.itertuples(index=False):
            signal_date = pd.Timestamp(candidate.date)
            if active_exit_date is not None and signal_date < active_exit_date:
                suppressed_trigger_index += 1
                trigger_records.append(
                    _trigger_record(
                        candidate,
                        "SUPPRESSED_ACTIVE_POSITION",
                        active_entry_date=active_entry_date,
                        active_exit_date=active_exit_date,
                        suppressed_trigger_index=suppressed_trigger_index,
                    )
                )
                continue

            active_entry_date = None
            active_exit_date = None
            suppressed_trigger_index = 0
            trade, status = _replay_candidate(candidate, code_market, date_positions)
            if trade is None:
                trigger_records.append(_trigger_record(candidate, status))
                continue

            active_entry_date = pd.Timestamp(trade["entry_date"])
            active_exit_date = pd.Timestamp(trade["exit_date"])
            trade_records.append(trade)
            trigger_records.append(
                _trigger_record(
                    candidate,
                    "EXECUTED_ENTRY",
                    active_entry_date=active_entry_date,
                    active_exit_date=active_exit_date,
                )
            )

    return (
        pd.DataFrame(trade_records, columns=TRADE_COLUMNS),
        pd.DataFrame(trigger_records, columns=TRIGGER_COLUMNS),
    )


def _prepare_replay_inputs(
    candidates: pd.DataFrame,
    market_rows: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    _require_columns(candidates, REQUIRED_CANDIDATE_COLUMNS, "candidate")
    _require_columns(market_rows, {"date", "code", "open", "high", "low", "close"}, "market")
    market = market_rows.copy()
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    market["code"] = market["code"].astype(str).str.zfill(4)
    for column in ("open", "high", "low", "close"):
        market[column] = pd.to_numeric(market[column], errors="raise")
    prepared_candidates = candidates.copy()
    prepared_candidates["date"] = pd.to_datetime(prepared_candidates["date"], errors="raise")
    prepared_candidates["code"] = prepared_candidates["code"].astype(str).str.zfill(4)
    market_by_code = {
        code: block.reset_index(drop=True)
        for code, block in market.sort_values(["code", "date"]).groupby("code", sort=False)
    }
    return prepared_candidates, market_by_code


def _replay_candidate(
    candidate: object,
    code_market: pd.DataFrame,
    date_positions: pd.Series,
) -> tuple[dict[str, object] | None, str]:
    signal_position = date_positions.get(pd.Timestamp(candidate.date))
    if signal_position is None:
        return None, "NO_MARKET_ROW"
    path = code_market.iloc[int(signal_position) + 1:].reset_index(drop=True)
    if len(path) < 12:
        return None, "INSUFFICIENT_EXIT_HORIZON"

    entry = path.iloc[0]
    entry_price = float(entry.open)
    proof_path = path.iloc[1:11]
    proof_mfe = float(proof_path["high"].max() / entry_price - 1.0)
    proof_drawdown = float(proof_path["low"].min() / entry_price - 1.0)
    if proof_mfe < 0.15 or proof_drawdown <= -0.15:
        exit_row = path.iloc[11]
        reason = "D44_PROOF_FAILURE"
    else:
        exit_row, reason = _d42_exit(path, entry_price)
    exit_price = float(exit_row.open)
    return (
        {
            "signal_date": pd.Timestamp(candidate.date),
            "code": str(candidate.code).zfill(4),
            "entry_tier": candidate.entry_tier,
            "entry_date": entry.date,
            "entry_price": entry_price,
            "exit_date": exit_row.date,
            "exit_price": exit_price,
            "holding_bd": int(exit_row.name),
            "exit_reason": reason,
            "realized_return": exit_price / entry_price - 1.0,
            "research_only": True,
            "source_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        },
        "EXECUTED_ENTRY",
    )


def _trigger_record(
    candidate: object,
    signal_status: str,
    *,
    active_entry_date: pd.Timestamp | None = None,
    active_exit_date: pd.Timestamp | None = None,
    suppressed_trigger_index: int = 0,
) -> dict[str, object]:
    return {
        "signal_date": pd.Timestamp(candidate.date),
        "code": str(candidate.code).zfill(4),
        "entry_tier": candidate.entry_tier,
        "signal_status": signal_status,
        "active_entry_date": active_entry_date,
        "active_exit_date": active_exit_date,
        "suppressed_trigger_index": suppressed_trigger_index,
        "research_only": True,
        "source_pit_status": "PIT_PROXY_RESEARCH_ONLY",
    }


def _attach_dated_industry(market: pd.DataFrame, intervals: pd.DataFrame) -> pd.DataFrame:
    source = intervals.copy()
    source["code"] = source["code"].astype(str).str.zfill(4)
    source["valid_from"] = pd.to_datetime(source["valid_from"], errors="raise")
    source["valid_to"] = pd.to_datetime(source["valid_to"], errors="raise")
    market = market.copy()
    market["_market_row_id"] = range(len(market))
    merged = market.merge(source[["code", "industry_code", "valid_from", "valid_to"]], on="code", how="left")
    matched = merged.loc[merged["date"].between(merged["valid_from"], merged["valid_to"], inclusive="both")].copy()
    matched_counts = matched.groupby("_market_row_id").size()
    missing = pd.Index(market["_market_row_id"]).difference(matched_counts.index)
    duplicate = matched_counts[matched_counts.ne(1)]
    if len(missing) or not duplicate.empty:
        raise ValueError("market rows require exactly one dated industry interval")
    return matched.loc[:, [column for column in market.columns if column != "_market_row_id"] + ["industry_code"]]


def _d42_exit(path: pd.DataFrame, entry_price: float) -> tuple[pd.Series, str]:
    if len(path) < 41:
        return path.iloc[-1], "INCOMPLETE_D42_HORIZON"
    peak = entry_price
    hit_node = False
    for position in range(1, 41):
        row = path.iloc[position]
        peak = max(peak, float(row.high))
        hit_node = hit_node or float(row.high) / entry_price - 1.0 >= 0.30
        if not hit_node:
            continue
        close = float(row.close)
        ma3 = float(path.iloc[max(0, position - 2):position + 1]["close"].mean())
        ma5 = float(path.iloc[max(0, position - 4):position + 1]["close"].mean())
        momentum3 = close / float(path.iloc[position - 3].close) - 1.0 if position >= 3 else 0.0
        follow_2bd = close / float(path.iloc[position - 2].close) - 1.0 if position >= 2 else 0.0
        drawdown = close / peak - 1.0
        close_position = (close - float(row.low)) / (float(row.high) - float(row.low)) if float(row.high) > float(row.low) else 0.5
        breakdown = close < ma5 or follow_2bd < -0.08 or (momentum3 < -0.03 and drawdown < -0.08)
        reversal = float(row.close) / float(path.iloc[position - 1].close) - 1.0 < -0.06 and close_position < 0.35
        if float(row.high) / entry_price - 1.0 >= 0.50:
            return path.iloc[position + 1], "D42_CONTINUATION_TARGET"
        if breakdown or reversal:
            return path.iloc[position + 1], "D42_EXIT_WARNING"
    return path.iloc[40], "D42_TERMINAL"


def _require_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{label} rows missing columns: {missing}")
