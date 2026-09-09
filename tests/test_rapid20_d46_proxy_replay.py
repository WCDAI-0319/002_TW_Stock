import unittest

import pandas as pd

from CODE.rapid20.d46_proxy_replay import replay_d46_fast


class Rapid20D46ProxyReplayTests(unittest.TestCase):
    def test_exits_at_target_when_high_reaches_thirty_percent_within_ten_sessions(self):
        entries = pd.DataFrame({"date": ["2018-01-02"], "code": ["2330"], "entry_tier": ["STRONG_IGNITION"]})
        dates = pd.bdate_range("2018-01-02", periods=11)
        market = pd.DataFrame({"date": dates, "code": ["2330"] * len(dates), "open": [100] * len(dates), "high": [110, 110, 131] + [110] * 8, "close": [100] * len(dates)})

        trades = replay_d46_fast(entries, market)

        self.assertEqual(1, len(trades))
        self.assertEqual("2018-01-03", trades.loc[0, "entry_date"])
        self.assertEqual("target_30pct", trades.loc[0, "exit_reason"])
        self.assertAlmostEqual(0.30, trades.loc[0, "realized_return"])

    def test_uses_tenth_session_close_when_target_is_not_reached(self):
        dates = pd.bdate_range("2018-01-02", periods=12)
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["STRONG_IGNITION"]})
        market = pd.DataFrame({"date": dates, "code": ["2330"] * len(dates), "open": [100] * len(dates), "high": [110] * len(dates), "close": [100] * 10 + [108, 100]})

        trades = replay_d46_fast(entries, market)

        self.assertEqual("max_hold_10bd", trades.loc[0, "exit_reason"])
        self.assertAlmostEqual(0.08, trades.loc[0, "realized_return"])


if __name__ == "__main__":
    unittest.main()
