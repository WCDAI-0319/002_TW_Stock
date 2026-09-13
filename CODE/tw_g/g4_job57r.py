"""Single, bounded B1-derived challenger primitives for JOB57R research."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from CODE.tw_g.g4_safety import assert_research_dates, fit_warning_threshold
from CODE.tw_g.g4_research import spearman_correlation


LEGACY_COLUMNS = {"g_state", "current_cap", "pressure_red", "TAIEX close", "event peak/trough"}
LABEL_COLUMNS = ("dd20", "dd60", "dd120")


@dataclass(frozen=True)
class ChallengerConfig:
    candidate_id: str
    ridge_lambda_grid: tuple[float, ...]
    warning_quantile: float = 0.10


def validate_single_challenger(configs: list[ChallengerConfig]) -> ChallengerConfig:
    if len(configs) != 1:
        raise ValueError("JOB57R permits exactly one challenger")
    config = configs[0]
    if not config.candidate_id or not config.ridge_lambda_grid or any(value <= 0 for value in config.ridge_lambda_grid):
        raise ValueError("challenger configuration is invalid")
    if tuple(sorted(set(config.ridge_lambda_grid))) != config.ridge_lambda_grid:
        raise ValueError("ridge lambda grid must be unique and ordered")
    if config.warning_quantile != 0.10:
        raise ValueError("JOB57R preserves B1's training-only warning quantile")
    return config


def _assert_frame_contract(frame: pd.DataFrame, features: tuple[str, ...]) -> None:
    if LEGACY_COLUMNS.intersection(frame.columns):
        raise ValueError("legacy decision outputs are not challenger inputs")
    if "decision_date" in frame:
        assert_research_dates(frame["decision_date"])
    missing = set(features) - set(frame.columns)
    if missing:
        raise ValueError(f"missing features: {sorted(missing)}")
    missing_labels = set(LABEL_COLUMNS) - set(frame.columns)
    if missing_labels:
        raise ValueError(f"missing labels: {sorted(missing_labels)}")


def _standardize_training(train: pd.DataFrame, test: pd.DataFrame, features: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]:
    train_values, test_values = [], []
    for feature in features:
        series = pd.to_numeric(train[feature], errors="coerce")
        median = float(series.median()) if series.notna().any() else 0.0
        mad = float((series - median).abs().median()) if series.notna().any() else 0.0
        scale = mad * 1.4826 if mad > 1e-9 else max(float(series.std()), 1.0)
        train_values.append(((series.fillna(median) - median) / scale).to_numpy(dtype=float))
        other = pd.to_numeric(test[feature], errors="coerce").fillna(median)
        test_values.append(((other - median) / scale).to_numpy(dtype=float))
    return np.column_stack(train_values), np.column_stack(test_values)


def fit_challenger_fold(train: pd.DataFrame, test: pd.DataFrame, features: tuple[str, ...], config: ChallengerConfig, ridge_lambda: float) -> dict:
    """Fit B1-equivalent weighted ridge only on train, then score a later fold."""
    validate_single_challenger([config])
    if ridge_lambda not in config.ridge_lambda_grid:
        raise ValueError("ridge lambda is outside frozen challenger grid")
    _assert_frame_contract(train, features)
    _assert_frame_contract(test, features)
    usable = train.dropna(subset=list(LABEL_COLUMNS))
    if len(usable) < max(3, len(features)):
        raise ValueError("insufficient complete training labels")
    x_train, x_test = _standardize_training(train, test, features)
    usable_positions = train.index.get_indexer(usable.index)
    target = -usable.loc[:, list(LABEL_COLUMNS)].mean(axis=1).to_numpy(dtype=float)
    intercept = float(target.mean())
    x_usable = x_train[usable_positions]
    weights = np.linalg.solve(x_usable.T @ x_usable + ridge_lambda * np.eye(len(features)), x_usable.T @ (target - intercept))
    train_hazard = x_train @ weights + intercept
    test_hazard = x_test @ weights + intercept
    reference = np.sort(train_hazard)
    train_safety = 100.0 * (1.0 - np.searchsorted(reference, train_hazard, side="right") / len(reference))
    test_safety = np.clip(100.0 * (1.0 - np.searchsorted(reference, test_hazard, side="right") / len(reference)), 0.0, 100.0)
    return {
        "weights": weights,
        "intercept": intercept,
        "ridge_lambda": ridge_lambda,
        "train_safety": train_safety,
        "test_safety": test_safety,
        "warning_threshold": fit_warning_threshold(pd.Series(train_safety), config.warning_quantile),
    }


def choose_ridge_lambda(outer_training: pd.DataFrame, features: tuple[str, ...], config: ChallengerConfig) -> float:
    """Select the sole tunable axis using the latest strictly earlier inner year."""
    validate_single_challenger([config])
    _assert_frame_contract(outer_training, features)
    dated = outer_training.copy()
    dated["decision_date"] = pd.to_datetime(dated["decision_date"])
    validation_year = int(dated["decision_date"].dt.year.max())
    validation = dated.loc[dated["decision_date"].dt.year == validation_year]
    inner_training = dated.loc[dated["decision_date"].dt.year < validation_year]
    if validation.empty or len(inner_training.dropna(subset=list(LABEL_COLUMNS))) < max(3, len(features)):
        raise ValueError("inner selection requires a strictly earlier labeled training period")
    scored = []
    for ridge_lambda in config.ridge_lambda_grid:
        fitted = fit_challenger_fold(inner_training, validation, features, config, ridge_lambda)
        correlations = []
        for label in LABEL_COLUMNS:
            correlation = spearman_correlation(pd.Series(fitted["test_safety"]), validation[label])
            correlations.append(correlation if np.isfinite(correlation) else -1.0)
        scored.append((float(np.average(correlations, weights=(0.6, 0.3, 0.1))), -ridge_lambda, ridge_lambda))
    return float(max(scored)[2])
