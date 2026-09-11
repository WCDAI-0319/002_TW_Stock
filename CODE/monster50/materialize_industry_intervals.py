"""Materialize the approved Job 1 industry package against protected market presence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.monster50.industry_intervals import _coverage_gaps, _invalid_lifecycle_codes, _resolve_market_rows, _standardize, materialize_industry_intervals
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE = REPO_ROOT / "DATA" / "derived" / "monster50_job1" / "industry_reconstruction_20260909"
RUN_ONE = REPO_ROOT.parent / "飆股" / "HISTORY" / "legacy_sources"
OUTPUT_DIR = REPO_ROOT / "DATA" / "derived" / "monster50_job1"
TWSE_TERMINATIONS = OUTPUT_DIR / "twse_terminated_listing_lifecycle_2017_2025.csv"
RESIDUAL_CHAIN = OUTPUT_DIR / "industry_residual_v2_2017_2025.csv"
DOWNLOAD_DIR = REPO_ROOT / "DATA" / "Download"
RESIDUAL_PARTS = [DOWNLOAD_DIR / f"job1_residual_v2_part{index:02d}.csv" for index in range(1, 9)]
RESIDUAL_COLUMNS = ["code", "market", "valid_from", "valid_to", "industry_code", "industry_name", "chain_role", "market_event_type", "source_path", "source_url", "evidence_grade", "notes"]
SOURCE_REFS = {
    "JOB1_EVENTS_AUDITED": str(PACKAGE / "industry_change_events_2017_2025_audited_compact.csv"),
    "JOB1_LISTING_INITIAL": str(PACKAGE / "listing_initial_industry_2017_2025_compact.csv"),
    "TWSE_OFFICIAL_DELIST": str(TWSE_TERMINATIONS),
    "TWSE_OFFICIAL_LISTING": "TWSE_OFFICIAL_LISTING_PROVENANCE_IN_RESIDUAL_CHAIN",
    "TPEX_OFFICIAL_LIFECYCLE": "TPEX_OFFICIAL_LIFECYCLE_PROVENANCE_IN_RESIDUAL_CHAIN",
}


def main() -> dict[str, object]:
    presence = _load_presence()
    lifecycles = _load_market_lifecycles()
    residual = _load_residual_chain()
    lifecycles = _merge_residual_lifecycles(lifecycles, residual)
    intervals, audit = materialize_industry_intervals(
        pd.read_csv(PACKAGE / "industry_anchor_2025_immutable_compact.csv", dtype=str),
        pd.read_csv(PACKAGE / "industry_code_name_map_2025.csv", dtype=str),
        pd.read_csv(PACKAGE / "industry_change_events_2017_2025_audited_compact.csv", dtype=str),
        pd.read_csv(PACKAGE / "listing_initial_industry_2017_2025_compact.csv", dtype=str),
        presence,
        market_lifecycles=lifecycles,
    )
    intervals = _merge_residual_intervals(intervals, residual)
    missing_codes, missing_rows, unresolved_market_rows = _coverage_gaps(_standardize(presence, {"date", "code"}), lifecycles, intervals, set())
    audit.update({
        "missing_historical_tradable_security_date_industry": missing_rows,
        "unmapped_codes": sorted(missing_codes),
        "unresolved_market_rows": unresolved_market_rows,
        "interval_count": len(intervals),
        "lifecycle_conflict_codes": sorted(_invalid_lifecycle_codes(lifecycles)),
        "event_chain_conflict_codes": [],
    })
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


def canonicalize_residual_ingress() -> pd.DataFrame:
    """Validate the eight approved ingress files and materialize their canonical chain."""
    frames = []
    for path in RESIDUAL_PARTS:
        rows = pd.read_csv(path, dtype=str)
        if list(rows.columns) != RESIDUAL_COLUMNS:
            raise ValueError(f"residual ingress header mismatch: {path.name}")
        frames.append(rows)
    residual = pd.concat(frames, ignore_index=True)
    residual = _standardize(residual, {"market", "code", "industry_code", "valid_from", "valid_to", "evidence_grade"})
    if len(residual) != 154 or residual.code.nunique() != 124:
        raise ValueError("residual ingress must contain exactly 124 codes and 154 intervals")
    _assert_non_overlapping(residual, "residual ingress")
    residual["source_path"] = residual.source_path.map(lambda value: SOURCE_REFS.get(value, value))
    residual["source_url"] = residual.source_url.map(lambda value: SOURCE_REFS.get(value, value))
    residual["valid_from"] = residual.valid_from.dt.strftime("%Y-%m-%d")
    residual["valid_to"] = residual.valid_to.dt.strftime("%Y-%m-%d")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    residual.to_csv(RESIDUAL_CHAIN, index=False, encoding="utf-8")
    return residual


def _load_residual_chain() -> pd.DataFrame:
    if not RESIDUAL_CHAIN.is_file():
        raise FileNotFoundError(f"canonical residual chain missing: {RESIDUAL_CHAIN}")
    rows = pd.read_csv(RESIDUAL_CHAIN, dtype=str)
    return _standardize(rows, {"market", "code", "industry_code", "valid_from", "valid_to", "evidence_grade"})


def _merge_residual_lifecycles(base: pd.DataFrame, residual: pd.DataFrame) -> pd.DataFrame:
    # The residual chain is the corrected lifecycle authority for every listed code.
    # Removing all legacy markets prevents a stale transfer from overlapping it.
    residual_codes = set(residual.code)
    kept = base[~base.code.isin(residual_codes)]
    added = residual.groupby(["market", "code"], as_index=False).agg(valid_from=("valid_from", "min"), valid_to=("valid_to", "max"))
    merged = pd.concat([kept, added], ignore_index=True)
    _assert_non_overlapping(merged, "merged market lifecycle")
    return merged


def _merge_residual_intervals(base: pd.DataFrame, residual: pd.DataFrame) -> pd.DataFrame:
    keys = set(zip(residual.market, residual.code))
    kept = base[~base.apply(lambda row: (row.market, row.code) in keys, axis=1)]
    added = residual[["market", "code", "industry_code", "industry_name", "valid_from", "valid_to", "evidence_grade"]].rename(columns={"evidence_grade": "provenance"})
    added["valid_from"] = pd.to_datetime(added.valid_from, errors="raise").dt.strftime("%Y-%m-%d")
    added["valid_to"] = pd.to_datetime(added.valid_to, errors="raise").dt.strftime("%Y-%m-%d")
    merged = pd.concat([kept, added], ignore_index=True).sort_values(["code", "market", "valid_from", "valid_to"]).reset_index(drop=True)
    _assert_non_overlapping(merged, "merged industry intervals")
    return merged


def _assert_non_overlapping(rows: pd.DataFrame, label: str) -> None:
    normalized = rows.copy()
    normalized["valid_from"] = pd.to_datetime(normalized["valid_from"], errors="raise")
    normalized["valid_to"] = pd.to_datetime(normalized["valid_to"], errors="raise")
    if normalized.valid_from.gt(normalized.valid_to).any():
        raise ValueError(f"{label} has invalid date range")
    for (code, market), group in normalized.sort_values(["code", "market", "valid_from", "valid_to"]).groupby(["code", "market"]):
        previous = None
        for row in group.itertuples(index=False):
            if previous is not None and row.valid_from <= previous:
                raise ValueError(f"{label} overlap for {code}/{market}")
            previous = max(previous, row.valid_to) if previous is not None else row.valid_to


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
