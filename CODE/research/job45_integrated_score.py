"""Ownership-correct, behavior-preserving V4 score bridge and bounded dedup cells.

This module does not mutate the fixed V4 scorer.  The historical ``information_i``
field is retained only as a legacy input diagnostic; independent information I is
neutral because this carrier has no verified news/event source.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job4_capital_priority import load_carrier, priority_scores
from CODE.research.run_job4_im_addreduce_lifecycle import ALLOCATION_034_WEIGHTS


OUT = Path("DATA/derived/job45_integrated_reopen_20260930")
TASK = "JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930"


def ownership_bridge(select: pd.DataFrame, scored: pd.DataFrame, yellow: pd.DataFrame) -> pd.DataFrame:
    if not select.index.equals(scored.index):
        raise ValueError("BRIDGE_ROW_IDENTITY_DRIFT")
    out = scored.copy()
    percentile = pd.to_numeric(select.ret20_percentile, errors="raise")
    revenue_confirmed = select.i_revenue_confirmed.fillna(False).astype(bool)
    revenue_available = select.i_revenue_available.fillna(False).astype(bool)
    revenue_first = pd.Series(1.0, index=out.index)
    revenue_first.loc[revenue_confirmed] = 1.4
    revenue_first.loc[revenue_available & ~revenue_confirmed] = 0.5
    revenue_second = pd.Series(1.0, index=out.index)
    revenue_second.loc[revenue_confirmed] = 1.25
    revenue_second.loc[revenue_available & ~revenue_confirmed] = 0.75
    ret20 = 1.0 + (percentile - 0.5)
    allocation = select.tier_identity.map(ALLOCATION_034_WEIGHTS).astype(float)
    radar = select.tier_identity.astype(str).str.endswith("_RADAR")
    front = pd.Series(np.where(radar, 0.5, 1.0), index=out.index)
    tier = select.tier_identity.map({
        "RAPID20_HIGH_PRECISION": 1.25, "RAPID20_CORE": 1.0,
        "MONSTER50_CORE": 1.0, "RAPID20_RADAR": 0.75,
        "MONSTER50_RADAR": 0.75,
    }).astype(float)
    g = yellow.set_index("decision_date").g_state
    green = pd.to_datetime(select.signal_date).map(g).eq("GREEN")
    green_tilt = ((1.0 + 1.5 * (percentile - 0.5)) / ret20) ** 1.2
    green_tilt = pd.Series(np.where(green, green_tilt, 1.0), index=out.index)
    repeat = pd.Series(1.0, index=out.index)
    eligible = (select.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") & revenue_confirmed)
    ordinal = pd.to_numeric(select.repeat_ignition_number, errors="raise")
    repeat.loc[eligible & ordinal.eq(1)] = 1.5
    repeat.loc[eligible & ordinal.gt(1)] = 1.25

    out["independent_information_i"] = 1.0
    out["m_fundamental_first_revenue"] = revenue_first.pow(1.3)
    out["m_fundamental_repeat_revenue"] = revenue_second
    out["m_fundamental"] = out.m_fundamental_first_revenue * revenue_second
    out["m_momentum_ret20"] = ret20.pow(1.3)
    out["m_momentum_green_tilt"] = green_tilt
    out["m_momentum"] = out.m_momentum_ret20 * green_tilt
    out["combined_m"] = out.m_fundamental * out.m_momentum
    out["strategy_allocation034"] = allocation.pow(1.3)
    out["strategy_front_radar"] = front
    out["strategy_native_tier"] = tier
    out["strategy_prior"] = out.strategy_allocation034 * front * tier
    out["repeat_confirmation_interaction"] = repeat
    out["i_x_m_base_priority"] = out.independent_information_i * out.combined_m
    out["bridge_priority"] = out.i_x_m_base_priority * out.strategy_prior * repeat
    legacy = pd.to_numeric(out.m_score, errors="raise")
    if not np.allclose(out.bridge_priority, legacy, rtol=1e-12, atol=1e-12):
        deviation = float(np.max(np.abs(out.bridge_priority - legacy)))
        raise ValueError(f"BRIDGE_SCORE_DRIFT max_abs={deviation}")
    out["legacy_score"] = legacy
    out["score_owner"] = "M_FUNDAMENTAL_PLUS_MOMENTUM; I_NEUTRAL"
    return out


def challenger(bridge: pd.DataFrame, mode: str) -> pd.DataFrame:
    if mode not in {"LEGACY", "OWNERSHIP_BRIDGE", "MINIMAL_DEDUP", "DEDUP_PLUS_INTERACTION", "NO_REPEAT"}:
        raise ValueError("UNKNOWN_SCORE_CELL")
    rows = bridge.copy()
    if mode == "MINIMAL_DEDUP":
        rows["m_score"] = rows.bridge_priority / rows.m_fundamental_repeat_revenue / rows.repeat_confirmation_interaction
    elif mode == "DEDUP_PLUS_INTERACTION":
        rows["m_score"] = rows.bridge_priority / rows.m_fundamental_repeat_revenue
    elif mode == "NO_REPEAT":
        rows["m_score"] = rows.legacy_score / rows.repeat_confirmation_interaction
    elif mode == "OWNERSHIP_BRIDGE":
        rows["m_score"] = rows.legacy_score
    rows["score_cell"] = mode
    return rows


def lineage() -> dict[str, object]:
    rows = [
        ("revenue_yoy/acceleration", "i_revenue_confirmed/available", "M_FUNDAMENTALS", "B^1.3 and C", "candidate confirmation", "target score", "repeat eligibility", "none", "SAME_EVIDENCE_DUPLICATE_REWARD"),
        ("ret20 returns", "ret20_percentile", "M_MOMENTUM", "R^1.3 and GREEN H", "Select075", "target score", "replacement rank", "score-drop Exit", "LEGITIMATE_INTERACTION_TERM"),
        ("ret10/relative strength/volume/trend", "native tier/Run1 labels", "M_MOMENTUM", "tier proxy", "tier/entry gate", "target score", "possible activation", "lane Exit", "UNRESOLVED"),
        ("tier identity", "Allocation034 and native tier", "STRATEGY_PRIOR", "A^1.3 and T", "tier gate", "target score", "replacement", "none", "SAME_EVIDENCE_DUPLICATE_REWARD"),
        ("RADAR/Core/High Precision", "tier_identity", "STRATEGY_PRIOR", "D and T", "entry tier", "target score", "replacement", "none", "SAME_EVIDENCE_DUPLICATE_REWARD"),
        ("ignition/repeat identity", "ignition_type/repeat_number", "M_MOMENTUM_INTERACTION", "U", "repeat eligibility", "target score", "repeat promotion", "D69/D72 proxy", "LEGITIMATE_INTERACTION_TERM"),
        ("Run1 weak/addon state", "run_one_state/d72_weak_repeat_pressure", "M_MOMENTUM_STATE", "none", "D69/entry", "none", "ADDON unresolved", "weak proof", "SAME_EVIDENCE_DIFFERENT_NONSCORING_ROLE"),
        ("G market/risk ledger", "g_state/current_cap", "G_RISK", "GREEN H", "admission strictness", "exposure cap", "replacement hurdle", "G reduction only", "LEGITIMATE_INTERACTION_TERM"),
        ("news/event information", "NO_VERIFIED_FEED", "I_INFORMATION", "neutral 1", "none", "none", "none", "none", "UNRESOLVED"),
    ]
    keys = ["raw_evidence", "transformed_feature", "owner", "score_use", "eligibility_filter_use", "allocation_use", "add_replacement_use", "exit_risk_use", "repeat_class"]
    return {"task_id": TASK, "carrier_scope": "2017-2025 CURRENT_V4", "rows": [dict(zip(keys, row)) for row in rows],
            "no_independent_i_feed": True, "legacy_information_i_field_semantics": "REVENUE_FUNDAMENTAL_NOT_INFORMATION",
            "candidate_pool_unchanged_in_score_cells": True, "uses_2026_outcomes": False}


def main() -> None:
    _, select, yellow, _, _, _ = load_carrier()
    scored = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    bridge = ownership_bridge(select, scored, yellow)
    check = {
        "task_id": TASK, "rows": len(bridge), "same_index": bool(bridge.index.equals(scored.index)),
        "same_score_exact": bool(pd.to_numeric(bridge.bridge_priority).equals(pd.to_numeric(scored.m_score))),
        "max_absolute_score_error": float(np.max(np.abs(bridge.bridge_priority - scored.m_score))),
        "max_relative_score_error": float(np.max(np.abs(bridge.bridge_priority / scored.m_score - 1.0))),
        "signal_date_groups": int(bridge.signal_date.nunique()), "uses_2026_outcomes": False,
    }
    if not check["same_index"] or check["max_relative_score_error"] > 1e-12:
        raise ValueError("BRIDGE_VERIFICATION_FAILED")
    OUT.mkdir(parents=True, exist_ok=True)
    truth = bridge[["signal_date", "entry_date", "code", "tier_identity",
                    "independent_information_i", "m_fundamental_first_revenue",
                    "m_fundamental_repeat_revenue", "m_fundamental", "m_momentum_ret20",
                    "m_momentum_green_tilt", "m_momentum", "combined_m", "strategy_allocation034",
                    "strategy_front_radar", "strategy_native_tier", "strategy_prior",
                    "repeat_confirmation_interaction", "i_x_m_base_priority", "bridge_priority",
                    "legacy_score", "score_owner"]].copy()
    truth.insert(0, "carrier_index", bridge.index)
    if "trade_id" in bridge:
        truth.insert(1, "trade_id", bridge.trade_id)
    truth.to_csv(OUT / "w2_w3_score_truth.csv.gz", index=False, compression="gzip")
    (OUT / "w2_evidence_lineage.json").write_text(json.dumps(lineage(), indent=2) + "\n", encoding="utf-8")
    (OUT / "w2_bridge_verification.json").write_text(json.dumps(check, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(check))


if __name__ == "__main__":
    main()
