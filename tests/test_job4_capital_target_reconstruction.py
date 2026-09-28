"""Reconstruct pre-order targets from a saved exact-target execution ledger."""
import unittest

import pandas as pd

from CODE.research.reconstruct_job4_capital_targets import reconstruct_year


class TargetReconstructionTests(unittest.TestCase):
    def test_one_code_exact_targets_reconcile_to_saved_nav(self):
        dates = pd.to_datetime(["2025-01-02", "2025-01-03"])
        trades = pd.DataFrame({"code": ["1234"], "signal_date": pd.to_datetime(["2025-01-01"]),
                               "entry_date": [dates[0]], "exit_date": pd.to_datetime(["2025-01-06"]),
                               "m_score": [1.0]})
        market = pd.DataFrame({"date": dates, "code": ["1234", "1234"],
                               "open": [10.0, 10.0], "close": [10.0, 10.0]})
        nav = pd.DataFrame({"date": dates, "g_cap_for_open": [1.0, 1.0],
                            "opening_nav": [1_000_000.0, 1_000_000.0],
                            "cash_close": [0.0, 0.0], "gross_close": [1_000_000.0, 1_000_000.0]})
        exposure = pd.DataFrame({"date": dates, "code": ["1234", "1234"],
                                 "notional": [1_000_000.0, 1_000_000.0]})
        g = pd.DataFrame({"decision_date": dates, "g_state": ["GREEN", "GREEN"],
                          "current_cap": [1.0, 1.0]})
        out = reconstruct_year(trades, market, nav, exposure, g)
        self.assertEqual(out["positive_target_rows"], 2)
        self.assertEqual(out["target_weight_p50"], 1.0)
        self.assertEqual(out["target_weight_max"], 1.0)
        self.assertLess(out["max_open_nav_reconciliation_ntd"], 1e-8)

    def test_unheld_active_code_without_open_is_not_assigned_target(self):
        date = pd.Timestamp("2025-01-02")
        trades = pd.DataFrame({"code": ["1234", "5678"],
                               "signal_date": [pd.Timestamp("2025-01-01")] * 2,
                               "entry_date": [date] * 2,
                               "exit_date": [pd.Timestamp("2025-01-06")] * 2,
                               "m_score": [1.0, 1.0]})
        market = pd.DataFrame({"date": [date] * 2, "code": ["1234", "5678"],
                               "open": [10.0, float("nan")], "close": [10.0, float("nan")]})
        nav = pd.DataFrame({"date": [date], "g_cap_for_open": [1.0],
                            "opening_nav": [1_000_000.0], "cash_close": [0.0],
                            "gross_close": [1_000_000.0]})
        exposure = pd.DataFrame({"date": [date], "code": ["1234"],
                                 "notional": [1_000_000.0]})
        g = pd.DataFrame({"decision_date": [date], "g_state": ["GREEN"],
                          "current_cap": [1.0]})
        out = reconstruct_year(trades, market, nav, exposure, g)
        self.assertEqual(out["positive_target_rows"], 1)
        self.assertEqual(out["target_weight_max"], 1.0)


if __name__ == "__main__":
    unittest.main()
