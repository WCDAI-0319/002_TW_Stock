import unittest
from pathlib import Path

from CODE.research.project_data_audit import load_dependency_manifest


class HistoricalReconstructionGateTests(unittest.TestCase):
    def test_reconstruction_only_follows_forward_certification_and_shadow_is_consistent(self):
        for row in load_dependency_manifest(Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv")):
            if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION":
                self.assertEqual("FORWARD_PIT_CERTIFIABLE", row["forward_status"], row["dependency_id"])
                self.assertIn(row["semantic_continuity_status"], {"EXACT", "CONSERVATIVE_EQUIVALENT"})
            if row["forward_status"] == "FORWARD_PIT_CERTIFIABLE" and row["historical_status"] == "HISTORICAL_FAIL":
                self.assertEqual("FORWARD_ONLY_SHADOW", row["operational_state"], row["dependency_id"])

    def test_twg_reconciliation_keeps_complete_integrity_slots_as_reconstructed_only(self):
        rows = load_dependency_manifest(Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv"))
        g_rows = [row for row in rows if row["module"] == "TW_G" and row["component"] == "G_SENSOR"]
        reconstructed = [
            row for row in g_rows
            if row["historical_status"] == "HISTORICAL_VERIFIED_RECONSTRUCTION"
        ]
        self.assertEqual(69, len(g_rows))
        self.assertEqual(34, len(reconstructed))
        self.assertTrue(all(row["forward_status"] == "FORWARD_PIT_CERTIFIABLE" for row in reconstructed))
        self.assertTrue(all(row["operational_state"] == "CURRENT_RESEARCH_ELIGIBLE" for row in reconstructed))

    def test_policy_makes_repeated_capture_source_specific_not_blanket(self):
        policy = Path("DATA/PROJECT_DATA_TRUST_POLICY.md").read_text(encoding="utf-8")
        self.assertIn("not a blanket prerequisite", policy)
        self.assertIn("source-specific", policy)

    def test_reconciliation_renderer_preserves_69_sensor_and_pool_year_coverage(self):
        from CODE.research.reconcile_twg_trust_policy import coverage_rows, read_csv, sensor_rows

        sensors = sensor_rows(
            read_csv(Path("MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv")),
            load_dependency_manifest(Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv")),
        )
        coverage = coverage_rows(
            read_csv(Path("DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/date_pool_coverage.csv")),
            sensors,
        )
        self.assertEqual(69, len(sensors))
        self.assertEqual(34, sum(row["formal_contributing_eligibility"] == "ELIGIBLE_RECONSTRUCTED" for row in sensors))
        p1_2025 = next(row for row in coverage if row["year"] == "2025" and row["pool"] == "P1")
        self.assertEqual(243, p1_2025["coverage_40pct_row_count"])
        self.assertEqual(0, p1_2025["coverage_60pct_row_count"])


if __name__ == "__main__":
    unittest.main()
