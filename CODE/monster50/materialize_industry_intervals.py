"""Materialize the approved Job 1 industry package against protected market presence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.monster50.industry_intervals import _resolve_market_rows, _standardize, materialize_industry_intervals
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE = REPO_ROOT / "DATA" / "derived" / "monster50_job1" / "industry_reconstruction_20260909"
RUN_ONE = REPO_ROOT.parent / "飆股" / "HISTORY" / "legacy_sources"
OUTPUT_DIR = REPO_ROOT / "DATA" / "derived" / "monster50_job1"
TWSE_TERMINATIONS = OUTPUT_DIR / "twse_terminated_listing_lifecycle_2017_2025.csv"


def main() -> dict[str, object]:
    presence = _load_presence()
    lifecycles = _load_market_lifecycles()
    intervals, audit = materialize_industry_intervals(
        pd.read_csv(PACKAGE / "industry_anchor_2025_immutable_compact.csv", dtype=str),
        pd.read_csv(PACKAGE / "industry_code_name_map_2025.csv", dtype=str),
        pd.read_csv(PACKAGE / "industry_change_events_2017_2025_audited_compact.csv", dtype=str),
        pd.read_csv(PACKAGE / "listing_initial_industry_2017_2025_compact.csv", dtype=str),
        presence,
        market_lifecycles=lifecycles,
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    interval_path = OUTPUT_DIR / "industry_intervals_2017_2025.csv"
    audit_path = OUTPUT_DIR / "industry_intervals_2017_2025_audit.json"
    failure_path = OUTPUT_DIR / "industry_intervals_2017_2025_failures.csv"
    intervals.to_csv(interval_path, index=False, encoding="utf-8")
    failures = _coverage_failure_report(presence, lifecycles, intervals)
    failures.to_csv(failure_path, index=False, encoding="utf-8")
    audit.update({
        "source_status": "USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT",
        "raw_presence_status": "PIT_PROXY_RESEARCH_ONLY",
        "presence_row_count": int(len(presence)),
        "interval_sha256": _sha256(interval_path),
        "interval_path": str(interval_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "failure_report_path": str(failure_path.relative_to(REPO_ROOT)).replace("\\", "/"),
        "failure_report_row_count": int(len(failures)),
    })
    audit_path.write_text(json.dumps(audit, ensure_ascii=True, indent=2), encoding="utf-8")
    return audit


def _load_market_lifecycles() -> pd.DataFrame:
    listings = pd.read_csv(PACKAGE / "listing_initial_industry_2017_2025_compact.csv", dtype=str)
    anchors = pd.read_csv(PACKAGE / "industry_anchor_2025_immutable_compact.csv", dtype=str)
    tpex_terms = pd.read_csv(PACKAGE / "tpex_termination_2017_2025_compact.csv", dtype=str)
    twse_terms = pd.read_csv(TWSE_TERMINATIONS, dtype=str)
    terms = pd.concat([
        _normalize_tpex_terminations(tpex_terms),
        twse_terms[["market", "code", "termination_date"]],
    ], ignore_index=True)
    terms["termination_date"] = pd.to_datetime(terms["termination_date"], errors="raise")
    listing_rows = listings[["market", "code", "listing_date"]].copy()
    listing_rows["listing_date"] = pd.to_datetime(listing_rows["listing_date"], errors="raise")
    rows = []
    entities = set(zip(anchors.market, anchors.code)) | set(zip(listing_rows.market, listing_rows.code)) | set(zip(terms.market, terms.code))
    for market, code in sorted(entities):
        starts = listing_rows[(listing_rows.market == market) & (listing_rows.code == code)].listing_date
        start = starts.min() if not starts.empty else pd.Timestamp("2017-01-01")
        end_dates = terms[(terms.market == market) & (terms.code == code)].termination_date
        end = end_dates.min() - pd.Timedelta(days=1) if not end_dates.empty else pd.Timestamp("2025-12-31")
        if start <= pd.Timestamp("2025-12-31") and end >= pd.Timestamp("2017-01-01"):
            rows.append({"market": market, "code": code, "valid_from": max(start, pd.Timestamp("2017-01-01")), "valid_to": min(end, pd.Timestamp("2025-12-31"))})
    return pd.DataFrame(rows)


def _normalize_tpex_terminations(rows: pd.DataFrame) -> pd.DataFrame:
    result = rows[["market", "code", "termination_date"]].copy()
    parts = result["termination_date"].str.split("-", expand=True).astype(int)
    result["termination_date"] = pd.to_datetime({"year": parts[0] + 1911, "month": parts[1], "day": parts[2]}, errors="raise")
    return result


def _coverage_failure_report(presence: pd.DataFrame, lifecycles: pd.DataFrame, intervals: pd.DataFrame) -> pd.DataFrame:
    resolved = _resolve_market_rows(_standardize(presence, {"date", "code"}), lifecycles)
    resolved["failure_class"] = ""
    resolved.loc[resolved.market.isna(), "failure_class"] = "UNRESOLVED_MARKET_LIFECYCLE"
    mapped = resolved[resolved.market.notna()].copy()
    if not mapped.empty:
        bounds = intervals.copy()
        bounds[["valid_from", "valid_to"]] = bounds[["valid_from", "valid_to"]].apply(pd.to_datetime, errors="raise")
        joined = pd.merge_asof(mapped.sort_values(["date", "code"]), bounds.sort_values(["valid_from", "code", "market"]), left_on="date", right_on="valid_from", by=["code", "market"], direction="backward")
        missing = joined.valid_to.isna() | joined.valid_to.lt(joined.date)
        missing_ids = joined.loc[missing, "_presence_row_id"]
        resolved.loc[resolved._presence_row_id.isin(missing_ids), "failure_class"] = "MISSING_DATED_INDUSTRY_CHAIN"
    failed = resolved[resolved.failure_class.ne("")].copy()
    failed["expected_market"] = failed.market.fillna("UNKNOWN")
    grouped = failed.groupby(["code", "expected_market", "failure_class"], dropna=False).agg(date_range_start=("date", "min"), date_range_end=("date", "max")).reset_index()
    grouped["missing_source_or_logic"] = grouped.failure_class.map({
        "UNRESOLVED_MARKET_LIFECYCLE": "missing official listing, termination, or transfer lifecycle evidence",
        "MISSING_DATED_INDUSTRY_CHAIN": "missing authorized 2017 seed or dated industry chain for resolved lifecycle",
    })
    grouped["evidence_checked"] = "approved package, TPEx termination ledger, TWSE official terminated-listing ledger"
    grouped["next_fix"] = grouped.failure_class.map({
        "UNRESOLVED_MARKET_LIFECYCLE": "materialize official market lifecycle evidence",
        "MISSING_DATED_INDUSTRY_CHAIN": "supply official dated industry seed or event chain",
    })
    return grouped[["code", "date_range_start", "date_range_end", "expected_market", "failure_class", "missing_source_or_logic", "evidence_checked", "next_fix"]]


def _load_presence() -> pd.DataFrame:
    archives = {
        range(2017, 2022): RUN_ONE / "01_Raw_Market_2017_2021.zip",
        range(2022, 2026): RUN_ONE / "02_Raw_Market_2022_2025.zip",
    }
    frames = []
    for years, archive in archives.items():
        for year in years:
            rows = load_nested_yearly_market_csv(archive, year)
            rows = rows[rows["code"].str.fullmatch(r"\d{4}") & ~rows["code"].str.startswith("00")]
            frames.append(rows[["date", "code"]])
    return pd.concat(frames, ignore_index=True)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=True, indent=2))
