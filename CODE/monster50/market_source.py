"""Fail-closed materialization for dated official TWSE market snapshots."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any


TWSE_MARKET_DAY_URL = "https://www.twse.com.tw/exchangeReport/MI_INDEX"
PIT_STATUS = "PIT_AMBER"
PRICE_CONVENTION = "official_raw_prices_corporate_action_unreconciled"
REQUIRED_FIELDS = ("證券代號", "證券名稱", "成交股數", "開盤價", "最高價", "最低價", "收盤價")


def twse_market_day_url(trade_date: str) -> str:
    """Return the dated official all-listed-market route used for raw capture."""
    return f"{TWSE_MARKET_DAY_URL}?response=json&date={trade_date.replace('-', '')}&type=ALLBUT0999"


def materialize_twse_market_day_from_bytes(
    *,
    trade_date: str,
    payload_bytes: bytes,
    output_dir: Path,
    retrieved_at: str,
) -> dict[str, object]:
    """Persist exact HTTP bytes and normalize one official daily OHLCV table.

    Historical retrieval is intentionally marked amber: it does not establish the
    response vintage, corporate-action convention, or original availability.
    """
    payload = _decode_json(payload_bytes)
    fields, data = _find_ohlcv_table(payload)
    rows = [_normalize_row(trade_date, fields, row) for row in data]
    output_dir.mkdir(parents=True, exist_ok=True)
    source_url = twse_market_day_url(trade_date)
    prefix = f"TWSE_{trade_date}_"
    (output_dir / f"{prefix}ALLBUT0999.json").write_bytes(payload_bytes)
    _write_csv(output_dir / f"{prefix}market.csv", rows)
    manifest = {
        "source_url": source_url,
        "source_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        "hash_basis": "raw_http_response_bytes",
        "retrieved_at": retrieved_at,
        "period_start": trade_date,
        "period_end": trade_date,
        "available_at_rule": "historical_endpoint_retrieval_does_not_prove_original_availability",
        "price_convention": PRICE_CONVENTION,
        "pit_status": PIT_STATUS,
        "row_count": len(rows),
    }
    (output_dir / f"{prefix}source_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=True, indent=2), encoding="utf-8"
    )
    return {"trade_date": trade_date, "row_count": len(rows), "pit_status": PIT_STATUS, "source_url": source_url}


def _decode_json(payload_bytes: bytes) -> dict[str, Any]:
    value = json.loads(payload_bytes.decode("utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("TWSE payload must be a JSON object")
    return value


def _find_ohlcv_table(payload: dict[str, Any]) -> tuple[list[str], list[list[Any]]]:
    for table in payload.get("tables", []):
        fields = list(table.get("fields", []))
        if set(REQUIRED_FIELDS).issubset(fields):
            return fields, list(table.get("data", []))
    raise ValueError("TWSE payload has no all-market OHLCV table")


def _normalize_row(trade_date: str, fields: list[str], row: list[Any]) -> dict[str, str]:
    values = {field: str(row[index]).strip() if index < len(row) else "" for index, field in enumerate(fields)}
    return {
        "date": trade_date,
        "code": values["證券代號"].zfill(4),
        "name": values["證券名稱"],
        "volume": _number(values["成交股數"]),
        "open": _number(values["開盤價"]),
        "high": _number(values["最高價"]),
        "low": _number(values["最低價"]),
        "close": _number(values["收盤價"]),
        "source_pit_status": PIT_STATUS,
    }


def _number(value: str) -> str:
    return value.replace(",", "").replace("--", "")


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fields = ["date", "code", "name", "volume", "open", "high", "low", "close", "source_pit_status"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
