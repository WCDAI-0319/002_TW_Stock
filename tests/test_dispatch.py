"""Routing and task preparation; no agents, external service or stock simulation."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from dispatch import prepare_task, route_task as _route_task

def route_task(kind, **kwargs):
    kwargs.setdefault("work_class", "L3")
    return _route_task(kind, main_work_class="L3", main_reason="test parent owns integration", **kwargs)


class DispatchTests(unittest.TestCase):
    def test_routine_and_research_model_floors(self):
        self.assertEqual(route_task('organize',work_class='L1')['profile'], 'LUNA_MEDIUM')
        result = route_task('research')
        self.assertEqual((result['requested_model'], result['requested_reasoning']),
                         ('gpt-6.1-sol', 'high'))
        self.assertEqual(result['skills'], ['research'])
        self.assertFalse(result['native_work_started'])

    def test_deep_work_requires_reason_and_never_downgrades(self):
        with self.assertRaises(ValueError):
            route_task('validate', deep=True)
        calls = []
        result = route_task('validate', work_class='L4', deep=True, reason='accounting interaction',
                            adviser=lambda *args: calls.append(args))
        self.assertEqual(result['profile'], 'SOL_XHIGH')
        self.assertEqual(result['jev']['status'], 'skipped')
        self.assertEqual(result['jev']['reason'], 'UNIQUE_ROUTE')
        self.assertEqual(calls, [])

    def test_manual_profiles_cannot_be_auto_enabled(self):
        for name in ['ASTRA_HIGH', 'ASTRA_MAX', 'PRO']:
            result = route_task('research', profile=name)
            self.assertTrue(result['requires_user_decision'])
            self.assertFalse(result['execution_allowed'])
        legacy=route_task('research', profile='LUNA_LOW')
        self.assertEqual((legacy['requested_model'],legacy['requested_reasoning']),('gpt-6-luna','low'))
        self.assertFalse(legacy['execution_allowed'])

    def test_unknown_task_is_not_silently_substituted(self):
        with self.assertRaises(ValueError):
            route_task('unknown')

    def test_explicit_profile_is_fixed_without_adviser_call(self):
        calls = []
        result = route_task('research', work_class='L4', reason='specific technical problem', profile='SOL_XHIGH', adviser=lambda *args: (
            calls.append(args) or {'status': 'success', 'choice': 'SOL_HIGH'}))
        self.assertEqual(result['profile'], 'SOL_XHIGH')
        self.assertEqual(result['jev']['reason'], 'EXPLICIT_PROFILE')
        self.assertEqual(calls, [])

    def test_all_configured_credentials_are_rejected_before_route_output(self):
        with patch.dict('os.environ', {'TYPESAFE_API_KEY': 'fake-primary-private',
                                      'JEV_API_KEY': 'fake-secondary-private'}):
            with self.assertRaises(ValueError):
                route_task('research', reason='fake-secondary-private')

    def test_all_configured_credentials_are_rejected_before_task_persistence(self):
        with patch.dict('os.environ', {'TYPESAFE_API_KEY': 'fake-primary-private',
                                      'JEV_API_KEY': 'fake-secondary-private'}):
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                with self.assertRaises(ValueError):
                    prepare_task('private-check', 'fake-secondary-private', 'report', '/root/a',
                                 ['CODE/new'], route_task('research'), root=root)
                self.assertFalse((root / 'RESULTS/private-check').exists())

    def test_credential_in_adviser_result_is_not_echoed(self):
        with patch.dict('os.environ', {'JEV_API_KEY': 'FAKE_SECONDARY_PRIVATE'}):
            result = route_task('research', adviser=lambda *args: {
                'status': 'success', 'choice': 'SOL_XHIGH', 'confidence': 'FAKE_SECONDARY_PRIVATE'})
            self.assertNotIn('FAKE_SECONDARY_PRIVATE', json.dumps(result))
            self.assertEqual(result['profile'], 'SOL_HIGH')

    def test_adviser_can_choose_only_eligible_profile(self):
        result = route_task('research', adviser=lambda *args: {
            'status': 'success', 'choice': 'SOL_XHIGH', 'confidence': .8})
        self.assertEqual(result['profile'], 'SOL_HIGH')
        self.assertEqual(result['jev']['reason'], 'UNIQUE_ROUTE')
        self.assertTrue(result['execution_allowed'])
        forbidden = route_task('research', adviser=lambda *args: {
            'status': 'success', 'choice': 'ASTRA_HIGH'})
        self.assertEqual(forbidden['profile'], 'SOL_HIGH')

    def test_unavailable_and_throwing_adviser_keep_default_without_secret(self):
        result = route_task('code', adviser=lambda *args: {
            'status': 'unavailable', 'reason': 'CREDENTIALS_UNAVAILABLE'})
        self.assertEqual(result['profile'], 'SOL_HIGH')
        def broken(*args):
            raise RuntimeError('fake-secret-value')
        result = route_task('code', adviser=broken)
        self.assertEqual(result['profile'], 'SOL_HIGH')
        self.assertNotIn('fake-secret-value', json.dumps(result))

    def test_prepare_one_record_without_claiming_admission_or_overwriting(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            record = prepare_task('new-study', 'new hypothesis', 'comparison report',
                                  '/root/researcher', ['CODE/new_study'],
                                  route_task('research'), inputs=['RESULTS/RESEARCH_INDEX.md'], root=root)
            self.assertEqual(record, (root / 'RESULTS/new-study/TASK.md').resolve())
            content = record.read_text(encoding='utf-8')
            self.assertIn('待派工', content)
            self.assertIn('gpt-6.1-sol', content)
            self.assertIn('RESULTS/RESEARCH_INDEX.md', content)
            with self.assertRaises(FileExistsError):
                prepare_task('new-study', 'x', 'y', '/root/a', ['CODE/new_study'],
                             route_task('research'), root=root)
            self.assertEqual(record.read_text(encoding='utf-8'), content)

    def test_scope_cannot_escape_or_cover_frozen_sources(self):
        for scope in ['../outside', 'C:/outside', '.', 'Initial_Files',
                      'HISTORY/research_snapshots', 'CENTRAL/SPEC.md',
                      'CENTRAL/MAINLINE_AUTHORIZATION.json']:
            with self.subTest(scope=scope), tempfile.TemporaryDirectory() as folder:
                with self.assertRaises(ValueError):
                    prepare_task('scope-check', 'x', 'y', '/root/a', [scope],
                                 route_task('code'), root=Path(folder))
                self.assertFalse((Path(folder) / 'RESULTS/scope-check').exists())

    def test_invalid_task_name_or_manual_route_creates_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ['../escape', 'con', 'name.']:
                with self.assertRaises(ValueError):
                    prepare_task(name, 'x', 'y', '/root/a', ['CODE/new'],
                                 route_task('code'), root=root)
            with self.assertRaises(ValueError):
                prepare_task('manual-test', 'x', 'y', '/root/a', ['CODE/new'],
                             route_task('code', profile='ASTRA_HIGH'), root=root)

    def test_routing_references_the_existing_skill_set(self):
        policy = json.loads((ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf8'))['native_dispatch']
        names = {skill for task in policy['tasks'].values() for skill in task['skills']}
        names.update(policy['procedure_only_skills'])
        self.assertEqual(names, {path.parent.name for path in (ROOT / 'SKILLS').glob('*/SKILL.md')})


if __name__ == '__main__':
    unittest.main()
