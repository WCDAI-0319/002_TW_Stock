"""Run the 002 checks affected by a native source commit or cutover candidate."""

import argparse
from pathlib import Path
import subprocess
import sys

try:
    from tools.verify_dispatch_package import verify
except ModuleNotFoundError:
    from verify_dispatch_package import verify


CONTROL_TESTS = (
    "tests.test_dispatch", "tests.test_dispatch_transaction", "tests.test_dispatch_002_authority",
    "tests.test_dispatch_jev", "tests.test_governance_cutover",
    "tests.test_native_receipts", "tests.test_routing_plan",
)
JOB_TESTS = ("tests.test_job_scoped_controller", "tests.test_roadmap_v4",
             "tests.test_job5_execution", "tests.test_project_data_policy_alignment",
             "tests.test_project_data_audit", "tests.test_project_data_inventory")


def run(root):
    verdict = verify(root)
    paths = verdict.get("paths", [])
    tests = set()
    cutover = verdict["mode"] == "CUTOVER_CANDIDATE"
    if cutover or {".gitattributes", ".gitignore"} & set(paths) or any(p.startswith(("tools/", "CENTRAL/", "SKILLS/", ".github/", "tests/"))
                      or p in {"AGENTS.md", "README.md"} for p in paths):
        tests.update(CONTROL_TESTS)
    domain = cutover or any(p.startswith(("CODE/", "DATA/", "MODEL/", "CENTRAL/")) for p in paths)
    if domain:
        tests.update(JOB_TESTS)
    audits = []
    if domain and not cutover:
        audits.append(("tools/governance_contract_audit.py", "--contract", "CENTRAL/ACTIVE_JOB_CONTRACT.json"))
    if any(p.startswith(("CODE/", "DATA/", "MODEL/")) for p in paths):
        audits.append(("tools/module_dependency_audit.py", "--repo", "."))
    if any(p.startswith("MODEL/") or p.endswith("/terminal_manifest.json") for p in paths):
        audits.append(("tools/model_version_audit.py", "--repo", ".", "--mode", "governance", "--base", "HEAD^"))
    for command in audits:
        subprocess.run([sys.executable, "-B", *command], cwd=root, check=True)
    changed_tests = (p.removesuffix(".py").replace("/", ".") for p in paths
                     if p.startswith("tests/test_") and p.endswith(".py") and (root/p).is_file())
    tests.update(changed_tests)
    if tests:
        subprocess.run([sys.executable, "-B", "-m", "unittest", *sorted(tests)], cwd=root, check=True)
    subprocess.run(["git", "diff", "--check", "HEAD^", "HEAD"], cwd=root, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    try:
        run(parser.parse_args().repo.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)
