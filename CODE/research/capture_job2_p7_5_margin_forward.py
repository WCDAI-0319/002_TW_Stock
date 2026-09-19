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


def capture(trading_date: str, output_root: Path, *, opener=urlopen, timeout_seconds: int = 20) -> Path:
    url = source_url(trading_date)
    request = Request(url, headers={"User-Agent": "TW-Stock-GOV79R-P7.5-forward-PIT/1.0"})
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with opener(request, timeout=timeout_seconds) as response:
        payload = response.read()
        if response.status != 200 or not payload:
            raise ValueError("official P7.5 source did not return a usable response")
        document = json.loads(payload.decode("utf-8"))
        if document.get("stat") != "OK" or not document.get("tables"):
            raise ValueError("official P7.5 response did not contain a populated historical table")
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture one official P7.5 TWSE margin source observation.")
    parser.add_argument("--trading-date", required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=int, default=20)
    args = parser.parse_args()
    print(capture(args.trading_date, args.output_root, timeout_seconds=args.timeout_seconds))


if __name__ == "__main__":
    main()
