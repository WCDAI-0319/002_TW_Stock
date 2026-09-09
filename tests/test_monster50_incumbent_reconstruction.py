import unittest

import pandas as pd

from CODE.monster50.incumbent_reconstruction import reconstruct_d31_d36_diagnostic


class Monster50IncumbentReconstructionTests(unittest.TestCase):
    def test_reconstructs_d31_tiers_and_applies_d36_monster_exclusions(self):
        rows = pd.DataFrame(
            [
                {
                    "date": "2025-01-30", "code": "1101", "candidate_id": "M50D23-0001",
                    "industry_rs20": 0.09, "stock_vs_ind20": 0.80, "vol20": 0.04,
                    "ret60": 1.00, "vol5_20": 1.0, "ret20": 1.0,
                },
                {
                    "date": "2025-01-30", "code": "1102", "candidate_id": "M50D23-0001",
                    "industry_rs20": 0.05, "stock_vs_ind20": 0.80, "vol20": 0.06,
                    "ret60": 1.00, "vol5_20": 1.0, "ret20": 1.0,
                },
                {
                    "date": "2025-01-30", "code": "1103", "candidate_id": "M50D23-0006",
                    "industry_rs20": 0.10, "stock_vs_ind20": 0.80, "vol20": 0.04,
                    "ret60": 1.20, "vol5_20": 4.0, "ret20": 0.9,
                },
                {
                    "date": "2025-01-30", "code": "1104", "candidate_id": "M50D23-0006",
                    "industry_rs20": 0.01, "stock_vs_ind20": 0.90, "vol20": 0.04,
                    "ret60": 0.80, "vol5_20": 1.0, "ret20": 0.70,
                },
                {
                    "date": "2025-01-30", "code": "1105", "candidate_id": "M50D23-0003",
                    "industry_rs20": 0.01, "stock_vs_ind20": 0.80, "vol20": 0.04,
                    "ret60": 0.80, "vol5_20": 4.0, "ret20": 0.70,
                },
            ]
        )

        reconstructed = reconstruct_d31_d36_diagnostic(rows)

        self.assertEqual(["1101", "1102", "1103"], reconstructed["code"].tolist())
        self.assertEqual(
            ["STRONG_IGNITION", "WEAK_IGNITION", "STRONG_IGNITION"],
            reconstructed["entry_tier"].tolist(),
        )
        self.assertTrue(reconstructed["diagnostic_only"].all())
        self.assertFalse(reconstructed["eligible_for_deployment"].any())
        self.assertEqual("D36_EXCLUSION_APPLIED", reconstructed.iloc[0]["d36_status"])

    def test_rejects_future_outcomes_and_2026_rows(self):
        future_label = pd.DataFrame(
            [{
                "date": "2025-01-30", "code": "1101", "candidate_id": "M50D23-0001",
                "industry_rs20": 0.09, "stock_vs_ind20": 0.90, "vol20": 0.04,
                "ret60": 1.20, "vol5_20": 1.0, "ret20": 1.0, "label_hit_50pct_20bd": True,
            }]
        )
        with self.assertRaisesRegex(ValueError, "future-derived"):
            reconstruct_d31_d36_diagnostic(future_label)

        future_year = future_label.drop(columns=["label_hit_50pct_20bd"])
        future_year.loc[0, "date"] = "2026-01-02"
        with self.assertRaisesRegex(ValueError, "2026"):
            reconstruct_d31_d36_diagnostic(future_year)


if __name__ == "__main__":
    unittest.main()
