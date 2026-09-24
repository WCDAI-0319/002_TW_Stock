"""Decision-time ret20-gated second-confirmation add orders for Job3 Rescue."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.research.build_job3_ignition_event_ledger import build as build_ignitions


def build_ret20_second_confirmation_adds(
    rows: pd.DataFrame, *, add_fraction: float, minimum_percentile: float = .75
) -> pd.DataFrame:
    if not 0 < add_fraction <= 1:
        raise ValueError("add fraction must be in (0, 1]")
    if not 0 < minimum_percentile <= 1:
        raise ValueError("minimum percentile must be in (0, 1]")
    required = {"code", "signal_date", "entry_date", "exit_date", "ignition_type", "repeat_ignition_number", "ret20_percentile"}
    missing = required.difference(rows.columns)
    if missing:
        raise ValueError(f"rows missing {sorted(missing)}")
    result = rows.copy()
    result["signal_date"] = pd.to_datetime(result.signal_date, errors="raise")
    result["entry_date"] = pd.to_datetime(result.entry_date, errors="raise")
    result["exit_date"] = pd.to_datetime(result.exit_date, errors="raise")
    result["code"] = result.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    result = result.loc[
        result.ignition_type.eq("REPEAT_SAME_LANE_IGNITION")
        & result.repeat_ignition_number.eq(1)
        & result.ret20_percentile.ge(minimum_percentile)
    ].copy()
    if result.entry_date.le(result.signal_date).any():
        raise ValueError("add order must execute at the next observable open")
    result["add_fraction"] = add_fraction
    result["entry_kind"] = "RET20_HIGH_SECOND_CONFIRMATION_ADD"
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--fraction", type=float, required=True)
    parser.add_argument("--minimum-percentile", type=float, default=.75)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    trades = pd.read_csv(args.trades, compression="infer", low_memory=False)
    if pd.to_datetime(trades.signal_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("sealed 2026 input detected")
    ignitions = build_ignitions(trades)
    result = build_ret20_second_confirmation_adds(
        ignitions, add_fraction=args.fraction, minimum_percentile=args.minimum_percentile
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")


if __name__ == "__main__":
    main()
