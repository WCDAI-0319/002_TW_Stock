"""Replay the unchanged G engine with the authorized P5R.1/P7R.1 inputs."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.tw_g.materialize import materialize_foundation


SLOT_BY_REPLACEMENT = {"P5R.1": "P5.1", "P7R.1": "P7.5"}
WEIGHT_BY_SLOT = {"P5.1": 4.8, "P7.5": 3.2}
POOL_BUDGET_BY_SLOT = {"P5.1": 12.0, "P7.5": 8.0}


def prepare_candidate_rows(
    p5_rows: list[dict[str, str]],
    p7_rows: list[dict[str, str]],
    *,
    p5_weight: float = WEIGHT_BY_SLOT["P5.1"],
    p7_weight: float = WEIGHT_BY_SLOT["P7.5"],
) -> tuple[list[dict[str, object]], dict[str, float]]:
    """Map authorized replacement evidence to their retained conceptual slots."""
    weights = {"P5.1": float(p5_weight), "P7.5": float(p7_weight)}
    for slot, weight in weights.items():
        if not 0.0 < weight <= POOL_BUDGET_BY_SLOT[slot]:
            raise ValueError(f"{slot} weight must be within its fixed pool budget")
    output: list[dict[str, object]] = []
    for row in [*p5_rows, *p7_rows]:
        replacement = row["sensor_id"]
        slot = SLOT_BY_REPLACEMENT[replacement]
        source_id = "SRC_TWG_P5_1" if replacement == "P5R.1" else "SRC_TWG_TWSE_MARGIN_FINANCING_AMOUNT_KTWD"
        series_id = replacement
        decision_date = row["decision_date"]
        output.append(
            {
                "sensor_id": slot,
                "available_at": f"{decision_date}T09:00:00+08:00",
                "valid_to": (
                    "2025-12-31T09:00:00+08:00"
                    if replacement == "P5R.1"
                    else "2024-07-11T09:00:00+08:00"
                ),
                "observation_date": row.get("source_period", decision_date),
                "series_id": series_id,
                "source_id": source_id,
                "source_path_or_url": row.get("available_at_rule", "RETAINED_SOURCE_EVIDENCE"),
                "vintage": "JOB2_RECONCILED_HISTORICAL_RECONSTRUCTION",
                "raw_value": float(row["risk"]),
                "value": float(row["risk"]),
                "sensor_velocity_percentile": None,
                "percentile_mode": "RELEASE_HELD" if replacement == "P5R.1" else "EXPANDING_PIT",
                "formula_id": (
                    "100_NEGATIVE_REVENUE_YOY_ISSUER_BREADTH"
                    if replacement == "P5R.1"
                    else "EXPANDING_PIT_PERCENTILE_MARGIN_FINANCING_BALANCE_LEVEL"
                ),
            }
        )
    return output, weights


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-ledger", type=Path, required=True)
    parser.add_argument("--historical-risks", type=Path, required=True)
    parser.add_argument("--certification", type=Path, required=True)
    parser.add_argument("--p5-risks", type=Path, required=True)
    parser.add_argument("--p7-risks", type=Path, required=True)
    parser.add_argument("--p5-weight", type=float, default=WEIGHT_BY_SLOT["P5.1"])
    parser.add_argument("--p7-weight", type=float, default=WEIGHT_BY_SLOT["P7.5"])
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    ledger = pd.read_csv(args.daily_ledger, keep_default_na=False)
    historical = pd.read_csv(args.historical_risks, low_memory=False)
    p5 = pd.read_csv(args.p5_risks, keep_default_na=False).to_dict("records")
    p7 = pd.read_csv(args.p7_risks, keep_default_na=False).to_dict("records")
    candidate_rows, weights = prepare_candidate_rows(
        p5, p7, p5_weight=args.p5_weight, p7_weight=args.p7_weight
    )
    candidate = pd.DataFrame(candidate_rows)
    all_risks = pd.concat(
        [historical[~historical["sensor_id"].isin(weights)], candidate], ignore_index=True
    )
    certification = pd.read_csv(args.certification, keep_default_na=False)
    certification.loc[certification["sensor_id"].isin(weights), "sensor_weight"] = (
        certification.loc[certification["sensor_id"].isin(weights), "sensor_id"].map(weights)
    )
    materialize_foundation(
        decision_dates=ledger["decision_date"].astype(str).tolist(),
        fred_l1=pd.DataFrame(),
        round2_observations=None,
        additional_risks=all_risks,
        certification=certification,
        output_dir=args.output_dir,
        source_hashes={
            "sensor:P5.1": "MOPS_FOUR_LANE_REPLAY_JOB2A5",
            "sensor:P7.5": "MI_MARGN_LEVEL_REPLAY_JOB2",
            "final_g_contract_handoff": "JOB2_TRUST_DOCTRINE_RECONCILIATION_20260919",
        },
        source_evidence_verified=True,
    )


if __name__ == "__main__":
    main()
