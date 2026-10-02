"""Fail-closed audit for the Module -> Version -> LATEST composition contract."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from module_dependency_audit import audit_dependencies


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


def audit(repo: Path, mode: str) -> list[str]:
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
            issues.extend(audit_dependencies(
                repo / 'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv',
                module,
                snapshot['reference_dependencies'],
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
    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    parser.add_argument("--mode", choices=("governance", "cutover"), required=True)
    args = parser.parse_args()
    repo = Path(args.repo)
    issues = audit(repo, args.mode)
    if issues:
        print("\n".join(issues))
        return 2
    text = (repo / "MODEL" / "LATEST_MODEL.md").read_text(encoding="utf-8")
    state = STATE.search(text).group(1)
    print(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
