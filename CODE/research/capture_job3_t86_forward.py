"""Append-only source observation capture for the official TWSE T86 route.

This module preserves only source provenance and a schema summary.  It does
not create a flow feature, ingest strategy values, or inspect any outcome.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


SOURCE_ID = "SRC_TWG_P3_8"
DECISION_USE = "SOURCE_OBSERVATION_ONLY_NO_STRATEGY_OUTCOMES"


def source_url(trading_date: str) -> str:
    """Return the dated official English T86 JSON route."""
    parsed = date.fromisoformat(trading_date)
    return (
        "https://www.twse.com.tw/rwd/en/fund/T86?"
        f"date={parsed:%Y%m%d}&selectType=ALL&response=json"
    )


def validate_document(document: object) -> tuple[list[object], int]:
    """Require a populated, rectangular source table before retaining it."""
    if not isinstance(document, dict) or document.get("stat") != "OK":
        raise ValueError("official T86 response did not report stat=OK")
    fields = document.get("fields")
    rows = document.get("data")
    if not isinstance(fields, list) or not fields or not isinstance(rows, list) or not rows:
        raise ValueError("official T86 response did not contain a populated fields/data table")
    width = len(fields)
    if not all(isinstance(row, list) and len(row) == width for row in rows):
        raise ValueError("official T86 response row width does not match fields")
    return fields, len(rows)


def _header_value(headers: object, name: str) -> str | None:
    getter = getattr(headers, "get", None)
    value = getter(name) if getter else None
    return str(value) if value is not None else None


def _schema_summary(document: dict[object, object], trading_date: str) -> dict[str, object]:
    fields, row_count = validate_document(document)
    return {
        "source_id": SOURCE_ID,
        "trading_date_probe": trading_date,
        "document_date": document.get("date"),
        "title": document.get("title"),
        "fields": fields,
        "groups": document.get("groups", []),
        "notes": document.get("notes", []),
        "field_count": len(fields),
        "row_count": row_count,
        "value_rows_retained_only_in_raw_payload": True,
    }


def replay_schema(raw_path: Path, trading_date: str) -> dict[str, object]:
    """Rebuild the value-free schema from a retained T86 payload."""
    document = json.loads(raw_path.read_text(encoding="utf-8-sig"))
    if not isinstance(document, dict):
        raise ValueError("official T86 payload is not a JSON object")
    return _schema_summary(document, trading_date)


def capture(
    trading_date: str,
    output_root: Path,
    *,
    opener=urlopen,
    timeout_seconds: int = 20,
) -> Path:
    """Retain one raw T86 response plus provenance and a value-free schema."""
    url = source_url(trading_date)
    request = Request(url, headers={"User-Agent": "TW-Stock-JOB3-T86-forward-PIT/1.0"})
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with opener(request, timeout=timeout_seconds) as response:
        payload = response.read()
        document = json.loads(payload.decode("utf-8-sig"))
        if response.status != 200:
            raise ValueError(f"official T86 response returned HTTP {response.status}")
        try:
            if not isinstance(document, dict):
                raise ValueError("official T86 payload is not a JSON object")
            schema = _schema_summary(document, trading_date)
            capture_state = "POPULATED_SCHEMA_VALID"
        except ValueError:
            schema = None
            capture_state = "NON_POPULATED_FAIL_CLOSED"
        stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
        target = output_root / SOURCE_ID / stamp
        target.mkdir(parents=True, exist_ok=False)
        (target / "payload.json").write_bytes(payload)
        metadata = {
            "source_id": SOURCE_ID,
            "source_url": url,
            "trading_date_probe": trading_date,
            "retrieved_at": retrieved_at,
            "http_status": response.status,
            "content_type": _header_value(response.headers, "Content-Type"),
            "http_date": _header_value(response.headers, "Date"),
            "last_modified": _header_value(response.headers, "Last-Modified"),
            "etag": _header_value(response.headers, "ETag"),
            "payload_bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "capture_state": capture_state,
            "publication_timing_status": "UNKNOWN_FAIL_CLOSED",
            "available_at_rule": "No decision-time use until a source-native publication/available-at rule is evidenced; current observation is source provenance only.",
            "decision_use": DECISION_USE,
            "trust_state_changed": False,
            "uses_2026_strategy_outcomes": False,
        }
        (target / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        if capture_state == "POPULATED_SCHEMA_VALID":
            (target / "schema.json").write_text(
                json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture one official T86 source observation.")
    parser.add_argument("--trading-date", required=True, help="YYYY-MM-DD official market date")
    parser.add_argument("--output-root", required=True, type=Path)
    args = parser.parse_args()
    print(capture(args.trading_date, args.output_root))


if __name__ == "__main__":
    main()
