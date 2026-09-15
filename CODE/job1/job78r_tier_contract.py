"""Frozen tier contract and deterministic cross-lane resonance primitives."""

from __future__ import annotations

from bisect import bisect_left

import numpy as np
import pandas as pd


def build_tier_contract() -> pd.DataFrame:
    """Return the dispatch-prescribed, non-tuned Job1 tier assignments."""
    rows = [
        {"lane": "MONSTER50", "tier": "RADAR", "selector_id": "B_PARENT_REFERENCE", "role": "RADAR", "native_label": "next_open_plus50pct_within_20_code_sessions", "upstream_owner": "M50-B", "promotion_status": "RESEARCH_ONLY"},
        {"lane": "MONSTER50", "tier": "CORE", "selector_id": "B_SOFT_W0.5_S3.50", "role": "CORE", "native_label": "next_open_plus50pct_within_20_code_sessions", "upstream_owner": "M50-B", "promotion_status": "RESEARCH_ONLY"},
        {"lane": "MONSTER50", "tier": "HIGH_PRECISION", "selector_id": "NOT_ASSIGNED", "role": "NOT_ASSIGNED", "native_label": "next_open_plus50pct_within_20_code_sessions", "upstream_owner": "M50-B", "promotion_status": "RESEARCH_ONLY"},
        {"lane": "RAPID20", "tier": "RADAR", "selector_id": "D93_8_PARENT_UNCAPPED", "role": "RADAR", "native_label": "next_open_plus30pct_within_10_sessions", "upstream_owner": "D93-8", "promotion_status": "RESEARCH_ONLY"},
        {"lane": "RAPID20", "tier": "CORE", "selector_id": "REFINE_S_R0.450_V2.500_D36_ON", "role": "CORE", "native_label": "next_open_plus30pct_within_10_sessions", "upstream_owner": "D93-8", "promotion_status": "RESEARCH_ONLY"},
        {"lane": "RAPID20", "tier": "HIGH_PRECISION", "selector_id": "W_V2.100_R0.750_D36_ON", "role": "HIGH_PRECISION", "native_label": "next_open_plus30pct_within_10_sessions", "upstream_owner": "D93-8", "promotion_status": "RESEARCH_ONLY"},
    ]
    result = pd.DataFrame(rows)
    result["allowed_fields"] = result["lane"].map({
        "MONSTER50": "Frozen M50-B technical and industry-rank reference inputs; no Rapid20 fields.",
        "RAPID20": "ret60, ret10, ret20, vol20, vol5_20, rs20, and existing prior-year transforms only.",
    })
    return result


def resonance_links(left: pd.DataFrame, right: pd.DataFrame, sessions: pd.DatetimeIndex, *, window_sessions: int) -> pd.DataFrame:
    """Return distinct same-code event links within a symmetric market-session window."""
    if window_sessions < 0:
        raise ValueError("window_sessions must be nonnegative")
    left = _keys(left, "left")
    right = _keys(right, "right")
    calendar = pd.DatetimeIndex(pd.to_datetime(sessions, errors="raise")).normalize().unique().sort_values()
    positions = {date: position for position, date in enumerate(calendar)}
    left = left.loc[left.left_date.isin(positions)]
    right = right.loc[right.right_date.isin(positions)]
    records: list[dict[str, object]] = []
    for code, lhs in left.groupby("code", sort=True):
        rhs = right.loc[right.code.eq(code)].sort_values("right_date")
        right_dates = rhs.right_date.tolist()
        for event in lhs.itertuples(index=False):
            position = positions[event.left_date]
            start = bisect_left(right_dates, calendar[max(0, position - window_sessions)])
            for right_date in right_dates[start:]:
                distance = positions[right_date] - position
                if distance > window_sessions:
                    break
                if abs(distance) <= window_sessions:
                    records.append({"code": code, "left_date": event.left_date, "right_date": right_date, "session_distance": distance})
    return pd.DataFrame(records, columns=["code", "left_date", "right_date", "session_distance"]).drop_duplicates()


def within_lane_incremental(lane: str, radar_name: str, radar: pd.DataFrame, core_name: str, core: pd.DataFrame) -> dict[str, object]:
    """Quantify preserved and discarded unique candidate/positive keys without tuning."""
    radar_keys, radar_positive = _key_sets(radar)
    core_keys, core_positive = _key_sets(core)
    return {
        "lane": lane,
        "from_tier": radar_name,
        "to_tier": core_name,
        "radar_candidate_count": len(radar_keys),
        "core_retained_candidates": len(core_keys),
        "radar_discarded_candidates": len(radar_keys - core_keys),
        "core_retained_positive_count": len(core_positive),
        "radar_discarded_positive_count": len(radar_positive - core_positive),
        "core_incremental_positive_count": len(core_positive - radar_positive),
    }


def _keys(frame: pd.DataFrame, side: str) -> pd.DataFrame:
    required = {"date", "code"}
    if missing := sorted(required - set(frame.columns)):
        raise ValueError(f"{side} rows missing columns: {missing}")
    result = frame[["date", "code"]].copy()
    result["date"] = pd.to_datetime(result.date, errors="raise").dt.normalize()
    if result.date.dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from resonance diagnostics")
    result["code"] = result.code.astype(str).str.zfill(4)
    return result.rename(columns={"date": f"{side}_date"}).drop_duplicates()


def _key_sets(frame: pd.DataFrame) -> tuple[set[tuple[pd.Timestamp, str]], set[tuple[pd.Timestamp, str]]]:
    rows = _keys(frame, "item").rename(columns={"item_date": "date"})
    keys = set(map(tuple, rows[["date", "code"]].itertuples(index=False, name=None)))
    positive = set()
    if "positive" in frame.columns:
        labeled = frame[["date", "code", "positive"]].copy()
        labeled["date"] = pd.to_datetime(labeled.date, errors="raise").dt.normalize()
        labeled["code"] = labeled.code.astype(str).str.zfill(4)
        positive = set(map(tuple, labeled.loc[labeled.positive.fillna(False).astype(bool), ["date", "code"]].itertuples(index=False, name=None)))
    return keys, positive
