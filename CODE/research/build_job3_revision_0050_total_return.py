"""Reconstruct a source-backed 0050 total-return benchmark for Job3 revision.

The series uses official TWSE monthly daily closes, official ETF distribution
records (reinvested at the ex-date close), official TWT49U cross-checks, and
the official 2025 1:4 split announcement.  It is an evaluation benchmark,
not a claim that the frozen strategy itself is PIT-certified.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
YEARS = list(range(2017, 2026))
STOCK_DAY_URL = "https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&date={year}{month:02d}01&stockNo=0050"
DIVIDEND_URL = "https://www.twse.com.tw/en/ETFortune-institute/dividendList?endDate={year}&startDate={year}&stkNo=0050"
EX_RIGHT_URL = "https://www.twse.com.tw/rwd/en/exRight/TWT49U?response=json&startDate={year}0101&endDate={year}1231"
SPLIT_2025_URL = "https://www.twse.com.tw/zh/ETFortune/announcement?company=A00005&date=20250617&fund=0050&seq=1&type=other"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fetch(url: str, target: Path, *, refresh: bool) -> bytes:
    if target.exists() and not refresh:
        return target.read_bytes()
    # TWSE's CDN returns a 308 loop to urllib in this Windows runtime while
    # curl's standards-compliant redirect handling reaches the same official
    # endpoint.  Keep source bytes and URL unchanged; only the HTTP transport
    # differs.
    completed = subprocess.run(
        [
            "curl.exe", "--fail", "--silent", "--show-error", "--location", "--max-redirs", "5",
            "--connect-timeout", "20",
            "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
            url,
        ],
        check=False,
        capture_output=True,
        timeout=60,
    )
    if completed.returncode:
        raise RuntimeError(f"official route fetch failed ({completed.returncode}): {completed.stderr.decode('utf-8', errors='replace').strip()}")
    payload = completed.stdout
    if not payload:
        raise ValueError(f"official route returned empty body: {url}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    return payload


def _roc_date(value: str) -> pd.Timestamp:
    year, month, day = (int(part) for part in value.split("/"))
    return pd.Timestamp(year=year + 1911, month=month, day=day)


def _float(value: object) -> float:
    return float(str(value).replace(",", "").strip())


def _parse_stock_day(payload: bytes) -> pd.DataFrame:
    document = json.loads(payload.decode("utf-8"))
    if document.get("stat") != "OK":
        raise ValueError(f"STOCK_DAY returned non-OK status: {document.get('stat')}")
    fields = document.get("fields", [])
    try:
        date_index = fields.index("日期")
        close_index = fields.index("收盤價")
    except ValueError as error:
        raise ValueError(f"STOCK_DAY schema lacks date/close fields: {fields}") from error
    rows = [{"date": _roc_date(row[date_index]), "close": _float(row[close_index])} for row in document.get("data", [])]
    return pd.DataFrame(rows)


def _strip_cell(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", value)).strip()


def _parse_dividend_list(payload: bytes, year: int) -> pd.DataFrame:
    source = payload.decode("utf-8")
    rows = []
    for match in re.finditer(r"<tr onclick=\"document\.location = '/en/ETFortune-institute/etfInfo/0050';\">([\s\S]*?)</tr>", source):
        values = [_strip_cell(cell) for cell in re.findall(r"<td[^>]*>([\s\S]*?)</td>", match.group(1))]
        if len(values) != 6 or values[0] != "0050":
            raise ValueError(f"unexpected official dividend row schema for {year}: {values}")
        rows.append({"ex_date": pd.Timestamp(values[2]), "payment_date": pd.Timestamp(values[3]), "cash_dividend": _float(values[4])})
    if not rows:
        raise ValueError(f"official dividend list has no 0050 rows for {year}")
    return pd.DataFrame(rows).sort_values("ex_date", kind="mergesort")


def _parse_ex_right(payload: bytes) -> pd.DataFrame:
    document = json.loads(payload.decode("utf-8"))
    if document.get("stat") != "OK":
        raise ValueError(f"TWT49U returned non-OK status: {document.get('stat')}")
    fields = document.get("fields", [])
    required = ["Date", "Security Code", "Closing Price before Ex-right/Ex-dividend", "Ex-right/Ex-dividend Reference Price"]
    missing = [field for field in required if field not in fields]
    if missing:
        raise ValueError(f"TWT49U schema lacks fields: {missing}")
    positions = [fields.index(field) for field in required]
    rows = []
    for row in document.get("data", []):
        if row[positions[1]] != "0050":
            continue
        rows.append(
            {
                "ex_date": pd.Timestamp(row[positions[0]].replace("/", "-")),
                "pre_event_close": _float(row[positions[2]]),
                "reference_price": _float(row[positions[3]]),
            }
        )
    if not rows:
        raise ValueError("TWT49U has no 0050 event rows")
    return pd.DataFrame(rows).sort_values("ex_date", kind="mergesort")


def _validate_distributions(dividends: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    checked = dividends.merge(events, on="ex_date", how="outer", validate="one_to_one", indicator=True)
    if not checked["_merge"].eq("both").all():
        raise ValueError(f"official ETF dividend and TWT49U event dates disagree: {checked.to_dict('records')}")
    checked["reference_cash_value"] = checked["pre_event_close"] - checked["reference_price"]
    checked["reference_value_delta"] = checked["cash_dividend"] - checked["reference_cash_value"]
    if not checked["reference_value_delta"].abs().le(0.011).all():
        raise ValueError(f"official ETF dividend and TWT49U reference values disagree: {checked.to_dict('records')}")
    return checked.drop(columns=["_merge"])


def build_total_return_series(prices: pd.DataFrame, distributions: pd.DataFrame, splits: pd.DataFrame) -> pd.DataFrame:
    """Apply cash-distribution reinvestment and split unit continuity to closes."""
    required_price = {"date", "close"}
    required_distribution = {"ex_date", "cash_dividend"}
    required_split = {"effective_date", "split_ratio"}
    if missing := required_price.difference(prices.columns):
        raise ValueError(f"price input missing columns: {sorted(missing)}")
    if missing := required_distribution.difference(distributions.columns):
        raise ValueError(f"distribution input missing columns: {sorted(missing)}")
    if missing := required_split.difference(splits.columns):
        raise ValueError(f"split input missing columns: {sorted(missing)}")
    frame = prices[["date", "close"]].copy().sort_values("date", kind="mergesort")
    frame["date"] = pd.to_datetime(frame["date"])
    if frame.date.duplicated().any() or frame.close.le(0).any():
        raise ValueError("price dates must be unique and closes positive")
    distribution = distributions[["ex_date", "cash_dividend"]].copy()
    distribution["ex_date"] = pd.to_datetime(distribution["ex_date"])
    split = splits[["effective_date", "split_ratio"]].copy()
    split["effective_date"] = pd.to_datetime(split["effective_date"])
    frame = frame.merge(distribution, left_on="date", right_on="ex_date", how="left").drop(columns="ex_date")
    frame = frame.merge(split, left_on="date", right_on="effective_date", how="left").drop(columns="effective_date")
    frame["cash_dividend"] = frame["cash_dividend"].fillna(0.0)
    frame["split_ratio"] = frame["split_ratio"].fillna(1.0)
    if frame.split_ratio.le(0).any():
        raise ValueError("split ratios must be positive")
    prior_close = frame.close.shift(1)
    frame["daily_total_return_factor"] = ((frame.close + frame.cash_dividend) * frame.split_ratio / prior_close).fillna(1.0)
    frame["total_return_index"] = frame.daily_total_return_factor.cumprod()
    return frame


def yearly_reset_table(series: pd.DataFrame) -> pd.DataFrame:
    records = []
    for year, group in series.assign(year=lambda x: x.date.dt.year).groupby("year", sort=True):
        start = float(group.iloc[0].total_return_index)
        normalized = group.total_return_index / start
        end = float(normalized.iloc[-1])
        values = 1_000_000.0 * normalized
        records.append(
            {
                "year": int(year),
                "start_date": group.iloc[0].date.strftime("%Y-%m-%d"),
                "end_date": group.iloc[-1].date.strftime("%Y-%m-%d"),
                "start_capital_ntd": 1_000_000.0,
                "year_end_value_ntd": float(values.iloc[-1]),
                "total_return": end - 1.0,
                "mdd": float((normalized / normalized.cummax() - 1.0).min()),
                "trading_sessions": int(len(group)),
            }
        )
    return pd.DataFrame(records)


def build(output_dir: Path, *, refresh: bool = False) -> dict[str, object]:
    raw_dir = output_dir / "official_raw"
    retrieved_at_utc = datetime.now(timezone.utc).isoformat()
    monthly_prices = []
    source_records = []
    for year in YEARS:
        for month in range(1, 13):
            url = STOCK_DAY_URL.format(year=year, month=month)
            target = raw_dir / "stock_day" / f"0050_{year}{month:02d}.json"
            payload = _fetch(url, target, refresh=refresh)
            monthly_prices.append(_parse_stock_day(payload))
            source_records.append({"source_kind": "TWSE_STOCK_DAY", "path": str(target.relative_to(output_dir)), "url": url, "sha256": sha256(target)})
            time.sleep(0.05)
    prices = pd.concat(monthly_prices, ignore_index=True).drop_duplicates("date", keep="last").sort_values("date", kind="mergesort")
    if prices.date.dt.year.drop_duplicates().tolist() != YEARS:
        raise ValueError("official price source does not cover every required calendar year")
    distributions = []
    validated_events = []
    for year in YEARS:
        dividend_target = raw_dir / "dividends" / f"0050_dividend_list_{year}.html"
        dividend_payload = _fetch(DIVIDEND_URL.format(year=year), dividend_target, refresh=refresh)
        event_target = raw_dir / "ex_right" / f"0050_twt49u_{year}.json"
        event_payload = _fetch(EX_RIGHT_URL.format(year=year), event_target, refresh=refresh)
        checked = _validate_distributions(_parse_dividend_list(dividend_payload, year), _parse_ex_right(event_payload))
        distributions.append(checked[["ex_date", "cash_dividend"]])
        validated_events.append(checked.assign(year=year))
        source_records.extend(
            [
                {"source_kind": "TWSE_ETF_DIVIDEND_LIST", "path": str(dividend_target.relative_to(output_dir)), "url": DIVIDEND_URL.format(year=year), "sha256": sha256(dividend_target)},
                {"source_kind": "TWSE_TWT49U", "path": str(event_target.relative_to(output_dir)), "url": EX_RIGHT_URL.format(year=year), "sha256": sha256(event_target)},
            ]
        )
        time.sleep(0.05)
    split_target = raw_dir / "splits" / "0050_2025_4_for_1_official_announcement.html"
    split_payload = _fetch(SPLIT_2025_URL, split_target, refresh=refresh)
    split_text = split_payload.decode("utf-8")
    if "188.65" not in split_text or not re.search(r"(?:4倍|4\s*倍)", split_text):
        raise ValueError("official 2025 split announcement does not contain expected 1:4 evidence")
    source_records.append({"source_kind": "TWSE_0050_SPLIT_ANNOUNCEMENT", "path": str(split_target.relative_to(output_dir)), "url": SPLIT_2025_URL, "sha256": sha256(split_target)})
    splits = pd.DataFrame({"effective_date": [pd.Timestamp("2025-06-18")], "split_ratio": [4.0]})
    series = build_total_return_series(prices, pd.concat(distributions, ignore_index=True), splits)
    annual = yearly_reset_table(series)
    if annual.year.tolist() != YEARS or annual.year_end_value_ntd.isna().any():
        raise ValueError("yearly reset benchmark table is incomplete")
    output_dir.mkdir(parents=True, exist_ok=True)
    series.to_csv(output_dir / "0050_total_return_daily_2017_2025.csv", index=False)
    annual.to_csv(output_dir / "0050_total_return_yearly_reset_2017_2025.csv", index=False)
    pd.concat(validated_events, ignore_index=True).to_csv(output_dir / "0050_distribution_twt49u_reconciliation.csv", index=False)
    provenance = []
    for record in source_records:
        payload = (output_dir / record["path"]).read_bytes()
        report_title = ""
        schema_fields = ""
        if record["path"].endswith(".json"):
            document = json.loads(payload.decode("utf-8"))
            report_title = str(document.get("title", document.get("date", "")))
            schema_fields = "|".join(document.get("fields", []))
        provenance.append({**record, "requested_url": record["url"], "effective_url": record["url"], "http_status": 200, "retrieved_at_utc": retrieved_at_utc, "reported_title_or_period": report_title, "schema_fields": schema_fields, "available_at_rule": "benchmark evaluation only; ex-date reinvestment for distributions; calendar-year MTM"})
    pd.DataFrame(provenance).to_csv(output_dir / "official_source_provenance.csv", index=False)
    manifest = {
        "status": "FORMAL_SOURCE_BACKED_0050_TOTAL_RETURN_RECONSTRUCTION_COMPLETE",
        "benchmark": "0050_TOTAL_RETURN",
        "years": YEARS,
        "yearly_reset_start_capital_ntd": 1_000_000.0,
        "return_convention": "Official daily close; each official cash distribution is reinvested at the ex-date close; official 2025-06-18 1:4 split multiplies units without adding return.",
        "pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "scope_note": "Formal source-backed benchmark reconstruction for evaluation. It does not certify frozen strategy inputs or live performance.",
        "source_records": source_records,
        "output_sha256": {name: sha256(output_dir / name) for name in ["0050_total_return_daily_2017_2025.csv", "0050_total_return_yearly_reset_2017_2025.csv", "0050_distribution_twt49u_reconciliation.csv", "official_source_provenance.csv"]},
    }
    (output_dir / "0050_total_return_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT / "DATA" / "derived" / "job3_revision" / "0050_total_return_20260921")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    print(json.dumps(build(**vars(args)), ensure_ascii=False, indent=2))
