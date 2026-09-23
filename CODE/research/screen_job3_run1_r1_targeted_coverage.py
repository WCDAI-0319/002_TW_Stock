"""Screen the D56 targeted-coverage lesson without outcome labels."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


RESTORED_SELECTOR = "REFINE_S_R0.450_V2.500_D36_OFF"


def screen(base: pd.DataFrame, frontier: pd.DataFrame, year: int) -> dict[str, object]:
    """Return only identity coverage deltas for a fixed current Rapid frontier."""
    base = base.copy()
    base["signal_date"] = pd.to_datetime(base.signal_date, errors="raise")
    base["code"] = base.code.astype(str).str.zfill(4)
    frontier = frontier.copy()
    frontier["date"] = pd.to_datetime(frontier.date, errors="raise")
    frontier["code"] = frontier.code.astype(str).str.zfill(4)
    if max(base.signal_date.max(), frontier.date.max()) > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")
    existing = base.loc[
        base.lane.eq("RAPID20") & base.signal_date.dt.year.eq(year), ["signal_date", "code"]
    ].drop_duplicates()
    restored = frontier.loc[
        frontier.selector.eq(RESTORED_SELECTOR) & frontier.date.dt.year.eq(year), ["date", "code"]
    ].rename(columns={"date": "signal_date"}).drop_duplicates()
    extra = restored.merge(existing, on=["signal_date", "code"], how="left", indicator=True)
    extra = extra.loc[extra._merge.eq("left_only"), ["signal_date", "code"]]
    return {
        "basis": "JOB3_R1_D56_TARGETED_CURRENT_RAPID_FRONTIER_IDENTITY_SCREEN",
        "year": year,
        "restored_selector": RESTORED_SELECTOR,
        "frozen_rapid_identities": int(len(existing)),
        "restored_frontier_identities": int(len(restored)),
        "targeted_extra_identities": int(len(extra)),
        "targeted_extra_codes": int(extra.code.nunique()),
        "includes_5259": bool(extra.code.eq("5259").any()),
        "uses_outcome_labels": False,
        "uses_2026_outcomes": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--frontier", type=Path, required=True)
    parser.add_argument("--year", type=int, default=2019)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = screen(pd.read_csv(args.base, low_memory=False), pd.read_csv(args.frontier, low_memory=False), args.year)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
