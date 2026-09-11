from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "README.md",
    "AGENTS.md",
    "HANDOFF.md",
    "CENTRAL/CURRENT_STATUS.md",
    "CENTRAL/ROADMAP.md",
    "CENTRAL/SPEC.md",
    "CENTRAL/WORKSPACE_POLICY.md",
    "DATA/DATA_CATALOG.md",
    "DATA/SOURCE_MANIFEST.md",
    "MODEL/LATEST_MODEL.md",
    "MODEL/MODULE_CONTRACTS.md",
    "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
    "RESULTS/ACTIVE/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md",
    "RESULTS/ACTIVE/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md",
    "RESULTS/ACTIVE/JOB_1_CURRENT_MONSTER50_DEPENDENCY_RECONCILIATION.md",
    "HISTORY/ingress/tw_g_gpt_handoff_20260910",
]

RETIRED = [
    "CENTRAL/DISCUSSION_BRIEF.md",
    "CENTRAL/KNOWN_BLOCKERS.json",
    "CENTRAL/MAINLINE_AUTHORIZATION.json",
    "CENTRAL/OPEN_PROBLEMS.md",
    "HISTORY/backup",
    "tools/ack_dispatch.ps1",
    "tools/do_job_preflight.ps1",
    "tools/finalize_dispatch.ps1",
    "tools/gpt_dispatch_write_scope.ps1",
    "tools/repository_ownership_audit.py",
    "tests/test_dispatch_payload_limits.py",
    "tests/test_gpt_dispatch_write_scope.py",
    "tests/test_repository_ownership_audit.py",
]

ACTIVE_RESULT_FILES = {
    "JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md",
    "JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md",
    "JOB_1_CURRENT_MONSTER50_DEPENDENCY_RECONCILIATION.md",
}

ACTIVE_TEXT_FILES = [
    "README.md",
    "AGENTS.md",
    "HANDOFF.md",
    "CENTRAL/CURRENT_STATUS.md",
    "CENTRAL/ROADMAP.md",
    "CENTRAL/SPEC.md",
    "CENTRAL/WORKSPACE_POLICY.md",
    "DATA/DATA_CATALOG.md",
    "DATA/SOURCE_MANIFEST.md",
    "MODEL/LATEST_MODEL.md",
    "RESULTS/ACTIVE/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md",
    "RESULTS/ACTIVE/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md",
    "RESULTS/ACTIVE/JOB_1_CURRENT_MONSTER50_DEPENDENCY_RECONCILIATION.md",
    "SKILLS/backup/SKILL.md",
    "SKILLS/cleanup-research-artifacts/SKILL.md",
    "SKILLS/data/SKILL.md",
    "SKILLS/rule_audit/SKILL.md",
    "SKILLS/workspace-hygiene/SKILL.md",
    "SKILLS/research/SKILL.md",
    "tools/README.md",
    ".github/workflows/governance.yml",
]

RETIRED_REFERENCE_TOKENS = [
    "CENTRAL/DISCUSSION_BRIEF.md",
    "CENTRAL/KNOWN_BLOCKERS.json",
    "CENTRAL/MAINLINE_AUTHORIZATION.json",
    "tools/ack_dispatch.ps1",
    "tools/do_job_preflight.ps1",
    "tools/finalize_dispatch.ps1",
    "tools/gpt_dispatch_write_scope.ps1",
    "tools/.runtime/",
    ".codex-watcher/",
    "TEMPORARY/MANIFEST.csv",
    "origin/gpt-dispatch",
]


def read(root: Path, relative: str) -> str:
    return (root / relative).read_text(encoding="utf-8")


def audit(root: Path = ROOT) -> list[str]:
    errors: list[str] = []

    for relative in REQUIRED:
        if not (root / relative).exists():
            errors.append(f"missing required path: {relative}")

    for relative in RETIRED:
        if (root / relative).exists():
            errors.append(f"retired path still active: {relative}")

    results = root / "RESULTS"
    if results.exists():
        top = sorted(p.name for p in results.iterdir())
        if top != ["ACTIVE"]:
            errors.append(f"RESULTS active surface must contain only ACTIVE/: {top}")
        active = results / "ACTIVE"
        if active.exists():
            names = {p.name for p in active.iterdir() if p.is_file()}
            if names != ACTIVE_RESULT_FILES:
                errors.append(f"unexpected active result set: {sorted(names)}")

    for relative in ACTIVE_TEXT_FILES:
        path = root / relative
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for token in RETIRED_REFERENCE_TOKENS:
            if token in text:
                errors.append(f"retired reference {token!r} in {relative}")

    status_path = root / "CENTRAL/CURRENT_STATUS.md"
    status = read(root, "CENTRAL/CURRENT_STATUS.md") if status_path.exists() else ""
    for token in ["CURRENT_RESEARCH_JOB:", "ACTIVE_TASK:", "ACTIVE_BLOCKER:", "ACTIVE_AUTHORIZATION:", "NEXT_GATE:"]:
        if token not in status:
            errors.append(f"CURRENT_STATUS missing field: {token}")
    for pointer in [
        "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
        "MODEL/MODULE_CONTRACTS.md",
        "DATA/DATA_CATALOG.md",
        "DATA/SOURCE_MANIFEST.md",
        "RESULTS/ACTIVE/JOB1_TWG_46_SENSOR_MATERIALIZATION_CLOSURE_BLOCKED_20260911.md",
        "RESULTS/ACTIVE/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md",
        "RESULTS/ACTIVE/JOB_1_CURRENT_MONSTER50_DEPENDENCY_RECONCILIATION.md",
        "HISTORY/ingress/tw_g_gpt_handoff_20260910/",
    ]:
        if pointer not in status:
            errors.append(f"CURRENT_STATUS missing exact pointer: {pointer}")
        if not (root / pointer.rstrip("/")).exists():
            errors.append(f"CURRENT_STATUS pointer does not resolve: {pointer}")

    policy_path = root / "CENTRAL/WORKSPACE_POLICY.md"
    policy = read(root, "CENTRAL/WORKSPACE_POLICY.md") if policy_path.exists() else ""
    for token in [
        "Artifact ownership registry",
        "one canonical owner only",
        "gpt-dispatch",
        "pointer-first",
        "terminal states",
        "Git history by default",
        "RESULTS/ACTIVE/",
        "Machine-verifiable evidence",
    ]:
        if token not in policy:
            errors.append(f"WORKSPACE_POLICY missing invariant: {token}")

    roadmap = read(root, "CENTRAL/ROADMAP.md") if (root / "CENTRAL/ROADMAP.md").exists() else ""
    readme = read(root, "README.md") if (root / "README.md").exists() else ""
    combined = "\n".join([status, roadmap, readme])
    for token in ["Run One", "read-only", "Job 2", "explicit user approval", "2026", "sealed", "PIT", "FREE_ONLY", "Job34"]:
        if token not in combined:
            errors.append(f"protected research gate not represented: {token}")

    catalog = read(root, "DATA/DATA_CATALOG.md") if (root / "DATA/DATA_CATALOG.md").exists() else ""
    manifest = read(root, "DATA/SOURCE_MANIFEST.md") if (root / "DATA/SOURCE_MANIFEST.md").exists() else ""
    volatile_phrases = ["remaining 46", "Twenty-three sensors", "69-concept matrix", "Current dependency inventory"]
    for phrase in volatile_phrases:
        if phrase in catalog or phrase in manifest:
            errors.append(f"volatile execution fact leaked into stable data registry: {phrase}")

    gitignore = read(root, ".gitignore") if (root / ".gitignore").exists() else ""
    if "tools/.runtime/" in gitignore or ".codex-watcher/" in gitignore:
        errors.append("stale watcher/runtime ignore remains")

    workflow = read(root, ".github/workflows/governance.yml") if (root / ".github/workflows/governance.yml").exists() else ""
    for token in ["unittest discover", "tools/governance_audit.py", "git diff --check"]:
        if token not in workflow:
            errors.append(f"governance CI missing: {token}")

    return errors


def main() -> int:
    errors = audit()
    if errors:
        print(f"GOVERNANCE_AUDIT FAIL errors={len(errors)}")
        for error in errors:
            print(f"- {error}")
        return 1
    print("GOVERNANCE_AUDIT PASS checks=canonical_owner,routing,references,results_history,pointers,research_gates,data_roles,runtime,ci")
    return 0


if __name__ == "__main__":
    sys.exit(main())
