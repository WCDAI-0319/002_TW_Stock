"""Immutable, free-source capture evidence for the project data-trust gate."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


PENDING = "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE"
CERTIFIABLE = "FORWARD_PIT_CERTIFIABLE"


def assess_capture_series(
    captures: list[dict[str, str]],
    *,
    deterministic_reconstruction: bool = False,
    repeated_capture_required: bool = False,
) -> str:
    """Assess capture evidence without imposing a project-wide repeat rule.

    A deterministic, provenance-complete prospective chain can certify from one
    retained observation.  Repetition remains a source-specific requirement
    when the caller has established that availability or revision behaviour
    cannot otherwise be defended.
    """
    valid = [
        item for item in captures
        if item.get("capture_id") and item.get("captured_at") and len(item.get("raw_sha256", "")) == 64
    ]
    if not valid:
        return PENDING
    if deterministic_reconstruction and not repeated_capture_required:
        return CERTIFIABLE
    distinct_times = {item["captured_at"] for item in valid}
    distinct_hashes = {item["raw_sha256"] for item in valid}
    return CERTIFIABLE if len(distinct_times) >= 2 and len(distinct_hashes) >= 2 else PENDING


def record_capture(
    capture_root: Path,
    source_id: str,
    raw_bytes: bytes,
    captured_at: str,
    source_url: str,
) -> dict[str, str]:
    """Persist a content-addressed raw snapshot and its provenance metadata."""
    raw_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    source_dir = capture_root / source_id
    source_dir.mkdir(parents=True, exist_ok=True)
    raw_name = f"{captured_at.replace(':', '').replace('-', '')}_{raw_sha256[:12]}.raw"
    raw_path = source_dir / raw_name
    if not raw_path.exists():
        raw_path.write_bytes(raw_bytes)
    metadata_path = raw_path.with_suffix(".json")
    metadata = {
        "source_id": source_id,
        "captured_at": captured_at,
        "source_url": source_url,
        "raw_sha256": raw_sha256,
        "raw_path": raw_path.name,
    }
    if not metadata_path.exists():
        metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "capture_id": f"{source_id}:{raw_sha256[:12]}",
        "captured_at": captured_at,
        "raw_sha256": raw_sha256,
        "raw_path": str(raw_path.relative_to(capture_root)),
        "metadata_path": str(metadata_path.relative_to(capture_root)),
    }
