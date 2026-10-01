"""Check the machine routing projection against its sole Markdown authority."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


class ProjectionError(ValueError):
    pass


def canonical_contract(policy_text: str) -> tuple[dict, str]:
    blocks = re.findall(r"```workflow-routing-projection\s*\n(.*?)\n```", policy_text, re.DOTALL)
    if len(blocks) != 1:
        raise ProjectionError("WORKSPACE_POLICY must contain one routing projection block")
    payload = json.loads(blocks[0])
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return payload, hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify(root: Path) -> dict:
    policy_path = root / "CENTRAL" / "WORKSPACE_POLICY.md"
    routing_path = root / "CENTRAL" / "SKILL_ROUTING_POLICY.json"
    contract, digest = canonical_contract(policy_path.read_text(encoding="utf-8"))
    routing = json.loads(routing_path.read_text(encoding="utf-8"))
    projection = routing.get("workflow_projection", {})
    if projection.get("source") != "CENTRAL/WORKSPACE_POLICY.md" or projection.get("sha256") != digest:
        raise ProjectionError("workflow-routing projection fingerprint drift")
    if projection.get("contract") != contract:
        raise ProjectionError("workflow-routing projection content drift")
    if routing.get("work_unit_routing", {}).get("profiles_low_to_high") != contract["automatic_profiles"]:
        raise ProjectionError("automatic runtime profiles drift")
    if routing.get("work_unit_routing", {}).get("nonautomatic_profiles") != contract["nonautomatic_profiles"]:
        raise ProjectionError("nonautomatic runtime profiles drift")
    unit_routing = routing.get("work_unit_routing", {})
    for key in ("automatic_ceiling", "runtime_mapping", "task_floors", "manual_authorization_scope"):
        if unit_routing.get(key) != contract.get(key):
            raise ProjectionError(key + " projection drift")
    try:
        from tools.work_unit_router import PROFILES, NON_AUTOMATIC, PROFILE_DETAILS, TASK_FLOORS
    except ModuleNotFoundError:
        from work_unit_router import PROFILES, NON_AUTOMATIC, PROFILE_DETAILS, TASK_FLOORS
    if (list(PROFILES) != contract["automatic_profiles"] or list(NON_AUTOMATIC) != contract["nonautomatic_profiles"]
            or {k: list(v) for k, v in PROFILE_DETAILS.items()} != contract["runtime_mapping"]
            or TASK_FLOORS != contract["task_floors"] or PROFILES[-1] != contract["automatic_ceiling"]):
        raise ProjectionError("runtime implementation drift")
    if routing.get("governance_skill_bundles") != contract["skill_bundles"]:
        raise ProjectionError("governance skill bundles drift")
    if routing.get("jev_advisory", {}).get("delegation_levels") != contract["jev_delegation"]:
        raise ProjectionError("Jev delegation levels drift")
    if routing.get("reserved_gates") != contract["reserved_gates"]:
        raise ProjectionError("reserved decision gates drift")
    if routing.get('continuation') != contract.get('continuation'):
        raise ProjectionError('same-Job continuation projection drift')
    return {"status": "PASS", "source_sha256": digest}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.repo)))
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)}))
        raise SystemExit(2)
