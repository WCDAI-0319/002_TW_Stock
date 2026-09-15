import unittest

import numpy as np
import pandas as pd

from CODE.monster50.job74r_synthesis import (
    HYBRID_CONFIGURATIONS,
    cluster_positive_episodes,
    generate_industry_multiplier_hybrids,
    generate_m50_b_uncapped,
    label_positive_universe,
    label_selected_candidates,
)


class Job74rEpisodeTests(unittest.TestCase):
    def test_clusters_contiguous_positive_dates_per_code_with_merge_gap(self):
        labels = pd.DataFrame({
            "date": pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-07", "2020-01-13"]),
            "code": ["2330", "2330", "2330", "2330"],
            "label_hit_50pct": [True, True, True, True],
        })
        # 6 Jan is a market session with no positive label.  With no merge
        # allowance it splits 3 Jan and 7 Jan without relying on calendar days.
        sessions = pd.bdate_range("2020-01-02", "2020-01-13")
        episodes = cluster_positive_episodes(labels, sessions=sessions, merge_gap_sessions=0)
        self.assertEqual(3, len(episodes))
        self.assertEqual([2, 1, 1], episodes["label_count"].tolist())

    def test_m50_b_uncapped_preserves_every_eligible_same_day_row(self):
        dates = pd.bdate_range("2017-01-02", periods=252)
        rows = [
            {"date": date, "code": f"{1100 + index:04d}", "industry_rs20": float(index), "stock_vs_ind20": float(index), "vol20": float(index), "ret60": float(index), "vol5_20": float(index), "ret20": float(index), "decision_time_only": True}
            for index, date in enumerate(dates, start=1)
        ]
        rows.extend({"date": pd.Timestamp("2017-12-20"), "code": f"{2300 + index:04d}", "industry_rs20": 300.0, "stock_vs_ind20": 300.0, "vol20": 1.0, "ret60": 300.0, "vol5_20": 300.0, "ret20": 300.0, "decision_time_only": True} for index in range(6))
        self.assertEqual(6, len(generate_m50_b_uncapped(pd.DataFrame(rows))))

    def test_hybrid_configuration_ledger_is_complete_before_outcomes(self):
        dates = pd.bdate_range("2017-01-02", periods=252)
        rows = [
            {"date": date, "code": f"{1100 + index:04d}", "industry_rs20": float(index), "stock_vs_ind20": float(index), "vol20": float(index), "ret60": float(index), "vol5_20": float(index), "ret20": float(index), "decision_time_only": True}
            for index, date in enumerate(dates, start=1)
        ]
        rows.append({"date": pd.Timestamp("2017-12-20"), "code": "2300", "industry_rs20": 300.0, "stock_vs_ind20": 300.0, "vol20": 1.0, "ret60": 300.0, "vol5_20": 300.0, "ret20": 300.0, "decision_time_only": True})
        _, ledger = generate_industry_multiplier_hybrids(pd.DataFrame(rows))
        self.assertEqual(len(HYBRID_CONFIGURATIONS), len(ledger))
        self.assertTrue(ledger["candidate_count_before_outcomes"].ge(0).all())

    def test_selected_label_matches_next_open_twenty_session_contract(self):
        dates = pd.bdate_range("2020-01-02", periods=25)
        market = pd.DataFrame({"date": dates, "code": "2330", "open": 10.0, "high": 10.0})
        market.loc[3, "high"] = 15.0
        labels = label_selected_candidates(market, pd.DataFrame({"date": [dates[0]], "code": ["2330"]}))
        self.assertEqual(1, len(labels))
        self.assertTrue(labels.loc[0, "label_hit_50pct"])
        self.assertEqual(3, labels.loc[0, "label_first_hit_session"])
        self.assertEqual(dates[1], labels.loc[0, "entry_date"])

    def test_positive_universe_retains_only_complete_positive_labels(self):
        dates = pd.bdate_range("2020-01-02", periods=25)
        market = pd.DataFrame({"date": dates, "code": "2330", "open": 10.0, "high": 10.0})
        market.loc[3, "high"] = 15.0
        positives = label_positive_universe(market)
        self.assertEqual(3, len(positives))
        self.assertEqual(3, positives.loc[0, "label_first_hit_session"])


if __name__ == "__main__":
    unittest.main()
