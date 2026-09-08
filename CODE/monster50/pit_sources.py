"""Fail-closed helpers for Monster50 dated industry-source capture."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


PIT_SEED_STATUS = "PIT_AMBER"
TWSE_BWIBBU_URL = "https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d"
TPEX_PE_URL = "https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate"


def twse_category_url(trade_date: str, select_type: str) -> str:
    """Return the dated official TWSE category query URL."""
    date_value = trade_date.replace("-", "")
    return f"{TWSE_BWIBBU_URL}?date={date_value}&selectType={select_type}&response=json"


def tpex_category_url(trade_date: str, category: str) -> str:
    """Return the dated official TPEx category query URL."""
    year, month, day = (int(value) for value in trade_date.split("-"))
    return f"{TPEX_PE_URL}?date={year - 1911:03d}/{month:02d}/{day:02d}&cate={category}"


def build_category_seed_snapshot(
    exchange: str,
    trade_date: str,
    all_payload: dict[str, Any],
    category_payloads: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Normalize a dated category seed and fail closed on reconciliation gaps."""
    all_codes = sorted({_code(row) for row in _rows(all_payload)})
    membership_codes: list[str] = []
    rows: list[dict[str, str]] = []

    for industry_code, payload in sorted(category_payloads.items()):
        industry_name = str(payload.get("industry_name", industry_code))
        for source_row in _rows(payload):
            code = _code(source_row)
            membership_codes.append(code)
            rows.append(
                {
                    "exchange": exchange,
                    "trade_date": trade_date,
                    "code": code,
                    "name": _name(source_row),
                    "industry_code": industry_code,
                    "industry_name": industry_name,
                    "valid_from": trade_date,
                    "valid_to": "",
                    "source_route": "official_dated_category_query",
                    "pit_status": PIT_SEED_STATUS,
                }
            )

    counts = Counter(membership_codes)
    category_codes = sorted(counts)
    duplicate_memberships = sorted(code for code, count in counts.items() if count > 1)
    missing_from_categories = sorted(set(all_codes) - set(category_codes))
    extra_in_categories = sorted(set(category_codes) - set(all_codes))
    status = (
        "PASS_RECONCILED"
        if not duplicate_memberships and not missing_from_categories and not extra_in_categories
        else "FAIL_RECONCILIATION"
    )

    return {
        "status": status,
        "exchange": exchange,
        "trade_date": trade_date,
        "pit_status": PIT_SEED_STATUS,
        "all_count": len(all_codes),
        "category_union_count": len(category_codes),
        "membership_row_count": len(rows),
        "missing_from_categories": missing_from_categories,
        "extra_in_categories": extra_in_categories,
        "duplicate_memberships": duplicate_memberships,
        "rows": sorted(rows, key=lambda row: (row["code"], row["industry_code"])),
    }


def materialize_seed_snapshot(
    exchange: str,
    trade_date: str,
    industry_types: dict[str, str],
    output_dir: Path,
    fetch_json,
    retrieved_at: str,
) -> dict[str, Any]:
    """Persist official payload evidence and its normalized reconciliation result."""
    if exchange not in {"TWSE", "TPEX"}:
        raise ValueError(f"unsupported exchange: {exchange}")

    output_dir.mkdir(parents=True, exist_ok=True)
    all_url = _category_url(exchange, trade_date, "ALL")
    all_payload = fetch_json(all_url)
    _write_json(output_dir / f"{exchange}_{trade_date}_ALL.json", all_payload)

    category_payloads: dict[str, dict[str, Any]] = {}
    source_payloads = [(all_url, all_payload)]
    for industry_code, industry_name in sorted(industry_types.items()):
        category_url = _category_url(exchange, trade_date, industry_code)
        payload = dict(fetch_json(category_url))
        payload["industry_name"] = industry_name
        category_payloads[industry_code] = payload
        source_payloads.append((category_url, payload))
        _write_json(output_dir / f"{exchange}_{trade_date}_{industry_code}.json", payload)

    report = build_category_seed_snapshot(
        exchange=exchange,
        trade_date=trade_date,
        all_payload=all_payload,
        category_payloads=category_payloads,
    )
    _write_rows_csv(output_dir / f"{exchange}_{trade_date}_industry_membership_seed.csv", report["rows"])
    _write_json(output_dir / f"{exchange}_{trade_date}_reconciliation_report.json", report)
    _write_json(
        output_dir / f"{exchange}_{trade_date}_source_manifest.json",
        {
            "exchange": exchange,
            "trade_date": trade_date,
            "retrieved_at": retrieved_at,
            "pit_status": PIT_SEED_STATUS,
            "payloads": [
                {
                    "source_url": url,
                    "sha256": _canonical_payload_sha256(payload),
                    "hash_basis": "canonicalized_json_payload",
                }
                for url, payload in source_payloads
            ],
        },
    )
    return report


def materialize_seed_snapshot_from_bytes(
    exchange: str,
    trade_date: str,
    industry_types: dict[str, str],
    output_dir: Path,
    fetch_bytes,
    retrieved_at: str,
) -> dict[str, Any]:
    """Persist exact HTTP response bytes alongside normalized reconciliation output."""
    if exchange not in {"TWSE", "TPEX"}:
        raise ValueError(f"unsupported exchange: {exchange}")

    output_dir.mkdir(parents=True, exist_ok=True)
    all_url = _category_url(exchange, trade_date, "ALL")
    all_bytes = fetch_bytes(all_url)
    all_payload = _decode_json_payload(all_bytes)
    _write_bytes(output_dir / f"{exchange}_{trade_date}_ALL.json", all_bytes)

    category_payloads: dict[str, dict[str, Any]] = {}
    source_payloads = [(all_url, all_bytes)]
    for industry_code, industry_name in sorted(industry_types.items()):
        category_url = _category_url(exchange, trade_date, industry_code)
        payload_bytes = fetch_bytes(category_url)
        payload = _decode_json_payload(payload_bytes)
        payload["industry_name"] = industry_name
        category_payloads[industry_code] = payload
        source_payloads.append((category_url, payload_bytes))
        _write_bytes(output_dir / f"{exchange}_{trade_date}_{industry_code}.json", payload_bytes)

    report = build_category_seed_snapshot(
        exchange=exchange,
        trade_date=trade_date,
        all_payload=all_payload,
        category_payloads=category_payloads,
    )
    _write_rows_csv(output_dir / f"{exchange}_{trade_date}_industry_membership_seed.csv", report["rows"])
    _write_json(output_dir / f"{exchange}_{trade_date}_reconciliation_report.json", report)
    _write_json(
        output_dir / f"{exchange}_{trade_date}_source_manifest.json",
        {
            "exchange": exchange,
            "trade_date": trade_date,
            "retrieved_at": retrieved_at,
            "pit_status": PIT_SEED_STATUS,
            "payloads": [
                {
                    "source_url": url,
                    "sha256": hashlib.sha256(payload_bytes).hexdigest(),
                    "hash_basis": "raw_http_response_bytes",
                }
                for url, payload_bytes in source_payloads
            ],
        },
    )
    return report


def _rows(payload: dict[str, Any]) -> list[list[Any]]:
    if "data" in payload:
        return list(payload["data"])
    tables = payload.get("tables", [])
    if tables:
        return list(tables[0].get("data", []))
    return []


def _code(row: list[Any]) -> str:
    return str(row[0]).strip()


def _name(row: list[Any]) -> str:
    return str(row[1]).strip()


def _category_url(exchange: str, trade_date: str, category: str) -> str:
    if exchange == "TWSE":
        return twse_category_url(trade_date, category)
    return tpex_category_url(trade_date, "" if category == "ALL" else category)


def _canonical_payload_sha256(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _decode_json_payload(payload_bytes: bytes) -> dict[str, Any]:
    return json.loads(payload_bytes.decode("utf-8-sig"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=True, indent=2), encoding="utf-8")


def _write_bytes(path: Path, payload_bytes: bytes) -> None:
    path.write_bytes(payload_bytes)


def _write_rows_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fieldnames = [
        "exchange",
        "trade_date",
        "code",
        "name",
        "industry_code",
        "industry_name",
        "valid_from",
        "valid_to",
        "source_route",
        "pit_status",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
