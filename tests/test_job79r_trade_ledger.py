import unittest

import pandas as pd

from CODE.job1.job79r_trade_ledger import decorate_independent_ledger, summarize_independent_ledger


class Job79rTradeLedgerTests(unittest.TestCase):
    def test_decorates_trade_with_path_extremes_and_peak_to_exit_giveback(self):
        trades = pd.DataFrame(
            [{
                "signal_date": "2025-01-02", "code": "2330", "entry_date": "2025-01-03",
                "entry_price": 100.0, "exit_date": "2025-01-07", "exit_price": 108.0,
                "realized_return": 0.08,
            }]
        )
        market = pd.DataFrame(
            {
                "date": ["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07"],
                "code": ["2330"] * 4,
                "open": [99, 100, 110, 108],
                "high": [100, 105, 120, 112],
                "low": [98, 95, 98, 102],
                "close": [99, 104, 115, 108],
            }
        )

        result = decorate_independent_ledger(trades, market, policy_id="FIXED")

        self.assertAlmostEqual(0.20, result.loc[0, "mfe"])
        self.assertAlmostEqual(-0.05, result.loc[0, "mae"])
        self.assertAlmostEqual(0.12, result.loc[0, "peak_to_exit_giveback"])
        self.assertEqual(2025, result.loc[0, "signal_year"])
        self.assertEqual("FIXED", result.loc[0, "policy_id"])

    def test_rejects_sealed_2026_trade_or_market_input(self):
        trades = pd.DataFrame(
            [{
                "signal_date": "2026-01-02", "code": "2330", "entry_date": "2026-01-03",
                "entry_price": 100.0, "exit_date": "2026-01-06", "exit_price": 100.0,
                "realized_return": 0.0,
            }]
        )
        market = pd.DataFrame(columns=["date", "code", "open", "high", "low", "close"])

        with self.assertRaisesRegex(ValueError, "2026"):
            decorate_independent_ledger(trades, market, policy_id="FIXED")

    def test_summarizes_independent_nonportfolio_trade_statistics(self):
        ledger = pd.DataFrame(
            {
                "realized_return": [0.10, -0.05, 0.20],
                "holding_bd": [2, 4, 6],
                "mfe": [0.12, 0.01, 0.25],
                "mae": [-0.02, -0.08, -0.01],
                "peak_to_exit_giveback": [0.02, 0.06, 0.05],
            }
        )

        result = summarize_independent_ledger(ledger)

        self.assertEqual(3, result["trade_count"])
        self.assertAlmostEqual(0.30 / 0.05, result["profit_factor"])
        self.assertAlmostEqual(0.25, result["profit_sum"])
        self.assertEqual("NON_PORTFOLIO_INDEPENDENT_TRADE_SUM", result["profit_sum_basis"])


if __name__ == "__main__":
    unittest.main()
