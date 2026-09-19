import unittest

import pandas as pd


class Job2GCompositionEvaluationTests(unittest.TestCase):
    def test_signal_day_cap_is_joined_without_changing_the_trade_return(self):
        from CODE.research.evaluate_job2_g_composition import apply_g_cap

        trades = pd.DataFrame(
            {
                "signal_date": ["2020-01-02", "2020-01-03"],
                "realized_return": [0.10, -0.10],
            }
        )
        ledger = pd.DataFrame(
            {
                "decision_date": ["2020-01-02", "2020-01-03"],
                "g_state": ["GREEN", "ORANGE"],
                "current_cap": [1.0, 0.5],
            }
        )

        actual = apply_g_cap(trades, ledger)

        self.assertEqual([0.10, -0.10], actual["realized_return"].tolist())
        self.assertEqual([0.10, -0.05], actual["cap_equivalent_return"].tolist())

    def test_missing_signal_day_cap_fails_closed(self):
        from CODE.research.evaluate_job2_g_composition import apply_g_cap

        trades = pd.DataFrame({"signal_date": ["2020-01-02"], "realized_return": [0.10]})
        ledger = pd.DataFrame({"decision_date": ["2020-01-02"], "g_state": ["NA"], "current_cap": [None]})

        with self.assertRaises(ValueError):
            apply_g_cap(trades, ledger)

    def test_summary_reports_loss_avoidance_as_a_positive_amount(self):
        from CODE.research.evaluate_job2_g_composition import independent_trade_summary

        summary, _ = independent_trade_summary(
            pd.DataFrame(
                {
                    "signal_date": ["2020-01-02", "2020-01-03"],
                    "realized_return": [0.10, -0.10],
                    "cap_equivalent_return": [0.10, -0.05],
                    "current_cap": [1.0, 0.5],
                }
            )
        )

        self.assertAlmostEqual(0.05, summary.loc[0, "negative_return_avoided"])
