"""Construct bounded I-only revenue candidates from the Job3 availability panel."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research.build_job3_i_revenue_inventory import attach_latest_revenue
from CODE.research.optimize_job2_block_e_allocation import allocate_daily_cohorts
from CODE.research.optimize_job2_block_f_sizing import apply_position_cap


def annotate_i(rows: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    output = attach_latest_revenue(rows, panel)
    output["i_revenue_available"] = output.revenue_available_at.notna()
    output["i_revenue_confirmed"] = (
        output.i_revenue_available
        & output.positive_yoy.fillna(False).astype(bool)
        & output.accelerating_yoy.fillna(False).astype(bool)
    )
    return output


def candidate_rows(
    rows: pd.DataFrame,
    candidate_id: str,
    *,
    confirmed_weight: float = 1.25,
    unconfirmed_weight: float = 0.75,
) -> pd.DataFrame:
    """Apply one I-only decision-time policy, retaining frozen G semantics."""
    output = rows.copy()
    if candidate_id == "I_REVENUE_QUALITY_FILTER":
        # Missing issuer records do not become a hidden rejection mechanism.
        output = output.loc[~output.i_revenue_available | output.i_revenue_confirmed].copy()
        output["m_score"] = 1.0
    elif candidate_id == "I_REVENUE_CONTINUOUS_WEIGHT":
        if confirmed_weight <= 0 or unconfirmed_weight <= 0:
            raise ValueError("continuous I weights must be positive")
        output["m_score"] = 1.0
        output.loc[output.i_revenue_confirmed, "m_score"] = confirmed_weight
        output.loc[output.i_revenue_available & ~output.i_revenue_confirmed, "m_score"] = unconfirmed_weight
    else:
        raise ValueError(f"unknown I candidate: {candidate_id}")
    output = allocate_daily_cohorts(output)
    output = apply_position_cap(output, max_position_share=1.0)
    output["allocation_candidate_id"] = "EQUAL_SCORE_BASELINE__I_ONLY"
    output["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    output["i_candidate_id"] = f"{candidate_id}__CONF_{confirmed_weight:.2f}__UNCONF_{unconfirmed_weight:.2f}"
    return output


def confirmation_diagnostic(rows: pd.DataFrame) -> pd.DataFrame:
    output = rows.copy()
    output["i_confirmation_bucket"] = "MISSING_REVENUE_RECORD"
    output.loc[output.i_revenue_available & ~output.i_revenue_confirmed, "i_confirmation_bucket"] = "AVAILABLE_NOT_CONFIRMED"
    output.loc[output.i_revenue_confirmed, "i_confirmation_bucket"] = "POSITIVE_AND_ACCELERATING"
    return (
        output.assign(year=pd.to_datetime(output.signal_date).dt.year)
        .groupby(["year", "i_confirmation_bucket"], as_index=False)
        .agg(
            identities=("code", "size"),
            mean_realized_return=("realized_return", "mean"),
            median_realized_return=("realized_return", "median"),
            positive_return_share=("realized_return", lambda values: float((values > 0).mean())),
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Job3 I-only issuer revenue candidate inputs.")
    parser.add_argument("--base-ledger", type=Path, required=True)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    base = pd.read_csv(args.base_ledger, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False)
    panel = pd.read_csv(args.panel, parse_dates=["available_at"], low_memory=False)
    if base[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 base ledger detected")
    annotated = annotate_i(base, panel)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    confirmation_diagnostic(annotated).to_csv(args.output_dir / "i_revenue_confirmation_diagnostic.csv", index=False)
    for candidate_id in ("I_REVENUE_QUALITY_FILTER", "I_REVENUE_CONTINUOUS_WEIGHT"):
        candidate = candidate_rows(annotated, candidate_id)
        candidate.to_csv(args.output_dir / f"{candidate_id.lower()}_pre_liquidity.csv.gz", index=False, compression="gzip")
    (args.output_dir / "i_revenue_candidate_manifest.json").write_text(json.dumps({
        "basis": "JOB3_I_ONLY_REVENUE_CANDIDATES",
        "status": "RESEARCH_ONLY_NOT_MODEL_PROMOTION",
        "confirmation_policy": "diagnostic_only_no_trade_or_weight_change",
        "quality_filter_policy": "retain_missing_or_positive_and_accelerating",
        "continuous_weight_policy": "confirmed_1.25_available_not_confirmed_0.75_missing_1.00",
        "uses_2026_outcomes": False,
        "pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "base_rows": len(base),
        "revenue_available_rows": int(annotated.i_revenue_available.sum()),
        "revenue_confirmed_rows": int(annotated.i_revenue_confirmed.sum()),
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
