"""Verify and package the bounded Job4 Baseline V2 research transaction."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.run_job4_baseline_v2_yellow75 import ROOT, PRIOR, TASK, geometric
from tools.jev_checkpoints import CHECKPOINTS, fingerprint_input
from tools.research_conclusion_regression_audit import registry_digest

REPORT = Path("RESULTS/JOB4_BASELINE_V2_YELLOW75_INTERACTION_20260928.md")
REGISTRY = Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_lf(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def write(name: str, item: dict) -> None:
    (ROOT / name).write_text(json.dumps(item, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def verify() -> dict:
    interaction = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_annual.csv")
    summary = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv")
    candidates = pd.read_csv(ROOT / "salvage_candidate_long_horizon_comparison.csv")
    cube = pd.read_csv(ROOT / "salvage_composite_cell_summary.csv", dtype={"mask": str})
    ablation = pd.read_csv(ROOT / "salvage_composite_ablation.csv", dtype={"mask": str})
    design = json.loads((ROOT / "salvage_composite_design.json").read_text())
    if interaction.year.tolist() != list(range(2018, 2026)) or len(summary) != 4:
        raise ValueError("INCOMPLETE_INTERACTION_VECTOR")
    if set(summary.cell) != set("ABCD") or not summary.all_cap_invariants_pass.astype(str).eq("True").all():
        raise ValueError("INTERACTION_CAP_OR_CELL_FAILURE")
    for row in summary.itertuples(index=False):
        y = interaction[row.cell + "_yearly_return"]
        if not np.isclose(float(y.mean()), row.arithmetic_mean_return, atol=1e-12) or not np.isclose(
                geometric(y), row.geometric_mean_return, atol=1e-12):
            raise ValueError("INTERACTION_SUMMARY_MISMATCH")
    if not np.allclose(interaction.pair_interaction,
                       interaction.D_yearly_return-interaction.C_yearly_return-
                       interaction.B_yearly_return+interaction.A_yearly_return, atol=1e-12):
        raise ValueError("INTERACTION_ACCOUNTING_FAILURE")
    if len(candidates) != 7 or candidates.legacy_candidate_id.duplicated().any():
        raise ValueError("SALVAGE_CANDIDATE_COVERAGE_FAILURE")
    n = len(design["survivors"])+1
    if len(cube) != 2**n or len(ablation) != 8*(2**n-1) or cube["mask"].duplicated().any():
        raise ValueError("FACTORIAL_CUBE_COVERAGE_FAILURE")
    if not np.isclose(float(cube.loc[cube["mask"].eq("0"*n), "geometric_return"].iloc[0]),
                      float(summary.loc[summary.cell.eq("C"), "geometric_mean_return"].iloc[0]), atol=1e-12):
        raise ValueError("BASELINE_CUBE_NOOP_FAILURE")
    if not np.isclose(float(cube.loc[cube["mask"].eq("0"*(n-1)+"1"), "geometric_return"].iloc[0]),
                      float(summary.loc[summary.cell.eq("D"), "geometric_mean_return"].iloc[0]), atol=1e-12):
        raise ValueError("YELLOW_CUBE_NOOP_FAILURE")
    for year, rows in ablation.groupby("year"):
        full = rows.loc[rows["mask"].eq("1"*n)].iloc[0]
        if not np.isclose(rows.loc[rows["mask"].ne("0"*n), "effect"].sum(),
                          full.full_stack_increment, atol=1e-12):
            raise ValueError("FACTORIAL_MOBIUS_IDENTITY_FAILURE " + str(year))
    prior = json.loads((ROOT / "inherited_cell_verification.json").read_text())
    if prior["status"] != "PASS" or digest(Path(prior["inherited_c_annual"])) != prior["inherited_c_annual_raw_sha256"]:
        raise ValueError("INHERITED_C_BINDING_FAILURE")
    live = {name: json.loads((ROOT / name).read_text()) for name in (
        "jev_interaction_tradeoff.json", "jev_salvage_triage.json", "jev_survivor_ranking.json")}
    if any(record["status"] != "LIVE_TYPED_RESPONSE" for record in live.values()):
        raise ValueError("JEV_LIVE_CALL_INCOMPLETE")
    result = {"task_id": TASK, "status": "PASS", "fixed_invested_years": list(range(2018, 2026)),
              "yearly_reset_not_continuous_nav": True, "interaction_cell_count": 4,
              "interaction_annual_rows": 8, "active_salvage_candidates": 7,
              "new_baseline_v2_projections": int(candidates.projection_on_baseline_v2.sum()),
              "composite_survivors": design["survivors"], "composite_cell_count": len(cube),
              "composite_annual_ablation_rows": len(ablation),
              "all_cap_invariants_pass": True, "inherited_c_and_current_g_frame_hashes_verified": True,
              "all_required_jev_stages_live": True, "uses_2026_outcomes": False,
              "evidence_hash_mode": "UTF8_LF",
              "evidence_sha256": {p.name: digest_lf(p) for p in sorted(ROOT.glob("*.csv"))
                                  if p.name != "exact_lineage_source_manifest.csv"}}
    write("research_package_verification.json", result)
    print(json.dumps({k: result[k] for k in ("status", "composite_cell_count", "composite_annual_ablation_rows")}))
    return result


def decision() -> dict:
    summary = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv").set_index("cell")
    cube = pd.read_csv(ROOT / "salvage_composite_cell_summary.csv", dtype={"mask": str})
    comparison = pd.read_csv(ROOT / "salvage_candidate_long_horizon_comparison.csv")
    a, b, c, d = (summary.loc[key] for key in "ABCD")
    top = cube.sort_values("geometric_return", ascending=False).iloc[0]
    facts = {
        "fmb_current_geo": float(a.geometric_mean_return),
        "fmb_yellow75_geo": float(b.geometric_mean_return),
        "baseline_v2_current_geo": float(c.geometric_mean_return),
        "baseline_v2_yellow75_geo": float(d.geometric_mean_return),
        "yellow75_increment_geo": float(d.geometric_mean_return-c.geometric_mean_return),
        "yellow75_increment_geo_ex_strongest": float(d.geometric_ex_strongest_year-c.geometric_ex_strongest_year),
        "yellow75_2022_return_delta": float(d.return2022-c.return2022),
        "yellow75_2022_mdd_delta": float(d.mdd2022-c.mdd2022),
        "best_measured_cube_cell": str(top.candidate_id),
        "best_measured_cube_geo": float(top.geometric_return),
        "best_measured_cube_geo_increment_vs_baseline_v2": float(top.geometric_return-c.geometric_mean_return),
    }
    result = {"task_id": TASK, "status": "COMPLETE_RESEARCH_DECISION_PACKAGE",
              "terminal_gate": "JOB4_BASELINE_V2_YELLOW75_SALVAGE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5",
              "primary_objective": "MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN",
              "annual_vector_definition": "exp(mean(log(1+yearly_return_2018_to_2025)))-1; YEARLY_RESET diagnostic, not continuous funded NAV",
              "canonical_research_baseline": "ROBUST_SELECT110_SEL070_WITH_CURRENT_G",
              "canonical_baseline_maturity": "PRE_EXECUTION_RESEARCH_BASELINE/PIT_PROXY_RESEARCH_ONLY/NOT_FROZEN",
              "prior_incumbent_evidence": "FRONT_MIDDLE_BACK",
              "preferred_g_research_variant": "BASELINE_V2_YELLOW75",
              "preferred_g_is_not_canonical_baseline": True,
              "salvage_composite_is_user_gate_alternative_not_auto_adopted": True,
              "measured_facts": facts,
              "eligible_individuals": comparison.loc[(comparison.geometric_increment>0) &
                  (comparison.geometric_increment_ex_largest_gain_year>0),
                  "legacy_candidate_id"].tolist(),
              "governance": {"job4_5_authorized": False, "freeze_authorized": False,
                             "production_promotion_authorized": False, "uses_2026_outcomes": False,
                             "quarantine_archive_deletion_authorized": False},
              "evidence": ["yellow75_baseline_v2_interaction_annual.csv",
                           "yellow75_baseline_v2_interaction_summary.csv",
                           "salvage_candidate_long_horizon_comparison.csv",
                           "salvage_composite_ablation.csv", "salvage_composite_cell_summary.csv",
                           "jev_survivor_ranking.json"]}
    write("decision_record.json", result)
    return result


def _checkpoint(name: str, *, call: dict | None = None, reason: str | None = None,
                effect: bool = False, facts: dict | None = None) -> dict:
    spec = CHECKPOINTS[name]
    scope = call["input_scope"] if call else {"task": TASK, "boundary": name}
    evidence = {"sha256": call["evidence_sha256"]} if call else {
        "sha256": digest(ROOT / "decision_record.json")}
    facts = facts if facts is not None else (call["deterministic_facts"] if call else {})
    fingerprint = fingerprint_input(name, scope, evidence, facts)
    return {"checkpoint": name, "decision_class": spec["decision_class"],
            "risk_level": spec["risk_level"], "jev_invoked": call is not None,
            "input_scope": scope, "input_evidence_hashes_or_compact_fingerprint": {"sha256": fingerprint},
            "input_fingerprint": fingerprint, "result": call.get("result") if call else None,
            "confidence_or_uncertainty": call.get("confidence") if call else None,
            "deterministic_facts": facts,
            "advisory_effect": ("ADVISORY_MAY_RANK_LAWFUL_PATHS_SUBJECT_TO_EVIDENCE" if call else "NONE"),
            "override_or_fallback": ("ADVISORY_RETAINED_NONAUTHORITATIVE" if call else "DETERMINISTIC_FALLBACK"),
            "material_effect": effect, "skip_reason": None if call else reason,
            "state": "INVOKED" if call else "SKIPPED",
            **({"service_metadata": call["service_metadata"], "source_recorded_at_utc": call["called_at_utc"]}
               if call else {})}


def lifecycle() -> dict:
    live = {name: json.loads((ROOT / name).read_text()) for name in (
        "jev_interaction_tradeoff.json", "jev_salvage_triage.json", "jev_survivor_ranking.json")}
    prior = json.loads((PRIOR / "jev_lifecycle_checkpoints.json").read_text())
    model = dict(prior["model_readiness"])
    model.update(maturity="RESEARCH_CANDIDATE",
                 alpha_effect_evidence_strength="Matched Baseline V2 2x2 and seven lawful salvage comparisons; Yellow75 +0.9185 pp geometric vs Current G. Historical adaptive candidate selection, not independent validation.",
                 cross_year_regime_robustness="2018-2025 YEARLY_RESET; Yellow75 2022 return/MDD worsen, strongest-year-excluded geometric increment stays positive.",
                 strongest_year_dependence="Current-G Baseline V2 inherited Select070 increment vs FMB remains +1.4142 pp with 2020 excluded. In this task Yellow75 adds +0.3596 pp geometric vs Baseline V2 after excluding strongest-return 2020; the full GREEN Ret20 plus Middle1.3 plus Yellow75 cube endpoint adds +1.0611 pp vs Baseline V2 after excluding its largest incremental year 2020.",
                 interaction_coverage_and_unresolved_interactions="Exact 2x2 and bounded same-engine salvage factorial cube; no exhaustive new-family search or Job4.5 execution claim.",
                 parameter_neighborhood_stability="Inherited corrected Select .65/.70/.75 plateau and .80 reversal remain a bounded local neighborhood, not new tuning. This task reuses the fixed .70 Baseline V2 and already tested Ret20/Middle1.3 definitions; no new threshold sweep.",
                 concentration_utilization_and_structural_side_effects="Inherited Current-G Baseline V2 has about 163 mean effective holdings versus FMB 331 and leader capital-day share 36.33% versus 26.47%. Current-task matched Yellow75 mean utilization is 70.1590% versus Baseline V2 Current G 69.3926%; composite concentration and actionability are research diagnostics, not certified execution.",
                 downside_and_mdd_behavior="Current task: Baseline V2 Yellow75 2022 return/MDD -3.8050%/-11.3236% versus Current G -3.1673%/-10.7358%; worst annual MDD about -22.0744% versus -22.0742%. Full salvage composite Yellow75 2022 return/MDD -3.6135%/-11.1905%, worst annual MDD -22.0921%. Inherited Baseline V2-vs-FMB tradeoff remains distinct.",
                 turnover_cost_and_execution_sensitivity="Current matched 2x2 turnover is recorded per year. Inherited exact selected-baseline 5/10/25-bps sensitivity is diagnostic only; no fresh calibrated-cost or action-budget replay for the new Yellow75/salvage composite. Execution viability unproven.",
                 candidate_uniqueness_vs_alternatives="User-adopted Current-G Baseline V2 retained; Yellow75 preferred G research variant and salvage alternatives remain separately identified.",
                 reproducibility_and_lineage_state="Current task pins inherited C scored/G/source hashes, exact A/B no-op, full A/B/D replays, seven salvage comparisons, eight matched composite cells and 56 annual effects. External/ignored source restore and clean-clone reproduction are not claimed.",
                 unresolved_material_paths="Formal PIT/source certification, clean-clone external restore, realistic execution friction, independent out-of-sample confirmation and separate user Job4.5 decision.")
    data = dict(prior["data_readiness"])
    data.update(reference_complete="All inherited C/G pins and new annual/cube evidence have local exact hashes; transient ingress is not terminal authority.",
                replay_verified="Matched A/B/D full replay, inherited C frame/source hashes, all eight annual vectors, cap checks and factorial identities verified.",
                legacy_engine_or_semantic_incompatibility="Old-engine ledger classified separately; only existing corrected-carrier outputs reused or exact Baseline V2 projections run. Cross-engine gains not added.")
    next_runtime = dict(prior["next_runtime_recommendation"])
    next_runtime.update(next_task_type="USER_GATE_ONLY; no Job4.5 READY or automatic execution",
                        gpt_coordinator_model_class="GPT-6 Sol for a compact user-gate decision review; advisory only",
                        gpt_reasoning_level="High",
                        codex_execution_profile="If Job4.5 is separately authorized, GPT-6 Astra/High for the semantic execution task; smaller models only for bounded mechanical checks.",
                        context_scope=["README.md", "CENTRAL/CURRENT_STATUS.md", "CENTRAL/ACTIVE_JOB_CONTRACT.json",
                                       "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json", REPORT.as_posix(),
                                       (ROOT / "terminal_manifest.json").as_posix()],
                        rationale="The bounded Job4 interaction/salvage is complete, but promotion/PIT and Job4.5 are reserved user decisions.",
                        jev_start_and_decision_classes="Live typed interaction, salvage triage and final survivor ranking recorded; next task should invoke Jev only at material lawful choices, never as authority.",
                        advisory_only=True)
    checkpoints = []
    for name in CHECKPOINTS:
        call = (live["jev_salvage_triage.json"]["calls"][0] if name == "CANDIDATE_TRIAGE" else
                live["jev_interaction_tradeoff.json"]["calls"][0] if name == "INTERACTION_REVIEW" else
                live["jev_survivor_ranking.json"]["calls"][0] if name == "TERMINAL_UNRESOLVED_RISK" else None)
        reason = ("deterministic_unique_answer" if name in ("TASK_START_CONTEXT", "MODEL_READINESS",
                  "DATA_READINESS", "NEXT_RUNTIME_RECOMMENDATION") else "no_meaningful_decision") if call is None else None
        checkpoints.append(_checkpoint(name, call=call, reason=reason,
                                       effect=name == "CANDIDATE_TRIAGE"))
    result = {"schema_version": 1, "task_id": TASK, "checkpoints": checkpoints,
              "model_readiness": model, "data_readiness": data,
              "plausible_next_step": True, "next_runtime_recommendation": next_runtime,
              "live_call_evidence": {name: digest(ROOT / name) for name in live},
              "authority": "Typed Jev advice informs lawful ranking; deterministic evidence and user gate control all adoption."}
    write("jev_lifecycle_checkpoints.json", result)
    return result


def lineage() -> None:
    paths = [Path("CODE/research") / p for p in (
        "run_job4_baseline_v2_yellow75.py", "job4_baseline_v2_salvage.py",
        "job4_baseline_v2_jev.py", "run_job4_baseline_v2_salvage.py", "package_job4_baseline_v2.py")]
    paths += [ROOT / name for name in (
        "inherited_cell_verification.json", "yellow75_baseline_v2_interaction_annual.csv",
        "yellow75_baseline_v2_interaction_summary.csv", "interaction_decision_metrics.json",
        "research_registry_stage_a_snapshot.json", "legacy_candidate_salvage_registry.csv",
        "objective_function_reclassification_summary.json", "salvage_candidate_long_horizon_comparison.csv",
        "salvage_composite_design.json", "salvage_composite_cell_summary.csv",
        "salvage_composite_ablation.csv", "jev_interaction_tradeoff.json", "jev_salvage_triage.json",
        "jev_survivor_ranking.json", "decision_record.json", "research_package_verification.json",
        "jev_lifecycle_checkpoints.json")]
    paths += [ROOT / "replays" / candidate / "yearly_metrics.csv" for candidate in sorted(
        p.name for p in (ROOT / "replays").iterdir() if p.is_dir())]
    paths += [PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv",
              PRIOR / "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"]
    with (ROOT / "exact_lineage_source_manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("path", "sha256", "hash_mode", "role"))
        for path in paths:
            inherited_raw_pin = path.is_relative_to(PRIOR)
            mode = "RAW_BYTES" if inherited_raw_pin else "UTF8_LF"
            writer.writerow((path.as_posix(), digest(path) if inherited_raw_pin else digest_lf(path),
                             mode, "INHERITED_EXACT_RAW_PIN" if inherited_raw_pin else "TASK_EVIDENCE_OR_PINNED_INPUT"))


def manifest() -> None:
    registry = json.loads(REGISTRY.read_text())
    contract = json.loads(Path("CENTRAL/ACTIVE_JOB_CONTRACT.json").read_text())
    review_path = ROOT / "independent_semantic_review.json"
    inherited = [{"question_id": q["question_id"], "status": q["status"],
                  "canonical_conclusion": q["canonical_conclusion"]}
                 for q in registry["questions"] if "JOB4" in q["scope"]]
    claims = [{"question_id": q["question_id"], "path_id": path,
               "status": q["path_dispositions"][path]}
              for q in registry["questions"] if "JOB4" in q["scope"] for path in q["tested_paths"]]
    result = {"schema_version": 1, "task_id": TASK, "mainline_job": "JOB4", "status": "COMPLETE",
              "terminal_state": contract["execution_scope"]["terminal_gate"],
              "jev_status": "LIVE_TYPED_RESPONSE", "jev_integration_complete": True,
              "registry_sha256": registry_digest(registry), "inherited_conclusions": inherited,
              "path_claims": claims,
              "semantic_review": {"report_path": REPORT.as_posix(), "report_sha256": digest(REPORT),
                                  "review_record_path": review_path.as_posix(),
                                  "review_record_sha256": digest(review_path)},
              "verification": json.loads((ROOT / "research_package_verification.json").read_text()),
              "decision_record_path": (ROOT / "decision_record.json").as_posix(),
              "exact_lineage_path": (ROOT / "exact_lineage_source_manifest.csv").as_posix(),
              "jev_checkpoint_path": (ROOT / "jev_lifecycle_checkpoints.json").as_posix()}
    write("terminal_manifest.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare", "manifest"))
    args = parser.parse_args()
    if args.stage == "prepare":
        verify()
        decision()
        lifecycle()
        lineage()
    else:
        manifest()
