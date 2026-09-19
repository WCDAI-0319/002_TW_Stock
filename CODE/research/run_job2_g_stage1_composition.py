"""Run the bounded P5/P7 composition comparison against frozen Job1 evidence."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.research.evaluate_job2_g_composition import apply_g_cap, independent_trade_summary
from CODE.research.replay_job2_formal_g_candidate import prepare_candidate_rows
from CODE.tw_g.materialize import materialize_foundation


CANDIDATES = (
    ("BASELINE_DEGRADED", 4.8, 3.2, "Each new source supplies the minimum 40% annual breadth coverage required by Candidate B."),
    ("P5_FULL_OBJECTIVE", 12.0, 3.2, "P5 breadth alone represents its entire redesigned P5 objective; P7 remains degraded."),
    ("P7_FULL_OBJECTIVE", 4.8, 8.0, "P7 margin-level alone represents its entire redesigned P7 objective; P5 remains degraded."),
    ("BOTH_FULL_OBJECTIVES", 12.0, 8.0, "Each single reconstructed source represents its entire redesigned pool objective."),
)


def _replay_candidate(
    *,
    candidate_id: str,
    p5_weight: float,
    p7_weight: float,
    daily_ledger: pd.DataFrame,
    historical: pd.DataFrame,
    certification: pd.DataFrame,
    p5: list[dict[str, str]],
    p7: list[dict[str, str]],
    output_dir: Path,
) -> Path:
    candidate_rows, weights = prepare_candidate_rows(p5, p7, p5_weight=p5_weight, p7_weight=p7_weight)
    all_risks = pd.concat([historical[~historical["sensor_id"].isin(weights)], pd.DataFrame(candidate_rows)], ignore_index=True)
    candidate_certification = certification.copy()
    candidate_certification.loc[candidate_certification["sensor_id"].isin(weights), "sensor_weight"] = (
        candidate_certification.loc[candidate_certification["sensor_id"].isin(weights), "sensor_id"].map(weights)
    )
    target = output_dir / candidate_id / "g_replay"
    materialize_foundation(
        decision_dates=daily_ledger["decision_date"].astype(str).tolist(),
        fred_l1=pd.DataFrame(),
        additional_risks=all_risks,
        certification=candidate_certification,
        output_dir=target,
        source_hashes={
            "stage1_candidate": candidate_id,
            "p5_weight": str(p5_weight),
            "p7_weight": str(p7_weight),
            "baseline_contract": "JOB2_TRUST_DOCTRINE_RECONCILIATION_20260919",
        },
        source_evidence_verified=True,
    )
    return target / "daily_g_ledger_2017_2025.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-ledger", type=Path, required=True)
    parser.add_argument("--historical-risks", type=Path, required=True)
    parser.add_argument("--certification", type=Path, required=True)
    parser.add_argument("--p5-risks", type=Path, required=True)
    parser.add_argument("--p7-risks", type=Path, required=True)
    parser.add_argument("--trade-ledger", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--candidate-id", choices=[row[0] for row in CANDIDATES])
    args = parser.parse_args()

    daily = pd.read_csv(args.daily_ledger, keep_default_na=False)
    historical = pd.read_csv(args.historical_risks, low_memory=False)
    certification = pd.read_csv(args.certification, keep_default_na=False)
    p5 = pd.read_csv(args.p5_risks, keep_default_na=False).to_dict("records")
    p7 = pd.read_csv(args.p7_risks, keep_default_na=False).to_dict("records")
    trades = pd.read_csv(args.trade_ledger, low_memory=False)
    if pd.to_datetime(trades["signal_date"], errors="raise").dt.year.gt(2025).any():
        raise ValueError("2026 and later outcomes are sealed from Stage 1")

    summaries: list[pd.DataFrame] = []
    yearly_rows: list[pd.DataFrame] = []
    candidates = tuple(row for row in CANDIDATES if args.candidate_id is None or row[0] == args.candidate_id)
    for candidate_id, p5_weight, p7_weight, rationale in candidates:
        g_path = _replay_candidate(
            candidate_id=candidate_id,
            p5_weight=p5_weight,
            p7_weight=p7_weight,
            daily_ledger=daily,
            historical=historical,
            certification=certification,
            p5=p5,
            p7=p7,
            output_dir=args.output_dir,
        )
        capped = apply_g_cap(trades, pd.read_csv(g_path))
        summary, yearly = independent_trade_summary(capped)
        summary = summary.assign(candidate_id=candidate_id, p5_weight=p5_weight, p7_weight=p7_weight, rationale=rationale)
        yearly = yearly.assign(candidate_id=candidate_id)
        summaries.append(summary)
        yearly_rows.append(yearly)
        capped.to_csv(args.output_dir / candidate_id / "g_cap_equivalent_independent_trade_ledger.csv.gz", index=False, compression="gzip")

    summary_frame = pd.concat(summaries, ignore_index=True)
    yearly_frame = pd.concat(yearly_rows, ignore_index=True)
    summary_frame.to_csv(args.output_dir / "stage1_candidate_summary.csv", index=False)
    yearly_frame.to_csv(args.output_dir / "stage1_candidate_yearly_reset.csv", index=False)
    print(summary_frame.to_string(index=False))


if __name__ == "__main__":
    main()
