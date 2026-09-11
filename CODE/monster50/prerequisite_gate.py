"""Fail-closed source gate for formal Monster50 scanner assembly."""

from __future__ import annotations

import json
from pathlib import Path


MANIFEST_PATH = (
    Path(__file__).resolve().parents[2]
    / "MODEL"
    / "Monster50"
    / "CURRENT_REBUILT_DEPENDENCY_MANIFEST.json"
)
CURRENT_GATE_CLASSIFICATIONS = {"CURRENT_REQUIRED"}


def load_current_dependency_manifest() -> dict[str, object]:
    """Load and validate the only source of current Monster50 gate requirements."""
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    requirements = manifest.get("dependencies", [])
    for requirement in requirements:
        if requirement.get("gate_required") and requirement.get("classification") not in CURRENT_GATE_CLASSIFICATIONS:
            raise ValueError("only current dependencies may become Monster50 gate requirements")
    return manifest


def evaluate_prerequisites(source_statuses: dict[str, str]) -> dict[str, object]:
    """Return formal-scanner eligibility without substituting missing source truth."""
    manifest = load_current_dependency_manifest()
    blocking_requirements = [
        requirement["id"]
        for requirement in manifest["dependencies"]
        if requirement["gate_required"]
        and source_statuses.get(requirement["id"])
        not in requirement["accepted_statuses"]
    ]

    status = "READY" if not blocking_requirements else "BLOCKED"
    return {
        "status": status,
        "formal_scanner": "ELIGIBLE" if status == "READY" else "BLOCKED",
        "blocking_requirements": blocking_requirements,
        "manifest_id": manifest["manifest_id"],
        "manifest_version": manifest["version"],
    }
