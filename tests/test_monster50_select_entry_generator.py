import unittest

import pandas as pd

from CODE.monster50.select_entry_generator import generate_candidates


class Monster50SelectEntryGeneratorTests(unittest.TestCase):
    def test_generates_candidates_from_fixed_decision_time_rule(self):
        snapshot = pd.DataFrame(
            [
                {
                    "date": "2025-01-30",
                    "code": "2330",
                    "ret10": 0.12,
                    "ret20": 0.25,
                    "vol20": 0.04,
                    "volume_ratio_5_20": 1.3,
                    "decision_time_only": True,
                },
                {
                    "date": "2025-01-30",
                    "code": "2303",
                    "ret10": 0.02,
                    "ret20": 0.05,
                    "vol20": 0.10,
                    "volume_ratio_5_20": 0.9,
                    "decision_time_only": True,
                },
            ]
        )

        candidates = generate_candidates(
            snapshot,
            {"rule_id": "M50-R2-FIXED-001", "min_ret20": 0.10, "max_vol20": 0.08, "min_volume_ratio_5_20": 1.0},
        )

        self.assertEqual(["2330"], candidates["code"].tolist())
        self.assertEqual("M50-R2-FIXED-001", candidates.iloc[0]["rule_id"])
        self.assertEqual(64, len(candidates.iloc[0]["rule_sha256"]))
        self.assertNotIn("ret20", candidates.columns)

    def test_rejects_snapshot_without_decision_time_attestation_or_with_labels(self):
        snapshot = pd.DataFrame(
            [
                {
                    "date": "2025-01-30",
                    "code": "2330",
                    "ret10": 0.12,
                    "ret20": 0.25,
                    "vol20": 0.04,
                    "volume_ratio_5_20": 1.3,
                    "decision_time_only": False,
                    "label_hit_50pct": True,
                }
            ]
        )

        with self.assertRaisesRegex(ValueError, "decision-time"):
            generate_candidates(snapshot, {"rule_id": "M50-R2-FIXED-001"})


if __name__ == "__main__":
    unittest.main()
