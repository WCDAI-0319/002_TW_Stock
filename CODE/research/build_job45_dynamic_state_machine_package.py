"""Build the deterministic terminal evidence for the bounded Job45 DSM reopen."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pandas as pd

from tools import jev_checkpoints


ROOT = Path("DATA/derived/job45_dynamic_state_machine_20260929")
TASK = "JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929"
REPORT = Path("RESULTS/JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929.md")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha_lf(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def metrics(candidate: str) -> dict[str, object] | None:
    folder = ROOT / "replays" / candidate
    rejection = folder / "feasibility_rejection.json"
    if rejection.exists():
        value = json.loads(rejection.read_text(encoding="utf-8"))
        return {"candidate_id": candidate, "status": value["status"],
                "reason": value["reason"], "performance_rank_eligible": False}
    yearly_path = folder / "yearly_metrics.csv"
    if not yearly_path.exists():
        return None
    yearly = pd.read_csv(yearly_path)
    if sorted(yearly.year.astype(int).unique()) != list(range(2017, 2026)):
        raise ValueError(f"incomplete 2017-2025 chain: {candidate}")
    chain = float((1 + yearly.yearly_return.fillna(0)).prod())
    navs = [pd.read_csv(path) for path in sorted((folder / "nav").glob("*.csv"))]
    nav = pd.concat(navs, ignore_index=True)
    total_actions = nav.maximum_total_actions_count.astype(int)
    cash_nonnegative = bool((nav.cash_close >= -1e-8).all())
    no_leverage = bool((nav.gross_close <= nav.nav_close + 1e-6).all())
    accounting_error = float((nav.nav_close - nav.cash_close - nav.gross_close).abs().max())
    source_fingerprint = json.loads((folder / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    run_result = json.loads((folder / "portfolio_nav_result.json").read_text(encoding="utf-8"))
    values = {
        "candidate_id": candidate,
        "status": "COMPLETED_GUARDS_PASS",
        "performance_rank_eligible": True,
        "uses_2026_outcomes": False,
        "coverage_years": "2017-2025",
        "transaction_cost_bps": float(json.loads((folder / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))["transaction_cost_bps"]),
        "terminal_wealth_x": chain,
        "same_chain_geometric_return": chain ** (1 / 9) - 1,
        "annual_returns": {str(int(row.year)): float(row.yearly_return) for row in yearly.itertuples()},
        "worst_annual_mdd": float(yearly.mdd.min()),
        "max_total_actions_per_day": int(total_actions.max()),
        "days_over_action10": int((total_actions > 10).sum()),
        "mean_total_actions_per_day": float(total_actions.mean()),
        "p95_total_actions_per_day": float(total_actions.quantile(0.95)),
        "max_cap_shortfall": float(run_result["maximum_cap_shortfall"]),
        "all_cap_invariants_pass": bool(run_result["all_cap_invariants_pass"]),
        "cash_nonnegative": cash_nonnegative,
        "no_leverage": no_leverage,
        "accounting_reconciliation_max_abs": accounting_error,
        "all_daily_open_cap_invariants_pass": bool(nav.open_cap_invariant.astype(bool).all()),
        "mean_cash_fraction": float((nav.cash_close / nav.nav_close).mean()),
        "mean_g_required_cash_fraction": float((nav.g_required_cash / nav.nav_close).mean()),
        "mean_opportunity_required_cash_fraction": float((nav.opportunity_required_cash / nav.nav_close).mean()),
        "mean_avoidable_idle_cash_fraction": float((nav.avoidable_idle_cash / nav.nav_close).mean()),
        "mean_desired_slots": float(nav.desired_slot_count.mean()),
        "max_desired_slots": int(nav.desired_slot_count.max()),
        "mean_strong_opportunity_breadth": float(nav.strong_opportunity_breadth.mean()),
        "mean_eligible_opportunities": float(nav.eligible_opportunity_count.mean()),
        "dynamic_entries": int(nav.dynamic_entries_cumulative.max()),
        "dynamic_replacements": int(nav.dynamic_replacements_cumulative.max()),
        "dynamic_weak_exits": int(nav.dynamic_weak_exits_cumulative.max()),
        "max_g_utilization": float(nav.mean_g_utilization.max()),
        "mean_open_gross_exposure_fraction": float((nav.gross_open / nav.opening_nav).mean()),
        "source_candidate_pin_sha256": source_fingerprint["source_candidate_pin_sha256"],
        "scored_frame_sha256": source_fingerprint["scored_frame_sha256"],
        "engine_sha256": source_fingerprint["engine_sha256"],
        "fingerprint_sha256": sha(folder / "candidate_input_fingerprint.json"),
        "yearly_metrics_sha256": sha(yearly_path),
        "portfolio_nav_result_sha256": sha(folder / "portfolio_nav_result.json"),
    }
    return values


def main() -> None:
    dispositions = pd.read_csv(ROOT / "candidate_run_dispositions.csv")
    ids = list(dict.fromkeys(dispositions.candidate_id.astype(str)))
    records = [metrics(candidate) for candidate in ids]
    records = [record for record in records if record]
    summary = pd.DataFrame(records)
    summary.to_csv(ROOT / "candidate_terminal_summary.csv", index=False)

    primary = summary[summary.transaction_cost_bps.eq(10.0) & summary.performance_rank_eligible.eq(True)].copy()
    if not (primary.cash_nonnegative.all() and primary.no_leverage.all()
            and primary.all_daily_open_cap_invariants_pass.all()
            and primary.accounting_reconciliation_max_abs.max() < 1e-6
            and primary.days_over_action10.eq(0).all()):
        raise ValueError("terminal research guard matrix did not pass")
    primary = primary.sort_values(["terminal_wealth_x", "candidate_id"], ascending=[False, True])
    winner = primary.iloc[0]
    matrix = pd.read_csv(ROOT / "matched_seven_cell_causal_matrix.csv")
    realized = []
    for row in matrix.to_dict("records"):
        listed = [item for item in str(row["candidate_ids"]).split(";") if item]
        valid = primary.loc[primary.candidate_id.isin(listed)]
        rejected = [item for item in listed if item not in set(primary.candidate_id)]
        comparator_ids = [item for item in str(row["matched_comparator_ids"]).split(";") if item]
        comps = primary.loc[primary.candidate_id.isin(comparator_ids)]
        best = valid.sort_values(["terminal_wealth_x", "candidate_id"], ascending=[False, True]).head(1)
        realized.append({
            **row,
            "completed_candidate_ids": ";".join(valid.candidate_id.astype(str)),
            "rejected_candidate_ids": ";".join(rejected),
            "matched_comparator_terminal_wealth_x": float(comps.iloc[0].terminal_wealth_x) if not comps.empty else math.nan,
            "best_feasible_candidate_id": str(best.iloc[0].candidate_id) if not best.empty else "NONE",
            "best_feasible_terminal_wealth_x": float(best.iloc[0].terminal_wealth_x) if not best.empty else math.nan,
            "best_minus_comparator_wealth_x": (float(best.iloc[0].terminal_wealth_x - comps.iloc[0].terminal_wealth_x)
                                                if not best.empty and not comps.empty else math.nan),
            "interpretation": "FEASIBILITY_FILTERED_MATCHED_COMPARISON; rejected cells are not assigned performance",
        })
    matrix_result = pd.DataFrame(realized)
    matrix_result.to_csv(ROOT / "matched_seven_cell_causal_matrix_results.csv", index=False)

    cost = summary[summary.candidate_id.isin(["DSM_K1_COST05", "DSM_K1", "DSM_K1_COST25",
                                               "DSM_K5_GSCALED_COST05", "DSM_K5_GSCALED",
                                               "DSM_K5_GSCALED_COST25"])].copy()
    cost = cost[["candidate_id", "transaction_cost_bps", "terminal_wealth_x", "same_chain_geometric_return",
                 "worst_annual_mdd", "max_total_actions_per_day", "days_over_action10"]]
    cost.to_csv(ROOT / "serious_survivor_cost_sensitivity.csv", index=False)

    cash = primary[["candidate_id", "mean_cash_fraction", "mean_g_required_cash_fraction",
                    "mean_opportunity_required_cash_fraction", "mean_avoidable_idle_cash_fraction",
                    "mean_desired_slots", "max_desired_slots", "mean_strong_opportunity_breadth",
                    "mean_eligible_opportunities", "dynamic_entries", "dynamic_replacements",
                    "dynamic_weak_exits"]]
    cash.to_csv(ROOT / "idle_cash_and_capacity_diagnostics.csv", index=False)
    target_wealth = 1.5 ** 9
    baseline_v4 = 6.145457646498855
    prior_a10 = 5.37205626623512
    k3 = float(primary.loc[primary.candidate_id.eq("DSM_K3"), "terminal_wealth_x"].iloc[0])
    k5 = float(primary.loc[primary.candidate_id.eq("DSM_K5"), "terminal_wealth_x"].iloc[0])
    gap_rows = [
        {"layer": "50_PERCENT_CAGR_ASPIRATION", "candidate_or_reference": "TARGET", "wealth_x": target_wealth,
         "delta_vs_v4_x": target_wealth - baseline_v4, "interpretation": "50% CAGR over nine annual periods; aspiration, not gate"},
        {"layer": "UPSTREAM_ALPHA_SELECTION", "candidate_or_reference": "FIXED_V4", "wealth_x": baseline_v4,
         "delta_vs_v4_x": 0.0, "interpretation": "No upstream signal change in DSM; scored input SHA matches fixed V4"},
        {"layer": "INCUMBENT_ACTION10_REFERENCE", "candidate_or_reference": "A10_Q90_D10_ADV25", "wealth_x": prior_a10,
         "delta_vs_v4_x": prior_a10 - baseline_v4, "interpretation": "Not comparable for strict total Action10: up to 180 routine plus mandatory events/day"},
        {"layer": "G_RISK_CAPACITY", "candidate_or_reference": "DSM_K1", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": float(winner.terminal_wealth_x) - baseline_v4, "interpretation": f"Fixed inherited G; mean G-required cash {winner.mean_g_required_cash_fraction:.6f}; no G rule relaxed"},
        {"layer": "OPPORTUNITY_CAPACITY", "candidate_or_reference": "DSM_K1", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": float(winner.terminal_wealth_x) - baseline_v4, "interpretation": f"Mean opportunity-required cash {winner.mean_opportunity_required_cash_fraction:.6f}; weak exits observed={int(winner.dynamic_weak_exits)}; no weak-exit effect claimed"},
        {"layer": "DYNAMIC_K_CONCENTRATION", "candidate_or_reference": "DSM_K1_VS_K5", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": float(winner.terminal_wealth_x) - k5, "interpretation": f"Matched 10bps wealth difference K1 minus K5 = {float(winner.terminal_wealth_x)-k5:.6f}x; K3={k3:.6f}x; downside worsens at K1"},
        {"layer": "CAPITAL_ALLOCATION", "candidate_or_reference": "DSM_K1_POWER125_VS_K1", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": 0.0, "interpretation": "K1 allocation-power 1.25 ties K1 at 10bps; no measured concentration-weight benefit"},
        {"layer": "WINNER_PERSISTENCE_AND_REPLACEMENT", "candidate_or_reference": "DSM_K1", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": 0.0, "interpretation": f"Observed replacements={int(winner.dynamic_replacements)}; weak exits=0; no causal return lift isolated"},
        {"layer": "WEAK_NO_FOLLOW_THROUGH", "candidate_or_reference": "DSM_K1", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": 0.0, "interpretation": "No weak exits among feasible candidates; 2025 no-follow-through repair is NOT DEMONSTRATED; exact D72 timing remains open"},
        {"layer": "BULL_EXPANSION", "candidate_or_reference": "EXPANSION_CANDIDATES", "wealth_x": math.nan,
         "delta_vs_v4_x": math.nan, "interpretation": "All tested expansions rejected by strict total Action10 under G/lifecycle contraction; no performance assigned"},
        {"layer": "ACTION10_FEASIBILITY", "candidate_or_reference": "DSM_K1", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": float(winner.terminal_wealth_x) - baseline_v4,
         "interpretation": f"mean/p95/max actions {winner.mean_total_actions_per_day:.3f}/{winner.p95_total_actions_per_day:.0f}/{winner.max_total_actions_per_day}; days>10=0"},
        {"layer": "RESIDUAL_50_PERCENT_GAP", "candidate_or_reference": "DSM_K1_AT_10BPS", "wealth_x": float(winner.terminal_wealth_x),
         "delta_vs_v4_x": float(winner.terminal_wealth_x) - target_wealth,
         "interpretation": "No residual wealth gap at the 10bps primary assumption; this does not remove downside/PIT/execution risks"},
        {"layer": "COST_STRESS_25BPS", "candidate_or_reference": "DSM_K1_COST25", "wealth_x": float(summary.loc[summary.candidate_id.eq("DSM_K1_COST25"), "terminal_wealth_x"].iloc[0]),
         "delta_vs_v4_x": float(summary.loc[summary.candidate_id.eq("DSM_K1_COST25"), "terminal_wealth_x"].iloc[0]) - target_wealth,
         "interpretation": "Still above the 50% CAGR aspiration under uncalibrated 25bps sensitivity"},
    ]
    gap = pd.DataFrame(gap_rows)
    gap.to_csv(ROOT / "architecture_gap_decomposition.csv", index=False)

    refs = []
    primary_map = primary.set_index("candidate_id")
    v4 = pd.read_csv("DATA/derived/job45_execution_abstraction_20260929/replays/EXACT_COST10/yearly_metrics.csv")
    a10 = pd.read_csv("DATA/derived/job45_action10_reopen_20260929/replays/A10_Q90_D10_ADV25_COST10/yearly_metrics.csv")
    dsm = pd.read_csv(ROOT / "replays/DSM_K1/yearly_metrics.csv")
    years = [2019, 2020, 2021, 2024, 2025]
    for year in years:
        vals = {
            "FIXED_V4": float(v4.loc[v4.year.eq(year), "yearly_return"].iloc[0]),
            "PRIOR_A10_Q90_D10_ADV25": float(a10.loc[a10.year.eq(year), "yearly_return"].iloc[0]),
            "DSM_K1": float(dsm.loc[dsm.year.eq(year), "yearly_return"].iloc[0]),
        }
        for candidate, result in vals.items():
            refs.append({"year": year, "candidate_id": candidate, "annual_return": result,
                         "diagnostic_role": "2019_NON_TARGET" if year == 2019 else ("2020_2021_ACTION10_CAPTURE" if year in (2020, 2021) else "2024_2025_PRIMARY_FAILURE_DIAGNOSTIC"),
                         "prior_a10_total_action_comparable": False if candidate == "PRIOR_A10_Q90_D10_ADV25" else None})
    pd.DataFrame(refs).to_csv(ROOT / "incumbent_year_comparison.csv", index=False)
    year_rows = []
    for row in primary.to_dict("records"):
        for year, value in row["annual_returns"].items():
            year_rows.append({"candidate_id": row["candidate_id"], "year": int(year), "annual_return": value,
                              "role": "YEARLY_RESET_DIAGNOSTIC_NOT_INDEPENDENT_OUT_OF_SAMPLE"})
    pd.DataFrame(year_rows).to_csv(ROOT / "annual_cohort_diagnostics.csv", index=False)

    guards = summary[["candidate_id", "status", "performance_rank_eligible", "uses_2026_outcomes", "coverage_years",
                      "mean_total_actions_per_day", "p95_total_actions_per_day", "max_total_actions_per_day",
                      "days_over_action10", "max_cap_shortfall", "all_cap_invariants_pass",
                      "all_daily_open_cap_invariants_pass", "cash_nonnegative", "no_leverage",
                      "accounting_reconciliation_max_abs", "source_candidate_pin_sha256", "scored_frame_sha256",
                      "engine_sha256", "fingerprint_sha256", "yearly_metrics_sha256"]].copy()
    guards.to_csv(ROOT / "research_guard_matrix.csv", index=False)

    # Typed lifecycle: adviser absence is explicit and deterministic facts remain authoritative.
    policy_path = Path("CENTRAL/SKILL_ROUTING_POLICY.json")
    jev_checkpoints.load_jev_policy(policy_path)
    facts = {
        "task_id": TASK,
        "primary_survivor_count": int(len(primary)),
        "lawful_primary_candidate_count": int(len(primary)),
        "winner": str(winner.candidate_id),
        "winner_terminal_wealth_x": float(winner.terminal_wealth_x),
        "winner_same_chain_cagr": float(winner.same_chain_geometric_return),
        "all_expansion_candidates_rejected": bool(matrix_result.loc[matrix_result.cell_id.eq("EXPANSION_G_ACTION10"), "rejected_candidate_ids"].str.len().gt(0).all()),
        "uses_2026_outcomes": False,
        "freeze_status": "NOT_FROZEN",
    }
    checkpoints = []
    for name in jev_checkpoints.CHECKPOINTS:
        evidence = {
            "terminal_summary": sha(ROOT / "candidate_terminal_summary.csv"),
            "seven_cell_results": sha(ROOT / "matched_seven_cell_causal_matrix_results.csv"),
            "active_contract": sha(Path("CENTRAL/ACTIVE_JOB_CONTRACT.json")),
        }
        scoped_facts = dict(facts)
        if name == "MODEL_READINESS":
            scoped_facts["model_maturity"] = "PROMOTION_BLOCKED"
            scoped_facts["key_risk"] = "concentration_and_year_dependence"
        elif name == "DATA_READINESS":
            scoped_facts["pit_certified"] = False
            scoped_facts["execution_abstraction"] = "CONTINUOUS_FRACTIONAL_EQUIVALENT"
        elif name == "INTERACTION_REVIEW":
            scoped_facts["matched_cell_count"] = 7
            scoped_facts["expansion_feasible"] = False
        elif name == "NEXT_RUNTIME_RECOMMENDATION":
            scoped_facts["next_gate"] = "USER_DECISION_ON_RESEARCH_FINALIST_OR_SOURCE_EXECUTION_INTAKE"
        record = jev_checkpoints.evaluate_checkpoint(
            checkpoint=name,
            input_scope={"task_id": TASK, "phase": "terminal_job45_dynamic_state_machine_research"},
            evidence_hashes=evidence,
            deterministic_facts=scoped_facts,
            skip_reason="jev_unavailable",
        )
        checkpoints.append(record)
    readiness_model = {
        "maturity": "PROMOTION_BLOCKED",
        "alpha_effect_evidence_strength": "POSITIVE_FOR_K1_WITHIN_THIS_HISTORICAL_RESEARCH_CARRIER; not independent alpha certification",
        "cross_year_regime_robustness": "WEALTH_SURVIVES_5_10_25_BPS; not broad regime robustness; severe 2020 loss and 2021 concentration",
        "strongest_year_dependence": "K1 2021 is the largest positive yearly contribution; K1 also loses in 2020",
        "interaction_coverage_and_unresolved_interactions": "Seven matched causal cells recorded; all expansion paths fail strict total Action10 G contraction feasibility",
        "parameter_neighborhood_stability": "K1 Q75/margin10/margin50/power125 tie at 10 bps; evidence is concentrated in K1 structural slot setting, not broad neighborhood diversification",
        "concentration_utilization_and_structural_side_effects": "Mean cash is about 35%; most is G-required or opportunity-required; avoidable idle about 0.2%; single-slot routing is concentrated",
        "downside_and_mdd_behavior": "K1 worst annual MDD about -59.66%; material unresolved downside risk",
        "turnover_cost_and_execution_sensitivity": "10 actions/day guard passed on feasible set; K1 and K5_GSCALED retain ranking at 5/10/25 bps; assumed costs are uncalibrated",
        "benchmark_dependence": "Prior V4 and Action10 incumbents retained as reference; this task uses highest same-chain wealth only among feasible DSM candidates",
        "hindsight_and_leakage_risk": "No 2026 outcomes used; 2017-2025 yearly resets are historical research and not an untouched future holdout",
        "candidate_uniqueness_vs_alternatives": "K1 is top feasible primary candidate; K1 local variants tie exactly at primary cost; broader K values and expansions rejected by hard action feasibility",
        "reproducibility_and_lineage_state": "Input, engine, source pins and outputs SHA-bound; regression tests and exact-SHA CI pending terminal push",
        "unresolved_material_paths": "integer/board-lot execution, calibrated slippage, exact capacity/fills, point-in-time source certification, independent out-of-sample validation, exact-D72 weak-proof reconciliation, and BALANCED_ADDON carrier mapping",
    }
    readiness_data = {
        "definition_complete": True,
        "reference_complete": True,
        "bytes_present": True,
        "rebuildable": True,
        "replay_verified": True,
        "pit_certified": False,
        "restore_tested": False,
        "source_provenance_integrity": "source candidate pin and scored frame SHA verified against fixed V4 research input",
        "decision_time_availability": "carrier is PIT proxy research only; no certification claim",
        "legacy_engine_or_semantic_incompatibility": "Earlier weak-proxy replays superseded and quarantined externally; current replay uses exact mapped Run1 labels but a new bounded weak-proof timeout, not frozen D72 timing; BALANCED_ADDON remains unmapped",
        "missing_source_bytes_or_coverage": "No missing bytes identified in replay inputs; source execution capacity and fill truth remain unprovided",
        "gap_impact_classification": {
            "production_fill_and_capacity_truth": "BLOCKING_PROMOTION",
            "calibrated_transaction_cost_truth": "MATERIAL_TO_INTERPRETATION",
            "formal_pit_source_certification": "BLOCKING_PROMOTION",
            "2026_holdout": "HARMLESS_FOR_CURRENT_RESEARCH",
        },
    }
    runtime = {
        "next_task_type": "USER_DECISION_GATE_OR_SEPARATELY_AUTHORIZED_EXECUTION_SOURCE_INTAKE",
        "gpt_coordinator_model_class": "SOL",
        "gpt_reasoning_level": "HIGH",
        "codex_execution_profile": "LOCAL_RESEARCH_DATA_EXECUTION_WITH_EXACT_SHA_GOVERNANCE_CI",
        "rationale": "The open questions span dynamic slot semantics, execution capacity and source/PIT certification, so any continuation must preserve separate research and production authority.",
        "context_scope": "Use this terminal package, fixed V4/A10 references, current engine fingerprints, and only user-authorized evidence.",
        "cold_paths_to_avoid": ["2026 outcomes", "Job3 reopen", "Job3.5", "Job4 new research", "Job5/6", "Freeze/production"],
        "expected_workload": "decision package review; if separately authorized, source/capacity evidence intake and exact share-routing validation",
        "escalation_condition": "Escalate semantic cross-module discrepancies to a high-reasoning Sol-class coordinator; deterministic data generation can use Luna when adequate.",
        "jev_start_and_decision_classes": ["TASK_START_CONTEXT", "DATA_READINESS", "MODEL_READINESS", "NEXT_RUNTIME_RECOMMENDATION"],
        "supporting_evidence_hashes": {"summary": sha(ROOT / "candidate_terminal_summary.csv"),
                                       "matrix": sha(ROOT / "matched_seven_cell_causal_matrix_results.csv")},
        "advisory_only": True,
    }
    checkpoint_manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "checkpoint_count": len(checkpoints),
        "all_eligible_checkpoints_invoked_or_validly_skipped": True,
        "adviser_status": "UNAVAILABLE_CREDENTIALS_NOT_CONFIGURED",
        "secret_values_logged": False,
        "checkpoints": checkpoints,
        "model_readiness": readiness_model,
        "data_readiness": readiness_data,
        "next_runtime_recommendation": runtime,
        "plausible_next_step": True,
    }
    jev_checkpoints.audit_manifest(checkpoint_manifest)
    (ROOT / "jev_lifecycle_checkpoints.json").write_text(json.dumps(checkpoint_manifest, indent=2) + "\n", encoding="utf-8")

    report_lines = [
        "# Job4.5 Run1 Dynamic State Machine — Terminal Research Decision Package", "",
        f"task_id: `{TASK}`", "status: `COMPLETE`", "terminal_state: `JOB4_5_DYNAMIC_STATE_MACHINE_FINALIST__AWAITING_USER_DECISION`",
        f"terminal_status_sync_token: `JOB45DSM`", f"jev_checkpoint_manifest: {ROOT.as_posix()}/jev_lifecycle_checkpoints.json", "",
        "## Decision", "",
        f"`{winner.candidate_id}` is the highest-wealth feasible candidate in the primary 10-bps Run1-informed research set: **{winner.terminal_wealth_x:.6f}x** over the 2017–2025 yearly-reset chain (**{winner.same_chain_geometric_return*100:.4f}% geometric annual equivalent**). The carrier's exact mapped Run1 state labels are used, but the tested weak-proof timeout is a new bounded research hypothesis, not the frozen D72 D5/tightened-D3 implementation. It exceeds the 50%-CAGR wealth aspiration of 38.443359x in this historical proxy, but is not a robust or promotable winner.", "",
        f"Worst annual MDD is **{winner.worst_annual_mdd*100:.2f}%**. The result is highly year-concentrated (2020 {winner.annual_returns['2020']*100:.2f}%; 2021 {winner.annual_returns['2021']*100:.2f}%). Status remains `PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN`.", "",
        "## Candidate evidence", "",
        "Ranking uses only the contract KPI—same-chain terminal wealth at 10 bps—after strict total Action10 and inherited G/lifecycle feasibility. Costs are assumptions; accounting remains continuous fractional-equivalent with yearly resets.", "",
        "| Reference | 2017–2025 wealth | Geometric annual equivalent | Comparability |", "|---|---:|---:|---|",
        "| Fixed Job4 V4, 10 bps | 6.145458x | 22.3537% | Same fixed carrier/cost convention; not certified against this task's strict total-A10 gate. |",
        "| Prior A10_Q90_D10_ADV25, 10 bps | 5.372056x | 20.5388% | Incumbent evidence only: prior contract budgeted routine actions separately; event diagnostics showed up to 180 total routine-plus-mandatory events/day, so not lawful under this task's strict total-A10 gate. |",
        f"| DSM_K1, 10 bps | {winner.terminal_wealth_x:.6f}x | {winner.same_chain_geometric_return*100:.4f}% | Feasible under strict total-A10; research-only proxy. |", "",
        "These reference wealth figures frame the result but are not part of the feasible-candidate ranking set.", "",
        "| Candidate | Wealth | CAGR | Worst annual MDD | Mean/P95/Max total actions/day | Disposition |", "|---|---:|---:|---:|---:|---|",
    ]
    for row in primary.itertuples():
        report_lines.append(f"| {row.candidate_id} | {row.terminal_wealth_x:.6f}x | {row.same_chain_geometric_return*100:.4f}% | {row.worst_annual_mdd*100:.2f}% | {row.mean_total_actions_per_day:.3f}/{row.p95_total_actions_per_day:.0f}/{row.max_total_actions_per_day:.0f} | feasible |")
    report_lines += ["", "The strict A10 control, K8, K10, and every tested expansion/breadth/integrated variant are rejected, not performance-ranked: mandatory inherited G/RED or lifecycle reductions alone required 12–18 actions on observed dates, exceeding the hard total of ten. No constraint was relaxed.", "",
        "## Matched seven-cell causal matrix", "",
        "The seven cells are recorded in `matched_seven_cell_causal_matrix_results.csv`. For each cell the table preserves feasible candidate IDs, rejected IDs, the feasible matched comparator, and best-minus-comparator wealth. Rejected candidates have no attributed performance. Expansion×G×Action10 found no feasible expansion candidate; it is a structural feasibility falsification under the frozen action budget, not a return estimate. No feasible candidate recorded a dynamic weak exit, so no return effect is attributed to weak exits; the generic bounded proof-window timing remains a new hypothesis requiring a separate exact-D72 reconciliation before any reuse as a Run1 rule.", "",
        "## Cost, cash and annual diagnostics", "",
        "| Candidate | Cost | Wealth | CAGR | Worst annual MDD |", "|---|---:|---:|---:|---:|",
    ]
    for row in cost.itertuples():
        report_lines.append(f"| {row.candidate_id} | {row.transaction_cost_bps:.0f} bps | {row.terminal_wealth_x:.6f}x | {row.same_chain_geometric_return*100:.4f}% | {row.worst_annual_mdd*100:.2f}% |")
    report_lines += ["", "K1 remains above the 50% CAGR wealth aspiration even at 25 bps (50.112167x; 54.4837%); K5_GSCALED does not reach it. These are uncalibrated cost sensitivities, not execution certification.", "",
        f"Mean close cash: {winner.mean_cash_fraction*100:.2f}% = G-required {winner.mean_g_required_cash_fraction*100:.2f}% + opportunity-required {winner.mean_opportunity_required_cash_fraction*100:.2f}% + avoidable idle {winner.mean_avoidable_idle_cash_fraction*100:.2f}% (components are separately estimated; rounding may differ).", "",
        "Year/cohort comparison: K1 returns are 2019 +7.63%, 2020 -30.43%, 2021 +543.62%, 2024 +208.87%, and 2025 +239.55%; compare exact fixed V4 and prior A10 values in `incumbent_year_comparison.csv`. Thus K1 recovers 2021 capture but not 2020 (both V4 and prior A10 are positive there); it is ahead in 2024/2025, while 2019 is below both references. No dynamic weak exits were recorded in 2025 or any feasible year, so the 2025 no-follow-through/bad-stock persistence path is not demonstrated as repaired.", "",
        "50%-CAGR architecture gap/ceiling decomposition is in `architecture_gap_decomposition.csv`: at 10 bps K1 exceeds the 38.443359x aspiration (no residual gap), while at K5 wealth falls to 7.627618x and the 25-bps K1 sensitivity remains 50.112167x. Upstream scored selection and G rules are fixed; opportunity scarcity and K concentration have quantified cash/wealth diagnostics; weak-exit, allocation-power, replacement and expansion effects are either zero/not isolated or infeasible. The aspirational hit is not evidence of broad robustness.", "",
        "Dynamic mapping: inherited G/RED remains the outer open/tradable cap; tested base K values are 1/3/5/8/10; conditional expansion is up to 12/15 only after decision-time strong-opportunity breadth threshold 5. At positive G, optional G-scaled slots are max(1,floor(K×G cap)); at zero G, slots are zero. Effective target exposure is G cap × min(1, eligible decision-time opportunities / desired slots). Entry requires valid score plus STRONG/NORMAL state and available slot; D69-blocked candidates cannot newly enter. STRONG is exact mapped STRONG_IGNITION or confirmed same-lane repeat; it persists unless stock-specific deterioration or inherited lifecycle/G requires reduction. NORMAL holds outside entry rank. WEAK is exact mapped WEAK_IGNITION or D72 weak-repeat-pressure; this research implementation uses a 5-session single-weak / 3-session repeat-weak proof horizon and accepts revenue confirmation, score improvement, or nonnegative unrealized return as proof. A no-proof expiration becomes DETERIORATING; independently, a held losing code exits after >=10% score drop. This 5/3 generic timeout is not frozen Run1 D72's tightened check and no feasible candidate recorded a weak exit. `BALANCED_ADDON` could not be mapped exactly from the carrier and is not inferred into a holding state. Replacement requires 25% score advantage over the weakest non-STRONG holding, with a 5% strong-ignition override; strong holdings are not ordinary replacement targets. Total selected human actions including G/lifecycle exits may never exceed ten; if inherited reductions cannot fit, the candidate is rejected, not exempted.", "",
        "## Readiness and Jev", "",
        "Model readiness: `PROMOTION_BLOCKED`. Key unresolved risks are severe K1 drawdown, year concentration, incomplete parameter robustness, execution/capacity realism, and the untested difference between the research weak-proof timeout and frozen D72 weak/add-on failure timing. Data readiness is separate: replay bytes and source pin are verified, but PIT certification, exact integer/board-lot routing, calibrated slippage, and restore test are incomplete. The typed Jev lifecycle explicitly records `jev_unavailable` at all ten checkpoints because credentials are not configured; deterministic facts and fallback remain controlling.", "",
        "## Scope boundary and next decision", "",
        "This completes only the active Job4.5 DSM research envelope. Job3/JOB3FBM, fixed V4 and prior A10 evidence are preserved. No Freeze, production promotion, Job3.5, Job4, Job5/6, or 2026 outcome access is authorized. Next gate is the user's decision on retaining this as a research finalist or separately authorizing source/execution validation.", "",
        "## Evidence map", "",
        *[f"- `{(ROOT / name).as_posix()}`" for name in ["candidate_catalog.csv", "candidate_run_dispositions.csv", "candidate_terminal_summary.csv", "matched_seven_cell_causal_matrix.csv", "matched_seven_cell_causal_matrix_results.csv", "serious_survivor_cost_sensitivity.csv", "idle_cash_and_capacity_diagnostics.csv", "annual_cohort_diagnostics.csv", "incumbent_year_comparison.csv", "architecture_gap_decomposition.csv", "research_guard_matrix.csv", "jev_lifecycle_checkpoints.json"]],
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    files = [ROOT / name for name in ["candidate_catalog.csv", "candidate_run_dispositions.csv", "candidate_terminal_summary.csv",
                                      "matched_seven_cell_causal_matrix.csv", "matched_seven_cell_causal_matrix_results.csv",
                                      "serious_survivor_cost_sensitivity.csv", "idle_cash_and_capacity_diagnostics.csv",
                                      "annual_cohort_diagnostics.csv", "incumbent_year_comparison.csv", "architecture_gap_decomposition.csv",
                                      "research_guard_matrix.csv", "jev_lifecycle_checkpoints.json"]]
    review_record = Path("DATA/derived/job45_dynamic_state_machine_20260929/semantic_review_record.json")
    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "mainline_job": "JOB4_5",
        "status": "COMPLETE",
        "terminal_state": "JOB4_5_DYNAMIC_STATE_MACHINE_FINALIST__AWAITING_USER_DECISION",
        "terminal_status_sync_token": "JOB45DSM",
        "terminal_evidence": REPORT.as_posix(),
        "jev_checkpoint_manifest": (ROOT / "jev_lifecycle_checkpoints.json").as_posix(),
        "fixed_research_baseline": "JOB4_RESEARCH_BASELINE_V4",
        "execution_abstraction": "CONTINUOUS_FRACTIONAL_EQUIVALENT",
        "primary_candidate_count": int(summary.transaction_cost_bps.eq(10.0).sum()),
        "tested_candidate_count": int(len(summary)),
        "matched_causal_cell_count": int(len(matrix_result)),
        "winner": str(winner.candidate_id),
        "winner_terminal_wealth_x": float(winner.terminal_wealth_x),
        "winner_same_chain_geometric_return": float(winner.same_chain_geometric_return),
        "sole_ranking_kpi": "COMPOUNDED_TERMINAL_WEALTH_2017_2025_SAME_CHAIN",
        "primary_ranking_cost_bps": 10,
        "maximum_total_human_actions_per_day": 10,
        "all_feasible_candidate_guards_pass": bool(primary.days_over_action10.eq(0).all() and primary.all_cap_invariants_pass.all()
                                                   and primary.cash_nonnegative.all() and primary.no_leverage.all()
                                                   and primary.all_daily_open_cap_invariants_pass.all()
                                                   and primary.accounting_reconciliation_max_abs.max() < 1e-6),
        "expansion_candidates_rejected_under_total_action10": True,
        "daily_liquidity_role": "DIAGNOSTIC_AND_SENSITIVITY_ONLY",
        "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
        "production_execution_certified": False,
        "freeze_status": "NOT_FROZEN",
        "uses_2026_outcomes": False,
        "registry_sha256": hashlib.sha256(json.dumps(
            json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8")),
            sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest(),
        "semantic_review": {"report_path": REPORT.as_posix(), "report_sha256": sha_lf(REPORT),
                            "review_record_path": review_record.as_posix(),
                            "review_record_sha256": sha_lf(review_record) if review_record.is_file() else "PENDING_INDEPENDENT_REVIEW"},
        "inherited_conclusions": [
            {"question_id": q["question_id"], "status": q["status"], "canonical_conclusion": q["canonical_conclusion"]}
            for q in json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))["questions"]
            if "JOB4_5" in q["scope"]
        ],
        "path_claims": [
            {"question_id": q["question_id"], "path_id": path,
             "status": ("REJECTED" if disposition == "REJECTED" else disposition)}
            for q in json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))["questions"]
            if "JOB4_5" in q["scope"]
            for path, disposition in q["path_dispositions"].items()
        ],
        "artifact_sha256": {path.as_posix(): sha(path) for path in files},
    }
    (ROOT / "terminal_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"winner": str(winner.candidate_id), "wealth_x": float(winner.terminal_wealth_x),
                      "cagr": float(winner.same_chain_geometric_return), "terminal_report": REPORT.as_posix(),
                      "manifest": (ROOT / "terminal_manifest.json").as_posix()}, indent=2))


if __name__ == "__main__":
    main()
