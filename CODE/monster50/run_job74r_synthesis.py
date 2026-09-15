"""Materialize JOB74R uncapped same-lineage research inputs."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.job74r_synthesis import generate_industry_multiplier_hybrids, generate_m50_b_uncapped
from CODE.monster50.research_proxy_replay import build_research_proxy_snapshot
from CODE.monster50.run_research_proxy import _load_events, _load_market


OUTPUT_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "job74r_m50_synthesis_20260915"


def main() -> None:
    market = _load_market()
    quarantined = apply_post_event_quarantine(market, _load_events(), sessions=60)
    intervals = pd.read_csv(ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv", dtype={"code": str})
    snapshot = build_research_proxy_snapshot(quarantined, intervals)
    candidates = generate_m50_b_uncapped(snapshot)
    hybrids, configurations = generate_industry_multiplier_hybrids(snapshot)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    candidates.to_csv(OUTPUT_DIR / "m50_b_uncapped_candidates_2017_2025.csv", index=False)
    hybrids.to_csv(
        OUTPUT_DIR / "hybrid_candidates_2017_2025.csv.zip",
        index=False,
        compression={"method": "zip", "archive_name": "hybrid_candidates_2017_2025.csv"},
    )
    configurations.to_csv(OUTPUT_DIR / "hybrid_configurations_pre_outcome.csv", index=False)
    print({"candidate_count": len(candidates), "candidate_days": int(candidates["date"].nunique()), "hybrid_candidates": len(hybrids)})


if __name__ == "__main__":
    main()
