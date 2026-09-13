"""Bounded, model-free contracts for the JOB56 G5 information foundation."""
from __future__ import annotations

import hashlib
import json
from collections import Counter

ACCESS_CLASSES = {"PUBLIC_FREE", "FREE_APPLICATION", "USER_SUPPLIED_FREE"}
NEW_DISCOVERY_LIMIT = 24
NEW_DISCOVERY_PER_FAMILY_LIMIT = 4
MIN_RETAINED_FEATURES = 8
MIN_RETAINED_FAMILIES = 4
MAX_FAMILY_SHARE = 0.50


def validate_candidate_row(row: dict) -> None:
    required = {"candidate_id", "origin", "family", "access_class", "uses_2026"}
    missing = required - set(row)
    if missing:
        raise ValueError(f"candidate row missing fields: {sorted(missing)}")
    if row["access_class"] == "PAID_COMMERCIAL":
        raise ValueError("paid commercial data is ineligible")
    if row["access_class"] not in ACCESS_CLASSES:
        raise ValueError("candidate access class is not free-only")
    if row["uses_2026"]:
        raise ValueError("2026 is sealed")


def canonical_inventory_hash(rows: list[dict]) -> str:
    canonical = sorted(rows, key=lambda row: row["candidate_id"])
    return hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def freeze_inventory(rows: list[dict]) -> str:
    for row in rows:
        validate_candidate_row(row)
    ids = [row["candidate_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("candidate IDs must be unique")
    new_rows = [row for row in rows if row["origin"] == "NEW_DISCOVERY"]
    if len(new_rows) > NEW_DISCOVERY_LIMIT:
        raise ValueError("new discovery budget exceeded")
    counts = Counter(row["family"] for row in new_rows)
    if any(count > NEW_DISCOVERY_PER_FAMILY_LIMIT for count in counts.values()):
        raise ValueError("per-family new discovery budget exceeded")
    return canonical_inventory_hash(rows)


def deduplicate_semantics(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Keep the first pre-outcome source-quality sorted representative per meaning."""
    ordered = sorted(rows, key=lambda row: (row.get("source_tier", "Z"), row["candidate_id"]))
    seen: set[str] = set()
    kept, rejected = [], []
    for row in ordered:
        key = row.get("semantic_key")
        if key in seen:
            rejected.append({**row, "status": "REJECTED_REDUNDANT"})
        else:
            kept.append(row)
            seen.add(key)
    return kept, rejected


def readiness_summary(rows: list[dict]) -> dict:
    retained = [row for row in rows if row.get("pit_status") == "CERTIFIED" and row.get("replay_status") == "DETERMINISTIC" and row.get("screen_status") == "SCREEN_PASS" and not row.get("uses_2026", False)]
    families = Counter(row["family"] for row in retained)
    count = len(retained)
    max_share = max(families.values(), default=0) / count if count else 0.0
    ready = count >= MIN_RETAINED_FEATURES and len(families) >= MIN_RETAINED_FAMILIES and max_share <= MAX_FAMILY_SHARE
    return {"ready": ready, "retained_count": count, "family_count": len(families), "max_family_share": max_share, "retained_ids": [row["candidate_id"] for row in retained]}
