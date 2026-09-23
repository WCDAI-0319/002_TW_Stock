"""Construct the recoverable R6 combinations without changing frozen identities."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


IDENTITY_COLUMNS = ["lane", "tier", "selector_id", "signal_date", "code", "entry_date", "entry_price", "policy_id"]
EXIT_COLUMNS = ["exit_date", "exit_price", "exit_reason", "holding_sessions", "realized_return"]


def _identity_frame(rows: pd.DataFrame) -> pd.DataFrame:
    result = rows[IDENTITY_COLUMNS].copy()
    for column in ("signal_date", "entry_date"):
        result[column] = pd.to_datetime(result[column], errors="raise")
    result["code"] = result.code.astype(str).str.zfill(4)
    return result


def _assert_aligned(reference: pd.DataFrame, candidate: pd.DataFrame, name: str) -> None:
    if len(reference) != len(candidate) or not _identity_frame(reference).equals(_identity_frame(candidate)):
        raise ValueError(f"identity alignment failure for {name}")


def combine_r3_r4_r5(
    r3: pd.DataFrame,
    state: pd.DataFrame,
    r5: pd.DataFrame,
    *,
    apply_r4: bool,
    apply_r5: bool,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Apply the recovered R4 permission and R5 earliest-exit semantics to R3."""
    _assert_aligned(r3, state, "R4 state carrier")
    _assert_aligned(r3, r5, "R5 state carrier")
    if "yearly_reset_eligibility_exit_date" not in r3:
        raise ValueError("R3 carrier must retain frozen yearly-reset eligibility")
    result = r3.copy()
    for column in ("exit_date",):
        result[column] = pd.to_datetime(result[column], errors="raise")
    r5_exit_date = pd.to_datetime(r5.exit_date, errors="raise")
    r5_mask = r5.d72_d3_exit_applied.astype(bool) if apply_r5 else pd.Series(False, index=result.index)
    earlier = r5_mask & r5_exit_date.lt(result.exit_date)
    for column in EXIT_COLUMNS:
        result.loc[earlier, column] = r5.loc[earlier, column].to_numpy()
    if apply_r4:
        keep = ~state.d69_block.astype(bool)
        result = result.loc[keep].copy()
    summary = {
        "r4_removed": int((~keep).sum()) if apply_r4 else 0,
        "r5_qualified": int(r5_mask.sum()),
        "r5_earlier_exit_applied": int(earlier.sum()),
        "output_identities": int(len(result)),
    }
    return result, summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--r3", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--r5", type=Path, required=True)
    parser.add_argument("--apply-r4", action="store_true")
    parser.add_argument("--apply-r5", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    r3 = pd.read_csv(args.r3, low_memory=False)
    state = pd.read_csv(args.state, low_memory=False)
    r5 = pd.read_csv(args.r5, low_memory=False)
    result, summary = combine_r3_r4_r5(r3, state, r5, apply_r4=args.apply_r4, apply_r5=args.apply_r5)
    if pd.to_datetime(result[["signal_date", "entry_date", "exit_date"]].stack(), errors="raise").max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 output detected")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")
    args.summary.write_text(json.dumps({"uses_2026_outcomes": False, **summary}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
