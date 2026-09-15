import unittest

import pandas as pd

from CODE.job1.job80r_final_contract import build_retained_policy_ledger, build_unique_signal_registry


class Job80rFinalContractTests(unittest.TestCase):
    def test_filters_only_exact_retained_lane_tier_policy_contracts(self):
        source = pd.DataFrame(
            [
                {"lane": "MONSTER50", "tier": "RADAR", "policy_id": "M50_TERMINAL_40BD", "signal_date": "2025-01-02", "code": "2330", "entry_date": "2025-01-03", "exit_date": "2025-02-28", "realized_return": 0.1},
                {"lane": "MONSTER50", "tier": "RADAR", "policy_id": "M50_D42_EXIT_ONLY", "signal_date": "2025-01-02", "code": "2330", "entry_date": "2025-01-03", "exit_date": "2025-02-28", "realized_return": 0.1},
                {"lane": "RAPID20", "tier": "HIGH_PRECISION", "policy_id": "D46-MAX-T40-20BD", "signal_date": "2025-01-02", "code": "0050", "entry_date": "2025-01-03", "exit_date": "2025-01-28", "realized_return": 0.2},
            ]
        )

        result = build_retained_policy_ledger(source)

        self.assertEqual(2, len(result))
        self.assertEqual(["B_PARENT_REFERENCE", "W_V2.100_R0.750_D36_ON"], result.selector_id.tolist())
        self.assertEqual(["JOB79R", "JOB79R"], result.source_job.tolist())

    def test_rejects_sealed_2026_rows(self):
        source = pd.DataFrame(
            [{"lane": "MONSTER50", "tier": "RADAR", "policy_id": "M50_TERMINAL_40BD", "signal_date": "2026-01-02", "code": "2330", "entry_date": "2026-01-03", "exit_date": "2026-02-28", "realized_return": 0.1}]
        )

        with self.assertRaisesRegex(ValueError, "2026"):
            build_retained_policy_ledger(source)

    def test_registry_keeps_nested_tier_membership_under_one_unique_signal(self):
        rows = pd.DataFrame(
            [
                {"lane": "MONSTER50", "date": "2025-01-02", "code": "2330", "tier": "RADAR", "selector_id": "B_PARENT_REFERENCE", "ca_admissible": True},
                {"lane": "MONSTER50", "date": "2025-01-02", "code": "2330", "tier": "CORE", "selector_id": "B_SOFT_W0.5_S3.50", "ca_admissible": True},
                {"lane": "RAPID20", "date": "2025-01-02", "code": "2330", "tier": "RADAR", "selector_id": "D93_8_PARENT_UNCAPPED", "ca_admissible": True},
            ]
        )

        result = build_unique_signal_registry(rows)

        self.assertEqual(2, len(result))
        m50 = result.loc[result.lane.eq("MONSTER50")].iloc[0]
        self.assertTrue(m50.is_radar)
        self.assertTrue(m50.is_core)
        self.assertFalse(m50.is_high_precision)
        self.assertEqual("B_PARENT_REFERENCE|B_SOFT_W0.5_S3.50", m50.selector_ids)


if __name__ == "__main__":
    unittest.main()
