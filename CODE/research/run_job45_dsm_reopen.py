"""Selective W1 repair replays without rewriting the completed DSM package."""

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
    rows = []
    for k in range(1, 11):
        rows.append({**base, "candidate_id": f"DSM_K{k}_CAPFIRST_V2", "dynamic_base_slots": k,
                     "strict_cap_first": True})
    for base_k, expansion in ((5, 12), (8, 15), (10, 15)):
        rows.append({**base, "candidate_id": f"DSM_K{base_k}_EXP{expansion}_CAPFIRST_V2",
                     "dynamic_base_slots": base_k, "dynamic_expansion_slots": expansion,
                     "strict_cap_first": True})
    for k in (1, 3, 5):
        rows.append({**base, "candidate_id": f"DSM_K{k}_RUN1_ENTRYFIRST",
                     "dynamic_base_slots": k, "strict_cap_first": False,
                     "run1_weak_entry_first": True})
    for drop in (0.05, 0.20):
        rows.append({**base, "candidate_id": f"DSM_K1_HOLD_DROP{int(drop * 100):02d}",
                     "dynamic_base_slots": 1, "strict_cap_first": False,
                     "early_exit_score_drop_ratio": drop})
    for k in (3, 5):
        rows.append({**base, "candidate_id": f"DSM_K{k}_POWER125",
                     "dynamic_base_slots": k, "strict_cap_first": False,
                     "dynamic_allocation_power": 1.25})
    return pd.DataFrame(rows).sort_values("candidate_id").reset_index(drop=True)


def main() -> None:
    options = catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", nargs="+", choices=tuple(options.candidate_id), required=True)
    parser.add_argument("--cost-bps", type=float, choices=(5.0, 10.0, 25.0), default=10.0)
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    destination = args.output_root
    destination.mkdir(parents=True, exist_ok=True)
    options.to_csv(destination / "w1_repair_candidate_catalog.csv", index=False)
    prior.ROOT = destination
    prior.TASK = TASK
    _, select, yellow, original, labels, markets = load_carrier()
    scored = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    pin = json.loads((SOURCE_ROOT / "replays" / prior.BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    if inherited.frame_hash(scored) != pin["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    configs = options.set_index("candidate_id").to_dict("index")
    result_path = destination / "w1_repair_run_dispositions.csv"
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
