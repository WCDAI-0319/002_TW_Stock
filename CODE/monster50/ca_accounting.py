"""Fail-closed corporate-action economic accounting for Monster50 paths."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

import pandas as pd


CA_SIMPLE_SUPPORTED = "CA_SIMPLE_SUPPORTED"
CA_COMPLEX_EVENT_FAIL_CLOSED = "CA_COMPLEX_EVENT_FAIL_CLOSED"
CA_SOURCE_MISSING_FAIL_CLOSED = "CA_SOURCE_MISSING_FAIL_CLOSED"
CA_SOURCE_CONFLICT_FAIL_CLOSED = "CA_SOURCE_CONFLICT_FAIL_CLOSED"
CA_NO_EVENT_PATH = "CA_NO_EVENT_PATH"
CA_ECONOMIC_PATH_VALID = "CA_ECONOMIC_PATH_VALID"

_PRICE_COLUMNS = ("open", "high", "low", "close")


def classify_event_terms(event: Mapping[str, object]) -> str:
    """Classify one official event without inferring absent economic terms."""
    if bool(event.get("source_conflict")):
        return CA_SOURCE_CONFLICT_FAIL_CLOSED
    if any(
        _positive(event.get(field))
        for field in ("cash_subscription_ratio", "subscription_price", "capital_reduction_ratio", "return_of_capital")
    ) or str(event.get("event_type", "")).upper() in {"SPLIT", "MERGER", "EXCHANGE", "CONVERSION"}:
        return CA_COMPLEX_EVENT_FAIL_CLOSED
    if not _has_number(event, "cash_dividend_per_share") or not _has_number(event, "free_share_ratio"):
        return CA_SOURCE_MISSING_FAIL_CLOSED
    return CA_SIMPLE_SUPPORTED


def strict_entitled_events(
    events: Iterable[Mapping[str, object]], entry_date: object, exit_date: object
) -> list[Mapping[str, object]]:
    """Return events under the frozen entry < event <= exit entitlement rule."""
    entry = _checked_date(entry_date)
    exit_ = _checked_date(exit_date)
    return [event for event in events if entry < _checked_date(event["event_date"]) <= exit_]


def account_economic_path(
    market_path: pd.DataFrame,
    entry_date: object,
    exit_date: object,
    events: Iterable[Mapping[str, object]],
) -> dict[str, object]:
    """Convert raw OHLC into shares-plus-cash economic OHLC for one position."""
    entry = _checked_date(entry_date)
    exit_ = _checked_date(exit_date)
    path = market_path.copy()
    if not {"date", *_PRICE_COLUMNS}.issubset(path.columns):
        raise ValueError("market path requires date and raw OHLC columns")
    path["date"] = pd.to_datetime(path["date"], errors="raise")
    for column in _PRICE_COLUMNS:
        path[column] = pd.to_numeric(path[column], errors="raise")
    path = path.loc[path["date"].between(entry, exit_, inclusive="both")].sort_values("date").reset_index(drop=True)
    if path.empty or path.iloc[0]["date"] != entry or path.iloc[-1]["date"] != exit_:
        raise ValueError("market path must include entry and exit dates")

    entitled = strict_entitled_events(events, entry, exit_)
    states = [classify_event_terms(event) for event in entitled]
    invalid = next((state for state in states if state != CA_SIMPLE_SUPPORTED), None)
    if invalid:
        return {"path_state": invalid, "economic_path": pd.DataFrame(), "realized_return": None, "mfe": None, "mae": None}

    events_by_date: dict[pd.Timestamp, list[Mapping[str, object]]] = {}
    for event in entitled:
        events_by_date.setdefault(_checked_date(event["event_date"]), []).append(event)
    shares, cash = 1.0, 0.0
    economic_rows = []
    for row in path.itertuples(index=False):
        for event in events_by_date.get(row.date, []):
            cash += shares * float(event["cash_dividend_per_share"])
            shares *= 1.0 + float(event["free_share_ratio"])
        economic_rows.append(
            {
                "date": row.date,
                "economic_open": shares * row.open + cash,
                "economic_high": shares * row.high + cash,
                "economic_low": shares * row.low + cash,
                "economic_close": shares * row.close + cash,
                "shares": shares,
                "cash": cash,
            }
        )
    economic_path = pd.DataFrame(economic_rows)
    entry_wealth = float(economic_path.iloc[0]["economic_open"])
    return {
        "path_state": CA_ECONOMIC_PATH_VALID if entitled else CA_NO_EVENT_PATH,
        "economic_path": economic_path,
        "realized_return": float(economic_path.iloc[-1]["economic_open"] / entry_wealth - 1.0),
        "mfe": float(economic_path["economic_high"].max() / entry_wealth - 1.0),
        "mae": float(economic_path["economic_low"].min() / entry_wealth - 1.0),
    }


def _checked_date(value: object) -> pd.Timestamp:
    date = pd.Timestamp(value)
    if not 2017 <= date.year <= 2025:
        raise ValueError("corporate-action accounting accepts only 2017-2025 dates")
    return date


def _has_number(event: Mapping[str, object], field: str) -> bool:
    value = event.get(field)
    try:
        return value is not None and not math.isnan(float(value))
    except (TypeError, ValueError):
        return False


def _positive(value: object) -> bool:
    try:
        return float(value) > 0
    except (TypeError, ValueError):
        return False
