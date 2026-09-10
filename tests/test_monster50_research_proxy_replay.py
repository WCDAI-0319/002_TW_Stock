import unittest

import pandas as pd

from CODE.monster50.research_proxy_replay import (
    build_research_proxy_snapshot,
    filter_ordinary_equity_rows,
    replay_fixed_research_proxy_trades,
)


class Monster50ResearchProxyReplayTests(unittest.TestCase):
    def test_filters_to_the_industry_reconstruction_ordinary_equity_universe(self):
        rows = pd.DataFrame(
            [{"code": code} for code in ("0050", "006201", "1101", "2330", "12A4")]
        )

        filtered = filter_ordinary_equity_rows(rows)

        self.assertEqual(filtered["code"].tolist(), ["1101", "2330"])

    def test_snapshot_uses_dated_membership_and_excludes_quarantined_rows(self):
        dates = pd.bdate_range("2017-01-02", periods=65)
        market = pd.DataFrame(
            [
                {
                    "date": date,
                    "code": code,
                    "open": 10 + index,
                    "high": 10.5 + index,
                    "low": 9.5 + index,
                    "close": 10 + index,
                    "volume": 1000,
                    "ca_quarantine60": code == "0002" and index == 64,
                }
                for code in ("0001", "0002")
                for index, date in enumerate(dates)
            ]
        )
        intervals = pd.DataFrame(
            [
                {
                    "code": "0001",
                    "industry_code": "A",
                    "valid_from": "2017-01-01",
                    "valid_to": "2017-12-31",
                },
                {
                    "code": "0002",
                    "industry_code": "A",
                    "valid_from": "2017-01-01",
                    "valid_to": "2017-12-31",
                },
            ]
        )

        snapshot = build_research_proxy_snapshot(market, intervals)

        self.assertTrue(snapshot["decision_time_only"].all())
        self.assertNotIn((dates[-1], "0002"), set(zip(snapshot["date"], snapshot["code"])))
        self.assertIn("industry_rs20", snapshot.columns)
        self.assertIn("stock_vs_ind20", snapshot.columns)

    def test_snapshot_fails_closed_when_a_market_row_has_no_dated_industry(self):
        market = pd.DataFrame(
            [
                {
                    "date": "2017-01-02",
                    "code": "0001",
                    "open": 10,
                    "high": 10,
                    "low": 10,
                    "close": 10,
                    "volume": 1000,
                    "ca_quarantine60": False,
                }
            ]
        )
        intervals = pd.DataFrame(columns=["code", "industry_code", "valid_from", "valid_to"])

        with self.assertRaisesRegex(ValueError, "dated industry"):
            build_research_proxy_snapshot(market, intervals)

    def test_replay_enters_next_open_and_applies_d10_failure_exit_next_open(self):
        dates = pd.bdate_range("2017-01-02", periods=14)
        market = pd.DataFrame(
            [
                {
                    "date": date,
                    "code": "0001",
                    "open": 10,
                    "high": 10,
                    "low": 10,
                    "close": 10,
                }
                for index, date in enumerate(dates)
            ]
        )
        candidates = pd.DataFrame(
            [{"date": dates[0], "code": "0001", "entry_tier": "STRONG_CORE"}]
        )

        trades = replay_fixed_research_proxy_trades(candidates, market)

        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["entry_date"], dates[1])
        self.assertEqual(trades.iloc[0]["exit_date"], dates[12])
        self.assertEqual(trades.iloc[0]["exit_reason"], "D44_PROOF_FAILURE")


if __name__ == "__main__":
    unittest.main()
