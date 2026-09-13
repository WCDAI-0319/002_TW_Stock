"""PIT and freeze primitives for the isolated JOB54 information study."""
from __future__ import annotations

import pandas as pd


def reject_2026(dates: pd.Series) -> None:
    parsed = pd.to_datetime(dates, errors="raise")
    if (parsed >= pd.Timestamp("2026-01-01")).any():
        raise ValueError("2026 is a sealed holdout")


def available_on_next_decision(release_at: pd.Timestamp, decision_dates: pd.DatetimeIndex) -> pd.Timestamp:
    """Return the first decision date strictly after a documented release time."""
    dates = pd.DatetimeIndex(pd.to_datetime(decision_dates)).normalize().sort_values().unique()
    next_dates = dates[dates > pd.Timestamp(release_at).normalize()]
    if not len(next_dates):
        raise ValueError("no next decision session")
    return pd.Timestamp(next_dates[0])


def assert_candidate_freeze(rows: list[dict]) -> None:
    if len(rows) > 16:
        raise ValueError("candidate budget exceeded")
    counts = pd.Series([row["family"] for row in rows]).value_counts()
    if (counts > 4).any():
        raise ValueError("family candidate budget exceeded")


def assert_same_probe_hash(config_hashes: list[str]) -> None:
    if not config_hashes or len(set(config_hashes)) != 1:
        raise ValueError("all comparisons must use one frozen probe")


def assert_source_closure_ledger(rows: list[dict], frozen_ids: set[str]) -> None:
    """Require one terminal source/PIT classification for every frozen concept."""
    ids = [row.get("candidate_id") for row in rows]
    if len(ids) != len(set(ids)) or set(ids) != frozen_ids:
        raise ValueError("closure ledger must preserve the exact frozen candidate IDs")
    allowed = {"CERTIFIED", "HARD_BLOCKED", "NEED_USER"}
    if any(row.get("terminal_status") not in allowed for row in rows):
        raise ValueError("closure ledger contains a nonterminal classification")


def fit_train_standardizer(training: pd.Series) -> dict[str, float]:
    values = pd.to_numeric(training, errors="coerce").dropna()
    if values.empty:
        raise ValueError("empty training values")
    median = float(values.median())
    mad = float((values - median).abs().median())
    return {"median": median, "scale": mad * 1.4826 if mad > 1e-9 else max(float(values.std()), 1.0)}
