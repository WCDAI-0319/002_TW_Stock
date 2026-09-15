"""One isolated, memory-bounded annual stage of the JOB77R replay."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.rapid20.job77r_select_entry import build_native_labels
from CODE.rapid20.pit_sources import generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows


RUN_ONE_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
OUTPUT = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915" / "yearly"
RUNTIME = ROOT / "tools" / ".runtime" / "job77r"


def main(year: int, stage: str) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    RUNTIME.mkdir(parents=True, exist_ok=True)
    events = _events()
    if stage == "features":
        _features(year, events)
    else:
        _labels(year, events)


def _features(year: int, events: pd.DataFrame) -> None:
    current = _year(year)
    current[["date"]].drop_duplicates().to_csv(OUTPUT / f"sessions_{year}.csv", index=False)
    prior_path = RUNTIME / f"tail_{year - 1}.csv.gz"
    prior = pd.read_csv(prior_path, dtype={"code": str}, parse_dates=["date"]) if prior_path.exists() else current.iloc[0:0].copy()
    if not prior.empty:
        prior["code"] = prior["code"].astype(str).str.zfill(4)
    context = pd.concat([prior, current], ignore_index=True)
    if year >= 2018:
        features = build_proxy_feature_rows(context, events)
        features["pit_valid"] = features[["ret60", "ret10", "vol20", "vol5_20", "rs20"]].notna().all(axis=1)
        features["lane"] = "RAPID_ONLY_V2"
        annual = features.loc[pd.to_datetime(features.date).dt.year.eq(year)].copy()
        parent = generate_frozen_candidates(annual).rename(columns={"signal_date": "date"})
        parent = parent.merge(annual[["date", "code", "ret60", "ret10", "ret20", "vol20", "vol5_20", "rs20", "ca_quarantine_clean"]], on=["date", "code"], how="inner", validate="one_to_one")
        parent.to_csv(OUTPUT / f"parent_{year}.csv.gz", index=False, compression="gzip")
    tail = current.sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
    tail.to_csv(RUNTIME / f"tail_{year}.csv.gz", index=False, compression="gzip")


def _labels(year: int, events: pd.DataFrame) -> None:
    current = _year(year)
    next_rows = _year(year + 1).sort_values(["code", "date"]).groupby("code", sort=False).head(10) if year < 2025 else current.iloc[0:0].copy()
    prior_path = RUNTIME / f"tail_{year - 1}.csv.gz"
    prior = pd.read_csv(prior_path, dtype={"code": str}, parse_dates=["date"]) if prior_path.exists() else current.iloc[0:0].copy()
    if not prior.empty:
        prior["code"] = prior["code"].astype(str).str.zfill(4)
    ca_context = apply_post_event_quarantine(pd.concat([prior, current], ignore_index=True), events, sessions=60)
    ca_current = ca_context.loc[pd.to_datetime(ca_context.date).dt.year.eq(year)].copy()
    context = pd.concat([ca_current, next_rows], ignore_index=True)
    context["ca_quarantine_clean"] = context["ca_quarantine_clean"].fillna(True)
    labels = build_native_labels(context)
    labels = labels.loc[labels.date.dt.year.eq(year), ["date", "code", "ca_quarantine_clean", "native_label_eligible", "label_hit_30pct_10bd", "first30_session"]]
    positive = labels.loc[labels.ca_quarantine_clean & labels.native_label_eligible & labels.label_hit_30pct_10bd]
    positive.to_csv(OUTPUT / f"positive_universe_{year}.csv.gz", index=False, compression="gzip")
    if year >= 2018:
        parent = pd.read_csv(OUTPUT / f"parent_{year}.csv.gz", dtype={"code": str}, parse_dates=["date"])
        parent["code"] = parent["code"].astype(str).str.zfill(4)
        parent[["date", "code"]].merge(labels, on=["date", "code"], how="left", validate="one_to_one").to_csv(OUTPUT / f"parent_labels_{year}.csv.gz", index=False, compression="gzip")


def _year(year: int) -> pd.DataFrame:
    archive = RUN_ONE_SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
    return load_nested_yearly_market_csv(archive, year)


def _events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, required=True, choices=range(2017, 2026))
    parser.add_argument("--stage", choices=("features", "labels"), required=True)
    args = parser.parse_args()
    main(args.year, args.stage)
