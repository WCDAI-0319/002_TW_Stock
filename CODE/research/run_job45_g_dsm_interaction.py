"""W2 fixed-V4, same-rule-all-years G×DSM matched replay catalog."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research import run_job45_dynamic_state_machine as prior
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job4_capital_priority import load_carrier, priority_scores, ROOT as SOURCE_ROOT

ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"


def catalog() -> pd.DataFrame:
    base = prior.candidate_catalog().set_index("candidate_id").loc["DSM_K1"].to_dict()
    common = {**base, "strict_cap_first": True, "run1_weak_entry_first": True,
              "dynamic_base_slots": 1, "g_interaction_profile": "NONE"}
    rows = []
    for k in (1, 2, 3):
        rows.append({**common, "candidate_id": f"W2_K{k}_CONTROL", "dynamic_base_slots": k,
                     "causal_support": "MATCHED_FIXED_K_REFERENCE", "ranking_eligible": True})
    profiles = [
        ("K_ORANGE2", "G_STATE_X_K_CONCENTRATION", "BOUNDED_CAUSAL_TEST", True),
        ("K_NONGREEN2", "G_STATE_X_K_CONCENTRATION", "DIAGNOSTIC_BLANKET_STATE", False),
        ("K_DOWN_WEAK2", "G_TRANSITION_X_K_AND_STOCK_PROOF", "JUSTIFIED_CAUSAL_TEST", True),
        ("K_FASTDOWN_WEAK2", "G_TRANSITION_VELOCITY_DIRECTION", "EXPLORATORY_ONLY", False),
        ("EXPOSURE_DOWN_WEAK90", "G_STATE_X_TOTAL_EXPOSURE_UTILIZATION", "BOUNDED_CAUSAL_TEST", True),
        ("ENTRY_DOWN_Q95", "G_STATE_X_ENTRY_THRESHOLD", "UNSUPPORTED_G_ONLY_DIAGNOSTIC", False),
        ("HOLD_DOWN05", "G_TRANSITION_X_HOLD_WEAK_PROOF", "JUSTIFIED_CAUSAL_TEST", True),
        ("REPLACE_DOWN_MARGIN10", "G_STATE_X_CHALLENGER_HURDLE", "QUEUE_EVIDENCE_INSUFFICIENT_DIAGNOSTIC", False),
        ("WINNER_DOWN_UNPROTECT", "G_STATE_X_WINNER_PERSISTENCE", "NEGATIVE_CONTROL_UNPROMOTABLE", False),
        ("BREADTH_GREEN_K3", "G_STATE_X_OPPORTUNITY_BREADTH", "BREADTH_QUALITY_UNPROVEN_DIAGNOSTIC", False),
        ("INTEGRATED_K2_HOLD05", "G_K_X_HOLD_INTEGRATION", "JUSTIFIED_CAUSAL_TEST", True),
    ]
    for profile, family, support, eligible in profiles:
        rows.append({**common, "candidate_id": f"W2_{profile}",
                     "g_interaction_profile": profile, "interaction_family": family,
                     "causal_support": support, "ranking_eligible": eligible})
    repaired_profiles = [
        ("K_ORANGE2_CONTRACT", "G_STATE_X_K_CONCENTRATION_WITH_CONTRACTION"),
        ("K_DOWN_WEAK2_CONTRACT", "G_SAME_DAY_WEAK_X_K_WITH_CONTRACTION"),
        ("K_RECENTDOWN5_WEAK2_CONTRACT", "G_RECENT5_WEAK_X_K_WITH_CONTRACTION"),
        ("HOLD_RECENTDOWN5_05", "G_RECENT5_WEAK_X_HOLD_PROOF"),
        ("INTEGRATED_RECENTDOWN5", "G_RECENT5_WEAK_X_K_HOLD_INTEGRATION"),
    ]
    for profile, family in repaired_profiles:
        rows.append({**common, "candidate_id": f"W2_{profile}",
                     "g_interaction_profile": profile, "interaction_family": family,
                     "causal_support": "PRE_REGISTERED_BOUNDED_REPAIR_TEST", "ranking_eligible": True})
    return pd.DataFrame(rows).sort_values("candidate_id").reset_index(drop=True)


def main() -> None:
    options = catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", nargs="+", choices=tuple(options.candidate_id), required=True)
    parser.add_argument("--cost-bps", type=float, choices=(5.0, 10.0, 25.0), default=10.0)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    destination = args.output_root
    destination.mkdir(parents=True, exist_ok=True)
    options.to_csv(destination / "w2_candidate_catalog.csv", index=False)
    prior.ROOT = destination
    prior.TASK = TASK
    _, select, yellow, original, labels, markets = load_carrier()
    scored = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    pin = json.loads((SOURCE_ROOT / "replays" / prior.BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    if inherited.frame_hash(scored) != pin["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    configs = options.set_index("candidate_id").to_dict("index")
    result_path = destination / "w2_replay_dispositions.csv"
    results = pd.read_csv(result_path).to_dict("records") if result_path.exists() else []
    for candidate in args.candidates:
        print("REPLAY_START", candidate, flush=True)
        status = prior.run_cell(configs[candidate] | {"candidate_id": candidate}, scored, yellow,
                                original, labels, markets, args.cost_bps)
        results = [r for r in results if not (r["candidate_id"] == candidate and float(r["cost_bps"]) == args.cost_bps)]
        results.append({"candidate_id": candidate, "cost_bps": args.cost_bps, "status": status})
        pd.DataFrame(results).to_csv(result_path, index=False)
        print("REPLAY_DONE", candidate, status, flush=True)


if __name__ == "__main__":
    main()
