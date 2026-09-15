"""Pure, auditable calculations for the frozen JOB81R alpha-strength audit."""

from __future__ import annotations

import math

import pandas as pd


def alpha_metrics(selected: pd.DataFrame, denominator: pd.DataFrame, *, comparison_id: str) -> dict[str, object]:
    """Return selected-versus-denominator strength metrics on exact date/code keys."""
    required = {"date", "code", "positive"}
    for name, frame in (("selected", selected), ("denominator", denominator)):
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f"{name} missing columns: {missing}")
    chosen = selected.copy()
    base = denominator.copy()
    for frame in (chosen, base):
        frame["date"] = pd.to_datetime(frame["date"], errors="raise")
        frame["code"] = frame["code"].astype(str).str.zfill(4)
        frame["positive"] = frame["positive"].fillna(False).astype(bool)
        if frame.date.dt.year.gt(2025).any():
            raise ValueError("2026 and later rows are sealed from JOB81R alpha audit")
        if frame.duplicated(["date", "code"]).any():
            raise ValueError(f"{name} contains duplicate date/code keys")
    base_keys = pd.MultiIndex.from_frame(base[["date", "code"]])
    chosen_keys = pd.MultiIndex.from_frame(chosen[["date", "code"]])
    if not chosen_keys.isin(base_keys).all():
        raise ValueError("selected keys are not a subset of denominator keys")
    selected_count = len(chosen)
    denominator_count = len(base)
    selected_positive_count = int(chosen.positive.sum())
    denominator_positive_count = int(base.positive.sum())
    precision = selected_positive_count / selected_count if selected_count else math.nan
    prevalence = denominator_positive_count / denominator_count if denominator_count else math.nan
    selection_rate = selected_count / denominator_count if denominator_count else math.nan
    recall = selected_positive_count / denominator_positive_count if denominator_positive_count else math.nan
    relative_lift = precision / prevalence if prevalence else math.nan
    odds_ratio = (
        (precision / (1 - precision)) / (prevalence / (1 - prevalence))
        if 0 < precision < 1 and 0 < prevalence < 1
        else math.nan
    )
    return {
        "comparison_id": comparison_id,
        "selected_count": selected_count,
        "selected_positive_count": selected_positive_count,
        "denominator_count": denominator_count,
        "denominator_positive_count": denominator_positive_count,
        "precision": precision,
        "baseline_prevalence": prevalence,
        "absolute_lift": precision - prevalence if not math.isnan(precision) and not math.isnan(prevalence) else math.nan,
        "relative_lift": relative_lift,
        "odds_ratio": odds_ratio,
        "positive_recall": recall,
        "selection_rate": selection_rate,
        "information_concentration": recall / selection_rate if selection_rate and not math.isnan(recall) else math.nan,
    }


def window_links(left: pd.DataFrame, right: pd.DataFrame, sessions: pd.DatetimeIndex, *, window_sessions: int) -> pd.DataFrame:
    """Join frozen lane memberships by code within an exact trading-session window."""
    if window_sessions < 0:
        raise ValueError("window_sessions must be non-negative")
    required = {"date", "code", "positive"}
    for name, frame in (("left", left), ("right", right)):
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f"{name} missing columns: {missing}")
    calendar = pd.DatetimeIndex(pd.to_datetime(sessions, errors="raise")).drop_duplicates().sort_values()
    if not len(calendar):
        raise ValueError("sessions cannot be empty")
    left_rows = left[["date", "code", "positive"]].copy()
    right_rows = right[["date", "code", "positive"]].copy()
    for frame in (left_rows, right_rows):
        frame["date"] = pd.to_datetime(frame["date"], errors="raise")
        frame["code"] = frame["code"].astype(str).str.zfill(4)
        frame["positive"] = frame["positive"].fillna(False).astype(bool)
        if frame.date.dt.year.gt(2025).any():
            raise ValueError("2026 and later rows are sealed from JOB81R alpha audit")
    position = pd.Series(range(len(calendar)), index=calendar)
    right_rows["_position"] = right_rows.date.map(position)
    right_rows = right_rows.dropna(subset=["_position"]).copy()
    right_rows["_position"] = right_rows["_position"].astype(int)
    expanded = []
    for offset in range(-window_sessions, window_sessions + 1):
        part = right_rows.copy()
        part["_target_position"] = part._position + offset
        part = part.loc[part._target_position.between(0, len(calendar) - 1)]
        part["left_date"] = calendar.take(part._target_position.astype(int)).to_numpy()
        expanded.append(part)
    candidates = pd.concat(expanded, ignore_index=True) if expanded else right_rows.iloc[0:0].copy()
    links = left_rows.rename(columns={"date": "left_date", "positive": "left_positive"}).merge(
        candidates.rename(columns={"date": "right_date", "positive": "right_positive"})[
            ["left_date", "right_date", "code", "right_positive"]
        ],
        on=["left_date", "code"],
        how="inner",
        validate="one_to_many",
    )
    return links.sort_values(["left_date", "right_date", "code"], ignore_index=True)


def positive_universe_metrics(selected: pd.DataFrame, *, positive_universe_count: int, comparison_id: str) -> dict[str, object]:
    """Describe a selector when only the global positive universe, not negatives, was materialized."""
    if positive_universe_count < 0:
        raise ValueError("positive_universe_count must be non-negative")
    required = {"date", "code", "positive"}
    missing = sorted(required - set(selected.columns))
    if missing:
        raise ValueError(f"selected missing columns: {missing}")
    chosen = selected.copy()
    chosen["date"] = pd.to_datetime(chosen["date"], errors="raise")
    if chosen.date.dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from JOB81R alpha audit")
    chosen["positive"] = chosen["positive"].fillna(False).astype(bool)
    selected_count = len(chosen)
    selected_positive_count = int(chosen.positive.sum())
    return {
        "comparison_id": comparison_id,
        "selected_count": selected_count,
        "selected_positive_count": selected_positive_count,
        "denominator_count": positive_universe_count,
        "denominator_positive_count": positive_universe_count,
        "precision": selected_positive_count / selected_count if selected_count else math.nan,
        "baseline_prevalence": math.nan,
        "absolute_lift": math.nan,
        "relative_lift": math.nan,
        "odds_ratio": math.nan,
        "positive_recall": selected_positive_count / positive_universe_count if positive_universe_count else math.nan,
        "selection_rate": math.nan,
        "information_concentration": math.nan,
    }


def canonical_cross_lane_rows(summary: pd.DataFrame) -> pd.DataFrame:
    """Expand JOB78's canonical native-outcome summary without changing its weighting."""
    required = {
        "pairing", "window_sessions", "link_count", "distinct_codes", "m50_native_precision",
        "rapid_native_precision", "m50_standalone_precision", "rapid_standalone_precision",
    }
    missing = sorted(required - set(summary.columns))
    if missing:
        raise ValueError(f"cross-lane summary missing columns: {missing}")
    rows = []
    for item in summary.to_dict(orient="records"):
        for lane, co_signal, standalone in (
            ("MONSTER50", item["m50_native_precision"], item["m50_standalone_precision"]),
            ("RAPID20", item["rapid_native_precision"], item["rapid_standalone_precision"]),
        ):
            rows.append({
                "pairing": item["pairing"], "window_sessions": item["window_sessions"], "outcome_lane": lane,
                "link_count": item["link_count"], "distinct_codes": item["distinct_codes"],
                "co_signal_precision": co_signal, "standalone_precision": standalone,
                "absolute_lift": co_signal - standalone,
                "relative_lift": co_signal / standalone if standalone else math.nan,
                "comparability": "CONDITIONALLY_COMPARABLE_NATIVE_LABELS_REPORTED_SEPARATELY",
                "aggregate_source": "JOB78R_MATERIALIZED_UNIQUE_PARTICIPANT_SUMMARY",
            })
    return pd.DataFrame(rows)
