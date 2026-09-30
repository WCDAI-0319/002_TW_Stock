"""Record deterministic, reuse-first work-unit routing for the integrated reopen."""

from __future__ import annotations

import json
from pathlib import Path

from tools.work_unit_router import ReuseHandle, WorkUnit, route_work_unit, routing_manifest


TASK = "JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930"
OUT = Path("DATA/derived/job45_integrated_reopen_20260930/work_unit_routing_manifest.json")


def main() -> None:
    specs = [
        ("W0", "Record routing and reuse", "mechanical", 1, (), None, None),
        ("W1", "Run1 exact semantic transfer", "cross_module_transfer", 3, (),
         "/root/run1_semantic_transfer", "run1_semantics"),
        ("W2", "I/M ownership and dedup architecture", "architecture", 3, ("W1",), None, None),
        ("W3", "Score and capital-add attribution", "hard_causal", 3, ("W2",), None, None),
        ("W4", "Dual-pool same-wallet selection", "architecture", 3, ("W3",),
         "/root/dynamic_k_capacity", "portfolio_architecture"),
        ("W5", "Dynamic K, G, portfolio quality", "architecture", 4, ("W4",),
         "/root/dynamic_k_capacity", "portfolio_architecture"),
        ("W6", "Exit, replacement, add and rebalance", "hard_causal", 4, ("W1", "W3", "W5"), None, None),
        ("W7", "Integrated replay, robustness and review", "terminal_integration", 5,
         ("W2", "W3", "W4", "W5", "W6"), "/root/cagr_gap_attribution", "replay_attribution"),
    ]
    decisions = []
    for unit_id, goal, task_type, depth, dependencies, handle, domain in specs:
        unit = WorkUnit(
            work_unit_id=unit_id, parent_task_id=TASK, goal=goal, task_type=task_type,
            interaction_depth=depth, semantic_ambiguity=unit_id not in {"W0", "W7"},
            governance_risk=unit_id in {"W2", "W7"}, dependencies=dependencies,
            lineage="JOB4_5_RUN1_DSM_INTEGRATED" if handle else "JOB4_5_INTEGRATED_OUTER_OWNER",
            domain=domain or "outer_writer", scope_paths=(f"W{unit_id[1:]}",),
        )
        if handle:
            decision = route_work_unit(
                unit, handles=(ReuseHandle(handle, unit.lineage, unit.domain),)
            )
            decision["actual_assignment_scope"] = "READ_ONLY_REUSED_AGENT; OUTER_WRITER_RETAINS_ALL_MUTATION"
        else:
            decision = route_work_unit(unit, continuing_owner_handle="/root")
            decision["actual_assignment_scope"] = "OUTER_WRITER"
        decision["runtime_attestation"] = (
            "Router recommendation only; no runtime model switch is claimed."
        )
        decisions.append(decision)
    manifest = routing_manifest(TASK, decisions)
    manifest["status"] = "ACTIVE"
    manifest["actual_reused_agents"] = [
        "/root/run1_semantic_transfer", "/root/dynamic_k_capacity", "/root/cagr_gap_attribution"
    ]
    manifest["new_agent_count"] = 0
    manifest["outer_writer"] = "/root"
    manifest["uses_2026_outcomes"] = False
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
