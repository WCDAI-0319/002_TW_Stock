"""Replay the omitted fixed-K5 matched reference on the final W2 source."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research import run_job45_dynamic_state_machine as prior
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job4_capital_priority import load_carrier, priority_scores, ROOT as SOURCE_ROOT
from CODE.research.run_job45_g_dsm_interaction import TASK, catalog


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    destination = args.output_root
    destination.mkdir(parents=True, exist_ok=True)
    config = catalog().set_index("candidate_id").loc["W2_K3_CONTROL"].to_dict()
    config.update(candidate_id="W2_K5_CONTROL", dynamic_base_slots=5,
                  causal_support="MATCHED_FIXED_K_REFERENCE", ranking_eligible=True)
    pd.DataFrame([config]).to_csv(destination / "w2_k5_reference_config.csv", index=False)
    prior.ROOT = destination
    prior.TASK = TASK
    _, select, yellow, original, labels, markets = load_carrier()
    scored = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    pin = json.loads((SOURCE_ROOT / "replays" / prior.BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    if inherited.frame_hash(scored) != pin["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    status = prior.run_cell(config, scored, yellow, original, labels, markets, 10.0)
    pd.DataFrame([{"candidate_id": "W2_K5_CONTROL", "cost_bps": 10.0, "status": status}]).to_csv(
        destination / "w2_replay_dispositions.csv", index=False)
    print("REPLAY_DONE", "W2_K5_CONTROL", status, flush=True)


if __name__ == "__main__":
    main()
