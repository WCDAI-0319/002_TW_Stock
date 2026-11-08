import unittest
from pathlib import Path

from CODE.research.project_data_audit import load_dependency_manifest, validate_g69


MANIFEST = Path("DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv")


class ProjectDataInventoryTests(unittest.TestCase):
    def test_inventory_contains_all_g69_and_required_current_modules(self):
        rows = load_dependency_manifest(MANIFEST)
        validate_g69(rows)
        modules = {row["module"] for row in rows if row["current_use_state"] == "CURRENT"}
        self.assertTrue({"Monster50", "Rapid20", "TW_G", "Crash", "Recovery", "Execution", "Evaluation"} <= modules)

    def test_current_rows_have_existing_authority_and_derived_lineage(self):
        for row in load_dependency_manifest(MANIFEST):
            if row["current_use_state"] == "CURRENT":
                self.assertTrue(Path(row["current_authority_path"]).exists(), row["dependency_id"])
                if row["is_derived"] == "YES":
                    self.assertTrue(row["upstream_dependency_ids"].strip(), row["dependency_id"])

    def test_current_rows_have_functional_consumer_scopes_and_no_retired_architecture_owner(self):
        for row in load_dependency_manifest(MANIFEST):
            if row["current_use_state"] == "CURRENT":
                self.assertTrue(row["consumer_scopes"].strip(), row["dependency_id"])
                self.assertNotEqual("MODEL/MODULE_CONTRACTS.md", row["current_authority_path"])

    def test_retired_seed_builder_fails_closed(self):
        from CODE.research import build_project_data_inventory

        with self.assertRaisesRegex(RuntimeError, "RETIRED_ENTRYPOINT"):
            build_project_data_inventory.main()


if __name__ == "__main__":
    unittest.main()
