import unittest

import pandas as pd

from CODE.research.job3_rescue_replacement_engine import choose_replacements
from CODE.research.run_job2_block_g_portfolio_nav import replay_year


class ReplacementEngineTests(unittest.TestCase):
    def test_replaces_only_when_new_priority_clears_weakest_by_margin(self):
        candidates = pd.DataFrame({"code": ["1111", "2222"], "priority_score": [1.6, 1.3]})
        holdings = pd.DataFrame({"code": ["3333", "4444"], "priority_score": [1.0, 1.4]})
        actual = choose_replacements(candidates, holdings, margin=.25)
        self.assertEqual(actual[["incoming_code", "outgoing_code"]].values.tolist(), [["1111", "3333"]])

    def test_stateful_replay_sells_weakest_at_open_and_funds_stronger_candidate_from_same_cash(self):
        dates = pd.date_range("2020-01-02", periods=3, freq="B")
        market = pd.DataFrame(
            [
                {"date": date, "code": code, "open": 10., "high": 10., "low": 10., "close": 10.}
                for date in dates for code in ["1111", "2222"]
            ]
        )
        trades = pd.DataFrame(
            {
                "signal_date": [dates[0] - pd.Timedelta(days=1), dates[0]],
                "entry_date": [dates[0], dates[1]],
                "exit_date": [dates[2], dates[2]],
                "exit_price": [10., 10.],
                "entry_price": [10., 10.],
                "code": ["1111", "2222"],
                "m_score": [1., 2.],
                "allocation_fraction": [1., 1.],
                "sized_allocation_fraction": [1., 1.],
            }
        )
        _, events, _, _ = replay_year(
            trades, market, {date: 1. for date in dates}, dates, 1., replacement_margin=.2
        )
        self.assertEqual((events.event_type == "REPLACEMENT_EXIT").sum(), 1)
        self.assertEqual((events.event_type == "REPLACEMENT_ENTRY").sum(), 1)

    def test_stateful_replay_retains_open_prices_across_multiple_same_open_replacements(self):
        dates = pd.date_range("2020-01-02", periods=3, freq="B")
        market = pd.DataFrame([{ "date": date, "code": code, "open": 10., "high": 10., "low": 10., "close": 10. } for date in dates for code in ["1111", "2222", "3333", "4444"]])
        trades = pd.DataFrame({
            "signal_date": [dates[0] - pd.Timedelta(days=1)] * 2 + [dates[0]] * 2,
            "entry_date": [dates[0]] * 2 + [dates[1]] * 2,
            "exit_date": [dates[2]] * 4, "exit_price": [10.] * 4, "entry_price": [10.] * 4,
            "code": ["1111", "3333", "2222", "4444"], "m_score": [1., 1.1, 2., 2.1],
            "allocation_fraction": [.5, .5, .5, .5], "sized_allocation_fraction": [.5, .5, .5, .5],
        })
        _, events, _, _ = replay_year(trades, market, {date: 1. for date in dates}, dates, 1., replacement_margin=.2)
        self.assertEqual((events.event_type == "REPLACEMENT_ENTRY").sum(), 2)


if __name__ == "__main__":
    unittest.main()
