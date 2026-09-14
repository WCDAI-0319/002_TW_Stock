import csv
import tempfile
import unittest
from pathlib import Path


class ProjectDataAuditTests(unittest.TestCase):
    def test_forward_certified_historical_fail_maps_to_shadow(self):
        from CODE.research.project_data_audit import classify_operational_state

        self.assertEqual(
            "FORWARD_ONLY_SHADOW",
            classify_operational_state("FORWARD_PIT_CERTIFIABLE", "HISTORICAL_FAIL"),
        )

    def test_pending_forward_cannot_unlock_historical_reconstruction(self):
        from CODE.research.project_data_audit import (
            DEPENDENCY_FIELDS,
            SOURCE_FIELDS,
            load_dependency_manifest,
            load_source_registry,
            validate_dependency_manifest,
        )

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dependency = {
                "dependency_id": "DEP1", "module": "Monster50", "component": "Entry", "name": "close",
                "role": "DECISION_TIME", "is_derived": "NO", "upstream_dependency_ids": "",
                "current_authority_path": "MODEL/MODULE_CONTRACTS.md", "current_use_state": "CURRENT",
                "forward_source_ids": "SRC1", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
                "historical_status": "HISTORICAL_VERIFIED_RECONSTRUCTION",
                "semantic_continuity_status": "CONSERVATIVE_EQUIVALENT", "operational_state": "BLOCKED", "notes": "",
            }
            source = {field: "" for field in SOURCE_FIELDS}
            source.update({"source_id": "SRC1", "access_class": "FREE_PUBLIC", "frequency": "DAILY", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "exact_blocker": "repeat captures pending"})
            for path, fields, rows in ((root / "deps.csv", DEPENDENCY_FIELDS, [dependency]), (root / "sources.csv", SOURCE_FIELDS, [source])):
                with path.open("w", encoding="utf-8", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=fields)
                    writer.writeheader(); writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "historical relaxation requires FORWARD_PIT_CERTIFIABLE"):
                validate_dependency_manifest(load_dependency_manifest(root / "deps.csv"), load_source_registry(root / "sources.csv"))

    def test_g_manifest_requires_exactly_69_unique_sensor_ids(self):
        from CODE.research.project_data_audit import validate_g69

        rows = [{"dependency_id": f"G_SENSOR_{index:02d}", "module": "TW_G", "component": "G_SENSOR"} for index in range(68)]
        with self.assertRaisesRegex(ValueError, "expected 69 unique G sensors"):
            validate_g69(rows)


if __name__ == "__main__":
    unittest.main()
