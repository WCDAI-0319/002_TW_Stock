"""Pure lifecycle decisions for a dispatch that executes an approved Roadmap Job.

This tool has no scheduler, persistence, or authority of its own.  Its only
input authority is the dispatch scope and the already-approved Job envelope.
The executor records work-unit evidence separately and uses this decision to
avoid treating those internal checkpoints as control-plane terminals.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import json
from pathlib import Path
from typing import Any


ROADMAP_JOB = "ROADMAP_JOB"
TASK = "TASK"
BLOCKER_EVIDENCE_FIELDS = (
    "blocked_prerequisite",
    "attempted_paths",
    "unattempted_paths",
    "required_evidence_to_unblock",
    "no_other_productive_path",
)
BLOCKER_EVIDENCE_HEADINGS = (
    "## Blocked prerequisite",
    "## Attempted in-envelope paths",
    "## Unattempted paths and disposition",
    "## Exact evidence needed to unblock",
    "## No other productive in-envelope path",
)


def controller_metadata() -> dict[str, Any]:
    """Describe the controller's deliberately narrow operating boundary."""
    return {
        "decision_envelope": "CENTRAL/ACTIVE_JOB_CONTRACT.json",
        "background_service": False,
        "coordinator_planning": False,
    }


def _valid_blocker_evidence(evidence: Mapping[str, Any] | None) -> bool:
    if not evidence or not all(evidence.get(field) for field in BLOCKER_EVIDENCE_FIELDS):
        return False
    return isinstance(evidence["attempted_paths"], Sequence) and not isinstance(evidence["attempted_paths"], str) and isinstance(evidence["unattempted_paths"], Sequence) and not isinstance(evidence["unattempted_paths"], str)


def validate_blocker_evidence_text(text: str) -> bool:
    """Fail closed unless a Roadmap-Job blocker proves path exhaustion."""
    positions = [text.find(heading) for heading in BLOCKER_EVIDENCE_HEADINGS]
    if any(position < 0 for position in positions):
        return False
    ordered = sorted(zip(positions, BLOCKER_EVIDENCE_HEADINGS))
    for index, (position, heading) in enumerate(ordered):
        start = position + len(heading)
        end = ordered[index + 1][0] if index + 1 < len(ordered) else len(text)
        if not text[start:end].strip():
            return False
    return True


def _decision(outer_status: str, action: str, *, checkpoints: list[str] | None = None) -> dict[str, Any]:
    return {
        "outer_status": outer_status,
        "action": action,
        "terminal_ack_required": outer_status in {"COMPLETE", "BLOCKED", "FAILED"},
        "checkpoint_ids": checkpoints or [],
    }


def assess_job_progress(
    execution_scope: str,
    work_units: Sequence[Mapping[str, Any]],
    *,
    blocker_evidence: Mapping[str, Any] | None = None,
    reserved_user_decision: str | None = None,
    reserved_user_decisions: Sequence[str] = (),
    job_complete: bool = False,
) -> dict[str, Any]:
    """Return the single outer lifecycle action justified by internal evidence.

    A `ROADMAP_JOB` retains its outer RUNNING transaction through COMPLETE and
    recoverable BLOCKED_PATH checkpoints.  Only an explicit reserved decision,
    an all-paths-exhausted evidence matrix, or an actual Job conclusion can
    change the outer disposition.
    """
    if execution_scope not in {TASK, ROADMAP_JOB}:
        raise ValueError(f"unknown execution scope: {execution_scope}")
    if reserved_user_decision:
        if reserved_user_decision not in reserved_user_decisions:
            raise ValueError("pending decision is not reserved by the Job envelope")
        return _decision("PENDING", "REQUEST_USER_DECISION")

    checkpoints = [str(unit["work_unit_id"]) for unit in work_units if unit.get("status") == "COMPLETE"]
    blocked_paths = [unit for unit in work_units if unit.get("status") == "BLOCKED_PATH"]
    actionable_paths = [
        path
        for unit in blocked_paths
        for path in unit.get("remaining_authorized_paths", [])
    ]

    if execution_scope == TASK:
        if any(unit.get("status") == "COMPLETE" for unit in work_units):
            return _decision("COMPLETE", "TERMINALIZE", checkpoints=checkpoints)
        if blocked_paths and _valid_blocker_evidence(blocker_evidence):
            return _decision("BLOCKED", "TERMINALIZE", checkpoints=checkpoints)
        return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)

    if actionable_paths:
        return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)
    if blocked_paths and _valid_blocker_evidence(blocker_evidence):
        return _decision("BLOCKED", "TERMINALIZE", checkpoints=checkpoints)
    if job_complete:
        return _decision("COMPLETE", "TERMINALIZE", checkpoints=checkpoints)
    return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Job-scoped blocker evidence package.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    blocker = subparsers.add_parser("validate-blocker")
    blocker.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()

    if args.command == "validate-blocker":
        passed = args.evidence.is_file() and validate_blocker_evidence_text(args.evidence.read_text(encoding="utf-8"))
        print(json.dumps({"status": "PASS" if passed else "FAIL", "evidence": str(args.evidence)}))
        return 0 if passed else 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
