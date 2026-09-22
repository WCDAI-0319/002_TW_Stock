"""Verify that the archived M50 generator reconstructs frozen CORE trades."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.job1.job79r_profit_hold_exit import replay_m50_policy_grid
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


def _archive(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--ca-events", type=Path, required=True)
    parser.add_argument("--selector", default="B_SOFT_W0.5_S3.50")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replay-output", type=Path)
    args = parser.parse_args()
    candidates = pd.read_csv(args.candidates, dtype={"code": str})
    candidates["date"] = pd.to_datetime(candidates.date, errors="raise")
    entries = candidates.loc[candidates.selector_id.eq(args.selector), ["date", "code", "entry_tier"]]
    if entries.empty:
        raise ValueError("selector has no archived decision-time candidates")
    labels = pd.read_csv(args.labels, dtype={"code": str}, parse_dates=["date", "entry_date", "horizon_end"])
    events = pd.read_csv(args.ca_events, dtype={"code": str}, parse_dates=["event_date"])
    complete = entries.merge(labels[["date", "code", "entry_date", "horizon_end"]], on=["date", "code"], how="inner", validate="one_to_one")
    paths = complete[["date", "code", "entry_date", "horizon_end"]].rename(columns={"date": "signal_date"})
    admissible = apply_ca_censoring_to_frozen_paths(complete[["date", "code", "entry_tier"]], paths, events)["admissible"]
    entries = entries.merge(admissible[["date", "code"]], on=["date", "code"], how="inner", validate="one_to_one")
    replayed = []
    for year in range(2017, 2026):
        part = entries.loc[entries.date.dt.year.eq(year)]
        if not part.empty:
            replayed.append(replay_m50_policy_grid(part, load_nested_yearly_market_csv(_archive(args.source, year), year)))
    actual = pd.concat(replayed, ignore_index=True).query("policy_id == 'M50_TERMINAL_40BD'").copy()
    frozen = pd.read_csv(args.frozen, dtype={"code": str}, low_memory=False)
    frozen = frozen.loc[
        frozen.lane.eq("MONSTER50")
        & frozen.tier.eq("CORE")
        & frozen.policy_id.eq("M50_TERMINAL_40BD")
    ].copy()
    keys = ["signal_date", "code", "entry_date", "exit_date"]
    for frame in (actual, frozen):
        frame["code"] = frame.code.astype(str).str.zfill(4)
        for key in ("signal_date", "entry_date", "exit_date"):
            frame[key] = pd.to_datetime(frame[key]).dt.strftime("%Y-%m-%d")
    result = {
        "selector": args.selector,
        "archived_decision_time_candidate_rows": int(len(candidates.loc[candidates.selector_id.eq(args.selector)])),
        "ca_admissible_candidate_rows": int(len(entries)),
        "replayed_terminal_rows": int(len(actual)),
        "frozen_terminal_rows": int(len(frozen)),
        "missing_frozen_keys": int(len(frozen.merge(actual[keys], on=keys, how="left", indicator=True).query("_merge != 'both'"))),
        "extra_replayed_keys": int(len(actual.merge(frozen[keys], on=keys, how="left", indicator=True).query("_merge != 'both'"))),
        "uses_2026_outcomes": False,
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
    }
    if args.replay_output:
        args.replay_output.parent.mkdir(parents=True, exist_ok=True)
        actual.to_csv(args.replay_output, index=False, compression="gzip")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
