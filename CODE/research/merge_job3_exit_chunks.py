"""Merge bounded exit-only reconstruction chunks onto the frozen carrier."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


EXIT_COLUMNS = ["exit_date", "exit_price", "exit_reason", "holding_sessions", "realized_return", "yearly_reset_eligibility_exit_date"]


def merge_exit_chunks(base: pd.DataFrame, chunks: list[pd.DataFrame]) -> pd.DataFrame:
    output = base.copy().reset_index(names="_job3_carrier_row")
    output["yearly_reset_eligibility_exit_date"] = output.exit_date
    for chunk in chunks:
        required = {"_job3_carrier_row", *EXIT_COLUMNS}
        missing = required.difference(chunk.columns)
        if missing:
            raise ValueError(f"exit chunk missing columns: {sorted(missing)}")
        if chunk._job3_carrier_row.duplicated().any():
            raise ValueError("exit chunk has duplicate carrier identities")
        updates = chunk.set_index("_job3_carrier_row")[EXIT_COLUMNS]
        missing_rows = updates.index.difference(output._job3_carrier_row)
        if len(missing_rows):
            raise ValueError("exit chunk references an unknown carrier identity")
        for column in EXIT_COLUMNS:
            output.loc[output._job3_carrier_row.isin(updates.index), column] = output.loc[
                output._job3_carrier_row.isin(updates.index), "_job3_carrier_row"
            ].map(updates[column])
    return output.drop(columns=["_job3_carrier_row"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--chunks", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base = pd.read_csv(args.base, low_memory=False)
    chunks = [pd.read_csv(path, low_memory=False) for path in args.chunks]
    output = merge_exit_chunks(base, chunks)
    if pd.to_datetime(output[["signal_date", "entry_date", "exit_date"]].stack()).max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 output detected")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output, index=False, compression="gzip")


if __name__ == "__main__":
    main()
