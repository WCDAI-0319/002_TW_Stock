"""Append-only source capture for the P7.5 official TWSE margin endpoint.

The capture records only an official source observation and its provenance.  It
does not construct P7.5, inspect strategy outcomes, update trust, or release G.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


def source_url(trading_date: str) -> str:
    parsed = date.fromisoformat(trading_date)
    return (
        "https://www.twse.com.tw/exchangeReport/MI_MARGN?response=json&date="
        f"{parsed:%Y%m%d}&selectType=ALL"
    )


def source_urls(trading_date: str) -> dict[str, str]:
    parsed = date.fromisoformat(trading_date)
    date_value = f"{parsed:%Y%m%d}"
    return {
        "MI_MARGN": source_url(trading_date),
        "MI_QFIIS": f"https://www.twse.com.tw/fund/MI_QFIIS?response=json&date={date_value}&selectType=ALLBUT0999",
        "MI_INDEX": f"https://www.twse.com.tw/exchangeReport/MI_INDEX?response=json&date={date_value}&type=ALL",
    }


def _validated_document(source_key: str, payload: bytes) -> None:
    document = json.loads(payload.decode("utf-8"))
    if source_key == "MI_QFIIS":
        valid = document.get("stat") == "OK" and document.get("data")
    else:
        valid = document.get("stat", "OK") == "OK" and document.get("tables")
    if not valid:
        raise ValueError(f"official P7.5 {source_key} response did not contain a populated table")


def capture(trading_date: str, output_root: Path, *, opener=urlopen, timeout_seconds: int = 20) -> Path:
    url = source_url(trading_date)
    request = Request(url, headers={"User-Agent": "TW-Stock-GOV79R-P7.5-forward-PIT/1.0"})
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with opener(request, timeout=timeout_seconds) as response:
        payload = response.read()
        if response.status != 200 or not payload:
            raise ValueError("official P7.5 source did not return a usable response")
        _validated_document("MI_MARGN", payload)
        stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
        target = output_root / "SRC_TWG_P7_5" / stamp
        target.mkdir(parents=True, exist_ok=False)
        (target / "payload.json").write_bytes(payload)
        metadata = {
            "source_id": "SRC_TWG_P7_5",
            "source_url": url,
            "trading_date": trading_date,
            "retrieved_at": retrieved_at,
            "http_status": response.status,
            "content_type": response.headers.get("Content-Type"),
            "last_modified": response.headers.get("Last-Modified"),
            "payload_bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "decision_use": "NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION",
            "trust_state_changed": False,
            "no_2026_strategy_outcomes_used": True,
        }
        (target / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def capture_same_scope_bundle(trading_date: str, output_root: Path, *, opener=urlopen, timeout_seconds: int = 20) -> Path:
    """Retain margin, issued-share, and market-index context for a dated probe.

    MI_INDEX is a market-index panel, not a per-security close panel.  The
    bundle is therefore source provenance only and cannot construct a
    market-cap denominator or a P7.5 value.
    """
    urls = source_urls(trading_date)
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
    target = output_root / "SRC_TWG_P7_5_SAME_SCOPE_BUNDLE" / stamp
    target.mkdir(parents=True, exist_ok=False)
    filenames = {"MI_MARGN": "margin.json", "MI_QFIIS": "issued_shares.json", "MI_INDEX": "market_index.json"}
    hashes: dict[str, str] = {}
    headers: dict[str, dict[str, str | int | None]] = {}
    for source_key, url in urls.items():
        request = Request(url, headers={"User-Agent": "TW-Stock-GOV79R-P7.5-forward-PIT/1.0"})
        with opener(request, timeout=timeout_seconds) as response:
            payload = response.read()
            if response.status != 200 or not payload:
                raise ValueError(f"official P7.5 {source_key} source did not return a usable response")
            _validated_document(source_key, payload)
            (target / filenames[source_key]).write_bytes(payload)
            hashes[source_key] = hashlib.sha256(payload).hexdigest()
            headers[source_key] = {
                "http_status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "last_modified": response.headers.get("Last-Modified"),
                "payload_bytes": len(payload),
            }
    metadata = {
        "source_id": "SRC_TWG_P7_5",
        "bundle": "TWSE_MARGIN_ISSUED_SHARES_MARKET_INDEX_CONTEXT_SAME_DATE",
        "trading_date": trading_date,
        "retrieved_at": retrieved_at,
        "source_urls": urls,
        "payloads": filenames,
        "sha256": hashes,
        "responses": headers,
        "decision_use": "NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION",
        "trust_state_changed": False,
        "no_2026_strategy_outcomes_used": True,
    }
    (target / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture one official P7.5 TWSE margin source observation.")
    parser.add_argument("--trading-date", required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=int, default=20)
    args = parser.parse_args()
    print(capture(args.trading_date, args.output_root, timeout_seconds=args.timeout_seconds))


if __name__ == "__main__":
    main()
