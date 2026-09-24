"""Small interpretable current-source ConvictionScore v2 for Job3 Rescue."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.monster50.feature_snapshot import build_feature_snapshot
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
WEIGHTS = {"ret20": .5, "ret10": .2, "vol20": .2, "volume_ratio_5_20": .1}
VARIANTS = {
    "RET20_RET10": {"ret20": .7, "ret10": .3},
    "RET20_RET10_VOL20": {"ret20": .5, "ret10": .25, "vol20": .25},
    "FULL": WEIGHTS,
}


def build_conviction_score_v2(rows: pd.DataFrame, features: pd.DataFrame, *, weights: dict[str, float] = WEIGHTS) -> pd.DataFrame:
    required = {"signal_date", "code", "current_cap"}
    if missing := required.difference(rows.columns):
        raise ValueError(f"rows missing {sorted(missing)}")
    if not weights or any(weight <= 0 for weight in weights.values()) or not abs(sum(weights.values()) - 1.0) < 1e-9:
        raise ValueError("conviction weights must be positive and sum to one")
    feature_columns = {"date", "code", *weights}
    if missing := feature_columns.difference(features.columns):
        raise ValueError(f"features missing {sorted(missing)}")
    output = rows.copy()
    output["signal_date"] = pd.to_datetime(output.signal_date, errors="raise")
    output["code"] = output.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    panel = features[["date", "code", *weights]].copy()
    panel["date"] = pd.to_datetime(panel.date, errors="raise")
    panel["code"] = panel.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    output = output.merge(panel, left_on=["signal_date", "code"], right_on=["date", "code"], how="left", validate="many_to_one")
    if output[list(weights)].isna().any().any():
        raise ValueError("current-source feature panel does not cover every frozen identity")
    score = pd.Series(0., index=output.index)
    for field, weight in weights.items():
        percentile = output.groupby("signal_date")[field].rank(method="average", pct=True)
        output[f"{field}_percentile"] = percentile
        score += weight * percentile
    output["conviction_score_v2"] = score
    output["m_score"] = .5 + score
    total = output.groupby("signal_date").m_score.transform("sum")
    output["allocation_fraction"] = output.current_cap * output.m_score / total
    output["sized_allocation_fraction"] = output.allocation_fraction
    output["allocation_candidate_id"] = "CONVICTION_SCORE_V2_CURRENT_SOURCE"
    output["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    return output.drop(columns=["date"])


def _market(source: Path) -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return pd.concat(frames, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--variant", choices=VARIANTS, default="FULL")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = pd.read_csv(args.trades, compression="infer", low_memory=False)
    if pd.to_datetime(rows.signal_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("sealed 2026 input detected")
    result = build_conviction_score_v2(rows, build_feature_snapshot(_market(args.source)), weights=VARIANTS[args.variant])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")


if __name__ == "__main__":
    main()
