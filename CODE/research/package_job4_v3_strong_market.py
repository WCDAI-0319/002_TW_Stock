"""Acyclic evidence, Jev lifecycle and terminal bindings for the Job4 reopen."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.job4_baseline_v2_jev import _safe_adviser
from CODE.research.run_job4_v3_strong_market import ROOT, PRIOR_V3, PRIOR_STATE, V3, YELLOW, TASK, digest
from tools.jev_checkpoints import (CHECKPOINTS, MODEL_READINESS_FIELDS, DATA_READINESS_FIELDS,
                                   NEXT_RUNTIME_FIELDS, evaluate_checkpoint, audit_manifest)
from tools.research_conclusion_regression_audit import audit, registry_digest

REPORT = Path("RESULTS/JOB4_V3_STRONG_MARKET_CAPTURE_2024_2025_20260928.md")
CANDIDATES = ("V3_CAP0125_GLOBAL", "V3_CAP0125_STRONG_STATE", "V3_SIZING001_STRONG_STATE",
              "V3_QUALITY_RET20_NON_GREEN", "V3_SELECT075_REPLACEMENT")


def save(path: Path, record: dict) -> None:
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def _registry_and_prior():
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))
    prior = json.loads(subprocess.run(["git", "show", "HEAD:CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"],
                                      capture_output=True, text=True, check=True).stdout)
    return registry, prior


def lifecycle(comparison: pd.DataFrame) -> None:
    adviser, credential_status = _safe_adviser()
    if adviser is None:
        raise ValueError("REQUIRED_LIVE_JEV_CAPABILITY_UNAVAILABLE " + str(credential_status.get("failure_class")))
    pre = json.loads((ROOT / "jev_strong_market_hypothesis_ranking.json").read_text())
    final = json.loads((ROOT / "jev_strong_market_final_ranking.json").read_text())
    if pre["status"] != "LIVE_TYPED_RESPONSE" or final["status"] != "LIVE_TYPED_RESPONSE":
        raise ValueError("REQUIRED_DIRECT_LIVE_JEV_MISSING")
    evidence = {str(ROOT / name): digest(ROOT / name) for name in
                ("strong_market_candidate_comparison.csv", "strong_market_2024_2025_resolution_matrix.csv",
                 "state_contribution_attribution.csv")}
    selector = comparison.set_index("candidate_id").loc["V3_SELECT075_REPLACEMENT"]
    facts = {"task_id": TASK, "baseline": "V3_RESEARCH_ONLY", "survivor": "V3_SELECT075_REPLACEMENT",
             "selector_geo_delta_pp": float(selector.delta_geo_vs_v3_pp),
             "selector_2024_delta_pp": float(selector.delta_2024_vs_v3_pp),
             "selector_2025_delta_pp": float(selector.delta_2025_vs_v3_pp),
             "selector_2019_holdout_delta_pp": float(selector.delta_2019_holdout_vs_v3_pp),
             "selector_worst_mdd": float(selector.worst_annual_mdd),
             "selector_loyo_matched_min_pp": float(selector.loyo_matched_delta_min_pp),
             "no_job4_5_authority": True, "no_2026": True, "advisory_only": True}
    checkpoint_questions = {
        "CANDIDATE_TRIAGE": ("Which exact candidate deserves research priority after overlap and matched tests?",
                             {"SELECT075_RESEARCH_VARIANT": "One bounded research survivor; no canonical promotion.",
                              "KEEP_V3": "Canonical V3 remains fixed.", "NEED_MORE_EVIDENCE": "Insufficient evidence."}),
        "MODEL_READINESS": ("How mature is this bounded Job4 selector result?",
                            {"RESEARCH_ONLY": "Exact historical replay, not production readiness.",
                             "NEED_MORE_EVIDENCE": "Additional validation is material."}),
        "DATA_READINESS": ("Which data/source readiness limitation dominates interpretation?",
                           {"PIT_PROXY_LIMIT": "Decision-time proxy source is not formally PIT-certified.",
                            "EXECUTION_FRICTION_LIMIT": "Zero-cost target-weight replay omits deployable friction.",
                            "NEED_MORE_EVIDENCE": "Cannot rank the limits."}),
        "INTERACTION_REVIEW": ("What bounded interaction most needs a separately authorized future check?",
                               {"SELECTOR_WITH_V3": "Selector .75 is a replacement, with V3 score/G retained.",
                                "STRONG_STATE_HETEROGENEITY": "2024 and 2025 selector attribution differs by fixed state.",
                                "NEED_MORE_EVIDENCE": "No reliable interaction priority."}),
        "TERMINAL_UNRESOLVED_RISK": ("What is the dominant unresolved risk at the Job4 user gate?",
                                     {"BENCHMARK_GAPS_REMAIN": "0050 gaps remain large despite common-direction improvement.",
                                      "PIT_AND_COST_READINESS": "Formal source and execution certification remain absent.",
                                      "NEED_MORE_EVIDENCE": "Abstain."}),
        "NEXT_RUNTIME_RECOMMENDATION": ("What next runtime is appropriate without Job4.5 authority?",
                                        {"USER_GATE_ONLY": "Stop after terminal sync and request separate user decision.",
                                         "NEED_MORE_EVIDENCE": "No next execution authorization."}),
    }
    checkpoints = []
    for name in CHECKPOINTS:
        if name in checkpoint_questions:
            question, choices = checkpoint_questions[name]
            record = evaluate_checkpoint(checkpoint=name,
                input_scope={"task_id": TASK, "question": question, "choices": choices},
                evidence_hashes=evidence, deterministic_facts=facts, adviser=adviser,
                deterministic_conflict=name in {"MODEL_READINESS", "DATA_READINESS", "TERMINAL_UNRESOLVED_RISK",
                                                "NEXT_RUNTIME_RECOMMENDATION"})
            if record["state"] != "INVOKED":
                raise ValueError("LIFECYCLE_JEV_UNAVAILABLE " + name)
        else:
            reason = "irrelevant_to_task" if name in {"BLOCKED_PRECHECK", "CLEANUP_QUARANTINE_TRIAGE"} else "deterministic_unique_answer"
            record = evaluate_checkpoint(checkpoint=name,
                input_scope={"task_id": TASK, "boundary": name}, evidence_hashes=evidence,
                deterministic_facts={"direct_preselection_jev_path": str(ROOT / "jev_strong_market_hypothesis_ranking.json")},
                skip_reason=reason)
        checkpoints.append(record)
    model = {field: "RESEARCH_ONLY_NOT_CERTIFIED" for field in MODEL_READINESS_FIELDS}
    model.update(maturity="RESEARCH_CANDIDATE", alpha_effect_evidence_strength="EXACT_MATCHED_BOTH_TARGET_YEARS",
                 cross_year_regime_robustness="POSITIVE_EIGHT_LOYO_DIAGNOSTIC_NOT_OOS",
                 strongest_year_dependence="V3_EX_2020_23p1143_PERCENT_SELECTOR_EX_2020_23p6375_PERCENT",
                 interaction_coverage_and_unresolved_interactions="FIVE_BOUNDED_NON_DUPLICATIVE_PROJECTIONS; NO_NEW_GRID",
                 parameter_neighborhood_stability="INHERITED_SELECT_065_070_075_PLATEAU; NO_NEW_V3_NEIGHBOR_GRID",
                 concentration_utilization_and_structural_side_effects="HOLDINGS_156p75_TO_136p84; LEADER_SHARE_36p83_TO_39p03_PERCENT",
                 downside_and_mdd_behavior="2022_AND_WORST_MDD_MODESTLY_WORSE_NO_NEW_NEGATIVE_YEAR",
                 turnover_cost_and_execution_sensitivity="ZERO_COST_REPLAY; TURNOVER_SIMILAR; COST_UNCERTIFIED",
                 benchmark_dependence="2024_2025_GAPS_STILL_LARGE; 2019_DEFERRED_HOLDOUT",
                 hindsight_and_leakage_risk="NO_YEAR_FEATURE; HISTORICAL_TARGET_YEAR_SELECTION_AND_PROXY_PIT_LIMIT",
                 candidate_uniqueness_vs_alternatives="SELECT075_ONLY_COMMON_DIRECTION_SURVIVOR",
                 reproducibility_and_lineage_state="EXACT_REPLAY_OUTPUTS_AND_SOURCE_MANIFEST_BOUND",
                 unresolved_material_paths="FORMAL_PIT_COST_AND_INDEPENDENT_VALIDATION; JOB4_5_USER_GATE")
    data = {field: "RESEARCH_ONLY" for field in DATA_READINESS_FIELDS}
    data.update(definition_complete=True, reference_complete=True, bytes_present=True, rebuildable=True,
                replay_verified=True, pit_certified=False, restore_tested=False,
                source_provenance_integrity="SOURCE_HASHES_AND_INHERITED_V3_IDENTITY_RECONCILED",
                decision_time_availability="PREVIOUS_SESSION_G_AND_ADJUSTED_0050; PRIOR_SIGNAL_REVENUE_SHARE",
                legacy_engine_or_semantic_incompatibility="OLD_ENGINE_ALLOCATION_AND_BETA_SLEEVE_EXCLUDED",
                missing_source_bytes_or_coverage="NO_MISSING_RESEARCH_BYTES; FORMAL_PIT_AND_COST_CERTIFICATION_OPEN",
                gap_impact_classification={"historical_proxy_PIT": "BLOCKING_PROMOTION",
                                           "transaction_cost_and_lot_execution": "BLOCKING_PROMOTION",
                                           "independent_validation": "MATERIAL_TO_INTERPRETATION"})
    runtime = {field: "ADVISORY_ONLY" for field in NEXT_RUNTIME_FIELDS}
    runtime.update(next_task_type="USER_GATE_ONLY_NO_JOB4_5_READY",
                   gpt_coordinator_model_class="GPT-6 Sol", gpt_reasoning_level="High",
                   codex_execution_profile="Only if separately authorized; exact Job4.5 decision envelope required",
                   rationale="Job4 research decision complete; 2019 and production decisions are outside current scope.",
                   context_scope=["README.md", "CENTRAL/CURRENT_STATUS.md", str(REPORT),
                                  "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"],
                   cold_paths_to_avoid=["DATA/Initials/", "2026 outcomes", "unrelated archives"],
                   expected_workload="User decision review only",
                   escalation_condition="Separate user authorization for Job4.5 or another governed reopen",
                   jev_start_and_decision_classes="Direct pre/post typed calls and six lifecycle calls recorded",
                   supporting_evidence_hashes=evidence, advisory_only=True)
    record = {"schema_version": 1, "task_id": TASK, "checkpoints": checkpoints,
              "model_readiness": model, "data_readiness": data, "plausible_next_step": True,
              "next_runtime_recommendation": runtime,
              "direct_live_calls": [{"stage": rec["stage"], "choice": rec["result"]["choice"],
                                     "evidence_sha256": rec["evidence_sha256"]} for rec in (pre, final)],
              "direct_live_call_sha256": {name: digest(ROOT / name) for name in
                                          ("jev_strong_market_hypothesis_ranking.json", "jev_strong_market_final_ranking.json")},
              "authority": "Jev advisory; deterministic guards and separate user decision control adoption."}
    audit_manifest(record)
    save(ROOT / "jev_lifecycle_checkpoints.json", record)


def provenance() -> None:
    base, fmb, original, current, labels, markets = inherited.load_inputs()
    original_hash = inherited.frame_hash(original)
    label_hash = inherited.frame_hash(labels)
    wrapper_hash = digest(Path(gxm.__file__))
    source = inherited.immutable_source_hashes()
    entries = []
    for candidate in CANDIDATES:
        pin_path = ROOT / "replays" / candidate / "candidate_input_fingerprint.json"
        pin = json.loads(pin_path.read_text())
        if pin["candidate_id"] != candidate or pin["source_hashes"] != source:
            raise ValueError("REPLAY_PIN_SOURCE_DRIFT " + candidate)
        if pin["engine_sha256"] != digest(Path("CODE/research/run_job4_target_weight_portfolio.py")):
            raise ValueError("REPLAY_PIN_ENGINE_DRIFT " + candidate)
        entries.append({"candidate_id": candidate, "execution_pin_path": str(pin_path),
                        "execution_pin_sha256": digest(pin_path),
                        "scored_frame_sha256": pin["scored_frame_sha256"],
                        "g_frame_sha256": pin["g_frame_sha256"],
                        "generated_g_profile_sha256": digest(ROOT / "generated_g_profiles" / f"{candidate.lower()}_g_ledger.csv"),
                        "execution_runner_sha256": pin["runner_sha256"],
                        "annual_sha256": digest(ROOT / "replays" / candidate / "yearly_metrics.csv")})
    save(ROOT / "replay_provenance_attestation.json", {
        "task_id": TASK, "status": "POST_REPLAY_INPUT_RECONCILIATION",
        "execution_pins_preserved_unmodified": True,
        "current_original_g_frame_sha256": original_hash,
        "current_diagnostic_labels_frame_sha256": label_hash,
        "current_gxm_wrapper_sha256": wrapper_hash,
        "current_replay_engine_sha256": digest(Path("CODE/research/run_job4_target_weight_portfolio.py")),
        "source_hashes": source, "candidate_outputs": entries,
        "cache_policy": "Existing execution pins are immutable; future replay after runner/wrapper/input change must fail closed or use a new verified candidate identity. This post-replay attestation is not a retroactive execution pin."})


def build() -> None:
    ROOT.mkdir(exist_ok=True)
    registry, prior = _registry_and_prior()
    errors = audit(registry, Path("."), previous=prior)
    if errors:
        raise ValueError("REGISTRY_NON_REGRESSION " + repr(errors))
    comparison = pd.read_csv(ROOT / "strong_market_candidate_comparison.csv").set_index("candidate_id")
    survivor = comparison.index[comparison.strict_survivor].tolist()
    if survivor != ["V3_SELECT075_REPLACEMENT"]:
        raise ValueError("SURVIVOR_SET_DRIFT " + repr(survivor))
    final = json.loads((ROOT / "jev_strong_market_final_ranking.json").read_text())
    if final["status"] != "LIVE_TYPED_RESPONSE" or final["result"]["choice"] not in final["choices"]:
        raise ValueError("FINAL_JEV_TYPED_CHOICE_INVALID")
    if set(final["choices"]) != {"KEEP_V3", "NEED_MORE_EVIDENCE",
                                  "ADOPT_STRONG_MARKET_VARIANT_V3_SELECT075_REPLACEMENT"}:
        raise ValueError("FINAL_JEV_GUARD_SET_DRIFT")
    save(ROOT / "strong_market_decision.json", {
        "task_id": TASK, "status": "COMPLETE_RESEARCH_DECISION", "canonical_baseline": "JOB4_RESEARCH_BASELINE_V3",
        "canonical_baseline_changed": False, "provisional_research_variant": survivor[0],
        "provisional_variant_not_production_or_freeze": True,
        "final_jev_choice_advisory_only": final["result"]["choice"],
        "benchmark_gap_closed": False, "strong_state_action_certified": False,
        "year2019": "NON_TARGET_HOLDOUT_UNRESOLVED", "job4_5_authorized": False,
        "uses_2026_outcomes": False,
        "terminal_gate": "JOB4_V3_STRONG_MARKET_CAPTURE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5"})
    lifecycle(comparison.reset_index())
    provenance()
    paths = [Path("CODE/research/run_job4_v3_strong_market.py"), Path(__file__),
             Path("CODE/research/run_job4_target_weight_portfolio.py"), Path(gxm.__file__),
             Path("CODE/research/run_job4_corrective_research.py"),
             Path("CODE/research/run_job4_baseline_v2_salvage.py"),
             Path("tests/test_job4_v3_strong_market.py"), Path(".github/workflows/governance.yml"),
             Path("CENTRAL/ACTIVE_JOB_CONTRACT.json"), Path("CENTRAL/MAINLINE_AUTHORIZATION.json"),
             Path("CENTRAL/CURRENT_STATUS.md"), Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"),
             REPORT, YELLOW, PRIOR_STATE / "state_signature_matrix.csv",
             PRIOR_V3 / "replays" / V3 / "yearly_metrics.csv",
             PRIOR_V3 / "replays" / V3 / "corrective_input_fingerprint.json",
             ROOT / "problem_brief.md", ROOT / "v3_component_overlap_map.csv",
             ROOT / "strong_market_state_signature.csv", ROOT / "strong_market_state_year_diagnostics.csv",
             ROOT / "bounded_candidate_design.json", ROOT / "strong_market_candidate_comparison.csv",
             ROOT / "strong_market_2024_2025_resolution_matrix.csv", ROOT / "state_contribution_attribution.csv",
             ROOT / "jev_strong_market_hypothesis_ranking.json", ROOT / "jev_strong_market_final_ranking.json",
             ROOT / "jev_lifecycle_checkpoints.json", ROOT / "strong_market_decision.json",
             ROOT / "replay_provenance_attestation.json"]
    paths += [PRIOR_V3 / "replays" / V3 / "nav" / f"{year}.csv" for year in range(2017, 2026)]
    for candidate in CANDIDATES:
        root = ROOT / "replays" / candidate
        paths.append(ROOT / "generated_g_profiles" / f"{candidate.lower()}_g_ledger.csv")
        paths += [root / "candidate_input_fingerprint.json", root / "yearly_metrics.csv",
                  root / "g_state_attribution.csv", root / "portfolio_nav_result.json",
                  root / "code_pnl_attribution.csv.gz"]
        paths += [root / "nav" / f"{year}.csv" for year in range(2017, 2026)]
    paths += [Path(p) for p in inherited.immutable_source_hashes()]
    if len(set(map(str, paths))) != len(paths):
        raise ValueError("DUPLICATE_LINEAGE_PATH")
    pd.DataFrame([{"path": str(path).replace("\\", "/"), "sha256_utf8_lf": digest(path),
                   "bytes": path.stat().st_size} for path in paths]).to_csv(
                       ROOT / "exact_lineage_source_manifest.csv", index=False)
    audit_manifest(json.loads((ROOT / "jev_lifecycle_checkpoints.json").read_text()))
    for row in pd.read_csv(ROOT / "exact_lineage_source_manifest.csv").itertuples(index=False):
        if digest(Path(row.path)) != row.sha256_utf8_lf:
            raise ValueError("LINEAGE_DRIFT " + row.path)
    annual_base = pd.read_csv(PRIOR_V3 / "replays" / V3 / "yearly_metrics.csv").set_index("year")
    contributions = pd.read_csv(ROOT / "state_contribution_attribution.csv")
    for candidate, group in contributions.groupby("candidate_id"):
        annual_path = PRIOR_V3 / "replays" / V3 / "yearly_metrics.csv" if candidate == "V3_GLOBAL" else ROOT / "replays" / candidate / "yearly_metrics.csv"
        annual = pd.read_csv(annual_path).set_index("year")
        for year, cells in group.groupby("year"):
            actual = float(np.log1p(annual.loc[year, "yearly_return"]))
            matched = actual - float(np.log1p(annual_base.loc[year, "yearly_return"]))
            if not np.isclose(cells.sum_daily_log_return.sum(), actual, atol=1e-10) or not np.isclose(cells.matched_log_delta_vs_v3.sum(), matched, atol=1e-10):
                raise ValueError("STATE_LOG_ATTRIBUTION_DRIFT")
    save(ROOT / "research_package_verification.json", {
        "task_id": TASK, "status": "PASS", "registry_audit_pass": True,
        "lifecycle_audit_pass": True, "all_lineage_hashes_match": True,
        "lineage_entries": len(paths), "all_candidate_year_state_logs_reconcile": True,
        "cap_and_red_guards_pass": bool(comparison.cap_invariants_pass.all() and comparison.red_zero.all()),
        "candidate_count": len(CANDIDATES), "uses_2026_outcomes": False,
        "exact_lineage_sha256": digest(ROOT / "exact_lineage_source_manifest.csv"),
        "decision_sha256": digest(ROOT / "strong_market_decision.json"),
        "jev_checkpoint_sha256": digest(ROOT / "jev_lifecycle_checkpoints.json")})
    print(json.dumps({"package": "PRE_REVIEW", "lineage_entries": len(paths)}))


def seal() -> None:
    registry, prior = _registry_and_prior()
    review_path = ROOT / "independent_semantic_review.json"
    review = json.loads(review_path.read_text())
    verification = json.loads((ROOT / "research_package_verification.json").read_text())
    if (review.get("status") != "PASS" or review.get("unresolved_findings") != [] or
        review.get("report_sha256") != digest(REPORT) or
        review.get("registry_sha256") != registry_digest(registry) or
        review.get("research_verification_sha256") != digest(ROOT / "research_package_verification.json") or
        verification.get("status") != "PASS"):
        raise ValueError("SEMANTIC_REVIEW_OR_VERIFICATION_BINDING_DRIFT")
    applicable = [q for q in registry["questions"] if "JOB4" in q["scope"]]
    manifest = {"schema_version": 1, "task_id": TASK, "mainline_job": "JOB4", "status": "COMPLETE",
        "terminal_state": "JOB4_V3_STRONG_MARKET_CAPTURE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5",
        "research_baseline": "JOB4_RESEARCH_BASELINE_V3", "provisional_variant": "V3_SELECT075_REPLACEMENT",
        "registry_sha256": registry_digest(registry),
        "inherited_conclusions": [{"question_id": q["question_id"], "status": q["status"],
                                   "canonical_conclusion": q["canonical_conclusion"]} for q in applicable],
        "path_claims": [{"question_id": q["question_id"], "path_id": path, "status": disposition}
                        for q in applicable for path, disposition in q["path_dispositions"].items()],
        "semantic_review": {"report_path": REPORT.as_posix(), "report_sha256": digest(REPORT),
                            "review_record_path": review_path.as_posix(), "review_record_sha256": digest(review_path)},
        "research_verification_path": (ROOT / "research_package_verification.json").as_posix(),
        "research_verification_sha256": digest(ROOT / "research_package_verification.json"),
        "decision_record_path": (ROOT / "strong_market_decision.json").as_posix(),
        "decision_record_sha256": digest(ROOT / "strong_market_decision.json"),
        "exact_lineage_path": (ROOT / "exact_lineage_source_manifest.csv").as_posix(),
        "exact_lineage_sha256": digest(ROOT / "exact_lineage_source_manifest.csv"),
        "jev_checkpoint_path": (ROOT / "jev_lifecycle_checkpoints.json").as_posix(),
        "jev_checkpoint_sha256": digest(ROOT / "jev_lifecycle_checkpoints.json"),
        "jev_status": "LIVE_TYPED_RESPONSE", "jev_integration_complete": True,
        "uses_2026_outcomes": False, "job4_5_ready_published": False, "freeze_authorized": False}
    save(ROOT / "terminal_manifest.json", manifest)
    contract = json.loads(Path("CENTRAL/ACTIVE_JOB_CONTRACT.json").read_text())
    errors = audit(registry, Path("."), previous=prior, manifest=manifest, contract=contract)
    if errors:
        raise ValueError("TERMINAL_REGISTRY_AUDIT " + repr(errors))
    print(json.dumps({"terminal_manifest": "PASS", "inherited_conclusions": len(applicable)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["build", "seal"])
    args = parser.parse_args()
    {"build": build, "seal": seal}[args.stage]()
