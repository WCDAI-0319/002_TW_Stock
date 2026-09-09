import unittest

import pandas as pd

from CODE.monster50.feature_snapshot import build_feature_snapshot


class Monster50FeatureSnapshotTests(unittest.TestCase):
    def test_builds_only_decision_time_technical_features(self):
        prices = pd.DataFrame(
            [
                {
                    "date": pd.Timestamp("2025-01-02") + pd.offsets.BDay(offset),
                    "code": "2330",
                    "close": 100.0 + offset,
                    "volume": 1000.0 + offset * 10,
                }
                for offset in range(21)
            ]
        )

        snapshot = build_feature_snapshot(prices)

        self.assertEqual(1, len(snapshot))
        self.assertEqual(pd.Timestamp("2025-01-30"), snapshot.iloc[0]["date"])
        self.assertAlmostEqual(0.20, snapshot.iloc[0]["ret20"])
        self.assertTrue(snapshot.iloc[0]["decision_time_only"])
        self.assertNotIn("close", snapshot.columns)

    def test_rejects_future_and_legacy_columns(self):
        prices = pd.DataFrame(
            [
                {
                    "date": "2025-01-02",
                    "code": "2330",
                    "close": 100.0,
                    "volume": 1000.0,
                    "label_hit_50pct": True,
                }
            ]
        )

        with self.assertRaisesRegex(ValueError, "future-derived"):
            build_feature_snapshot(prices)

    def test_rejects_unprefixed_future_and_accepted_trade_columns(self):
        prices = pd.DataFrame(
            [
                {
                    "date": "2025-01-02",
                    "code": "2330",
                    "close": 100.0,
                    "volume": 1000.0,
                    "first50_day": 3,
                    "future_return": 0.5,
                    "accepted_legacy_trade": True,
                }
            ]
        )

        with self.assertRaisesRegex(ValueError, "future-derived"):
            build_feature_snapshot(prices)


if __name__ == "__main__":
    unittest.main()
