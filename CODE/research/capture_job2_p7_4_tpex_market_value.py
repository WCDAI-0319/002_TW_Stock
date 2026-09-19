"""Append-only raw capture for the P7.4 official TPEx market-value panel.

This capture records a dated public panel only.  It does not classify sectors,
join TWSE, compute P7.4, promote trust, or certify PIT availability.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen


def source_url(trading_date: str) -> str:
    """Return the dated TPEx official market-value result route."""
    parsed = date.fromisoformat(trading_date)
    roc_date = f"{parsed.year - 1911:03d}/{parsed:%m}/{parsed:%d}"
    return (
        "https://www.tpex.org.tw/web/stock/aftertrading/daily_mktval/mkt_result.php?"
        f"l=en-us&o=htm&d={roc_date}"
    )


def capture(
    trading_date: str,
    output_root: Path,
    *,
    opener=urlopen,
    timeout_seconds: int = 20,
) -> Path:
    """Retain a populated dated panel without parsing market-value rows."""
    url = source_url(trading_date)
    request = Request(url, headers={"User-Agent": "TW-Stock-GOV79R-P7.4-source-probe/1.0"})
    observed_at = datetime.now(timezone.utc)
    retrieved_at = observed_at.isoformat(timespec="microseconds")
    expected_date = trading_date.replace("-", "/")
    with opener(request, timeout=timeout_seconds) as response:
        payload = response.read()
        document = payload.decode("utf-8-sig", errors="replace")
        date_match = re.search(r"Date:\s*([0-9]{4}/[0-9]{2}/[0-9]{2})", document)
        if response.status != 200 or not date_match or date_match.group(1) != expected_date or "<tr" not in document.lower():
            raise ValueError("official P7.4 TPEx market-value source did not return the expected dated table")
        stamp = observed_at.strftime("%Y%m%dT%H%M%S%f")
        parent = output_root / "SRC_TWG_P7_4_TPEX_MARKET_VALUE"
        for sequence in range(10_000):
            target = parent / f"{stamp}_{sequence:04d}"
            try:
                target.mkdir(parents=True, exist_ok=False)
                break
            except FileExistsError:
                continue
        else:
            raise RuntimeError("could not allocate an append-only P7.4 capture directory")
        (target / "payload.html").write_bytes(payload)
        metadata = {
            "source_id": "SRC_TWG_P7_4",
            "route_scope": "TPEX_ALL_MARKET_VALUE_PANEL_ONLY",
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
        (target / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    return target
