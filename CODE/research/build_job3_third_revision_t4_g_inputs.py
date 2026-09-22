"""Create bounded global-G exposure-cap counterfactual ledgers.

State history and every downstream trade input remain untouched.  The only
delta is the single global state-to-cap map applied uniformly across 2017--25.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


CANONICAL_STATES = {"GREEN", "YELLOW", "ORANGE", "RED"}


def apply_cap_map(ledger: pd.DataFrame, cap_map: dict[str, float]) -> pd.DataFrame:
    """Return a ledger with only the globally mapped exposure cap replaced."""
    if set(cap_map) != CANONICAL_STATES:
        raise ValueError("cap map must cover exactly GREEN, YELLOW, ORANGE, and RED")
    if any(not 0 <= value <= 1 for value in cap_map.values()):
        raise ValueError("each cap must be in [0, 1]")
    known_states = set(ledger.g_state.dropna().unique())
    if not known_states.issubset(CANONICAL_STATES):
        raise ValueError("ledger contains a non-canonical G state")
    output = ledger.copy()
    output["current_cap"] = output.g_state.map(cap_map).fillna(0.0).astype(float)
    return output


def attach_counterfactual_g(trades: pd.DataFrame, ledger: pd.DataFrame) -> pd.DataFrame:
    """Attach a candidate G series and retain allocation fractions proportionally."""
    required_trades = {"signal_date", "current_cap", "allocation_fraction", "sized_allocation_fraction"}
    required_ledger = {"decision_date", "g_state", "current_cap"}
    if missing := required_trades.difference(trades.columns):
        raise ValueError(f"trades missing required fields: {sorted(missing)}")
    if missing := required_ledger.difference(ledger.columns):
        raise ValueError(f"ledger missing required fields: {sorted(missing)}")
    left = trades.copy()
    left["signal_date"] = pd.to_datetime(left.signal_date)
    right = ledger[["decision_date", "g_state", "current_cap"]].copy()
    right["decision_date"] = pd.to_datetime(right.decision_date)
    right = right.rename(columns={
        "decision_date": "counterfactual_g_decision_date",
        "g_state": "counterfactual_g_state",
        "current_cap": "counterfactual_current_cap",
    })
    output = left.merge(right, left_on="signal_date", right_on="counterfactual_g_decision_date", how="left", validate="many_to_one")
    if output.counterfactual_current_cap.isna().any():
        raise ValueError("candidate G ledger does not cover every retained signal date")
    old_cap = output.current_cap.astype(float)
    scale = pd.Series(0.0, index=output.index)
    active = old_cap > 0
    scale.loc[active] = output.loc[active, "counterfactual_current_cap"] / old_cap.loc[active]
    output["allocation_fraction"] = output.allocation_fraction.astype(float) * scale
    output["sized_allocation_fraction"] = output.sized_allocation_fraction.astype(float) * scale
    output["current_cap"] = output.pop("counterfactual_current_cap")
    output["g_state"] = output.pop("counterfactual_g_state")
    return output.drop(columns=["counterfactual_g_decision_date"])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-ledger", type=Path, required=True)
    parser.add_argument("--cap-map-json", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-trades", type=Path)
    parser.add_argument("--output-trades", type=Path)
    args = parser.parse_args()
    cap_map = {str(key): float(value) for key, value in json.loads(args.cap_map_json).items()}
    ledger = pd.read_csv(args.base_ledger, low_memory=False)
    if pd.to_datetime(ledger.decision_date).max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 ledger detected")
    output = apply_cap_map(ledger, cap_map)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output, index=False)
    if bool(args.base_trades) != bool(args.output_trades):
        raise ValueError("base-trades and output-trades must be supplied together")
    if args.base_trades:
        trades = pd.read_csv(args.base_trades, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False)
        counterfactual_trades = attach_counterfactual_g(trades, output)
        args.output_trades.parent.mkdir(parents=True, exist_ok=True)
        counterfactual_trades.to_csv(args.output_trades, index=False, compression="gzip")
    args.output.with_suffix(".manifest.json").write_text(
        json.dumps({
            "basis": "JOB3_T4_GLOBAL_G_EXPOSURE_CAP_MAPPING_COUNTERFACTUAL",
            "status": "COUNTERFACTUAL_INPUT_NOT_MODEL_PROMOTION",
            "uses_2026_outcomes": False,
            "base_ledger_sha256": _sha256(args.base_ledger),
            "base_trades_sha256": _sha256(args.base_trades) if args.base_trades else None,
            "global_cap_map": cap_map,
        }, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
