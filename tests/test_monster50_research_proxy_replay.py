import unittest

import pandas as pd

from CODE.monster50.research_proxy_replay import (
    build_research_proxy_snapshot,
    filter_ordinary_equity_rows,
    replay_active_suppressed_research_proxy_trades,
    replay_fixed_research_proxy_trades,
)


class Monster50ResearchProxyReplayTests(unittest.TestCase):
    @staticmethod
    def _corporate_action_fixture():
        """Two-code raw-price sequence with an event at t0 and clean t+61."""
        dates = pd.bdate_range("2017-01-02", periods=140)
        event_index = 65
        first_safe_index = event_index + 61
        rows = []
        for code in ("0001", "0002"):
            for index, date in enumerate(dates):
                is_event_code = code == "0001"
                close = 100.0 if not is_event_code or index <= event_index else 50.0
                volume = 100.0 if not is_event_code or index <= event_index else 200.0
                rows.append(
                    {
                        "date": date,
                        "code": code,
                        "open": close,
                        "high": close,
                        "low": close,
                        "close": close,
                        "volume": volume,
                        "ca_quarantine60": is_event_code and event_index <= index <= event_index + 60,
                    }
                )
        intervals = pd.DataFrame(
            [
                {
                    "code": code,
                    "industry_code": "A",
                    "valid_from": "2017-01-01",
                    "valid_to": "2017-12-31",
                }
                for code in ("0001", "0002")
            ]
        )
        return pd.DataFrame(rows), intervals, dates, event_index, first_safe_index

    def test_event_date_through_following_sixty_sessions_cannot_emit(self):
        market, intervals, dates, event_index, first_safe_index = self._corporate_action_fixture()

        snapshot = build_research_proxy_snapshot(market, intervals)
        event_code_dates = snapshot.loc[snapshot["code"].eq("0001"), "date"]

        self.assertFalse(event_code_dates.between(dates[event_index], dates[event_index + 60]).any())
        self.assertIn(dates[first_safe_index], set(event_code_dates))

    def test_first_safe_post_quarantine_ret60_uses_only_chronological_history(self):
        market, intervals, dates, _, first_safe_index = self._corporate_action_fixture()

        snapshot = build_research_proxy_snapshot(market, intervals)
        first_safe = snapshot.loc[
            snapshot["date"].eq(dates[first_safe_index]) & snapshot["code"].eq("0001")
        ].iloc[0]

        self.assertAlmostEqual(first_safe["ret60"], 0.0)

    def test_first_safe_post_quarantine_rolling_volume_uses_chronological_history(self):
        market, intervals, dates, _, first_safe_index = self._corporate_action_fixture()

        snapshot = build_research_proxy_snapshot(market, intervals)
        first_safe = snapshot.loc[
            snapshot["date"].eq(dates[first_safe_index]) & snapshot["code"].eq("0001")
        ].iloc[0]

        self.assertAlmostEqual(first_safe["vol5_20"], 1.0)

    def test_invalid_first_safe_feature_cannot_contaminate_same_date_industry_aggregate(self):
        market, intervals, dates, _, first_safe_index = self._corporate_action_fixture()

        snapshot = build_research_proxy_snapshot(market, intervals)
        unaffected_code = snapshot.loc[
            snapshot["date"].eq(dates[first_safe_index]) & snapshot["code"].eq("0002")
        ].iloc[0]

        self.assertAlmostEqual(unaffected_code["industry_rs20"], 0.0)
        self.assertAlmostEqual(unaffected_code["stock_vs_ind20"], 0.0)

    def test_no_event_sequence_is_unchanged(self):
        market, intervals, _, _, _ = self._corporate_action_fixture()
        market["ca_quarantine60"] = False

        baseline = build_research_proxy_snapshot(market, intervals)
        replay = build_research_proxy_snapshot(market.copy(), intervals.copy())

        pd.testing.assert_frame_equal(baseline, replay)

    def test_snapshot_rejects_2026_input(self):
        market, intervals, _, _, _ = self._corporate_action_fixture()
        market.loc[0, "date"] = pd.Timestamp("2026-01-02")

        with self.assertRaisesRegex(ValueError, "2017-2025"):
            build_research_proxy_snapshot(market, intervals)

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

    def test_active_suppression_keeps_all_triggers_but_opens_only_after_prior_exit(self):
        dates = pd.bdate_range("2017-01-02", periods=30)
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
                for date in dates
            ]
        )
        candidates = pd.DataFrame(
            [
                {"date": dates[0], "code": "0001", "entry_tier": "STRONG_CORE"},
                {"date": dates[2], "code": "0001", "entry_tier": "STRONG_BROAD"},
                {"date": dates[12], "code": "0001", "entry_tier": "WEAK_CORE"},
            ]
        )

        trades, triggers = replay_active_suppressed_research_proxy_trades(candidates, market)

        self.assertEqual(trades["signal_date"].tolist(), [dates[0], dates[12]])
        self.assertEqual(len(triggers), 3)
        self.assertEqual(
            triggers["signal_status"].tolist(),
            ["EXECUTED_ENTRY", "SUPPRESSED_ACTIVE_POSITION", "EXECUTED_ENTRY"],
        )
        suppressed = triggers.iloc[1]
        self.assertEqual(suppressed["active_entry_date"], dates[1])
        self.assertEqual(suppressed["active_exit_date"], dates[12])
        self.assertEqual(int(suppressed["suppressed_trigger_index"]), 1)

    def test_active_suppression_keeps_non_executable_end_of_sample_trigger(self):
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
                for date in dates
            ]
        )
        candidates = pd.DataFrame(
            [{"date": dates[-2], "code": "0001", "entry_tier": "STRONG_CORE"}]
        )

        trades, triggers = replay_active_suppressed_research_proxy_trades(candidates, market)

        self.assertTrue(trades.empty)
        self.assertEqual(len(triggers), 1)
        self.assertEqual(triggers.iloc[0]["signal_status"], "INSUFFICIENT_EXIT_HORIZON")


if __name__ == "__main__":
    unittest.main()
