"""Materialize the frozen Monster50 D31/D36 research-only protocol evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.d31_d36_research_protocol import (
    RESEARCH_OUTPUT_LABEL,
    apply_ca_censoring_to_frozen_paths,
    generate_research_candidates,
    protocol_identity,
)
from CODE.monster50.research_label import build_mother_labels
from CODE.monster50.research_proxy_replay import build_research_proxy_snapshot
from CODE.monster50.run_research_proxy import _load_events, _load_market


OUTPUT_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "d31_d36_research_protocol_20260914"
MISSING_EVENT_PATH = (
    ROOT / "DATA" / "derived" / "monster50_job1" / "ca_accounting_closure_20260910"
    / "event_terms_affected_paths_2017_2025.csv"
)


def main() -> None:
    market = _load_market()
    all_events = _load_events()
    quarantined_market = apply_post_event_quarantine(market, all_events, sessions=60)
    intervals = pd.read_csv(
        ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv",
        dtype={"code": str},
    )
    snapshot = build_research_proxy_snapshot(quarantined_market, intervals)
    identity = protocol_identity({})
    candidates = generate_research_candidates(snapshot, {})
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    candidate_path = OUTPUT_DIR / "candidates_2017_2025.csv"
    candidates.to_csv(candidate_path, index=False)

    labels = build_mother_labels(market)
    paths = _label_paths(market, candidates)
    eligible_candidates = candidates.merge(
        paths[["signal_date", "code"]],
        left_on=["date", "code"],
        right_on=["signal_date", "code"],
        how="inner",
        validate="one_to_one",
    ).drop(columns=["signal_date"])
    missing_events = pd.read_csv(MISSING_EVENT_PATH, dtype={"code": str})
    if len(missing_events) != 111 or not missing_events["event_accounting_status"].eq("CA_SOURCE_MISSING_FAIL_CLOSED").all():
        raise ValueError("the expected 111 source-missing CA residual events are not intact")
    censor = apply_ca_censoring_to_frozen_paths(eligible_candidates, paths, missing_events)
    admissible = censor["admissible"].merge(
        labels,
        left_on=["date", "code"],
        right_on=["date", "code"],
        how="inner",
        validate="one_to_one",
    )

    censored_path = OUTPUT_DIR / "censored_candidate_label_paths_2017_2025.csv"
    censor["excluded"].to_csv(censored_path, index=False)
    diagnostics = {
        "task_id": "JOB67R-MONSTER50-D31-D36-OUTCOME-INDEPENDENT-PROTOCOL-20260914",
        "status": "RESEARCH_ONLY_DIAGNOSTIC",
        "research_output_label": RESEARCH_OUTPUT_LABEL,
        "protocol": identity,
        "period": "2017-01-01..2025-12-31",
        "candidate_count": int(len(candidates)),
        "label_window_eligible_candidate_count": int(len(eligible_candidates)),
        "incomplete_label_window_candidate_count": int(len(candidates) - len(eligible_candidates)),
        "ca_source_missing_event_count": int(len(missing_events)),
        "source_provenance": {
            "market_proxy_id": "M50-LEGACY-OHLCV-2017-2025",
            "market_proxy_pit_status": "PIT_PROXY_RESEARCH_ONLY",
            "ca_source_missing_event_path": str(MISSING_EVENT_PATH.relative_to(ROOT)).replace("\\", "/"),
            "ca_source_missing_event_sha256": _sha256(MISSING_EVENT_PATH),
        },
        "artifacts": {
            "candidate_stream": {
                "path": str(candidate_path.relative_to(ROOT)).replace("\\", "/"),
                "sha256": _sha256(candidate_path),
                "row_count": int(len(candidates)),
            },
            "censored_candidate_label_paths": {
                "path": str(censored_path.relative_to(ROOT)).replace("\\", "/"),
                "sha256": _sha256(censored_path),
                "row_count": int(censor["excluded_count"]),
            },
        },
        "ca_censored_candidate_label_path_count": int(censor["excluded_count"]),
        "ca_admissible_candidate_label_path_count": int(censor["admissible_count"]),
        "admissible_label_hit_rate": float(admissible["label_hit_50pct"].mean()) if len(admissible) else None,
        "yearly_candidate_density": {
            str(year): int(count)
            for year, count in candidates.assign(year=pd.to_datetime(candidates["date"]).dt.year).groupby("year").size().items()
        },
        "yearly_admissible_label_density": {
            str(year): int(count)
            for year, count in admissible.assign(year=pd.to_datetime(admissible["date"]).dt.year).groupby("year").size().items()
        },
        "caveat": "One-shot descriptive post-freeze diagnostic only; it cannot alter this protocol or make a formal source/PIT, full-universe, unbiased, CA-safe, production, freeze, or release claim.",
    }
    (OUTPUT_DIR / "protocol_manifest.json").write_text(json.dumps(identity, ensure_ascii=True, indent=2), encoding="utf-8")
    (OUTPUT_DIR / "diagnostics.json").write_text(json.dumps(diagnostics, ensure_ascii=True, indent=2), encoding="utf-8")
    print(json.dumps(diagnostics, ensure_ascii=True, indent=2))


def _label_paths(market: pd.DataFrame, candidates: pd.DataFrame) -> pd.DataFrame:
    """Return only complete 20-session label windows after the frozen stream exists."""
    rows = market.loc[:, ["date", "code"]].copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    candidate_rows = candidates.loc[:, ["date", "code"]].copy()
    candidate_rows["date"] = pd.to_datetime(candidate_rows["date"], errors="raise")
    candidate_rows["code"] = candidate_rows["code"].astype(str).str.zfill(4)
    records = []
    for code, block in rows.sort_values(["code", "date"]).groupby("code", sort=False):
        dates = block["date"].reset_index(drop=True)
        positions = {date: position for position, date in enumerate(dates)}
        for candidate in candidate_rows.loc[candidate_rows["code"].eq(code)].itertuples(index=False):
            position = positions.get(pd.Timestamp(candidate.date))
            if position is None or position + 20 >= len(dates):
                continue
            records.append(
                {
                    "signal_date": pd.Timestamp(candidate.date),
                    "code": code,
                    "entry_date": dates.iloc[position + 1],
                    "horizon_end": dates.iloc[position + 20],
                }
            )
    return pd.DataFrame(records, columns=["signal_date", "code", "entry_date", "horizon_end"])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    main()
