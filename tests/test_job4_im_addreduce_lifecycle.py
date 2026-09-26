import unittest

import pandas as pd

from CODE.research.run_job4_im_addreduce_lifecycle import (
    ALLOCATION_034_WEIGHTS,
    apply_fixed_winner_extension,
    build_im_scores,
    extend_winner_lifecycle_dynamic,
    restore_frozen_lifecycle,
)
from CODE.research.run_job4_target_weight_portfolio import (
    replay_year_target_weight,
    select_target_orders,
)


class Job4ImAddReduceLifecycleTests(unittest.TestCase):
    def score_rows(self):
        return pd.DataFrame(
            {
                "signal_date": pd.to_datetime(["2025-01-02"] * 3),
                "entry_date": pd.to_datetime(["2025-01-03"] * 3),
                "exit_date": pd.to_datetime(["2025-02-03"] * 3),
                "code": ["0001", "0002", "0003"],
                "tier_identity": ["MONSTER50_CORE", "MONSTER50_RADAR", "RAPID20_CORE"],
                "ret20_percentile": [0.9, 0.5, 0.1],
                "i_revenue_available": [True, True, False],
                "i_revenue_confirmed": [True, False, False],
                "current_cap": [0.8, 0.8, 0.8],
                "allocation_fraction": [0.0, 0.0, 0.0],
                "sized_allocation_fraction": [0.0, 0.0, 0.0],
                "m_score": [1.0, 1.0, 1.0],
            }
        )

    def test_im_families_keep_i_and_m_roles_separate(self):
        rows = self.score_rows()
        ret20 = build_im_scores(rows, family="RET20_M", ret20_tilt=1.0)
        revenue = build_im_scores(rows, family="REVENUE_I", revenue_confirmed=1.4, revenue_unconfirmed=0.5)
        integrated = build_im_scores(
            rows,
            family="RET20_M_X_ALLOCATION034_M_X_REVENUE_I",
            ret20_tilt=1.0,
            revenue_confirmed=1.4,
            revenue_unconfirmed=0.5,
        )
        self.assertEqual([1.4, 1.0, 0.6], ret20.m_score.round(10).tolist())
        self.assertEqual([1.4, 0.5, 1.0], revenue.m_score.round(10).tolist())
        expected = [
            1.4 * ALLOCATION_034_WEIGHTS["MONSTER50_CORE"] * 1.4,
            1.0 * ALLOCATION_034_WEIGHTS["MONSTER50_RADAR"] * 0.5,
            0.6 * ALLOCATION_034_WEIGHTS["RAPID20_CORE"],
        ]
        self.assertEqual([round(value, 10) for value in expected], integrated.m_score.round(10).tolist())
        self.assertTrue(integrated.groupby("signal_date").allocation_fraction.sum().eq(0.8).all())

    def test_im_builder_rejects_2026(self):
        rows = self.score_rows()
        rows.loc[0, "exit_date"] = pd.Timestamp("2026-01-02")
        with self.assertRaisesRegex(ValueError, "sealed 2026"):
            build_im_scores(rows, family="RET20_M")

    def test_no_trade_band_suppresses_only_small_target_errors(self):
        targets = pd.DataFrame(
            {
                "code": ["A", "B", "C"],
                "delta_notional": [-2.0, 0.4, 3.0],
                "tradable": [True, True, True],
                "score": [1.0, 1.0, 1.0],
                "current_notional": [20.0, 20.0, 20.0],
                "target_notional": [18.0, 20.4, 23.0],
            }
        )
        selected = select_target_orders(targets, nav=100.0, no_trade_band_bps=50.0)
        self.assertEqual(["A", "C"], selected.code.tolist())

    def test_action_budget_is_per_side_and_preserves_sell_before_buy(self):
        targets = pd.DataFrame(
            {
                "code": ["S1", "S2", "B1", "B2"],
                "delta_notional": [-4.0, -2.0, 3.0, 1.0],
                "tradable": [True] * 4,
                "score": [1.0] * 4,
                "current_notional": [10.0, 10.0, 0.0, 0.0],
                "target_notional": [6.0, 8.0, 3.0, 1.0],
                "score_change": [-0.1, -0.5, 0.2, 0.8],
                "unrealized_return": [0.5, -0.1, 0.0, 0.0],
                "repeat_strengthening": [False, False, False, True],
            }
        )
        selected = select_target_orders(
            targets, nav=100.0, action_budget_per_side=1, priority_mode="CONVICTION"
        )
        self.assertEqual(["S2", "B2"], selected.code.tolist())

    def test_profit_priority_never_turns_a_positive_delta_into_a_sell(self):
        targets = pd.DataFrame(
            {
                "code": ["SELL_GAIN", "SELL_LOSS", "BUY_GAIN"],
                "delta_notional": [-1.0, -1.0, 2.0],
                "tradable": [True] * 3,
                "score": [1.0] * 3,
                "current_notional": [10.0, 10.0, 10.0],
                "target_notional": [9.0, 9.0, 12.0],
                "score_change": [0.0, 0.0, 0.0],
                "unrealized_return": [0.4, -0.2, 0.8],
                "repeat_strengthening": [False] * 3,
            }
        )
        selected = select_target_orders(
            targets, nav=100.0, action_budget_per_side=1, priority_mode="PROFIT_HARVEST"
        )
        self.assertEqual(["SELL_GAIN", "BUY_GAIN"], selected.code.tolist())
        self.assertGreater(selected.loc[selected.code.eq("BUY_GAIN"), "delta_notional"].iloc[0], 0)

    def test_fixed_extension_changes_only_high_signal_percentile(self):
        rows = self.score_rows()
        market = pd.DataFrame(
            [(date, code, 10.0, 10.0) for code in rows.code for date in pd.bdate_range("2025-01-02", "2025-02-14")],
            columns=["date", "code", "open", "close"],
        )
        result = apply_fixed_winner_extension(rows, market, extension_sessions=5, minimum_percentile=0.75)
        self.assertGreater(result.loc[0, "exit_date"], rows.loc[0, "exit_date"])
        self.assertEqual(rows.loc[1, "exit_date"], result.loc[1, "exit_date"])

    def test_restore_frozen_lifecycle_discards_prior_research_extension(self):
        rows = self.score_rows()
        rows["yearly_reset_eligibility_exit_date"] = rows.exit_date
        rows.loc[0, "exit_date"] = pd.Timestamp("2025-02-14")
        result = restore_frozen_lifecycle(rows)
        self.assertEqual(pd.Timestamp("2025-02-03"), result.loc[0, "exit_date"])

    def test_dynamic_extension_uses_only_prior_close_information(self):
        dates = pd.bdate_range("2024-12-02", "2025-02-28")
        close = pd.Series(range(100, 100 + len(dates)), dtype=float)
        market = pd.DataFrame({"date": dates, "code": "0001", "open": close, "close": close})
        rows = pd.DataFrame(
            {
                "signal_date": [pd.Timestamp("2025-01-02")],
                "entry_date": [pd.Timestamp("2025-01-03")],
                "exit_date": [pd.Timestamp("2025-02-03")],
                "code": ["0001"],
                "ret20_percentile": [0.9],
            }
        )
        result = extend_winner_lifecycle_dynamic(rows, market, max_extension_sessions=10)
        self.assertGreater(result.loc[0, "exit_date"], rows.loc[0, "exit_date"])
        changed_future = market.copy()
        changed_future.loc[changed_future.date > result.loc[0, "exit_date"], ["open", "close"]] = 1.0
        rerun = extend_winner_lifecycle_dynamic(rows, changed_future, max_extension_sessions=10)
        self.assertEqual(result.loc[0, "exit_date"], rerun.loc[0, "exit_date"])

    def test_transaction_cost_reduces_nav_and_is_reported(self):
        dates = pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])
        trades = pd.DataFrame(
            {
                "code": ["0001"],
                "signal_date": [dates[0]],
                "entry_date": [dates[1]],
                "exit_date": [pd.Timestamp("2025-01-07")],
                "m_score": [1.0],
            }
        )
        market = pd.DataFrame(
            [(date, "0001", 10.0, 10.0) for date in dates], columns=["date", "code", "open", "close"]
        )
        free, _, _, _ = replay_year_target_weight(trades, market, {date: 0.8 for date in dates}, dates, initial_capital=100.0)
        costly, _, _, stats = replay_year_target_weight(
            trades,
            market,
            {date: 0.8 for date in dates},
            dates,
            initial_capital=100.0,
            transaction_cost_bps=20.0,
        )
        self.assertLess(costly.nav_close.iloc[-1], free.nav_close.iloc[-1])
        self.assertGreater(stats["transaction_cost_ntd"], 0.0)

    def test_no_trade_band_never_overrides_outer_g_cap(self):
        dates = pd.to_datetime(["2025-01-02", "2025-01-03"])
        trades = pd.DataFrame(
            {
                "code": ["0001"],
                "signal_date": [dates[0]],
                "entry_date": [dates[0]],
                "exit_date": [pd.Timestamp("2025-01-06")],
                "m_score": [1.0],
            }
        )
        market = pd.DataFrame(
            [(date, "0001", 10.0, 10.0) for date in dates],
            columns=["date", "code", "open", "close"],
        )
        _, _, _, stats = replay_year_target_weight(
            trades,
            market,
            {dates[0]: 0.8, dates[1]: 0.79},
            dates,
            initial_capital=100.0,
            no_trade_band_bps=500.0,
        )
        self.assertTrue(stats["all_open_cap_invariants_pass"])


if __name__ == "__main__":
    unittest.main()
