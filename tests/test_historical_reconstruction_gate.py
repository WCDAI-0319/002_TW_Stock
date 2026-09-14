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


if __name__ == "__main__":
    unittest.main()
