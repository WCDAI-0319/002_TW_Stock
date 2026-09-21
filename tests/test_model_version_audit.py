import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'tools' / 'model_version_audit.py'


class ModelVersionAuditTests(unittest.TestCase):
    def run_audit(self, repo, mode):
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--mode', mode],
            text=True, capture_output=True, check=False,
        )

    def test_current_cutover_state_is_explicitly_composed(self):
        result = self.run_audit(ROOT, 'governance')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('CUTOVER', result.stdout)

    def test_frozen_exit_snapshot_is_complete_and_preserves_proxy_limitation(self):
        snapshot = json.loads((ROOT / 'MODEL/modules/Exit/V2/MODULE_VERSION.json').read_text(encoding='utf-8'))
        self.assertEqual('Exit', snapshot['module'])
        self.assertEqual('V2', snapshot['version'])
        self.assertEqual({'Monster50', 'Rapid20'}, set(snapshot['lanes']))
        self.assertEqual([], snapshot['candidates'])
        self.assertEqual('PIT_PROXY_RESEARCH_ONLY', snapshot['freeze']['research_pit_limitation'])
        self.assertEqual({'M50_HOLD_EXIT_STATE'}, set(snapshot['reference_dependencies']['Monster50']))
        self.assertEqual({'R20_D46_EXIT'}, set(snapshot['reference_dependencies']['Rapid20']))

    def test_cutover_mode_accepts_complete_composition(self):
        result = self.run_audit(ROOT, 'cutover')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('CUTOVER', result.stdout)

    def test_missing_composition_is_not_treated_as_cutover(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text('# Latest Model\n', encoding='utf-8')
            result = self.run_audit(repo, 'governance')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('MISSING_COMPOSITION_STATE', result.stdout)

    def test_missing_architecture_topology_fails_closed(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root); (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: MIGRATION_GATE_ACTIVE -->\n', encoding='utf-8')
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text('Architecture Version: `TEST`\n', encoding='utf-8')
            result = self.run_audit(repo, 'governance')
        self.assertEqual(result.returncode, 2)
        self.assertIn('MISSING_ARCHITECTURE_TOPOLOGY', result.stdout)

    def test_dangling_latest_version_fails_cutover(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text(
                'Architecture Version: `TEST`\n<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"]} -->\n', encoding='utf-8')
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n<!-- ARCHITECTURE_VERSION: TEST -->\n'
                '| Module | Latest Version |\n| --- | --- |\n'
                '| Select | `MODEL/modules/Select/V1/MODULE_VERSION.json` |\n',
                encoding='utf-8',
            )
            result = self.run_audit(repo, 'cutover')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('DANGLING_VERSION', result.stdout)

    def test_functional_module_rejects_monster50_top_level_row(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root); (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text(
                'Architecture Version: `TEST`\n<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"]} -->\n', encoding='utf-8')
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n<!-- ARCHITECTURE_VERSION: TEST -->\n| Module | Latest Version |\n| --- | --- |\n'
                '| Monster50 | `MODEL/modules/Monster50/V1/MODULE_VERSION.json` |\n', encoding='utf-8')
            result = self.run_audit(repo, 'cutover')
        self.assertEqual(result.returncode, 2)
        self.assertIn('INVALID_FUNCTIONAL_MODULE:Monster50', result.stdout)

    def test_snapshot_requires_dependency_declaration_for_every_required_lane(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / 'MODEL' / 'modules' / 'Select' / 'V1').mkdir(parents=True)
            (repo / 'DATA').mkdir()
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text(
                'Architecture Version: `TEST`\n'
                '<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"]} -->\n',
                encoding='utf-8',
            )
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n'
                '<!-- ARCHITECTURE_VERSION: TEST -->\n'
                '| Module | Latest Version |\n| --- | --- |\n'
                '| Select | `MODEL/modules/Select/V1/MODULE_VERSION.json` |\n',
                encoding='utf-8',
            )
            (repo / 'DATA' / 'PROJECT_DATA_DEPENDENCY_MANIFEST.csv').write_text(
                'dependency_id,role,consumer_scopes\n', encoding='utf-8')
            snapshot = {
                'schema': 'MODULE_VERSION_V1', 'module': 'Select', 'version': 'V1',
                'architecture_version': 'TEST',
                'lanes': {'Monster50': {'state': 'x'}, 'Rapid20': {'state': 'x'}},
                'freeze': {'status': 'x'}, 'candidates': [],
                'reference_dependencies': {'Monster50': []},
                'validation': {'transaction_id': 'T', 'reference_completeness': 'PASS', 'status': 'PASS'},
            }
            (repo / 'MODEL' / 'modules' / 'Select' / 'V1' / 'MODULE_VERSION.json').write_text(
                json.dumps(snapshot), encoding='utf-8')
            result = self.run_audit(repo, 'cutover')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('REFERENCE_DEPENDENCY_LANES_MISMATCH:Select', result.stdout)


if __name__ == '__main__':
    unittest.main()
