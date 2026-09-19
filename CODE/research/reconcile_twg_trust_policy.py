"""Deterministically render the JOB2A3 TW-G trust reconciliation evidence.

This reports existing canonical evidence only.  It neither acquires data nor
constructs a G-state/release ledger.
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


COMPLETE = "COMPLETE"
RECONSTRUCTED = "HISTORICAL_VERIFIED_RECONSTRUCTION"
CERTIFIABLE = "FORWARD_PIT_CERTIFIABLE"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def sensor_rows(integrity_rows: list[dict[str, str]], dependency_rows: list[dict[str, str]]) -> list[dict[str, object]]:
    dependencies = {
        row["dependency_id"]: row
        for row in dependency_rows
        if row["module"] == "TW_G" and row["component"] == "G_SENSOR"
    }
    if len(integrity_rows) != 69 or len(dependencies) != 69:
        raise ValueError("expected exactly 69 TW-G integrity and dependency rows")

    output: list[dict[str, object]] = []
    for integrity in integrity_rows:
        sensor_id = integrity["sensor_id"]
        dependency = dependencies.get(f"G_SENSOR_{sensor_id.replace('.', '_')}")
        if dependency is None:
            raise ValueError(f"missing dependency for {sensor_id}")
        complete = integrity["source_pit_integrity"] == COMPLETE
        if complete and (dependency["forward_status"] != CERTIFIABLE or dependency["historical_status"] != RECONSTRUCTED):
            raise ValueError(f"unreconciled COMPLETE sensor: {sensor_id}")
        if not complete and dependency["historical_status"] != "HISTORICAL_FAIL":
            raise ValueError(f"non-COMPLETE sensor must remain historical fail: {sensor_id}")
        output.append({
            "sensor_id": sensor_id,
            "pool": integrity["pool"],
            "research_integrity": integrity["source_pit_integrity"],
            "lineage_kind": integrity["lineage_kind"],
            "forward_status": dependency["forward_status"],
            "historical_status": dependency["historical_status"],
            "semantic_continuity_status": dependency["semantic_continuity_status"],
            "formal_contributing_eligibility": "ELIGIBLE_RECONSTRUCTED" if complete else "NOT_ELIGIBLE",
            "valid_from": integrity["valid_from"],
            "valid_to": integrity["valid_to"],
            "source_ids": dependency["forward_source_ids"],
            "basis": (
                "Pre-JOB68 COMPLETE integrity, deterministic replay, valid interval, and decision-time contract; "
                "repeated capture is strengthening only."
                if complete else
                "Existing integrity remains incomplete/partial; no trust promotion by JOB2A3."
            ),
        })
    return sorted(output, key=lambda row: (str(row["pool"]), str(row["sensor_id"])))


def coverage_rows(coverage: list[dict[str, str]], sensors: list[dict[str, object]]) -> list[dict[str, object]]:
    eligible_by_pool = defaultdict(lambda: {"count": 0, "weight": 0.0})
    for row in sensors:
        if row["formal_contributing_eligibility"] == "ELIGIBLE_RECONSTRUCTED":
            eligible_by_pool[str(row["pool"])]["count"] += 1

    grouped: dict[tuple[str, str], list[float]] = defaultdict(list)
    for row in coverage:
        grouped[(row["year"], row["pool"])].append(float(row["valid_weight_coverage"]))

    output: list[dict[str, object]] = []
    for (year, pool), values in sorted(grouped.items()):
        eligible = eligible_by_pool[pool]
        output.append({
            "year": year,
            "pool": pool,
            "decision_dates": len(values),
            "formal_contributing_sensor_count": eligible["count"],
            "mean_formal_valid_weight_coverage": f"{sum(values) / len(values):.12g}",
            "min_formal_valid_weight_coverage": f"{min(values):.12g}",
            "max_formal_valid_weight_coverage": f"{max(values):.12g}",
            "coverage_40pct_row_count": sum(value >= 0.4 for value in values),
            "coverage_60pct_row_count": sum(value >= 0.6 for value in values),
            "note": "Coverage evidence only; not a row, interval, or global G-release predicate.",
        })
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--integrity", type=Path, required=True)
    parser.add_argument("--dependencies", type=Path, required=True)
    parser.add_argument("--coverage", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    sensors = sensor_rows(read_csv(args.integrity), read_csv(args.dependencies))
    write_csv(
        args.output_dir / "sensor_reconciled_status.csv",
        [
            "sensor_id", "pool", "research_integrity", "lineage_kind", "forward_status", "historical_status",
            "semantic_continuity_status", "formal_contributing_eligibility", "valid_from", "valid_to", "source_ids", "basis",
        ],
        sensors,
    )
    write_csv(
        args.output_dir / "pool_year_formal_coverage.csv",
        [
            "year", "pool", "decision_dates", "formal_contributing_sensor_count", "mean_formal_valid_weight_coverage",
            "min_formal_valid_weight_coverage", "max_formal_valid_weight_coverage", "coverage_40pct_row_count",
            "coverage_60pct_row_count", "note",
        ],
        coverage_rows(read_csv(args.coverage), sensors),
    )


if __name__ == "__main__":
    main()
