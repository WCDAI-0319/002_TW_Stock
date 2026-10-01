"""Deterministic folder-ownership checks for repository architecture audits."""

from __future__ import annotations

import json
from pathlib import Path
import sys


CENTRAL_ALLOWED = {
    "CURRENT_STATUS.md",
    "MAINLINE_AUTHORIZATION.json",
    "KNOWN_BLOCKERS.json",
    "DISCUSSION_BRIEF.md",
    "OPEN_PROBLEMS.md",
    "ROADMAP.md",
    "SKILL_ROUTING_POLICY.json",
    "AI_RUNTIME_LEVELS.json",
    "SPEC.md",
    "ARCHITECTURE_REVIEW_STATE.json",
    "ACTIVE_JOB_CONTRACT.json",
    "RESEARCH_KNOWLEDGE_REGISTRY.json",
    "WORKSPACE_POLICY.md",
}


def audit_repository_ownership(root: Path) -> list[str]:
    """Return stable, human-readable ownership violations under governed folders."""
    violations = []
    central = root / "CENTRAL"
    for path in sorted(central.iterdir()):
        if path.is_file() and path.name not in CENTRAL_ALLOWED:
            violations.append(f"CENTRAL_UNCLASSIFIED:{path.relative_to(root).as_posix()}")

    tools = root / "tools"
    for path in sorted(tools.glob("run_*.py")):
        if path.name.startswith(("run_monster50_", "run_rapid20_")):
            violations.append(f"TOOLS_RESEARCH_RUNNER:{path.relative_to(root).as_posix()}")

    for transient in (root / "DATA" / "Download", root / "TEMPORARY"):
        if transient.exists():
            for path in sorted(transient.rglob("*")):
                if path.is_file():
                    violations.append(f"MAIN_TRANSIENT_ARTIFACT:{path.relative_to(root).as_posix()}")
    return violations


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    violations = audit_repository_ownership(root)
    print(json.dumps({"status": "PASS" if not violations else "NG", "violations": violations}, indent=2))
    return 0 if not violations else 1


if __name__ == "__main__":
    raise SystemExit(main())
