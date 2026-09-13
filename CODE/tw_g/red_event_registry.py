"""Isolated JOB47/JOB48 close-label research utilities; never imported by the champion engine."""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import pandas as pd


def build_drawdown_events(dates, closes, correction_threshold=0.10, major_threshold=0.15, severe_threshold=0.20):
    if len(dates) != len(closes):
        raise ValueError("dates/closes length mismatch")
    events, peak, open_event = [], None, None
    for date, close in zip(dates, closes):
        close = float(close)
        if close <= 0:
            raise ValueError("nonpositive close")
        if peak is None or (open_event is None and close > peak[1]):
            peak = (date, close)
        dd = 1 - close / peak[1]
        if open_event is None and dd >= correction_threshold:
            open_event = {"event_id": f"E{len(events)+1:03d}", "peak_date": peak[0], "peak_close": peak[1], "threshold10_date": date, "trough_date": date, "trough_close": close}
        if open_event is not None:
            if close < open_event["trough_close"]:
                open_event.update(trough_date=date, trough_close=close)
            if close >= open_event["peak_close"]:
                open_event["recovery_date"] = date
                events.append(_finish(open_event, major_threshold, severe_threshold))
                open_event, peak = None, (date, close)
    if open_event is not None:
        open_event["recovery_date"] = None
        events.append(_finish(open_event, major_threshold, severe_threshold))
    return events


def _finish(event, major, severe):
    event = dict(event)
    event["max_drawdown"] = 1 - event["trough_close"] / event["peak_close"]
    event["severity"] = "SEVERE_20_PLUS" if event["max_drawdown"] >= severe else "MAJOR_15_20" if event["max_drawdown"] >= major else "CORRECTION_10_15"
    return event


def build_forward_labels(dates, closes, horizons=(5, 20, 60)):
    frame = pd.DataFrame({"observation_date": list(dates), "close": list(map(float, closes))})
    for horizon in horizons:
        future = frame["close"].shift(-horizon)
        mins = [frame["close"].iloc[i+1:i+horizon+1].min() if i+horizon < len(frame) else float("nan") for i in range(len(frame))]
        frame[f"forward_return_{horizon}"] = future / frame["close"] - 1
        frame[f"forward_max_drawdown_{horizon}"] = pd.Series(mins) / frame["close"] - 1
    return frame


def materialize_twse_close(raw_dir: Path) -> pd.DataFrame:
    rows=[]
    for path in sorted(raw_dir.glob("*.json")):
        data=json.loads(path.read_text(encoding="utf-8"))
        if data.get("stat") != "OK": raise ValueError(f"bad TWSE response {path.name}")
        for row in data["data"]:
            rows.append((pd.Timestamp(row[0].replace("/", "-")), float(row[4].replace(",", "")), path.name))
    out=pd.DataFrame(rows, columns=["observation_date","close","raw_file"]).drop_duplicates("observation_date").sort_values("observation_date")
    if out.observation_date.duplicated().any() or (out.close<=0).any() or out.observation_date.max() > pd.Timestamp("2025-12-31"): raise ValueError("close panel validation failed")
    out["available_at"]=(out.observation_date + pd.offsets.BDay(1)).dt.strftime("%Y-%m-%dT09:00:00+08:00")
    out["source_id"]="TWSE_MI_5MINS_HIST_OFFICIAL"; out["source_tier"]="A"; out["units"]="TAIEX index points"; out["vintage"]="historical endpoint final values; labels only"
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
