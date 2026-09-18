"""Fail-closed audit for the Module -> Version -> LATEST composition contract."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from module_dependency_audit import audit_dependencies


STATE = re.compile(r"<!--\s*MODULE_VERSION_COMPOSITION:\s*([A-Z_]+)\s*-->")
VERSION_ROW = re.compile(
    r"^\|\s*([^|]+?)\s*\|\s*`(MODEL/modules/[^`]+/MODULE_VERSION\.json)`\s*\|",
    re.MULTILINE,
)
REQUIRED_VERSION_KEYS = {
    "schema", "module", "version", "lanes", "freeze", "candidates",
    "reference_dependencies", "validation",
}
REQUIRED_VALIDATION_KEYS = {"transaction_id", "reference_completeness", "status"}
FUNCTIONAL_MODULES = {
    "Select", "Entry", "Profit", "Exit", "G / Market Safety", "Crash",
    "Recovery", "Allocation / M", "Sizing", "Portfolio / Execution",
}


def audit(repo: Path, mode: str) -> list[str]:
    latest = repo / "MODEL" / "LATEST_MODEL.md"
    if not latest.exists():
        return ["MISSING_LATEST_MODEL"]
    text = latest.read_text(encoding="utf-8")
    match = STATE.search(text)
    if not match:
        return ["MISSING_COMPOSITION_STATE"]
    state = match.group(1)
    if state == "MIGRATION_GATE_ACTIVE":
        if mode == "cutover":
            return ["MIGRATION_GATE_ACTIVE:MODULE_VERSION_CUTOVER_REQUIRED"]
        return []
    if state != "CUTOVER":
        return [f"UNKNOWN_COMPOSITION_STATE:{state}"]
    rows = VERSION_ROW.findall(text)
    if not rows:
        return ["EMPTY_LATEST_COMPOSITION"]
    issues: list[str] = []
    seen: set[str] = set()
    for module, rel in rows:
        module = module.strip()
        if module not in FUNCTIONAL_MODULES:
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
        if not isinstance(snapshot["lanes"], dict) or not snapshot["lanes"]:
            issues.append(f"MISSING_COMPLETE_LANES:{module}")
        if not isinstance(snapshot["candidates"], list):
            issues.append(f"INVALID_CANDIDATES:{module}")
        if not isinstance(snapshot["reference_dependencies"], dict):
            issues.append(f"INVALID_REFERENCE_DEPENDENCIES:{module}")
        else:
            issues.extend(audit_dependencies(
                repo / 'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv',
                module,
                snapshot['reference_dependencies'],
            ))
        validation = snapshot["validation"]
        if not isinstance(validation, dict) or REQUIRED_VALIDATION_KEYS.difference(validation):
            issues.append(f"MISSING_VALIDATION_TRANSACTION:{module}")
        elif validation["reference_completeness"] != "PASS" or validation["status"] != "PASS":
            issues.append(f"FAILED_VALIDATION_TRANSACTION:{module}")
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
