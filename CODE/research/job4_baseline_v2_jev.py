"""Proactive, secret-minimized Jev advisory calls for the bounded Job4 reopen."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from CODE.research.run_job4_baseline_v2_yellow75 import ROOT, TASK
from tools.jev_adapter import JevAdapter, JevUnavailable, MODEL

DOTENV = Path(".env")
PRIORITY = {"SALVAGE_HIGH_PRIORITY": 0, "SALVAGE_SECONDARY": 1,
            "NEED_MORE_EVIDENCE": 2, "REDUNDANT_WITH_ACTIVE_CANDIDATE": 3,
            "KEEP_REJECTED_LOCAL_TRADEOFF": 4}
DECISION_CLASSES = {"CANDIDATE_TRIAGE": "candidate_maturity_duplicate_dominance_tradeoff",
                    "INTERACTION_REVIEW": "interaction_coverage_review",
                    "TERMINAL_UNRESOLVED_RISK": "terminal_maturity_and_unresolved_risk"}


def _safe_adviser() -> tuple[JevAdapter | None, dict]:
    # This task alone explicitly authorizes a gitignored .env. Never print,
    # store, hash, serialize, or pass credential values as subprocess arguments.
    source = "PROCESS_ENVIRONMENT"
    from os import environ
    values = {name: environ.get(name, "") for name in ("TYPESAFE_API_KEY", "JEV_API_KEY")}
    if not any(values.values()) and DOTENV.exists():
        ignored = subprocess.run(["git", "check-ignore", "-q", "--", str(DOTENV)], check=False)
        if ignored.returncode != 0:
            return None, {"credential_present": False, "failure_class": "DOTENV_NOT_GITIGNORED"}
        source = "AUTHORIZED_GITIGNORED_DOTENV_PROCESS_MEMORY"
        for line in DOTENV.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            name = name.removeprefix("export ").strip()
            if name in values and not values[name]:
                values[name] = value.strip().strip('"').strip("'")
    present = bool(values["TYPESAFE_API_KEY"] or values["JEV_API_KEY"])
    return (JevAdapter(environment=values) if present else None), {
        "credential_present": present, "credential_source_class": source,
        "failure_class": None if present else "CREDENTIALS_UNAVAILABLE"}


def _call(adviser, checkpoint, choices, question, facts, evidence):
    record = {"checkpoint": checkpoint, "model_requested": MODEL,
              "decision_class": DECISION_CLASSES[checkpoint],
              "risk_level": "MEDIUM", "evidence_sha256": evidence,
              "input_scope": {"question": question, "choices": choices},
              "deterministic_facts": facts, "advisory_only": True,
              "called_at_utc": datetime.now(timezone.utc).isoformat()}
    if adviser is None:
        record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="CREDENTIALS_UNAVAILABLE")
        return record
    try:
        response = adviser({"checkpoint": checkpoint, "decision_class": record["decision_class"],
                            "risk_level": "MEDIUM", "input_scope": record["input_scope"],
                            "deterministic_facts": facts})
        record.update(status="LIVE_TYPED_RESPONSE", result=response["result"],
                      confidence=response["confidence"], service_metadata=response["service_metadata"])
    except JevUnavailable as error:
        record.update(status="JEV_CAPABILITY_BLOCKED", failure_class=str(error))
    except ValueError:
        record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="INVALID_TYPED_RESPONSE")
    return record


def _write(name, record):
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / name).write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"stage": name, "status": record["status"],
                      "failure_class": record.get("failure_class"),
                      "calls": len(record.get("calls", []))}), flush=True)


def interaction():
    summary = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv").set_index("cell")
    metrics_path = ROOT / "interaction_decision_metrics.json"
    metrics = json.loads(metrics_path.read_text())
    a, b, c, d = (summary.loc[key] for key in "ABCD")
    facts = {
        "objective": "MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN; local annual/MDD tradeoffs allowed",
        "fixed_years": "2018-2025 YEARLY_RESET", "baseline_v2_current_geo": float(c.geometric_mean_return),
        "baseline_v2_yellow75_geo": float(d.geometric_mean_return),
        "baseline_v2_current_arith": float(c.arithmetic_mean_return),
        "baseline_v2_yellow75_arith": float(d.arithmetic_mean_return),
        "g_effect_on_fmb_geo": float(b.geometric_mean_return-a.geometric_mean_return),
        "g_effect_on_baseline_v2_geo": float(d.geometric_mean_return-c.geometric_mean_return),
        "g_effect_on_baseline_v2_mean": metrics["g_mean_effect_baseline_v2"],
        "pair_mean_interaction": metrics["pair_mean_interaction"],
        "current_2022_return": float(c.return2022), "yellow75_2022_return": float(d.return2022),
        "current_2022_mdd": float(c.mdd2022), "yellow75_2022_mdd": float(d.mdd2022),
        "current_worst_mdd": float(c.worst_annual_mdd), "yellow75_worst_mdd": float(d.worst_annual_mdd),
        "current_utilization": float(c.mean_utilization), "yellow75_utilization": float(d.mean_utilization),
        "current_turnover": float(c.mean_turnover_notional), "yellow75_turnover": float(d.mean_turnover_notional),
        "current_geo_ex_strongest": float(c.geometric_ex_strongest_year),
        "yellow75_geo_ex_strongest": float(d.geometric_ex_strongest_year),
        "both_cap_invariants_pass": bool(c.all_cap_invariants_pass and d.all_cap_invariants_pass),
    }
    adviser, credential = _safe_adviser()
    evidence = hashlib.sha256(metrics_path.read_bytes()).hexdigest()
    calls = [
        _call(adviser, "INTERACTION_REVIEW",
              {"BASELINE_V2_CURRENT_G": "Retain the selected strategy with the existing Current G variant.",
               "BASELINE_V2_YELLOW75": "Prefer the selected strategy with user-accepted Yellow75 G if the geometric benefit and risk regime justify it."},
              "Which of the two named Baseline V2 G variants best serves long-horizon geometric return with local tradeoffs allowed and structural guards retained?",
              facts, evidence),
        _call(adviser, "INTERACTION_REVIEW",
              {"SAME_QUALITATIVE_DOWNSIDE_REGIME": "Downside differences are bounded tradeoffs within the same historical risk regime.",
               "MATERIAL_STRUCTURAL_DOWNSIDE_SHIFT": "Downside shape indicates a qualitatively different, materially worse historical risk regime."},
              "Does Yellow75 create a material qualitative downside-regime shift for Baseline V2, given the fixed annual and MDD facts?",
              facts, evidence),
    ]
    record = {"task_id": TASK, "stage": "POST_2X2_TRADEOFF", "status": "LIVE_TYPED_RESPONSE" if all(
        x["status"] == "LIVE_TYPED_RESPONSE" for x in calls) else "JEV_CAPABILITY_BLOCKED",
        "credential": credential, "calls": calls, "deterministic_authority": "Exact replay and hard guards override advisory choices."}
    _write("jev_interaction_tradeoff.json", record)
    return record


def salvage_triage():
    inventory_path = ROOT / "legacy_candidate_salvage_registry.csv"
    rows = pd.read_csv(inventory_path)
    candidates = rows[(rows.record_kind == "MEASURED_LEGACY_CANDIDATE") &
                      rows.classification.isin(("ACTIVE_SALVAGE_CANDIDATE", "REJECTED_LOCAL_TRADEOFF"))]
    adviser, credential = _safe_adviser()
    calls = []
    for row in candidates.itertuples(index=False):
        facts = {"candidate_id": row.candidate_or_path_id, "family": row.compatibility,
                 "prior_rejection_reason": row.prior_reason,
                 "long_horizon_geometric_return": row.geometric_return,
                 "arithmetic_mean_return": row.arithmetic_mean_return,
                 "geometric_ex_largest_increment_year": row.geometric_ex_largest_increment_year,
                 "baseline_v2_geo": row.geometric_baseline,
                 "return2019": row.return2019, "return2024": row.return2024, "return2025": row.return2025,
                 "return2022": row.return2022, "mdd2022": row.mdd2022,
                 "worst_annual_mdd": row.worst_annual_mdd,
                 "mean_utilization": row.mean_utilization,
                 "mean_turnover_notional": row.mean_turnover_notional,
                 "mean_0050_excess": row.mean_0050_excess,
                 "matched_control": "Existing corrected-carrier YEARLY_RESET replay; new Baseline V2 interaction not yet projected if compatible add-on.",
                 "baseline_v2_compatibility": row.compatibility,
                 "locked_g": "Current G; Yellow75 is separately measured in exact 2x2",
                 "source_sha256": row.evidence_sha256}
        response = _call(adviser, "CANDIDATE_TRIAGE",
                         {"SALVAGE_HIGH_PRIORITY": "Lawful and promising for early bounded Baseline V2 projection under geometric-return objective.",
                          "SALVAGE_SECONDARY": "Lawful but project after higher-priority candidates.",
                          "KEEP_REJECTED_LOCAL_TRADEOFF": "Executable but currently lacks enough objective benefit to project.",
                          "NEED_MORE_EVIDENCE": "Existing facts cannot rank this lawful candidate well.",
                          "REDUNDANT_WITH_ACTIVE_CANDIDATE": "Its effect is largely subsumed by another named active option."},
                         "Classify this lawful legacy candidate for bounded salvage. Local underperformance alone is not invalid; favor durable long-horizon geometric gain, inspect downside, concentration and matched controls.",
                         facts, row.evidence_sha256)
        response["candidate_id"] = row.candidate_or_path_id
        calls.append(response)
    projections = rows.loc[rows.projection_required.eq(True), "candidate_or_path_id"].tolist()
    rank = {call["candidate_id"]: PRIORITY.get(call.get("result", {}).get("choice"), 2) for call in calls}
    order = sorted(projections, key=lambda name: (rank.get(name, 2), name))
    record = {"task_id": TASK, "stage": "AFTER_DETERMINISTIC_INVALID_FILTER_BEFORE_PROJECTION",
              "status": "LIVE_TYPED_RESPONSE" if all(x["status"] == "LIVE_TYPED_RESPONSE" for x in calls)
              else "JEV_CAPABILITY_BLOCKED", "credential": credential, "calls": calls,
              "projection_order": order,
              "deterministic_authority": "Only Stage-A-lawful candidates sent; Jev ranking orders all required projections and cannot revive invalid paths."}
    _write("jev_salvage_triage.json", record)
    return record


def survivor_ranking():
    comparison_path = ROOT / "salvage_candidate_long_horizon_comparison.csv"
    cells_path = ROOT / "salvage_composite_cell_summary.csv"
    comparison = pd.read_csv(comparison_path)
    cells = pd.read_csv(cells_path, dtype={"mask": str})
    summary = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv")
    candidates = comparison[comparison.geometric_increment.gt(0) &
                            comparison.geometric_increment_ex_largest_gain_year.gt(0)]
    choices = {"KEEP_BASELINE_V2": "Keep the user-adopted Baseline V2 as the research choice; retain tested alternatives as evidence."}
    for row in candidates.itertuples(index=False):
        choices["ADOPT_SALVAGED_CANDIDATE_" + row.legacy_candidate_id] = (
            "Prefer this individually measured, lawful salvage candidate for later user consideration.")
    design = json.loads((ROOT / "salvage_composite_design.json").read_text())
    if len(design["survivors"]) == 2:
        name = "_".join(design["survivors"])
        choices["ADOPT_COMPOSITE_" + name] = (
            "Prefer the exactly ablated two-factor composite for later user consideration.")
    choices["NEED_MORE_EVIDENCE"] = "The measured differences do not support a sufficiently clear research ranking."
    facts = {
        "objective": "MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN; local tradeoffs allowed",
        "fixed_years": "2018-2025 YEARLY_RESET",
        "baseline_v2_current": summary.loc[summary.cell.eq("C")].to_dict("records")[0],
        "baseline_v2_yellow75": summary.loc[summary.cell.eq("D")].to_dict("records")[0],
        "lawful_individuals": candidates[["legacy_candidate_id", "geometric_return", "geometric_increment",
            "geometric_increment_ex_largest_gain_year", "return2022", "mdd2022",
            "worst_annual_mdd", "mean_utilization", "mean_turnover_notional"]].to_dict("records"),
        "matched_cube": cells.to_dict("records"),
        "user_authority": "Baseline V2 adoption is already fixed; Jev cannot change it or authorize Job4.5/Freeze.",
    }
    evidence = hashlib.sha256(comparison_path.read_bytes() + cells_path.read_bytes()).hexdigest()
    adviser, credential = _safe_adviser()
    call = _call(adviser, "TERMINAL_UNRESOLVED_RISK", choices,
                 "Rank only the named executable research choices under long-horizon geometric return, "
                 "checking strongest-year exclusion, structural downside and same-engine factorial evidence. "
                 "A choice is advice for the user gate, not authority to replace the adopted baseline.",
                 facts, evidence)
    record = {"task_id": TASK, "stage": "AFTER_EXACT_PROJECTIONS_AND_FACTORIAL_ABLATION",
              "status": call["status"], "credential": credential, "calls": [call],
              "deterministic_authority": "Exact replay, user-adopted canonical baseline, and hard guards override Jev."}
    _write("jev_survivor_ranking.json", record)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("interaction", "salvage", "survivors"))
    {"interaction": interaction, "salvage": salvage_triage,
     "survivors": survivor_ranking}[parser.parse_args().stage]()
