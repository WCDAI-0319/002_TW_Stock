import unittest

import pandas as pd

from CODE.rapid20.d62_proxy_failure_exit import apply_d62_failure_exit


class Rapid20D62ProxyFailureExitTests(unittest.TestCase):
    def setUp(self):
        self.trades = pd.DataFrame(
            {
                "signal_date": ["2018-01-02"],
                "entry_date": ["2018-01-03"],
                "exit_date": ["2018-01-16"],
                "code": ["2330"],
                "entry_price": [100.0],
                "exit_price": [90.0],
                "holding_bd": [10],
                "realized_return": [-0.10],
            }
        )

    def test_d1_close_down_releases_at_following_open(self):
        dates = pd.bdate_range("2018-01-03", periods=10)
        market = pd.DataFrame(
            {"date": dates, "code": ["2330"] * 10, "open": [100, 96] + [95] * 8,
             "high": [101] * 10, "low": [94] * 10, "close": [98] + [95] * 9}
        )

        output = apply_d62_failure_exit(self.trades, market, "D62-F1-D1-CLOSE-DOWN-NEXTOPEN")

        self.assertEqual("d1_close_down_next_open", output.loc[0, "exit_reason"])
        self.assertEqual("2018-01-04", output.loc[0, "exit_date"])
        self.assertAlmostEqual(-0.04, output.loc[0, "realized_return"])

    def test_d3_mfe_below_four_percent_releases_at_fourth_open(self):
        dates = pd.bdate_range("2018-01-03", periods=10)
        market = pd.DataFrame(
            {"date": dates, "code": ["2330"] * 10, "open": [100, 101, 100, 97] + [95] * 6,
             "high": [103, 102, 101] + [100] * 7, "low": [99] * 10, "close": [101, 100, 99] + [95] * 7}
        )

        output = apply_d62_failure_exit(self.trades, market, "D62-F2-D3-MFE4-NEXTOPEN")

        self.assertEqual("d3_mfe_lt4_next_open", output.loc[0, "exit_reason"])
        self.assertEqual("2018-01-08", output.loc[0, "exit_date"])
        self.assertAlmostEqual(-0.03, output.loc[0, "realized_return"])

    def test_overlay_keeps_a_trade_that_already_exited_before_decision(self):
        trades = self.trades.copy()
        trades.loc[0, "exit_date"] = "2018-01-03"
        trades.loc[0, "exit_price"] = 130.0
        trades.loc[0, "realized_return"] = 0.30
        trades.loc[0, "holding_bd"] = 1
        dates = pd.bdate_range("2018-01-03", periods=10)
        market = pd.DataFrame(
            {"date": dates, "code": ["2330"] * 10, "open": [100, 96] + [95] * 8,
             "high": [101] * 10, "low": [94] * 10, "close": [98] + [95] * 9}
        )

        output = apply_d62_failure_exit(trades, market, "D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN")

        self.assertEqual("base_exit", output.loc[0, "exit_reason"])
        self.assertAlmostEqual(0.30, output.loc[0, "realized_return"])


if __name__ == "__main__":
    unittest.main()
