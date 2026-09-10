import unittest

import pandas as pd

from CODE.monster50.tuning_replay import apply_early_failure_exit, compute_path_diagnostics


class Monster50TuningReplayTests(unittest.TestCase):
    def test_computes_mfe_mae_and_peak_giveback_from_observed_trade_path(self):
        trade = pd.DataFrame(
            [{
                "signal_date": "2018-01-02", "code": "1101", "entry_date": "2018-01-03",
                "entry_price": 10.0, "exit_date": "2018-01-08", "exit_price": 11.0,
                "realized_return": 0.1,
            }]
        )
        market = pd.DataFrame(
            [
                {"date": "2018-01-03", "code": "1101", "open": 10, "high": 10.2, "low": 9.8, "close": 10},
                {"date": "2018-01-04", "code": "1101", "open": 10, "high": 12, "low": 9.5, "close": 11.5},
                {"date": "2018-01-05", "code": "1101", "open": 11.4, "high": 11.6, "low": 10.8, "close": 11},
                {"date": "2018-01-08", "code": "1101", "open": 11, "high": 11.1, "low": 10.9, "close": 11},
            ]
        )

        diagnostics = compute_path_diagnostics(trade, market)

        self.assertAlmostEqual(diagnostics.iloc[0]["mfe"], 0.2)
        self.assertAlmostEqual(diagnostics.iloc[0]["mae"], -0.05)
        self.assertAlmostEqual(diagnostics.iloc[0]["peak_to_exit_giveback"], 0.1)
        self.assertEqual(diagnostics.iloc[0]["time_to_mfe_bd"], 1)
        self.assertAlmostEqual(diagnostics.iloc[0]["mfe_d2"], 0.2)

    def test_early_failure_exit_executes_next_open_only_when_baseline_is_still_active(self):
        trades = pd.DataFrame(
            [{
                "signal_date": "2018-01-02", "code": "1101", "entry_tier": "STRONG_BROAD",
                "entry_date": "2018-01-03", "entry_price": 10.0, "exit_date": "2018-01-10",
                "exit_price": 9.0, "holding_bd": 5, "exit_reason": "D42_TERMINAL",
                "realized_return": -0.1,
            }]
        )
        market = pd.DataFrame(
            [
                {"date": date, "code": "1101", "open": value, "high": value, "low": value, "close": value}
                for date, value in (
                    ("2018-01-03", 10.0), ("2018-01-04", 9.8), ("2018-01-05", 9.6),
                    ("2018-01-08", 9.4), ("2018-01-09", 9.2), ("2018-01-10", 9.0),
                )
            ]
        )

        tuned = apply_early_failure_exit(trades, market, check_bd=2, min_mfe=0.01, max_drawdown=-0.03)

        self.assertEqual(tuned.iloc[0]["exit_date"], pd.Timestamp("2018-01-08"))
        self.assertEqual(tuned.iloc[0]["exit_reason"], "TUNE_EARLY_FAILURE_D2")
        self.assertAlmostEqual(tuned.iloc[0]["realized_return"], -0.06)


if __name__ == "__main__":
    unittest.main()
