"""Construct PIT-safe Job3 I x Allocation research inputs from recovered ledgers."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


IDENTITY_COLUMNS = ("signal_date", "code", "entry_date", "exit_date", "selector_id", "policy_id")


def _join_keys(i_rows: pd.DataFrame, allocation_rows: pd.DataFrame) -> list[str]:
    keys = [name for name in IDENTITY_COLUMNS if name in i_rows and name in allocation_rows]
    if not {"signal_date", "code"}.issubset(keys):
        raise ValueError("I and allocation rows require signal_date and code identities")
    return keys


def integrate_i_and_allocation(
    i_rows: pd.DataFrame, allocation_rows: pd.DataFrame, *, candidate_id: str
) -> pd.DataFrame:
    """Multiply only decision-time I and Allocation scores, then renormalize daily."""
    keys = _join_keys(i_rows, allocation_rows)
    i = i_rows[keys + ["m_score"]].copy().rename(columns={"m_score": "i_m_score"})
    allocation = allocation_rows.copy()
    if "eligible_obs_10d" in allocation:
        allocation = allocation.loc[allocation.eligible_obs_10d.astype(bool)].copy()
    if allocation.duplicated(keys).any() or i.duplicated(keys).any():
        raise ValueError("integrated candidate identities must be unique")
    result = allocation.merge(i, on=keys, how="inner", validate="one_to_one")
    if len(result) != len(allocation):
        raise ValueError("I ledger does not cover every allocation identity")
    result["m_score"] = pd.to_numeric(result["m_score"], errors="raise") * pd.to_numeric(result["i_m_score"], errors="raise")
    if (result.m_score <= 0).any():
        raise ValueError("integrated scores must remain positive")
    result["current_cap"] = pd.to_numeric(result["current_cap"], errors="raise")
    denominator = result.groupby("signal_date")["m_score"].transform("sum")
    result["allocation_fraction"] = result.current_cap * result.m_score / denominator
    result["sized_allocation_fraction"] = result.allocation_fraction
    result["allocation_candidate_id"] = "ALLOCATION_034__I_INTEGRATED"
    result["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    result["integrated_candidate_id"] = candidate_id
    return result.drop(columns=["i_m_score"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--i-ledger", type=Path, required=True)
    parser.add_argument("--allocation-ledger", type=Path, required=True)
    parser.add_argument("--candidate-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    i_rows = pd.read_csv(args.i_ledger, compression="infer", low_memory=False)
    allocation_rows = pd.read_csv(args.allocation_ledger, compression="infer", low_memory=False)
    result = integrate_i_and_allocation(i_rows, allocation_rows, candidate_id=args.candidate_id)
    if pd.to_datetime(result.signal_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("sealed 2026 input detected")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")
    args.output.with_suffix(".manifest.json").write_text(json.dumps({
        "basis": "JOB3_CORRECTIVE_I_X_ALLOCATION_034_DECISION_TIME_SCORE_PRODUCT",
        "candidate_id": args.candidate_id,
        "i_ledger": str(args.i_ledger),
        "allocation_ledger": str(args.allocation_ledger),
        "output_rows": len(result),
        "uses_2026_outcomes": False,
        "pit_status": "PIT_PROXY_RESEARCH_ONLY",
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
