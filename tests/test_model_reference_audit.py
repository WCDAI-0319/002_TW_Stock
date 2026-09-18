import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'tools' / 'model_reference_audit.py'


class ModelReferenceAuditTests(unittest.TestCase):
    def run_audit(self, profile):
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(ROOT), '--profile', profile],
            text=True, capture_output=True, check=False,
        )

    def test_candidate_profile_resolves_canonical_references(self):
        result = self.run_audit('candidate')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('PASS', result.stdout)

    def test_migration_gate_validates_the_staged_json_owner(self):
        from tools.model_reference_audit import owner_paths
        owners, issues = owner_paths(ROOT)
        self.assertEqual([], issues)
        self.assertIn('MODEL/modules/Exit/V1/MODULE_VERSION.json', owners)

    def test_freeze_profile_rejects_research_only_references(self):
        result = self.run_audit('freeze')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('FREEZE_INELIGIBLE_VERSION_STATE', result.stdout)
