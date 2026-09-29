"""Separate DSM decision transitions from funded human order actions."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidates", nargs="+", required=True)
    args = parser.parse_args()
    records = []
    for candidate in args.candidates:
        root = args.replay_root / candidate
        navs = sorted((root / "nav").glob("*.csv"))
        events = sorted((root / "events").glob("*.csv.gz"))
        if not navs or len(events) != len(navs):
            raise ValueError(f"incomplete replay for {candidate}")
        for nav_path, event_path in zip(navs, events):
            if nav_path.stem != event_path.name.split(".")[0]:
                raise ValueError(f"year mismatch for {candidate}")
            nav = pd.read_csv(nav_path)
            try:
                event = pd.read_csv(event_path)
            except pd.errors.EmptyDataError:
                event = pd.DataFrame(columns=["slot_transition"])
            decisions = Counter()
            for value in nav.slot_transition_decisions.dropna():
                decisions.update(json.loads(value).values())
            funded = Counter(event.slot_transition.fillna("").astype(str))
            for name in sorted(set(decisions) | set(funded)):
                records.append({"candidate_id": candidate, "year": int(nav_path.stem),
                                "transition": name, "decision_count": decisions[name],
                                "funded_order_count": funded[name]})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
