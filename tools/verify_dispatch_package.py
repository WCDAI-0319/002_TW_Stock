"""Verify the task/package identity and exact source delta on a clean CI checkout."""

import argparse
import json
from pathlib import Path

try:
    from tools.dispatch_002_authority import authorize_input, assert_result_scope
    from tools.dispatch_legacy_cutover import CUTOVER, CUTOVER_INPUT, CUTOVER_LOCK
    from tools.dispatch_transaction import GitDispatch, INPUT_PATH, STATE_PATH, STOPPED, blob_id, read_header, task_record
except ModuleNotFoundError:
    from dispatch_002_authority import authorize_input, assert_result_scope
    from dispatch_legacy_cutover import CUTOVER, CUTOVER_INPUT, CUTOVER_LOCK
    from dispatch_transaction import GitDispatch, INPUT_PATH, STATE_PATH, STOPPED, blob_id, read_header, task_record


DIRECT_GOVERNANCE_PATHS = {
    "AGENTS.md", "README.md", "CENTRAL/DISPATCH_CONTRACT.md", "CENTRAL/WORKSPACE_POLICY.md",
    "SKILLS/execution-planner/SKILL.md", "tools/README.md", "tools/dispatch.py",
    "tools/dispatch_legacy_cutover.py", "tools/dispatch_transaction.py",
    "tools/dispatch_002_authority.py",
    "tools/verify_dispatch_package.py", "tests/test_governance_cutover.py",
    "tests/test_native_receipts.py",
    ".gitattributes", ".gitignore", "CENTRAL/AI_RUNTIME_LEVELS.json",
    "CENTRAL/SKILL_ROUTING_POLICY.json",
    "SKILLS/backup/SKILL.md", "SKILLS/cleanup/SKILL.md", "SKILLS/data/SKILL.md",
    "SKILLS/optimize/SKILL.md", "SKILLS/performance/SKILL.md", "SKILLS/release/SKILL.md",
    "SKILLS/research/SKILL.md", "SKILLS/rule_audit/SKILL.md", "SKILLS/validation/SKILL.md",
    "DATA/PROJECT_DATA_TRUST_POLICY.md", "DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv",
    "DATA/jev.example.json", "CODE/research/project_data_audit.py",
    "tools/dispatch_jev.py", "tools/jev_credentials.py", "tools/run_dispatch_checks.py",
    "tests/test_project_data_audit.py", "tests/test_project_data_inventory.py", "tests/test_dispatch_jev.py",
}


def verify(repo):
    git = GitDispatch(repo)
    sha = git.oid("rev-parse", "HEAD")
    state = read_header(git.file(sha, STATE_PATH))
    if state.get("status") == "CUTOVER_STAGED":
        if (state.get("task_id") != CUTOVER or state.get("legacy_lock") != CUTOVER_LOCK
                or state.get("legacy_input_blob") != CUTOVER_INPUT
                or state.get("input_blob_sha") != blob_id(git.file(sha, INPUT_PATH))):
            raise ValueError("CUTOVER_ANCHOR_MISMATCH")
        return {"sha": sha, "status": "PASS", "mode": "CUTOVER_CANDIDATE"}
    control = git.read(sha)
    parent = git.oid("rev-parse", sha + "^")
    previous = read_header(git.file(parent, STATE_PATH))
    if previous.get("task_id") != control.state["task_id"]:
        raise ValueError("CI_SOURCE_TASK_CHANGED")
    if git.pair(sha) != git.pair(parent):
        raise ValueError("CI_SOURCE_REQUIRES_FIXED_INPUT")
    prior = git.read(parent)
    paths = git.git("diff-tree", "--no-commit-id", "--no-renames", "--name-only", "-r", "-z",
                    parent, sha).decode("utf-8").rstrip("\0").split("\0")
    if paths == [""]:
        raise ValueError("CI_SOURCE_EMPTY")
    if control.state["status"] in STOPPED:
        if prior != control or set(paths) - DIRECT_GOVERNANCE_PATHS:
            raise ValueError("DIRECT_GOVERNANCE_SCOPE")
        return {"sha": sha, "status": "PASS", "mode": "DIRECT_GOVERNANCE", "paths": paths}
    if control.state["status"] != "RUNNING":
        raise ValueError("CI_SOURCE_REQUIRES_FIXED_RUNNING_INPUT")
    if prior.task != control.task:
        raise ValueError("CI_TASK_HEADER_CHANGED")
    scope = authorize_input(git.root, read_header(control.input_bytes))
    path = task_record(control.state["task_id"])
    assert_result_scope(scope, [name for name in paths if name != path])
    return {"sha": sha, "status": "PASS", "mode": "NATIVE_SOURCE", "paths": paths}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    try:
        print(json.dumps(verify(parser.parse_args().repo)))
    except (ValueError, KeyError, OSError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)}))
        raise SystemExit(2)
