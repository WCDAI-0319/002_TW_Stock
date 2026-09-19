"""Append-only capture of one P7.7 official TWSE historical price month.

The source observation cannot establish listing dates, delistings, TPEx
coverage, or the first-20-trading-day rule.  It is deliberately retained only
as source-path evidence.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


def source_url(trading_date: str, stock_no: str) -> str:
    """Return the official TWSE monthly historical-price route for one code."""
    parsed = date.fromisoformat(trading_date)
    code = str(stock_no).strip()
    if not code:
        raise ValueError("stock_no must be non-empty")
    return (
        "https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&"
        f"date={parsed:%Y%m}01&stockNo={code}"
    )


def capture(
    trading_date: str,
    stock_no: str,
    output_root: Path,
    *,
    opener=urlopen,
    timeout_seconds: int = 20,
) -> Path:
    """Retain one populated source response without normalizing price rows."""
    url = source_url(trading_date, stock_no)
    request = Request(url, headers={"User-Agent": "TW-Stock-GOV79R-P7.7-source-probe/1.0"})
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with opener(request, timeout=timeout_seconds) as response:
        payload = response.read()
        document = json.loads(payload.decode("utf-8-sig"))
        if response.status != 200 or document.get("stat") != "OK" or not document.get("data"):
            raise ValueError("official P7.7 TWSE price source did not return a populated monthly panel")
        stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
        target = output_root / "SRC_TWG_P7_7_TWSE_PRICE" / stamp
        target.mkdir(parents=True, exist_ok=False)
        (target / "payload.json").write_bytes(payload)
        metadata = {
            "source_id": "SRC_TWG_P7_7",
            "route_scope": "TWSE_SINGLE_SECURITY_MONTH_ONLY",
            "source_url": url,
            "trading_date_probe": trading_date,
            "stock_no": str(stock_no),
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
        (target / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return target
