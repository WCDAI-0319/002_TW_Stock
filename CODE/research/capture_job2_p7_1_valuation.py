"""Append-only raw capture for the P7.1 official all-market valuation panels.

This module preserves dated source responses only.  It intentionally does not
calculate the market-cap-weighted P/E/PB input, promote historical trust, or
release the G gate.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


def source_urls(trading_date: str) -> dict[str, str]:
    """Return the dated official TWSE and TPEx all-market valuation URLs."""
    parsed = date.fromisoformat(trading_date)
    gregorian = f"{parsed:%Y%m%d}"
    roc = f"{parsed.year - 1911:03d}/{parsed:%m}/{parsed:%d}"
    return {
        "TWSE_BWIBBU": (
            "https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d?"
            f"date={gregorian}&selectType=ALL&response=json"
        ),
        "TPEX_PE": f"https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate?date={roc}&cate=",
    }


def _validate_document(source_key: str, payload: bytes) -> None:
    document = json.loads(payload.decode("utf-8-sig"))
    if source_key == "TWSE_BWIBBU":
        rows = document.get("data")
        valid = document.get("stat") == "OK" and rows
    else:
        rows = (document.get("tables") or [{}])[0].get("data")
        valid = str(document.get("stat", "")).lower() == "ok" and rows
    if not valid:
        raise ValueError(f"official P7.1 {source_key} response did not contain a populated panel")


def capture_same_date_bundle(
    trading_date: str,
    output_root: Path,
    *,
    opener=urlopen,
    timeout_seconds: int = 20,
) -> Path:
    """Retain two same-date official valuation panels as provenance evidence.

    A retained bundle is intentionally insufficient for a P7.1 reconstruction:
    universe, market-cap weighting, revisions, and decision-time availability
    remain unvalidated.
    """
    urls = source_urls(trading_date)
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
    target = output_root / "SRC_TWG_P7_1_SAME_DATE_BUNDLE" / stamp
    target.mkdir(parents=True, exist_ok=False)
    filenames = {"TWSE_BWIBBU": "twse_valuation.json", "TPEX_PE": "tpex_valuation.json"}
    hashes: dict[str, str] = {}
    responses: dict[str, dict[str, str | int | None]] = {}

    for source_key, url in urls.items():
        request = Request(url, headers={"User-Agent": "TW-Stock-GOV79R-P7.1-source-probe/1.0"})
        with opener(request, timeout=timeout_seconds) as response:
            payload = response.read()
            if response.status != 200 or not payload:
                raise ValueError(f"official P7.1 {source_key} source did not return a usable response")
            _validate_document(source_key, payload)
            (target / filenames[source_key]).write_bytes(payload)
            hashes[source_key] = hashlib.sha256(payload).hexdigest()
            responses[source_key] = {
                "http_status": response.status,
                "content_type": response.headers.get("Content-Type"),
                "last_modified": response.headers.get("Last-Modified"),
                "payload_bytes": len(payload),
            }

    metadata = {
        "source_id": "SRC_TWG_P7_1",
        "bundle": "TWSE_TPEX_ALL_MARKET_VALUATION_SAME_DATE",
        "trading_date": trading_date,
        "retrieved_at": retrieved_at,
        "source_urls": urls,
        "payloads": filenames,
        "sha256": hashes,
        "responses": responses,
        "decision_use": "NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION",
        "trust_state_changed": False,
        "no_2026_strategy_outcomes_used": True,
    }
    (target / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return target
