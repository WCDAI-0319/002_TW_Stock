import unittest

import pandas as pd

from CODE.rapid20.d58_proxy_quick_exit import replay_d58_quick_exit


class Rapid20D58ProxyQuickExitTests(unittest.TestCase):
    def test_releases_at_next_open_after_five_day_no_ignite_check(self):
        dates = pd.bdate_range("2018-01-02", periods=12)
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["WEAK_IGNITION"]})
        market = pd.DataFrame({"date": dates, "code": ["2330"] * len(dates), "open": [100] * len(dates), "high": [103] * len(dates), "low": [95] * len(dates), "close": [100] * len(dates)})

        trade = replay_d58_quick_exit(entries, market, "D58-QE-05BD-NOIGNITE-NEXTOPEN")

        self.assertEqual("d5_quick_failure_next_open", trade.loc[0, "exit_reason"])
        self.assertEqual("2018-01-10", trade.loc[0, "exit_date"])
        self.assertEqual(6, trade.loc[0, "holding_bd"])


if __name__ == "__main__":
    unittest.main()
