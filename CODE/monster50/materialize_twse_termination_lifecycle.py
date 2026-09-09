"""Capture the official TWSE terminated-listing ledger for the sealed Job 1 window."""

from __future__ import annotations

import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import pandas as pd


URL = "https://www.twse.com.tw/company/suspendListingCsvAndHtml?lang=zh&startYear=&type=csv"
REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT = REPO_ROOT / "DATA" / "derived" / "monster50_job1" / "twse_terminated_listing_lifecycle_2017_2025.csv"


def main() -> pd.DataFrame:
    raw = urlopen(URL, timeout=30).read()
    rows = list(csv.reader(io.StringIO(raw.decode("cp950"))))
    output = []
    for row in rows[2:]:
        if len(row) < 3 or not row[2].strip().isdigit():
            continue
        date = _roc_date(row[0])
        if pd.Timestamp("2017-01-01") <= date <= pd.Timestamp("2025-12-31"):
            output.append({
                "market": "TWSE",
                "code": row[2].strip().zfill(4),
                "termination_date": date.strftime("%Y-%m-%d"),
                "source_url": URL,
                "source_sha256": hashlib.sha256(raw).hexdigest(),
                "provenance": "TWSE_OFFICIAL_TERMINATED_LISTING_LEDGER",
            })
    result = pd.DataFrame(output).sort_values(["termination_date", "code"])
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT, index=False, encoding="utf-8")
    return result


def _roc_date(value: str) -> pd.Timestamp:
    digits = value.replace("民國", "").replace("年", "-").replace("月", "-").replace("日", "").strip().split("-")
    return pd.Timestamp(year=int(digits[0]) + 1911, month=int(digits[1]), day=int(digits[2]))


if __name__ == "__main__":
    print(main().to_csv(index=False))
