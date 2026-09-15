"""Rapid20-only Select/Entry research primitives for JOB77R.

The module deliberately keeps the native research outcome separate from rule
construction.  It has no portfolio, exit, Monster50, or 2026 path.
"""

from __future__ import annotations

from collections.abc import Iterable
from bisect import bisect_left

import numpy as np
import pandas as pd


NATIVE_LABEL = "next_open_to_plus30pct_within_10_sessions"


def build_native_labels(market_rows: pd.DataFrame) -> pd.DataFrame:
    """Attach the frozen Rapid20 next-open/+30%/10-session research label."""
    required = {"date", "code", "open", "high", "ca_quarantine_clean"}
    missing = sorted(required - set(market_rows.columns))
    if missing:
        raise ValueError(f"market rows missing columns: {missing}")
    rows = market_rows.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise").dt.normalize()
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from Rapid20 labels")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    for column in ("open", "high"):
        rows[column] = pd.to_numeric(rows[column], errors="coerce")
    rows = rows.sort_values(["code", "date"], kind="mergesort").reset_index(drop=True)
    if rows.duplicated(["code", "date"]).any():
        raise ValueError("Rapid20 labels require unique code/date rows")
    grouped = rows.groupby("code", sort=False, group_keys=False)
    rows["entry_open_next"] = grouped["open"].shift(-1)
    rows["future_high_10"] = grouped["high"].transform(_next_ten_high)
    rows["native_label_eligible"] = rows["entry_open_next"].gt(0) & rows["future_high_10"].notna()
    rows["label_hit_30pct_10bd"] = rows["native_label_eligible"] & rows["future_high_10"].ge(rows["entry_open_next"] * 1.30)
    # Vectorise the first-hit lookup over the ten permitted future sessions;
    # this avoids a Python loop over every historical signal row.
    first_hits = pd.Series(np.nan, index=rows.index, dtype=float)
    for session in range(1, 11):
        hit = grouped["high"].shift(-session).ge(rows["entry_open_next"] * 1.30) & first_hits.isna()
        first_hits.loc[hit] = session
    rows["first30_session"] = first_hits.astype("Float64")
    rows.loc[~rows["label_hit_30pct_10bd"], "first30_session"] = pd.NA
    return rows


def _next_ten_high(high: pd.Series) -> pd.Series:
    # At d, shift(-1) exposes d+1 first; reverse rolling max then covers d+1..d+10.
    shifted = high.shift(-1)
    return shifted.iloc[::-1].rolling(10, min_periods=10).max().iloc[::-1]


def _first_hit_session(frame: pd.DataFrame) -> pd.Series:
    opens = pd.to_numeric(frame["open"], errors="coerce").to_numpy(dtype=float)
    highs = pd.to_numeric(frame["high"], errors="coerce").to_numpy(dtype=float)
    result = np.full(len(frame), np.nan)
    for index in range(len(frame)):
        if index + 10 >= len(frame) or not np.isfinite(opens[index + 1]) or opens[index + 1] <= 0:
            continue
        window = highs[index + 1 : index + 11]
        hits = np.flatnonzero(window >= opens[index + 1] * 1.30)
        if len(hits):
            result[index] = int(hits[0] + 1)
    return pd.Series(result, index=frame.index, dtype="Float64")


def cluster_rapid_episodes(
    positives: pd.DataFrame,
    session_calendar: Iterable[object],
    *,
    merge_gap_sessions: int,
) -> pd.DataFrame:
    """Cluster same-code positive dates using market-session, not calendar-day, gaps."""
    if merge_gap_sessions < 0:
        raise ValueError("merge_gap_sessions must be nonnegative")
    required = {"date", "code"}
    if missing := sorted(required - set(positives.columns)):
        raise ValueError(f"positive rows missing columns: {missing}")
    sessions = pd.DatetimeIndex(pd.to_datetime(list(session_calendar), errors="raise")).normalize().unique().sort_values()
    positions = {date: position for position, date in enumerate(sessions)}
    rows = positives[["date", "code"]].copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise").dt.normalize()
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows = rows.loc[rows["date"].isin(positions)].drop_duplicates().sort_values(["code", "date"], kind="mergesort")
    records: list[dict[str, object]] = []
    for code, frame in rows.groupby("code", sort=True):
        episode_start: pd.Timestamp | None = None
        previous: pd.Timestamp | None = None
        ordinal = 0
        for date in frame["date"]:
            if previous is None or positions[date] - positions[previous] - 1 > merge_gap_sessions:
                if previous is not None:
                    records.append({"code": code, "episode_id": f"{code}:{ordinal}", "episode_start": episode_start, "episode_end": previous, "merge_gap_sessions": merge_gap_sessions})
                ordinal += 1
                episode_start = date
            previous = date
        if previous is not None:
            records.append({"code": code, "episode_id": f"{code}:{ordinal}", "episode_start": episode_start, "episode_end": previous, "merge_gap_sessions": merge_gap_sessions})
    return pd.DataFrame(records, columns=["code", "episode_id", "episode_start", "episode_end", "merge_gap_sessions"])


def evaluate_selector(
    selector: str,
    selected: pd.DataFrame,
    labels: pd.DataFrame,
    episodes_gap0: pd.DataFrame,
) -> tuple[dict[str, object], pd.DataFrame]:
    """Evaluate an uncapped selected stream against frozen native labels."""
    required = {"date", "code"}
    if missing := sorted(required - set(selected.columns)):
        raise ValueError(f"selected rows missing columns: {missing}")
    label_required = {"date", "code", "ca_quarantine_clean", "native_label_eligible", "label_hit_30pct_10bd", "first30_session"}
    if missing := sorted(label_required - set(labels.columns)):
        raise ValueError(f"labels missing columns: {missing}")
    # Evaluation owns outcome/CA columns; selector streams may carry technical
    # diagnostics with identically named inputs, so constrain this join to keys.
    chosen = selected[["date", "code"]].copy()
    chosen["date"] = pd.to_datetime(chosen["date"], errors="raise").dt.normalize()
    chosen["code"] = chosen["code"].astype(str).str.zfill(4)
    if chosen.duplicated(["date", "code"]).any():
        raise ValueError("selector stream must deduplicate date/code before evaluation")
    label_columns = list(label_required)
    labeled = chosen.merge(labels[label_columns], on=["date", "code"], how="left", validate="one_to_one")
    labeled["ca_admissible"] = labeled["ca_quarantine_clean"].fillna(False).astype(bool) & labeled["native_label_eligible"].fillna(False).astype(bool)
    labeled["positive"] = labeled["ca_admissible"] & labeled["label_hit_30pct_10bd"].fillna(False).astype(bool)
    admissible = labeled.loc[labeled["ca_admissible"]]
    positives = labeled.loc[labeled["positive"]]
    universe = labels.loc[
        labels["ca_quarantine_clean"].fillna(False).astype(bool)
        & labels["native_label_eligible"].fillna(False).astype(bool)
        & labels["label_hit_30pct_10bd"].fillna(False).astype(bool),
        ["date", "code"],
    ].drop_duplicates()
    selected_positive_keys = set(map(tuple, positives[["date", "code"]].itertuples(index=False, name=None)))
    universe_keys = set(map(tuple, universe.itertuples(index=False, name=None)))
    hit_episodes = episode_hits(selected_positive_keys, episodes_gap0)
    code_counts = admissible["code"].value_counts()
    return {
        "selector": selector,
        "eligible_candidate_count": int(len(labeled)),
        "candidate_days": int(labeled["date"].nunique()),
        "ca_admissible_candidate_count": int(len(admissible)),
        "positive_count": int(len(positives)),
        "precision": float(len(positives) / len(admissible)) if len(admissible) else np.nan,
        "date_code_recall": float(len(selected_positive_keys) / len(universe_keys)) if universe_keys else np.nan,
        "unique_positive_codes": int(positives["code"].nunique()),
        "positive_code_share_max": float(positives["code"].value_counts(normalize=True).max()) if len(positives) else np.nan,
        "years_with_positive": int(positives["date"].dt.year.nunique()),
        "episode_count_gap0": int(len(episodes_gap0)),
        "episodes_hit_gap0": int(hit_episodes),
        "episode_recall_gap0": float(hit_episodes / len(episodes_gap0)) if len(episodes_gap0) else np.nan,
        "duplicate_hit_multiplier_gap0": float(len(positives) / hit_episodes) if hit_episodes else np.nan,
        "lead_time_p50": float(positives["first30_session"].median()) if len(positives) else np.nan,
        "lead_time_p90": float(positives["first30_session"].quantile(0.90)) if len(positives) else np.nan,
        "max_candidate_code_share": float(code_counts.div(len(admissible)).max()) if len(admissible) else np.nan,
    }, labeled


def episode_hits(selected_positive_keys: set[tuple[object, object]], episodes: pd.DataFrame) -> int:
    if episodes.empty or not selected_positive_keys:
        return 0
    dates_by_code: dict[str, list[pd.Timestamp]] = {}
    for date, code in selected_positive_keys:
        dates_by_code.setdefault(str(code).zfill(4), []).append(pd.Timestamp(date))
    for dates in dates_by_code.values():
        dates.sort()
    hits = 0
    for episode in episodes.itertuples(index=False):
        dates = dates_by_code.get(str(episode.code).zfill(4), [])
        position = bisect_left(dates, pd.Timestamp(episode.episode_start))
        if position < len(dates) and dates[position] <= pd.Timestamp(episode.episode_end):
            hits += 1
    return hits


def d36_exclusion_mask(rows: pd.DataFrame) -> pd.Series:
    """The five exact Rapid20 D35/D36 exclusion clauses, preserved as diagnostic evidence."""
    return (
        (rows["ret10"] >= 0.826013531) & (rows["vol5_20"] >= 2.24402608)
        | (rows["vol20"] >= 0.068297376) & (rows["vol5_20"] >= 2.32529475)
        | (rows["vol5_20"] >= 2.63822405) & (rows["rs20"] >= 0.912844136)
        | (rows["ret60"] <= 0.7512799) & (rows["vol20"] >= 0.068297376)
        | (rows["ret60"] <= 1.127971075) & (rows["rs20"] >= 1.066445085)
    )
