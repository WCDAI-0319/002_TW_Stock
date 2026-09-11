import unittest

from CODE.tw_g.engine import (
    DailyStateInput,
    PoolSnapshot,
    RecoveryInput,
    SensorRisk,
    TWGStateEngine,
    confidence_label,
    coverage_factor,
    pool_snapshot,
    p1_acceleration_on,
    recovery_wave_2_on,
    rolling_pit_percentile,
    update_pressure,
    wave1_pullback_valid,
    wave1_rebound_on,
    p1_recovery_confirmed,
)


def snapshot(risk, state, coverage=1.0):
    return PoolSnapshot(
        weighted_mean=risk,
        top2_tail=risk,
        risk=risk,
        coverage=coverage,
        coverage_factor=coverage_factor(coverage),
        confidence=confidence_label(coverage),
        state=state,
    )


def healthy_pools(coverage=1.0):
    return {f"P{number}": snapshot(20.0, "Healthy", coverage) for number in range(1, 8)}


class PoolAggregationTests(unittest.TestCase):
    def test_pool_risk_renormalizes_valid_weights_and_uses_weighted_top_two(self):
        result = pool_snapshot(
            [
                SensorRisk("a", 20.0, 3.0),
                SensorRisk("b", 80.0, 2.0),
                SensorRisk("c", 100.0, 1.0),
                SensorRisk("missing", None, 4.0),
            ],
            intended_weight=10.0,
        )

        self.assertAlmostEqual(53.3333333333, result.weighted_mean)
        self.assertAlmostEqual(86.6666666667, result.top2_tail)
        self.assertAlmostEqual(63.3333333333, result.risk)
        self.assertEqual(0.6, result.coverage)
        self.assertEqual(1.0, result.coverage_factor)
        self.assertEqual("Medium", result.confidence)
        self.assertEqual("Healthy", result.state)

    def test_missing_sensor_stays_na_instead_of_becoming_zero_or_healthy(self):
        result = pool_snapshot([SensorRisk("missing", None, 3.0)], intended_weight=3.0)

        self.assertIsNone(result.risk)
        self.assertEqual("NA", result.state)
        self.assertEqual(0.0, result.coverage)
        self.assertEqual("Informational", result.confidence)

    def test_coverage_factor_and_confidence_boundaries_are_exact(self):
        expected = [
            (0.3999, 0.0, "Informational"),
            (0.4, 0.5, "Low"),
            (0.5999, 0.5, "Low"),
            (0.6, 1.0, "Medium"),
            (0.8, 1.0, "High"),
        ]
        for coverage, factor, confidence in expected:
            with self.subTest(coverage=coverage):
                self.assertEqual(factor, coverage_factor(coverage))
                self.assertEqual(confidence, confidence_label(coverage))

    def test_percentile_uses_expanding_pit_window_and_mid_rank_ties(self):
        insufficient = rolling_pit_percentile([1.0] * 251, frequency="daily")
        first_valid = rolling_pit_percentile([1.0] * 251 + [2.0], frequency="daily")
        all_tied = rolling_pit_percentile([1.0] * 252, frequency="daily")

        self.assertIsNone(insufficient.percentile)
        self.assertEqual("INSUFFICIENT_HISTORY", insufficient.mode)
        self.assertAlmostEqual(99.8015873016, first_valid.percentile)
        self.assertEqual("EXPANDING_PIT", first_valid.mode)
        self.assertEqual(50.0, all_tied.percentile)

    def test_p1_acceleration_compares_recent_five_days_with_preceding_twenty(self):
        self.assertTrue(p1_acceleration_on(10.0, 4.0, 90.0))
        self.assertFalse(p1_acceleration_on(6.0, 4.0, 90.0))
        self.assertFalse(p1_acceleration_on(10.0, 4.0, 89.9))

    def test_recovery_helpers_preserve_wave_one_and_p1_route_contracts(self):
        self.assertTrue(wave1_rebound_on(8.0, False, 0.0))
        self.assertTrue(wave1_pullback_valid(100.0, 99.0, 100.0, True, "Weak", 80.0))
        self.assertTrue(
            p1_recovery_confirmed(
                route="A",
                close_above_20dma=True,
                ma20_slope_positive=True,
                close_above_wave1_high=True,
                breadth50_improvement=10.0,
                higher_low=False,
                close_breaks_prior_swing_high=False,
                nhnl_risk_improvement=0.0,
                ad_line_20d_slope_positive=False,
                p1_risk=50.0,
                red_peak_risk=80.0,
                p1_state="Weak",
            )
        )


class StateEngineTests(unittest.TestCase):
    def test_all_informational_coverage_is_na_not_green(self):
        result = TWGStateEngine().step(
            DailyStateInput(date="2020-01-02", pools=healthy_pools(coverage=0.3))
        )

        self.assertEqual("NA", result.g_state)
        self.assertIsNone(result.current_cap)
        self.assertFalse(result.global_pit_source_ready)

    def test_yellow_and_orange_routes_follow_frozen_precedence(self):
        yellow_pools = healthy_pools()
        yellow_pools["P2"] = snapshot(75.0, "Weak")
        yellow = TWGStateEngine().step(DailyStateInput(date="2020-01-02", pools=yellow_pools))

        orange_pools = healthy_pools()
        orange_pools["P1"] = snapshot(75.0, "Weak")
        orange_pools["P4"] = snapshot(92.0, "NG")
        orange = TWGStateEngine().step(DailyStateInput(date="2020-01-02", pools=orange_pools))

        self.assertEqual("YELLOW", yellow.g_state)
        self.assertEqual(0.8, yellow.current_cap)
        self.assertEqual("ORANGE", orange.g_state)
        self.assertTrue(orange.orange_route_a)
        self.assertEqual(0.5, orange.current_cap)

    def test_orange_velocity_and_single_extreme_routes_are_independent(self):
        pools = healthy_pools()
        velocity = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                pool_velocity_percentiles={"P1": 92.0, "P4": 94.0},
            )
        )
        extreme = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                core_sensor_percentiles={"P2": (99.6,)},
            )
        )

        self.assertTrue(velocity.orange_route_b)
        self.assertFalse(velocity.orange_route_c)
        self.assertTrue(extreme.orange_route_c)

    def test_pressure_and_cross_pool_red_routes_override_orange(self):
        self.assertAlmostEqual(5.79, update_pressure(3.0, stress_breadth=2.0, orange_active=True))
        self.assertAlmostEqual(2.79, update_pressure(3.0, stress_breadth=0.0, orange_active=False))

        pools = healthy_pools()
        result = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                pool_velocity_percentiles={"P1": 96.0, "P4": 97.0, "P6": 98.0},
                pool_acceleration_on={"P1": True, "P4": True},
            )
        )

        self.assertEqual("RED", result.g_state)
        self.assertTrue(result.cross_pool_fast_red_a)
        self.assertEqual(0.0, result.current_cap)

    def test_pressure_red_and_cross_pool_route_b_are_explicit(self):
        pressure_pools = healthy_pools()
        pressure_pools["P1"] = snapshot(75.0, "Weak")
        pressure_pools["P4"] = snapshot(92.0, "NG")
        pressure_engine = TWGStateEngine()
        pressure_result = None
        for day in range(50):
            pressure_result = pressure_engine.step(
                DailyStateInput(date=f"session-{day + 1}", pools=pressure_pools)
            )
        route_b = TWGStateEngine().step(
            DailyStateInput(
                date="2020-03-02",
                pools=healthy_pools(),
                pool_velocity_percentiles={"P1": 99.1, "P4": 99.2},
            )
        )

        self.assertIsNotNone(pressure_result)
        self.assertTrue(pressure_result.pressure_red)
        self.assertEqual("RED", pressure_result.g_state)
        self.assertTrue(route_b.cross_pool_fast_red_b)
        self.assertEqual("RED", route_b.g_state)

    def test_low_coverage_velocity_cannot_create_red_by_itself(self):
        pools = healthy_pools(coverage=0.4)
        result = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                pool_velocity_percentiles={"P1": 99.5, "P4": 99.5, "P6": 99.5},
                pool_acceleration_on={"P1": True, "P4": True},
            )
        )

        self.assertNotEqual("RED", result.g_state)
        self.assertFalse(result.cross_pool_fast_red_a)
        self.assertFalse(result.cross_pool_fast_red_b)

    def test_low_coverage_extreme_keeps_route_evidence_but_not_a_live_g_state(self):
        pools = healthy_pools(coverage=0.3)
        result = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                core_sensor_percentiles={"P2": (99.6,)},
            )
        )

        self.assertTrue(result.orange_route_c)
        self.assertEqual("NA", result.g_state)
        self.assertIsNone(result.current_cap)

    def test_single_pool_normal_collapse_waits_for_next_observation(self):
        pools = healthy_pools()
        engine = TWGStateEngine()
        first = engine.step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                pool_velocity_percentiles={"P1": 99.2},
                pool_acceleration_on={"P1": True},
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
            )
        )
        second = engine.step(
            DailyStateInput(
                date="2020-01-03",
                pools=pools,
                pool_velocity_percentiles={"P1": 96.0},
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
            )
        )

        self.assertFalse(first.single_pool_collapse_red)
        self.assertTrue(first.single_pool_persistence_pending)
        self.assertEqual("RED", second.g_state)
        self.assertTrue(second.single_pool_collapse_red)

    def test_single_pool_pending_does_not_confirm_when_next_evidence_is_missing(self):
        pools = healthy_pools()
        engine = TWGStateEngine()
        engine.step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                pool_velocity_percentiles={"P1": 99.2},
                pool_acceleration_on={"P1": True},
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
            )
        )
        second = engine.step(DailyStateInput(date="2020-01-03", pools=pools))

        self.assertFalse(second.single_pool_collapse_red)
        self.assertNotEqual("RED", second.g_state)

    def test_single_pool_pending_waits_for_the_next_effective_observation(self):
        pools = healthy_pools()
        engine = TWGStateEngine()
        engine.step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                pool_velocity_percentiles={"P1": 99.2},
                pool_acceleration_on={"P1": True},
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
                effective_observation_pools={"P1"},
            )
        )
        carried = engine.step(
            DailyStateInput(
                date="2020-01-03",
                pools=pools,
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
                effective_observation_pools=set(),
            )
        )
        confirmed = engine.step(
            DailyStateInput(
                date="2020-01-06",
                pools=pools,
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
                effective_observation_pools={"P1"},
            )
        )

        self.assertFalse(carried.single_pool_collapse_red)
        self.assertTrue(carried.single_pool_persistence_pending)
        self.assertTrue(confirmed.single_pool_collapse_red)

    def test_confirmed_single_pool_red_persists_until_effective_mean_reversion(self):
        pools = healthy_pools()
        engine = TWGStateEngine()
        extreme = dict(
            pools=pools,
            pool_velocity_percentiles={"P1": 99.2},
            pool_acceleration_on={"P1": True},
            core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
            effective_observation_pools={"P1"},
        )
        engine.step(DailyStateInput(date="session-1", **extreme))
        confirmed = engine.step(DailyStateInput(date="session-2", **extreme))
        carried = engine.step(
            DailyStateInput(
                date="session-3",
                pools=pools,
                core_sensor_percentiles={"P1": (96.0, 97.0, 98.0)},
                effective_observation_pools=set(),
            )
        )
        reverted = engine.step(
            DailyStateInput(
                date="session-4",
                pools=pools,
                core_sensor_percentiles={"P1": (60.0, 65.0, 70.0)},
                effective_observation_pools={"P1"},
                mean_reverted_pools={"P1"},
            )
        )

        self.assertTrue(confirmed.single_pool_collapse_red)
        self.assertTrue(carried.single_pool_collapse_red)
        self.assertFalse(reverted.single_pool_collapse_red)

    def test_catastrophic_single_pool_red_requires_market_dysfunction(self):
        pools = healthy_pools()
        without_dysfunction = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                core_sensor_percentiles={"P1": (99.6, 99.7, 99.8)},
            )
        )
        with_dysfunction = TWGStateEngine().step(
            DailyStateInput(
                date="2020-01-02",
                pools=pools,
                core_sensor_percentiles={"P1": (99.6, 99.7, 99.8)},
                market_dysfunction_pools={"P1"},
            )
        )

        self.assertFalse(without_dysfunction.catastrophic_red)
        self.assertTrue(with_dysfunction.catastrophic_red)
        self.assertEqual("RED", with_dysfunction.g_state)

    def test_p1_p3_coupling_uses_only_prior_five_sessions(self):
        engine = TWGStateEngine()
        p3_weak = healthy_pools()
        p3_weak["P3"] = snapshot(75.0, "Weak")
        engine.step(DailyStateInput(date="2020-01-02", pools=p3_weak))
        for date in ("2020-01-03", "2020-01-06"):
            engine.step(DailyStateInput(date=date, pools=healthy_pools()))
        p1_jump = healthy_pools()
        p1_jump["P1"] = snapshot(45.0, "Healthy")
        result = engine.step(DailyStateInput(date="2020-01-07", pools=p1_jump))

        self.assertTrue(result.p1_p3_coupling)

    def test_p1_p3_coupling_does_not_restart_while_p3_stays_weak(self):
        engine = TWGStateEngine()
        weak = healthy_pools()
        weak["P3"] = snapshot(75.0, "Weak")
        engine.step(DailyStateInput(date="session-0", pools=weak))
        for index in range(1, 7):
            engine.step(DailyStateInput(date=f"session-{index}", pools=weak))
        jump = dict(weak)
        jump["P1"] = snapshot(45.0, "Healthy")
        result = engine.step(DailyStateInput(date="session-7", pools=jump))

        self.assertFalse(result.p1_p3_coupling)

    def test_recovery_wave_two_requires_every_frozen_condition(self):
        recovery = RecoveryInput(
            wave1_marker=True,
            p1_recovery=True,
            improved_pool_count=3,
            core_pool_upgraded=True,
            ng_pool_count_decline=2,
            pressure_decline_ratio=0.4,
            cross_pool_fast_red=False,
            single_pool_collapse_red=False,
            dominant_crisis_pool_velocity_last2=(80.0, 85.0),
        )

        self.assertTrue(recovery_wave_2_on(recovery))
        self.assertFalse(recovery_wave_2_on(recovery.__class__(**{**recovery.__dict__, "improved_pool_count": 2})))
        result = TWGStateEngine().step(DailyStateInput(date="2020-01-02", pools=healthy_pools(), recovery=recovery))
        self.assertTrue(result.recovery_wave_1)
        self.assertTrue(result.recovery_wave_2)
        self.assertEqual(0.65, result.current_cap)

    def test_recovery_cannot_assign_a_cap_when_global_sources_are_not_ready(self):
        recovery = RecoveryInput(
            wave1_marker=True,
            p1_recovery=True,
            improved_pool_count=3,
            core_pool_upgraded=True,
            ng_pool_count_decline=2,
            pressure_decline_ratio=0.4,
            dominant_crisis_pool_velocity_last2=(80.0, 85.0),
        )
        result = TWGStateEngine().step(
            DailyStateInput(date="2020-01-02", pools=healthy_pools(coverage=0.3), recovery=recovery)
        )

        self.assertEqual("NA", result.g_state)
        self.assertFalse(result.recovery_wave_2)
        self.assertIsNone(result.current_cap)


if __name__ == "__main__":
    unittest.main()
