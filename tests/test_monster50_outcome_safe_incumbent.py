import unittest

import pandas as pd

from CODE.monster50.outcome_safe_incumbent import generate_d31_style_candidates


class Monster50OutcomeSafeIncumbentTests(unittest.TestCase):
    def test_generates_strong_candidate_using_only_strictly_prior_rows(self):
        prior_rows = [
            {
                "date": "2017-01-03", "code": code, "industry_rs20": value, "stock_vs_ind20": value,
                "vol20": value, "ret60": value, "vol5_20": value, "ret20": value,
                "decision_time_only": True,
            }
            for code, value in zip(["1101", "1102", "1103", "1104"], [0.1, 0.2, 0.3, 0.4])
        ]
        snapshot = pd.DataFrame(
            prior_rows + [
                {
                    "date": "2017-01-04", "code": "2330", "industry_rs20": 0.2, "stock_vs_ind20": 0.9,
                    "vol20": 0.2, "ret60": 0.9, "vol5_20": 0.1, "ret20": 0.9,
                    "decision_time_only": True,
                }
            ]
        )

        candidates = generate_d31_style_candidates(snapshot, {"min_history_rows": 4})

        self.assertEqual(["2330"], candidates["code"].tolist())
        self.assertEqual(["STRONG_CORE"], candidates["entry_tier"].tolist())
        self.assertTrue(candidates["decision_time_only"].all())
        self.assertEqual("M50-R2-D31STYLE-V1", candidates.iloc[0]["rule_id"])

    def test_rejects_future_labels_and_2026(self):
        snapshot = pd.DataFrame(
            [{
                "date": "2026-01-02", "code": "2330", "industry_rs20": 0.1, "stock_vs_ind20": 0.1,
                "vol20": 0.1, "ret60": 0.1, "vol5_20": 0.1, "ret20": 0.1,
                "decision_time_only": True, "label_hit_50pct_20bd": True,
            }]
        )
        with self.assertRaisesRegex(ValueError, "future-derived"):
            generate_d31_style_candidates(snapshot, {})

        with self.assertRaisesRegex(ValueError, "2026"):
            generate_d31_style_candidates(snapshot.drop(columns=["label_hit_50pct_20bd"]), {})


if __name__ == "__main__":
    unittest.main()
