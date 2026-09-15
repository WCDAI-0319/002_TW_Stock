from __future__ import annotations

import unittest

import pandas as pd

from CODE.rapid20.job77r_select_entry import (
    build_native_labels,
    cluster_rapid_episodes,
    evaluate_selector,
)


class Rapid20Job77RTests(unittest.TestCase):
    def test_native_label_uses_next_open_and_next_ten_session_highs(self):
        dates = pd.bdate_range("2025-01-02", periods=12)
        rows = pd.DataFrame(
            {
                "date": dates,
                "code": "2330",
                "open": [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100],
                "high": [101, 105, 131, 101, 101, 101, 101, 101, 101, 101, 101, 101],
                "ca_quarantine_clean": True,
            }
        )
        labels = build_native_labels(rows)
        first = labels.iloc[0]
        self.assertTrue(first["native_label_eligible"])
        self.assertTrue(first["label_hit_30pct_10bd"])
        self.assertEqual(2, first["first30_session"])
        self.assertFalse(labels.iloc[-2]["native_label_eligible"])

    def test_sealed_2026_rejected(self):
        rows = pd.DataFrame(
            {
                "date": ["2026-01-02"],
                "code": ["2330"],
                "open": [100],
                "high": [100],
                "ca_quarantine_clean": [True],
            }
        )
        with self.assertRaisesRegex(ValueError, "2026"):
            build_native_labels(rows)

    def test_episode_gap_is_calendar_session_based_and_deterministic(self):
        sessions = pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07", "2025-01-08"])
        positive = pd.DataFrame(
            {"date": [sessions[0], sessions[2], sessions[4]], "code": ["2330", "2330", "2330"]}
        )
        gap0 = cluster_rapid_episodes(positive, sessions, merge_gap_sessions=0)
        gap1 = cluster_rapid_episodes(positive, sessions, merge_gap_sessions=1)
        self.assertEqual(3, len(gap0))
        self.assertEqual(1, len(gap1))

    def test_evaluation_is_uncapped_and_uses_ca_admissible_denominator(self):
        labels = pd.DataFrame(
            {
                "date": pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"]),
                "code": ["1101", "1102", "1103"],
                "ca_quarantine_clean": [True, True, False],
                "native_label_eligible": [True, True, True],
                "label_hit_30pct_10bd": [True, False, True],
                "first30_session": [2, pd.NA, 3],
            }
        )
        selected = labels[["date", "code"]].copy()
        episodes = cluster_rapid_episodes(labels.loc[labels.label_hit_30pct_10bd & labels.ca_quarantine_clean], labels.date.unique(), merge_gap_sessions=0)
        metrics, selected_labeled = evaluate_selector("uncapped", selected, labels, episodes)
        self.assertEqual(3, metrics["eligible_candidate_count"])
        self.assertEqual(2, metrics["ca_admissible_candidate_count"])
        self.assertEqual(1, metrics["positive_count"])
        self.assertEqual(0.5, metrics["precision"])
        self.assertEqual(3, len(selected_labeled))


if __name__ == "__main__":
    unittest.main()
