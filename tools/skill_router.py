"""Deterministic skill routing and architecture-review lifecycle helpers."""

from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


class RoutingError(ValueError):
    """Raised when an explicit dispatch route cannot be resolved safely."""


@dataclass(frozen=True)
class ResolvedSkill:
    name: str
    record: str
    source: str


@dataclass(frozen=True)
class ArchitectureGate:
    required: bool
    due: bool
    reasons: list[str]
    review_jobs_required: int


def _parse_time(value: str | None) -> datetime | None:
    if value is None:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise RoutingError("architecture review time must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _format_time(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def read_metadata(path: Path) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            break
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key and key.replace("_", "").isalnum():
            metadata[key] = value.strip()
    return metadata


def load_policy(path: Path) -> dict[str, Any]:
    policy = json.loads(path.read_text(encoding="utf-8"))
    if policy.get("schema_version") != 1:
        raise RoutingError("unsupported skill-routing policy schema")
    if not isinstance(policy.get("task_classes"), dict):
        raise RoutingError("skill-routing policy has no task_classes map")
    return policy


def load_state(path: Path) -> dict[str, Any]:
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("schema_version") not in {1, 2}:
        raise RoutingError("unsupported architecture-review state schema")
    required = {
        "last_architecture_review_at",
        "qualifying_dispatch_count_since_review",
        "counted_task_ids_since_review",
        "last_reviewed_roadmap_phase",
        "last_architecture_review_task_id",
        "last_architecture_review_main_sha",
    }
    missing = sorted(required - set(state))
    if missing:
        raise RoutingError("architecture-review state missing: " + ", ".join(missing))
    if state["schema_version"] == 1:
        state.update({"architecture_review_due": False, "architecture_review_due_reasons": [], "architecture_review_due_at": None})
        state["schema_version"] = 2
    if not isinstance(state.get("architecture_review_due"), bool) or not isinstance(state.get("architecture_review_due_reasons"), list):
        raise RoutingError("architecture-review due state is invalid")
    return state


def write_state(path: Path, state: dict[str, Any]) -> None:
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def validate_roadmap_phase(roadmap_path: Path, phase: str) -> None:
    match = re.fullmatch(r"JOB([0-9]+)(?:_([0-9]+))?", phase)
    if not match:
        raise RoutingError("mainline_job is not a stable ROADMAP phase identifier")
    roadmap_job = match.group(1)
    if match.group(2) is not None:
        roadmap_job += "." + match.group(2)
    heading = re.compile(rf"^## Job {re.escape(roadmap_job)}(?:\s|$)", re.MULTILINE)
    if not roadmap_path.is_file() or not heading.search(roadmap_path.read_text(encoding="utf-8")):
        raise RoutingError(f"ROADMAP does not expose stable phase heading for {phase}")


def _entries(value: str | None) -> list[str]:
    return [entry.strip() for entry in (value or "").split(",") if entry.strip()]


def _skill_name(token: str) -> str:
    if token.startswith("global:"):
        return token.removeprefix("global:")
    return Path(token).parent.name


def _resolve_one(token: str, project_root: Path, global_skills_root: Path) -> ResolvedSkill:
    if token.startswith("global:"):
        name = token.removeprefix("global:")
        if not name or any(char in name for char in "/\\"):
            raise RoutingError(f"invalid global skill reference: {token}")
        local = project_root / "SKILLS" / name / "SKILL.md"
        global_path = global_skills_root / name / "SKILL.md"
        if local.is_file():
            return ResolvedSkill(name, f"SKILLS/{name}/SKILL.md", "project_local_precedence")
        if not global_path.is_file():
            raise RoutingError(f"required global skill not found: {name}")
        return ResolvedSkill(name, f"global:{name}", "global")

    relative = token.removeprefix("project:")
    candidate = project_root / relative
    if not relative.startswith("SKILLS/") or not candidate.is_file():
        raise RoutingError(f"required project skill not found: {token}")
    return ResolvedSkill(_skill_name(relative), relative.replace("\\", "/"), "project")


def resolve_skill_chain(
    metadata: dict[str, str], policy: dict[str, Any], project_root: Path, global_skills_root: Path
) -> list[ResolvedSkill]:
    task_class = metadata.get("task_class")
    routes = policy["task_classes"]
    if task_class not in routes:
        raise RoutingError("task_class must be one of: " + ", ".join(sorted(routes)))
    route_class = metadata.get("skill_route_override", task_class)
    if route_class not in routes:
        raise RoutingError("skill_route_override is not a known task_class")

    # A declared project procedure is the domain owner; global skills are
    # supporting methods. Coordinator planning is deliberately absent from
    # policy routes and therefore cannot become an executor-side HITL flow.
    declared = _entries(metadata.get("required_skills")) + _entries(metadata.get("use_skills"))
    project_declared = [token for token in declared if not token.startswith("global:")]
    global_declared = [token for token in declared if token.startswith("global:")]
    tokens = list(policy.get("project_primary_skills", {}).get(task_class, []))
    tokens.extend(project_declared)
    tokens.extend(routes[route_class])
    tokens.extend(global_declared)
    tokens.extend(_entries(metadata.get("additional_skills")))

    resolved: list[ResolvedSkill] = []
    seen: set[str] = set()
    for token in tokens:
        skill = _resolve_one(token, project_root, global_skills_root)
        if skill.name not in seen:
            resolved.append(skill)
            seen.add(skill.name)
    return resolved


def evaluate_architecture_gate(
    state: dict[str, Any], roadmap_phase: str, task_class: str, now: datetime, task_id: str | None = None,
    policy: dict[str, Any] | None = None,
) -> ArchitectureGate:
    review = (policy or {"architecture_review": {"calendar_days": 7, "qualifying_dispatches": 50}})["architecture_review"]
    if task_class == "architecture_review":
        return ArchitectureGate(False, False, [], 0)

    reasons: list[str] = []
    last_review = _parse_time(state["last_architecture_review_at"])
    if last_review is None:
        reasons.append("unreviewed_baseline")
    elif now.astimezone(timezone.utc) - last_review >= timedelta(days=review["calendar_days"]):
        reasons.append("calendar_age")

    counted = set(state["counted_task_ids_since_review"])
    prospective_count = state["qualifying_dispatch_count_since_review"]
    if not task_id or task_id not in counted:
        prospective_count += 1
    if prospective_count >= review["qualifying_dispatches"]:
        reasons.append("dispatch_count")

    last_phase = state["last_reviewed_roadmap_phase"]
    if last_phase is not None and last_phase != roadmap_phase:
        reasons.append("roadmap_phase")

    return ArchitectureGate(False, bool(reasons), reasons, 0)


def describe_review_completion(
    state: dict[str, Any], metadata: dict[str, str], terminal_status: str, roadmap_phase: str, now: datetime,
    policy: dict[str, Any] | None = None,
) -> dict[str, Any]:
    review = (policy or {"architecture_review": {"review_mode": "review_only", "next_job_plan_policy": "separate_dispatch_with_user_authorization"}})["architecture_review"]
    return {
        "mode": review["review_mode"],
        "terminal_status": terminal_status,
        "task_id": metadata.get("task_id"),
        "roadmap_phase": roadmap_phase,
        "automatic_refactor_actions": [],
        "next_job_plan_policy": review["next_job_plan_policy"],
        "completed_at": _format_time(now),
    }


def apply_terminal_transition(
    state: dict[str, Any], metadata: dict[str, str], terminal_status: str, roadmap_phase: str, now: datetime,
    policy: dict[str, Any] | None = None, due_reasons: list[str] | None = None,
) -> dict[str, Any]:
    task_id = metadata.get("task_id")
    if not task_id:
        raise RoutingError("terminal transition requires task_id")
    task_class = metadata.get("task_class")
    # A governance boundary may include and bind its required read-only review.
    # Its recorded pre-lock triggers are then consumed by that same completed review.
    if (terminal_status == "COMPLETE" and state["last_architecture_review_task_id"] == task_id
        and state["last_architecture_review_main_sha"]
        and state["last_reviewed_roadmap_phase"] == roadmap_phase
        and state["qualifying_dispatch_count_since_review"] == 0
        and state["counted_task_ids_since_review"] == []):
        return state
    if task_class == "architecture_review" and terminal_status == "COMPLETE":
        if (
            state["last_architecture_review_task_id"] == task_id
            and state["qualifying_dispatch_count_since_review"] == 0
            and state["counted_task_ids_since_review"] == []
            and state["last_architecture_review_main_sha"]
        ):
            return state
        state["last_architecture_review_at"] = _format_time(now)
        state["qualifying_dispatch_count_since_review"] = 0
        state["counted_task_ids_since_review"] = []
        state["last_reviewed_roadmap_phase"] = roadmap_phase
        state["last_architecture_review_task_id"] = task_id
        state["last_architecture_review_main_sha"] = None
        state["architecture_review_due"] = False
        state["architecture_review_due_reasons"] = []
        state["architecture_review_due_at"] = None
        return state

    counted = list(state["counted_task_ids_since_review"])
    if task_id not in counted:
        counted.append(task_id)
        state["counted_task_ids_since_review"] = counted
        state["qualifying_dispatch_count_since_review"] = len(counted)
    if due_reasons:
        prior = set(state["architecture_review_due_reasons"])
        updated_reasons = prior | set(due_reasons)
        if not state["architecture_review_due"] or updated_reasons != prior:
            state["architecture_review_due_reasons"] = sorted(updated_reasons)
            state["architecture_review_due"] = True
            state["architecture_review_due_at"] = _format_time(now)
    return state


def bind_review_main_sha(state: dict[str, Any], task_id: str, main_sha: str) -> dict[str, Any]:
    if state["last_architecture_review_task_id"] != task_id:
        raise RoutingError("review SHA can only bind the recorded completed review")
    if len(main_sha) != 40:
        raise RoutingError("review main SHA must be a full 40-character SHA")
    state["last_architecture_review_main_sha"] = main_sha
    return state


def _global_root(argument: str | None) -> Path:
    if argument:
        return Path(argument)
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "skills"


def _command_resolve(args: argparse.Namespace) -> dict[str, Any]:
    policy = load_policy(Path(args.policy))
    metadata = read_metadata(Path(args.input))
    state = load_state(Path(args.state))
    now = _parse_time(args.now) or datetime.now(timezone.utc)
    if args.roadmap:
        validate_roadmap_phase(Path(args.roadmap), metadata["mainline_job"])
    chain = resolve_skill_chain(metadata, policy, Path(args.project_root), _global_root(args.global_skills_root))
    gate = evaluate_architecture_gate(
        state, metadata["mainline_job"], metadata["task_class"], now, metadata.get("task_id"), policy
    )
    return {
        "task_class": metadata["task_class"],
        "resolved_skill_chain": [item.record for item in chain],
        "resolved_skill_sources": [asdict(item) for item in chain],
        "governance_stage_bundle": policy.get("governance_skill_bundles", {}).get(metadata["task_class"], []),
        "architecture_review_gate": asdict(gate),
    }


def _command_terminal(args: argparse.Namespace) -> dict[str, Any]:
    policy = load_policy(Path(args.policy))
    state_path = Path(args.state)
    state = load_state(state_path)
    metadata = read_metadata(Path(args.input))
    now = _parse_time(args.now) or datetime.now(timezone.utc)
    due_reasons = [reason for reason in (args.due_reasons or "").split(",") if reason]
    updated = apply_terminal_transition(state, metadata, args.status, metadata["mainline_job"], now, policy, due_reasons)
    write_state(state_path, updated)
    return {
        "review_completed": metadata.get("task_class") == "architecture_review" and args.status == "COMPLETE",
        "review_completion": describe_review_completion(updated, metadata, args.status, metadata["mainline_job"], now, policy),
    }


def _command_bind_review_sha(args: argparse.Namespace) -> dict[str, Any]:
    state_path = Path(args.state)
    state = bind_review_main_sha(load_state(state_path), args.task_id, args.main_sha)
    write_state(state_path, state)
    return {"bound": True, "task_id": args.task_id, "main_sha": args.main_sha}


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    resolve = subparsers.add_parser("resolve")
    resolve.add_argument("--input", required=True)
    resolve.add_argument("--policy", required=True)
    resolve.add_argument("--state", required=True)
    resolve.add_argument("--project-root", required=True)
    resolve.add_argument("--global-skills-root")
    resolve.add_argument("--roadmap")
    resolve.add_argument("--now")
    terminal = subparsers.add_parser("terminal")
    terminal.add_argument("--input", required=True)
    terminal.add_argument("--policy", required=True)
    terminal.add_argument("--state", required=True)
    terminal.add_argument("--status", required=True, choices=["COMPLETE", "BLOCKED", "FAILED"])
    terminal.add_argument("--due-reasons", default="")
    terminal.add_argument("--now")
    bind = subparsers.add_parser("bind-review-sha")
    bind.add_argument("--state", required=True)
    bind.add_argument("--task-id", required=True)
    bind.add_argument("--main-sha", required=True)
    args = parser.parse_args()
    try:
        if args.command == "resolve":
            payload = _command_resolve(args)
        elif args.command == "terminal":
            payload = _command_terminal(args)
        else:
            payload = _command_bind_review_sha(args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "FAIL", "reason": str(error)}))
        return 2
    print(json.dumps(payload, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
