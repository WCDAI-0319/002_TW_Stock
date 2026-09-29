import unittest

import pandas as pd

from CODE.research.run_job4_target_weight_portfolio import (
    apply_residual_deterioration_exit,
    compress_daily_admissions,
    replay_year_target_weight,
    select_target_orders,
    suppress_weak_replacement_candidates,
)


class Job45Action10Tests(unittest.TestCase):
    def test_pool_compression_keeps_existing_code_and_top_quartile_new_admissions(self):
        entries = pd.DataFrame(
            {
                "code": ["0001", "0002", "0003", "0004", "0005"],
                "score": [0.10, 0.20, 0.30, 0.40, 0.01],
            }
        )

        accepted, rejected = compress_daily_admissions(
            entries,
            existing_active_codes={"0005"},
            new_code_quantile=0.75,
        )

        self.assertEqual({"0004", "0005"}, set(accepted.code))
        self.assertEqual({"0001", "0002", "0003"}, set(rejected.code))

    def test_action10_budget_counts_routine_only_and_retains_mandatory_exits(self):
        targets = pd.DataFrame(
            {
                "code": [f"{index:04d}" for index in range(14)],
                "delta_notional": [-100.0] * 4 + [100.0] * 10,
                "target_notional": [0.0] * 4 + [100.0] * 10,
                "current_notional": [100.0] * 4 + [0.0] * 10,
                "tradable": [True] * 14,
                "valid": [False] * 4 + [True] * 10,
                "score": [0.1, 0.2, 0.3, 0.4] + [float(x) for x in range(10, 0, -1)],
                "score_change": [-1.0] * 4 + [1.0] * 10,
                "unrealized_return": [-0.1] * 4 + [0.0] * 10,
                "repeat_strengthening": [False] * 14,
                "newly_valid": [False] * 4 + [True] * 10,
                "mandatory_exit": [True, True, False, False] + [False] * 10,
                "early_exit": [False, False, True, True] + [False] * 10,
            }
        )

        selected = select_target_orders(
            targets,
            nav=10_000.0,
            routine_action_budget_total=10,
            priority_mode="CONVICTION",
        )

        self.assertEqual(12, len(selected))
        self.assertEqual(2, int(selected.mandatory_exit.sum()))
        self.assertLessEqual(int((~selected.mandatory_exit).sum()), 10)
        self.assertGreater(int((selected.delta_notional > 0).sum()), 0)

    def test_mandatory_full_exit_bypasses_discretionary_no_trade_band(self):
        targets = pd.DataFrame(
            {
                "code": ["0001"],
                "delta_notional": [-50.0],
                "target_notional": [0.0],
                "current_notional": [50.0],
                "tradable": [True],
                "valid": [False],
                "score": [float("nan")],
                "mandatory_exit": [True],
            }
        )

        selected = select_target_orders(
            targets,
            nav=10_000.0,
            no_trade_band_bps=100.0,
            routine_action_budget_total=1,
        )

        self.assertEqual(["0001"], selected.code.tolist())
        self.assertTrue(bool(selected.mandatory_exit.iloc[0]))

    def test_replacement_advantage_suppresses_weak_new_admission_at_cap(self):
        targets = pd.DataFrame(
            {
                "code": ["HELD", "WEAK", "STRONG"],
                "delta_notional": [-100.0, 100.0, 100.0],
                "target_notional": [900.0, 100.0, 100.0],
                "current_notional": [1_000.0, 0.0, 0.0],
                "tradable": [True, True, True],
                "valid": [True, True, True],
                "score": [1.0, 1.05, 1.25],
                "score_change": [-0.1, 1.05, 1.25],
                "unrealized_return": [0.0, 0.0, 0.0],
                "repeat_strengthening": [False, False, False],
                "newly_valid": [False, True, True],
                "mandatory_exit": [False, False, False],
                "early_exit": [False, False, False],
            }
        )

        selected = select_target_orders(
            targets,
            nav=10_000.0,
            routine_action_budget_total=10,
            priority_mode="CONVICTION",
            replacement_advantage_ratio=0.10,
            prior_at_cap=True,
        )

        self.assertNotIn("WEAK", set(selected.code))
        self.assertIn("STRONG", set(selected.code))

    def test_replacement_advantage_persistently_excludes_unheld_weak_challenger(self):
        current = pd.DataFrame(
            {
                "code": ["HELD", "WEAK", "STRONG"],
                "current_notional": [1_000.0, 0.0, 0.0],
            }
        )
        valid = pd.DataFrame(
            {
                "code": ["HELD", "WEAK", "STRONG"],
                "score": [1.0, 1.05, 1.30],
            }
        )

        filtered, suppressed = suppress_weak_replacement_candidates(
            valid,
            current,
            prior_at_cap=True,
            replacement_advantage_ratio=0.25,
        )

        self.assertEqual({"HELD", "STRONG"}, set(filtered.code))
        self.assertEqual({"WEAK"}, suppressed)

    def test_residual_deterioration_exit_zeroes_losing_held_target(self):
        targets = pd.DataFrame(
            {
                "code": ["DROP", "WIN", "STABLE"],
                "current_notional": [100.0, 100.0, 100.0],
                "target_notional": [100.0, 100.0, 100.0],
                "delta_notional": [0.0, 0.0, 0.0],
                "score": [0.70, 0.70, 0.90],
                "unrealized_return": [-0.05, 0.05, -0.05],
                "valid": [True, True, True],
            }
        )

        updated = apply_residual_deterioration_exit(
            targets,
            previous_scores={"DROP": 1.0, "WIN": 1.0, "STABLE": 1.0},
            score_drop_ratio=0.25,
        )

        self.assertTrue(bool(updated.loc[updated.code.eq("DROP"), "early_exit"].iloc[0]))
        self.assertEqual(0.0, float(updated.loc[updated.code.eq("DROP"), "target_notional"].iloc[0]))
        self.assertFalse(bool(updated.loc[updated.code.eq("WIN"), "early_exit"].iloc[0]))
        self.assertFalse(bool(updated.loc[updated.code.eq("STABLE"), "early_exit"].iloc[0]))

    def test_replay_enforces_total_routine_budget_and_labels_lifecycle_exceptions(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02", "2025-01-03"]))
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3, 4],
                "code": ["0001", "0002", "0003", "0004"],
                "signal_date": pd.to_datetime(["2025-01-01"] * 4),
                "entry_date": pd.to_datetime(["2025-01-02"] * 4),
                "exit_date": pd.to_datetime(["2025-01-03"] * 4),
                "exit_reason": ["TERMINAL_40BD"] * 4,
                "m_score": [1.0, 2.0, 3.0, 4.0],
            }
        )
        market = pd.DataFrame(
            [
                {"date": date, "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for date in sessions
                for code in trades.code
            ]
        )

        _nav, events, _exposure, stats = replay_year_target_weight(
            trades,
            market,
            {date: 1.0 for date in sessions},
            sessions,
            routine_action_budget_total=2,
            entry_pool_quantile=0.50,
            priority_mode="CONVICTION",
        )

        self.assertEqual(2, int(stats["maximum_routine_actions_per_day"]))
        self.assertEqual(0, int(stats["routine_days_over_budget"]))
        self.assertEqual(2, int(stats["admissions_suppressed"]))
        mandatory = events.loc[events.mandatory_exception]
        self.assertEqual(2, len(mandatory))
        self.assertEqual({"INHERITED_LIFECYCLE_EXIT"}, set(mandatory.mandatory_reason))

    def test_same_day_reentry_can_never_bypass_budget_as_mandatory_exit(self):
        sessions = pd.DatetimeIndex(
            pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])
        )
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3],
                "code": ["0001", "0002", "0001"],
                "signal_date": pd.to_datetime(
                    ["2025-01-01", "2025-01-01", "2025-01-02"]
                ),
                "entry_date": pd.to_datetime(
                    ["2025-01-02", "2025-01-02", "2025-01-03"]
                ),
                "exit_date": pd.to_datetime(
                    ["2025-01-03", "2025-01-03", "2025-01-06"]
                ),
                "exit_reason": ["TERMINAL_40BD", "TERMINAL_40BD", "TERMINAL_40BD"],
                "m_score": [1.0, 1.0, 1.0],
            }
        )
        market = pd.DataFrame(
            [
                {
                    "date": date,
                    "code": code,
                    "open": 10.0,
                    "close": 10.0,
                    "volume": 1_000_000.0,
                }
                for date in sessions
                for code in ("0001", "0002")
            ]
        )

        _nav, events, _exposure, _stats = replay_year_target_weight(
            trades,
            market,
            {date: 1.0 for date in sessions},
            sessions,
            routine_action_budget_total=2,
        )

        reentry_increase = events.loc[
            events.date.eq(pd.Timestamp("2025-01-03"))
            & events.code.eq("0001")
            & events.event_type.eq("TARGET_INCREASE")
        ].iloc[0]
        self.assertTrue(bool(reentry_increase.routine_action))
        self.assertFalse(bool(reentry_increase.mandatory_exception))
        self.assertEqual("", reentry_increase.mandatory_reason)

    def test_untradable_lifecycle_exit_remains_mandatory_until_next_tradable_open(self):
        sessions = pd.DatetimeIndex(
            pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])
        )
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3],
                "code": ["0001", "0002", "0003"],
                "signal_date": pd.to_datetime(
                    ["2025-01-01", "2025-01-01", "2025-01-03"]
                ),
                "entry_date": pd.to_datetime(
                    ["2025-01-02", "2025-01-02", "2025-01-06"]
                ),
                "exit_date": pd.to_datetime(
                    ["2025-01-03", "2025-01-03", "2025-01-06"]
                ),
                "exit_reason": ["TERMINAL_40BD", "TERMINAL_40BD", "TERMINAL_40BD"],
                "m_score": [1.0, 1.0, 2.0],
            }
        )
        market = pd.DataFrame(
            [
                {"date": pd.Timestamp("2025-01-02"), "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for code in ("0001", "0002")
            ]
            + [
                {"date": pd.Timestamp("2025-01-06"), "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for code in ("0001", "0002", "0003")
            ]
        )

        _nav, events, _exposure, _stats = replay_year_target_weight(
            trades,
            market,
            {date: 1.0 for date in sessions},
            sessions,
            routine_action_budget_total=2,
        )

        resumed = events.loc[events.date.eq(pd.Timestamp("2025-01-06"))]
        lifecycle = resumed.loc[
            resumed.code.isin(["0001", "0002"])
            & resumed.mandatory_reason.eq("INHERITED_LIFECYCLE_EXIT")
        ]
        self.assertEqual({"0001", "0002"}, set(lifecycle.code))
        self.assertTrue(lifecycle.event_type.eq("TARGET_DECREASE").all())
        new_entry = resumed.loc[
            resumed.code.eq("0003") & resumed.event_type.eq("TARGET_INCREASE")
        ].iloc[0]
        self.assertTrue(bool(new_entry.routine_action))


if __name__ == "__main__":
    unittest.main()
