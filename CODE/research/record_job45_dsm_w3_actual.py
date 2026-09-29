"""Bind the terminal reviewer route and observed agent/replay operation counts."""
from __future__ import annotations

import json
from pathlib import Path

from tools.work_unit_router import WorkUnit, route_work_unit, routing_manifest


ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
MANIFEST = ROOT / "work_unit_routing_manifest.json"
TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"


def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    decisions = [row for row in data["work_units"] if row["work_unit_id"] not in {"TERMINAL_REVIEW", "TERMINAL_GOVERNANCE_REVIEW"}]
    route = route_work_unit(
        WorkUnit(work_unit_id="TERMINAL_REVIEW", parent_task_id=TASK,
                 goal="Independent semantic/adversarial terminal review of W1/W1.5/W2 and registry contradiction",
                 task_type="terminal_integration", complexity="architecture",
                 semantic_ambiguity=True, interaction_depth=3,
                 governance_risk=True, evidence_conflict=True,
                 dependencies=("W1D", "W1.5", "W2D"),
                 lineage=TASK, domain="INDEPENDENT_TERMINAL_REVIEW",
                 scope_paths=(
                     "DATA/derived/job45_dsm_reopen_20260929/registry_reopen_review_request.json",
                     "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json",
                     "RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md",
                 )),
        new_agent_reason="independent_review",
        baton_pointer=(ROOT / "registry_reopen_review_request.json").as_posix(),
        evidence_hashes={},
    )
    route["assigned_owner"] = "/root/terminal_independent_reviewer"
    route["assignment_kind"] = "new_independent_reviewer"
    decisions.append(route)
    governance_route = route_work_unit(
        WorkUnit(work_unit_id="TERMINAL_GOVERNANCE_REVIEW", parent_task_id=TASK,
                 goal="Independent governance and non-regression review of the terminal registry correction",
                 task_type="terminal_integration", complexity="architecture",
                 semantic_ambiguity=True, interaction_depth=3,
                 governance_risk=True, evidence_conflict=True,
                 dependencies=("W1D", "W1.5", "W2D"),
                 lineage=TASK, domain="INDEPENDENT_GOVERNANCE_REVIEW",
                 scope_paths=(
                     "DATA/derived/job45_dsm_reopen_20260929/registry_reopen_review_request.json",
                     "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json",
                     "RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md",
                 )),
        new_agent_reason="independent_review",
        baton_pointer=(ROOT / "registry_reopen_review_request.json").as_posix(),
        evidence_hashes={},
    )
    governance_route["assigned_owner"] = "/root/terminal_governance_reviewer"
    governance_route["assignment_kind"] = "new_independent_reviewer"
    decisions.append(governance_route)
    refreshed = routing_manifest(TASK, decisions)
    refreshed["stats"].update({
        "reuse_attempted_count": 1,
        "reuse_failed_count": 1,
        "successful_reuse_count": 0,
        "compact_baton_count": 1,
        "independent_review_agent_count": 2,
        "completed_W1_primary_cell_count": 20,
        "completed_W2_10bps_candidate_and_reference_count": 21,
        "completed_W2_cost_sensitivity_cell_count": 6,
        "actual_Luna_model_agent_turn_count": 0,
    })
    refreshed["actual_execution"] = {
        "outer_coordinator": "/root",
        "outer_coordinator_model": "GPT-6 Sol, High-or-above",
        "single_writer_and_single_do_job_lock": True,
        "new_agent_handles": [
            "/root/w3_router", "/root/w1_run1_fidelity", "/root/w1_concentration",
            "/root/w15_weak_year_causes", "/root/terminal_independent_reviewer",
            "/root/terminal_governance_reviewer",
        ],
        "reuse_attempt": "One same-lineage native followup returned agent thread limit reached; prior handles subsequently unavailable; W1.5 received a compact exact-pointer baton.",
        "w2_fixed_replay_execution": "Deterministic Python processes under GPT-6 Sol coordinator; Luna was a lawful floor, not an actually spawned model turn.",
        "terminal_review_model": "GPT-6 Sol / High",
        "unmeasured_context_bytes": None,
        "jev_status": "Unavailable credentials; each route used deterministic floor and no low-tier downgrade occurred for architecture or causal judgment.",
    }
    MANIFEST.write_text(json.dumps(refreshed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(refreshed["stats"])


if __name__ == "__main__":
    main()
