"""Run advisory Jev terminal checkpoints after deterministic Job4.5 filtering."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import numpy as np

from tools.jev_checkpoints import CHECKPOINTS, evaluate_checkpoint, audit_manifest


TASK = "JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930"
ROOT = Path("DATA/derived/job45_integrated_reopen_20260930")
REPORT = Path("RESULTS/JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930.md")
EVIDENCE = [
    REPORT,
    Path("RESULTS/JOB4_5-INTEGRATED-W1-RUN1-SEMANTIC-CLOSURE-20260930.md"),
    ROOT / "integrated_candidate_summary.csv",
    ROOT / "w2_bridge_row_rank_target_order_parity.json",
    ROOT / "w3_ranking_population_truth.csv.gz",
    ROOT / "w4_source_pool_gate_summary.json",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    summary = pd.read_csv(ROOT / "integrated_candidate_summary.csv")
    complete = summary.loc[summary.status.eq("COMPLETED_GUARDS_PASS") & summary.cost_bps.eq(10)]
    if complete.empty or not complete.all_open_cap_invariants_pass.astype(bool).all():
        raise ValueError("NO_DETERMINISTICALLY_GUARDED_CANDIDATE")
    if (complete.maximum_total_actions_per_day > 10).any() or complete.cap_shortfall_sessions.sum():
        raise ValueError("HARD_GUARD_FAILURE")
    maximum = float(complete.compounded_wealth.max())
    top = complete.loc[np.isclose(complete.compounded_wealth, maximum, rtol=0, atol=1e-10)]
    winner = top.loc[top.candidate_id.eq("BRIDGE_K1_V3_MAIN")].iloc[0] if (
        top.candidate_id.eq("BRIDGE_K1_V3_MAIN").any()
    ) else top.iloc[0]
    hashes = {str(path).replace("\\", "/"): digest(path) for path in EVIDENCE}
    facts = {
        "task_id": TASK,
        "guarded_10bps_cells": len(complete),
        "hard_rejections": int(summary.status.eq("REJECTED_HARD_ACTION10_G_LIFECYCLE").sum()),
        "highest_guarded_candidate": str(winner.candidate_id),
        "highest_guarded_terminal_wealth_x": float(winner.compounded_wealth),
        "top_equivalent_candidates": top.candidate_id.tolist(),
        "fixed_v4_unchanged": True,
        "exact_run1_d72_portable": False,
        "strict_activation_source_support": 0,
        "pit_proxy_only": True,
        "uses_2026_outcomes": False,
    }
    named = ("BRIDGE_K1_V3_MAIN", "NO_REPEAT_K1_MAIN", "BRIDGE_SOFT_V3_MAIN",
             "BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY")
    choices = {
        str(row.candidate_id): {"wealth_x_10bps": float(row.compounded_wealth),
                                "hard_guards": "PASS"}
        for row in complete.loc[complete.candidate_id.isin(named)].itertuples()
    }
    if set(choices) != set(named):
        raise ValueError("MISSING_SERIOUS_SURVIVOR_FOR_TRIAGE")
    choices["KEEP_FIXED_V4"] = {"authority": "CANONICAL_RESEARCH_BASELINE_UNCHANGED"}
    choices["NEED_MORE_EVIDENCE"] = {"authority": "USER_RESERVED_SOURCE_OR_EXECUTION_VALIDATION"}
    records = []
    for checkpoint, spec in CHECKPOINTS.items():
        scope = (
            {"bounded_research_choices": choices, "no_automatic_baseline_adoption": True}
            if checkpoint == "CANDIDATE_TRIAGE"
            else {"task_id": TASK, "decision_class": spec["decision_class"],
                  "user_gate_reserved": True}
        )
        records.append(evaluate_checkpoint(
            checkpoint=checkpoint, input_scope=scope,
            evidence_hashes=hashes, deterministic_facts=facts,
        ))
    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "checkpoint_count": len(records),
        "all_eligible_checkpoints_invoked_or_validly_skipped": True,
        "adviser_status": (
            "UNAVAILABLE_CREDENTIALS_NOT_CONFIGURED"
            if all(record.get("failure_class") == "CREDENTIALS_UNAVAILABLE" for record in records)
            else "SEE_CHECKPOINT_RECORDS"
        ),
        "secret_values_logged": False,
        "checkpoints": records,
        "model_readiness": {
            "maturity": "PROMOTION_BLOCKED",
            "alpha_effect_evidence_strength": "Matched historical research-proxy NAV only; no independent forward validation.",
            "cross_year_regime_robustness": "Full 2017-2025 chain and weak/positive year panels are retained; no 2026 outcomes.",
            "strongest_year_dependence": "Strongest-year-excluded geometry and top-code concentration are reported separately.",
            "interaction_coverage_and_unresolved_interactions": "Score ownership, dedup, pool, soft K, G, replacement, repeat, and Exit ablations; exact D72/ADDON identities unavailable.",
            "parameter_neighborhood_stability": "Fixed K controls and 5/10/25-bps serious-survivor costs; no broad parameter-optimum claim.",
            "concentration_utilization_and_structural_side_effects": "Funded holdings, top-code PnL, cash split, G cap and Action10 distributions are measured.",
            "downside_and_mdd_behavior": "Annual return and MDD, including weak years, remain decision caveats.",
            "turnover_cost_and_execution_sensitivity": "Action10 is strict total; research costs assumed and fills/lot sizing uncalibrated.",
            "benchmark_dependence": "Formal 0050 is a research benchmark with known source/execution limitations.",
            "hindsight_and_leakage_risk": "No 2026 outcome or calendar-year live rule; historical selection is not a holdout.",
            "candidate_uniqueness_vs_alternatives": "Highest guarded wealth is ranked within a bounded tested catalog only.",
            "reproducibility_and_lineage_state": "Fixed V4 pin, bridge parity, per-cell source fingerprints, and evidence hashes retained; exact-SHA CI is a terminal gate.",
            "unresolved_material_paths": "Exact Run1 lot identity/ADDON, independent I feed, PIT source certification, calibrated execution and user baseline choice.",
        },
        "data_readiness": {
            "definition_complete": True,
            "reference_complete": True,
            "bytes_present": True,
            "rebuildable": True,
            "replay_verified": True,
            "pit_certified": False,
            "restore_tested": False,
            "source_provenance_integrity": "Original Run1 source SHA, fixed V4 source fingerprint and candidate frame/engine hashes pinned.",
            "decision_time_availability": "Current carrier is historical PIT proxy; no inaccessible I/news feed is imputed.",
            "legacy_engine_or_semantic_incompatibility": "Original accepted-identity D72/D57 cannot be called equivalent to pooled-code current Exit/ADDON.",
            "missing_source_bytes_or_coverage": "Exact accepted identity/lot sidecar and current independent information feed absent.",
            "gap_impact_classification": {
                "exact_D72_ADDON_lot_identity": "MATERIAL_TO_INTERPRETATION",
                "independent_I_feed": "MATERIAL_TO_INTERPRETATION",
                "PIT_and_execution_certification": "BLOCKING_PROMOTION",
                "sealed_2026_holdout": "HARMLESS_FOR_CURRENT_RESEARCH",
            },
        },
        "next_runtime_recommendation": {
            "next_task_type": "USER_AUTHORIZED_RESEARCH_DECISION_OR_SOURCE_VALIDATION_ONLY",
            "gpt_coordinator_model_class": "GPT-6 Sol",
            "gpt_reasoning_level": "High",
            "codex_execution_profile": "High-reasoning semantic/architecture review; deterministic Python for replay and exact hashes.",
            "rationale": "No new Job, Freeze or production authority follows this research envelope.",
            "context_scope": "Use this terminal package and fixed V4 pointers; do not rescan closed branches.",
            "cold_paths_to_avoid": ["prior invalidated replay cleanup", "closed generic G search", "sealed 2026 outcomes"],
            "expected_workload": "Only the user-selected decision or source-certification task, if any.",
            "escalation_condition": "Material authority, source, model adoption or hard-guard change requires an explicit user gate.",
            "jev_start_and_decision_classes": ["TASK_START_CONTEXT", "CANDIDATE_TRIAGE", "NEXT_RUNTIME_RECOMMENDATION"],
            "supporting_evidence_hashes": hashes,
            "advisory_only": True,
        },
        "plausible_next_step": True,
    }
    audit_manifest(manifest)
    destination = ROOT / "jev_lifecycle_checkpoints.json"
    destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(manifest["adviser_status"], len(records))


if __name__ == "__main__":
    main()
