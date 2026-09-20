"""Deterministically materialize Job2 Crash D5 from retained TWSE HTML days.

This is a source transformation only.  It deliberately does not assign a
formal PIT state: the companion DATA gate owns that decision.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import pstdev
from typing import Any

from lxml import html


SOURCE_URL = "https://www.twse.com.tw/exchangeReport/MI_INDEX?date={date}&response=html&type=ALLBUT0999"
FEATURE_FIELDS = [
    "date", "available_at_rule", "source_pit_status", "raw_sha256",
    "tw50_open", "tw50_high", "tw50_low", "tw50_close", "tw50_ret_1d",
    "tw50_ret_2d", "tw50_ret_3d", "tw50_vol20", "tw50_close_location",
    "advancers", "decliners", "unchanged", "valid_pit_universe",
    "advancer_ratio", "decliner_ratio", "up_volume", "down_volume",
    "total_valid_volume", "up_volume_ratio", "down_volume_ratio",
    "warmup_or_spec_status",
]


def _text(node: Any) -> str:
    return " ".join(node.xpath(".//text()")) .strip()


def _rows(table: Any) -> list[list[str]]:
    return [[_text(cell) for cell in row.xpath("./th|./td")] for row in table.xpath(".//tr")]


def _number(value: str) -> float | None:
    value = value.replace(",", "").strip()
    if value in {"", "--", "-", "X"}:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _count(value: str) -> int | None:
    match = re.match(r"\s*([0-9,]+)", value)
    return int(match.group(1).replace(",", "")) if match else None


def _blank_if_none(value: float | int | None) -> str:
    return "" if value is None else str(value)


def parse_mi_index_html(payload: bytes, requested_date: str) -> dict[str, Any]:
    """Extract D5 raw inputs from one MI_INDEX `type=ALLBUT0999` HTML page."""
    document = html.fromstring(payload.decode("utf-8"))
    tables = [_rows(table) for table in document.xpath("//table")]

    security = next((rows for rows in tables if any("證券代號" in cell for row in rows for cell in row)), None)
    if not security:
        raise ValueError(f"{requested_date}: per-security market table is absent")
    tw50 = next((row for row in security if row and row[0] == "0050"), None)
    ohlc: list[float | None]
    tw50_status = "OK"
    if tw50 is None:
        ohlc = [None, None, None, None]
        tw50_status = "SOURCE_GAP_0050_UNAVAILABLE"
    elif len(tw50) < 11:
        raise ValueError(f"{requested_date}: 0050 row lacks required OHLC columns")
    else:
        ohlc = [_number(tw50[index]) for index in (5, 6, 7, 8)]
        if any(value is None for value in ohlc):
            tw50_status = "SOURCE_GAP_0050_UNAVAILABLE"

    breadth = next((rows for rows in tables if any(row and "上漲" in row[0] for row in rows)), None)
    if not breadth:
        raise ValueError(f"{requested_date}: stock advance/decline table is absent")
    counts: dict[str, int] = {}
    for row in breadth:
        if len(row) < 3:
            continue
        if "上漲" in row[0]:
            counts["advancers"] = _count(row[2])
        elif "下跌" in row[0]:
            counts["decliners"] = _count(row[2])
        elif "持平" in row[0]:
            counts["unchanged"] = _count(row[2])
    if any(counts.get(name) is None for name in ("advancers", "decliners", "unchanged")):
        raise ValueError(f"{requested_date}: stock advance/decline counts are incomplete")

    up_volume = down_volume = total_valid_volume = 0.0
    directional_rows = 0
    for row in security:
        if len(row) < 10 or not re.fullmatch(r"[0-9A-Z]{4,6}", row[0]):
            continue
        volume = _number(row[2])
        direction = row[9].strip()
        if volume is None or direction not in {"+", "-", "="}:
            continue
        total_valid_volume += volume
        directional_rows += 1
        if direction == "+":
            up_volume += volume
        elif direction == "-":
            down_volume += volume
    if not directional_rows or not total_valid_volume:
        raise ValueError(f"{requested_date}: no valid directional volume rows")

    return {
        "date": requested_date,
        "tw50_open": ohlc[0], "tw50_high": ohlc[1], "tw50_low": ohlc[2], "tw50_close": ohlc[3],
        "advancers": counts["advancers"], "decliners": counts["decliners"], "unchanged": counts["unchanged"],
        "up_volume": up_volume, "down_volume": down_volume, "total_valid_volume": total_valid_volume,
        "directional_security_rows": directional_rows, "tw50_status": tw50_status,
    }


def materialize(raw_dir: Path, output_dir: Path) -> dict[str, Any]:
    files = sorted(raw_dir.glob("mi_index_*.html"))
    if not files:
        raise ValueError(f"No MI_INDEX HTML files found in {raw_dir}")
    observations: list[dict[str, Any]] = []
    provenance: list[dict[str, str]] = []
    for path in files:
        match = re.fullmatch(r"mi_index_(\d{8})\.html", path.name)
        if not match:
            continue
        date = datetime.strptime(match.group(1), "%Y%m%d").date().isoformat()
        payload = path.read_bytes()
        try:
            observation = parse_mi_index_html(payload, date)
        except Exception as error:
            output_dir.mkdir(parents=True, exist_ok=True)
            (output_dir / "d5_parse_failure.json").write_text(
                json.dumps({"raw_path": path.as_posix(), "date": date, "error": str(error)}, indent=2) + "\n",
                encoding="utf-8",
            )
            raise
        digest = hashlib.sha256(payload).hexdigest()
        observation["raw_sha256"] = digest
        observations.append(observation)
        provenance.append({
            "date": date, "requested_date": match.group(1), "returned_date": date,
            "source_url": SOURCE_URL.format(date=match.group(1)), "raw_path": path.as_posix(),
            "raw_sha256": digest, "source_schema": "MI_INDEX_HTML_ALLBUT0999",
            "source_pit_status": "PIT_UNVERIFIED", "available_at_rule": "T_close_to_T_plus_1_execution",
        })
    observations.sort(key=lambda row: row["date"])
    for index, row in enumerate(observations):
        close = row["tw50_close"]
        row["tw50_ret_1d"] = close / observations[index - 1]["tw50_close"] - 1 if index >= 1 and close is not None and observations[index - 1]["tw50_close"] is not None else None
        row["tw50_ret_2d"] = close / observations[index - 2]["tw50_close"] - 1 if index >= 2 and close is not None and observations[index - 2]["tw50_close"] is not None else None
        row["tw50_ret_3d"] = close / observations[index - 3]["tw50_close"] - 1 if index >= 3 and close is not None and observations[index - 3]["tw50_close"] is not None else None
        daily_returns = [item["tw50_ret_1d"] for item in observations[max(0, index - 19):index + 1]]
        row["tw50_vol20"] = pstdev(daily_returns) if len(daily_returns) == 20 and all(value is not None for value in daily_returns) else None
        high, low = row["tw50_high"], row["tw50_low"]
        row["tw50_close_location"] = (close - low) / (high - low) if close is not None and high is not None and low is not None and high != low else None
        valid_universe = row["advancers"] + row["decliners"] + row["unchanged"]
        row["valid_pit_universe"] = valid_universe
        row["advancer_ratio"] = row["advancers"] / valid_universe
        row["decliner_ratio"] = row["decliners"] / valid_universe
        row["up_volume_ratio"] = row["up_volume"] / row["total_valid_volume"]
        row["down_volume_ratio"] = row["down_volume"] / row["total_valid_volume"]
        status: list[str] = []
        if row["tw50_vol20"] is None:
            status.append("MATHEMATICAL_WARMUP_VOL20")
        if high is not None and low is not None and high == low:
            status.append("SPEC_GAP_HIGH_EQUALS_LOW")
        if row["tw50_status"] != "OK":
            status.append(row["tw50_status"])
        row["warmup_or_spec_status"] = "OK" if not status else ";".join(status)
        row["available_at_rule"] = "T_close_to_T_plus_1_execution"
        row["source_pit_status"] = "PIT_UNVERIFIED"

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(output_dir / "d5_features_2017_2025.csv", observations, FEATURE_FIELDS)
    _write_csv(output_dir / "d5_source_provenance.csv", provenance, list(provenance[0]))
    status_counts = Counter(row["warmup_or_spec_status"] for row in observations)
    summary = {
        "source": "TWSE MI_INDEX dated HTML type=ALLBUT0999",
        "period": [observations[0]["date"], observations[-1]["date"]], "row_count": len(observations),
        "source_pit_status": "PIT_UNVERIFIED", "formal_use": "PROHIBITED_PENDING_D5_SOURCE_PIT_GATE",
        "formula_conventions": {"vol20": "population_std_of_last_20_available_1d_returns", "directional_volume": "only rows with numeric volume and +,-,= direction; denominator includes those rows"},
        "status_counts": dict(status_counts), "feature_sha256": _sha256(output_dir / "d5_features_2017_2025.csv"),
        "provenance_sha256": _sha256(output_dir / "d5_source_provenance.csv"),
    }
    (output_dir / "d5_materialization_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def _write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: _blank_if_none(row.get(field)) for field in fields})


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(materialize(args.raw_dir, args.output_dir), ensure_ascii=False, indent=2))
