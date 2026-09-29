import unittest

import pandas as pd

from CODE.research.run_job4_target_weight_portfolio import (
    compute_code_targets,
    replay_year_target_weight,
    residual_capacity_funding,
    select_target_orders,
    validate_development_dates,
)


class TargetWeightSemanticsTests(unittest.TestCase):
    def current(self, rows):
        return pd.DataFrame(rows, columns=["code", "current_notional", "tradable"])

    def valid(self, rows):
        return pd.DataFrame(rows, columns=["code", "score"])

    def test_full_deployment_reaches_g_times_nav(self):
        result = compute_code_targets(
            self.current([]), self.valid([("A", 1.0), ("B", 1.0)]), nav=100.0, g_cap=0.8
        )
        self.assertAlmostEqual(80.0, result.target_notional.sum())

    def test_new_stronger_candidate_is_funded_when_old_engine_has_no_residual(self):
        current = self.current([("A", 80.0, True)])
        valid = self.valid([("A", 1.0), ("B", 3.0)])
        self.assertEqual(0.0, residual_capacity_funding(current_gross=80.0, nav=100.0, g_cap=0.8))
        result = compute_code_targets(current, valid, nav=100.0, g_cap=0.8).set_index("code")
        self.assertAlmostEqual(20.0, result.loc["A", "target_notional"])
        self.assertAlmostEqual(60.0, result.loc["B", "target_notional"])
        self.assertLess(result.loc["A", "delta_notional"], 0)
        self.assertGreater(result.loc["B", "delta_notional"], 0)

    def test_score_change_rebalances_both_sides_without_changing_gross_target(self):
        current = self.current([("A", 40.0, True), ("B", 40.0, True)])
        result = compute_code_targets(
            current, self.valid([("A", 1.0), ("B", 3.0)]), nav=100.0, g_cap=0.8
        ).set_index("code")
        self.assertAlmostEqual(-20.0, result.loc["A", "delta_notional"])
        self.assertAlmostEqual(20.0, result.loc["B", "delta_notional"])

    def test_equal_scores_receive_equal_code_exposure(self):
        result = compute_code_targets(
            self.current([]), self.valid([("A", 1.0), ("B", 1.0), ("C", 1.0)]), nav=90.0, g_cap=1.0
        )
        self.assertEqual([30.0, 30.0, 30.0], result.target_notional.tolist())

    def test_g_change_contracts_and_expands_targets(self):
        valid = self.valid([("A", 1.0), ("B", 1.0)])
        current = self.current([("A", 40.0, True), ("B", 40.0, True)])
        low = compute_code_targets(current, valid, nav=100.0, g_cap=0.5)
        high = compute_code_targets(current, valid, nav=100.0, g_cap=0.8)
        self.assertAlmostEqual(50.0, low.target_notional.sum())
        self.assertAlmostEqual(80.0, high.target_notional.sum())

    def test_duplicate_identities_do_not_duplicate_code_target(self):
        result = compute_code_targets(
            self.current([]), self.valid([("A", 1.0), ("A", 1.0), ("B", 1.0)]), nav=100.0, g_cap=0.8
        )
        self.assertEqual(["A", "B"], result.code.tolist())
        self.assertEqual([40.0, 40.0], result.target_notional.tolist())

    def test_invalid_code_gets_zero_and_cap_is_redistributed(self):
        current = self.current([("A", 40.0, True), ("B", 40.0, True)])
        result = compute_code_targets(current, self.valid([("B", 1.0)]), nav=100.0, g_cap=0.8).set_index("code")
        self.assertEqual(0.0, result.loc["A", "target_notional"])
        self.assertEqual(80.0, result.loc["B", "target_notional"])

    def test_untradable_exposure_is_locked_and_reduces_deployable_budget(self):
        current = self.current([("A", 60.0, False)])
        result = compute_code_targets(current, self.valid([("B", 1.0)]), nav=100.0, g_cap=0.8).set_index("code")
        self.assertEqual(60.0, result.loc["A", "target_notional"])
        self.assertEqual(20.0, result.loc["B", "target_notional"])
        self.assertTrue(result.loc["A", "locked"])

    def test_permutation_invariant(self):
        current = self.current([("B", 20.0, True), ("A", 60.0, True)])
        valid = self.valid([("B", 3.0), ("A", 1.0)])
        left = compute_code_targets(current, valid, nav=100.0, g_cap=0.8)
        right = compute_code_targets(current.iloc[::-1], valid.iloc[::-1], nav=100.0, g_cap=0.8)
        pd.testing.assert_frame_equal(left, right)

    def test_conservation_subject_to_locked_exposure(self):
        current = self.current([("LOCK", 90.0, False)])
        result = compute_code_targets(current, self.valid([("A", 1.0)]), nav=100.0, g_cap=0.8)
        self.assertEqual(90.0, result.target_notional.sum())
        self.assertEqual(10.0, result.cap_shortfall.max())

    def test_sealed_2026_dates_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "sealed 2026"):
            validate_development_dates(pd.to_datetime(["2025-12-31", "2026-01-02"]))

    def test_liquidity_cap_uses_prior_session_volume_not_execution_day_volume(self):
        dates = pd.to_datetime(["2025-01-02", "2025-01-03"])
        trades = pd.DataFrame({
            "trade_id": [1], "code": ["0001"],
            "signal_date": [dates[0]], "entry_date": [dates[1]],
            "exit_date": [pd.Timestamp("2025-01-06")], "m_score": [1.0],
        })
        market = pd.DataFrame({
            "date": dates, "code": ["0001", "0001"],
            "open": [10.0, 10.0], "close": [10.0, 10.0],
            "volume": [100.0, 10000.0],
        })
        caps = {dates[0]: 0.0, dates[1]: 1.0}
        _, exact, _, _ = replay_year_target_weight(
            trades, market, caps, dates, initial_capital=1000.0,
        )
        _, capped, _, stats = replay_year_target_weight(
            trades, market, caps, dates, initial_capital=1000.0,
            liquidity_fraction_prior_session=0.05,
        )
        self.assertAlmostEqual(1000.0, exact.notional.sum())
        self.assertAlmostEqual(50.0, capped.notional.sum())
        self.assertEqual(1, stats["liquidity_capped_actions"])
        self.assertTrue(stats["all_open_cap_invariants_pass"])
        _, inventory_limited, _, _ = replay_year_target_weight(
            trades, market, caps, dates, initial_capital=1000.0,
            liquidity_inventory_fraction_prior_session=0.05,
        )
        self.assertAlmostEqual(50.0, inventory_limited.notional.sum())

    def test_replay_rejects_2026_lifecycle_dates_even_with_2025_signal(self):
        trades = pd.DataFrame(
            {
                "code": ["0001"],
                "signal_date": pd.to_datetime(["2025-12-30"]),
                "entry_date": pd.to_datetime(["2025-12-31"]),
                "exit_date": pd.to_datetime(["2026-01-02"]),
                "m_score": [1.0],
            }
        )
        with self.assertRaisesRegex(ValueError, "sealed 2026"):
            replay_year_target_weight(
                trades,
                pd.DataFrame(columns=["date", "code", "open", "close"]),
                {},
                pd.DatetimeIndex([]),
            )

    def test_replay_reduces_existing_code_to_fund_next_observable_new_code(self):
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2],
                "code": ["0001", "0002"],
                "signal_date": pd.to_datetime(["2025-01-02", "2025-01-03"]),
                "entry_date": pd.to_datetime(["2025-01-03", "2025-01-06"]),
                "exit_date": pd.to_datetime(["2025-01-08", "2025-01-08"]),
                "m_score": [1.0, 1.0],
            }
        )
        dates = pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07"])
        market = pd.DataFrame(
            [(date, code, 10.0, 10.0) for date in dates for code in ("0001", "0002")],
            columns=["date", "code", "open", "close"],
        )
        nav, events, exposure, stats = replay_year_target_weight(
            trades, market, {date: 0.8 for date in dates}, dates, initial_capital=100.0
        )
        day_two = events.loc[events.date.eq(pd.Timestamp("2025-01-06"))]
        self.assertEqual(["TARGET_DECREASE", "TARGET_INCREASE"], day_two.event_type.tolist())
        self.assertEqual(["0001", "0002"], day_two.code.tolist())
        self.assertAlmostEqual(80.0, nav.loc[nav.date.eq(pd.Timestamp("2025-01-06")), "gross_open"].iloc[0])
        weights = exposure.loc[exposure.date.eq(pd.Timestamp("2025-01-06"))].set_index("code").portfolio_weight
        self.assertAlmostEqual(0.4, weights["0001"])
        self.assertAlmostEqual(0.4, weights["0002"])
        self.assertEqual(1, stats["new_code_funded_at_prior_g_cap"])

    def test_replay_accounts_untradable_excess_as_locked_not_executable_breach(self):
        trades = pd.DataFrame(
            {
                "trade_id": [1], "code": ["0001"],
                "signal_date": pd.to_datetime(["2025-01-02"]),
                "entry_date": pd.to_datetime(["2025-01-03"]),
                "exit_date": pd.to_datetime(["2025-01-08"]), "m_score": [1.0],
            }
        )
        dates = pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])
        market = pd.DataFrame(
            [(dates[0], "0001", 10.0, 10.0), (dates[1], "0001", 10.0, 10.0)],
            columns=["date", "code", "open", "close"],
        )
        nav, _, _, stats = replay_year_target_weight(
            trades, market, {dates[0]: 0.8, dates[1]: 0.8, dates[2]: 0.5}, dates,
            initial_capital=100.0,
        )
        locked_day = nav.loc[nav.date.eq(dates[2])].iloc[0]
        self.assertAlmostEqual(80.0, locked_day.locked_exposure_open)
        self.assertAlmostEqual(30.0, locked_day.locked_cap_excess)
        self.assertEqual(0.0, locked_day.executable_cap_shortfall)
        self.assertTrue(stats["all_open_cap_invariants_pass"])

    def test_fractional_equivalent_execution_is_explicit_and_preserves_quantity(self):
        dates = pd.to_datetime(["2025-01-02", "2025-01-03"])
        trades = pd.DataFrame(
            {
                "trade_id": [1],
                "code": ["0001"],
                "signal_date": [dates[0]],
                "entry_date": [dates[1]],
                "exit_date": [pd.Timestamp("2025-01-06")],
                "m_score": [1.0],
            }
        )
        market = pd.DataFrame(
            {
                "date": dates,
                "code": ["0001", "0001"],
                "open": [30.0, 30.0],
                "close": [30.0, 30.0],
            }
        )

        _, events, _, stats = replay_year_target_weight(
            trades,
            market,
            {dates[0]: 0.0, dates[1]: 1.0},
            dates,
            initial_capital=1000.0,
            execution_abstraction="CONTINUOUS_FRACTIONAL_EQUIVALENT",
        )

        self.assertAlmostEqual(1000.0 / 30.0, events.research_share_quantity.iloc[0])
        self.assertEqual("CONTINUOUS_FRACTIONAL_EQUIVALENT", stats["execution_abstraction"])

    def test_unknown_execution_abstraction_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "execution abstraction"):
            replay_year_target_weight(
                pd.DataFrame(columns=["signal_date", "entry_date", "exit_date", "code"]),
                pd.DataFrame(columns=["date", "code", "open", "close"]),
                {},
                pd.DatetimeIndex([]),
                execution_abstraction="INTEGER_BOARD_LOTS",
            )

    def test_opportunistic_add_reduce_prioritizes_profit_deterioration_and_repeat_conviction(self):
        targets = pd.DataFrame(
            [
                ("R_LOSS", 10.0, -10.0, True, -1.0, -0.2, False),
                ("R_PROFIT", 10.0, -10.0, True, -1.0, 0.5, False),
                ("A_PLAIN", 0.0, 10.0, True, 1.0, 0.0, False),
                ("A_REPEAT", 0.0, 10.0, True, 1.0, 0.0, True),
            ],
            columns=[
                "code",
                "current_notional",
                "delta_notional",
                "tradable",
                "score_change",
                "unrealized_return",
                "repeat_strengthening",
            ],
        )

        selected = select_target_orders(
            targets,
            nav=100.0,
            action_budget_per_side=1,
            priority_mode="OPPORTUNISTIC_ADD_REDUCE",
        )

        self.assertEqual(["R_PROFIT", "A_REPEAT"], selected.code.tolist())


if __name__ == "__main__":
    unittest.main()
