import unittest

import pandas as pd

from CODE.monster50.research_label import build_mother_labels


class Monster50ResearchLabelTests(unittest.TestCase):
    def test_builds_complete_next_open_20_session_label_without_future_prices(self):
        rows = []
        for offset in range(22):
            rows.append(
                {
                    "date": pd.Timestamp("2025-01-02") + pd.offsets.BDay(offset),
                    "code": "2330",
                    "open": 100.0 if offset == 1 else 101.0,
                    "high": 150.0 if offset == 5 else 120.0,
                }
            )

        labels = build_mother_labels(pd.DataFrame(rows))
        first = labels.iloc[0]

        self.assertTrue(first["label_window_complete"])
        self.assertTrue(first["label_hit_50pct"])
        self.assertEqual(5, first["label_first_hit_session"])
        self.assertNotIn("high", labels.columns)
        self.assertNotIn("open", labels.columns)
        self.assertTrue(labels["research_label_only"].all())

    def test_rejects_2026_prices_and_incomplete_windows(self):
        prices = pd.DataFrame(
            [
                {"date": "2025-12-31", "code": "2330", "open": 100.0, "high": 100.0},
                {"date": "2026-01-02", "code": "2330", "open": 100.0, "high": 150.0},
            ]
        )

        with self.assertRaisesRegex(ValueError, "2026"):
            build_mother_labels(prices)


if __name__ == "__main__":
    unittest.main()
