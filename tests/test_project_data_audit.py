import csv
import tempfile
import unittest
from pathlib import Path


class ProjectDataAuditTests(unittest.TestCase):
    def test_current_registries_preserve_proxy_and_blocked_states(self):
        from CODE.research.project_data_audit import (
            load_dependency_manifest, load_source_registry, validate_dependency_manifest,
        )

        rows = load_dependency_manifest(Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv"))
        sources = load_source_registry(Path("DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv"))
        self.assertEqual(69, len(sources))
        self.assertEqual("FORWARD_PIT_CERTIFIABLE", sources["SRC_TWSE_MI_INDEX_D5"]["forward_status"])
        self.assertIn("2,194-row", sources["SRC_TWSE_MI_INDEX_D5"]["schema_version_evidence"])
        validate_dependency_manifest(rows, sources)
        eligible = next(row for row in rows if row["dependency_id"] == "CRASH_D5_RAW")
        source_id = eligible["forward_source_ids"]
        for patch in ({"evidence_path": ""}, {"forward_status": "FORWARD_PIT_NOT_CAPABLE"}):
            invalid = {**sources, source_id: {**sources[source_id], **patch}}
            with self.assertRaisesRegex(ValueError, "missing certified forward source evidence"):
                validate_dependency_manifest(rows, invalid)

        blocked = [{**row, "operational_state": "BLOCKED"} if row is eligible else row for row in rows]
        with self.assertRaisesRegex(ValueError, "unqualified upstream dependency"):
            validate_dependency_manifest(blocked, sources)

        historical = {**eligible, "forward_status": "FORWARD_PIT_NOT_CAPABLE",
                      "operational_state": "HISTORICAL_RESEARCH_ELIGIBLE"}
        historical_sources = {**sources, source_id: {
            **sources[source_id], "forward_status": "FORWARD_PIT_NOT_CAPABLE"
        }}
        validate_dependency_manifest([historical], historical_sources)
        with self.assertRaisesRegex(ValueError, "independent historical evidence required"):
            validate_dependency_manifest([{**historical, "notes": ""}], historical_sources)
        paid_sources = {**historical_sources, source_id: {
            **historical_sources[source_id], "access_class": "PAID_ONLY"
        }}
        with self.assertRaisesRegex(ValueError, "independent historical evidence required"):
            validate_dependency_manifest([historical], paid_sources)

    def test_source_registry_rejects_a_shifted_column(self):
        from CODE.research.project_data_audit import load_source_registry

        original = Path("DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv").read_text(encoding="utf-8")
        header, first, *_ = original.splitlines()
        with tempfile.TemporaryDirectory() as directory:
            registry = Path(directory) / "sources.csv"
            registry.write_text(header + "\n" + first + ",EXTRA\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid registry column count"):
                load_source_registry(registry)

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
                "current_authority_path": "MODEL/ARCHITECTURE.md", "current_use_state": "CURRENT",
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
