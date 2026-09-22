"""Materialize a PIT-proxy, issuer-level MOPS revenue availability inventory.

This is Job3 research evidence, not a model feature or a DATA trust-state
promotion.  It preserves the established M+1/10-after-close availability
convention and reports only whether each frozen identity could have observed
an issuer-level revenue record at its decision date.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.materialize_job2a5_monthly_revenue import materialize_monthly_revenue


AVAILABILITY_RULE = "M_PLUS_1_DAY_10_AFTER_CLOSE_THEN_NEXT_TW_OPEN"


def next_observable_session(after_close: pd.Timestamp, sessions: pd.DatetimeIndex) -> pd.Timestamp:
    """Return the first session strictly after an after-close publication."""
    index = sessions.searchsorted(after_close, side="right")
    if index >= len(sessions):
        return pd.NaT
    return sessions[index]


def _publication_date(revenue_month: pd.Series) -> pd.Series:
    period = pd.PeriodIndex(revenue_month, freq="M")
    return (period + 1).to_timestamp() + pd.Timedelta(days=9)


def build_panel(rows: list[dict[str, object]], sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """Build issuer records with exactly the established delayed availability."""
    panel = pd.DataFrame(rows)
    required = {"revenue_month", "company_code", "market", "company_class", "revenue_yoy_pct"}
    missing = required.difference(panel.columns)
    if missing:
        raise ValueError(f"issuer rows missing columns: {sorted(missing)}")
    panel["company_code"] = panel.company_code.astype(str).str.zfill(4)
    keys = ["market", "company_class", "company_code"]
    if panel.duplicated(["revenue_month", *keys]).any():
        raise ValueError("duplicate issuer identity in revenue archive")
    panel["revenue_yoy_pct"] = pd.to_numeric(panel.revenue_yoy_pct, errors="raise")
    panel = panel.sort_values([*keys, "revenue_month"]).reset_index(drop=True)
    panel["prior_revenue_yoy_pct"] = panel.groupby(keys, sort=False).revenue_yoy_pct.shift(1)
    panel["positive_yoy"] = panel.revenue_yoy_pct.gt(0)
    panel["accelerating_yoy"] = panel.revenue_yoy_pct.gt(panel.prior_revenue_yoy_pct)
    publication = _publication_date(panel.revenue_month)
    panel["published_after_close"] = publication
    panel["available_at"] = [next_observable_session(value, sessions) for value in publication]
    panel["availability_rule"] = AVAILABILITY_RULE
    panel["pit_status"] = "PIT_PROXY_RESEARCH_ONLY"
    return panel.loc[panel.available_at.notna()].sort_values(
        ["available_at", "company_code", "market", "company_class"]
    ).reset_index(drop=True)


def attach_latest_revenue(trades: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    """Attach the latest strictly decision-time available issuer record by code."""
    target = trades.copy()
    target["code"] = target.code.astype(str).str.zfill(4)
    target["signal_date"] = pd.to_datetime(target.signal_date, errors="raise")
    right = panel.copy()
    right["company_code"] = right.company_code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    right["available_at"] = pd.to_datetime(right.available_at, errors="raise")
    right = right.sort_values(["company_code", "available_at"])
    pieces: list[pd.DataFrame] = []
    for code, group in target.groupby("code", sort=False):
        observed = right.loc[right.company_code.eq(code)]
        left = group.sort_values("signal_date")
        if observed.empty:
            left = left.assign(
                revenue_month=pd.NA,
                revenue_yoy_pct=float("nan"),
                prior_revenue_yoy_pct=float("nan"),
                positive_yoy=pd.NA,
                accelerating_yoy=pd.NA,
                revenue_available_at=pd.NaT,
            )
        else:
            observed = observed.rename(columns={"available_at": "revenue_available_at"})
            left = pd.merge_asof(
                left,
                observed[["revenue_available_at", "revenue_month", "revenue_yoy_pct", "prior_revenue_yoy_pct", "positive_yoy", "accelerating_yoy"]],
                left_on="signal_date",
                right_on="revenue_available_at",
                direction="backward",
            )
        pieces.append(left)
    result = pd.concat(pieces, ignore_index=True)
    if (result.revenue_available_at.dropna() > result.signal_date.loc[result.revenue_available_at.notna()]).any():
        raise AssertionError("future revenue record attached to a decision date")
    return result


def _market_sessions(source: Path, start_year: int, end_year: int) -> pd.DatetimeIndex:
    values = []
    for year in range(start_year, end_year + 1):
        archive = source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        annual = load_nested_yearly_market_csv(archive, year)
        values.extend(pd.to_datetime(annual.date, errors="raise").unique())
    return pd.DatetimeIndex(sorted(set(values)))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _market_archive_hashes(source: Path) -> dict[str, str]:
    archives = ("01_Raw_Market_2017_2021.zip", "02_Raw_Market_2022_2025.zip")
    return {name: _sha256(source / name) for name in archives}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Job3 I-layer MOPS revenue availability evidence.")
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--market-source", type=Path, required=True)
    parser.add_argument("--frozen-ledger", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--start-year", type=int, default=2017)
    parser.add_argument("--end-year", type=int, default=2025)
    args = parser.parse_args()

    rows, manifest = materialize_monthly_revenue(args.raw_root, args.start_year, args.end_year)
    sessions = _market_sessions(args.market_source, args.start_year, args.end_year)
    panel = build_panel(rows, sessions)
    frozen = pd.read_csv(args.frozen_ledger, parse_dates=["signal_date"], low_memory=False)
    if frozen.signal_date.max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 frozen ledger detected")
    attached = attach_latest_revenue(frozen, panel)
    attached["has_i_revenue_record"] = attached.revenue_available_at.notna()
    coverage = (
        attached.assign(year=attached.signal_date.dt.year)
        .groupby("year", as_index=False)
        .agg(
            frozen_identity_rows=("code", "size"),
            revenue_record_rows=("has_i_revenue_record", "sum"),
            revenue_record_coverage=("has_i_revenue_record", "mean"),
            positive_yoy_rows=("positive_yoy", lambda values: int(values.fillna(False).sum())),
            accelerating_yoy_rows=("accelerating_yoy", lambda values: int(values.fillna(False).sum())),
        )
    )
    coverage["revenue_record_coverage"] = coverage.revenue_record_coverage.round(10)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(args.output_dir / "i_mops_revenue_issuer_panel_2017_2025.csv.gz", index=False, compression="gzip")
    coverage.to_csv(args.output_dir / "i_mops_revenue_coverage_by_year.csv", index=False)
    pd.DataFrame(manifest).to_csv(args.output_dir / "i_mops_revenue_source_manifest.csv", index=False)
    audit = {
        "basis": "JOB3_RUNTIME_EXPANSION_I_AVAILABILITY_INVENTORY",
        "status": "AVAILABILITY_ONLY_NON_FORMAL_NOT_PIT_CERTIFICATION_NOT_PERFORMANCE",
        "source_family": "MOPS_ARCHIVED_MONTHLY_REVENUE",
        "availability_rule": AVAILABILITY_RULE,
        "source_files": len(manifest),
        "issuer_rows": len(panel),
        "frozen_identity_rows": len(attached),
        "coverage_by_year": coverage.to_dict(orient="records"),
        "uses_2026_outcomes": False,
        "trust_state_changed": False,
        "raw_root": args.raw_root.as_posix(),
        "market_archive_sha256": _market_archive_hashes(args.market_source),
        "frozen_ledger_sha256": _sha256(args.frozen_ledger),
    }
    (args.output_dir / "i_mops_revenue_inventory_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
