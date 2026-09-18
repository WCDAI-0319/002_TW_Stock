import csv
import tempfile
import unittest
from pathlib import Path

from tools.module_dependency_audit import audit_dependencies


class ModuleDependencyAuditTests(unittest.TestCase):
    def manifest(self, root):
        path = Path(root) / 'manifest.csv'
        with path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['dependency_id', 'role', 'consumer_scopes'])
            writer.writeheader()
            writer.writerows([
                {'dependency_id': 'M50_RAW', 'role': 'DECISION_TIME', 'consumer_scopes': 'Select:Monster50;Entry:Monster50'},
                {'dependency_id': 'R20_RAW', 'role': 'DECISION_TIME', 'consumer_scopes': 'Select:Rapid20;Entry:Rapid20'},
                {'dependency_id': 'SHARED_CA', 'role': 'EXECUTION_ACCOUNTING', 'consumer_scopes': 'Exit:Monster50;Exit:Rapid20'},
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
