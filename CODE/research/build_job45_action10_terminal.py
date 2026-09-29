"""Build the Job4.5 Action10 Jev lifecycle and terminal manifests."""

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


ROOT = Path("DATA/derived/job45_action10_reopen_20260929")
TASK = "JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929"
RESULT = Path("RESULTS/JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929.md")
TERMINAL_STATE = "JOB4_5_ACTION10_COMPOUND_FINALIST__AWAITING_USER_FREEZE_DECISION"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> None:
    evidence_paths = [
        ROOT / "primary_candidate_summary.csv",
        ROOT / "factorial_interaction_effects.csv",
        ROOT / "serious_survivor_cost_sensitivity.csv",
        ROOT / "winner_yearly_metrics.csv",
        ROOT / "winner_action_distribution.csv",
        ROOT / "causal_attribution_2024_2025.csv",
        ROOT / "released_capital_destinations_2024_2025.csv",
        ROOT / "research_guard_matrix.csv",
        ROOT / "winner_selection.json",
        ROOT / "research_execution_manifest.json",
        ROOT / "independent_semantic_review.md",
        ROOT / "semantic_review_record.json",
        ROOT / "registry_reopen_review.json",
        ROOT / "rule_audit.md",
        ROOT / "workspace_hygiene.md",
        RESULT,
    ]
    missing = [path.as_posix() for path in evidence_paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing terminal inputs: " + ", ".join(missing))

    primary = pd.read_csv(ROOT / "primary_candidate_summary.csv")
    guard = pd.read_csv(ROOT / "research_guard_matrix.csv")
    sensitivity = pd.read_csv(ROOT / "serious_survivor_cost_sensitivity.csv")
    attribution = pd.read_csv(ROOT / "causal_attribution_2024_2025.csv")
    selection = json.loads((ROOT / "winner_selection.json").read_text(encoding="utf-8"))
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))
    registry_sha = registry_digest(registry)
    review_record_path = ROOT / "semantic_review_record.json"

    if len(primary) != 31 or not bool(guard.all_deterministic_guards_pass.all()):
        raise ValueError("INCOMPLETE_OR_UNLAWFUL_PRIMARY_ENVELOPE")
    if set(sensitivity.transaction_cost_bps.astype(int)) != {5, 10, 25}:
        raise ValueError("INCOMPLETE_COST_SENSITIVITY")
    if not selection.get("unique_winner") or selection.get("uses_2026_outcomes"):
        raise ValueError("INVALID_WINNER_SELECTION")
    winner = str(selection["winner"])
    winner_row = primary.loc[primary.candidate_id.eq(winner)]
    if len(winner_row) != 1 or int(winner_row.iloc[0].maximum_routine_actions_per_day) > 10:
        raise ValueError("ACTION10_WINNER_GUARD_FAILURE")

    evidence = {path.as_posix(): sha(path) for path in evidence_paths[:-1]}
    facts = {
        "task_id": TASK,
        "fixed_research_target": "JOB4_RESEARCH_BASELINE_V4",
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "primary_candidate_count": len(primary),
        "factorial_cell_count": 16,
        "winner": winner,
        "compounded_terminal_wealth": float(selection["compounded_terminal_wealth"]),
        "same_chain_geometric_return": float(selection["same_chain_geometric_return"]),
        "maximum_routine_actions_per_day": int(winner_row.iloc[0].maximum_routine_actions_per_day),
        "routine_days_over_10": int(winner_row.iloc[0].routine_days_over_10),
        "mandatory_exception_count": int(winner_row.iloc[0].mandatory_exception_count),
        "primary_ranking_cost_bps": 10,
        "cost_sensitivity_bps": [5, 10, 25],
        "attribution_years": attribution.year.astype(int).tolist(),
        "all_deterministic_guards_pass": True,
        "freeze_or_production_authorized": False,
        "year_2026_outcomes_accessed": False,
    }
    invoked = {
        "TASK_START_CONTEXT",
        "MULTI_PATH_NEXT_ACTION",
        "CANDIDATE_TRIAGE",
        "MODEL_READINESS",
        "DATA_READINESS",
        "INTERACTION_REVIEW",
        "TERMINAL_UNRESOLVED_RISK",
        "NEXT_RUNTIME_RECOMMENDATION",
    }
    checkpoint_inputs = {
        "TASK_START_CONTEXT": {
            "question": "Which authority, fixed carrier, evidence envelope and protected boundaries control this reopen?",
            "choices": {"DECLARED_INGRESS_AND_FIXED_V4": "Use the authorized Action10 ingress and fixed V4 evidence only."},
            "scope": "Task-scoped recovery; no closed Job3/Job4 alpha reopen and no 2026",
        },
        "MULTI_PATH_NEXT_ACTION": {
            "question": "What is the lawful next governance action after deterministic research completion?",
            "choices": {
                "AWAIT_USER_FREEZE_DECISION": "Stop at the named user decision gate.",
                "RETAIN_RESEARCH_ONLY": "Keep the finalist research-only.",
            },
            "scope": "No autonomous Freeze, production, Job5/6 or 2026 access",
        },
        "CANDIDATE_TRIAGE": {
            "question": "Which lawful Action10 candidate ranks first by the sole 2017-2025 compounded-terminal-wealth KPI?",
            "choices": {
                str(row.candidate_id): (
                    f"wealth={float(row.compounded_terminal_wealth):.12f}; "
                    f"geo={float(row.same_chain_geometric_return):.12f}; "
                    f"max_routine={int(row.maximum_routine_actions_per_day)}; "
                    f"guards={bool(row.all_deterministic_guards_pass)}"
                )
                for row in primary.head(6).itertuples(index=False)
            },
            "scope": "Deterministic guards first; 10-bps full-horizon compound return only; 1e-12 tie tolerance",
        },
        "MODEL_READINESS": {
            "question": "What research maturity is supported by the replay and robustness evidence?",
            "choices": {"RESEARCH_CANDIDATE_NOT_FROZEN": "Action10 finalist with execution uncertainties retained."},
            "scope": "Research readiness, not production certification",
        },
        "DATA_READINESS": {
            "question": "Are the retained 2017-2025 PIT-proxy inputs and replay outputs complete for this research decision?",
            "choices": {"COMPLETE_FOR_RESEARCH_NOT_PIT_CERTIFIED": "All cells and guards present; production sources remain external."},
            "scope": "No 2026 and no exact order-book/fill claim",
        },
        "INTERACTION_REVIEW": {
            "question": "Does the evidence cover the four requested mechanisms jointly rather than as isolated tweaks?",
            "choices": {"FULL_FACTORIAL_PLUS_INTEGRATED_NEIGHBORHOOD": "16 interaction cells plus 15 bounded integrated variants."},
            "scope": "Admission, routing, residual exit and replacement/no-trade interactions",
        },
        "TERMINAL_UNRESOLVED_RISK": {
            "question": "Which material risks remain outside the terminal research claim?",
            "choices": {
                "PRODUCTION_EXECUTION_UNCERTAINTY": "Exact capacity, fill, routing and calibrated costs remain open.",
                "FREEZE_AUTHORITY_RESERVED": "Production promotion requires a separate user decision.",
            },
            "scope": "Interpretation limits without weakening the research result",
        },
        "NEXT_RUNTIME_RECOMMENDATION": {
            "question": "What runtime is appropriate if the user authorizes the next governance transition?",
            "choices": {"ASTRA_HIGH": "Preference-sensitive exact governance transition with terminal evidence in context."},
            "scope": "Future separately authorized Freeze/retain transition only",
        },
    }
    checkpoints = []
    for checkpoint in CHECKPOINTS:
        checkpoints.append(
            evaluate_checkpoint(
                checkpoint=checkpoint,
                input_scope=checkpoint_inputs.get(
                    checkpoint,
                    {
                        "question": "Is this checkpoint needed for the current terminal decision?",
                        "choices": {"SKIP": "No applicable blocker or authorized cleanup decision."},
                        "scope": "No-op checkpoint",
                    },
                ),
                evidence_hashes=evidence,
                deterministic_facts=facts,
                skip_reason=None if checkpoint in invoked else "no_meaningful_decision",
            )
        )

    model = {field: "NOT_ESTABLISHED" for field in MODEL_READINESS_FIELDS}
    model.update(
        {
            "maturity": "RESEARCH_CANDIDATE",
            "alpha_effect_evidence_strength": "Fixed V4 signal architecture preserved; only admission, routing, residual exit and replacement execution layers changed",
            "cross_year_regime_robustness": "All 31 primary candidates replayed with independent 2017-2025 YEARLY_RESET cohorts",
            "strongest_year_dependence": "2019, 2024 and 2025 are disclosed diagnostics; no calendar-year identity is a live rule",
            "interaction_coverage_and_unresolved_interactions": "Complete 16-cell four-factor matrix plus 15 bounded integrated variants; factor interactions reported",
            "parameter_neighborhood_stability": "Top-decile admission, 10 percent deterioration, routing modes, no-trade bands and replacement-advantage neighborhoods measured",
            "concentration_utilization_and_structural_side_effects": "Shared cash, no leverage and G/RED cap semantics retained; no holdings-count cap introduced",
            "downside_and_mdd_behavior": "Annual returns and MDD retained as diagnostics only, not selection weights",
            "turnover_cost_and_execution_sensitivity": "Serious survivors replayed at 5/10/25 bps; 10 bps is the sole primary ranking convention",
            "benchmark_dependence": "Fixed V4 benchmark fields retained; no benchmark-dependent selection score introduced",
            "hindsight_and_leakage_risk": "No 2026 outcomes and no year-specific live feature",
            "candidate_uniqueness_vs_alternatives": f"{winner} is unique within 1e-12 after lawful Action10 filtering",
            "reproducibility_and_lineage_state": "Runner, fingerprints, replays, summaries and source pin are retained and hashed",
            "unresolved_material_paths": "Production fill/capacity/calibrated cost and the separate user Freeze decision remain open",
        }
    )
    data = {field: "NOT_CERTIFIED" for field in DATA_READINESS_FIELDS}
    data.update(
        {
            "definition_complete": "Sole KPI, Action10 budget, mandatory exceptions, factor mechanisms and boundaries are explicit",
            "reference_complete": "Fixed V4 source candidate and retained PIT-proxy inputs are pinned",
            "bytes_present": "All primary and serious-survivor replay outputs plus attribution and guards are present",
            "rebuildable": "Deterministic runners, tests, fingerprints and manifests are retained",
            "replay_verified": "31 primary cells cover 2017-2025 and all deterministic guards pass",
            "pit_certified": False,
            "restore_tested": False,
            "source_provenance_integrity": "Inherited fixed-V4 PIT proxy lineage is unchanged and hash-bound",
            "decision_time_availability": "Only retained decision-time research signals and state are used",
            "legacy_engine_or_semantic_incompatibility": "Research accounting remains continuous fractional-equivalent; production routing remains separate",
            "missing_source_bytes_or_coverage": "No research-blocking gap; exact order-book/fill and calibrated cost bytes remain outside scope",
            "gap_impact_classification": {
                "historical_execution_time_liquidity": "MATERIAL_TO_INTERPRETATION",
                "calibrated_cost_slippage": "MATERIAL_TO_INTERPRETATION",
                "integer_or_board_lot_routing": "HARMLESS_FOR_CURRENT_RESEARCH",
                "2026_outcomes": "HARMLESS_FOR_CURRENT_RESEARCH",
            },
        }
    )
    runtime = {field: "N/A" for field in NEXT_RUNTIME_FIELDS}
    runtime.update(
        {
            "next_task_type": "USER_FREEZE_DECISION_ON_JOB4_5_ACTION10_COMPOUND_FINALIST",
            "gpt_coordinator_model_class": "GPT-6 Astra",
            "gpt_reasoning_level": "high",
            "codex_execution_profile": "Astra/high for exact governance transition if the user authorizes Freeze",
            "rationale": "Research has one deterministic finalist; any production promotion remains a reserved user decision",
            "context_scope": "Terminal result, Action10 guards, full-horizon ranking, cost sensitivity, attribution and lifecycle checkpoints",
            "cold_paths_to_avoid": "Closed Job3/Job4 alpha research, old multi-objective selection, paid source acquisition, Job5/6 and 2026 outcomes",
            "expected_workload": "Record a user Freeze/retain decision and perform only the separately authorized transition",
            "escalation_condition": "Any production promotion, broker implementation, new research mechanism, Job5/6 or 2026 access",
            "jev_start_and_decision_classes": ", ".join(sorted(invoked)),
            "supporting_evidence_hashes": evidence,
            "advisory_only": True,
        }
    )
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

    replay_sources = sorted(path for path in (ROOT / "replays").rglob("*") if path.is_file())
    generated_profile_sources = sorted(
        path for path in (ROOT / "generated_g_profiles").rglob("*") if path.is_file()
    )
    terminal_sources = evidence_paths + replay_sources + generated_profile_sources + [
        lifecycle_path,
        Path("CODE/research/run_job4_target_weight_portfolio.py"),
        Path("CODE/research/run_job45_action10_research.py"),
        Path("CODE/research/summarize_job45_action10.py"),
        Path("CODE/research/build_job45_action10_terminal.py"),
        Path("tests/test_job45_action10.py"),
        Path("tests/test_job45_action10_research.py"),
        Path("tests/test_job45_action10_summary.py"),
    ]
    terminal = {
        "schema_version": 1,
        "task_id": TASK,
        "mainline_job": "JOB4_5",
        "status": "COMPLETE",
        "terminal_state": TERMINAL_STATE,
        "terminal_status_sync_token": "JOB45A10",
        "terminal_evidence": RESULT.as_posix(),
        "jev_checkpoint_manifest": lifecycle_path.as_posix(),
        "fixed_research_baseline": "JOB4_RESEARCH_BASELINE_V4",
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "primary_candidate_count": len(primary),
        "factorial_cell_count": 16,
        "winner": winner,
        "sole_ranking_kpi": selection["sole_ranking_kpi"],
        "primary_ranking_cost_bps": 10,
        "maximum_routine_actions_per_day": int(winner_row.iloc[0].maximum_routine_actions_per_day),
        "routine_days_over_10": int(winner_row.iloc[0].routine_days_over_10),
        "all_research_guards_pass": True,
        "daily_liquidity_role": "DIAGNOSTIC_ONLY_NOT_A_RESEARCH_SURVIVAL_GATE",
        "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
        "production_execution_certified": False,
        "registry_sha256": registry_sha,
        "semantic_review": {
            "report_path": RESULT.as_posix(),
            "report_sha256": sha(RESULT),
            "review_record_path": review_record_path.as_posix(),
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
        "source_hashes": {path.as_posix(): sha(path) for path in terminal_sources},
    }
    (ROOT / "terminal_manifest.json").write_text(
        json.dumps(terminal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
