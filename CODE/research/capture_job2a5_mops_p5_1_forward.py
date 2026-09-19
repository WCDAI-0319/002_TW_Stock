"""Append-only first capture of the exact cross-market P5.1 MOPS source set.

This captures source availability only.  It does not parse values into a
decision input, update a DATA trust state, or inspect any 2026 strategy result.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


def source_specs(roc_year: int, month: int) -> list[dict[str, str]]:
    if not 1 <= month <= 12:
        raise ValueError("month must be in 1..12")
    return [
        {
            "market": market,
            "company_class": company_class,
            "url": f"https://mopsov.twse.com.tw/nas/t21/{market}/t21sc03_{roc_year}_{month}_{company_class}.html",
        }
        for market in ("sii", "otc")
        for company_class in ("0", "1")
    ]


def capture(roc_year: int, month: int, output_root: Path, timeout_seconds: int) -> Path:
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
    target = output_root / "SRC_TWG_P5_1_MOPS_CROSS_MARKET" / stamp
    target.mkdir(parents=True, exist_ok=False)
    rows: list[dict[str, object]] = []
    for spec in source_specs(roc_year, month):
        request = Request(spec["url"], headers={"User-Agent": "TW-Stock-JOB2A5-forward-PIT/1.0"})
        with urlopen(request, timeout=timeout_seconds) as response:
            payload = response.read()
            if response.status != 200 or not payload:
                raise ValueError(f"official MOPS response was not a usable 200 for {spec['url']}")
            filename = f"{roc_year}_{month}_{spec['market']}_{spec['company_class']}.html"
            (target / filename).write_bytes(payload)
            rows.append(
                {
                    **spec,
                    "filename": filename,
                    "http_status": response.status,
                    "content_type": response.headers.get_content_type(),
                    "last_modified": response.headers.get("Last-Modified"),
                    "payload_bytes": len(payload),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                }
            )
    metadata = {
        "source_id": "SRC_TWG_P5_1",
        "candidate_source_identity": "MOPS official cross-market archived monthly revenue tables",
        "reporting_month": f"{roc_year + 1911:04d}-{month:02d}",
        "retrieved_at": retrieved_at,
        "availability_rule": "M+1/10_AFTER_CLOSE_THEN_NEXT_TW_OPEN",
        "decision_use": "NOT_PERMITTED_PENDING_FORWARD_CHAIN_CERTIFICATION",
        "trust_state_changed": False,
        "no_2026_strategy_outcomes_used": True,
        "responses": rows,
    }
    (target / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture the exact P5.1 MOPS forward source set.")
    parser.add_argument("--roc-year", type=int, required=True)
    parser.add_argument("--month", type=int, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=int, default=20)
    args = parser.parse_args()
    print(capture(args.roc_year, args.month, args.output_root, args.timeout_seconds))


if __name__ == "__main__":
    main()
