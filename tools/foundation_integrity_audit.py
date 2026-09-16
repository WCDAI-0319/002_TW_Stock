from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

MANIFEST_REL = Path("DATA/FOUNDATION_REFERENCE_MANIFEST.csv")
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
MARKER_TEXT_ROLES = ACTIVE_TEXT_ROLES | {"ACTIVE_TOOL"}
WINDOWS_ABS = re.compile(r"(?i)(?:^|[\s=:(\[\"'])?[A-Z]:\\")
POSIX_USER_ABS = re.compile(r"(?:^|[\s=:(\[\"'])(?:/Users/|/home/[^/]+/)")
SHA1_RE = re.compile(r"^[0-9a-f]{40}$", re.I)


def _bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def _tracked_git_blob_sha(repo: Path, raw_path: str) -> str | None:
    if not (repo / ".git").exists():
        return None
    result = subprocess.run(
        ["git", "rev-parse", f"HEAD:{raw_path}"],
        cwd=repo,
        text=True,
        capture_output=True,
        check=False,
    )
    candidate = result.stdout.strip()
    return candidate.lower() if result.returncode == 0 and SHA1_RE.fullmatch(candidate) else None


def _split_markers(value: str) -> list[str]:
    return [item.strip() for item in (value or "").split("||") if item.strip()]


def _issue(code: str, row_id: str, path: str, detail: str) -> dict[str, str]:
    return {"code": code, "id": row_id, "path": path, "detail": detail}


def audit_repository(repo: Path) -> dict:
    repo = repo.resolve()
    manifest = repo / MANIFEST_REL
    issues: list[dict[str, str]] = []
    rows: list[dict[str, str]] = []

    if not manifest.is_file():
        issues.append(_issue("MISSING_FOUNDATION_MANIFEST", "FOUNDATION", str(MANIFEST_REL), "canonical foundation manifest is absent"))
        return {
            "status": "NG",
            "generation": None,
            "rows": 0,
            "checked_repo_paths": 0,
            "external_dependencies": 0,
            "issues": issues,
            "total_unresolved": len(issues),
        }

    try:
        with manifest.open(newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            actual = set(reader.fieldnames or [])
            missing = REQUIRED_COLUMNS - actual
            if missing:
                issues.append(_issue("MANIFEST_SCHEMA_MISSING", "FOUNDATION", str(MANIFEST_REL), ",".join(sorted(missing))))
                return {
                    "status": "NG",
                    "generation": None,
                    "rows": 0,
                    "checked_repo_paths": 0,
                    "external_dependencies": 0,
                    "issues": issues,
                    "total_unresolved": len(issues),
                }
            rows = list(reader)
    except Exception as exc:
        issues.append(_issue("MANIFEST_READ_ERROR", "FOUNDATION", str(MANIFEST_REL), str(exc)))
        return {
            "status": "NG",
            "generation": None,
            "rows": 0,
            "checked_repo_paths": 0,
            "external_dependencies": 0,
            "issues": issues,
            "total_unresolved": len(issues),
        }

    ids = [row.get("id", "").strip() for row in rows]
    duplicate_ids = sorted({item for item in ids if item and ids.count(item) > 1})
    for item in duplicate_ids:
        issues.append(_issue("DUPLICATE_ID", item, str(MANIFEST_REL), "foundation ids must be unique"))

    generations = {row.get("generation", "").strip() for row in rows if row.get("generation", "").strip()}
    if len(generations) != 1 or any(not row.get("generation", "").strip() for row in rows):
        issues.append(_issue("GENERATION_SPLIT", "FOUNDATION", str(MANIFEST_REL), f"found generations={sorted(generations)}"))
    generation = next(iter(generations)) if len(generations) == 1 else None

    checked_repo_paths = 0
    external_dependencies = 0

    for row in rows:
        row_id = row.get("id", "").strip() or "<blank>"
        role = row.get("role", "").strip()
        raw_path = row.get("path", "").strip()
        containment = row.get("containment", "").strip()
        required = _bool(row.get("required", ""))
        hash_policy = row.get("hash_policy", "").strip()
        expected = row.get("expected_git_blob_sha", "").strip().lower()
        status = row.get("status", "").strip()

        if containment == "EXTERNAL_HASHED_NOT_REPO_CONTAINED":
            external_dependencies += 1
            if not raw_path.startswith("external://"):
                issues.append(_issue("EXTERNAL_PATH_NOT_EXPLICIT", row_id, raw_path, "external dependency path must start external://"))
            if len(row.get("reference_hash", "").strip()) < 32:
                issues.append(_issue("EXTERNAL_HASH_MISSING", row_id, raw_path, "external dependency requires retained immutable hash/provenance"))
            if status != "EXTERNAL_HASHED_NOT_REPO_CONTAINED":
                issues.append(_issue("EXTERNAL_STATUS_INVALID", row_id, raw_path, status))
            continue

        if containment != "REPO_TRACKED":
            issues.append(_issue("CONTAINMENT_INVALID", row_id, raw_path, containment))
            continue

        if not raw_path or raw_path.startswith("/") or WINDOWS_ABS.search(raw_path):
            issues.append(_issue("MANIFEST_PATH_NOT_REPO_RELATIVE", row_id, raw_path, "tracked foundation paths must be repository-relative"))
            continue

        target = repo / raw_path
        if not target.exists():
            if required:
                issues.append(_issue("MISSING_REPO_PATH", row_id, raw_path, "required tracked artifact is absent"))
            continue
        if not target.is_file():
            issues.append(_issue("FOUNDATION_PATH_NOT_FILE", row_id, raw_path, "foundation pointers must resolve to files"))
            continue

        checked_repo_paths += 1
        data = target.read_bytes()
        if hash_policy == "GIT_BLOB_SHA":
            if not SHA1_RE.fullmatch(expected):
                issues.append(_issue("EXPECTED_HASH_INVALID", row_id, raw_path, expected))
            else:
                actual_hash = _tracked_git_blob_sha(repo, raw_path) or _git_blob_sha(data)
                if actual_hash.lower() != expected:
                    issues.append(_issue("HASH_MISMATCH", row_id, raw_path, f"expected={expected} actual={actual_hash}"))
        elif hash_policy != "EXISTS":
            issues.append(_issue("HASH_POLICY_INVALID", row_id, raw_path, hash_policy))

        if role in MARKER_TEXT_ROLES:
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                issues.append(_issue("ACTIVE_TEXT_NOT_UTF8", row_id, raw_path, "active authority/reference/tool must be UTF-8 text"))
                continue
            if role in ACTIVE_TEXT_ROLES and (WINDOWS_ABS.search(text) or POSIX_USER_ABS.search(text)):
                issues.append(_issue("ABSOLUTE_LOCAL_PATH", row_id, raw_path, "active authority/reference contains a machine-local absolute path"))
            for marker in _split_markers(row.get("required_marker", "")):
                if marker not in text:
                    issues.append(_issue("REQUIRED_MARKER_MISSING", row_id, raw_path, marker))
            for marker in _split_markers(row.get("forbidden_marker", "")):
                if marker in text:
                    issues.append(_issue("FORBIDDEN_MARKER", row_id, raw_path, marker))

    return {
        "status": "PASS" if not issues else "NG",
        "generation": generation,
        "rows": len(rows),
        "checked_repo_paths": checked_repo_paths,
        "external_dependencies": external_dependencies,
        "issues": issues,
        "total_unresolved": len(issues),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fail-closed audit for current model/reference-data foundation pointers.")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--mode", default="check", choices=["check", "preflight", "terminal", "ci"])
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    payload = audit_repository(Path(args.repo))
    payload["mode"] = args.mode
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    else:
        print(f"{payload['status']} generation={payload['generation']} unresolved={payload['total_unresolved']}")
        for issue in payload["issues"]:
            print(f"{issue['code']} {issue['id']} {issue['path']} {issue['detail']}")
    return 0 if payload["total_unresolved"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
