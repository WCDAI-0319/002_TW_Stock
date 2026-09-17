from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


MANIFEST_PATH = Path("DATA/FOUNDATION_REFERENCE_MANIFEST.csv")
COMPATIBILITY_MANIFEST_PATH = Path("DATA/FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv")
REQUIRED_COLUMNS = {
    "generation",
    "id",
    "role",
    "path",
    "containment",
    "required",
    "hash_policy",
    "expected_git_blob_sha",
    "required_marker",
    "forbidden_marker",
    "reference_hash",
    "status",
}
ACTIVE_TEXT_ROLES = {"ACTIVE_AUTHORITY", "ACTIVE_REFERENCE"}
LOCAL_PATH = re.compile(r"(?i)(?:[A-Z]:\\|/(?:Users|home)/)")
SHA1 = re.compile(r"^[0-9a-f]{40}$", re.IGNORECASE)
COMPATIBILITY_REQUIRED_COLUMNS = {
    "generation",
    "current_owner_id",
    "current_owner_path",
    "owner_generation",
    "data_generation",
    "source_generation",
    "pit_status",
    "bound_reference_ids",
    "compatibility_mode",
    "promotion_status",
    "compatibility_declaration",
}
COMPATIBILITY_MODES = {"EXPLICIT_RESEARCH_REUSE", "EXPLICIT_BLOCKED_REUSE", "EXPLICIT_CURRENT_GENERATION"}
PROMOTION_STATUSES = {"CURRENT", "FROZEN"}


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("utf-8") + data).hexdigest()


def tracked_blob_sha(repo: Path, relative_path: str, data: bytes) -> str:
    if not (repo / ".git").exists():
        return git_blob_sha(data)
    result = subprocess.run(
        ["git", "rev-parse", f"HEAD:{relative_path}"],
        cwd=repo,
        text=True,
        capture_output=True,
        check=False,
    )
    candidate = result.stdout.strip()
    return candidate.lower() if result.returncode == 0 and SHA1.fullmatch(candidate) else git_blob_sha(data)


def issue(code: str, row_id: str, path: str, detail: str) -> dict[str, str]:
    return {"code": code, "id": row_id, "path": path, "detail": detail}


def split_markers(value: str) -> list[str]:
    return [marker.strip() for marker in (value or "").split("||") if marker.strip()]


def is_true(value: str) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes"}


def split_ids(value: str) -> list[str]:
    return [item.strip() for item in (value or "").split("|") if item.strip()]


def audit_compatibility(repo: Path, rows: list[dict[str, str]], problems: list[dict[str, str]]) -> None:
    """Validate explicit current-owner/data/source/PIT compatibility bindings when registered."""
    registered = any(row["id"].strip() == "FOUNDATION_COMPATIBILITY_PROMOTION" for row in rows)
    manifest = repo / COMPATIBILITY_MANIFEST_PATH
    if not registered and not manifest.exists():
        return
    if not registered:
        problems.append(issue("COMPATIBILITY_MANIFEST_UNREGISTERED", "FOUNDATION", str(COMPATIBILITY_MANIFEST_PATH), "manifest must be registered in foundation index"))
        return
    if not manifest.is_file():
        problems.append(issue("COMPATIBILITY_MANIFEST_MISSING", "FOUNDATION", str(COMPATIBILITY_MANIFEST_PATH), "registered compatibility manifest is absent"))
        return
    try:
        with manifest.open("r", newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            missing = sorted(COMPATIBILITY_REQUIRED_COLUMNS - set(reader.fieldnames or []))
            if missing:
                problems.append(issue("COMPATIBILITY_SCHEMA_MISSING", "FOUNDATION", str(COMPATIBILITY_MANIFEST_PATH), ",".join(missing)))
                return
            compatibility_rows = list(reader)
    except OSError as error:
        problems.append(issue("COMPATIBILITY_MANIFEST_READ_ERROR", "FOUNDATION", str(COMPATIBILITY_MANIFEST_PATH), str(error)))
        return

    foundation_by_id = {row["id"].strip(): row for row in rows if row["id"].strip()}
    owner_ids = [row["current_owner_id"].strip() for row in compatibility_rows]
    for duplicate in sorted({item for item in owner_ids if item and owner_ids.count(item) > 1}):
        problems.append(issue("COMPATIBILITY_DUPLICATE_OWNER", duplicate, str(COMPATIBILITY_MANIFEST_PATH), "each current owner must have one binding"))
    generations = {row["generation"].strip() for row in compatibility_rows if row["generation"].strip()}
    if len(generations) != 1:
        problems.append(issue("COMPATIBILITY_GENERATION_SPLIT", "FOUNDATION", str(COMPATIBILITY_MANIFEST_PATH), repr(sorted(generations))))

    for row in compatibility_rows:
        owner_id = row["current_owner_id"].strip() or "<blank>"
        owner = foundation_by_id.get(owner_id)
        if owner is None or owner["role"].strip() != "ACTIVE_AUTHORITY":
            problems.append(issue("COMPATIBILITY_OWNER_INVALID", owner_id, row["current_owner_path"].strip(), "must name an ACTIVE_AUTHORITY foundation id"))
            continue
        if row["current_owner_path"].strip() != owner["path"].strip():
            problems.append(issue("COMPATIBILITY_OWNER_PATH_STALE", owner_id, row["current_owner_path"].strip(), owner["path"].strip()))
        for column in ("owner_generation", "data_generation", "source_generation", "pit_status", "compatibility_declaration"):
            if not row[column].strip():
                problems.append(issue("COMPATIBILITY_FIELD_MISSING", owner_id, str(COMPATIBILITY_MANIFEST_PATH), column))
        if row["compatibility_mode"].strip() not in COMPATIBILITY_MODES:
            problems.append(issue("COMPATIBILITY_MODE_INVALID", owner_id, str(COMPATIBILITY_MANIFEST_PATH), row["compatibility_mode"].strip()))
        if row["promotion_status"].strip() not in PROMOTION_STATUSES:
            problems.append(issue("COMPATIBILITY_PROMOTION_INVALID", owner_id, str(COMPATIBILITY_MANIFEST_PATH), row["promotion_status"].strip()))
        bound_ids = split_ids(row["bound_reference_ids"])
        if not bound_ids:
            problems.append(issue("COMPATIBILITY_BINDINGS_MISSING", owner_id, str(COMPATIBILITY_MANIFEST_PATH), "at least one foundation reference is required"))
        for bound_id in bound_ids:
            if bound_id not in foundation_by_id:
                problems.append(issue("COMPATIBILITY_REFERENCE_UNKNOWN", owner_id, str(COMPATIBILITY_MANIFEST_PATH), bound_id))

    required_owners = {row["id"].strip() for row in rows if row["role"].strip() == "ACTIVE_AUTHORITY"}
    missing_owners = sorted(required_owners - set(owner_ids))
    for owner_id in missing_owners:
        problems.append(issue("COMPATIBILITY_OWNER_UNBOUND", owner_id, foundation_by_id[owner_id]["path"].strip(), "current authority lacks data/source/PIT binding"))


def audit(repo: Path) -> dict:
    repo = repo.resolve()
    manifest = repo / MANIFEST_PATH
    problems: list[dict[str, str]] = []
    if not manifest.is_file():
        problems.append(issue("MISSING_FOUNDATION_MANIFEST", "FOUNDATION", str(MANIFEST_PATH), "manifest is required"))
        return summary(None, 0, 0, 0, problems)

    try:
        with manifest.open("r", newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            actual_columns = set(reader.fieldnames or [])
            missing_columns = sorted(REQUIRED_COLUMNS - actual_columns)
            if missing_columns:
                problems.append(issue("MANIFEST_SCHEMA_MISSING", "FOUNDATION", str(MANIFEST_PATH), ",".join(missing_columns)))
                return summary(None, 0, 0, 0, problems)
            rows = list(reader)
    except OSError as error:
        problems.append(issue("MANIFEST_READ_ERROR", "FOUNDATION", str(MANIFEST_PATH), str(error)))
        return summary(None, 0, 0, 0, problems)

    generations = {row["generation"].strip() for row in rows if row["generation"].strip()}
    if len(generations) != 1 or len(generations) != len({row["generation"].strip() for row in rows}):
        problems.append(issue("GENERATION_SPLIT", "FOUNDATION", str(MANIFEST_PATH), repr(sorted(generations))))
    identifiers = [row["id"].strip() for row in rows]
    for duplicate in sorted({item for item in identifiers if item and identifiers.count(item) > 1}):
        problems.append(issue("DUPLICATE_ID", duplicate, str(MANIFEST_PATH), "ids must be unique"))

    checked_paths = 0
    external_count = 0
    for row in rows:
        row_id = row["id"].strip() or "<blank>"
        path = row["path"].strip()
        containment = row["containment"].strip()
        if containment == "EXTERNAL_HASHED_NOT_REPO_CONTAINED":
            external_count += 1
            if not path.startswith("external://"):
                problems.append(issue("EXTERNAL_PATH_NOT_EXPLICIT", row_id, path, "must use external:// identity"))
            if len(row["reference_hash"].strip()) < 32:
                problems.append(issue("EXTERNAL_HASH_MISSING", row_id, path, "immutable provenance hash is required"))
            if row["status"].strip() != "EXTERNAL_HASHED_NOT_REPO_CONTAINED":
                problems.append(issue("EXTERNAL_STATUS_INVALID", row_id, path, row["status"].strip()))
            continue

        if containment != "REPO_TRACKED":
            problems.append(issue("CONTAINMENT_INVALID", row_id, path, containment))
            continue
        if not path or Path(path).is_absolute() or LOCAL_PATH.search(path):
            problems.append(issue("MANIFEST_PATH_NOT_REPO_RELATIVE", row_id, path, "tracked path must be repository-relative"))
            continue
        target = repo / path
        if not target.is_file():
            if is_true(row["required"]):
                problems.append(issue("MISSING_REPO_PATH", row_id, path, "required tracked artifact is absent"))
            continue

        checked_paths += 1
        data = target.read_bytes()
        hash_policy = row["hash_policy"].strip()
        expected_hash = row["expected_git_blob_sha"].strip().lower()
        if hash_policy == "GIT_BLOB_SHA":
            if not SHA1.fullmatch(expected_hash):
                problems.append(issue("EXPECTED_HASH_INVALID", row_id, path, expected_hash))
            elif tracked_blob_sha(repo, path, data) != expected_hash:
                problems.append(issue("HASH_MISMATCH", row_id, path, "frozen Git blob differs"))
        elif hash_policy != "EXISTS":
            problems.append(issue("HASH_POLICY_INVALID", row_id, path, hash_policy))

        if row["role"].strip() in ACTIVE_TEXT_ROLES:
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                problems.append(issue("ACTIVE_TEXT_NOT_UTF8", row_id, path, "active authority/reference must be UTF-8"))
                continue
            if LOCAL_PATH.search(text):
                problems.append(issue("ABSOLUTE_LOCAL_PATH", row_id, path, "machine-local dependency is forbidden"))
            for marker in split_markers(row["required_marker"]):
                if marker not in text:
                    problems.append(issue("REQUIRED_MARKER_MISSING", row_id, path, marker))
            for marker in split_markers(row["forbidden_marker"]):
                if marker in text:
                    problems.append(issue("FORBIDDEN_MARKER", row_id, path, marker))

    audit_compatibility(repo, rows, problems)

    generation = next(iter(generations)) if len(generations) == 1 else None
    return summary(generation, len(rows), checked_paths, external_count, problems)


def summary(generation: str | None, rows: int, checked_paths: int, external_count: int, problems: list[dict[str, str]]) -> dict:
    return {
        "status": "PASS" if not problems else "NG",
        "generation": generation,
        "rows": rows,
        "checked_repo_paths": checked_paths,
        "external_dependencies": external_count,
        "issues": problems,
        "total_unresolved": len(problems),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed foundation integrity audit.")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--mode", choices=("check", "preflight", "terminal", "ci"), default="check")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    payload = audit(Path(args.repo))
    payload["mode"] = args.mode
    if args.json:
        print(json.dumps(payload, sort_keys=True))
    else:
        print(f"{payload['status']} generation={payload['generation']} unresolved={payload['total_unresolved']}")
        for item in payload["issues"]:
            print(f"{item['code']} {item['id']} {item['path']} {item['detail']}")
    return 0 if not payload["issues"] else 2


if __name__ == "__main__":
    sys.exit(main())
