"""Fail-closed audit for the Module -> Version -> LATEST composition contract."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from module_dependency_audit import audit_dependencies
from model_lifecycle_audit import audit_lifecycle


STATE = re.compile(r"<!--\s*MODULE_VERSION_COMPOSITION:\s*([A-Z_]+)\s*-->")
LATEST_ARCH = re.compile(r"<!--\s*ARCHITECTURE_VERSION:\s*([^\s]+)\s*-->")
ARCH_VERSION = re.compile(r"^Architecture Version:\s*`([^`]+)`", re.MULTILINE)
TOPOLOGY = re.compile(r"<!--\s*FUNCTIONAL_MODULE_LANES:\s*(\{.*?\})\s*-->")
VERSION_ROW = re.compile(
    r"^\|\s*([^|]+?)\s*\|\s*`(MODEL/modules/[^`]+/MODULE_VERSION\.json)`\s*\|",
    re.MULTILINE,
)
REQUIRED_VERSION_KEYS = {
    "schema", "module", "version", "lanes", "freeze", "candidates",
    "reference_dependencies", "validation", "architecture_version",
}
REQUIRED_VALIDATION_KEYS = {"transaction_id", "reference_completeness", "status"}
REFERENCE_PROVENANCE_MANIFEST = "DATA/derived/gov_model_reference_ownership_slim_20260930/reference_provenance_manifest.json"


def _dependency_corrections(repo: Path) -> tuple[dict[tuple[str, str], list[str]], list[str]]:
    path = repo / "MODEL" / "REFERENCE_DEPENDENCY_CORRECTIONS.json"
    if not path.exists():
        return {}, []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        return {}, [f"INVALID_DEPENDENCY_CORRECTIONS:{exc.__class__.__name__}"]
    corrections: dict[tuple[str, str], list[str]] = {}
    issues: list[str] = []
    for row in payload.get("corrections", []):
        rel = row.get("snapshot_path", "")
        snapshot = repo / rel
        if not snapshot.is_file():
            issues.append(f"CORRECTION_SNAPSHOT_MISSING:{rel}")
            continue
        actual_hash = hashlib.sha256(snapshot.read_bytes()).hexdigest()
        if actual_hash != row.get("snapshot_sha256"):
            issues.append(f"CORRECTION_SNAPSHOT_HASH_MISMATCH:{rel}")
            continue
        if row.get("status") != "ACTIVE_CORRECTION":
            issues.append(f"CORRECTION_STATUS_INVALID:{rel}")
            continue
        key = (row.get("module", ""), row.get("lane", ""))
        if key in corrections:
            issues.append(f"DUPLICATE_DEPENDENCY_CORRECTION:{key[0]}:{key[1]}")
            continue
        corrections[key] = list(row.get("effective_dependencies", []))
    return corrections, issues


def audit(repo: Path, mode: str, **lifecycle_options) -> list[str]:
    latest = repo / "MODEL" / "LATEST_MODEL.md"
    if not latest.exists():
        return ["MISSING_LATEST_MODEL"]
    text = latest.read_text(encoding="utf-8")
    match = STATE.search(text)
    if not match:
        return ["MISSING_COMPOSITION_STATE"]
    state = match.group(1)
    latest_arch = LATEST_ARCH.search(text)
    architecture = repo / 'MODEL' / 'ARCHITECTURE.md'
    if not architecture.exists():
        return ['MISSING_ARCHITECTURE']
    architecture_text = architecture.read_text(encoding='utf-8')
    architecture_match = ARCH_VERSION.search(architecture_text)
    if not architecture_match:
        return ['MISSING_ARCHITECTURE_VERSION']
    topology_match = TOPOLOGY.search(architecture_text)
    if not topology_match:
        return ['MISSING_ARCHITECTURE_TOPOLOGY']
    try:
        parsed_topology = json.loads(topology_match.group(1))
    except json.JSONDecodeError:
        return ['INVALID_ARCHITECTURE_TOPOLOGY_JSON']
    if not isinstance(parsed_topology, dict) or not all(isinstance(v, list) for v in parsed_topology.values()):
        return ['INVALID_ARCHITECTURE_TOPOLOGY_SHAPE']
    required_lanes = {key: set(value) for key, value in parsed_topology.items()}
    if state == "MIGRATION_GATE_ACTIVE":
        if not latest_arch or latest_arch.group(1) != architecture_match.group(1):
            return ['ARCHITECTURE_VERSION_MISMATCH']
        if mode == "cutover":
            return ["MIGRATION_GATE_ACTIVE:MODULE_VERSION_CUTOVER_REQUIRED"]
    elif state != "CUTOVER":
        return [f"UNKNOWN_COMPOSITION_STATE:{state}"]
    rows = VERSION_ROW.findall(text)
    if state == "CUTOVER" and not rows:
        return ["EMPTY_LATEST_COMPOSITION"]
    issues: list[str] = []
    corrections, correction_issues = _dependency_corrections(repo)
    issues.extend(correction_issues)
    seen: set[str] = set()
    for module, rel in rows:
        module = module.strip()
        if required_lanes and module not in required_lanes:
            issues.append(f"INVALID_FUNCTIONAL_MODULE:{module}")
            continue
        if module in seen:
            issues.append(f"DUPLICATE_LATEST_MODULE:{module}")
        seen.add(module)
        path = repo / rel
        if not path.exists():
            issues.append(f"DANGLING_VERSION:{module}:{rel}")
            continue
        try:
            snapshot = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            issues.append(f"INVALID_VERSION_SNAPSHOT:{module}:{exc.__class__.__name__}")
            continue
        missing = REQUIRED_VERSION_KEYS.difference(snapshot)
        if missing:
            issues.append(f"INCOMPLETE_VERSION_SNAPSHOT:{module}:{','.join(sorted(missing))}")
            continue
        if snapshot["module"] != module:
            issues.append(f"MODULE_POINTER_MISMATCH:{module}:{snapshot['module']}")
        if architecture_match and snapshot.get('architecture_version') != architecture_match.group(1):
            issues.append(f"SNAPSHOT_ARCHITECTURE_VERSION_MISMATCH:{module}")
        if not isinstance(snapshot["lanes"], dict) or not snapshot["lanes"]:
            issues.append(f"MISSING_COMPLETE_LANES:{module}")
        elif set(snapshot['lanes']) != required_lanes[module]:
            issues.append(f"REQUIRED_LANES_MISMATCH:{module}")
        if not isinstance(snapshot["candidates"], list):
            issues.append(f"INVALID_CANDIDATES:{module}")
        if not isinstance(snapshot["reference_dependencies"], dict):
            issues.append(f"INVALID_REFERENCE_DEPENDENCIES:{module}")
        else:
            if set(snapshot["reference_dependencies"]) != set(snapshot["lanes"]):
                issues.append(f"REFERENCE_DEPENDENCY_LANES_MISMATCH:{module}")
            effective_dependencies = {
                lane: corrections.get((module, lane), values)
                for lane, values in snapshot['reference_dependencies'].items()
            }
            issues.extend(audit_dependencies(
                repo / 'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv',
                module,
                effective_dependencies,
                required_lanes,
            ))
        validation = snapshot["validation"]
        if not isinstance(validation, dict) or REQUIRED_VALIDATION_KEYS.difference(validation):
            issues.append(f"MISSING_VALIDATION_TRANSACTION:{module}")
        elif validation["reference_completeness"] != "PASS" or validation["status"] != "PASS":
            issues.append(f"FAILED_VALIDATION_TRANSACTION:{module}")
    if state == "CUTOVER" and seen != set(required_lanes):
        for module in sorted(set(required_lanes) - seen):
            issues.append(f"MISSING_CUTOVER_MODULE:{module}")
    if not latest_arch or latest_arch.group(1) != architecture_match.group(1):
        issues.append('ARCHITECTURE_VERSION_MISMATCH')
    issues.extend(audit_lifecycle(repo, **lifecycle_options))
    if (repo / REFERENCE_PROVENANCE_MANIFEST).is_file():
        try:
            from model_reference_ownership_audit import audit as audit_reference_ownership
        except ModuleNotFoundError as error:
            if error.name != "model_reference_ownership_audit":
                raise
            from tools.model_reference_ownership_audit import audit as audit_reference_ownership
        issues.extend(audit_reference_ownership(repo))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    parser.add_argument("--mode", choices=("governance", "cutover"), required=True)
    parser.add_argument("--manifest", help="Exact repo-relative terminal manifest")
    parser.add_argument("--task-id")
    parser.add_argument("--status", choices=("COMPLETE", "BLOCKED", "FAILED"))
    parser.add_argument("--evidence")
    parser.add_argument("--base", default=os.environ.get('CI_AUDIT_BASE'))
    args = parser.parse_args()
    repo = Path(args.repo)
    if args.manifest is None and (args.task_id or args.status):
        try:
            try:
                from tools.execution_planner import load_task_manifest
            except ModuleNotFoundError as error:
                if error.name not in {'tools','tools.execution_planner'}: raise
                from execution_planner import load_task_manifest
            pointer_path = repo / 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
            if pointer_path.is_file():
                pointer = load_task_manifest(pointer_path)
                relative = pointer.get('terminal_manifest')
                if pointer.get('schema_version') == 3 and isinstance(relative,str):
                    resolved = (repo / relative).resolve()
                    if not resolved.is_relative_to(repo.resolve()):
                        raise ValueError('terminal manifest outside repository')
                    manifest = load_task_manifest(resolved)
                    if manifest.get('user_pause_blocked',{}).get('kind') == 'USER_PAUSE_BLOCKED':
                        owner = pointer.get('current_task',{})
                        if (pointer.get('status') not in {'BLOCKED','FAILED'}
                                or args.task_id != pointer.get('task_id')
                                or args.status != pointer.get('status')
                                or any(owner.get(k) != pointer.get(k) or manifest.get(k) != pointer.get(k)
                                       for k in ('task_id','status'))):
                            raise ValueError('paused terminal caller task/status mismatch')
                        args.manifest = relative
        except (OSError,ValueError,KeyError,TypeError) as error:
            print('LIFECYCLE_TERMINAL_CALLER_INVALID:' + str(error))
            return 2
    issues = audit(repo, args.mode, manifest_path=args.manifest, task_id=args.task_id,
                   status=args.status, evidence=args.evidence, base=args.base)
    if issues:
        print("\n".join(issues))
        return 2
    text = (repo / "MODEL" / "LATEST_MODEL.md").read_text(encoding="utf-8")
    state = STATE.search(text).group(1)
    print(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
