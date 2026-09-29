"""Build typed lifecycle and terminal manifests for the Job4.5 source reopen."""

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


OUT = Path("DATA/derived/job45_execution_source_unblock_20260929")
PRIOR = Path("DATA/derived/job45_execution_20260929")
TASK = "JOB4_5-EXECUTION-SOURCE-UNBLOCK-REOPEN-20260929"
RESULT = Path("RESULTS/JOB4_5-EXECUTION-SOURCE-UNBLOCK-REOPEN-20260929.md")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    source_matrix_path = OUT / "source_candidate_matrix.csv"
    coverage_path = OUT / "fixed_v4_execution_unit_coverage.csv"
    capability_path = OUT / "environment_capability.json"
    research_path = OUT / "source_research.md"
    join_path = OUT / "fixed_v4_source_join_requirements.csv.gz"
    required = [source_matrix_path, coverage_path, capability_path, research_path, join_path, RESULT]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing terminal inputs: " + ", ".join(missing))

    matrix = pd.read_csv(source_matrix_path)
    coverage = pd.read_csv(coverage_path)
    total = coverage.loc[coverage["year"] == "ALL"].iloc[0]
    capability = json.loads(capability_path.read_text(encoding="utf-8"))
    if bool((matrix["historical_2017_2025_fit"] &
             (matrix["access_class"] == "retained")).any()):
        raise ValueError("RETAINED_SOURCE_UNEXPECTEDLY_PASSES")
    if capability["relevant_credential_present"]:
        raise ValueError("AUTHORIZED_CREDENTIAL_PATH_REQUIRES_REASSESSMENT")

    evidence = {str(path).replace("\\", "/"): sha(path) for path in required[:-1]}
    facts = {
        "task_id": TASK,
        "fixed_research_target": "JOB4_RESEARCH_BASELINE_V4",
        "fixed_v4_actions": int(total.action_count),
        "fixed_v4_unique_codes": int(total.unique_codes),
        "fixed_v4_event_months": int(total.unique_months),
        "fractional_inferred_share_actions": int(total.fractional_inferred_share_actions),
        "retained_execution_time_source_count": int(capability["retained_intraday_or_orderbook_source_count"]),
        "relevant_available_credential": bool(capability["relevant_credential_present"]),
        "free_official_full_bundle_found": False,
        "paid_or_custom_source_required": True,
        "source_accepted": False,
        "replay_rerun": False,
        "freeze_or_production_authorized": False,
        "year_2026_outcomes_accessed": False,
    }
    choices = {
        "AUTHORIZE_SOURCE_ACQUISITION": "Authorize the documented paid/custom TWSE and TPEx historical execution-source intake.",
        "REVISE_ARCHITECTURE": "Open a separate user gate for fixed-target execution-unit or hard-guard architecture changes.",
        "RETAIN_BLOCKED": "Keep V4 research evidence and Job4.5 blocked without claiming executable feasibility.",
    }
    invoked = {
        "TASK_START_CONTEXT",
        "MULTI_PATH_NEXT_ACTION",
        "BLOCKED_PRECHECK",
        "DATA_READINESS",
        "TERMINAL_UNRESOLVED_RISK",
        "NEXT_RUNTIME_RECOMMENDATION",
    }
    checkpoints = []
    for checkpoint in CHECKPOINTS:
        checkpoints.append(evaluate_checkpoint(
            checkpoint=checkpoint,
            input_scope={
                "question": "Rank lawful next dispositions after official-source and retained-capability audit.",
                "choices": choices,
                "scope": "Job4.5 fixed V4 source unblock; no purchase, architecture change, Freeze, Job5/6 or 2026",
            },
            evidence_hashes=evidence,
            deterministic_facts=facts,
            skip_reason=None if checkpoint in invoked else "no_meaningful_decision",
        ))

    model = {field: "NOT_ESTABLISHED" for field in MODEL_READINESS_FIELDS}
    model.update({
        "maturity": "PROMOTION_BLOCKED",
        "alpha_effect_evidence_strength": "Fixed V4 research target preserved; no new alpha work performed",
        "cross_year_regime_robustness": "Prior 2018-2025 exact-target research results retained; executable feasibility unresolved",
        "strongest_year_dependence": "No new outcome optimization or strongest-year selection",
        "interaction_coverage_and_unresolved_interactions": "Prior matched Track A/B cells retained; source and execution-unit semantics block integration",
        "parameter_neighborhood_stability": "No parameter tuning performed after source failure",
        "concentration_utilization_and_structural_side_effects": "Unchanged from fixed V4; fill feasibility not certified",
        "downside_and_mdd_behavior": "Prior research-only result retained; no source-passing replay exists",
        "turnover_cost_and_execution_sensitivity": "Prior 10 bps sensitivity is uncalibrated; official historical source bundle unavailable without paid/custom intake",
        "benchmark_dependence": "Unchanged from fixed V4 research baseline",
        "hindsight_and_leakage_risk": "Same-session full volume remains diagnostic only; no such value promoted to a live rule",
        "candidate_uniqueness_vs_alternatives": "No source-qualified execution candidate exists",
        "reproducibility_and_lineage_state": "Fixed V4 ledger and source audit are hashed; source bytes remain absent",
        "unresolved_material_paths": "Paid/custom TWSE+TPEx execution source and executable order-unit reconciliation",
    })
    data = {field: "NOT_CERTIFIED" for field in DATA_READINESS_FIELDS}
    data.update({
        "definition_complete": "Minimum cross-market execution-source bundle and acceptance tests recorded",
        "reference_complete": "Official product families, coverage, access and published prices recorded",
        "bytes_present": "Fixed V4 ledger and legacy daily proxy present; required intraday/orderbook bytes absent",
        "rebuildable": "Source audit and prior replay are rebuildable from retained evidence",
        "replay_verified": "Prior proxy replay retained; no source-passing replay was lawfully possible",
        "pit_certified": False,
        "restore_tested": False,
        "source_provenance_integrity": "Official catalog facts cited; acquired source provenance does not yet exist",
        "decision_time_availability": "Required opening/intraday price and liquidity history not acquired",
        "legacy_engine_or_semantic_incompatibility": "425110/425116 actions imply fractional shares; ordinary/odd-lot session semantics are not modeled",
        "missing_source_bytes_or_coverage": "TWSE plus TPEx 2017-2025 execution-time price/liquidity, unit/CA and calibrated cost evidence",
        "gap_impact_classification": {
            "historical_execution_time_liquidity": "BLOCKING_PROMOTION",
            "calibrated_cost_slippage": "BLOCKING_PROMOTION",
            "cross_market_coverage": "BLOCKING_PROMOTION",
            "execution_unit_semantics": "BLOCKING_PROMOTION",
        },
    })
    runtime = {field: "N/A" for field in NEXT_RUNTIME_FIELDS}
    runtime.update({
        "next_task_type": "USER_AUTHORIZED_PAID_OR_CUSTOM_SOURCE_INTAKE_OR_SEPARATE_ARCHITECTURE_GATE",
        "gpt_coordinator_model_class": "GPT-5.6 Sol",
        "gpt_reasoning_level": "high",
        "codex_execution_profile": "Sol/high for cross-market source, PIT, corporate-action and order-unit reconciliation",
        "rationale": "The remaining decision is a source acquisition or architecture authority choice, not another same-source search",
        "context_scope": "This terminal manifest, official-source research, source matrix, fixed-V4 ledger coverage and prior guard matrix",
        "cold_paths_to_avoid": "Closed Job3/Job4 alpha research, same-source parameter tuning, 2026 outcomes",
        "expected_workload": "Acquire and hash exact source bytes, reconcile symbols/units/corporate actions/costs, then rerun minimal matched fixed-V4 cells",
        "escalation_condition": "Payment, account/user credential, unavailable TPEx pre-2022 custom history, or fixed G/execution-unit incompatibility",
        "jev_start_and_decision_classes": "TASK_START_CONTEXT, BLOCKED_PRECHECK, DATA_READINESS, TERMINAL_UNRESOLVED_RISK and NEXT_RUNTIME_RECOMMENDATION",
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
    lifecycle_path = OUT / "jev_lifecycle_checkpoints.json"
    lifecycle_path.write_text(json.dumps(lifecycle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    prior = json.loads((PRIOR / "terminal_manifest.json").read_text(encoding="utf-8"))
    terminal = {
        **prior,
        "task_id": TASK,
        "status": "BLOCKED",
        "terminal_state": "JOB4_5_EXECUTION_SOURCE_UNBLOCK_BLOCKED__PAID_OR_CUSTOM_SOURCE_AND_ORDER_UNIT_GATE",
        "terminal_evidence": str(RESULT).replace("\\", "/"),
        "jev_checkpoint_manifest": str(lifecycle_path).replace("\\", "/"),
        "source_candidate_matrix": str(source_matrix_path).replace("\\", "/"),
        "fixed_v4_execution_unit_coverage": str(coverage_path).replace("\\", "/"),
        "fixed_v4_source_join_requirements": str(join_path).replace("\\", "/"),
        "source_research": str(research_path).replace("\\", "/"),
        "source_hashes": {
            **prior["source_hashes"],
            "CODE/research/audit_job45_source_unblock.py": sha(Path("CODE/research/audit_job45_source_unblock.py")),
            "CODE/research/build_job45_source_unblock_terminal.py": sha(Path("CODE/research/build_job45_source_unblock_terminal.py")),
            "tests/test_job45_source_unblock.py": sha(Path("tests/test_job45_source_unblock.py")),
            str(source_matrix_path).replace("\\", "/"): sha(source_matrix_path),
            str(coverage_path).replace("\\", "/"): sha(coverage_path),
            str(capability_path).replace("\\", "/"): sha(capability_path),
            str(research_path).replace("\\", "/"): sha(research_path),
            str(join_path).replace("\\", "/"): sha(join_path),
            str(lifecycle_path).replace("\\", "/"): sha(lifecycle_path),
            str(RESULT).replace("\\", "/"): sha(RESULT),
        },
        "source_accepted": False,
        "replay_rerun": False,
        "no_execution_finalist_adopted": True,
        "blocker_gate": "PAID_OR_CUSTOM_TWSE_TPEX_SOURCE_AND_EXECUTION_UNIT_USER_GATE",
        "research_knowledge_registry_unchanged": True,
        "freeze_authorized": False,
        "uses_2026_outcomes": False,
    }
    (OUT / "terminal_manifest.json").write_text(
        json.dumps(terminal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
