"""Fail-closed materialization for official TWSE ex-right reference-price events."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd


TWSE_EX_RIGHT_EVENTS_URL = "https://www.twse.com.tw/rwd/en/exRight/TWT49U"
PIT_STATUS = "PIT_PROXY_RESEARCH_ONLY"
REQUIRED_FIELDS = (
    "Date",
    "Security Code",
    "Closing Price before Ex-right/Ex-dividend",
    "Ex-right/Ex-dividend Reference Price",
)


def twse_ex_right_events_url(period_start: str, period_end: str) -> str:
    """Return the official range-bound reference-price event route."""
    start = period_start.replace("-", "")
    end = period_end.replace("-", "")
    return f"{TWSE_EX_RIGHT_EVENTS_URL}?response=json&startDate={start}&endDate={end}"


def materialize_twse_ex_right_events_from_bytes(
    *,
    period_start: str,
    period_end: str,
    payload_bytes: bytes,
    output_dir: Path,
    retrieved_at: str,
) -> dict[str, object]:
    """Persist raw events and normalize the fields needed for price quarantine.

    Retrieval from the historical endpoint cannot prove original publication
    vintage.  Events are therefore research-only and become usable only after
    their event-date close, so the caller cannot use a same-session event.
    """
    payload = _decode_reference_price_payload(payload_bytes)
    rows = _normalize_rows(payload)
    output_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"TWSE_{period_start[:4]}-{period_end[:4]}"
    (output_dir / f"{prefix}_TWT49U.json").write_bytes(payload_bytes)
    _write_csv(output_dir / f"{prefix}_ex_right_events.csv", rows)
    manifest = {
        "source_url": twse_ex_right_events_url(period_start, period_end),
        "source_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        "hash_basis": "raw_http_response_bytes",
        "retrieved_at": retrieved_at,
        "period_start": period_start,
        "period_end": period_end,
        "available_at_rule": "event_date_close_then_next_session",
        "price_convention": "official_ex_right_reference_events_for_raw_price_quarantine",
        "pit_status": PIT_STATUS,
        "row_count": len(rows),
    }
    (output_dir / f"{prefix}_source_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=True, indent=2), encoding="utf-8"
    )
    return {
        "period_start": period_start,
        "period_end": period_end,
        "row_count": len(rows),
        "pit_status": PIT_STATUS,
        "source_url": manifest["source_url"],
    }


def apply_post_event_quarantine(
    market_rows: pd.DataFrame,
    event_rows: pd.DataFrame,
    *,
    sessions: int = 60,
) -> pd.DataFrame:
    """Mark each action date and following sessions as unsafe raw-price inputs.

    The event table is only usable after the event-date close.  Signals whose
    technical windows could include an official ex-right/ex-dividend event are
    excluded rather than adjusted or inferred.
    """
    if sessions < 1:
        raise ValueError("quarantine sessions must be positive")
    required_market = {"date", "code"}
    required_events = {"event_date", "code"}
    if missing := sorted(required_market - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
    if missing := sorted(required_events - set(event_rows.columns)):
        raise ValueError(f"event rows missing columns: {missing}")

    result = market_rows.copy()
    result["date"] = pd.to_datetime(result["date"], errors="raise")
    result["code"] = result["code"].astype(str).str.zfill(4)
    result["ca_quarantine60"] = False
    events = event_rows[["event_date", "code"]].copy()
    events["event_date"] = pd.to_datetime(events["event_date"], errors="raise")
    events["code"] = events["code"].astype(str).str.zfill(4)

    event_dates_by_code = events.groupby("code")["event_date"].agg(set).to_dict()
    for code, index in result.groupby("code", sort=False).groups.items():
        positions = result.loc[list(index)].sort_values("date").index.tolist()
        dates = result.loc[positions, "date"].tolist()
        event_dates = event_dates_by_code.get(code, set())
        for position, date in enumerate(dates):
            if date not in event_dates:
                continue
            end = min(position + sessions, len(positions) - 1)
            result.loc[positions[position : end + 1], "ca_quarantine60"] = True
    result["ca_quarantine_clean"] = ~result["ca_quarantine60"]
    return result


def _decode_reference_price_payload(payload_bytes: bytes) -> dict[str, Any]:
    payload = json.loads(payload_bytes.decode("utf-8-sig"))
    if not isinstance(payload, dict) or payload.get("stat", "").upper() != "OK":
        raise ValueError("TWSE payload is not a successful reference-price table")
    fields = payload.get("fields")
    data = payload.get("data")
    if not isinstance(fields, list) or not isinstance(data, list) or not set(REQUIRED_FIELDS).issubset(fields):
        raise ValueError("TWSE payload is not a successful reference-price table")
    return payload


def _normalize_rows(payload: dict[str, Any]) -> list[dict[str, str]]:
    fields = [str(field) for field in payload["fields"]]
    rows: list[dict[str, str]] = []
    for source_row in payload["data"]:
        values = {field: str(source_row[index]).strip() if index < len(source_row) else "" for index, field in enumerate(fields)}
        rows.append(
            {
                "event_date": values["Date"].replace("/", "-"),
                "code": values["Security Code"].zfill(4),
                "pre_event_close": _number(values["Closing Price before Ex-right/Ex-dividend"]),
                "reference_price": _number(values["Ex-right/Ex-dividend Reference Price"]),
                "available_at_rule": "event_date_close_then_next_session",
                "source_pit_status": PIT_STATUS,
            }
        )
    return rows


def _number(value: str) -> str:
    return value.replace(",", "").replace("N/A", "")


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fields = [
        "event_date",
        "code",
        "pre_event_close",
        "reference_price",
        "available_at_rule",
        "source_pit_status",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
