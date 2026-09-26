import unittest

import numpy as np
import pandas as pd

from CODE.research.run_job2_block_g_portfolio_nav import _assert_trade_timing, deployment_notionals, execution_cap_with_buffer, is_next_observable_session, is_valid_frozen_exit_price, locked_exposure_at_open, reduce_lots_to_cap, reduce_tradable_lots_to_cap, resolve_exit_execution_price, forced_exit_at_first_tradable_open


class PortfolioNavTests(unittest.TestCase):
    def test_deployment_notionals_respect_admissible_sizing_weights(self):
        new = pd.DataFrame({"sized_allocation_fraction": [0.1, 0.3]})
        actual = deployment_notionals(new, entry_notional=100.0)
        self.assertTrue(np.allclose([25.0, 75.0], actual))

    def test_deployment_notionals_preserve_equal_score_baseline(self):
        new = pd.DataFrame({"sized_allocation_fraction": [1.0, 1.0, 1.0]})
        actual = deployment_notionals(new, entry_notional=90.0)
        self.assertTrue(np.allclose([30.0, 30.0, 30.0], actual))

    def test_locked_exposure_is_reported_separately_from_a_cap_shortfall(self):
        lots = pd.DataFrame(
            {"shares": [2.0, 3.0], "locked_due_g0": [True, False], "open_price": [10.0, 20.0]}
        )
        count, notional = locked_exposure_at_open(lots)
        self.assertEqual(1, count)
        self.assertEqual(20.0, notional)

    def test_locked_lot_exits_only_on_first_later_tradable_open(self):
        lots = pd.DataFrame({"shares": [2.0], "locked_due_g0": [True], "tradable": [True], "open_price": [10.0]})
        remaining, proceeds = forced_exit_at_first_tradable_open(lots)
        self.assertTrue(remaining.empty)
        self.assertEqual(20.0, proceeds)

    def test_execution_buffer_can_only_reduce_the_formal_g_cap(self):
        self.assertAlmostEqual(0.95, execution_cap_with_buffer(1.0, 0.95))
        self.assertAlmostEqual(0.0, execution_cap_with_buffer(0.0, 0.95))

    def test_gap_up_target_uses_observed_open_without_changing_exit_trigger_date(self):
        price, convention = resolve_exit_execution_price(65.52, open_price=70.7, high=70.7, low=70.7, close=70.7)
        self.assertAlmostEqual(70.7, price)
        self.assertEqual("GAP_UP_TARGET_OPEN", convention)

    def test_empty_lot_book_has_no_cap_reduction_or_shortfall(self):
        result, sold_value, shortfall = reduce_tradable_lots_to_cap(
            pd.DataFrame(columns=["shares", "tradable"]), cap_value=0.0
        )
        self.assertTrue(result.empty)
        self.assertEqual(0.0, sold_value)
        self.assertEqual(0.0, shortfall)

    def test_untradable_lot_is_not_synthetically_sold_and_shortfall_is_exposed(self):
        lots = pd.DataFrame(
            {"shares": [10.0, 10.0], "open_price": [10.0, 10.0], "tradable": [False, True]}
        )
        result, sold_value, shortfall = reduce_tradable_lots_to_cap(lots, cap_value=50.0)
        self.assertAlmostEqual(100.0, result.loc[0, "shares"] * result.loc[0, "open_price"])
        self.assertAlmostEqual(100.0, sold_value)
        self.assertAlmostEqual(50.0, shortfall)

    def test_intraday_target_exit_is_valid_when_it_is_inside_the_observed_range(self):
        self.assertTrue(is_valid_frozen_exit_price(177.1, open_price=180.0, high=185.0, low=165.0, close=176.5))

    def test_next_observable_session_is_code_specific_not_global_calendar_specific(self):
        observed = pd.to_datetime(["2018-04-17", "2018-04-19"])
        self.assertTrue(is_next_observable_session(observed, pd.Timestamp("2018-04-17"), pd.Timestamp("2018-04-19")))

    def test_delayed_entry_uses_one_additional_code_observable_open(self):
        signal = pd.Timestamp("2018-04-17")
        trades = pd.DataFrame({
            "code": ["0001"], "signal_date": [signal], "entry_date": [pd.Timestamp("2018-04-23")],
            "current_cap": [0.8], "entry_delay_sessions": [1],
        })
        market = pd.DataFrame({
            "code": ["0001", "0001", "0001"],
            "date": pd.to_datetime(["2018-04-17", "2018-04-19", "2018-04-23"]),
        })
        _assert_trade_timing(trades, market, {signal: 0.8})

    def test_delayed_entry_rejects_a_non_observable_offset(self):
        signal = pd.Timestamp("2018-04-17")
        trades = pd.DataFrame({
            "code": ["0001"], "signal_date": [signal], "entry_date": [pd.Timestamp("2018-04-19")],
            "current_cap": [0.8], "entry_delay_sessions": [1],
        })
        market = pd.DataFrame({
            "code": ["0001", "0001", "0001"],
            "date": pd.to_datetime(["2018-04-17", "2018-04-19", "2018-04-23"]),
        })
        with self.assertRaisesRegex(ValueError, "not-next-observable-open timing"):
            _assert_trade_timing(trades, market, {signal: 0.8})

    def test_opening_cap_reduction_never_expands_a_lot_or_exceeds_cap(self):
        lots = pd.DataFrame(
            {"shares": [10.0, 20.0], "open_price": [10.0, 10.0]}
        )
        result, sold_value = reduce_lots_to_cap(lots, cap_value=150.0)
        self.assertAlmostEqual(150.0, (result.shares * result.open_price).sum())
        self.assertAlmostEqual(150.0, sold_value)
        self.assertTrue((result.shares <= lots.shares).all())


if __name__ == "__main__":
    unittest.main()
