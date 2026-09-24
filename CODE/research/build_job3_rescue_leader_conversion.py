"""Join hindsight-only leader labels to stateful portfolio funding events."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def build_leader_conversion(rows: pd.DataFrame, events: pd.DataFrame, *, candidate_id: str) -> pd.DataFrame:
    """Return row-level diagnostic funding attribution; no outcome enters funding logic."""
    required = {"signal_date", "entry_date", "code", "allocation_fraction", "realized_return", "ret20_percentile"}
    missing = required.difference(rows.columns)
    if missing:
        raise ValueError(f"rows missing {sorted(missing)}")
    output = rows.copy()
    output["entry_date"] = pd.to_datetime(output.entry_date, errors="raise")
    output["signal_date"] = pd.to_datetime(output.signal_date, errors="raise")
    output["code"] = output.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    # Leader cohorts are defined at the decision timestamp, not by a later
    # executable fill date; YEARLY_RESET cross-year identities remain visibly
    # unfunded when the frozen replay excludes them.
    output["year"] = output.signal_date.dt.year
    if output.year.gt(2025).any():
        raise ValueError("sealed 2026 input detected")
    output["leader_top_decile_audit_only"] = output.groupby("year").realized_return.rank(method="first", pct=True).gt(.9)
    output["leader_top_quartile_audit_only"] = output.groupby("year").realized_return.rank(method="first", pct=True).gt(.75)

    entries = events.loc[events.event_type.eq("FROZEN_ENTRY"), ["date", "code", "notional"]].copy()
    entries["date"] = pd.to_datetime(entries.date, errors="raise")
    entries["code"] = entries.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    grouped_events = entries.groupby(["date", "code"], as_index=False).notional.sum().rename(columns={"date": "entry_date", "notional": "code_funded_notional"})
    grouped_rows = output.groupby(["entry_date", "code"])["allocation_fraction"].transform("sum")
    output = output.merge(grouped_events, on=["entry_date", "code"], how="left")
    output["code_funded_notional"] = output.code_funded_notional.fillna(0.0)
    output["initial_funded_notional"] = output.code_funded_notional * output.allocation_fraction / grouped_rows
    output["funded"] = output.initial_funded_notional.gt(0)
    daily_funded = output.groupby("entry_date").initial_funded_notional.transform("sum")
    output["initial_funded_fraction"] = output.initial_funded_notional / daily_funded.where(daily_funded.gt(0), 1.0)
    output["candidate_id"] = candidate_id
    return output


def summarize_conversion(rows: pd.DataFrame) -> pd.DataFrame:
    rows = rows.copy()
    rows["cohort"] = "SAME_DATE_NON_LEADER_CONTROL"
    rows.loc[rows.leader_top_decile_audit_only, "cohort"] = "TOP_DECILE_LEADER_AUDIT_ONLY"
    annual_total = rows.groupby(["candidate_id", "year"]).initial_funded_notional.transform("sum")
    rows["annual_funded_notional_share"] = rows.initial_funded_notional / annual_total.where(annual_total.gt(0), 1.0)
    return rows.groupby(["candidate_id", "year", "cohort"], as_index=False).agg(
        identities=("code", "size"),
        top_decile_rank_capture=("ret20_percentile", lambda s: float(s.ge(.9).mean())),
        top_quartile_rank_capture=("ret20_percentile", lambda s: float(s.ge(.75).mean())),
        funded_rate=("funded", "mean"),
        funded_notional_share=("annual_funded_notional_share", "sum"),
        mean_initial_funded_fraction=("initial_funded_fraction", "mean"),
        median_initial_funded_fraction=("initial_funded_fraction", "median"),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--candidate-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    rows = pd.read_csv(args.trades, compression="infer", low_memory=False)
    events = pd.read_csv(args.events, compression="infer", low_memory=False)
    result = build_leader_conversion(rows, events, candidate_id=args.candidate_id)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.loc[result.year.isin([2019, 2024, 2025])].to_csv(args.output, index=False)
    summarize_conversion(result).query("year in [2019, 2024, 2025]").to_csv(args.summary, index=False)


if __name__ == "__main__":
    main()
