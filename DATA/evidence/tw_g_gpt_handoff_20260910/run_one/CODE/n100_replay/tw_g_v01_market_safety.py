from __future__ import annotations

from dataclasses import dataclass
from math import log
from typing import Iterable, Sequence


POOL_BUDGETS = {
    "P1": 25,
    "P2": 15,
    "P3": 20,
    "P4": 12,
    "P5": 12,
    "P6": 8,
    "P7": 8,
}

FREQUENCY_WINDOWS = {
    "daily": (1260, 252),
    "weekly": (260, 52),
    "monthly": (60, 24),
    "quarterly": (20, 16),
}

G_ACTION_CAPS = {
    "G_GREEN": 1.00,
    "G_YELLOW": 0.80,
    "G_ORANGE": 0.50,
    "G_RED": 0.00,
    "RECOVERY_WAVE_2": 0.65,
}

P1_SENSOR_WEIGHTS = {
    "200dma_structure": 3.0,
    "50dma_structure": 3.0,
    "20dma_recovery_impulse": 1.5,
    "drawdown_level": 2.0,
    "drawdown_velocity": 2.5,
    "hh_hl_breakout_failure": 1.5,
    "breadth50": 2.0,
    "breadth200": 1.5,
    "advance_decline_trend": 1.5,
    "new_high_new_low": 1.5,
    "equal_weight_vs_cap_weight": 1.0,
    "top_contribution_concentration": 1.0,
    "tsmc_leader_dependence": 1.0,
    "leader_fragility": 0.5,
    "limit_down_breadth": 1.0,
    "gap_liquidity_disorder": 0.5,
}

P1_SINGLE_POOL_COLLAPSE_ELIGIBLE = {
    "drawdown_velocity",
    "breadth50",
    "advance_decline_trend",
    "new_high_new_low",
    "limit_down_breadth",
    "50dma_structure",
    "gap_liquidity_disorder",
}

P1_SINGLE_POOL_COLLAPSE_INELIGIBLE_ALONE = {
    "top_contribution_concentration",
    "tsmc_leader_dependence",
    "leader_fragility",
    "valuation_type_features",
    "200dma_slope_alone",
}


@dataclass(frozen=True)
class SensorRisk:
    name: str
    risk: float | None
    weight: float


@dataclass(frozen=True)
class PoolRiskResult:
    weighted_mean: float | None
    top2_tail: float | None
    risk: float | None
    coverage: float
    state: str
    pool_health: float | None
    red_vote: float


@dataclass(frozen=True)
class PercentileResult:
    percentile: float | None
    observation_count: int
    mode: str
    red_eligible: bool


def pool_risk(sensors: Sequence[SensorRisk], intended_weight: float) -> PoolRiskResult:
    valid = [sensor for sensor in sensors if sensor.risk is not None]
    valid_weight = sum(sensor.weight for sensor in valid)
    coverage = valid_weight / intended_weight if intended_weight else 0.0
    if not valid or valid_weight <= 0:
        return PoolRiskResult(None, None, None, coverage, "NA", None, coverage_red_vote(coverage))

    weighted_mean = sum(float(sensor.risk) * sensor.weight for sensor in valid) / valid_weight
    top = sorted(valid, key=lambda sensor: float(sensor.risk), reverse=True)[:2]
    top_weight = sum(sensor.weight for sensor in top)
    top2_tail = sum(float(sensor.risk) * sensor.weight for sensor in top) / top_weight
    risk = 0.70 * weighted_mean + 0.30 * top2_tail
    return PoolRiskResult(
        weighted_mean=weighted_mean,
        top2_tail=top2_tail,
        risk=risk,
        coverage=coverage,
        state=pool_state(risk),
        pool_health=100 - risk,
        red_vote=coverage_red_vote(coverage),
    )


def pool_state(risk: float | None) -> str:
    if risk is None:
        return "NA"
    if risk < 70:
        return "Healthy"
    if risk < 90:
        return "Weak"
    return "NG"


def coverage_red_vote(coverage: float) -> float:
    if coverage >= 0.60:
        return 1.0
    if coverage >= 0.40:
        return 0.5
    return 0.0


def stress_breadth(states: dict[str, str]) -> float:
    score = 0.0
    for pool in ("P1", "P2", "P3", "P4", "P5", "P6", "P7"):
        state_score = {"Healthy": 0.0, "Weak": 0.5, "NG": 1.0}.get(states.get(pool), 0.0)
        score += 0.5 * state_score if pool == "P7" else state_score
    return score


def mid_rank_percentile(observations: Sequence[float], value: float) -> float:
    if not observations:
        raise ValueError("mid-rank percentile requires at least one observation")
    lower = sum(1 for item in observations if item < value)
    equal = sum(1 for item in observations if item == value)
    return 100 * (lower + 0.5 * equal) / len(observations)


def rolling_pit_percentile(values: Sequence[float | None], frequency: str) -> PercentileResult:
    if frequency not in FREQUENCY_WINDOWS:
        raise ValueError(f"unsupported frequency: {frequency}")
    primary, minimum = FREQUENCY_WINDOWS[frequency]
    valid = [float(value) for value in values if value is not None]
    if len(valid) < minimum:
        return PercentileResult(None, len(valid), "INSUFFICIENT_HISTORY", False)
    window = valid[-primary:]
    percentile = mid_rank_percentile(window, window[-1])
    if len(valid) < primary:
        mode = "EXPANDING_PIT"
        red_eligible = True
        if frequency == "quarterly" and len(valid) < primary:
            mode = "EXPANDING_PIT_RED_INELIGIBLE"
            red_eligible = False
    else:
        mode = "ROLLING_5Y_PIT"
        red_eligible = True
    return PercentileResult(percentile, len(window), mode, red_eligible)


def classify_extreme_tail(
    five_year_percentile: float,
    long_history_percentile: float | None,
    *,
    long_history_years: float,
    market_dysfunction: bool = False,
) -> str:
    if five_year_percentile >= 99.9:
        return "CATASTROPHIC_CONFIRMED" if market_dysfunction else "CATASTROPHIC_REQUIRES_DYSFUNCTION"
    if five_year_percentile >= 99.5:
        if long_history_percentile is not None and long_history_percentile >= 99 and long_history_years >= 10:
            return "EXTREME_CONFIRMED_995"
        return "EXTREME_UNCONFIRMED"
    if five_year_percentile >= 99:
        if long_history_percentile is not None and long_history_percentile >= 97.5 and long_history_years >= 5:
            return "EXTREME_CONFIRMED_99"
        return "EXTREME_UNCONFIRMED"
    return "NORMAL_OPERATIONAL_PERCENTILE"


def structure_risk_raw(
    *,
    close: float,
    moving_average: float,
    atr20: float,
    slope: float,
    distance_weight: float,
    slope_weight: float,
) -> float:
    _require_positive(atr20, "atr20")
    return distance_weight * (-(close - moving_average) / atr20) + slope_weight * (-slope)


def impulse20_raw_risk(*, return_5d: float, close: float, ma20: float, atr20: float) -> float:
    _require_positive(atr20, "atr20")
    impulse = 0.5 * return_5d + 0.5 * ((close - ma20) / atr20)
    return -impulse


def drawdown_level_raw(*, close: float, rolling_high_252: float) -> float:
    _require_positive(rolling_high_252, "rolling_high_252")
    return -(close / rolling_high_252 - 1)


def drawdown_velocity_sensor_risk(*, ddvel5_pct: float, ddvel20_pct: float) -> float:
    return 0.65 * ddvel5_pct + 0.35 * ddvel20_pct


def hh_hl_breakout_failure_risk_raw(structure_break_risk: float | None, breakout_failure_rate: float | None) -> float | str:
    if structure_break_risk is None or breakout_failure_rate is None:
        return "SPEC_GAP"
    return 0.6 * structure_break_risk + 0.4 * breakout_failure_rate


def breadth_risk_raw(*, valid_above: int, valid_count: int) -> float | None:
    if valid_count <= 0:
        return None
    return 1 - valid_above / valid_count


def advance_decline_risk_raw(*, ad_values: Sequence[float], dispersion: float) -> float | None:
    if len(ad_values) < 2:
        return None
    _require_positive(dispersion, "dispersion")
    momentum = ad_values[-1] - ad_values[0]
    return -(momentum / dispersion)


def nhnl_risk_raw(*, new_highs: int, new_lows: int) -> float:
    return -log((new_highs + 1) / (new_lows + 1))


def equal_weight_relative_risk_raw(*, equal_weight_return20: float, taiex_return20: float) -> float:
    return -(equal_weight_return20 - taiex_return20)


def contribution_concentration_risk_raw(*, top_contribution: float, total_positive_contribution: float) -> float | None:
    if total_positive_contribution <= 0:
        return None
    return top_contribution / total_positive_contribution


def leader_fragility_risk_raw(*, leaders_above_ma50: int, valid_leader_count: int) -> float | str | None:
    if valid_leader_count <= 0:
        return "SOURCE_PIT_BLOCKER"
    return 1 - leaders_above_ma50 / valid_leader_count


def limit_stress_breadth(*, limit_down_count: int, near_limit_down_count: int, valid_count: int) -> float | None:
    if valid_count <= 0:
        return None
    return (limit_down_count + 0.5 * near_limit_down_count) / valid_count


def gap_down_risk_raw(*, previous_close: float, open_price: float, atr20: float) -> float:
    _require_positive(atr20, "atr20")
    return max(0.0, (previous_close - open_price) / atr20)


def p1_velocity(*, v5_percentile: float, v20_percentile: float) -> float:
    return 0.70 * v5_percentile + 0.30 * v20_percentile


def p1_acceleration_on(
    *,
    recent_5d_deterioration: float,
    prior_20d_5d_equivalent: float,
    p1v5_percentile: float,
) -> bool:
    return p1v5_percentile >= 90 and recent_5d_deterioration > 1.5 * prior_20d_5d_equivalent


def p1_p3_coupling_on(
    *,
    days_after_p3_weak_or_ng: int,
    p1_risk_change: float,
    p1_state_before: str,
    p1_state_after: str,
    p1_velocity_percentile: float,
) -> bool:
    if not 1 <= days_after_p3_weak_or_ng <= 5:
        return False
    state_downgraded = (p1_state_before, p1_state_after) in {("Healthy", "Weak"), ("Healthy", "NG"), ("Weak", "NG")}
    return p1_risk_change >= 20 or state_downgraded or p1_velocity_percentile >= 90


def strong_p1_p3_coupling(*, p3_state: str, p1_state: str, p1_velocity_percentile: float) -> bool:
    return p3_state == "NG" and p1_state == "NG" and p1_velocity_percentile >= 95


def yellow_trigger(
    *,
    stress_breadth_value: float,
    core_pool_states: dict[str, str],
    core_pool_velocities: dict[str, float],
    p7_state: str,
    other_non_healthy_count: int,
) -> bool:
    return (
        stress_breadth_value >= 0.5
        or any(core_pool_states.get(pool) == "Weak" for pool in ("P1", "P2", "P3"))
        or any(core_pool_velocities.get(pool, 0) >= 75 for pool in ("P1", "P2", "P3"))
        or (p7_state == "NG" and other_non_healthy_count >= 1)
    )


def g_action_cap(state: str) -> float:
    if state not in G_ACTION_CAPS:
        raise ValueError(f"unsupported G state: {state}")
    return G_ACTION_CAPS[state]


def wave1_rebound_on(*, price_rebound_pct: float, close_reclaimed_20dma: bool, p1_risk_decline: float) -> bool:
    return price_rebound_pct >= 8 or close_reclaimed_20dma or p1_risk_decline >= 20


def wave1_pullback_valid(
    *,
    close_low: float,
    intraday_low: float,
    crash_low: float,
    close_back_above_crash_low: bool,
    p1_state: str,
    p1_velocity: float,
) -> bool:
    hard_close_holds = close_low >= crash_low or (intraday_low >= crash_low * 0.98 and close_back_above_crash_low)
    return hard_close_holds and p1_state != "NG" and p1_velocity < 95


def p1_recovery_confirmed(
    *,
    route: str,
    close_above_20dma: bool,
    ma20_slope_positive: bool,
    close_above_wave1_high: bool,
    breadth50_improvement: float,
    higher_low: bool,
    close_breaks_prior_swing_high: bool,
    nhnl_risk_improvement: float,
    ad_line_20d_slope_positive: bool,
    p1_risk: float,
    red_peak_risk: float,
    p1_state: str,
) -> bool:
    route_a = close_above_20dma and ma20_slope_positive and close_above_wave1_high and breadth50_improvement >= 10
    route_b = higher_low and close_breaks_prior_swing_high and nhnl_risk_improvement >= 20 and ad_line_20d_slope_positive
    selected_route_ok = route_a if route == "A" else route_b if route == "B" else False
    return selected_route_ok and p1_risk <= red_peak_risk - 30 and p1_state != "NG"


def recovery_wave_2_on(
    *,
    p1_recovery: bool,
    improved_pool_count: int,
    core_pool_upgraded: bool,
    ng_pool_count_decline: int,
    pressure_decline_ratio: float,
    cross_pool_fast_red: bool,
    single_pool_collapse_red: bool,
    dominant_crisis_pool_velocity_last2: Sequence[float],
) -> bool:
    return (
        p1_recovery
        and improved_pool_count >= 3
        and core_pool_upgraded
        and ng_pool_count_decline >= 2
        and pressure_decline_ratio >= 0.40
        and not cross_pool_fast_red
        and not single_pool_collapse_red
        and len(dominant_crisis_pool_velocity_last2) >= 2
        and all(value < 90 for value in dominant_crisis_pool_velocity_last2[-2:])
    )


def tw_g_v01_status() -> dict[str, object]:
    return {
        "spec_id": "TW-G-V01-MARKET-SAFETY",
        "status": "NON_CANONICAL_G_PARAMETER_CANDIDATE",
        "canonical_model": False,
        "implemented_scope": "P1 exact-model candidate helpers plus frozen aggregation, percentile, coverage, action, coupling, and recovery contracts",
        "backtested": False,
        "uses_2026_data": False,
        "performance_optimized": False,
        "pool_design_budgets": POOL_BUDGETS,
        "p1_sensor_weights": P1_SENSOR_WEIGHTS,
        "open_items": [
            "P2_P7_FORMULAS",
            "PIT_TAIWAN_SOURCE_ADAPTERS",
            "HISTORICAL_SENSITIVITY_2017_2025",
            "SOURCE_PIT_COVERAGE",
            "YELLOW_ORANGE_ADAPTIVE_ACTION_RESEARCH",
        ],
    }


def no_2026_historical_dates(dates: Iterable[str]) -> bool:
    return all(not str(date).startswith("2026") for date in dates)


def _require_positive(value: float, name: str) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be positive")
