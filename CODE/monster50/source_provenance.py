"""Fail-closed provenance validation for Monster50 source batches."""

from __future__ import annotations

from datetime import date
import re


REQUIRED_FIELDS = (
    "source_url",
    "source_sha256",
    "retrieved_at",
    "period_start",
    "period_end",
    "available_at_rule",
    "price_convention",
    "pit_status",
)
SHA256_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")


def validate_source_manifest(manifest: dict[str, object]) -> dict[str, object]:
    """Return certification only for a complete, explicitly PIT-certified source manifest."""
    missing = [field for field in REQUIRED_FIELDS if not manifest.get(field)]
    invalid = []
    source_hash = str(manifest.get("source_sha256", ""))
    if source_hash and not SHA256_PATTERN.fullmatch(source_hash):
        invalid.append("source_sha256")

    if not missing:
        invalid.extend(_invalid_period_fields(manifest))
    if manifest.get("pit_status") != "PIT_CERTIFIED":
        invalid.append("pit_status")

    blockers = sorted(set(missing + invalid))
    return {
        "status": "PIT_CERTIFIED" if not blockers else "BLOCKED",
        "missing_fields": sorted(missing),
        "invalid_fields": sorted(set(invalid)),
        "blocking_fields": blockers,
    }


def _invalid_period_fields(manifest: dict[str, object]) -> list[str]:
    try:
        start = date.fromisoformat(str(manifest["period_start"]))
        end = date.fromisoformat(str(manifest["period_end"]))
    except ValueError:
        return ["period_start", "period_end"]
    invalid = []
    if start > end or start < date(2017, 1, 1):
        invalid.append("period_start")
    if end > date(2025, 12, 31):
        invalid.append("period_end")
    return invalid
