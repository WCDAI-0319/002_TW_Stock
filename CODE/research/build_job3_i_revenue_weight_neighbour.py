"""Regenerate one I-only continuous-weight neighbour from annotated trades."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research.build_job3_i_revenue_candidates import candidate_rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--annotated-ledger", type=Path, required=True)
    parser.add_argument("--confirmed-weight", type=float, required=True)
    parser.add_argument("--unconfirmed-weight", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = pd.read_csv(args.annotated_ledger, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False)
    if rows[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 annotated ledger detected")
    result = candidate_rows(
        rows,
        "I_REVENUE_CONTINUOUS_WEIGHT",
        confirmed_weight=args.confirmed_weight,
        unconfirmed_weight=args.unconfirmed_weight,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")
    args.output.with_suffix(".manifest.json").write_text(json.dumps({
        "basis": "JOB3_I_ONLY_CONTINUOUS_WEIGHT_PARAMETER_NEIGHBOUR",
        "confirmed_weight": args.confirmed_weight,
        "unconfirmed_weight": args.unconfirmed_weight,
        "uses_2026_outcomes": False,
        "pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "output_rows": len(result),
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
