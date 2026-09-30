import json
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

    def test_latest_owner_preserves_the_lifecycle_freeze_in_research_successors(self):
        from tools.model_reference_audit import owner_paths
        owners, issues = owner_paths(ROOT)
        self.assertEqual([], issues)
        exits = [path for path in owners if path.startswith('MODEL/modules/Exit/')]
        self.assertEqual(1, len(exits))
        latest = json.loads((ROOT / exits[0]).read_text(encoding='utf-8'))
        frozen = json.loads((ROOT / 'MODEL/modules/Exit/V2/MODULE_VERSION.json').read_text(encoding='utf-8'))
        self.assertEqual(frozen['freeze'], latest['freeze'])
        self.assertEqual(frozen['lanes'], latest['lanes'])

    def test_freeze_profile_accepts_lifecycle_snapshot_with_explicit_proxy_limitation(self):
        result = self.run_audit('freeze')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('PASS', result.stdout)
        snapshot = (ROOT / 'MODEL/modules/Portfolio_Execution/V2/MODULE_VERSION.json').read_text(encoding='utf-8')
        self.assertIn('PIT_PROXY_RESEARCH_ONLY', snapshot)
