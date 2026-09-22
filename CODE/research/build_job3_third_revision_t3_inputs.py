"""Construct reproducible, decision-time Allocation/Sizing counterfactual inputs.

The builder changes only tier-level M weights and optional non-reallocated
position ceilings.  It retains the frozen signal, entry, exit, liquidity, and
global-G fields so the portfolio replay isolates capital deployment.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
import hashlib
import json
from pathlib import Path

import pandas as pd


def build_trade_input(
    rows: pd.DataFrame,
    *,
    tier_weights: Mapping[str, float],
    max_position_share: float = 1.0,
) -> pd.DataFrame:
    """Apply a decision-time tier map and optional cap, without reallocation."""
    if not 0 < max_position_share <= 1:
        raise ValueError("max_position_share must be in (0, 1]")
    required = {"signal_date", "tier_identity", "current_cap"}
    missing = required.difference(rows.columns)
    if missing:
        raise ValueError(f"input missing required columns: {sorted(missing)}")
    if set(rows.tier_identity.unique()).difference(tier_weights):
        raise ValueError("tier weight map must cover every retained tier")
    output = rows.copy()
    output["m_score"] = output.tier_identity.map(tier_weights).astype(float)
    if (output.m_score <= 0).any():
        raise ValueError("all tier weights must be positive")
    total = output.groupby("signal_date")["m_score"].transform("sum")
    output["allocation_fraction"] = output.current_cap * output.m_score / total
    output["max_position_share"] = max_position_share
    output["position_cap_fraction"] = output.current_cap * max_position_share
    output["sized_allocation_fraction"] = output[["allocation_fraction", "position_cap_fraction"]].min(axis=1)
    return output


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-ledger", type=Path, required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--candidate-id", required=True)
    parser.add_argument("--max-position-share", type=float, default=1.0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    rows = pd.read_csv(args.base_ledger, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False)
    if rows[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")
    controls = pd.read_csv(args.controls)
    record = controls.loc[controls.candidate_id.eq(args.candidate_id)]
    if len(record) != 1:
        raise ValueError("candidate id must occur exactly once in the supplied controls")
    excluded = {"candidate_id", "memory_penalty"}
    tier_weights = {key: float(value) for key, value in record.iloc[0].items() if key not in excluded}
    output = build_trade_input(rows, tier_weights=tier_weights, max_position_share=args.max_position_share)
    output["allocation_candidate_id"] = args.candidate_id
    output["sizing_candidate_id"] = f"T3_POSITION_CAP_{args.max_position_share:.4f}"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output, index=False, compression="gzip")
    manifest = {
        "basis": "JOB3_T3_DECISION_TIME_TIER_WEIGHT_AND_POSITION_CAP_COUNTERFACTUAL_INPUT",
        "status": "COUNTERFACTUAL_INPUT_NOT_MODEL_PROMOTION",
        "uses_2026_outcomes": False,
        "base_ledger_sha256": _sha256(args.base_ledger),
        "controls_sha256": _sha256(args.controls),
        "candidate_id": args.candidate_id,
        "max_position_share": args.max_position_share,
        "tier_weights": tier_weights,
    }
    args.output.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
