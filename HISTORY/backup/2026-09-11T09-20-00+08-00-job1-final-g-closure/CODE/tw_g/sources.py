"""Official/public source adapters for TW-G source materialization round 2."""

from __future__ import annotations

import io
import json
import math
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
    normalized_dates = sorted({pd.Timestamp(value).strftime("%Y-%m-%d") for value in decision_dates})
    rows = []
    for sensor_id, values in formulas.items():
        history = []
        for index, value in enumerate(values):
            history.append(None if pd.isna(value) else float(value))
            risk = float(value) if sensor_id == "P1.5" else _percentile(history)
            available_at = _next_taiwan_session(frame.iloc[index]["observation_date"], normalized_dates)
            if risk is not None and available_at is not None:
                rows.append({"sensor_id": sensor_id, "available_at": available_at, "observation_date": frame.iloc[index]["observation_date"].strftime("%Y-%m-%d"), "series_id": "TAIEX_OHLC", "source_id": "TWSE_MI_5MINS_HIST_OFFICIAL", "source_path_or_url": "https://www.twse.com.tw/en/indicesReport/MI_5MINS_HIST", "vintage": "public_final_daily", "raw_value": float(value), "value": risk, "sensor_velocity_percentile": None, "percentile_mode": "daily", "formula_id": {"P1.1":"0.60_CLOSE_MINUS_MA200_ATR20_0.40_SLOPE20_MA200_ATR20", "P1.2":"0.65_CLOSE_MINUS_MA50_ATR20_0.35_SLOPE10_MA50_ATR20", "P1.3":"NEG_0.50_RETURN5_0.50_CLOSE_MINUS_MA20_ATR20", "P1.4":"NEG_CLOSE_OVER_ROLLING_HIGH252_PLUS_1", "P1.5":"0.65_PCT_DELTA5_DD_0.35_PCT_DELTA20_DD", "P1.16":"MAX_0_PREV_CLOSE_MINUS_OPEN_ATR20"}[sensor_id]})
    return pd.DataFrame(rows)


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
