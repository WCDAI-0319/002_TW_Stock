import unittest

import pandas as pd

from CODE.rapid20.prior_year_entries import generate_prior_year_d32_entries


class Rapid20PriorYearEntriesTests(unittest.TestCase):
    def test_uses_only_prior_training_rows_and_prefers_strong_on_overlap(self):
        training = pd.DataFrame(
            {
                "date": ["2017-01-03", "2017-02-03", "2017-03-03", "2017-04-03"],
                "code": ["1111", "1112", "1113", "1114"],
                "ret60": [0.1, 0.2, 0.3, 0.4],
                "ret10": [0.01, 0.02, 0.03, 0.04],
                "vol20": [0.1, 0.1, 0.1, 0.1],
                "vol5_20": [1.0, 2.0, 3.0, 4.0],
                "rs20": [0.1, 0.2, 0.3, 0.4],
                "ca_quarantine_clean": [True, True, True, True],
                "decision_time_only": [True, True, True, True],
            }
        )
        current = pd.DataFrame(
            {
                "date": ["2018-01-03", "2018-01-03"],
                "code": ["2330", "2317"],
                "ret60": [0.5, 0.1],
                "ret10": [0.1, 0.1],
                "vol20": [0.1, 0.1],
                "vol5_20": [5.0, 1.0],
                "rs20": [0.5, 0.5],
                "ca_quarantine_clean": [True, True],
                "decision_time_only": [True, True],
            }
        )

        entries, thresholds = generate_prior_year_d32_entries(training, current, training_end="2017-12-31")

        self.assertEqual(["2317", "2330"], entries["code"].tolist())
        self.assertEqual(["WEAK_IGNITION", "STRONG_IGNITION"], entries["entry_tier"].tolist())
        self.assertEqual("2017-12-31", entries.loc[0, "threshold_training_end"])
        self.assertEqual(0.325, thresholds["strong_ret60_threshold"])

    def test_rejects_training_rows_that_are_not_strictly_before_current_year(self):
        rows = pd.DataFrame(
            {
                "date": ["2018-01-01"], "code": ["2330"], "ret60": [0.1], "ret10": [0.1],
                "vol20": [0.1], "vol5_20": [1.0], "rs20": [0.1],
                "ca_quarantine_clean": [True], "decision_time_only": [True],
            }
        )
        with self.assertRaisesRegex(ValueError, "strictly before"):
            generate_prior_year_d32_entries(rows, rows, training_end="2017-12-31")

    def test_applies_the_fixed_daily_capacity_limit_after_strong_first_ordering(self):
        training = pd.DataFrame(
            {
                "date": ["2017-01-03"] * 4, "code": ["1101", "1102", "1103", "1104"],
                "ret60": [0.1, 0.2, 0.3, 0.4], "ret10": [0.1] * 4, "vol20": [0.1] * 4,
                "vol5_20": [1.0, 2.0, 3.0, 4.0], "rs20": [0.1, 0.2, 0.3, 0.4],
                "ca_quarantine_clean": [True] * 4, "decision_time_only": [True] * 4,
            }
        )
        current = pd.DataFrame(
            {
                "date": ["2018-01-03"] * 3, "code": ["2330", "2317", "2454"],
                "ret60": [0.9, 0.8, 0.7], "ret10": [0.1] * 3, "vol20": [0.1] * 3,
                "vol5_20": [9.0, 8.0, 7.0], "rs20": [0.9, 0.8, 0.7],
                "ca_quarantine_clean": [True] * 3, "decision_time_only": [True] * 3,
            }
        )

        entries, _ = generate_prior_year_d32_entries(training, current, training_end="2017-12-31", max_entries_per_day=2)

        self.assertEqual(["2317", "2330"], entries["code"].tolist())
        self.assertTrue(entries["entry_tier"].eq("STRONG_IGNITION").all())


if __name__ == "__main__":
    unittest.main()
