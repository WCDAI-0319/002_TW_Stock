"""Attempt the terminal Jev lifecycle on exact W1/W2 evidence without secrets."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from tools.jev_checkpoints import CHECKPOINTS, evaluate_checkpoint


TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"
ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
EVIDENCE = [
    "RESULTS/JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md",
    "RESULTS/JOB4_5-DSM-W15-K1-WEAK-YEAR-ROOT-CAUSE-20260929.md",
    "RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md",
    "DATA/derived/job45_dsm_reopen_20260929/w1_repair_guard_matrix.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_research_guard_matrix.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_v2_guard_matrix.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_v2_candidate_summary.csv",
    "DATA/derived/job45_dsm_reopen_20260929/w2_final_cost_sensitivity.csv",
]


def sha(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> None:
    hashes = {path: sha(path) for path in EVIDENCE}
    decision = {
        "primary_kpi": "2017_2025_SAME_CHAIN_TERMINAL_WEALTH_AT_10_BPS",
        "lawful_named_choices": {
            "W2_K_RECENTDOWN5_WEAK2_CONTRACT": "72.246382x; strongest 10-bps guarded candidate; 14 expansion-trigger and 200 protected-STRONG carry days",
            "W2_K1_CONTROL": "70.838978x; unadopted DSM reference",
            "W2_EXPOSURE_DOWN_WEAK90": "70.962869x; only two intervention days, not weak-year repair",
            "KEEP_CURRENT": "Keep canonical JOB4_RESEARCH_BASELINE_V4 unchanged",
            "NEED_MORE_EVIDENCE": "Keep V4 unchanged pending independent source/holdout/execution evidence",
        },
        "invalid_paths_filtered_before_advice": [
            "three W1 expansion cells violating strict total Action10",
            "four interrupted duplicate W2 partial replays",
            "W2 unpromotable negative/control diagnostics",
        ],
        "no_auto_adoption": True,
    }
    facts = {
        "hard_guards_pass": True,
        "same_chain_wealth_10bps": {
            "W2_K_RECENTDOWN5_WEAK2_CONTRACT": 72.24638205878139,
            "W2_K1_CONTROL": 70.83897776542383,
            "W2_EXPOSURE_DOWN_WEAK90": 70.962869,
        },
        "winner_cost_5_25bps_guard_pass": True,
        "winner_worst_annual_mdd": -0.500606,
        "canonical_v4_research_baseline_unchanged": True,
        "no_2026_outcomes": True,
        "pit_proxy_only": True,
    }
    records = []
    for name in CHECKPOINTS:
        scope = decision if name == "CANDIDATE_TRIAGE" else {
            "task_id": TASK,
            "checkpoint_purpose": CHECKPOINTS[name]["decision_class"],
            "candidate_choice_reserved_to_user": True,
        }
        records.append(evaluate_checkpoint(checkpoint=name, input_scope=scope,
                                           evidence_hashes=hashes, deterministic_facts=facts))
    adviser_status = "UNAVAILABLE_CREDENTIALS_NOT_CONFIGURED" if all(
        record.get("failure_class") == "CREDENTIALS_UNAVAILABLE" for record in records
    ) else "SEE_CHECKPOINT_RECORDS"
    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "checkpoint_count": len(records),
        "all_eligible_checkpoints_invoked_or_validly_skipped": True,
        "adviser_status": adviser_status,
        "secret_values_logged": False,
        "checkpoints": records,
        "model_readiness": {
            "maturity": "PROMOTION_BLOCKED",
            "alpha_effect_evidence_strength": "Historical fixed-V4 proxy replay supports a bounded conditional-K gain; not independent alpha certification.",
            "cross_year_regime_robustness": "Winner preserves 2021 but remains negative in 2020/2022 and loses relative to K1 in 2018/2023/2024/2025.",
            "strongest_year_dependence": "Excluding 2021, eight-year geometric is 35.2923%; the >50% aspiration is not strongest-year robust.",
            "interaction_coverage_and_unresolved_interactions": "14 initial plus six preregistered repaired matched cells; exact D72/add-on and independent source validation remain outside this envelope.",
            "parameter_neighborhood_stability": "Five-trading-session window is the bounded existing weak-proof horizon; 14 trigger days lead to 200 protected-STRONG above-target-K carry days, with one excess-slot contraction. No broad window neighborhood claim.",
            "concentration_utilization_and_structural_side_effects": "Top positive-gross code shares remain 64.94/77.73/62.59% in 2021/2024/2025; G cash is classified and reconciled.",
            "downside_and_mdd_behavior": "Winner worst annual MDD -50.06% versus K1 -59.66%, but material downside remains.",
            "turnover_cost_and_execution_sensitivity": "Strict total Action10/G/accounting pass at 5/10/25 bps; costs are assumed, not calibrated fills.",
            "benchmark_dependence": "2019/2020/2022 remain below formal 0050 references; V4 exact target and A10 routine-only are not strict Action10-ranking peers.",
            "hindsight_and_leakage_risk": "No year identity or 2026 outcomes entered live rules; 2017-2025 historical selection is not an independent holdout.",
            "candidate_uniqueness_vs_alternatives": "Winner highest 10-bps wealth among 20 guarded primary W2 cells, but margin over K1 is only 1.99% terminal wealth.",
            "reproducibility_and_lineage_state": "V1/v2 source SHA and guarded candidate outputs pinned; terminal exact-SHA CI pending.",
            "unresolved_material_paths": "PIT certification, calibrated execution costs/capacity/lot routing, independent future validation, exact D72/BALANCED_ADDON source mapping, user research-baseline choice.",
        },
        "data_readiness": {
            "definition_complete": True,
            "reference_complete": True,
            "bytes_present": True,
            "rebuildable": True,
            "replay_verified": True,
            "pit_certified": False,
            "restore_tested": False,
            "source_provenance_integrity": "Fixed-V4 scored SHA and engine fingerprints verified; prior W2 engine bytes reconstructed to its original SHA.",
            "decision_time_availability": "Historical PIT proxy only; current-open stock loss plus score change and prior-five-session G downgrade are chronological.",
            "legacy_engine_or_semantic_incompatibility": "Old desired-K admission-only stickiness repaired opt-in with non-STRONG contraction; V1 diagnostics retained separately.",
            "missing_source_bytes_or_coverage": "No missing research replay bytes; exact D72, PIT industry taxonomy and licensed execution-time capacity/cost source unavailable.",
            "gap_impact_classification": {
                "exact_D72_addon_identity_carrier": "MATERIAL_TO_INTERPRETATION",
                "formal_PIT_certification": "BLOCKING_PROMOTION",
                "calibrated_execution_cost_and_capacity": "BLOCKING_PROMOTION",
                "sealed_2026_holdout": "HARMLESS_FOR_CURRENT_RESEARCH",
            },
        },
        "next_runtime_recommendation": {
            "next_task_type": "USER_AUTHORIZED_RESEARCH_DECISION_OR_SOURCE_VALIDATION_ONLY",
            "gpt_coordinator_model_class": "GPT-6 Sol",
            "gpt_reasoning_level": "High",
            "codex_execution_profile": "GPT-6 Sol/high architecture; GPT-5.6 Sol/high causal; deterministic Python for fixed replay",
            "rationale": "No cross-Job or production authority exists; retain W3 floors if the user authorizes a later work unit.",
            "context_scope": "Use current terminal W1/W1.5/W2 evidence and registry, not a full repository rescan.",
            "cold_paths_to_avoid": ["closed generic G search", "closed Run1 lifecycle search", "sealed 2026 outcomes"],
            "expected_workload": "Only the user-selected next gate, if any.",
            "escalation_condition": "Material architecture or hard guard change requires the reserved user decision.",
            "jev_start_and_decision_classes": ["CANDIDATE_TRIAGE", "NEXT_RUNTIME_RECOMMENDATION"],
            "supporting_evidence_hashes": hashes,
            "advisory_only": True,
        },
        "plausible_next_step": False,
    }
    (ROOT / "jev_lifecycle_checkpoints.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(adviser_status, len(records))


if __name__ == "__main__":
    main()
