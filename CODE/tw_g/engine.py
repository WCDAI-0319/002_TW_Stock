"""Deterministic TW-G pool aggregation and state transitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Sequence


POOL_BUDGETS = {"P1": 25.0, "P2": 15.0, "P3": 20.0, "P4": 12.0, "P5": 12.0, "P6": 8.0, "P7": 8.0}
PIT_WINDOWS = {"daily": (1260, 252), "weekly": (260, 52), "monthly": (60, 24), "quarterly": (20, 16)}
CAPS = {"GREEN": 1.0, "YELLOW": 0.8, "ORANGE": 0.5, "RED": 0.0}
CORE_POOLS = ("P1", "P2", "P3")
SINGLE_POOL_COLLAPSE_POOLS = ("P1", "P2", "P3", "P4")


def validate_pool_budgets(pool_budgets: Mapping[str, float]) -> dict[str, float]:
    """Validate a full, strictly-positive relative seven-pool composition."""
    expected = set(POOL_BUDGETS)
    received = set(pool_budgets)
    if received != expected:
        raise ValueError(f"pool budgets must contain exactly {sorted(expected)}")
    normalized = {pool: float(pool_budgets[pool]) for pool in POOL_BUDGETS}
    if any(value <= 0.0 for value in normalized.values()):
        raise ValueError("every pool budget must be strictly positive")
    if abs(sum(normalized.values()) - 100.0) > 1e-9:
        raise ValueError("pool budgets must sum to 100")
    return normalized


@dataclass(frozen=True)
class GEngineControls:
    """Existing G light-switch controls; defaults are the frozen engine values."""
    yellow_stress_breadth: float = 0.5
    yellow_velocity: float = 75.0
    orange_stress_breadth: float = 1.5
    orange_min_non_p7_pools: int = 2
    orange_velocity: float = 90.0
    orange_min_velocity_pools: int = 2
    orange_extreme_percentile: float = 99.5
    orange_secondary_percentile: float = 95.0
    orange_secondary_count: int = 2
    pressure_decay: float = 0.93
    pressure_increment: float = 3.0
    pressure_stress_floor: float = 1.0
    pressure_red: float = 20.0
    red_velocity: float = 95.0
    fast_red_min_pools: int = 3
    fast_red_min_accelerations: int = 2
    extreme_red_velocity: float = 99.0
    extreme_red_min_pools: int = 2
    catastrophic_percentile: float = 99.5
    catastrophic_sensor_count: int = 3
    single_pool_percentile: float = 95.0
    single_pool_sensor_count: int = 3
    single_pool_velocity: float = 99.0
    single_pool_confirmation_observations: int = 1
    p1_acceleration_velocity: float = 90.0
    p1_acceleration_ratio: float = 1.5
    p1_p3_window_min: int = 1
    p1_p3_window_max: int = 5
    p1_p3_deterioration: float = 20.0
    p1_p3_velocity: float = 90.0
    p1_p3_strong_velocity: float = 95.0


def validate_engine_controls(controls: GEngineControls) -> GEngineControls:
    """Fail closed on impossible light-switch control configurations."""
    if not 0.0 <= controls.pressure_decay <= 1.0:
        raise ValueError("pressure decay must be within [0, 1]")
    if controls.orange_min_non_p7_pools < 1 or controls.orange_min_velocity_pools < 1:
        raise ValueError("orange pool counts must be positive")
    if controls.fast_red_min_pools < 1 or controls.extreme_red_min_pools < 1:
        raise ValueError("red pool counts must be positive")
    if controls.fast_red_min_accelerations < 0 or controls.single_pool_confirmation_observations < 1:
        raise ValueError("persistence and acceleration counts are invalid")
    if controls.p1_p3_window_min < 1 or controls.p1_p3_window_max < controls.p1_p3_window_min:
        raise ValueError("P1xP3 confirmation window is invalid")
    if controls.p1_acceleration_ratio <= 0.0:
        raise ValueError("P1 acceleration ratio must be positive")
    return controls


@dataclass(frozen=True)
class SensorRisk:
    sensor_id: str
    risk: float | None
    weight: float


@dataclass(frozen=True)
class PoolSnapshot:
    weighted_mean: float | None
    top2_tail: float | None
    risk: float | None
    coverage: float
    coverage_factor: float
    confidence: str
    state: str


@dataclass(frozen=True)
class PercentileResult:
    percentile: float | None
    observation_count: int
    mode: str
    red_eligible: bool


@dataclass(frozen=True)
class RecoveryInput:
    wave1_marker: bool = False
    p1_recovery: bool = False
    improved_pool_count: int = 0
    core_pool_upgraded: bool = False
    ng_pool_count_decline: int = 0
    pressure_decline_ratio: float = 0.0
    cross_pool_fast_red: bool = False
    single_pool_collapse_red: bool = False
    dominant_crisis_pool_velocity_last2: tuple[float, ...] = ()


@dataclass(frozen=True)
class DailyStateInput:
    date: str
    pools: Mapping[str, PoolSnapshot]
    pool_velocity_percentiles: Mapping[str, float | None] = field(default_factory=dict)
    pool_acceleration_on: Mapping[str, bool] = field(default_factory=dict)
    core_sensor_percentiles: Mapping[str, tuple[float, ...]] = field(default_factory=dict)
    effective_observation_pools: set[str] | None = None
    market_dysfunction_pools: set[str] = field(default_factory=set)
    mean_reverted_pools: set[str] = field(default_factory=set)
    recovery: RecoveryInput | None = None
    global_pit_source_ready: bool | None = None


@dataclass(frozen=True)
class DailyStateResult:
    date: str
    g_state: str
    current_cap: float | None
    stress_breadth: float
    pressure: float
    orange_route_a: bool
    orange_route_b: bool
    orange_route_c: bool
    pressure_red: bool
    cross_pool_fast_red_a: bool
    cross_pool_fast_red_b: bool
    single_pool_collapse_red: bool
    catastrophic_red: bool
    single_pool_persistence_pending: bool
    p1_p3_coupling: bool
    p1_p3_strong_coupling: bool
    recovery_wave_1: bool
    recovery_wave_2: bool
    global_pit_source_ready: bool


def coverage_factor(coverage: float) -> float:
    if coverage >= 0.60:
        return 1.0
    if coverage >= 0.40:
        return 0.5
    return 0.0


def confidence_label(coverage: float) -> str:
    if coverage >= 0.80:
        return "High"
    if coverage >= 0.60:
        return "Medium"
    if coverage >= 0.40:
        return "Low"
    return "Informational"


def pool_state(risk: float | None) -> str:
    if risk is None:
        return "NA"
    if risk < 70.0:
        return "Healthy"
    if risk < 90.0:
        return "Weak"
    return "NG"


def pool_snapshot(sensors: Sequence[SensorRisk], intended_weight: float) -> PoolSnapshot:
    valid = [sensor for sensor in sensors if sensor.risk is not None]
    valid_weight = sum(sensor.weight for sensor in valid)
    coverage = valid_weight / intended_weight if intended_weight > 0 else 0.0
    if not valid or valid_weight <= 0:
        return PoolSnapshot(None, None, None, coverage, coverage_factor(coverage), confidence_label(coverage), "NA")
    weighted_mean = sum(float(sensor.risk) * sensor.weight for sensor in valid) / valid_weight
    top = sorted(valid, key=lambda sensor: float(sensor.risk), reverse=True)[:2]
    top_weight = sum(sensor.weight for sensor in top)
    top2_tail = sum(float(sensor.risk) * sensor.weight for sensor in top) / top_weight
    risk = 0.70 * weighted_mean + 0.30 * top2_tail
    return PoolSnapshot(
        weighted_mean,
        top2_tail,
        risk,
        coverage,
        coverage_factor(coverage),
        confidence_label(coverage),
        pool_state(risk),
    )


def mid_rank_percentile(observations: Sequence[float], value: float) -> float:
    if not observations:
        raise ValueError("mid-rank percentile requires observations")
    lower = sum(item < value for item in observations)
    equal = sum(item == value for item in observations)
    return 100.0 * (lower + 0.5 * equal) / len(observations)


def rolling_pit_percentile(values: Sequence[float | None], frequency: str) -> PercentileResult:
    if frequency not in PIT_WINDOWS:
        raise ValueError(f"unsupported frequency: {frequency}")
    window_size, minimum = PIT_WINDOWS[frequency]
    valid = [float(value) for value in values if value is not None]
    if len(valid) < minimum:
        return PercentileResult(None, len(valid), "INSUFFICIENT_HISTORY", False)
    window = valid[-window_size:]
    mode = "ROLLING_5Y_PIT" if len(valid) >= window_size else "EXPANDING_PIT"
    red_eligible = not (frequency == "quarterly" and len(valid) < window_size)
    if not red_eligible:
        mode = "EXPANDING_PIT_RED_INELIGIBLE"
    return PercentileResult(mid_rank_percentile(window, window[-1]), len(window), mode, red_eligible)


def stress_breadth(pools: Mapping[str, PoolSnapshot], pool_budgets: Mapping[str, float] = POOL_BUDGETS) -> float:
    state_scores = {"Healthy": 0.0, "Weak": 0.5, "NG": 1.0}
    total = 0.0
    for pool_id in pool_budgets:
        pool = pools.get(pool_id)
        if pool is None:
            continue
        contribution = state_scores.get(pool.state, 0.0) * pool.coverage_factor
        total += contribution * (0.5 if pool_id == "P7" else 1.0)
    return total


def update_pressure(
    previous: float,
    *,
    stress_breadth: float,
    orange_active: bool,
    decay: float = 0.93,
    increment: float = 3.0,
    stress_floor: float = 1.0,
) -> float:
    pressure_increment = increment * max(0.0, stress_breadth - stress_floor) if orange_active else 0.0
    return decay * previous + pressure_increment


def p1_acceleration_on(
    recent_5d_deterioration: float,
    preceding_20d_5d_equivalent: float,
    p1v5_percentile: float,
    *,
    velocity_threshold: float = 90.0,
    deterioration_ratio: float = 1.5,
) -> bool:
    return p1v5_percentile >= velocity_threshold and recent_5d_deterioration > deterioration_ratio * preceding_20d_5d_equivalent


def recovery_wave_2_on(recovery: RecoveryInput) -> bool:
    return (
        recovery.p1_recovery
        and recovery.improved_pool_count >= 3
        and recovery.core_pool_upgraded
        and recovery.ng_pool_count_decline >= 2
        and recovery.pressure_decline_ratio >= 0.40
        and not recovery.cross_pool_fast_red
        and not recovery.single_pool_collapse_red
        and len(recovery.dominant_crisis_pool_velocity_last2) >= 2
        and all(value < 90.0 for value in recovery.dominant_crisis_pool_velocity_last2[-2:])
    )


def wave1_rebound_on(price_rebound_pct: float, close_reclaimed_20dma: bool, p1_risk_decline: float) -> bool:
    return price_rebound_pct >= 8.0 or close_reclaimed_20dma or p1_risk_decline >= 20.0


def wave1_pullback_valid(
    close_low: float,
    intraday_low: float,
    crash_low: float,
    close_back_above_crash_low: bool,
    p1_state: str,
    p1_velocity: float,
) -> bool:
    hard_close_holds = close_low >= crash_low or (
        intraday_low >= crash_low * 0.98 and close_back_above_crash_low
    )
    return hard_close_holds and p1_state != "NG" and p1_velocity < 95.0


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
    route_a = (
        close_above_20dma
        and ma20_slope_positive
        and close_above_wave1_high
        and breadth50_improvement >= 10.0
    )
    route_b = (
        higher_low
        and close_breaks_prior_swing_high
        and nhnl_risk_improvement >= 20.0
        and ad_line_20d_slope_positive
    )
    selected_route_ok = route_a if route == "A" else route_b if route == "B" else False
    return selected_route_ok and p1_risk <= red_peak_risk - 30.0 and p1_state != "NG"


class TWGStateEngine:
    def __init__(
        self,
        *,
        pool_budgets: Mapping[str, float] | None = None,
        controls: GEngineControls | None = None,
    ) -> None:
        self.pool_budgets = validate_pool_budgets(pool_budgets or POOL_BUDGETS)
        self.controls = validate_engine_controls(controls or GEngineControls())
        self.pressure = 0.0
        self._history: list[DailyStateInput] = []
        self._pending_single_pool: dict[str, int] = {}
        self._active_single_pool: set[str] = set()
        self._step_index = 0
        self._p3_entry_events: list[tuple[int, float, str]] = []

    def step(self, current: DailyStateInput) -> DailyStateResult:
        breadth = stress_breadth(current.pools, self.pool_budgets)
        active_non_p7 = [pool_id for pool_id in self.pool_budgets if pool_id != "P7" and self._non_healthy(current, pool_id)]
        core_participates = any(pool_id in CORE_POOLS for pool_id in active_non_p7)
        orange_a = (
            breadth >= self.controls.orange_stress_breadth
            and len(active_non_p7) >= self.controls.orange_min_non_p7_pools
            and core_participates
        )

        velocities_orange = self._pools_at_velocity(current, self.controls.orange_velocity)
        orange_b = (
            len(velocities_orange) >= self.controls.orange_min_velocity_pools
            and any(pool in CORE_POOLS for pool in velocities_orange)
        )
        orange_c = any(
            any(value >= self.controls.orange_extreme_percentile for value in current.core_sensor_percentiles.get(pool, ()))
            or sum(value >= self.controls.orange_secondary_percentile for value in current.core_sensor_percentiles.get(pool, ())) >= self.controls.orange_secondary_count
            for pool in CORE_POOLS
        )
        orange = orange_a or orange_b or orange_c
        self.pressure = update_pressure(
            self.pressure,
            stress_breadth=breadth,
            orange_active=orange,
            decay=self.controls.pressure_decay,
            increment=self.controls.pressure_increment,
            stress_floor=self.controls.pressure_stress_floor,
        )

        red_eligible_active = [pool for pool in active_non_p7 if self._coverage_red_eligible(current, pool)]
        pressure_red = (
            orange
            and self.pressure >= self.controls.pressure_red
            and len(red_eligible_active) >= 2
            and any(pool in CORE_POOLS for pool in red_eligible_active)
        )
        velocities_red = {
            pool for pool in self._pools_at_velocity(current, self.controls.red_velocity) if self._coverage_red_eligible(current, pool)
        }
        velocities_extreme_red = {
            pool for pool in self._pools_at_velocity(current, self.controls.extreme_red_velocity) if self._coverage_red_eligible(current, pool)
        }
        acceleration_count = sum(bool(current.pool_acceleration_on.get(pool)) for pool in velocities_red)
        fast_red_a = (
            len(velocities_red) >= self.controls.fast_red_min_pools
            and acceleration_count >= self.controls.fast_red_min_accelerations
            and any(pool in CORE_POOLS for pool in velocities_red)
        )
        fast_red_b = (
            len(velocities_extreme_red) >= self.controls.extreme_red_min_pools
            and any(pool in CORE_POOLS for pool in velocities_extreme_red)
        )

        catastrophic_red = any(
            self._coverage_red_eligible(current, pool)
            and sum(value >= self.controls.catastrophic_percentile for value in current.core_sensor_percentiles.get(pool, ())) >= self.controls.catastrophic_sensor_count
            and pool in current.market_dysfunction_pools
            for pool in SINGLE_POOL_COLLAPSE_POOLS
        )
        raw_velocities_red = self._pools_at_velocity(current, self.controls.red_velocity)
        effective_pools = current.effective_observation_pools
        if effective_pools is None:
            effective_pools = {
                pool for pool, values in current.core_sensor_percentiles.items() if values
            }
        persisted = set()
        carried_pending = set()
        for pool, confirmations in self._pending_single_pool.items():
            still_extreme = sum(value >= self.controls.single_pool_percentile for value in current.core_sensor_percentiles.get(pool, ())) >= self.controls.single_pool_sensor_count
            cross_pool_transmission = any(other != pool for other in raw_velocities_red)
            if cross_pool_transmission or (
                pool in effective_pools
                and pool not in current.mean_reverted_pools
                and still_extreme
            ):
                if cross_pool_transmission or confirmations + 1 >= self.controls.single_pool_confirmation_observations:
                    persisted.add(pool)
                else:
                    carried_pending.add(pool)
            elif pool not in effective_pools:
                carried_pending.add(pool)
        active_single_pool = set(persisted)
        for pool in self._active_single_pool:
            still_extreme = sum(value >= self.controls.single_pool_percentile for value in current.core_sensor_percentiles.get(pool, ())) >= self.controls.single_pool_sensor_count
            cross_pool_transmission = any(other != pool for other in raw_velocities_red)
            if cross_pool_transmission or pool not in effective_pools:
                active_single_pool.add(pool)
            elif pool not in current.mean_reverted_pools and still_extreme:
                active_single_pool.add(pool)
        single_pool_red = bool(active_single_pool)
        new_pending = {
            pool
            for pool in SINGLE_POOL_COLLAPSE_POOLS
            if pool in effective_pools
            and self._coverage_red_eligible(current, pool)
            and sum(value >= self.controls.single_pool_percentile for value in current.core_sensor_percentiles.get(pool, ())) >= self.controls.single_pool_sensor_count
            and (current.pool_velocity_percentiles.get(pool) or 0.0) >= self.controls.single_pool_velocity
            and bool(current.pool_acceleration_on.get(pool))
        }
        next_pending = {
            pool: (
                self._pending_single_pool[pool] + 1
                if pool in carried_pending and pool in self._pending_single_pool and pool in effective_pools
                else self._pending_single_pool.get(pool, 0)
            )
            for pool in (carried_pending | new_pending) - active_single_pool
        }
        self._pending_single_pool = next_pending
        self._active_single_pool = active_single_pool

        coupling, strong_coupling = self._coupling(current)
        red = pressure_red or fast_red_a or fast_red_b or single_pool_red or catastrophic_red
        yellow = (
            not orange
            and (
                breadth >= self.controls.yellow_stress_breadth
                or any(current.pools.get(pool) and current.pools[pool].state == "Weak" for pool in CORE_POOLS)
                or any((current.pool_velocity_percentiles.get(pool) or 0.0) >= self.controls.yellow_velocity for pool in CORE_POOLS)
                or (
                    current.pools.get("P7") is not None
                    and current.pools["P7"].state == "NG"
                    and any(self._non_healthy(current, pool) for pool in self.pool_budgets if pool != "P7")
                )
            )
        )
        ready = current.global_pit_source_ready
        if ready is None:
            ready = any(pool.risk is not None and pool.coverage >= 0.40 for pool in current.pools.values())
        if not ready:
            g_state = "NA"
        elif red:
            g_state = "RED"
        elif orange:
            g_state = "ORANGE"
        elif yellow:
            g_state = "YELLOW"
        else:
            g_state = "GREEN"

        wave_2 = bool(ready) and current.recovery is not None and recovery_wave_2_on(current.recovery) and not red
        wave_1 = bool(current.recovery and current.recovery.wave1_marker)
        current_cap = 0.65 if wave_2 else CAPS.get(g_state)
        result = DailyStateResult(
            date=current.date,
            g_state=g_state,
            current_cap=current_cap,
            stress_breadth=breadth,
            pressure=self.pressure,
            orange_route_a=orange_a,
            orange_route_b=orange_b,
            orange_route_c=orange_c,
            pressure_red=pressure_red,
            cross_pool_fast_red_a=fast_red_a,
            cross_pool_fast_red_b=fast_red_b,
            single_pool_collapse_red=single_pool_red,
            catastrophic_red=catastrophic_red,
            single_pool_persistence_pending=bool(next_pending),
            p1_p3_coupling=coupling,
            p1_p3_strong_coupling=strong_coupling,
            recovery_wave_1=wave_1,
            recovery_wave_2=wave_2,
            global_pit_source_ready=bool(ready),
        )
        self._history.append(current)
        self._history = self._history[-5:]
        self._record_p3_entry(current)
        self._step_index += 1
        return result

    @staticmethod
    def _non_healthy(current: DailyStateInput, pool_id: str) -> bool:
        pool = current.pools.get(pool_id)
        return pool is not None and pool.state in {"Weak", "NG"}

    @staticmethod
    def _pools_at_velocity(current: DailyStateInput, threshold: float) -> set[str]:
        return {
            pool
            for pool, value in current.pool_velocity_percentiles.items()
            if value is not None and value >= threshold
        }

    @staticmethod
    def _coverage_red_eligible(current: DailyStateInput, pool_id: str) -> bool:
        pool = current.pools.get(pool_id)
        return pool is not None and pool.coverage >= 0.60

    def _coupling(self, current: DailyStateInput) -> tuple[bool, bool]:
        p1 = current.pools.get("P1")
        p3 = current.pools.get("P3")
        velocity = current.pool_velocity_percentiles.get("P1") or 0.0
        strong = bool(
            p1 and p3 and p1.state == "NG" and p3.state == "NG"
            and velocity >= self.controls.p1_p3_strong_velocity
        )
        if p1 is None or p1.risk is None:
            return False, strong
        for event_index, event_p1_risk, event_p1_state in reversed(self._p3_entry_events):
            age = self._step_index - event_index
            if not self.controls.p1_p3_window_min <= age <= self.controls.p1_p3_window_max:
                continue
            downgraded = (event_p1_state, p1.state) in {
                ("Healthy", "Weak"),
                ("Healthy", "NG"),
                ("Weak", "NG"),
            }
            return (
                p1.risk - event_p1_risk >= self.controls.p1_p3_deterioration
                or downgraded
                or velocity >= self.controls.p1_p3_velocity,
                strong,
            )
        return False, strong

    def _record_p3_entry(self, current: DailyStateInput) -> None:
        current_p3 = current.pools.get("P3")
        current_p1 = current.pools.get("P1")
        previous_p3 = self._history[-2].pools.get("P3") if len(self._history) >= 2 else None
        entered = (
            current_p3 is not None
            and current_p3.state in {"Weak", "NG"}
            and (previous_p3 is None or previous_p3.state not in {"Weak", "NG"})
        )
        if entered and current_p1 is not None and current_p1.risk is not None:
            self._p3_entry_events.append((self._step_index, current_p1.risk, current_p1.state))
        self._p3_entry_events = [
            event for event in self._p3_entry_events if self._step_index - event[0] < self.controls.p1_p3_window_max
        ]
