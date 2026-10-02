import csv
import tempfile
import unittest
import subprocess
import sys
from pathlib import Path

from tools.module_dependency_audit import audit_dependencies


class ModuleDependencyAuditTests(unittest.TestCase):
    def test_skill_repo_cli_preserves_effective_set_fail_closed(self):
        repo = Path(__file__).resolve().parents[1]
        result = subprocess.run([sys.executable, '-B', str(repo / 'tools/module_dependency_audit.py'),
                                 '--repo', str(repo)], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        with tempfile.TemporaryDirectory() as missing:
            result = subprocess.run([sys.executable, '-B', str(repo / 'tools/module_dependency_audit.py'),
                                     '--repo', missing], capture_output=True, text=True)
            self.assertNotEqual(0, result.returncode)

    def manifest(self, root):
        path = Path(root) / 'manifest.csv'
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['dependency_id', 'role', 'consumer_scopes'])
            writer.writeheader()
            writer.writerows([
                {'dependency_id': 'M50_RAW', 'role': 'DECISION_TIME', 'consumer_scopes': 'Select:Monster50;Entry:Monster50'},
                {'dependency_id': 'R20_RAW', 'role': 'DECISION_TIME', 'consumer_scopes': 'Select:Rapid20;Entry:Rapid20'},
                {'dependency_id': 'SHARED_CA', 'role': 'EXECUTION_ACCOUNTING', 'consumer_scopes': 'Exit:Monster50;Exit:Rapid20'},
                {'dependency_id': 'EXEC_CAL', 'role': 'EXECUTION_ACCOUNTING', 'consumer_scopes': 'Portfolio / Execution'},
                {'dependency_id': 'EVAL', 'role': 'EVALUATION_ONLY', 'consumer_scopes': 'EVALUATION_ONLY_EXCLUDED'},
            ])
        return path

    def test_select_requires_both_functional_lanes(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(self.manifest(root), 'Select', {'Monster50': ['M50_RAW'], 'Rapid20': ['R20_RAW']})
        self.assertEqual([], issues)

    def test_omitted_effective_dependency_fails(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(self.manifest(root), 'Select', {'Monster50': [], 'Rapid20': ['R20_RAW']})
        self.assertIn('MISSING_EFFECTIVE:Select:Monster50:M50_RAW', issues)

    def test_unknown_declared_dependency_fails(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(self.manifest(root), 'Select', {'Monster50': ['M50_RAW', 'UNKNOWN'], 'Rapid20': ['R20_RAW']})
        self.assertIn('EXTRA_OR_UNKNOWN:Select:Monster50:UNKNOWN', issues)

    def test_shared_dependency_maps_to_each_scope(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(self.manifest(root), 'Exit', {'Monster50': ['SHARED_CA'], 'Rapid20': ['SHARED_CA']})
        self.assertEqual([], issues)

    def test_module_only_scope_is_shared_across_declared_lanes(self):
        with tempfile.TemporaryDirectory() as root:
            known = {'Portfolio / Execution': {'Core', 'Audit'}}
            issues = audit_dependencies(
                self.manifest(root),
                'Portfolio / Execution',
                {'Core': ['EXEC_CAL'], 'Audit': ['EXEC_CAL']},
                known,
            )
        self.assertEqual([], issues)

    def test_module_only_scope_fails_when_legal_lane_is_omitted(self):
        with tempfile.TemporaryDirectory() as root:
            known = {'Portfolio / Execution': {'Core'}}
            issues = audit_dependencies(
                self.manifest(root), 'Portfolio / Execution', {}, known
            )
        self.assertIn(
            'MISSING_EFFECTIVE:Portfolio / Execution:Core:EXEC_CAL', issues
        )

    def test_unknown_module_fails_closed(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(
                self.manifest(root), 'Typo Module', {}, {'Select': {'Monster50'}}
            )
        self.assertEqual(['UNKNOWN_MODULE_SCOPE:Typo Module'], issues)

    def test_unknown_declared_lane_fails_closed(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(
                self.manifest(root),
                'Select',
                {'TypoLane': []},
                {'Select': {'Monster50', 'Rapid20'}},
            )
        self.assertIn('UNKNOWN_LANE_SCOPE:Select:TypoLane', issues)

    def test_unknown_manifest_lane_fails_closed(self):
        with tempfile.TemporaryDirectory() as root:
            manifest = self.manifest(root)
            with manifest.open('a', newline='', encoding='utf-8') as stream:
                csv.writer(stream).writerow(['TYPO_SCOPE', 'DECISION_TIME', 'Select:TypoLane'])
            issues = audit_dependencies(
                manifest,
                'Select',
                {'Monster50': ['M50_RAW'], 'Rapid20': ['R20_RAW']},
                {'Select': {'Monster50', 'Rapid20'}},
            )
        self.assertIn(
            'UNKNOWN_MANIFEST_SCOPE:Select:TypoLane:TYPO_SCOPE', issues
        )

    def test_evaluation_only_dependency_is_excluded(self):
        with tempfile.TemporaryDirectory() as root:
            issues = audit_dependencies(
                self.manifest(root),
                'Select',
                {'Monster50': ['M50_RAW'], 'Rapid20': ['R20_RAW']},
                {'Select': {'Monster50', 'Rapid20'}},
            )
        self.assertFalse(any('EVAL' in issue for issue in issues))
