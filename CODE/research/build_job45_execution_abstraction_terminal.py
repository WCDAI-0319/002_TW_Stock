"""Build Job4.5 research-abstraction lifecycle and terminal manifests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from tools.jev_checkpoints import (
    CHECKPOINTS,
    DATA_READINESS_FIELDS,
    MODEL_READINESS_FIELDS,
    NEXT_RUNTIME_FIELDS,
    audit_manifest,
    evaluate_checkpoint,
)
from tools.research_conclusion_regression_audit import registry_digest


ROOT = Path("DATA/derived/job45_execution_abstraction_20260929")
TASK = "JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929"
RESULT = Path("RESULTS/JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929.md")
TERMINAL_STATE = "JOB4_5_RESEARCH_PARETO_FINALISTS__AWAITING_USER_FREEZE_DECISION"
MODEL_MATURITY = "RESEARCH_CANDIDATE"
GAP_IMPACT_CLASSIFICATION = {
    "historical_execution_time_liquidity": "MATERIAL_TO_INTERPRETATION",
    "calibrated_cost_slippage": "MATERIAL_TO_INTERPRETATION",
    "integer_or_board_lot_routing": "HARMLESS_FOR_CURRENT_RESEARCH",
    "2026_outcomes": "HARMLESS_FOR_CURRENT_RESEARCH",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    evidence_paths = [
        ROOT / "research_guard_matrix.csv",
        ROOT / "cost_robustness_matrix.csv",
        ROOT / "pareto_finalists.csv",
        ROOT / "matched_cost10_deltas.csv",
        ROOT / "yearly_robustness_matrix.csv",
        ROOT / "research_execution_manifest.json",
        ROOT / "prior_evidence_review.md",
        ROOT / "independent_semantic_review.md",
        ROOT / "semantic_review_record.json",
        ROOT / "terminal_metadata_reconciliation.md",
        ROOT / "registry_reopen_review.json",
        ROOT / "rule_audit.md",
        ROOT / "workspace_hygiene.md",
        RESULT,
    ]
    missing = [str(path) for path in evidence_paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing terminal inputs: " + ", ".join(missing))

    cells = pd.read_csv(ROOT / "research_guard_matrix.csv")
    families = pd.read_csv(ROOT / "cost_robustness_matrix.csv")
    pareto = pd.read_csv(ROOT / "pareto_finalists.csv")
    yearly = pd.read_csv(ROOT / "yearly_robustness_matrix.csv")
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))
    registry_sha = registry_digest(registry)
    review_record_path = ROOT / "semantic_review_record.json"
    review_record = json.loads(review_record_path.read_text(encoding="utf-8"))
    if len(cells) != 33 or len(families) != 11 or not bool(families.cost_family_complete.all()):
        raise ValueError("INCOMPLETE_11_BY_3_COST_ENVELOPE")
    if not bool(cells.research_candidate_eligible.all()):
        raise ValueError("RESEARCH_GUARD_FAILURE")
    if sorted(yearly.year.unique().tolist()) != list(range(2017, 2026)):
        raise ValueError("INCOMPLETE_2017_2025_YEARLY_RESET")
    if "BAND05" in set(pareto.candidate_id) or len(pareto) != 10:
        raise ValueError("UNEXPECTED_STRICT_PARETO_SET")

    exact10 = cells.loc[cells.candidate_id.eq("EXACT_COST10")].iloc[0]
    band10 = families.loc[families.candidate_id.eq("BAND10")].iloc[0]
    opportunistic = families.loc[families.candidate_id.eq("BUDGET100_OPPORTUNISTIC")].iloc[0]
    evidence = {str(path).replace("\\", "/"): sha(path) for path in evidence_paths[:-1]}
    facts = {
        "task_id": TASK,
        "fixed_research_target": "JOB4_RESEARCH_BASELINE_V4",
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "candidate_families": len(families),
        "matched_cost_cells": len(cells),
        "pareto_finalists": pareto.candidate_id.tolist(),
        "dominated_candidates": ["BAND05"],
        "all_g_and_accounting_guards_pass": bool(cells.g_and_accounting_guard_pass.all()),
        "g_guard_semantics": "OPEN_TRADABLE_CAP_WITH_INHERITED_LOCKED_UNTRADABLE_EXCEPTION",
        "maximum_locked_cap_excess_ntd": float(cells.maximum_locked_cap_excess_ntd.max()),
        "exact_cost10_geo": float(exact10.geo_2018_2025),
        "band10_mean_annual_actions": float(band10.mean_annual_actions),
        "opportunistic_min_cost_geo": float(opportunistic.min_cost_geo),
        "liquidity_is_hard_research_gate": False,
        "costs_are_calibrated_realized": False,
        "freeze_or_production_authorized": False,
        "year_2026_outcomes_accessed": False,
    }
    choices = {
        "EXACT_RETURN_AND_TRACKING": "Prefer exact-target return and target fidelity with much larger action burden.",
        "BAND10_ACTION_AND_DOWNSIDE": "Prefer the lowest action burden and strongest downside profile with larger tracking error.",
        "BUDGET_ERROR_BALANCE": "Prefer a bounded error-priority balance across return, actions, turnover and tracking.",
        "TRACK_B_ADD_REDUCE": "Prefer one of the separately labeled Add/Reduce tradeoffs.",
        "RETAIN_PARETO": "Do not Freeze until the user supplies a preference over the measured objectives.",
    }
    invoked = {
        "TASK_START_CONTEXT",
        "MULTI_PATH_NEXT_ACTION",
        "MODEL_READINESS",
        "DATA_READINESS",
        "INTERACTION_REVIEW",
        "TERMINAL_UNRESOLVED_RISK",
        "NEXT_RUNTIME_RECOMMENDATION",
    }
    checkpoints = [
        evaluate_checkpoint(
            checkpoint=checkpoint,
            input_scope={
                "question": "Rank the measured Job4.5 research Pareto tradeoffs without inventing a Freeze predicate.",
                "choices": choices,
                "scope": "Fixed V4 research only; no production, Job5/6 or 2026 outcomes",
            },
            evidence_hashes=evidence,
            deterministic_facts=facts,
            skip_reason=None if checkpoint in invoked else "no_meaningful_decision",
        )
        for checkpoint in CHECKPOINTS
    ]

    model = {field: "NOT_ESTABLISHED" for field in MODEL_READINESS_FIELDS}
    model.update({
        "maturity": MODEL_MATURITY,
        "alpha_effect_evidence_strength": "Fixed V4 target preserved; Job4.5 changes only research execution efficiency and labeled Add/Reduce ordering",
        "cross_year_regime_robustness": "All 33 cells replayed as independent 2017-2025 YEARLY_RESET cohorts",
        "strongest_year_dependence": "Leave-one-year-out minimum geometric return recorded for every complete family; no strongest-year selection",
        "interaction_coverage_and_unresolved_interactions": "Track A exact/band/budget neighborhoods and matched Track B event, conviction, deterioration, profit-harvest and integrated ordering completed",
        "parameter_neighborhood_stability": "Band 5/10 and action-budget 50/100/200 neighborhoods measured; BAND05 strictly dominated after complete cost replay",
        "concentration_utilization_and_structural_side_effects": "Shared cash, G open/tradable cap, inherited locked/untradable exception, RED zero-new-deployment and no leverage retained; maximum locked cap excess is disclosed and target-tracking cost is explicit",
        "downside_and_mdd_behavior": "Worst annual return and MDD included in strict Pareto objectives and 2017-2025 matrices",
        "turnover_cost_and_execution_sensitivity": "5/10/25-bps assumed cost family complete; daily liquidity remains diagnostic and no realized fill claim is made",
        "benchmark_dependence": "Fixed V4 and formal benchmark fields preserved; no benchmark-tuned terminal predicate introduced",
        "hindsight_and_leakage_risk": "No 2026 outcomes and no same-session final liquidity promoted to a live rule",
        "candidate_uniqueness_vs_alternatives": "No unique winner under strict multi-objective dominance; ten genuine Pareto finalists remain",
        "reproducibility_and_lineage_state": "Runner, summarizer, 33 fingerprints, yearly outputs, matched deltas and manifests are retained and hashed",
        "unresolved_material_paths": "User preference for Freeze; production broker routing, capacity and calibrated costs remain outside research scope",
    })
    data = {field: "NOT_CERTIFIED" for field in DATA_READINESS_FIELDS}
    data.update({
        "definition_complete": "Research abstraction, guards, costs, tracks and Pareto objectives are explicit",
        "reference_complete": "Fixed V4 target and lawful retained 2017-2025 inputs are pinned",
        "bytes_present": "All 33 replay cells, fingerprints, annual metrics, NAV/event evidence and aggregate matrices are present",
        "rebuildable": "Module runners and deterministic fingerprints are retained",
        "replay_verified": "33/33 cells complete; 2017-2025 YEARLY_RESET and G/accounting checks pass",
        "pit_certified": False,
        "restore_tested": True,
        "source_provenance_integrity": "Inherited fixed-V4 PIT proxy sources preserved; no paid/order-book source required for this research abstraction",
        "decision_time_availability": "Existing lawful decision-time research inputs retained; exact realized capacity intentionally external",
        "legacy_engine_or_semantic_incompatibility": "Resolved for research by explicit continuous fractional-equivalent accounting; production routing remains separate",
        "missing_source_bytes_or_coverage": "No research-blocking source gap; execution-time order-book and calibrated cost bytes remain production-only unknowns",
        "gap_impact_classification": GAP_IMPACT_CLASSIFICATION,
    })
    runtime = {field: "N/A" for field in NEXT_RUNTIME_FIELDS}
    runtime.update({
        "next_task_type": "USER_FREEZE_DECISION_ON_JOB4_5_RESEARCH_PARETO_FINALISTS",
        "gpt_coordinator_model_class": "GPT-6 Astra",
        "gpt_reasoning_level": "high",
        "codex_execution_profile": "Astra/high for preference-sensitive Pareto review and exact governance transition",
        "rationale": "Research is complete but strict dominance does not identify one winner; the remaining choice is an explicit user utility/Freeze decision",
        "context_scope": "Terminal result, Pareto matrix, matched deltas, cost robustness and Jev lifecycle checkpoints",
        "cold_paths_to_avoid": "Closed Job3/Job4 alpha research, paid source acquisition, 2026 outcomes and unapproved production execution",
        "expected_workload": "Choose a finalist or retain the set, record the preference predicate, and only then perform any separately authorized Freeze",
        "escalation_condition": "Any production promotion, broker routing, hard capacity guard, calibrated source intake, Job5/6 or 2026 access",
        "jev_start_and_decision_classes": "TASK_START_CONTEXT, MULTI_PATH_NEXT_ACTION, MODEL_READINESS, DATA_READINESS, INTERACTION_REVIEW, TERMINAL_UNRESOLVED_RISK and NEXT_RUNTIME_RECOMMENDATION",
        "supporting_evidence_hashes": evidence,
        "advisory_only": True,
    })
    lifecycle = {
        "schema_version": 1,
        "task_id": TASK,
        "checkpoints": checkpoints,
        "model_readiness": model,
        "data_readiness": data,
        "plausible_next_step": True,
        "next_runtime_recommendation": runtime,
        "deterministic_facts": facts,
        "jev_availability": "INVOKED_IF_CONFIGURED_ELSE_RECORDED_SKIP",
    }
    audit_manifest(lifecycle)
    lifecycle_path = ROOT / "jev_lifecycle_checkpoints.json"
    lifecycle_path.write_text(json.dumps(lifecycle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    terminal_sources = evidence_paths + [
        lifecycle_path,
        Path("CODE/research/run_job4_target_weight_portfolio.py"),
        Path("CODE/research/run_job45_execution_abstraction.py"),
        Path("CODE/research/summarize_job45_execution_abstraction.py"),
        Path("CODE/research/build_job45_execution_abstraction_terminal.py"),
        Path("tests/test_job4_target_weight_portfolio.py"),
        Path("tests/test_job45_execution_abstraction.py"),
    ]
    terminal = {
        "schema_version": 1,
        "task_id": TASK,
        "mainline_job": "JOB4_5",
        "status": "COMPLETE",
        "terminal_state": TERMINAL_STATE,
        "terminal_status_sync_token": "JOB45ABS",
        "terminal_evidence": str(RESULT).replace("\\", "/"),
        "jev_checkpoint_manifest": str(lifecycle_path).replace("\\", "/"),
        "fixed_research_baseline": "JOB4_RESEARCH_BASELINE_V4",
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "matched_cost_cells": len(cells),
        "pareto_finalists": pareto.candidate_id.tolist(),
        "dominated_candidates": ["BAND05"],
        "all_research_guards_pass": True,
        "g_guard_semantics": "OPEN_TRADABLE_CAP_WITH_INHERITED_LOCKED_UNTRADABLE_EXCEPTION",
        "maximum_locked_cap_excess_ntd": float(cells.maximum_locked_cap_excess_ntd.max()),
        "daily_liquidity_role": "DIAGNOSTIC_ONLY_NOT_A_RESEARCH_SURVIVAL_GATE",
        "liquidity_screen_state": "NOT_REEVALUATED_IN_THIS_RESEARCH_ABSTRACTION",
        "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
        "production_execution_certified": False,
        "registry_sha256": registry_sha,
        "semantic_review": {
            "report_path": str(RESULT).replace("\\", "/"),
            "report_sha256": sha(RESULT),
            "review_record_path": str(review_record_path).replace("\\", "/"),
            "review_record_sha256": sha(review_record_path),
        },
        "inherited_conclusions": [
            {
                "question_id": question["question_id"],
                "status": question["status"],
                "canonical_conclusion": question["canonical_conclusion"],
            }
            for question in registry["questions"]
            if "JOB4_5" in question["scope"]
        ],
        "path_claims": [
            {
                "question_id": question["question_id"],
                "path_id": path_id,
                "status": disposition,
            }
            for question in registry["questions"]
            if "JOB4_5" in question["scope"]
            for path_id, disposition in question["path_dispositions"].items()
        ],
        "research_knowledge_registry_unchanged": False,
        "freeze_authorized": False,
        "job5_or_job6_authorized": False,
        "uses_2026_outcomes": False,
        "source_hashes": {
            str(path).replace("\\", "/"): sha(path) for path in terminal_sources
        },
    }
    (ROOT / "terminal_manifest.json").write_text(
        json.dumps(terminal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
