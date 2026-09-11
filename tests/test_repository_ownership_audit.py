import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
AUDIT_PATH = ROOT / "tools" / "repository_ownership_audit.py"


class RepositoryOwnershipAuditTests(unittest.TestCase):
    def test_current_repository_has_no_wrong_location_artifacts(self):
        if not AUDIT_PATH.exists():
            self.fail("repository ownership audit helper is missing")
        spec = importlib.util.spec_from_file_location("repository_ownership_audit", AUDIT_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        violations = module.audit_repository_ownership(ROOT)

        self.assertEqual([], violations)


if __name__ == "__main__":
    unittest.main()
