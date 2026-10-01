"""Fail closed on an active Job Contract without a decision envelope."""

from __future__ import annotations

import json
from pathlib import Path


REQUIRED = {"scenario", "classification", "actor", "permitted_scope", "guards", "evidence", "rollback", "escalation"}
CLASSES = {"PREAUTHORIZED", "PREAUTHORIZED_WITH_GUARDS", "RESERVED_USER_DECISION"}
LEGACY_CORE_RESERVED = {"freeze_or_production", "job_transition", "2026_outcomes", "hard_guard_relaxation",
                 "new_paid_access_or_credential", "unique_evidence_deletion", "irreversible_action",
                  "unresolved_material_strategy_choice", "ASTRA_HIGH", "ASTRA_XHIGH", "ASTRA_MAX", "PRO"}
LEGACY_CORE_RESERVED |= {'primary_kpi_change','g_material_defense_tradeoff','job_floor_after_exhaustion',
                  'annual_deficit_after_exhaustion','jackpot_material_tradeoff'}


def current_reserved(root=None):
    try:
        from tools.runtime_levels import routing_settings
    except ModuleNotFoundError:
        from runtime_levels import routing_settings
    settings=routing_settings(root) if root else routing_settings()
    return set(settings['contract']['reserved_gates']) | set(settings['manual'])


# Compatibility export is derived. Historical envelope validation uses its
# frozen legacy set; current schema3 authority always comes from checked owners.
CORE_RESERVED = current_reserved()


def audit(contract: dict, root: Path | None = None) -> None:
    if contract.get('schema_version') == 3:
        if root is None:
            raise ValueError('thin contract requires composed canonical authority')
        try:
            from tools.job_authority import load_effective_authority
        except ModuleNotFoundError:
            from job_authority import load_effective_authority
        authority=load_effective_authority(root)
        if authority['pointer'] != contract:
            raise ValueError('supplied thin pointer differs from canonical authority')
        return
    envelope = contract if contract.get("status") == "ACTIVE" else contract.get("governance_reopen", {})
    if envelope.get("status") != "ACTIVE":
        return
    inventory = envelope.get("scenario_inventory")
    if not isinstance(inventory, list) or not inventory:
        raise ValueError("active Job Contract lacks scenario_inventory")
    seen = set()
    for row in inventory:
        if not isinstance(row, dict) or REQUIRED - row.keys():
            raise ValueError("scenario row lacks required decision fields")
        if row["classification"] not in CLASSES or not all(row[key] for key in REQUIRED):
            raise ValueError("scenario row has invalid classification or empty decision field")
        if row["scenario"] in seen:
            raise ValueError("duplicate scenario")
        seen.add(row["scenario"])
    if not any(row["classification"] == "RESERVED_USER_DECISION" for row in inventory):
        raise ValueError("active Job Contract lacks reserved user gate")
    reserved = envelope.get("reserved_gates")
    expected = CORE_RESERVED if root is None else LEGACY_CORE_RESERVED
    if not isinstance(reserved, list) or expected - set(reserved):
        raise ValueError("active Job Contract lacks protected reserved_gates")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--contract", type=Path, default=Path(__file__).resolve().parents[1] / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json")
    args = parser.parse_args()
    try:
        routing_path = args.contract.parent / "SKILL_ROUTING_POLICY.json"
        if routing_path.is_file():
            routing = json.loads(routing_path.read_text(encoding="utf-8"))
            if set(routing.get("reserved_gates", [])) != current_reserved(args.contract.parent.parent):
                raise ValueError("reserved-gate checker and workflow projection drift")
        audit(json.loads(args.contract.read_text(encoding="utf-8")),args.contract.parent.parent)
        print('{"status":"PASS"}')
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "reason": str(exc)}))
        raise SystemExit(2)
