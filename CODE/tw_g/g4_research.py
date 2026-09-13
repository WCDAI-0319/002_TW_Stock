"""Research-only G4 feature and warning evaluation primitives for JOB52.

This module is deliberately isolated from the canonical engine and consumes no
legacy G3 state/output column as a feature.
"""
from __future__ import annotations

import pandas as pd

from CODE.tw_g.g4_safety import assert_research_dates, causal_features


POOL_IDS = (1, 2, 3, 4, 6)
LEGACY_OUTPUT_COLUMNS = {
    "g_state", "current_cap", "stress_breadth", "pressure", "orange_route_a",
    "orange_route_b", "orange_route_c", "pressure_red", "cross_pool_fast_red_a",
    "cross_pool_fast_red_b", "single_pool_collapse_red", "catastrophic_red",
    "recovery_wave_1", "recovery_wave_2",
}


def spearman_correlation(left: pd.Series, right: pd.Series) -> float:
    """Compute Spearman correlation without an optional SciPy dependency."""
    paired = pd.concat([left, right], axis=1).dropna()
    if len(paired) < 2:
        return float("nan")
    return float(paired.iloc[:, 0].rank(method="average").corr(paired.iloc[:, 1].rank(method="average")))


def ablate_feature_family(frame: pd.DataFrame, columns: list[str] | tuple[str, ...]) -> pd.DataFrame:
    """Remove a feature family as float missing values for train-only imputation."""
    result = frame.copy()
    for column in columns:
        result[column] = pd.Series(float("nan"), index=result.index, dtype="float64")
    return result


def build_feature_frame(ledger: pd.DataFrame) -> pd.DataFrame:
    """Build the frozen, causal G4 feature interface from decision-day inputs."""
    if "decision_date" not in ledger:
        raise ValueError("ledger lacks decision_date")
    assert_research_dates(ledger["decision_date"])
    result = pd.DataFrame({"decision_date": pd.to_datetime(ledger["decision_date"])})
    risk_columns = [f"p{pool}_risk" for pool in POOL_IDS if f"p{pool}_risk" in ledger]
    if not risk_columns:
        raise ValueError("ledger lacks permitted pool risk columns")
    risks = ledger[risk_columns].apply(pd.to_numeric, errors="coerce")
    result["risk_mean"] = risks.mean(axis=1)
    result["risk_dispersion"] = risks.std(axis=1, ddof=0)
    result["risk_max"] = risks.max(axis=1)
    result["active_pool_count"] = risks.notna().sum(axis=1)

    coverage_columns = [f"p{pool}_valid_weight_coverage" for pool in POOL_IDS if f"p{pool}_valid_weight_coverage" in ledger]
    result["coverage_mean"] = ledger[coverage_columns].apply(pd.to_numeric, errors="coerce").mean(axis=1) if coverage_columns else float("nan")
    velocity_columns = [f"p{pool}_velocity_percentile" for pool in POOL_IDS if f"p{pool}_velocity_percentile" in ledger]
    result["velocity_median"] = ledger[velocity_columns].apply(pd.to_numeric, errors="coerce").median(axis=1) if velocity_columns else float("nan")
    acceleration_columns = [f"p{pool}_acceleration_on" for pool in POOL_IDS if f"p{pool}_acceleration_on" in ledger]
    if acceleration_columns:
        result["acceleration_breadth"] = ledger[acceleration_columns].replace({True: 1.0, False: 0.0}).apply(pd.to_numeric, errors="coerce").mean(axis=1)
    else:
        result["acceleration_breadth"] = float("nan")
    return causal_features(result, ["risk_mean", "risk_dispersion", "risk_max", "coverage_mean", "velocity_median", "acceleration_breadth"], window=20)


def evaluate_event_warning(warnings: pd.Series, event: dict, test_year: int, horizon: int = 20) -> dict:
    """Score only warning dates that belong to the declared chronological fold."""
    indexed = warnings.copy()
    indexed.index = pd.to_datetime(indexed.index)
    indexed = indexed.sort_index()
    peak = pd.Timestamp(event["peak_date"])
    start = peak - pd.offsets.BDay(horizon)
    window = indexed[(indexed.index >= start) & (indexed.index < peak) & (indexed.index.year == test_year)]
    warned = window[window.astype(bool)]
    closest = None
    if not warned.empty:
        last_warning = warned.index[-1]
        peak_position = indexed.index.get_indexer([peak])[0]
        warning_position = indexed.index.get_indexer([last_warning])[0]
        closest = int(peak_position - warning_position) if peak_position >= 0 else int(((indexed.index >= last_warning) & (indexed.index < peak)).sum())
    return {
        "event_id": event["event_id"],
        "peak_date": peak.date().isoformat(),
        "test_year": test_year,
        "observable_sessions": int(len(window)),
        "primary_hit": bool(not warned.empty),
        "closest_lead_sessions": closest,
    }
