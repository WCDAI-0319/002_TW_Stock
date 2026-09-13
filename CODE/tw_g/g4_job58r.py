"""Frozen, causal crash-regime policy primitives for JOB58R research only.

Candidate policies receive contemporaneous/trailing price and frozen structural
signals.  Event peaks, troughs, forward labels, and control identities are
explicitly rejected at the candidate input boundary.
"""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd


INPUT_COLUMNS = ("price_damage", "price_velocity", "trend_damage", "structural_stress")
STATE_ORDER = {"GREEN": 0, "YELLOW": 1, "ORANGE": 2, "RED": 3}


@dataclass(frozen=True)
class PolicyProfile:
    candidate_id: str
    price_weight: float
    structural_weight: float
    yellow_threshold: float
    orange_threshold: float
    red_threshold: float
    escalation_days: int
    recovery_days: int
    shock_filter: bool


CANDIDATE_ROSTER = OrderedDict(
    (
        ("C1_FAST_DAMAGE", PolicyProfile("C1_FAST_DAMAGE", 0.78, 0.22, 0.13, 0.25, 0.40, 1, 3, False)),
        ("C2_BALANCED_CONFIRMATION", PolicyProfile("C2_BALANCED_CONFIRMATION", 0.56, 0.44, 0.16, 0.31, 0.53, 2, 5, False)),
        ("C3_STRUCTURAL_CONFIRMATION", PolicyProfile("C3_STRUCTURAL_CONFIRMATION", 0.36, 0.64, 0.19, 0.36, 0.64, 4, 6, False)),
        ("C4_SHOCK_FILTER", PolicyProfile("C4_SHOCK_FILTER", 0.55, 0.45, 0.16, 0.31, 0.53, 3, 5, True)),
        ("C5_RECOVERY_AWARE", PolicyProfile("C5_RECOVERY_AWARE", 0.56, 0.44, 0.16, 0.31, 0.53, 2, 2, False)),
    )
)


def frozen_policy_contract() -> dict:
    """Return the exact pre-scoring policy/interface declaration."""
    return {
        "candidate_roster": [asdict(profile) for profile in CANDIDATE_ROSTER.values()],
        "input_columns": list(INPUT_COLUMNS),
        "candidate_input_rule": "contemporaneous or trailing-only; no event/forward/peak/trough field",
        "parameter_selection": "none; all thresholds, confirmation, and hysteresis are preregistered constants",
        "macro_fundamental_context": "not available in frozen JOB52/JOB57R interface; missing is not imputed healthy",
    }


def validate_candidate_input_frame(frame: pd.DataFrame) -> None:
    forbidden = [column for column in frame.columns if any(token in column.lower() for token in ("event", "peak", "trough", "forward", "label"))]
    if forbidden:
        raise ValueError(f"ex-post fields forbidden in candidate inputs: {forbidden}")
    missing = set(INPUT_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"missing candidate inputs: {sorted(missing)}")
    if "decision_date" not in frame:
        raise ValueError("candidate inputs require decision_date")
    dates = pd.to_datetime(frame["decision_date"], errors="raise")
    if (dates >= pd.Timestamp("2026-01-01")).any():
        raise ValueError("2026 holdout is locked")


def build_causal_candidate_inputs(ledger: pd.DataFrame, closes: pd.DataFrame) -> pd.DataFrame:
    """Map only existing trailing price/structure information into policy inputs."""
    price = closes.loc[:, ["observation_date", "close"]].copy()
    price["decision_date"] = pd.to_datetime(price.pop("observation_date"))
    price = price.sort_values("decision_date").reset_index(drop=True)
    close = pd.to_numeric(price["close"], errors="raise")
    # All price transforms are current-close versus historical rolling references.
    trailing_high_20 = close.rolling(20, min_periods=1).max()
    price["price_damage"] = (1.0 - close / trailing_high_20).clip(0.0, 0.25) / 0.25
    price["price_velocity"] = (-(close.pct_change(5))).clip(0.0, 0.12) / 0.12
    price["trend_damage"] = (-(close / close.rolling(20, min_periods=1).mean() - 1.0)).clip(0.0, 0.15) / 0.15
    structural = ledger.copy()
    structural["decision_date"] = pd.to_datetime(structural["decision_date"])
    risk_columns = [column for column in ("p1_risk", "p2_risk", "p3_risk", "p4_risk", "p6_risk") if column in structural]
    velocity_columns = [column.replace("_risk", "_velocity_percentile") for column in risk_columns]
    coverage_columns = [column.replace("_risk", "_valid_weight_coverage") for column in risk_columns]
    risks = structural[risk_columns].apply(pd.to_numeric, errors="coerce")
    velocities = structural[velocity_columns].apply(pd.to_numeric, errors="coerce")
    coverage = structural[coverage_columns].apply(pd.to_numeric, errors="coerce")
    structural["structural_stress"] = (
        0.55 * (risks.mean(axis=1) / 100.0).clip(0.0, 1.0)
        + 0.30 * (velocities.median(axis=1) / 100.0).clip(0.0, 1.0)
        + 0.15 * (1.0 - coverage.mean(axis=1)).clip(0.0, 1.0)
    )
    result = price.merge(structural[["decision_date", "structural_stress"]], on="decision_date", how="inner")
    result = result.loc[:, ["decision_date", *INPUT_COLUMNS]].sort_values("decision_date").reset_index(drop=True)
    validate_candidate_input_frame(result)
    return result


def build_shock_control_registry(
    closes: pd.Series,
    events: list[dict],
    min_drawdown: float = 0.05,
    max_drawdown: float = 0.10,
    recovery_sessions: int = 40,
) -> pd.DataFrame:
    """Freeze mechanical non-crash pullbacks; price paths are evaluation-only."""
    if not 0 < min_drawdown < max_drawdown < 1:
        raise ValueError("invalid shock-control drawdown interval")
    series = pd.Series(closes, copy=True).dropna().astype(float).sort_index()
    series.index = pd.to_datetime(series.index)
    blocked: list[tuple[pd.Timestamp, pd.Timestamp]] = []
    for event in events:
        peak = pd.Timestamp(event["peak_date"])
        recovery = pd.Timestamp(event["recovery_date"]) if pd.notna(event.get("recovery_date")) else pd.Timestamp(event["trough_date"]) + pd.offsets.BDay(60)
        blocked.append((peak - pd.offsets.BDay(20), recovery + pd.offsets.BDay(20)))
    rows, start = [], 0
    values, dates = series.to_numpy(), series.index
    while start < len(values) - 1:
        peak_index = start
        trough_index = peak_index
        recovery_index = None
        for index in range(peak_index + 1, len(values)):
            if values[index] > values[peak_index]:
                peak_index = index
                trough_index = index
                continue
            if values[index] < values[trough_index]:
                trough_index = index
            drawdown = 1.0 - values[trough_index] / values[peak_index]
            if drawdown >= min_drawdown:
                upper = min(len(values), index + recovery_sessions + 1)
                recovered = np.flatnonzero(values[index:upper] >= values[peak_index] * 0.98)
                if len(recovered):
                    recovery_index = index + int(recovered[0])
                    break
        if recovery_index is None:
            break
        maximum = 1.0 - values[trough_index] / values[peak_index]
        interval = (dates[peak_index], dates[recovery_index])
        overlaps_event = any(interval[0] <= end and interval[1] >= begin for begin, end in blocked)
        if min_drawdown <= maximum < max_drawdown and not overlaps_event:
            rows.append({
                "control_id": f"S{len(rows) + 1:03d}", "peak_date": dates[peak_index].date().isoformat(),
                "trough_date": dates[trough_index].date().isoformat(), "recovery_date": dates[recovery_index].date().isoformat(),
                "max_drawdown": float(maximum), "sessions_peak_to_recovery": int(recovery_index - peak_index),
            })
        start = max(recovery_index + 1, peak_index + 1)
    return pd.DataFrame(rows, columns=("control_id", "peak_date", "trough_date", "recovery_date", "max_drawdown", "sessions_peak_to_recovery"))


def score_policy(inputs: pd.DataFrame, profile: PolicyProfile) -> pd.DataFrame:
    """Apply one fixed policy with bounded escalation and recovery hysteresis."""
    validate_candidate_input_frame(inputs)
    frame = inputs.copy().sort_values("decision_date").reset_index(drop=True)
    price = 0.50 * frame["price_damage"] + 0.30 * frame["price_velocity"] + 0.20 * frame["trend_damage"]
    raw = profile.price_weight * price + profile.structural_weight * frame["structural_stress"]
    states, current, escalation, recovery = [], "GREEN", 0, 0
    for _, row in frame.assign(_raw=raw).iterrows():
        value = float(row["_raw"])
        desired = "RED" if value >= profile.red_threshold else "ORANGE" if value >= profile.orange_threshold else "YELLOW" if value >= profile.yellow_threshold else "GREEN"
        if profile.shock_filter and desired == "RED":
            repeated_damage = row["price_damage"] >= 0.32 and row["trend_damage"] >= 0.20
            structural_confirmed = row["structural_stress"] >= 0.38
            if not (repeated_damage and structural_confirmed):
                desired = "ORANGE"
        if STATE_ORDER[desired] > STATE_ORDER[current]:
            escalation += 1
            recovery = 0
            if escalation >= profile.escalation_days:
                current = desired if STATE_ORDER[desired] <= STATE_ORDER[current] + 1 else list(STATE_ORDER)[STATE_ORDER[current] + 1]
                escalation = 0
        elif STATE_ORDER[desired] < STATE_ORDER[current]:
            recovery += 1
            escalation = 0
            if recovery >= profile.recovery_days:
                current = desired
                recovery = 0
        else:
            escalation = 0
            recovery = 0
        states.append(current)
    frame["raw_stress"] = raw.clip(0.0, 1.0)
    frame["state"] = states
    frame["state_severity"] = frame["state"].map(STATE_ORDER).astype(int)
    return frame
