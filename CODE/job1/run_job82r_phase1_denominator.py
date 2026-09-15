"""Materialize JOB82R's full Rapid20 2018--2025 global native denominator."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.job1.job82r_rapid_stacking import build_global_evaluable_universe
from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.rapid20.job77r_select_entry import build_native_labels
from CODE.rapid20.proxy_features import build_proxy_feature_rows

RUN_ONE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
JOB77 = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915"
OUT = ROOT / "DATA" / "derived" / "job1_alpha_research" / "job82r_rapid_denominator_stacking_20260916"


def _load_year(year: int) -> pd.DataFrame:
    archive = RUN_ONE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
    return load_nested_yearly_market_csv(archive, year)


def _events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    if not paths:
        raise FileNotFoundError("frozen corporate-action events unavailable")
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    events = _events()
    annual: list[pd.DataFrame] = []
    prior = _load_year(2017).sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
    for year in range(2018, 2026):
        current = _load_year(year)
        context = pd.concat([prior, current], ignore_index=True)
        features = build_proxy_feature_rows(context, events)
        features["date"] = pd.to_datetime(features["date"], errors="raise")
        feature_year = features.loc[features.date.dt.year.eq(year)].copy()
        ca_context = apply_post_event_quarantine(context, events, sessions=60)
        ca_current = ca_context.loc[pd.to_datetime(ca_context.date).dt.year.eq(year)].copy()
        next_rows = _load_year(year + 1).sort_values(["code", "date"]).groupby("code", sort=False).head(10) if year < 2025 else current.iloc[0:0].copy()
        next_rows["ca_quarantine_clean"] = True
        labels = build_native_labels(pd.concat([ca_current, next_rows], ignore_index=True))
        labels = labels.loc[labels.date.dt.year.eq(year), ["date", "code", "native_label_eligible", "label_hit_30pct_10bd", "first30_session"]]
        annual.append(feature_year.merge(labels, on=["date", "code"], how="inner", validate="one_to_one"))
        prior = current.sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
    features_labels = pd.concat(annual, ignore_index=True)
    d93 = pd.read_csv(JOB77 / "selector_labeled_streams.csv.gz", dtype={"code": str}, parse_dates=["date"])
    d93 = d93.loc[d93.selector.eq("D93_8_PARENT_UNCAPPED") & d93.ca_admissible.fillna(False).astype(bool), ["date", "code"]].copy()
    universe = build_global_evaluable_universe(features_labels, features_labels, d93)
    universe["year"] = universe.date.dt.year
    universe.to_csv(OUT / "rapid_global_native_evaluable_universe.csv.gz", index=False, compression="gzip")
    yearly = universe.groupby("year", as_index=False).agg(global_rows=("code", "size"), positives=("positive", "sum"), distinct_codes=("code", "nunique"), d93_rows=("d93_member", "sum"), d93_positives=("positive", lambda x: int(x[universe.loc[x.index, "d93_member"]].sum())))
    yearly["global_prevalence"] = yearly.positives / yearly.global_rows
    manifest = pd.DataFrame([{
        "denominator_id": "RAPID20_GLOBAL_NATIVE_EVALUABLE_2018_2025",
        "rows": len(universe), "positives": int(universe.positive.sum()), "negatives": int((~universe.positive).sum()),
        "d93_mapped_rows": int(universe.d93_member.sum()), "d93_unmapped_rows": int(len(d93) - universe.d93_member.sum()),
        "feature_semantics": "JOB77 frozen ret60/ret10/vol20/vol5_20/rs20 readiness before D93 thresholds",
        "ca_semantics": "existing 60-session research-proxy quarantine", "label_semantics": "next open to +30% within 10 code sessions",
        "period": "2018-2025; no 2026", "pit_status": "PIT_PROXY_RESEARCH_ONLY",
    }])
    yearly.to_csv(OUT / "rapid_global_yearly_reconciliation.csv", index=False)
    manifest.to_csv(OUT / "rapid_global_denominator_manifest.csv", index=False)
    print(manifest.to_string(index=False))
    print(yearly.to_string(index=False))


if __name__ == "__main__":
    main()
