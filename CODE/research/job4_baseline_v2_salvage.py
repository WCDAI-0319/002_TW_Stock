"""Reuse-first legacy salvage inventory under a fixed geometric-return objective."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.run_job4_baseline_v2_yellow75 import ROOT, PRIOR, TASK

REGISTRY = Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json")
ANNUAL = PRIOR / "yearly_reset_comparison.csv"
LEDGER = Path("DATA/derived/job4_20260925/rejection_ledger.csv")

# Each rejected *claim* is classified separately from the executable candidate
# that inspired it. False causal claims remain false under a changed objective.
REJECTED_PATH_CLASSES = {
    "WHOLESALE_LEADER_ABSENCE_AS_PRIMARY_FULL_COHORT_DIAGNOSIS": "REJECTED_INVALID",
    "FMB_ELIMINATES_ALL_BENCHMARK_GAPS": "REJECTED_INVALID",
    "FMB_IS_PRODUCTION_READY": "REJECTED_INVALID",
    "ADD_OLD_FINALIST_GAIN_TO_CURRENT_FMB": "REJECTED_INVALID",
    "GREEN_RET20_POWER2": "REJECTED_INVALID",
    "YELLOW_SELECT_RET20_075": "REJECTED_INVALID",
    "GREEN_LIFECYCLE_PLUS5": "REJECTED_INVALID",
    "YELLOW_ENTRY_DELAY1_ROBUST_WIN": "REJECTED_INVALID",
    "NO_G_AS_ROBUST_SAFE_WINNER": "REJECTED_INVALID",
    "SLOOS_36_RAW_RELEASES_EQUAL_FULL_2017_RISK_COVERAGE": "REJECTED_INVALID",
    "OFFICIAL_SOURCE_IMPLIES_PIT_CERTIFIED": "REJECTED_INVALID",
    "FORMAL_0050_REFERENCE_UNAVAILABLE": "REJECTED_INVALID",
    "SELECT080_AS_ROBUST_NEIGHBOR": "REJECTED_DOMINATED",
    "COMPOSITE_ELIMINATES_DIAGNOSTIC_BENCHMARK_DEFICITS": "REJECTED_INVALID",
}

# This historical Baseline V2 inventory is pinned to questions available in its
# own research scope. Later Job4.5 registry additions have their own taxonomy.
LEGACY_REJECTED_QUESTION_IDS = {
    "BENCHMARK_GAP_2019_2024_2025",
    "FRONT_MIDDLE_BACK_EFFECTS_AND_LIMITS",
    "RET20_ALLOCATION034_REVENUE_LIFECYCLE",
    "G_CONDITIONED_MATCHED_GLOBAL_PRIORS",
    "G_PARTICIPATION_DOWNSIDE_TRADEOFF",
    "G_SOURCE_PIT_AND_SLOOS_WARMUP",
    "FORMAL_0050_RESEARCH_BENCHMARK_AVAILABLE",
    "CORRECTED_SELECT_SIZING_PLATEAU_AND_LIMITS",
}

LEGACY_LEDGER_CLASSES = {
    "JOB4_GCOND_RET20_STRONG": "REJECTED_INVALID",
    "JOB4_GCOND_SELECT75": "REJECTED_INVALID",
    "JOB4_GCOND_EXIT5": "REJECTED_INVALID",
    "JOB4_GCOND_ADD10": "REJECTED_INVALID",
    "JOB4_REENTRY_CONFIRM_1D": "REJECTED_DOMINATED",
    "JOB4_REENTRY_CONFIRM_2D": "REJECTED_DOMINATED",
    "JOB4_GCOND_ENTRY_DELAY1_YO": "REJECTED_DOMINATED",
    "JOB4_GCOND_ENTRY_DELAY1": "REJECTED_LOCAL_TRADEOFF",
    "NO_INTERACTION_FINALIST": "REJECTED_INVALID",
    "NOT_RUN": "REJECTED_INVALID",
}

# These are all existing, measured definitions. Compatible add-ons are the only
# inputs to a new Baseline V2 projection. Alternatives reuse their old replay.
LOCAL_CANDIDATES = {
    "SELECT075__GLOBAL": ("ACTIVE_SALVAGE_CANDIDATE", "ALTERNATIVE_SELECTOR_AND_CEILING", "Higher geometric return on FMB, weaker 2022 downside; already measured as an alternative."),
    "ROBUST_SELECT070_NOCAP": ("ACTIVE_SALVAGE_CANDIDATE", "ALTERNATIVE_CEILING_REMOVAL", "Higher geometric return on the same Select070 carrier, worse downside; existing exact replay."),
    "COMPOSITE_SELECT_110": ("ACTIVE_SALVAGE_CANDIDATE", "ALTERNATIVE_SELECTOR", "Tested Select075 with conditional ceiling; positive geometric return but threshold-neighbor limit."),
    "ROBUST_SELECT110_CAP0125": ("ACTIVE_SALVAGE_CANDIDATE", "ALTERNATIVE_SELECTOR_AND_CEILING", "Tested Select075 ceiling neighbor with geometric benefit and local downside cost."),
    "ROBUST_FMB_MIDDLE130": ("ACTIVE_SALVAGE_CANDIDATE", "COMPATIBLE_MIDDLE_SCORE", "Positive prior mean and strongest-year-excluded effect; M1.3 is previously tested."),
    "RET20_TILT150__GLOBAL": ("ACTIVE_SALVAGE_CANDIDATE", "COMPATIBLE_SCORE_TILT", "Positive prior mean and strongest-year-excluded effect; ret20 tilt is previously tested."),
    "RET20_TILT150__GREEN": ("ACTIVE_SALVAGE_CANDIDATE", "COMPATIBLE_SCORE_TILT", "Prior GREEN-only tilt has modest mean premium over GLOBAL and local tradeoffs."),
    "ENTRY_DELAY1__YELLOW": ("REJECTED_LOCAL_TRADEOFF", "COMPATIBLE_ENTRY_DELAY", "Prior small mean gain disappears after largest-gain exclusion; preserve executable definition."),
    "ROBUST_SELECT070_CAP0125": ("REJECTED_LOCAL_TRADEOFF", "ALTERNATIVE_CEILING", "Already measured ceiling neighbor has small lower geometric return than Baseline V2; retain downside tradeoff."),
    "FIXED10__GLOBAL": ("REJECTED_DOMINATED", "COMPATIBLE_LIFECYCLE", "Lower geometric return and no material worst-MDD improvement in prior matched replay."),
    "PROFIT030__YELLOW_ORANGE": ("REJECTED_DOMINATED", "COMPATIBLE_PROFIT", "Prior matched conditioned/GLOBAL study gives lower geometric return with no strong downside compensation."),
    "BACK__YELLOW_ORANGE_ENTRYCLOSE": ("REJECTED_DOMINATED", "COMPATIBLE_BACK", "Corrected executable BACK conditioning is inferior to FMB in prior matched replay."),
    "ROBUST_SELECT110_SEL080": ("REJECTED_DOMINATED", "ALTERNATIVE_SELECTOR", "Tested .80 neighbor reverses below FMB and Baseline V2; no threshold search."),
    "SIZING001__GLOBAL": ("REJECTED_DOMINATED", "ALTERNATIVE_G_CONDITION", "GLOBAL 1% ceiling loses to conditional sizing on matched corrected carrier."),
}


def _geo(series: pd.Series) -> float:
    values = series.to_numpy(dtype=float)
    if not len(values) or not np.isfinite(values).all() or (values <= -1).any():
        raise ValueError("INVALID_GEOMETRIC_VECTOR")
    return float(np.expm1(np.log1p(values).mean()))


def inventory() -> pd.DataFrame:
    registry = json.loads(REGISTRY.read_text())
    source = pd.read_csv(ANNUAL)
    source = source[source.year.between(2018, 2025)]
    by = {k: x.set_index("year").sort_index() for k, x in source.groupby("candidate_id")}
    baseline = by["ROBUST_SELECT110_SEL070"]
    if baseline.index.tolist() != list(range(2018, 2026)):
        raise ValueError("BASELINE_YEAR_VECTOR_INCOMPLETE")
    rejected = {(q["question_id"], p) for q in registry["questions"]
                if q["question_id"] in LEGACY_REJECTED_QUESTION_IDS
                for p in q["rejected_repairs"]}
    if {p for _, p in rejected} != set(REJECTED_PATH_CLASSES):
        raise ValueError("REJECTED_PATH_TAXONOMY_INCOMPLETE")
    rows = []
    reg_hash = hashlib.sha256(REGISTRY.read_bytes()).hexdigest()
    annual_hash = hashlib.sha256(ANNUAL.read_bytes()).hexdigest()
    ledger = pd.read_csv(LEDGER)
    if set(ledger.candidate_id) != set(LEGACY_LEDGER_CLASSES) or ledger.candidate_id.duplicated().any():
        raise ValueError("LEGACY_LEDGER_TAXONOMY_INCOMPLETE")
    ledger_hash = hashlib.sha256(LEDGER.read_bytes()).hexdigest()
    for question, path in sorted(rejected):
        rows.append({"record_kind": "DURABLE_REJECTED_PATH", "candidate_or_path_id": path,
                     "question_id": question, "classification": REJECTED_PATH_CLASSES[path],
                     "compatibility": "CLAIM_NOT_REPLAYED", "prior_reason": "Protected rejected claim in durable knowledge registry",
                     "projection_required": False, "evidence_path": REGISTRY.as_posix(), "evidence_sha256": reg_hash})
    for old in ledger.itertuples(index=False):
        rows.append({"record_kind": "OLD_ENGINE_REJECTION_LEDGER", "candidate_or_path_id": old.candidate_id,
                     "question_id": "LEGACY_JOB4_ROUND1", "classification": LEGACY_LEDGER_CLASSES[old.candidate_id],
                     "compatibility": "OLD_ENGINE_SCOPE_NOT_ADDITIVE_TO_BASELINE_V2",
                     "prior_reason": old.reason, "projection_required": False,
                     "evidence_path": LEDGER.as_posix(), "evidence_sha256": ledger_hash,
                     "reconciled_current_candidate": "ENTRY_DELAY1__YELLOW" if old.candidate_id == "JOB4_GCOND_ENTRY_DELAY1" else ""})
    for name, (classification, compatibility, reason) in LOCAL_CANDIDATES.items():
        if name not in by:
            raise ValueError("MISSING_PRIOR_REPLAY " + name)
        x = by[name]
        if x.index.tolist() != list(range(2018, 2026)):
            raise ValueError("INCOMPLETE_PRIOR_REPLAY " + name)
        delta = x.yearly_return - baseline.yearly_return
        largest = int(delta.idxmax())
        rows.append({"record_kind": "MEASURED_LEGACY_CANDIDATE", "candidate_or_path_id": name,
                     "question_id": "CORRECTED_CARRIER_SALVAGE", "classification": classification,
                     "compatibility": compatibility, "prior_reason": reason,
                     "projection_required": classification == "ACTIVE_SALVAGE_CANDIDATE" and compatibility.startswith("COMPATIBLE_"),
                     "geometric_return": _geo(x.yearly_return),
                     "arithmetic_mean_return": float(x.yearly_return.mean()),
                     "geometric_ex_largest_increment_year": _geo(x.drop(largest).yearly_return),
                     "largest_increment_year_vs_baseline": largest,
                     "geometric_baseline": _geo(baseline.yearly_return),
                     "return2019": float(x.loc[2019, "yearly_return"]),
                     "return2024": float(x.loc[2024, "yearly_return"]),
                     "return2025": float(x.loc[2025, "yearly_return"]),
                     "return2022": float(x.loc[2022, "yearly_return"]),
                     "mdd2022": float(x.loc[2022, "mdd"]),
                     "worst_annual_mdd": float(x.mdd.min()),
                     "mean_utilization": float(x.mean_gross_utilization.mean()),
                     "mean_turnover_notional": float(x.turnover_notional.mean()),
                     "mean_0050_excess": float(x.formal_0050_excess.mean()),
                     "evidence_path": ANNUAL.as_posix(), "evidence_sha256": annual_hash})
    out = pd.DataFrame(rows)
    ROOT.mkdir(parents=True, exist_ok=True)
    out.to_csv(ROOT / "legacy_candidate_salvage_registry.csv", index=False)
    summary = {"task_id": TASK, "status": "STAGE_A_DETERMINISTIC_FILTER_COMPLETE",
               "objective": "MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN",
               "count_basis": "Distinct durable rejected claim, prior rejection-ledger row, or measured non-adopted candidate; overlapping historical claims are counted as separate records and never described as unique strategies.",
               "prior_rejected_paths": len(rejected), "old_engine_rejection_ledger_rows": len(ledger),
               "measured_non_adopted_candidates": len(LOCAL_CANDIDATES),
               "kept_invalid": int(out.classification.eq("REJECTED_INVALID").sum()),
               "rejected_dominated": int(out.classification.eq("REJECTED_DOMINATED").sum()),
               "reclassified_local_tradeoff": int(out.classification.isin(("REJECTED_LOCAL_TRADEOFF", "ACTIVE_SALVAGE_CANDIDATE")).sum()),
               "salvaged_into_active_comparison": int(out.classification.eq("ACTIVE_SALVAGE_CANDIDATE").sum()),
               "adopted_into_baseline_v2": 0,
               "still_unresolved": 0,
               "projection_required": out.loc[out.projection_required.eq(True), "candidate_or_path_id"].tolist(),
               "rejected_path_taxonomy": REJECTED_PATH_CLASSES,
               "source_hashes": {REGISTRY.as_posix(): reg_hash, ANNUAL.as_posix(): annual_hash,
                                 LEDGER.as_posix(): ledger_hash}}
    (ROOT / "objective_function_reclassification_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({key: summary[key] for key in ("kept_invalid", "reclassified_local_tradeoff",
                                                   "salvaged_into_active_comparison", "projection_required")}))
    return out


if __name__ == "__main__":
    inventory()
