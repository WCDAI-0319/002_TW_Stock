"""Batch-safe repeat ignition metadata observable at signal close.

The inherited entry-order event ledger remains historical screen evidence. It
cannot be used as a live score: rows sharing the next-open entry date may be
sequentially mistaken for predecessors. This task-specific adapter classifies
the entire same-signal batch against *earlier* entered, still-active rows.
"""
from __future__ import annotations

import pandas as pd


def build(rows: pd.DataFrame) -> pd.DataFrame:
    required = {"code", "lane", "signal_date", "entry_date", "exit_date"}
    if not required.issubset(rows.columns):
        raise ValueError("MISSING_SIGNAL_TIME_REPEAT_FIELDS")
    x = rows.loc[:, sorted(required)].copy()
    x["code"] = x.code.astype(str).str.zfill(4)
    for field in ("signal_date", "entry_date", "exit_date"):
        x[field] = pd.to_datetime(x[field], errors="raise")
        if x[field].dt.year.gt(2025).any():
            raise ValueError("SEALED_DATE_IN_REPEAT_METADATA")
    if (x.entry_date <= x.signal_date).any() or (x.exit_date < x.entry_date).any():
        raise ValueError("INVALID_SIGNAL_ENTRY_EXIT_CHRONOLOGY")
    kind = pd.Series(index=x.index, dtype="object")
    ordinal = pd.Series(0, index=x.index, dtype="int64")
    for _, by_code in x.sort_values(["code", "signal_date", "entry_date"], kind="mergesort").groupby("code", sort=False):
        seen: list[tuple[pd.Timestamp, pd.Timestamp, str]] = []
        prior_repeat_dates = 0
        for signal, batch in by_code.groupby("signal_date", sort=True):
            # No row in this batch enters the predecessor set until all rows
            # are classified. Prior exits at the next open remain observable
            # at signal close; exits at or before signal close do not.
            seen = [row for row in seen if row[1] > signal]
            active_lanes = {lane for entry, exit_date, lane in seen if entry <= signal < exit_date}
            batch_repeats = False
            for row in batch.itertuples():
                same = row.lane in active_lanes
                cross = any(lane != row.lane for lane in active_lanes)
                label = "CROSS_LANE_IGNITION" if cross else ("REPEAT_SAME_LANE_IGNITION" if same else "FIRST_IGNITION")
                kind.loc[row.Index] = label
                if label == "REPEAT_SAME_LANE_IGNITION":
                    ordinal.loc[row.Index] = prior_repeat_dates + 1
                    batch_repeats = True
                else:
                    ordinal.loc[row.Index] = prior_repeat_dates
            if batch_repeats:
                prior_repeat_dates += 1
            seen.extend((row.entry_date, row.exit_date, str(row.lane)) for row in batch.itertuples())
    if kind.isna().any():
        raise ValueError("REPEAT_METADATA_UNCLASSIFIED")
    result = pd.DataFrame({"ignition_type": kind, "repeat_ignition_number": ordinal}, index=x.index)
    return result
