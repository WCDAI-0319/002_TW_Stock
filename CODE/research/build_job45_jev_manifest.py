"""Typed, non-authoritative Jev terminal checkpoint for Job4.5 source blockers."""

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


ROOT = Path("DATA/derived/job45_execution_20260929")
TASK = "JOB4_5-EXECUTION-OPTIMIZATION-TRANSITION-REARM-20260929"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    screen_path = ROOT / "deterministic_guard_matrix.csv"
    screen = pd.read_csv(screen_path)
    exact = screen.set_index("candidate_id").loc["EXACT_COST10"]
    band = screen.set_index("candidate_id").loc["BAND05_COST10"]
    capped = screen.loc[
        screen.candidate_id.str.contains("LIQ|INVENTORY")
        & screen.current_source_hash_match
    ]
    if not bool(exact.current_source_hash_match and band.current_source_hash_match):
        raise ValueError("FINAL_SOURCE_PIN_NOT_REPLAYED")
    if not (int(exact.orders_over_full_session_proxy_volume) > 0 and
            len(capped) > 0 and (capped.g_cap_shortfall_sessions > 0).all()):
        raise ValueError("DETERMINISTIC_BLOCKER_NOT_ESTABLISHED")
    evidence = {
        str(screen_path).replace("\\", "/"): sha(screen_path),
        str(ROOT / "liquidity_over_full_session_volume.csv").replace("\\", "/"):
            sha(ROOT / "liquidity_over_full_session_volume.csv"),
    }
    facts = {
        "task_id": TASK,
        "fixed_research_target": "JOB4_RESEARCH_BASELINE_V4",
        "exact_2018_2025_geo_pct_at_assumed_10bps": round(float(exact.geo_2018_2025) * 100, 4),
        "band05_2018_2025_geo_pct_at_assumed_10bps": round(float(band.geo_2018_2025) * 100, 4),
        "exact_proxy_orders_over_full_session_volume": int(exact.orders_over_full_session_proxy_volume),
        "prior_session_liquidity_cap_cells_with_g_fail": int((capped.g_cap_shortfall_sessions > 0).sum()),
        "prior_session_liquidity_cap_cells_tested": len(capped),
        "source_pit_status": "RESEARCH_PROXY_ONLY",
        "cost_status": "UNCALIBRATED_10BPS_SENSITIVITY",
        "deterministic_eligible_execution_finalists": [],
        "freeze_or_production_authorized": False,
        "year_2026_outcomes_accessed": False,
    }
    choices = {
        "KEEP_CURRENT": "Retain the fixed Job4 V4 research target without adopting an execution finalist.",
        "SEEK_AUTHORIZED_SOURCE": "Request a new PIT-timed executable liquidity/cost source before further Job4.5 promotion.",
    }
    invoked = {"CANDIDATE_TRIAGE", "DATA_READINESS", "TERMINAL_UNRESOLVED_RISK"}
    checkpoints = []
    for checkpoint in CHECKPOINTS:
        checkpoints.append(evaluate_checkpoint(
            checkpoint=checkpoint,
            input_scope={
                "question": "Rank lawful non-promotion dispositions after hard guards and source audit.",
                "choices": choices,
                "scope": "Job4.5 fixed V4 research target; no eligible execution policy",
            },
            evidence_hashes=evidence,
            deterministic_facts=facts,
            skip_reason=None if checkpoint in invoked else "no_meaningful_decision",
        ))
    model = {field: "NOT_ESTABLISHED" for field in MODEL_READINESS_FIELDS}
    model.update({
        "maturity": "PROMOTION_BLOCKED",
        "alpha_effect_evidence_strength": "Fixed V4 research target inherited; no execution alpha claim accepted",
        "turnover_cost_and_execution_sensitivity": "Exact 10bps and bounded Track A/B matched sensitivities measured; fee is assumed",
        "hindsight_and_leakage_risk": "Prior-session cap is causal; same-day full-volume audit is diagnostic only",
        "reproducibility_and_lineage_state": "Exact final replay source pins retained; legacy OHLCV remains proxy",
        "unresolved_material_paths": "Executable liquidity/cost provenance and independent semantic review",
    })
    data = {field: "NOT_CERTIFIED" for field in DATA_READINESS_FIELDS}
    data.update({
        "definition_complete": "Research diagnostic definitions recorded",
        "reference_complete": "No executable-session source reference",
        "bytes_present": "Legacy daily OHLCV proxy only",
        "rebuildable": "Research replay source and exact pins retained",
        "replay_verified": "2017-2025 yearly-reset replay measured",
        "pit_certified": False,
        "restore_tested": False,
        "source_provenance_integrity": "Legacy proxy availability and revisions unknown",
        "decision_time_availability": "Prior-session volume causal; same-session volume excluded from live rules",
        "legacy_engine_or_semantic_incompatibility": "Unresolved execution-price/volume meaning",
        "missing_source_bytes_or_coverage": "Historical execution-time liquidity and calibrated fees/slippage",
        "gap_impact_classification": {
            "historical_execution_time_liquidity": "BLOCKING_PROMOTION",
            "calibrated_cost_slippage": "BLOCKING_PROMOTION",
            "legacy_proxy_pit": "BLOCKING_PROMOTION",
        },
    })
    runtime = {field: "N/A" for field in NEXT_RUNTIME_FIELDS}
    runtime.update({
        "next_task_type": "USER_AUTHORIZED_SOURCE_INTAKE_THEN_SAME_JOB_REPLAY",
        "gpt_coordinator_model_class": "Sol",
        "gpt_reasoning_level": "Medium",
        "codex_execution_profile": "Sol/Medium for bounded source reconciliation and replay; Sol/High if architecture ambiguity",
        "rationale": "Data and execution feasibility, not a new alpha search",
        "context_scope": "This terminal manifest, guard matrix and source catalog row",
        "cold_paths_to_avoid": "Closed Job3/Job4 mechanism searches",
        "expected_workload": "Bounded provenance, source-unit reconciliation, exact replay and semantic review",
        "escalation_condition": "Hard G/liquidity incompatibility or fixed-target architecture change",
        "jev_start_and_decision_classes": "DATA_READINESS and TERMINAL_UNRESOLVED_RISK after deterministic guards",
        "supporting_evidence_hashes": evidence,
        "advisory_only": True,
    })
    manifest = {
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
    audit_manifest(manifest)
    (ROOT / "jev_lifecycle_checkpoints.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
