"""Isolated, causal utilities for JOB52 G4 candidate research.

The module deliberately has no dependency on the production TW-G engine.
"""
from __future__ import annotations

import pandas as pd


def assert_research_dates(dates: pd.Series) -> None:
    """Reject the locked 2026 holdout and malformed decision dates."""
    parsed = pd.to_datetime(dates, errors="raise")
    if (parsed >= pd.Timestamp("2026-01-01")).any():
        raise ValueError("2026 outcomes are locked")


def causal_features(frame: pd.DataFrame, columns: list[str], window: int = 20) -> pd.DataFrame:
    """Return only contemporaneous and trailing transformations of feature columns."""
    if window < 1:
        raise ValueError("window must be positive")
    result = frame.copy()
    for column in columns:
        values = pd.to_numeric(result[column], errors="coerce")
        result[f"{column}_delta_{window}"] = values - values.shift(window)
        result[f"{column}_mean_{window}"] = values.rolling(window, min_periods=1).mean()
    return result


def fit_warning_threshold(training_scores: pd.Series, quantile: float = 0.1) -> float:
    """Fit a high-hazard threshold only from a training score series."""
    if not 0 <= quantile <= 1:
        raise ValueError("quantile must be in [0, 1]")
    values = pd.to_numeric(training_scores, errors="coerce").dropna()
    if values.empty:
        raise ValueError("training scores are empty")
    return float(values.quantile(quantile))


def safety_band(score: float) -> str:
    """Map a continuous 0--100 safety score into downstream-safe bands."""
    if not 0 <= float(score) <= 100:
        raise ValueError("safety score must be in [0, 100]")
    if score >= 80:
        return "G"
    if score >= 60:
        return "Y"
    if score >= 40:
        return "O"
    return "R"
