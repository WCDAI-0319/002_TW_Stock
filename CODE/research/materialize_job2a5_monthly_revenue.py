"""Parse official MOPS archived monthly-revenue tables for JOB2A5 evidence."""

from __future__ import annotations

import argparse
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
import re

import pandas as pd


def _column_name(column: object) -> str:
    if isinstance(column, tuple):
        return " ".join(str(item) for item in column if str(item) != "nan")
    return str(column)


def _find_column(frame: pd.DataFrame, token: str) -> object:
    matches = [column for column in frame.columns if token in _column_name(column)]
    if len(matches) != 1:
        raise ValueError(f"expected one {token!r} column, found {len(matches)}")
    return matches[0]


def _roc_month(value: object) -> str:
    digits = "".join(character for character in str(value) if character.isdigit())
    if len(digits) != 5:
        raise ValueError(f"invalid ROC revenue month: {value!r}")
    return f"{int(digits[:3]) + 1911:04d}-{int(digits[3:]):02d}"


def parse_monthly_revenue_html(
    payload: bytes, market: str, company_class: str, revenue_month: str | None = None
) -> list[dict[str, object]]:
    """Return canonical rows from one official MOPS archive response.

    This parser does not infer a filing timestamp: the subsequent materializer
    must bind each monthly row to the frozen M+1/10 availability rule.
    """

    # MOPS labels its archive as Big5, while some historical issuer names use
    # CP950 extensions.  CP950 preserves those official bytes without a lossy
    # replacement fallback.
    tables = pd.read_html(StringIO(payload.decode("cp950", errors="strict")))
    candidates = [
        table
        for table in tables
        if any("公司代號" in _column_name(column) for column in table.columns)
        and any("資料年月" in _column_name(column) for column in table.columns)
    ]
    if candidates:
        tables_to_read = candidates
    else:
        # The official 2017 archive is organized as one 11-column table per
        # industry and its headers are legacy-encoded despite the documented
        # Big5 declaration.  Its source URL carries the reporting month.
        if revenue_month is None:
            raise ValueError("legacy MOPS archive requires the URL-derived revenue month")
        tables_to_read = [table for table in tables if table.shape[1] == 11]
    if not tables_to_read:
        raise ValueError("official monthly-revenue archive contained no data tables")
    table = pd.concat(tables_to_read, ignore_index=True)
    if revenue_month is not None and not candidates:
        rows = []
        for _, row in table.iterrows():
            company_code = str(row.iloc[0]).strip()
            if not company_code.isdigit():
                continue
            rows.append({"revenue_month": revenue_month, "company_code": company_code, "company_name": str(row.iloc[1]).strip(), "revenue_yoy_pct": float(str(row.iloc[6]).replace(",", "").strip()), "market": market, "company_class": company_class})
        if not rows:
            raise ValueError("official monthly-revenue archive contained no company rows")
        return rows
    month = _find_column(table, "資料年月")
    code = _find_column(table, "公司代號")
    name = _find_column(table, "公司名稱")
    yoy = _find_column(table, "去年同月增減")
    rows: list[dict[str, object]] = []
    for _, row in table.iterrows():
        company_code = str(row[code]).strip()
        if not company_code.isdigit():
            continue
        rows.append(
            {
                "revenue_month": _roc_month(row[month]),
                "company_code": company_code,
                "company_name": str(row[name]).strip(),
                "revenue_yoy_pct": float(str(row[yoy]).replace(",", "").strip()),
                "market": market,
                "company_class": company_class,
            }
        )
    if not rows:
        raise ValueError("official monthly-revenue table contained no company rows")
    return rows


_SOURCE_FILE = re.compile(r"^(?P<roc_year>\d{3})_(?P<month>\d{1,2})_(?P<market>sii|otc)_(?P<company_class>[01])\.html$")


def _raw_year_directory(raw_root: Path, calendar_year: int) -> Path:
    """Resolve 2017's pre-existing directory without silently omitting it."""

    roc_year = calendar_year - 1911
    conventional = raw_root / str(roc_year)
    if conventional.exists():
        return conventional
    if calendar_year == 2017:
        legacy = raw_root / "2017"
        if legacy.exists():
            return legacy
    raise FileNotFoundError(f"no raw MOPS archive directory for {calendar_year}")


def materialize_monthly_revenue(
    raw_root: Path, start_year: int, end_year: int
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Parse a complete monthly archive interval or fail closed.

    Four files (sii/otc × class 0/1) are required for every calendar month.
    The function returns raw issuer rows and one reproducibility manifest row per
    official response; it intentionally makes no DATA trust-state promotion.
    """

    if start_year > end_year:
        raise ValueError("start_year must not exceed end_year")
    all_rows: list[dict[str, object]] = []
    manifest: list[dict[str, object]] = []
    expected_lanes = {(market, company_class) for market in ("sii", "otc") for company_class in ("0", "1")}
    for calendar_year in range(start_year, end_year + 1):
        directory = _raw_year_directory(raw_root, calendar_year)
        by_month: dict[int, list[tuple[Path, re.Match[str]]]] = {month: [] for month in range(1, 13)}
        for source in directory.glob("*.html"):
            match = _SOURCE_FILE.match(source.name)
            if match and int(match["roc_year"]) == calendar_year - 1911:
                by_month[int(match["month"])].append((source, match))
        for month, sources in by_month.items():
            lanes = {(match["market"], match["company_class"]) for _, match in sources}
            if lanes != expected_lanes or len(sources) != 4:
                raise ValueError(f"incomplete official MOPS archive for {calendar_year}-{month:02d}: {sorted(lanes)}")
            for source, match in sorted(sources, key=lambda item: item[0].name):
                payload = source.read_bytes()
                revenue_month = f"{calendar_year:04d}-{month:02d}"
                parsed = parse_monthly_revenue_html(
                    payload, match["market"], match["company_class"], revenue_month
                )
                all_rows.extend(parsed)
                manifest.append(
                    {
                        "revenue_month": revenue_month,
                        "market": match["market"],
                        "company_class": match["company_class"],
                        "relative_raw_path": source.as_posix(),
                        "sha256": hashlib.sha256(payload).hexdigest(),
                        "row_count": len(parsed),
                    }
                )
    if not all_rows:
        raise ValueError("official MOPS archive contained no issuer rows")
    return all_rows, manifest


def _aggregate(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    frame = pd.DataFrame(rows)
    identity = ["market", "company_class", "company_code"]
    if frame.duplicated(["revenue_month", *identity]).any():
        raise ValueError("duplicate issuer identity within an official MOPS monthly archive")
    frame["revenue_yoy_pct"] = pd.to_numeric(frame["revenue_yoy_pct"], errors="raise")
    frame = frame.sort_values([*identity, "revenue_month"])
    frame["prior_yoy_pct"] = frame.groupby(identity, sort=False)["revenue_yoy_pct"].shift(1)
    frame["positive_yoy"] = frame["revenue_yoy_pct"] > 0
    frame["accelerating_yoy"] = frame["revenue_yoy_pct"] > frame["prior_yoy_pct"]
    summaries: list[dict[str, object]] = []
    for revenue_month, month_rows in frame.groupby("revenue_month", sort=True):
        summaries.append(
            {
                "revenue_month": revenue_month,
                "company_rows": int(len(month_rows)),
                "positive_yoy_share": round(float(month_rows["positive_yoy"].mean()), 10),
                "accelerating_yoy_share": round(float(month_rows["accelerating_yoy"].mean()), 10),
                "source_files": 4,
                "availability_rule": "M+1/10_AFTER_CLOSE_THEN_NEXT_TW_OPEN",
                "coverage_weight": 2.5,
            }
        )
    return summaries


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"cannot write an empty evidence file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Materialize JOB2A5 P5.1 official MOPS monthly-revenue evidence.")
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--start-year", type=int, default=2017)
    parser.add_argument("--end-year", type=int, default=2025)
    arguments = parser.parse_args()

    rows, manifest = materialize_monthly_revenue(arguments.raw_root, arguments.start_year, arguments.end_year)
    summary = _aggregate(rows)
    expected_months = (arguments.end_year - arguments.start_year + 1) * 12
    if len(summary) != expected_months or len(manifest) != expected_months * 4:
        raise ValueError("incomplete materialized P5.1 evidence interval")
    _write_csv(arguments.output_dir / "p5_1_monthly_revenue_breadth_2017_2025.csv", summary)
    _write_csv(arguments.output_dir / "p5_1_source_file_manifest.csv", manifest)
    audit = {
        "label": "AVAILABILITY_ONLY_NON_FORMAL_NOT_PIT_CERTIFICATION_NOT_PERFORMANCE",
        "source_family": "MOPS_ARCHIVED_MONTHLY_REVENUE",
        "calendar_interval": f"{arguments.start_year}-01 through {arguments.end_year}-12",
        "source_files": len(manifest),
        "monthly_rows": len(summary),
        "issuer_rows": len(rows),
        "availability_rule": "M+1/10_AFTER_CLOSE_THEN_NEXT_TW_OPEN",
        "trust_state_changed": False,
    }
    (arguments.output_dir / "p5_1_materialization_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
