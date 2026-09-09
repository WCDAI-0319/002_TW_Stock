import unittest

import pandas as pd

from CODE.rapid20.d46_proxy_replay import replay_d46_candidate, replay_d46_fast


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

    def test_max_branch_holds_to_forty_percent_target_or_twentieth_close(self):
        dates = pd.bdate_range("2018-01-02", periods=22)
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["STRONG_IGNITION"]})
        market = pd.DataFrame({
            "date": dates,
            "code": ["2330"] * len(dates),
            "open": [100] * len(dates),
            "high": [110] * 20 + [141, 110],
            "low": [95] * len(dates),
            "close": [100] * len(dates),
        })

        trades = replay_d46_candidate(entries, market, "D46-MAX-T40-20BD")

        self.assertEqual(1, len(trades))
        self.assertEqual("target_40pct", trades.loc[0, "exit_reason"])
        self.assertEqual(20, trades.loc[0, "holding_bd"])
        self.assertAlmostEqual(0.40, trades.loc[0, "realized_return"])

    def test_balanced_branch_exits_next_open_after_day_five_failure(self):
        dates = pd.bdate_range("2018-01-02", periods=18)
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["STRONG_IGNITION"]})
        market = pd.DataFrame({
            "date": dates,
            "code": ["2330"] * len(dates),
            "open": [100, 101, 100, 99, 98, 97, 96] + [96] * 11,
            "high": [101] * len(dates),
            "low": [95] * len(dates),
            "close": [100, 100, 99, 98, 97, 96, 95] + [95] * 11,
        })

        trades = replay_d46_candidate(entries, market, "D46-BAL-HIT30-TRAIL12-15BD")

        self.assertEqual(1, len(trades))
        self.assertEqual("day5_failure_next_open", trades.loc[0, "exit_reason"])
        self.assertEqual("2018-01-10", trades.loc[0, "exit_date"])
        self.assertAlmostEqual(96 / 101 - 1, trades.loc[0, "realized_return"])

    def test_balanced_branch_uses_trailing_stop_after_activation(self):
        dates = pd.bdate_range("2018-01-02", periods=18)
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["STRONG_IGNITION"]})
        market = pd.DataFrame({
            "date": dates,
            "code": ["2330"] * len(dates),
            "open": [100] * len(dates),
            "high": [101, 102, 103, 104, 105, 131, 135, 134] + [110] * 10,
            "low": [99, 99, 99, 99, 99, 120, 117, 115] + [100] * 10,
            "close": [100, 101, 102, 103, 104, 130, 133, 116] + [100] * 10,
        })

        trades = replay_d46_candidate(entries, market, "D46-BAL-HIT30-TRAIL12-15BD")

        self.assertEqual("trail_12pct", trades.loc[0, "exit_reason"])
        self.assertAlmostEqual(0.188, trades.loc[0, "realized_return"])


if __name__ == "__main__":
    unittest.main()
