"""Terminal governance evidence for the bounded Job4 priority closure."""
from __future__ import annotations

import json
import hashlib
import subprocess
from pathlib import Path

import pandas as pd

from CODE.research.job4_baseline_v2_jev import _safe_adviser
from CODE.research.run_job4_capital_priority import ROOT, TASK, sha
from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job4_corrective_research as inherited
from tools.jev_checkpoints import (CHECKPOINTS, MODEL_READINESS_FIELDS, DATA_READINESS_FIELDS,
                                   NEXT_RUNTIME_FIELDS, evaluate_checkpoint, audit_manifest)
from tools.research_conclusion_regression_audit import audit, registry_digest

REPORT = Path("RESULTS/JOB4_V3_CAPITAL_PRIORITY_COVERAGE_CLOSURE_20260928.md")
GATE = "JOB4_V3_CAPITAL_PRIORITY_COVERAGE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5"
TOKEN = "JOB4CAPPRI"


def save(path: Path, record: dict) -> None:
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def registry_and_prior():
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))
    prior = json.loads(subprocess.run(["git", "show", "HEAD:CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"],
                                      capture_output=True, text=True, check=True).stdout)
    return registry, prior


def lifecycle(comparison: pd.DataFrame) -> None:
    adviser, capability = _safe_adviser()
    if adviser is None:
        raise ValueError("REQUIRED_LIVE_JEV_CAPABILITY_UNAVAILABLE " + str(capability.get("failure_class")))
    pre = json.loads((ROOT / "jev_mechanism_coverage_ranking.json").read_text())
    if pre["status"] != "LIVE_TYPED_RESPONSE":
        raise ValueError("COVERAGE_LIVE_JEV_MISSING")
    evidence = {str(ROOT / name): sha(ROOT / name) for name in
                ("mechanism_coverage_matrix.csv", "missing_mechanism_replay_comparison.csv",
                 "capital_priority_annual.csv", "capital_priority_interaction.csv",
                 "preorder_target_weight_comparison.csv", "carrier_eligibility_audit.json")}
    finalists = comparison.loc[comparison.survives_strict, "candidate_id"].tolist()
    facts = {"task_id": TASK, "closed_mechanisms_not_reopened": True, "current_reference": "V3_SELECT075_REPLACEMENT",
             "strict_survivors": finalists, "all_candidate_metrics": comparison[["candidate_id", "geometric_2018_2025",
             "delta_2024_vs_select075_pp", "delta_2025_vs_select075_pp", "mdd_2022", "loyo_matched_delta_min_pp",
             "survives_strict"]].to_dict("records"), "no_job4_5_authority": True, "no_2026": True}
    questions = {
        "CANDIDATE_TRIAGE": ("Which measured lawful priority candidate merits user review?",
                             {**{name: "Measured strict research survivor only; no automatic adoption." for name in finalists},
                              "KEEP_CURRENT_REFERENCE": "No strict survivor; retain V3 and provisional Select075 roles.",
                              "NEED_MORE_EVIDENCE": "Abstain on causal or source maturity."}),
        "MODEL_READINESS": ("What is the model's bounded research maturity?",
                            {"RESEARCH_ONLY": "Historical exact target-weight replay, not production.", "NEED_MORE_EVIDENCE": "Additional validation required."}),
        "DATA_READINESS": ("Which source limitation matters most?",
                           {"PIT_PROXY": "Revenue and trade carrier remain PIT proxy research.",
                            "ZERO_COST": "Transaction and execution friction not certified.",
                            "NEED_MORE_EVIDENCE": "Cannot rank the limitations."}),
        "INTERACTION_REVIEW": ("How should the measured tier and repeat interaction be interpreted?",
                               {"MATCHED_FOUR_CELL": "Use exact Select075/tier/repeat/combined four-cell differences only.",
                                "NONADDITIVE_OR_MIXED": "Do not sum standalone gains when interactions differ by year.",
                                "NEED_MORE_EVIDENCE": "Abstain."}),
        "TERMINAL_UNRESOLVED_RISK": ("What limits the terminal Job4 decision?",
                                     {"BENCHMARK_AND_HOLDOUT": "0050 gaps and 2019 holdout remain.",
                                      "PIT_COST_INDEPENDENCE": "Formal PIT, cost and independent validation remain.",
                                      "NEED_MORE_EVIDENCE": "Abstain."}),
        "NEXT_RUNTIME_RECOMMENDATION": ("What can happen next without Job4.5 authority?",
                                        {"USER_GATE_ONLY": "Stop at Job4 gate and await separate user decision.",
                                         "NEED_MORE_EVIDENCE": "No further execution is authorized."}),
    }
    checkpoints = []
    for name in CHECKPOINTS:
        if name in questions:
            question, choices = questions[name]
            rec = evaluate_checkpoint(checkpoint=name,
                input_scope={"task_id": TASK, "question": question, "choices": choices},
                evidence_hashes=evidence, deterministic_facts=facts, adviser=adviser,
                deterministic_conflict=name in {"MODEL_READINESS", "DATA_READINESS", "TERMINAL_UNRESOLVED_RISK", "NEXT_RUNTIME_RECOMMENDATION"})
            if rec["state"] != "INVOKED":
                raise ValueError("LIFECYCLE_JEV_UNAVAILABLE " + name)
        else:
            rec = evaluate_checkpoint(checkpoint=name,
                input_scope={"task_id": TASK, "boundary": name}, evidence_hashes=evidence,
                deterministic_facts={"direct_coverage_jev_path": str(ROOT / "jev_mechanism_coverage_ranking.json")},
                skip_reason="irrelevant_to_task" if name in {"BLOCKED_PRECHECK", "CLEANUP_QUARANTINE_TRIAGE"} else "deterministic_unique_answer")
        checkpoints.append(rec)
    model = {field: "RESEARCH_ONLY_NOT_CERTIFIED" for field in MODEL_READINESS_FIELDS}
    model.update(maturity="RESEARCH_CANDIDATE", alpha_effect_evidence_strength="EXACT_MATCHED_V3_CARRIER",
                 cross_year_regime_robustness="EIGHT_YEAR_AND_LOYO_DIAGNOSTICS_NOT_INDEPENDENT_OOS",
                 strongest_year_dependence="STRONGEST_YEAR_EXCLUSION_RECORDED_PER_CANDIDATE",
                 interaction_coverage_and_unresolved_interactions="MINIMAL_FOUR_CELL_TIER_REPEAT_INTERACTION",
                 parameter_neighborhood_stability="ONLY_INHERITED_MULTIPLIERS_AND_SCHEDULES; NO_NEW_GRID",
                 concentration_utilization_and_structural_side_effects="WEIGHT_QUANTILES_AND_CAPITAL_SHARES_RECORDED",
                 downside_and_mdd_behavior="2022_AND_WORST_ANNUAL_MDD_RECORDED",
                 turnover_cost_and_execution_sensitivity="ZERO_COST_EXACT_TARGET; FRICTION_UNCERTIFIED",
                 benchmark_dependence="2024_2025_TARGET_DIAGNOSTIC; 2019_NON_TARGET_HOLDOUT",
                 hindsight_and_leakage_risk="NO_OUTCOME_FEATURE; HISTORICAL_CANDIDATE_SELECTION_AND_PROXY_PIT_LIMIT",
                 candidate_uniqueness_vs_alternatives="CLOSED_MECHANISMS_PRESERVED; TWO_GENUINE_GAPS_TESTED",
                 reproducibility_and_lineage_state="EXACT_REPLAY_PINS_AND_SOURCE_MANIFEST",
                 unresolved_material_paths="FORMAL_PIT_COST_OOS_AND_SEPARATE_JOB4_5_USER_GATE")
    data = {field: "RESEARCH_ONLY" for field in DATA_READINESS_FIELDS}
    data.update(definition_complete=True, reference_complete=True, bytes_present=True, rebuildable=True,
                replay_verified=True, pit_certified=False, restore_tested=False,
                source_provenance_integrity="INHERITED_V3_SELECT075_AND_MARKET_HASHES_RECONCILED",
                decision_time_availability="SIGNAL_BEFORE_NEXT_OPEN; REVENUE_FLAG_CROSSCHECK_ZERO_DISAGREEMENT",
                legacy_engine_or_semantic_incompatibility="OLDER_ALLOCATION_SCREEN_NOT_TRANSFERRED_AS_NAV",
                missing_source_bytes_or_coverage="NO_MISSING_RESEARCH_BYTES; FORMAL_PIT_CERTIFICATION_OPEN",
                gap_impact_classification={"historical_proxy_pit": "BLOCKING_PROMOTION",
                                           "transaction_cost_and_execution": "BLOCKING_PROMOTION",
                                           "independent_out_of_sample": "MATERIAL_TO_INTERPRETATION"})
    runtime = {field: "ADVISORY_ONLY" for field in NEXT_RUNTIME_FIELDS}
    runtime.update(next_task_type="USER_GATE_ONLY_NO_JOB4_5_READY", gpt_coordinator_model_class="GPT-6 Sol",
                   gpt_reasoning_level="High", codex_execution_profile="Only after a separate user-authorized dispatch",
                   rationale="Same-Job Job4 bounded research is closed; no Job4.5 or production authority follows.",
                   context_scope=["README.md", "CENTRAL/CURRENT_STATUS.md", str(REPORT), "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"],
                   cold_paths_to_avoid=["DATA/Initials/", "2026 outcomes", "unrelated archives"],
                   expected_workload="User decision review only", escalation_condition="Separate user authorization",
                   jev_start_and_decision_classes="Direct coverage Jev plus typed lifecycle calls recorded",
                   supporting_evidence_hashes=evidence, advisory_only=True)
    manifest = {"schema_version": 1, "task_id": TASK, "checkpoints": checkpoints,
                "model_readiness": model, "data_readiness": data, "plausible_next_step": True,
                "next_runtime_recommendation": runtime,
                "direct_live_calls": [{"stage": pre["stage"], "choice": pre["result"]["choice"],
                                       "evidence_sha256": pre["evidence_sha256"]}],
                "authority": "Jev advisory only; deterministic guards and user gate govern."}
    audit_manifest(manifest)
    save(ROOT / "jev_lifecycle_checkpoints.json", manifest)


def lineage() -> None:
    def entry(path: Path) -> dict:
        raw = path.read_bytes()
        binary = path.suffix in {".gz", ".zip"}
        canonical = raw if binary else raw.replace(b"\r\n", b"\n")
        return {"path": path.as_posix(), "sha256": hashlib.sha256(canonical).hexdigest(),
                "hash_mode": "RAW_BYTES" if binary else "UTF8_LF", "canonical_bytes": len(canonical)}

    paths = [Path("CODE/research/run_job4_capital_priority.py"), Path(__file__),
             Path("CODE/research/run_job4_target_weight_portfolio.py"),
             Path("CODE/research/build_job3_ignition_event_ledger.py"),
             Path("CODE/research/build_job4_signal_time_repeat_metadata.py"),
             Path("CODE/research/reconstruct_job4_capital_targets.py"),
             Path("CODE/research/build_job3_i_repeat_add_orders.py"),
             Path("CODE/research/screen_job3_i_tier_interaction.py"),
             Path("tests/test_job4_capital_priority.py"),
             Path("tests/test_job4_signal_time_repeat_metadata.py"),
             Path("tests/test_job4_capital_target_reconstruction.py"),
             Path(".github/workflows/governance.yml"),
             Path("CENTRAL/ACTIVE_JOB_CONTRACT.json"), Path("CENTRAL/MAINLINE_AUTHORIZATION.json"),
             Path("CENTRAL/CURRENT_STATUS.md"), Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"),
             REPORT, Path("DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"),
             gxm.DEFAULT_TRADES, gxm.DEFAULT_G, gxm.BENCHMARK, inherited.FMB,
             gxm.DEFAULT_SOURCE / "01_Raw_Market_2017_2021.zip",
             gxm.DEFAULT_SOURCE / "02_Raw_Market_2022_2025.zip",
             ROOT / "problem_brief.md", ROOT / "mechanism_coverage_matrix.csv",
             ROOT / "decision_time_ignition_metadata.csv.gz", ROOT / "carrier_eligibility_audit.json",
             ROOT / "signal_time_ignition_metadata_pit.csv.gz", ROOT / "preorder_target_weight_comparison.csv",
             ROOT / "jev_mechanism_coverage_ranking.json", ROOT / "jev_lifecycle_checkpoints.json",
             ROOT / "missing_mechanism_replay_comparison.csv", ROOT / "capital_priority_annual.csv",
             ROOT / "capital_priority_interaction.csv", ROOT / "interaction_choice.json",
             Path("DATA/derived/job4_baseline_v2_yellow75_interaction_20260928/replays/SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G/yearly_metrics.csv"),
             Path("DATA/derived/job4_v3_strong_market_capture_20260928/replays/V3_SELECT075_REPLACEMENT/yearly_metrics.csv")]
    rows = [entry(p) for p in paths]
    for pin in sorted((ROOT / "replays").glob("*/candidate_input_fingerprint.json")):
        name = pin.parent.name
        candidate_paths = [pin, pin.parent / "yearly_metrics.csv",
                           pin.parent / "g_state_attribution.csv", pin.parent / "code_pnl_attribution.csv.gz",
                           pin.parent / "portfolio_nav_result.json",
                           ROOT / "generated_g_profiles" / f"{name.lower()}_g_ledger.csv"]
        candidate_paths += sorted((pin.parent / "nav").glob("*.csv"))
        candidate_paths += sorted((pin.parent / "exposure").glob("*.csv.gz"))
        if (pin.parent / "preorder_target_weight_audit.json").exists():
            candidate_paths.append(pin.parent / "preorder_target_weight_audit.json")
        for p in candidate_paths:
            rows.append(entry(p))
    pd.DataFrame(rows).to_csv(ROOT / "exact_lineage_source_manifest.csv", index=False)


def terminal_manifest() -> None:
    registry, prior = registry_and_prior()
    problems = audit(registry, Path("."), previous=prior)
    if problems:
        raise ValueError("REGISTRY_NON_REGRESSION " + repr(problems))
    review_path = ROOT / "independent_semantic_review.json"
    if not review_path.is_file():
        raise ValueError("INDEPENDENT_SEMANTIC_REVIEW_MISSING")
    review = json.loads(review_path.read_text(encoding="utf-8"))
    report_hash = hashlib.sha256(REPORT.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    review_hash = hashlib.sha256(review_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if (review.get("status") != "PASS" or review.get("unresolved_findings") != [] or
            review.get("task_id") != TASK or review.get("report_sha256") != report_hash or
            review.get("registry_sha256") != registry_digest(registry) or
            len(set(review.get("independent_reviewers", []))) < 2):
        raise ValueError("INDEPENDENT_SEMANTIC_REVIEW_NOT_ACCEPTED")
    inherited = [{"question_id": q["question_id"], "status": q["status"],
                  "canonical_conclusion": q["canonical_conclusion"]} for q in registry["questions"]
                 if "JOB4" in q.get("scope", [])]
    claims = [{"question_id": q["question_id"], "path_id": path, "status": status}
              for q in registry["questions"] if "JOB4" in q.get("scope", [])
              for path, status in q.get("path_dispositions", {}).items()]
    save(ROOT / "terminal_manifest.json", {
        "schema_version": 1, "task_id": TASK, "mainline_job": "JOB4", "status": "COMPLETE",
        "terminal_state": GATE, "research_baseline": "JOB4_RESEARCH_BASELINE_V3",
        "registry_sha256": registry_digest(registry), "inherited_conclusions": inherited,
        "path_claims": claims, "job4_5_authorized": False, "uses_2026_outcomes": False,
        "source_manifest": (ROOT / "exact_lineage_source_manifest.csv").as_posix(),
        "semantic_review": {"report_path": REPORT.as_posix(), "report_sha256": report_hash,
                            "review_record_path": review_path.as_posix(), "review_record_sha256": review_hash},
        "superseded_exploratory_candidates": ["TIER_I_ONLY", "TIER_TIER_ONLY", "TIER_I_X_TIER",
                                               "REPEAT_SECOND_ONLY_025", "REPEAT_DIMINISHING_050_025",
                                               "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025"],
        "terminal_evidence": REPORT.as_posix(),
        "jev_checkpoint_manifest": (ROOT / "jev_lifecycle_checkpoints.json").as_posix()})


if __name__ == "__main__":
    comparison = pd.read_csv(ROOT / "missing_mechanism_replay_comparison.csv")
    lifecycle(comparison)
    lineage()
    terminal_manifest()
