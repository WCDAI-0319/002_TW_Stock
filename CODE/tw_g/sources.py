"""Official/public source adapters for TW-G source materialization round 2."""

from __future__ import annotations

import io
import json
import math
import re
import zipfile
from bisect import bisect_right
from html.parser import HTMLParser
from typing import Sequence
from xml.etree import ElementTree

import pandas as pd

from CODE.tw_g.engine import rolling_pit_percentile
from CODE.tw_g.pit import reject_forbidden_input_columns


class _TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._table: list[list[str]] | None = None
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "table":
            self._table = []
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in {"td", "th"} and self._row is not None:
            self._cell = []

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"td", "th"} and self._cell is not None and self._row is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None and self._table is not None:
            if self._row:
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            self.tables.append(self._table)
            self._table = None


def _next_taiwan_session(observation_date: object, normalized_dates: Sequence[str]) -> str | None:
    observed = pd.Timestamp(observation_date).strftime("%Y-%m-%d")
    index = bisect_right(normalized_dates, observed)
    if index >= len(normalized_dates):
        return None
    return f"{normalized_dates[index]}T09:00:00+08:00"


def _finalize_source_rows(
    rows: pd.DataFrame,
    *,
    sensor_id: str,
    series_id: str,
    source_id: str,
    source_url: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    normalized_dates = sorted({pd.Timestamp(value).strftime("%Y-%m-%d") for value in decision_dates})
    output = rows[["observation_date", "raw_value"]].copy()
    output["observation_date"] = pd.to_datetime(output["observation_date"], errors="coerce")
    output["raw_value"] = pd.to_numeric(output["raw_value"], errors="coerce")
    output = output.dropna(subset=["observation_date", "raw_value"])
    output["observation_date"] = output["observation_date"].dt.strftime("%Y-%m-%d")
    output["available_at"] = output["observation_date"].map(
        lambda value: _next_taiwan_session(value, normalized_dates)
    )
    output = output.dropna(subset=["available_at"])
    output["sensor_id"] = sensor_id
    output["series_id"] = series_id
    output["source_id"] = source_id
    output["source_path_or_url"] = source_url
    output["vintage"] = "public_final_daily"
    return output[
        [
            "sensor_id",
            "observation_date",
            "available_at",
            "raw_value",
            "series_id",
            "source_id",
            "source_path_or_url",
            "vintage",
        ]
    ].sort_values("observation_date", kind="mergesort").reset_index(drop=True)


def parse_alfred_initial_release_zip(
    payload: bytes,
    *,
    component_id: str,
    series_id: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    """Read ALFRED's initial-release export without backdating availability."""
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = [name for name in archive.namelist() if name.endswith("_initial_release_only.csv")]
        if len(names) != 1:
            raise ValueError("ALFRED initial-release archive must contain exactly one observation CSV")
        frame = pd.read_csv(archive.open(names[0]))
    required = {"period_start_date", series_id, "realtime_start_date"}
    if not required.issubset(frame.columns):
        raise ValueError(f"ALFRED initial-release CSV missing columns: {sorted(required - set(frame.columns))}")
    normalized_dates = sorted({pd.Timestamp(value).strftime("%Y-%m-%d") for value in decision_dates})
    output = frame[["period_start_date", series_id, "realtime_start_date"]].rename(
        columns={"period_start_date": "observation_date", series_id: "raw_value", "realtime_start_date": "release_date"}
    )
    output["observation_date"] = pd.to_datetime(output["observation_date"], errors="coerce")
    output["release_date"] = pd.to_datetime(output["release_date"], errors="coerce")
    output["raw_value"] = pd.to_numeric(output["raw_value"], errors="coerce")
    output = output.dropna(subset=["observation_date", "release_date", "raw_value"])
    output["available_at"] = output["release_date"].map(
        lambda value: _next_taiwan_session(value, normalized_dates)
    )
    output = output.dropna(subset=["available_at"])
    output["observation_date"] = output["observation_date"].dt.strftime("%Y-%m-%d")
    output["sensor_id"] = component_id
    output["series_id"] = series_id
    output["source_id"] = "ALFRED_INITIAL_RELEASE"
    output["source_path_or_url"] = f"https://alfred.stlouisfed.org/series/downloaddata?seid={series_id}"
    output["vintage"] = "alfred_initial_release"
    return output[
        [
            "sensor_id",
            "observation_date",
            "available_at",
            "raw_value",
            "series_id",
            "source_id",
            "source_path_or_url",
            "vintage",
        ]
    ].sort_values(["available_at", "observation_date"], kind="mergesort").reset_index(drop=True)


def parse_cboe_vix(payload: bytes, decision_dates: Sequence[str]) -> pd.DataFrame:
    frame = pd.read_csv(io.BytesIO(payload))
    required = {"DATE", "CLOSE"}
    if not required.issubset(frame.columns):
        raise ValueError(f"CBOE VIX payload missing columns: {sorted(required - set(frame.columns))}")
    return _finalize_source_rows(
        frame.rename(columns={"DATE": "observation_date", "CLOSE": "raw_value"}),
        sensor_id="P3.2",
        series_id="VIX",
        source_id="CBOE_VIX_HISTORY_PUBLIC",
        source_url="https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv",
        decision_dates=decision_dates,
    )


def parse_cboe_vix3m(payload: bytes, decision_dates: Sequence[str]) -> pd.DataFrame:
    frame = pd.read_csv(io.BytesIO(payload))
    required = {"DATE", "CLOSE"}
    if not required.issubset(frame.columns):
        raise ValueError(f"CBOE VIX3M payload missing columns: {sorted(required - set(frame.columns))}")
    return _finalize_source_rows(
        frame.rename(columns={"DATE": "observation_date", "CLOSE": "raw_value"}),
        sensor_id="P3.3_RAW",
        series_id="VIX3M",
        source_id="CBOE_VIX3M_HISTORY_PUBLIC",
        source_url="https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv",
        decision_dates=decision_dates,
    )


def parse_nasdaq_history(
    payload: bytes,
    expected_symbol: str,
    sensor_id: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    document = json.loads(payload)
    data = document.get("data") or {}
    if data.get("symbol") != expected_symbol:
        raise ValueError(f"Nasdaq symbol mismatch: expected {expected_symbol!r}, got {data.get('symbol')!r}")
    rows = ((data.get("tradesTable") or {}).get("rows")) or []
    frame = pd.DataFrame(rows)
    if not {"date", "close"}.issubset(frame.columns):
        raise ValueError("Nasdaq history payload missing date/close rows")
    frame["close"] = frame["close"].astype(str).str.replace(",", "", regex=False)
    return _finalize_source_rows(
        frame.rename(columns={"date": "observation_date", "close": "raw_value"}),
        sensor_id=sensor_id,
        series_id=expected_symbol,
        source_id="NASDAQ_INDEX_HISTORY_PUBLIC",
        source_url=f"https://api.nasdaq.com/api/quote/{expected_symbol}/historical",
        decision_dates=decision_dates,
    )


def parse_fred_series(
    payload: bytes,
    series_id: str,
    sensor_id: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    frame = pd.read_csv(io.BytesIO(payload), dtype=str)
    date_column = "observation_date" if "observation_date" in frame.columns else "DATE"
    if date_column not in frame.columns or series_id not in frame.columns:
        raise ValueError(f"FRED payload missing {date_column}/{series_id}")
    return _finalize_source_rows(
        frame.rename(columns={date_column: "observation_date", series_id: "raw_value"}),
        sensor_id=sensor_id,
        series_id=series_id,
        source_id="FRED_GRAPH_CSV_PUBLIC",
        source_url=f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}",
        decision_dates=decision_dates,
    )


def parse_cbc_usdtwd(payload: bytes, decision_dates: Sequence[str]) -> pd.DataFrame:
    parser = _TableParser()
    parser.feed(payload.decode("utf-8", errors="replace"))
    selected: list[list[str]] | None = None
    for table in parser.tables:
        if table and len(table[0]) >= 2 and table[0][0] == "Date" and table[0][1] == "NTD/USD":
            selected = table
            break
    if selected is None:
        raise ValueError("CBC payload missing Date / NTD/USD table")
    frame = pd.DataFrame(selected[1:], columns=selected[0])
    return _finalize_source_rows(
        frame.rename(columns={"Date": "observation_date", "NTD/USD": "raw_value"}),
        sensor_id="P3.6",
        series_id="CBC_NTD_USD_INTERBANK_CLOSE",
        source_id="CBC_OFFICIAL_HISTORICAL_DAILY",
        source_url="https://www.cbc.gov.tw/en/lp-4237-2.html",
        decision_dates=decision_dates,
    )


def parse_cbc_call_loan(payload: bytes, decision_dates: Sequence[str]) -> pd.DataFrame:
    parser = _TableParser()
    parser.feed(payload.decode("utf-8", errors="replace"))
    selected: list[list[str]] | None = None
    for table in parser.tables:
        if table and len(table[0]) >= 2 and table[0][0] == "Date" and table[0][1] == "Rate":
            selected = table
            break
    if selected is None:
        raise ValueError("CBC payload missing Date / Rate table")
    frame = pd.DataFrame(selected[1:], columns=selected[0])
    return _finalize_source_rows(
        frame.rename(columns={"Date": "observation_date", "Rate": "raw_value"}),
        sensor_id="P2.6",
        series_id="INTERBANK_OVERNIGHT_CALL_LOAN_RATE",
        source_id="CBC_INTERBANK_OVERNIGHT_CALL_LOAN_RATE",
        source_url="https://www.cbc.gov.tw/en/lp-696-2.html",
        decision_dates=decision_dates,
    )


def parse_cbc_discount_rate(payload: bytes, decision_dates: Sequence[str]) -> pd.DataFrame:
    parser = _TableParser()
    parser.feed(payload.decode("utf-8", errors="replace"))
    selected: list[list[list[str]]] = []
    for table in parser.tables:
        if table and len(table[0]) >= 2 and table[0][0] == "EFFECTIVE DATE OF CHANGE" and table[0][1] == "DISCOUNT":
            selected.append(table)
    if not selected:
        raise ValueError("CBC payload missing effective-date discount-rate table")
    events = pd.concat([pd.DataFrame(table[1:], columns=table[0]) for table in selected], ignore_index=True).rename(
        columns={"EFFECTIVE DATE OF CHANGE": "event_date", "DISCOUNT": "raw_value"}
    )
    events["event_date"] = pd.to_datetime(events["event_date"], errors="coerce")
    events["raw_value"] = pd.to_numeric(events["raw_value"], errors="coerce")
    events = events.dropna(subset=["event_date", "raw_value"]).drop_duplicates("event_date", keep="first").sort_values("event_date", kind="mergesort")
    dates = pd.DataFrame({"observation_date": sorted({pd.Timestamp(value).strftime("%Y-%m-%d") for value in decision_dates})})
    dates["decision_timestamp"] = pd.to_datetime(dates["observation_date"])
    expanded = pd.merge_asof(dates, events, left_on="decision_timestamp", right_on="event_date", direction="backward")
    expanded = expanded[expanded["observation_date"] > expanded["event_date"].dt.strftime("%Y-%m-%d")]
    return _finalize_source_rows(
        expanded,
        sensor_id="P4.6",
        series_id="CBC_DISCOUNT_RATE",
        source_id="CBC_DISCOUNT_RATE_HISTORY",
        source_url="https://www.cbc.gov.tw/en/lp-695-2-1-60.html",
        decision_dates=decision_dates,
    )


def parse_twse_margin(payload: bytes, observation_date: str, decision_dates: Sequence[str]) -> pd.DataFrame:
    document = json.loads(payload)
    if document.get("stat") != "OK":
        raise ValueError(f"TWSE MI_MARGN response is not OK: {document.get('stat')!r}")
    tables = document.get("tables") or []
    if not tables:
        raise ValueError("TWSE MI_MARGN payload has no tables")
    fields = tables[0].get("fields") or []
    rows = tables[0].get("data") or []
    if "項目" not in fields or "今日餘額" not in fields:
        raise ValueError("TWSE MI_MARGN summary table missing item/closing balance")
    item_index = fields.index("項目")
    closing_index = fields.index("今日餘額")
    margin_rows = [row for row in rows if len(row) > closing_index and str(row[item_index]).strip() == "融資金額(仟元)"]
    if len(margin_rows) != 1:
        raise ValueError("TWSE MI_MARGN payload must contain exactly one financing-amount balance")
    frame = pd.DataFrame(
        [{"observation_date": observation_date, "raw_value": str(margin_rows[0][closing_index]).replace(",", "")}]
    )
    return _finalize_source_rows(
        frame,
        sensor_id="P2.5",
        series_id="TWSE_MARGIN_FINANCING_AMOUNT_KTWD",
        source_id="TWSE_MI_MARGN_OFFICIAL",
        source_url="https://www.twse.com.tw/exchangeReport/MI_MARGN",
        decision_dates=decision_dates,
    )


def parse_dgbas_cpi_ods(
    payload: bytes,
    observation_date: str,
    release_date: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    namespaces = {
        "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    }
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        content = archive.read("content.xml")
    root = ElementTree.fromstring(content)
    rows: list[list[str]] = []
    for row in root.findall(".//table:table-row", namespaces):
        values: list[str] = []
        for cell in row.findall("table:table-cell", namespaces):
            value = " ".join("".join(cell.itertext()).split())
            repeat = int(cell.get(f"{{{namespaces['table']}}}number-columns-repeated", "1"))
            values.extend([value] * repeat)
        if any(values):
            rows.append(values)

    index_column: int | None = None
    for row in rows:
        if any(value.strip() == "Groups" for value in row):
            for column, value in enumerate(row):
                if "Index" in value:
                    index_column = column
                    break
        if index_column is not None:
            break
    if index_column is None:
        raise ValueError("DGBAS CPI ODS is missing the General Index column header")
    general_index_rows = [row for row in rows if row and row[0].strip() == "General Index"]
    if len(general_index_rows) != 1:
        raise ValueError("DGBAS CPI ODS is missing the General Index row")

    index_value: str | None = None
    for candidate in general_index_rows[0][1:]:
        try:
            numeric_candidate = float(candidate.replace(",", ""))
        except ValueError:
            continue
        # DGBAS uses a fixed 1,000-per-mille General Index weight.  Monthly
        # workbooks vary its merged-cell position, so select the first plausible index.
        if 0.0 < numeric_candidate < 500.0:
            index_value = candidate.replace(",", "")
            break
    if index_value is None:
        raise ValueError("DGBAS CPI ODS General Index row is missing a plausible index value")

    available_at = _next_taiwan_session(release_date, decision_dates)
    if available_at is None:
        return pd.DataFrame(
            columns=[
                "sensor_id",
                "observation_date",
                "available_at",
                "raw_value",
                "series_id",
                "source_id",
                "source_path_or_url",
                "vintage",
            ]
        )
    frame = pd.DataFrame(
        [{"observation_date": observation_date, "raw_value": index_value}]
    )
    output = _finalize_source_rows(
        frame,
        sensor_id="P4.7",
        series_id="DGBAS_CPI_GENERAL_INDEX",
        source_id="DGBAS_CPI_RELEASE_OFFICIAL",
        source_url="https://www.dgbas.gov.tw/",
        decision_dates=decision_dates,
    )
    output["available_at"] = available_at
    output["vintage"] = "public_final_monthly"
    return output


def parse_dgbas_manpower_ods(
    payload: bytes,
    observation_date: str,
    release_date: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    namespaces = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        content = archive.read("content.xml")
    root = ElementTree.fromstring(content)
    rows: list[list[str]] = []
    for row in root.findall(".//table:table-row", namespaces):
        values: list[str] = []
        for cell in row.findall("table:table-cell", namespaces):
            value = " ".join("".join(cell.itertext()).split())
            repeat = int(cell.get(f"{{{namespaces['table']}}}number-columns-repeated", "1"))
            values.extend([value] * repeat)
        if any(values):
            rows.append(values)

    if not any(any(value.strip() == "Unemployment rate" for value in row) for row in rows):
        raise ValueError("DGBAS manpower ODS is missing the unemployment-rate column")
    target_month = pd.Timestamp(observation_date).strftime("%b").upper()
    candidates = [
        row
        for row in rows
        if row and row[0].strip().upper().rstrip(".").startswith(target_month)
    ]
    if not candidates:
        raise ValueError("DGBAS manpower ODS is missing the target-month unemployment-rate row")
    rate_values: list[str] = []
    for candidate in candidates[-1][1:]:
        normalized = candidate.replace(",", "")
        try:
            numeric_candidate = float(normalized)
        except ValueError:
            continue
        if 0.0 <= numeric_candidate <= 100.0 and "." in normalized:
            rate_values.append(normalized)
    if len(rate_values) < 2:
        raise ValueError("DGBAS manpower ODS target-month row lacks participation and unemployment rates")

    available_at = _next_taiwan_session(release_date, decision_dates)
    if available_at is None:
        return pd.DataFrame(
            columns=["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
        )
    frame = pd.DataFrame(
        [{"observation_date": observation_date, "raw_value": rate_values[1]}]
    )
    output = _finalize_source_rows(
        frame,
        sensor_id="P6.4",
        series_id="DGBAS_UNEMPLOYMENT_RATE",
        source_id="DGBAS_MANPOWER_RELEASE_OFFICIAL",
        source_url="https://www.dgbas.gov.tw/",
        decision_dates=decision_dates,
    )
    output["available_at"] = available_at
    output["vintage"] = "public_final_monthly"
    return output


def parse_dgbas_earnings_html(
    payload: bytes,
    observation_date: str,
    release_date: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    """Extract the two frozen P6.5 inputs from an original DGBAS release page."""
    text = re.sub(r"\s+", " ", payload.decode("utf-8-sig", errors="strict"))
    employee_match = re.search(
        r"total (?:nonagricultural )?payroll employees\s+(?:were|was)\s+([\d, ]+?)\s+thousand",
        text,
        re.IGNORECASE,
    )
    wage_match = re.search(
        r"average regular earnings\s+of\s+all\s+employees.*?NT\$\s*([0-9][0-9, ]*[0-9])",
        text,
        re.IGNORECASE,
    ) or re.search(
        r"average regular earnings\s+(?:was|were)\s+NT\$\s*([0-9][0-9, ]*[0-9])",
        text,
        re.IGNORECASE,
    )
    if employee_match is None or wage_match is None:
        raise ValueError("DGBAS earnings release lacks canonical payroll-employment or regular-earnings fields")
    employee_count = float(employee_match.group(1).replace(",", "").replace(" ", ""))
    regular_wage = float(wage_match.group(1).replace(",", "").replace(" ", ""))
    available_at = _next_taiwan_session(release_date, decision_dates)
    if available_at is None:
        return pd.DataFrame(
            columns=["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
        )
    output = pd.DataFrame(
        [
            ("P6.5_EMPLOYMENT", employee_count, "DGBAS_TOTAL_PAYROLL_EMPLOYEES_THOUSAND"),
            ("P6.5_WAGE", regular_wage, "DGBAS_AVERAGE_REGULAR_EARNINGS_NTD"),
        ],
        columns=["sensor_id", "raw_value", "series_id"],
    )
    output["observation_date"] = pd.Timestamp(observation_date).strftime("%Y-%m-%d")
    output["available_at"] = available_at
    output["source_id"] = "DGBAS_EARNINGS_RELEASE_OFFICIAL"
    output["source_path_or_url"] = "https://www.dgbas.gov.tw/"
    output["vintage"] = "public_final_monthly"
    return output[
        ["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
    ]


def parse_mof_exports_ods(
    payload: bytes,
    observation_date: str,
    release_date: str,
    decision_dates: Sequence[str],
) -> pd.DataFrame:
    """Parse MOF Trade Table 1 total exports at the release's current month.

    The official ODS supplies historical rows too.  ``observation_date`` is
    derived from its containing release page, so selecting only the target
    month prevents a later revision of a historical row from being treated as
    information available at the current release timestamp.
    """
    namespaces = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        content = archive.read("content.xml")
    root = ElementTree.fromstring(content)
    rows: list[list[str]] = []
    for row in root.findall(".//table:table-row", namespaces):
        values: list[str] = []
        for cell in row.findall("table:table-cell", namespaces):
            value = " ".join("".join(cell.itertext()).split())
            repeat = int(cell.get(f"{{{namespaces['table']}}}number-columns-repeated", "1"))
            values.extend([value] * repeat)
        if any(values):
            rows.append(values)
    if not any(any(value.strip().casefold() == "total exports" for value in row) for row in rows):
        raise ValueError("MOF Table 1 ODS is missing the Total Exports column")

    target_month = pd.Timestamp(observation_date).month
    month_numbers = {
        "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
        "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
    }
    candidates: list[list[str]] = []
    for row in rows:
        labels = [value.strip().upper().rstrip(".")[:3] for value in row[:3] if value.strip()]
        if any(month_numbers.get(label) == target_month for label in labels):
            candidates.append(row)
    if not candidates:
        raise ValueError("MOF Table 1 ODS is missing the release-month Total Exports row")
    candidate = candidates[-1]
    export_value: float | None = None
    for value in candidate:
        normalized = value.replace(",", "").strip()
        try:
            numeric = float(normalized)
        except ValueError:
            continue
        if numeric > 0:
            export_value = numeric
            break
    if export_value is None:
        raise ValueError("MOF Table 1 release-month row lacks a positive Total Exports value")

    available_at = _next_taiwan_session(release_date, decision_dates)
    if available_at is None:
        return pd.DataFrame(
            columns=["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
        )
    output = _finalize_source_rows(
        pd.DataFrame([{"observation_date": observation_date, "raw_value": export_value}]),
        sensor_id="P6.2",
        series_id="MOF_TOTAL_EXPORTS_NTD_MILLION",
        source_id="MOF_EXPORTS_MONTHLY_OFFICIAL",
        source_url="https://service.mof.gov.tw/",
        decision_dates=decision_dates,
    )
    output["available_at"] = available_at
    output["vintage"] = "public_final_monthly"
    return output


def parse_twse_monthly_market(payload: bytes, decision_dates: Sequence[str]) -> pd.DataFrame:
    document = json.loads(payload)
    if document.get("stat") != "OK":
        raise ValueError(f"TWSE FMTQIK response is not OK: {document.get('stat')!r}")
    fields = document.get("fields") or []
    rows = document.get("data") or []
    required = {"日期", "發行量加權股價指數"}
    if not required.issubset(fields):
        raise ValueError(f"TWSE FMTQIK payload missing fields: {sorted(required - set(fields))}")
    frame = pd.DataFrame(rows, columns=fields)

    def convert_roc(value: object) -> str:
        year, month, day = (int(part) for part in str(value).split("/"))
        return f"{year + 1911:04d}-{month:02d}-{day:02d}"

    frame["日期"] = frame["日期"].map(convert_roc)
    frame["發行量加權股價指數"] = frame["發行量加權股價指數"].astype(str).str.replace(",", "", regex=False)
    return _finalize_source_rows(
        frame.rename(columns={"日期": "observation_date", "發行量加權股價指數": "raw_value"}),
        sensor_id="P3.1",
        series_id="TAIEX",
        source_id="TWSE_FMTQIK_OFFICIAL",
        source_url="https://www.twse.com.tw/exchangeReport/FMTQIK",
        decision_dates=decision_dates,
    )


def parse_twse_taiex_ohlc(payload: bytes) -> pd.DataFrame:
    frame = pd.read_csv(io.BytesIO(payload), skiprows=1)
    required = {"Date", "Opening Index", "Highest Index", "Lowest Index", "Closing Index"}
    if not required.issubset(frame.columns):
        raise ValueError(f"TAIEX OHLC payload missing columns: {sorted(required - set(frame.columns))}")
    frame = frame.rename(columns={"Date": "observation_date", "Opening Index": "open", "Highest Index": "high", "Lowest Index": "low", "Closing Index": "close"})
    for column in ["open", "high", "low", "close"]:
        frame[column] = pd.to_numeric(frame[column].astype(str).str.replace(",", "", regex=False), errors="coerce")
    frame["observation_date"] = pd.to_datetime(frame["observation_date"], errors="coerce")
    return frame.dropna(subset=["observation_date", "open", "high", "low", "close"]).sort_values("observation_date", kind="mergesort").reset_index(drop=True)


def build_taiex_p1_risks(ohlc: pd.DataFrame, decision_dates: Sequence[str]) -> pd.DataFrame:
    frame = ohlc.copy().sort_values("observation_date", kind="mergesort").reset_index(drop=True)
    previous_close = frame["close"].shift(1)
    true_range = pd.concat([frame["high"] - frame["low"], (frame["high"] - previous_close).abs(), (frame["low"] - previous_close).abs()], axis=1).max(axis=1)
    atr20 = true_range.rolling(20, min_periods=20).mean()
    ma20 = frame["close"].rolling(20, min_periods=20).mean()
    ma50 = frame["close"].rolling(50, min_periods=50).mean()
    ma200 = frame["close"].rolling(200, min_periods=200).mean()
    drawdown = 1.0 - frame["close"] / frame["close"].rolling(252, min_periods=252).max()
    formulas = {
        "P1.1": 0.60 * (-(frame["close"] - ma200) / atr20) + 0.40 * (-(ma200 - ma200.shift(20)) / atr20),
        "P1.2": 0.65 * (-(frame["close"] - ma50) / atr20) + 0.35 * (-(ma50 - ma50.shift(10)) / atr20),
        "P1.3": -(0.50 * (frame["close"] / frame["close"].shift(5) - 1.0) + 0.50 * ((frame["close"] - ma20) / atr20)),
        "P1.4": drawdown,
        "P1.16": ((previous_close - frame["open"]) / atr20).clip(lower=0),
    }
    p1_5 = []
    d5 = (drawdown - drawdown.shift(5)).tolist()
    d20 = (drawdown - drawdown.shift(20)).tolist()
    for index in range(len(frame)):
        a, b = _percentile(d5[: index + 1]), _percentile(d20[: index + 1])
        p1_5.append(0.65 * a + 0.35 * b if a is not None and b is not None else None)
    formulas["P1.5"] = pd.Series(p1_5)
    p1_6 = []
    closes = frame["close"].astype(float).tolist()
    highs = frame["high"].astype(float).tolist()
    for index, close in enumerate(closes):
        structure_break = index >= 20 and close < min(closes[index - 20 : index])
        breakout_failure = False
        for breakout_index in range(max(60, index - 4), index + 1):
            breakout_level = max(highs[breakout_index - 60 : breakout_index])
            if closes[breakout_index] > breakout_level and close < breakout_level:
                breakout_failure = True
                break
        p1_6.append(0.60 * float(structure_break) + 0.40 * float(breakout_failure))
    formulas["P1.6"] = pd.Series(p1_6)
    normalized_dates = sorted({pd.Timestamp(value).strftime("%Y-%m-%d") for value in decision_dates})
    rows = []
    for sensor_id, values in formulas.items():
        history = []
        for index, value in enumerate(values):
            history.append(None if pd.isna(value) else float(value))
            risk = float(value) if sensor_id == "P1.5" and not pd.isna(value) else _percentile(history)
            available_at = _next_taiwan_session(frame.iloc[index]["observation_date"], normalized_dates)
            if risk is not None and available_at is not None:
                rows.append({"sensor_id": sensor_id, "available_at": available_at, "observation_date": frame.iloc[index]["observation_date"].strftime("%Y-%m-%d"), "series_id": "TAIEX_OHLC", "source_id": "TWSE_MI_5MINS_HIST_OFFICIAL", "source_path_or_url": "https://www.twse.com.tw/en/indicesReport/MI_5MINS_HIST", "vintage": "public_final_daily", "raw_value": float(value), "value": risk, "sensor_velocity_percentile": None, "percentile_mode": "daily", "formula_id": {"P1.1":"0.60_CLOSE_MINUS_MA200_ATR20_0.40_SLOPE20_MA200_ATR20", "P1.2":"0.65_CLOSE_MINUS_MA50_ATR20_0.35_SLOPE10_MA50_ATR20", "P1.3":"NEG_0.50_RETURN5_0.50_CLOSE_MINUS_MA20_ATR20", "P1.4":"NEG_CLOSE_OVER_ROLLING_HIGH252_PLUS_1", "P1.5":"0.65_PCT_DELTA5_DD_0.35_PCT_DELTA20_DD", "P1.6":"0.60_STRUCTURE_BREAK_0.40_BREAKOUT_FAILURE", "P1.16":"MAX_0_PREV_CLOSE_MINUS_OPEN_ATR20"}[sensor_id]})
    return pd.DataFrame(rows)


def build_cross_asset_disorder_risks(observations: pd.DataFrame) -> pd.DataFrame:
    """Build P3.10 from only component shocks available at each observation date."""
    components = {"P3.4", "P3.5", "P3.6", "P3.7", "P4.2"}
    required = {"sensor_id", "observation_date", "available_at", "raw_value"}
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(f"Cross-asset observations missing columns: {sorted(missing)}")
    by_date: dict[str, list[tuple[float, pd.Timestamp]]] = {}
    for sensor_id, group in observations[observations["sensor_id"].isin(components)].groupby("sensor_id", sort=True):
        rows = group.copy()
        rows["available_at"] = pd.to_datetime(rows["available_at"], utc=True)
        rows["raw_value"] = pd.to_numeric(rows["raw_value"], errors="coerce")
        rows = rows.dropna(subset=["observation_date", "available_at", "raw_value"]).sort_values(
            ["observation_date", "available_at"], kind="mergesort"
        )
        history: list[float | None] = []
        values = rows["raw_value"].astype(float).tolist()
        for index, value in enumerate(values):
            prior = values[index - 1] if index else None
            shock = (
                abs(value - prior)
                if sensor_id == "P4.2" and prior is not None
                else (
                    abs(math.log(value / prior))
                    if prior is not None and value > 0 and prior > 0
                    else None
                )
            )
            history.append(shock)
            percentile = _percentile(history)
            if percentile is not None:
                row = rows.iloc[index]
                date = pd.Timestamp(row["observation_date"]).strftime("%Y-%m-%d")
                by_date.setdefault(date, []).append((percentile, row["available_at"]))
    raw_history: list[float | None] = []
    output: list[dict[str, object]] = []
    for observation_date in sorted(by_date):
        components_for_date = by_date[observation_date]
        if len(components_for_date) < 2:
            continue
        raw_value = math.sqrt(sum(value * value for value, _ in components_for_date) / len(components_for_date))
        raw_history.append(raw_value)
        risk = _percentile(raw_history)
        if risk is None:
            continue
        available_at = max(available for _, available in components_for_date)
        output.append(
            {
                "sensor_id": "P3.10",
                "observation_date": observation_date,
                "available_at": available_at.isoformat(),
                "raw_value": raw_value,
                "value": risk,
                "series_id": "SOX_COMP_USDTWD_USDJPY_US2Y",
                "source_id": "MULTI_OFFICIAL_CROSS_ASSET",
                "source_path_or_url": "component panels: P3.4,P3.5,P3.6,P3.7,P4.2",
                "vintage": "public_final_daily_components",
                "sensor_velocity_percentile": None,
                "percentile_mode": "daily",
                "formula_id": "RMS_PCT_ABS_1D_SHOCK_SOX_COMP_USDTWD_USDJPY_US2Y",
            }
        )
    return pd.DataFrame(output)


def build_us2y_minus_fed_target_risks(observations: pd.DataFrame) -> pd.DataFrame:
    """Materialize the versioned P4.4b replacement from its two official components."""
    required = {"sensor_id", "series_id", "observation_date", "available_at", "raw_value"}
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(f"US2Y/fed-target observations missing columns: {sorted(missing)}")
    selected = observations[
        (observations["sensor_id"].eq("P4.2") & observations["series_id"].eq("DGS2"))
        | (observations["sensor_id"].eq("P4.4a") & observations["series_id"].eq("DFEDTARU"))
    ].copy()
    selected["available_at"] = pd.to_datetime(selected["available_at"], utc=True)
    selected["raw_value"] = pd.to_numeric(selected["raw_value"], errors="coerce")
    selected = selected.dropna(subset=["observation_date", "available_at", "raw_value"])
    by_sensor = {
        sensor_id: rows.sort_values(["observation_date", "available_at"], kind="mergesort")
        .drop_duplicates("observation_date", keep="last")
        .set_index("observation_date")
        for sensor_id, rows in selected.groupby("sensor_id", sort=True)
    }
    if set(by_sensor) != {"P4.2", "P4.4a"}:
        return pd.DataFrame()
    joined = by_sensor["P4.2"][["raw_value", "available_at"]].join(
        by_sensor["P4.4a"][["raw_value", "available_at"]],
        how="inner",
        lsuffix="_us2y",
        rsuffix="_target",
    ).sort_index(kind="mergesort")
    levels: list[float | None] = []
    deltas: list[float | None] = []
    output: list[dict[str, object]] = []
    for index, (observation_date, row) in enumerate(joined.iterrows()):
        level = float(row["raw_value_us2y"] - row["raw_value_target"])
        levels.append(level)
        delta20 = level - levels[index - 20] if index >= 20 and levels[index - 20] is not None else None
        deltas.append(delta20)
        level_percentile = _percentile(levels)
        delta_percentile = _percentile(deltas)
        if level_percentile is None or delta_percentile is None:
            continue
        risk = 0.70 * level_percentile + 0.30 * delta_percentile
        output.append(
            {
                "sensor_id": "P4.4b",
                "observation_date": pd.Timestamp(observation_date).strftime("%Y-%m-%d"),
                "available_at": max(row["available_at_us2y"], row["available_at_target"]).isoformat(),
                "raw_value": risk,
                "value": risk,
                "series_id": "P4.4bR_US2Y_MINUS_FED_TARGET_V1",
                "source_id": "FRED_DGS2_DFEDTARU",
                "source_path_or_url": "component panels: DGS2,DFEDTARU",
                "vintage": "public_final_daily_components",
                "sensor_velocity_percentile": None,
                "percentile_mode": "daily",
                "formula_id": "0.70_PCT_DGS2_MINUS_DFEDTARU_0.30_PCT_DELTA20",
            }
        )
    return pd.DataFrame(output)


def build_payroll_wage_risks(observations: pd.DataFrame) -> pd.DataFrame:
    """Materialize P6.5 using only CPI releases public by each earnings release."""
    required = {"sensor_id", "observation_date", "available_at", "raw_value"}
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(f"Payroll/wage observations missing columns: {sorted(missing)}")
    working = observations.copy()
    working["available_at"] = pd.to_datetime(working["available_at"], utc=True)
    working["raw_value"] = pd.to_numeric(working["raw_value"], errors="coerce")
    working = working.dropna(subset=["observation_date", "available_at", "raw_value"])
    employment = working[working["sensor_id"].eq("P6.5_EMPLOYMENT")].drop_duplicates("observation_date", keep="last")
    wages = working[working["sensor_id"].eq("P6.5_WAGE")].drop_duplicates("observation_date", keep="last")
    payroll = employment.set_index("observation_date").join(
        wages.set_index("observation_date"), how="inner", lsuffix="_employment", rsuffix="_wage"
    ).sort_index(kind="mergesort")
    cpi = working[working["sensor_id"].eq("P4.7")].sort_values(
        ["observation_date", "available_at"], kind="mergesort"
    ).drop_duplicates("observation_date", keep="last").reset_index(drop=True)
    if payroll.empty or cpi.empty:
        return pd.DataFrame()
    output: list[dict[str, object]] = []
    stress_history: list[float | None] = []
    payroll_rows = {pd.Timestamp(observation_date).strftime("%Y-%m-%d"): row for observation_date, row in payroll.iterrows()}
    for observation_date in sorted(payroll_rows):
        row = payroll_rows[observation_date]
        decision_time = max(row["available_at_employment"], row["available_at_wage"])
        cpi_asof = cpi[cpi["available_at"] <= decision_time].reset_index(drop=True)
        prior_observation = (pd.Timestamp(observation_date) - pd.DateOffset(months=12)).strftime("%Y-%m-%d")
        if prior_observation not in payroll_rows:
            stress_history.append(None)
            continue
        cpi_latest = cpi_asof.iloc[-1]
        cpi_prior_observation = (pd.Timestamp(cpi_latest["observation_date"]) - pd.DateOffset(months=12)).strftime("%Y-%m-%d")
        cpi_prior = cpi_asof[cpi_asof["observation_date"].eq(cpi_prior_observation)]
        if cpi_prior.empty:
            stress_history.append(None)
            continue
        employee_yoy = row["raw_value_employment"] / payroll_rows[prior_observation]["raw_value_employment"] - 1.0
        wage_yoy = row["raw_value_wage"] / payroll_rows[prior_observation]["raw_value_wage"] - 1.0
        cpi_yoy = cpi_latest["raw_value"] / cpi_prior.iloc[-1]["raw_value"] - 1.0
        stress = -(0.50 * employee_yoy + 0.50 * (wage_yoy - cpi_yoy))
        stress_history.append(stress)
        value = _percentile(stress_history, "monthly")
        if value is None:
            continue
        cpi_time = cpi_latest["available_at"]
        output.append(
            {
                "sensor_id": "P6.5",
                "observation_date": pd.Timestamp(observation_date).strftime("%Y-%m-%d"),
                "available_at": max(decision_time, cpi_time).isoformat(),
                "raw_value": stress,
                "value": value,
                "series_id": "DGBAS_PAYROLL_REGULAR_WAGE_REAL_GROWTH",
                "source_id": "DGBAS_EARNINGS_CPI_RELEASE_OFFICIAL",
                "source_path_or_url": "component panels: DGBAS earnings, P4.7 CPI",
                "vintage": "public_final_monthly_components",
                "sensor_velocity_percentile": None,
                "percentile_mode": "monthly",
                "formula_id": "NEG_0.50_EMPLOYMENT_YOY_0.50_NOMINAL_REGULAR_WAGE_YOY_MINUS_CPI_YOY_ASOF",
            }
        )
    return pd.DataFrame(output)


def build_sloos_tightening_risks(observations: pd.DataFrame) -> pd.DataFrame:
    """Materialize frozen P2.4 only where both ALFRED first-release components exist."""
    required = {"sensor_id", "observation_date", "available_at", "raw_value"}
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(f"SLOOS observations missing columns: {sorted(missing)}")
    selected = observations[observations["sensor_id"].isin({"P2.4_DRTSCILM", "P2.4_DRTSCIS"})].copy()
    selected["available_at"] = pd.to_datetime(selected["available_at"], utc=True)
    selected["raw_value"] = pd.to_numeric(selected["raw_value"], errors="coerce")
    selected = selected.dropna(subset=["observation_date", "available_at", "raw_value"])
    components = {
        sensor_id: rows.sort_values(["observation_date", "available_at"], kind="mergesort")
        .drop_duplicates("observation_date", keep="last")
        .set_index("observation_date")
        for sensor_id, rows in selected.groupby("sensor_id", sort=True)
    }
    if set(components) != {"P2.4_DRTSCILM", "P2.4_DRTSCIS"}:
        return pd.DataFrame()
    joined = components["P2.4_DRTSCILM"][["raw_value", "available_at"]].join(
        components["P2.4_DRTSCIS"][["raw_value", "available_at"]],
        how="inner",
        lsuffix="_large_mid",
        rsuffix="_small",
    ).sort_index(kind="mergesort")
    history: list[float | None] = []
    output: list[dict[str, object]] = []
    for observation_date, row in joined.iterrows():
        raw_value = float((row["raw_value_large_mid"] + row["raw_value_small"]) / 2.0)
        history.append(raw_value)
        risk = _percentile(history, "quarterly")
        if risk is None:
            continue
        output.append(
            {
                "sensor_id": "P2.4",
                "observation_date": pd.Timestamp(observation_date).strftime("%Y-%m-%d"),
                "available_at": max(row["available_at_large_mid"], row["available_at_small"]).isoformat(),
                "raw_value": raw_value,
                "value": risk,
                "series_id": "MEAN_DRTSCILM_DRTSCIS",
                "source_id": "ALFRED_SLOOS_INITIAL_RELEASE",
                "source_path_or_url": "component panels: DRTSCILM,DRTSCIS",
                "vintage": "alfred_initial_release",
                "sensor_velocity_percentile": None,
                "percentile_mode": "quarterly",
                "formula_id": "MEAN_FIRST_RELEASE_DRTSCILM_DRTSCIS",
            }
        )
    return pd.DataFrame(output)


def _percentile(values: list[float | None], frequency: str = "daily") -> float | None:
    result = rolling_pit_percentile(values, frequency)
    return None if result.percentile is None else float(result.percentile)


def build_round2_sensor_risks(observations: pd.DataFrame) -> pd.DataFrame:
    reject_forbidden_input_columns(observations.columns)
    required = {
        "sensor_id",
        "observation_date",
        "available_at",
        "raw_value",
        "series_id",
        "source_id",
        "source_path_or_url",
        "vintage",
    }
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(f"Round 2 observations missing columns: {sorted(missing)}")
    output: list[dict[str, object]] = []
    for sensor_id, group in observations.groupby("sensor_id", sort=True):
        rows = group.copy()
        rows["available_at"] = pd.to_datetime(rows["available_at"], utc=True)
        rows["raw_value"] = pd.to_numeric(rows["raw_value"], errors="coerce")
        rows = rows.dropna(subset=["available_at", "raw_value"]).sort_values(
            ["available_at", "observation_date"], kind="mergesort"
        )
        raw = rows["raw_value"].astype(float).tolist()
        raw_formula: list[float | None] = []
        delta5: list[float | None] = []
        delta20: list[float | None] = []
        returns: list[float | None] = []
        formula_id = ""
        for index, value in enumerate(raw):
            d5 = value - raw[index - 5] if index >= 5 else None
            d20 = value - raw[index - 20] if index >= 20 else None
            delta5.append(d5)
            delta20.append(d20)
            log_return = math.log(value / raw[index - 1]) if index >= 1 and value > 0 and raw[index - 1] > 0 else None
            returns.append(log_return)
            risk: float | None
            if sensor_id == "P3.1":
                window = [item for item in returns[max(0, index - 19) : index + 1] if item is not None]
                realized_vol = float(pd.Series(window).std(ddof=1) * math.sqrt(252)) if len(window) == 20 else None
                raw_formula.append(realized_vol)
                risk = _percentile(raw_formula)
                formula_id = "STD20_TAIEX_LOG_RETURN_SQRT252"
            elif sensor_id == "P3.2":
                level_pct = _percentile(raw[: index + 1])
                v5_pct = _percentile(delta5[: index + 1])
                risk = 0.65 * level_pct + 0.35 * v5_pct if level_pct is not None and v5_pct is not None else None
                formula_id = "0.65_LEVEL_PCT_0.35_V5_PCT"
            elif sensor_id == "P3.3":
                raw_formula.append(value)
                risk = _percentile(raw_formula)
                formula_id = "VIX_OVER_VIX3M"
            elif sensor_id in {"P3.4", "P3.5"}:
                r1 = log_return
                r5 = math.log(value / raw[index - 5]) if index >= 5 and value > 0 and raw[index - 5] > 0 else None
                shock = 0.70 * max(0.0, -r1) + 0.30 * max(0.0, -r5 / math.sqrt(5)) if r1 is not None and r5 is not None else None
                raw_formula.append(shock)
                risk = _percentile(raw_formula)
                formula_id = "0.70_DOWNSIDE_R1_0.30_DOWNSIDE_R5_SQRT5"
            elif sensor_id == "P3.6":
                d5_log = math.log(value / raw[index - 5]) if index >= 5 and value > 0 and raw[index - 5] > 0 else None
                window = [item for item in returns[max(0, index - 19) : index + 1] if item is not None]
                vol20 = float(pd.Series(window).std(ddof=1)) if len(window) == 20 else None
                stress = 0.60 * abs(d5_log) + 0.40 * vol20 if d5_log is not None and vol20 is not None else None
                raw_formula.append(stress)
                risk = _percentile(raw_formula)
                formula_id = "0.60_ABS_D5_LOG_0.40_STD20_LOG"
            elif sensor_id == "P3.7":
                d1_log = log_return
                d5_log = math.log(value / raw[index - 5]) if index >= 5 and value > 0 and raw[index - 5] > 0 else None
                unwind = 0.65 * max(0.0, -d1_log) + 0.35 * max(0.0, -d5_log) if d1_log is not None and d5_log is not None else None
                raw_formula.append(unwind)
                risk = _percentile(raw_formula)
                formula_id = "0.65_YEN_STRENGTH_D1_0.35_YEN_STRENGTH_D5"
            elif sensor_id == "P4.3":
                level_pct = _percentile(raw[: index + 1])
                v20_pct = _percentile(delta20[: index + 1])
                risk = 0.70 * level_pct + 0.30 * v20_pct if level_pct is not None and v20_pct is not None else None
                formula_id = "0.70_LEVEL_PCT_0.30_V20_PCT"
            elif sensor_id == "P2.5":
                d5_log = -math.log(value / raw[index - 5]) if index >= 5 and value > 0 and raw[index - 5] > 0 else None
                d20_log = -math.log(value / raw[index - 20]) if index >= 20 and value > 0 and raw[index - 20] > 0 else None
                deleveraging = 0.70 * d5_log + 0.30 * d20_log if d5_log is not None and d20_log is not None else None
                raw_formula.append(deleveraging)
                risk = _percentile(raw_formula)
                formula_id = "0.70_NEG_D5_LOG_MARGIN_0.30_NEG_D20_LOG_MARGIN"
            elif sensor_id == "P2.6":
                median60 = float(pd.Series(raw[max(0, index - 59) : index + 1]).median()) if index >= 59 else None
                liquidity_stress = 0.60 * (value - median60) + 0.40 * d5 if median60 is not None and d5 is not None else None
                raw_formula.append(liquidity_stress)
                risk = _percentile(raw_formula)
                formula_id = "0.60_RATE_MINUS_MEDIAN60_0.40_DELTA5"
            elif sensor_id in {"P4.4a", "P4.6"}:
                d21 = value - raw[index - 21] if index >= 21 else None
                d63 = value - raw[index - 63] if index >= 63 else None
                tightening = 0.70 * d63 + 0.30 * d21 if d21 is not None and d63 is not None else None
                raw_formula.append(tightening)
                risk = _percentile(raw_formula)
                formula_id = "0.70_DELTA63_0.30_DELTA21"
            elif sensor_id == "P4.7":
                annualized_3m = (value / raw[index - 3]) ** 4 - 1.0 if index >= 3 and raw[index - 3] > 0 else None
                inflation_12m = value / raw[index - 12] - 1.0 if index >= 12 and raw[index - 12] > 0 else None
                inflation_spread = annualized_3m - inflation_12m if annualized_3m is not None and inflation_12m is not None else None
                raw_formula.append(inflation_spread)
                risk = _percentile(raw_formula, "monthly")
                formula_id = "ANNUALIZED_3M_CPI_INFLATION_MINUS_12M_CPI_INFLATION"
            elif sensor_id == "P6.4":
                delta3 = value - raw[index - 3] if index >= 3 else None
                unemployment_stress = 0.60 * value + 0.40 * delta3 if delta3 is not None else None
                raw_formula.append(unemployment_stress)
                risk = _percentile(raw_formula, "monthly")
                formula_id = "0.60_UNEMPLOYMENT_RATE_0.40_DELTA3M"
            elif sensor_id == "P6.2":
                yoy = value / raw[index - 12] - 1.0 if index >= 12 and raw[index - 12] > 0 else None
                prior_yoy = raw[index - 1] / raw[index - 13] - 1.0 if index >= 13 and raw[index - 13] > 0 else None
                delta1_yoy = yoy - prior_yoy if yoy is not None and prior_yoy is not None else None
                export_stress = -0.60 * yoy - 0.40 * delta1_yoy if yoy is not None and delta1_yoy is not None else None
                raw_formula.append(export_stress)
                risk = _percentile(raw_formula, "monthly")
                formula_id = "NEG_0.60_EXPORT_YOY_0.40_DELTA1M_EXPORT_YOY"
            else:
                continue
            source = rows.iloc[index]
            if risk is not None:
                output.append(
                    {
                        "sensor_id": sensor_id,
                        "available_at": source["available_at"].isoformat(),
                        "observation_date": source["observation_date"],
                        "series_id": source["series_id"],
                        "source_id": source["source_id"],
                        "source_path_or_url": source["source_path_or_url"],
                        "vintage": source["vintage"],
                        "raw_value": value,
                        "value": risk,
                        "sensor_velocity_percentile": _percentile(
                            delta5[: index + 1], "monthly" if sensor_id in {"P4.7", "P6.4"} else "daily"
                        ),
                        "percentile_mode": rolling_pit_percentile(
                            raw[: index + 1], "monthly" if sensor_id in {"P4.7", "P6.4"} else "daily"
                        ).mode,
                        "formula_id": formula_id,
                    }
                )
    return pd.DataFrame(output)
