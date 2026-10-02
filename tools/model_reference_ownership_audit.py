"""Keep current Module snapshots free of DATA-owned reference detail.

The migration is deterministic: each successor is the prior immutable snapshot
minus classified historical/reference fragments. Those fragments live in one
DATA manifest and are checked byte-for-byte against the prior snapshot.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import posixpath
import re
import subprocess
from pathlib import Path
from typing import Any


TASK_ID = "GOV-MODEL-REFERENCE-OWNERSHIP-SLIM-20260930"
MANIFEST = "DATA/derived/gov_model_reference_ownership_slim_20260930/reference_provenance_manifest.json"
LATEST = "MODEL/LATEST_MODEL.md"
ROWS = re.compile(r"^\|\s*([^|]+?)\s*\|\s*\x60(MODEL/modules/[^/]+/V[0-9]+/MODULE_VERSION\.json)\x60\s*\|", re.MULTILINE)
HEX = re.compile(r"(?i)^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
PATH = re.compile(r"^(?:MODEL|CODE|DATA|RESULTS|HISTORY|tools)/[^\s]+$")
LOCAL = re.compile(r"(?i)^(?:[a-z]:[\\/]|\\\\)")
URL = re.compile(r"(?i)^https?://")
FORBIDDEN_KEY = re.compile(
    r"(?i)(?:sha256|(?:^|_)hash(?:_|$)|fingerprint|git_blob|git_commit|"
    r"retriev|provider|^commit$|^timestamp$|^ancestry_index$|^reproduction_revision$)"
)
MOVE_KEYS = {
    "historical_provenance", "reconciliation_task", "reconciled_on",
    "source_implementation", "source_catalog", "observed_evidence_rows",
    "domain_review_record", "domain_inventory", "original_replay_fingerprint",
    "replay_engine_hash_resolution", "source_implementation_role",
    "historical_source_stage", "reproduction_contract",
}
DATA_AUTHORITY = [
    "DATA/DATA_CATALOG.md", "DATA/SOURCE_MANIFEST.md",
    "DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv",
    "DATA/PROJECT_DATA_TRUST_POLICY.md",
]
DROP = object()


def digest(data: bytes) -> str:
    # Git may materialize text with CRLF on Windows; the immutable JSON value is LF-normalized.
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def encoded(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def latest_rows(root: Path) -> list[tuple[str, str]]:
    text = (root / LATEST).read_text(encoding="utf-8")
    rows = [(module.strip(), path) for module, path in ROWS.findall(text)]
    if len(rows) != 10 or len({module for module, _ in rows}) != 10:
        raise ValueError("LATEST_COMPOSITION_INVALID")
    return rows


def sparse_paths(root: Path) -> list[str]:
    """Project tracked DATA pointers from existing snapshot/provenance owners.

    A missing working copy is expected in a sparse checkout. Git identity, not
    local file existence, determines whether a declared pointer can be loaded.
    Ordinary audits remain responsible for dangling or invalid declarations.
    """
    entries = {}
    for record in subprocess.check_output(["git", "ls-files", "-s", "-z"], cwd=root).split(b"\0"):
        if record:
            metadata, path = record.split(b"\t", 1)
            mode, blob, stage = metadata.decode("ascii").split()
            if stage != "0":
                raise ValueError("UNMERGED_TRACKED_REFERENCE:" + path.decode("utf-8"))
            entries[path.decode("utf-8")] = (mode, blob)
    tracked = set(entries)
    paths: set[str] = set()

    def collect(value: Any) -> None:
        if isinstance(value, dict):
            for child in value.values():
                collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)
        elif isinstance(value, str):
            path = value.split("#", 1)[0]
            if path.startswith("DATA/") and not path.startswith("DATA/Download/") and path in tracked:
                paths.add("/" + path)

    pending = [path for _, path in latest_rows(root)]
    seen: set[str] = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        if path not in tracked or not path.startswith("MODEL/modules/"):
            raise ValueError("UNTRACKED_SNAPSHOT_POINTER:" + path)
        seen.add(path)
        snapshot = json.loads((root / path).read_text(encoding="utf-8"))
        collect(snapshot)
        prior = snapshot.get("previous_version")
        if prior is not None:
            if not isinstance(prior, str):
                raise ValueError("INVALID_PREVIOUS_VERSION:" + path)
            pending.append(prior)
    if MANIFEST in tracked:
        collect(json.loads((root / MANIFEST).read_text(encoding="utf-8")))
    pending_references = list(paths)
    while pending_references:
        path = pending_references.pop()[1:]
        mode, blob = entries[path]
        if mode == "120000":
            target = subprocess.check_output(["git", "cat-file", "blob", blob], cwd=root).decode("utf-8")
            owner = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
            if owner not in tracked or not owner.startswith("DATA/") or owner.startswith("DATA/Download/"):
                raise ValueError("INVALID_CANONICAL_DATA_REFERENCE:" + path)
            if "/" + owner not in paths:
                paths.add("/" + owner)
                pending_references.append("/" + owner)
    return sorted(paths)


def prepare_sparse_recovery(root: Path) -> list[str]:
    """Load the selected Validation procedure's declared references, if sparse."""
    if not (root / ".git").exists():
        return []
    sparse = subprocess.run(["git", "config", "--bool", "core.sparseCheckout"],
                            cwd=root, capture_output=True, text=True)
    if sparse.returncode == 1 or sparse.stdout.strip() != "true":
        return []
    paths = sparse_paths(root)
    if paths:
        subprocess.run(["git", "sparse-checkout", "add", "--stdin"], cwd=root,
                       input="\n".join(paths) + "\n", text=True, check=True)
    return paths


def category(pointer: str, value: Any) -> str:
    if "historical_provenance" in pointer or "reconciled_on" in pointer or "authority" in pointer:
        return "HISTORICAL_POINTER"
    if "source_implementation" in pointer or "git_" in pointer:
        return "CODE_POINTER"
    if isinstance(value, str) and (LOCAL.match(value) or "DATA/Download" in value or "TEMPORARY" in value):
        return "INVALID_TRANSIENT"
    if pointer.endswith("/evidence") or pointer.endswith("/source_evidence"):
        return "RESULT_POINTER"
    return "DATA_OWNED"


def _path_exists(root: Path, value: str) -> bool:
    # Fragments are historical event keys; only the file before # must exist.
    return (root / value.split("#", 1)[0]).is_file()


def _slim(value: Any, root: Path, pointer: str, removed: list[dict[str, Any]]) -> Any:
    if isinstance(value, dict):
        result = {}
        for key, child in value.items():
            child_pointer = pointer + "/" + key.replace("~", "~0").replace("/", "~1")
            if key in MOVE_KEYS or (pointer == "/research_state/canonical_research_baseline_at_event" and key == "authority") or FORBIDDEN_KEY.search(key):
                removed.append({"pointer": child_pointer, "classification": category(child_pointer, child), "value": copy.deepcopy(child)})
                continue
            slimmed = _slim(child, root, child_pointer, removed)
            if slimmed is not DROP:
                result[key] = slimmed
        return result if result else DROP
    if isinstance(value, list):
        result = []
        for index, child in enumerate(value):
            child_pointer = pointer + "/" + str(index)
            slimmed = _slim(child, root, child_pointer, removed)
            if slimmed is not DROP:
                result.append(slimmed)
        return result
    if isinstance(value, str):
        invalid = LOCAL.match(value) or URL.match(value) or value.startswith(("DATA/Download/", "TEMPORARY/"))
        dangling = PATH.match(value) and not _path_exists(root, value)
        if invalid or dangling or HEX.fullmatch(value):
            removed.append({"pointer": pointer, "classification": category(pointer, value), "value": value})
            return DROP
    return value


def _candidate_pointers(candidate: dict[str, Any], root: Path) -> tuple[list[str], list[str]]:
    definition = candidate.get("definition")
    if not isinstance(definition, dict):
        return [], []
    catalog: list[str] = []
    implementations: list[str] = []
    source_catalog = definition.get("source_catalog")
    if isinstance(source_catalog, dict) and isinstance(source_catalog.get("path"), str):
        path = source_catalog["path"]
        if path.startswith("DATA/") and _path_exists(root, path):
            catalog.append(path)

    def find_code(value: Any) -> None:
        if isinstance(value, dict):
            path = value.get("path")
            if isinstance(path, str) and path.startswith("CODE/") and _path_exists(root, path):
                implementations.append(path)
            for child in value.values():
                find_code(child)
        elif isinstance(value, list):
            for child in value:
                find_code(child)

    find_code(definition.get("source_implementation", []))
    find_code(definition.get("sources", []))
    find_code(definition.get("definition_parameters", {}))
    return sorted(set(catalog)), sorted(set(implementations))


def slim_snapshot(root: Path, before: dict[str, Any], before_path: str) -> tuple[dict[str, Any], dict[str, Any]]:
    after = copy.deepcopy(before)
    module = before["module"]
    source_version = int(before["version"][1:])
    successor_path = before_path.replace("/V" + str(source_version) + "/", "/V" + str(source_version + 1) + "/")
    entry_rows = []
    for index, candidate in enumerate(before["candidates"]):
        cid = candidate["candidate_id"]
        removed: list[dict[str, Any]] = []
        slimmed = _slim(candidate, root, "/candidates/" + str(index), removed)
        if slimmed is DROP or not isinstance(slimmed, dict):
            raise ValueError("CANDIDATE_LOST:" + cid)
        catalog, implementations = _candidate_pointers(candidate, root)
        definition = slimmed.get("definition")
        if isinstance(definition, dict):
            if catalog:
                definition["source_catalog_pointer"] = catalog[0]
            if implementations:
                definition["implementation_pointers"] = implementations
        if removed:
            slimmed["provenance_ref"] = {"manifest": MANIFEST, "entry_key": module + "::" + cid}
        after["candidates"][index] = slimmed
        if removed:
            prior = candidate.get("historical_provenance", {})
            entry_rows.append({
                "entry_key": module + "::" + cid,
                "module": module,
                "candidate_id": cid,
                "source_event_id": candidate.get("source_candidate_id", cid),
                "historical_task": prior.get("task_id"),
                "historical_commit": prior.get("commit"),
                "historical_timestamp": prior.get("timestamp"),
                "historical_ancestry_index": prior.get("ancestry_index"),
                "source_catalog_pointers": catalog,
                "implementation_pointers": implementations,
                "canonical_data_authority": DATA_AUTHORITY,
                "removed": removed,
            })
    top_removed: list[dict[str, Any]] = []
    if "research_state" in before:
        after["research_state"] = _slim(before["research_state"], root, "/research_state", top_removed)
    top_removed.append({"pointer": "/validation", "classification": "HISTORICAL_POINTER", "value": before["validation"]})
    after["version"] = "V" + str(source_version + 1)
    after["previous_version"] = before_path
    after["validation"] = {
        "task_id": TASK_ID,
        "transaction_id": TASK_ID + "::REFERENCE_OWNERSHIP_SLIM",
        "event_ids": [],
        "status": "PASS",
        "reference_completeness": "PASS",
        "kind": "REFERENCE_OWNERSHIP_SLIM_ONLY",
        "representation_migration_only": True,
        "freeze_semantic_identity_unchanged": True,
        "research_replay_performed": False,
        "provenance_manifest": MANIFEST,
    }
    row = {
        "module": module,
        "before_snapshot": before_path,
        "before_sha256": digest((root / before_path).read_bytes()),
        "after_snapshot": successor_path,
        "snapshot_hash_mode": "UTF8_LF",
        "candidate_count": len(before["candidates"]),
        "candidate_ids": [c["candidate_id"] for c in before["candidates"]],
        "reference_dependencies": before["reference_dependencies"],
        "top_level_removed": top_removed,
        "candidate_entries": entry_rows,
        "after_sha256": digest(encoded(after)),
    }
    return after, row


def forbidden_fields(value: Any, pointer: str = "") -> list[str]:
    issues: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            path = pointer + "/" + key
            if key in MOVE_KEYS or FORBIDDEN_KEY.search(key) or (pointer.endswith("canonical_research_baseline_at_event") and key == "authority"):
                issues.append("FORBIDDEN_FIELD:" + path)
            issues.extend(forbidden_fields(child, path))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            issues.extend(forbidden_fields(child, pointer + "/" + str(i)))
    elif isinstance(value, str):
        if LOCAL.match(value) or URL.match(value) or value.startswith(("DATA/Download/", "TEMPORARY/")) or HEX.fullmatch(value):
            issues.append("FORBIDDEN_VALUE:" + pointer)
    return issues


def pointer_issues(root: Path, value: Any, pointer: str = "") -> list[str]:
    issues: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            issues.extend(pointer_issues(root, child, pointer + "/" + key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            issues.extend(pointer_issues(root, child, pointer + "/" + str(index)))
    elif isinstance(value, str) and PATH.fullmatch(value) and not _path_exists(root, value):
        issues.append("DANGLING_CURRENT_POINTER:" + pointer + ":" + value)
    return issues


def validate_successor(root: Path, before: dict[str, Any], after: dict[str, Any], after_path: str, manifest: dict[str, Any]) -> list[str]:
    issues = []
    prior = after.get("previous_version")
    if not isinstance(prior, str):
        return ["MISSING_PREVIOUS_VERSION:" + after_path]
    expected, row = slim_snapshot(root, before, prior)
    if expected != after:
        issues.append("REPRESENTATION_PARITY_MISMATCH:" + after_path)
    matches = [item for item in manifest.get("snapshots", []) if item.get("after_snapshot") == after_path]
    if len(matches) != 1 or matches[0] != row:
        issues.append("PROVENANCE_EXTRACTION_MISMATCH:" + after_path)
    if (root / after_path).is_file() and digest((root / after_path).read_bytes()) != row["after_sha256"]:
        issues.append("SUCCESSOR_BYTE_HASH_MISMATCH:" + after_path)
    issues.extend(forbidden_fields(after))
    issues.extend(pointer_issues(root, after))
    if after.get("freeze") != before.get("freeze") or after.get("lanes") != before.get("lanes"):
        issues.append("FREEZE_OR_LANE_DELTA:" + after_path)
    if after.get("reference_dependencies") != before.get("reference_dependencies"):
        issues.append("DEPENDENCY_DELTA:" + after_path)
    return issues


def audit(root: Path) -> list[str]:
    issues: list[str] = []
    rows = latest_rows(root)
    manifest_path = root / MANIFEST
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else None
    for module, rel in rows:
        path = root / rel
        if not path.is_file():
            issues.append("LATEST_SNAPSHOT_MISSING:" + rel)
            continue
        after = json.loads(path.read_text(encoding="utf-8"))
        issues.extend(forbidden_fields(after))
        issues.extend(pointer_issues(root, after))
        if after.get("validation", {}).get("kind") == "REFERENCE_OWNERSHIP_SLIM_ONLY":
            if manifest is None:
                issues.append("PROVENANCE_MANIFEST_MISSING:" + rel)
                continue
            prior = after.get("previous_version")
            if not isinstance(prior, str) or not (root / prior).is_file():
                issues.append("BEFORE_SNAPSHOT_MISSING:" + rel)
                continue
            before = json.loads((root / prior).read_text(encoding="utf-8"))
            issues.extend(validate_successor(root, before, after, rel, manifest))
    if manifest is not None:
        if manifest.get("task_id") != TASK_ID or manifest.get("canonical_data_authority") != DATA_AUTHORITY:
            issues.append("PROVENANCE_MANIFEST_IDENTITY_INVALID")
        declared_rows = manifest.get("snapshots", [])
        declared = {row["after_snapshot"] for row in declared_rows}
        if len(declared) != len(declared_rows):
            issues.append("DUPLICATE_PROVENANCE_SNAPSHOT")
        reached = set()
        for module, relative in rows:
            anchors = {row["after_snapshot"] for row in declared_rows if row["module"] == module}
            if not anchors:
                continue
            seen = set()
            while relative not in seen:
                seen.add(relative)
                target = root / relative
                if not target.is_file():
                    issues.append("ANCESTOR_SNAPSHOT_MISSING:" + relative)
                    break
                snapshot = json.loads(target.read_text(encoding="utf-8"))
                if snapshot.get("module") != module:
                    issues.append("ANCESTOR_MODULE_MISMATCH:" + relative)
                    break
                if relative in anchors:
                    reached.add(relative)
                    # A future functional successor does not erase migration proof.
                    # Validate the original extraction against its exact predecessor.
                    prior = snapshot.get("previous_version")
                    if not isinstance(prior, str) or not (root / prior).is_file():
                        issues.append("BEFORE_SNAPSHOT_MISSING:" + relative)
                        break
                    before = json.loads((root / prior).read_text(encoding="utf-8"))
                    if relative != dict(rows).get(module):
                        issues.extend(validate_successor(root, before, snapshot, relative, manifest))
                    break
                match = re.fullmatch(r"(MODEL/modules/[^/]+)/V([1-9][0-9]*)/MODULE_VERSION\.json", relative)
                prior = snapshot.get("previous_version")
                if not match or snapshot.get("version") != "V" + match.group(2):
                    issues.append("ANCESTOR_VERSION_MISMATCH:" + relative)
                    break
                expected = match.group(1) + "/V" + str(int(match.group(2)) - 1) + "/MODULE_VERSION.json"
                if prior != expected:
                    issues.append("ANCESTOR_PREDECESSOR_MISMATCH:" + relative)
                    break
                relative = prior
            if not anchors <= reached:
                issues.append("PROVENANCE_ANCHOR_UNREACHABLE:" + module)
        if declared != reached:
            issues.append("PROVENANCE_MANIFEST_LATEST_SET_MISMATCH")
    return sorted(set(issues))


def migrate(root: Path) -> None:
    if (root / MANIFEST).exists():
        raise ValueError("MIGRATION_ALREADY_EXISTS")
    rows = []
    successors = []
    for module, path in latest_rows(root):
        before = json.loads((root / path).read_text(encoding="utf-8"))
        if not forbidden_fields(before):
            continue
        after, row = slim_snapshot(root, before, path)
        issues = forbidden_fields(after)
        if issues:
            raise ValueError("UNCLASSIFIED_REFERENCE_DETAIL:" + ";".join(issues[:8]))
        successor = root / row["after_snapshot"]
        if successor.exists():
            raise ValueError("SUCCESSOR_ALREADY_EXISTS:" + str(successor))
        rows.append(row)
        successors.append((successor, encoded(after)))
    manifest = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "purpose": "Historical-only extracted reference/provenance bytes; not a Candidate or mutable source registry.",
        "canonical_data_authority": DATA_AUTHORITY,
        "snapshots": rows,
    }
    for successor, data in successors:
        successor.parent.mkdir(parents=True, exist_ok=True)
        successor.write_bytes(data)
    manifest_path = root / MANIFEST
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_bytes(encoded(manifest))
    print(json.dumps({"successors": [row["after_snapshot"] for row in rows],
                      "candidate_entries": sum(len(row["candidate_entries"]) for row in rows),
                      "removed_fragments": sum(len(row["top_level_removed"]) + sum(len(x["removed"]) for x in row["candidate_entries"]) for row in rows)},
                     sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--migrate", action="store_true")
    mode.add_argument("--sparse-paths", action="store_true")
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    try:
        if args.sparse_paths:
            print("\n".join(sparse_paths(root)))
        elif args.migrate:
            migrate(root)
        else:
            issues = audit(root)
            print(json.dumps({"status": "PASS" if not issues else "NG", "issues": issues}, sort_keys=True))
            return 0 if not issues else 2
    except (OSError, ValueError, KeyError, json.JSONDecodeError, subprocess.CalledProcessError) as error:
        print(json.dumps({"status": "NG", "reason": str(error)}, sort_keys=True))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
