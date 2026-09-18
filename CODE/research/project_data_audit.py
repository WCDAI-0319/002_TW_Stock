"""Validation and deterministic matrices for the project-wide data-trust gate."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


DEPENDENCY_FIELDS = [
    "dependency_id", "module", "component", "name", "role", "is_derived",
    "upstream_dependency_ids", "current_authority_path", "current_use_state",
    "forward_source_ids", "forward_status", "historical_status",
    "semantic_continuity_status", "operational_state", "notes", "consumer_scopes",
]
SOURCE_FIELDS = [
    "source_id", "provider", "product_or_endpoint", "access_class", "frequency",
    "required_fields", "units", "coverage", "publication_semantics", "revision_risk",
    "raw_snapshot_capable", "acquisition_timestamp_capable", "published_timestamp_capable",
    "available_at_rule", "schema_version_evidence", "missing_outage_rule",
    "automation_feasibility", "evidence_path", "forward_status", "exact_blocker",
]
FORWARD_STATUSES = {
    "FORWARD_PIT_CERTIFIABLE", "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
    "FORWARD_PIT_NOT_CAPABLE", "PAID_ONLY_OR_EXTERNAL_DEPENDENCY", "NOT_REQUIRED",
}
HISTORICAL_STATUSES = {
    "HISTORICAL_VERIFIED", "HISTORICAL_VERIFIED_RECONSTRUCTION", "HISTORICAL_FAIL", "NOT_APPLICABLE",
}


def load_dependency_manifest(path: Path | str) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_source_registry(path: Path | str) -> dict[str, dict[str, str]]:
    rows = _read_rows(path)
    result = {row["source_id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate source_id")
    return result


def classify_operational_state(forward_status: str, historical_status: str) -> str:
    if forward_status == "NOT_REQUIRED":
        return "NOT_REQUIRED"
    if forward_status == "FORWARD_PIT_CERTIFIABLE" and historical_status in {"HISTORICAL_VERIFIED", "HISTORICAL_VERIFIED_RECONSTRUCTION"}:
        return "CURRENT_RESEARCH_ELIGIBLE"
    if forward_status == "FORWARD_PIT_CERTIFIABLE" and historical_status == "HISTORICAL_FAIL":
        return "FORWARD_ONLY_SHADOW"
    return "BLOCKED"


def validate_dependency_manifest(rows: list[dict[str, str]], sources: dict[str, dict[str, str]]) -> None:
    identifiers = [row.get("dependency_id", "") for row in rows]
    if not all(identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("dependency_id must be unique and non-empty")
    known = set(identifiers)
    for row in rows:
        if row["forward_status"] not in FORWARD_STATUSES or row["historical_status"] not in HISTORICAL_STATUSES:
            raise ValueError(f"invalid status for {row['dependency_id']}")
        if row["current_use_state"] == "CURRENT" and not row["current_authority_path"].strip():
            raise ValueError(f"missing authority path for {row['dependency_id']}")
        upstream = _split(row["upstream_dependency_ids"])
        if row["is_derived"] == "YES" and not upstream:
            raise ValueError(f"derived dependency missing upstream IDs: {row['dependency_id']}")
        if set(upstream) - known:
            raise ValueError(f"unknown upstream dependency for {row['dependency_id']}")
        source_ids = _split(row["forward_source_ids"])
        if set(source_ids) - set(sources):
            raise ValueError(f"unknown source ID for {row['dependency_id']}")
        if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION" and row["forward_status"] != "FORWARD_PIT_CERTIFIABLE":
            raise ValueError("historical relaxation requires FORWARD_PIT_CERTIFIABLE")
        expected = classify_operational_state(row["forward_status"], row["historical_status"])
        if row["operational_state"] != expected:
            raise ValueError(f"inconsistent operational state for {row['dependency_id']}: expected {expected}")


def validate_g69(rows: list[dict[str, str]]) -> None:
    sensor_ids = [row["dependency_id"] for row in rows if row.get("module") == "TW_G" and row.get("component") == "G_SENSOR"]
    if len(sensor_ids) != 69 or len(set(sensor_ids)) != 69:
        raise ValueError("expected 69 unique G sensors")


def write_derived_matrices(rows: list[dict[str, str]], sources: dict[str, dict[str, str]], output_dir: Path | str) -> None:
    target = Path(output_dir); target.mkdir(parents=True, exist_ok=True)
    current = [row for row in rows if row["current_use_state"] == "CURRENT"]
    _write(target / "active_dependency_graph.csv", DEPENDENCY_FIELDS, current)
    _write(target / "g69_dependency_matrix.csv", DEPENDENCY_FIELDS, [row for row in current if row["module"] == "TW_G" and row["component"] == "G_SENSOR"])
    _write(target / "forward_pit_eligibility.csv", DEPENDENCY_FIELDS, current)
    _write(target / "g69_forward_pit_eligibility.csv", DEPENDENCY_FIELDS, [row for row in current if row["module"] == "TW_G" and row["component"] == "G_SENSOR"])
    _write(target / "free_only_blockers.csv", DEPENDENCY_FIELDS, [row for row in current if row["operational_state"] == "BLOCKED"])
    _write(target / "prospective_capture_plan.csv", SOURCE_FIELDS, [row for row in sources.values() if row["forward_status"] in {"FORWARD_PIT_CERTIFIABLE", "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE"}])
    reconstructed = [row for row in current if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION"]
    _write(target / "historical_reconstruction_eligibility.csv", DEPENDENCY_FIELDS, current)
    _write(target / "semantic_continuity.csv", DEPENDENCY_FIELDS, reconstructed)
    _write(target / "historical_censoring_and_gaps.csv", DEPENDENCY_FIELDS, [row for row in current if row["historical_status"] == "HISTORICAL_FAIL"])


def _read_rows(path: Path | str) -> list[dict[str, str]]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _split(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def _write(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader(); writer.writerows(sorted(rows, key=lambda row: row["dependency_id"] if "dependency_id" in row else row["source_id"]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dependencies", required=True)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--inventory-only", action="store_true")
    parser.add_argument("--forward-only", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    rows = load_dependency_manifest(args.dependencies); sources = load_source_registry(args.sources)
    validate_dependency_manifest(rows, sources); validate_g69(rows)
    write_derived_matrices(rows, sources, args.output_dir)


if __name__ == "__main__":
    main()
