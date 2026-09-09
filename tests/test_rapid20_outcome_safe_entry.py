import unittest

import pandas as pd

from CODE.rapid20.outcome_safe_entry import generate_d32_style_entries


class Rapid20OutcomeSafeEntryTests(unittest.TestCase):
    def test_uses_only_strictly_prior_event_rows_for_strong_entry(self):
        prior = [
            {"date": "2017-01-03", "code": code, "ret60": value, "ret10": value, "vol20": value, "vol5_20": value, "rs20": value, "decision_time_only": True}
            for code, value in zip(["1101", "1102", "1103", "1104"], [0.1, 0.2, 0.3, 0.4])
        ]
        events = pd.DataFrame(prior + [{"date": "2017-01-04", "code": "2330", "ret60": 0.4, "ret10": 0.1, "vol20": 0.1, "vol5_20": 0.4, "rs20": 0.1, "decision_time_only": True}])

        entries = generate_d32_style_entries(events, {"min_history_rows": 4})

        self.assertEqual(["2330"], entries["code"].tolist())
        self.assertEqual(["STRONG_IGNITION"], entries["entry_tier"].tolist())
        self.assertTrue(entries["outcome_safe_rebuild"].all())

    def test_rejects_future_labels_and_2026_events(self):
        events = pd.DataFrame([{"date": "2026-01-02", "code": "2330", "ret60": 0.1, "ret10": 0.1, "vol20": 0.1, "vol5_20": 0.1, "rs20": 0.1, "decision_time_only": True, "label_hit_30pct_10bd": True}])
        with self.assertRaisesRegex(ValueError, "future-derived"):
            generate_d32_style_entries(events, {})
        with self.assertRaisesRegex(ValueError, "2026"):
            generate_d32_style_entries(events.drop(columns=["label_hit_30pct_10bd"]), {})


if __name__ == "__main__":
    unittest.main()
