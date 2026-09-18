"""Fail-closed verification of the governance GitHub Actions workflow for one main commit."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def resolve_auth_token(
    environment: dict[str, str] | None = None,
    credential_runner: Any | None = None,
) -> str:
    """Resolve GitHub API authentication without exposing credential material."""
    source = os.environ if environment is None else environment
    token = source.get("GITHUB_TOKEN") or source.get("GH_TOKEN")
    if token:
        return token

    if credential_runner is None:
        def credential_runner(request: str) -> str:
            result = subprocess.run(
                ["git", "credential", "fill"],
                input=request,
                text=True,
                capture_output=True,
                check=False,
            )
            return result.stdout if result.returncode == 0 else ""

    output = credential_runner("protocol=https\nhost=github.com\n\n")
    for line in output.splitlines():
        if line.startswith("password=") and line.removeprefix("password=").strip():
            return line.removeprefix("password=").strip()
    raise PermissionError("REMOTE_AUTH_UNAVAILABLE")


def classify_runs(runs: list[dict[str, Any]], sha: str, branch: str) -> dict[str, Any]:
    """Return a deterministic terminal decision without contacting GitHub."""
    exact = [run for run in runs if run.get("head_sha") == sha and run.get("head_branch") == branch]
    if not exact:
        return {"status": "NG", "reason": "REMOTE_WORKFLOW_MISSING", "matching_runs": 0}
    successful = [run for run in exact if run.get("status") == "completed" and run.get("conclusion") == "success"]
    if successful:
        return {"status": "PASS", "reason": "REMOTE_WORKFLOW_SUCCESS", "matching_runs": len(exact), "run_id": successful[0].get("id")}
    pending = [run for run in exact if run.get("status") != "completed"]
    if pending:
        return {"status": "NG", "reason": "REMOTE_WORKFLOW_PENDING", "matching_runs": len(exact), "run_id": pending[0].get("id")}
    return {
        "status": "NG",
        "reason": "REMOTE_WORKFLOW_NOT_SUCCESS",
        "matching_runs": len(exact),
        "conclusions": sorted({str(run.get("conclusion")) for run in exact}),
    }


def remote_repo(repo: str) -> str:
    if repo:
        return repo
    result = subprocess.run(["git", "config", "--get", "remote.origin.url"], text=True, capture_output=True, check=False)
    url = result.stdout.strip().removesuffix(".git")
    if "github.com/" in url:
        return url.split("github.com/", 1)[1]
    if url.startswith("git@github.com:"):
        return url.split(":", 1)[1]
    raise ValueError("REMOTE_REPOSITORY_UNRESOLVED")


def fetch_runs(repository: str, workflow: str, sha: str) -> list[dict[str, Any]]:
    token = resolve_auth_token()
    endpoint = "https://api.github.com/repos/{}/actions/workflows/{}/runs?head_sha={}&per_page=100".format(
        urllib.parse.quote(repository, safe="/"), urllib.parse.quote(workflow, safe=""), urllib.parse.quote(sha, safe="")
    )
    request = urllib.request.Request(endpoint, headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"REMOTE_QUERY_HTTP_{error.code}") from error
    except urllib.error.URLError as error:
        raise RuntimeError("REMOTE_QUERY_UNAVAILABLE") from error
    return payload.get("workflow_runs", [])


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify exact successful governance CI before dispatch COMPLETE.")
    parser.add_argument("--repo", default="")
    parser.add_argument("--sha", required=True)
    parser.add_argument("--branch", default="main")
    parser.add_argument("--workflow", default="governance.yml")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        repository = remote_repo(args.repo)
        runs = fetch_runs(repository, args.workflow, args.sha)
        payload = classify_runs(runs, args.sha, args.branch)
        payload.update({"repository": repository, "sha": args.sha, "branch": args.branch, "workflow": args.workflow})
    except (PermissionError, RuntimeError, ValueError) as error:
        payload = {"status": "NG", "reason": str(error), "sha": args.sha, "branch": args.branch, "workflow": args.workflow}
    print(json.dumps(payload, sort_keys=True))
    return 0 if payload["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
