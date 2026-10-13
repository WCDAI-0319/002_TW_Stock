import json
import copy
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from tools.job_authority import load_effective_authority
from tools.job_controller import resolve_supervisor_action


ROOT = Path(__file__).resolve().parents[1]


class CandidateAutonomyContractTests(unittest.TestCase):
    def test_candidate_lifecycle_is_autonomous_but_freeze_remains_reserved(self):
        authority=load_effective_authority(ROOT)
        # This test owns an active-Job fixture, independent of the checkout's
        # already recorded research completion. Keep the real controller guard.
        authority=copy.deepcopy(authority)
        authority['job_active']=True
        authority['pointer']['job_status']='ACTIVE'
        state={'status':'READY','task_id':'T','mainline_job':authority['job'],
               'input_hash':'a','expected_input_hash':'a','base_commit':'b','expected_base_commit':'b'}
        self.assertEqual('START_READY',resolve_supervisor_action(state,authority,
                         {'research_baseline_adoption':True,'evidence_dominant':True})['action'])
        self.assertEqual('USER_GATE',resolve_supervisor_action(state,authority,
                         {'freeze_or_production':True})['action'])

        authority['job_active']=False
        authority['pointer']['job_status']='COMPLETE'
        self.assertEqual('JOB_COMPLETE',resolve_supervisor_action(state,authority,
                         {'research_baseline_adoption':True,'evidence_dominant':True})['action'])

    def test_workspace_policy_preserves_candidate_evidence_without_a_promotion_gate(self):
        policy = (ROOT / "CENTRAL" / "WORKSPACE_POLICY.md").read_text(encoding="utf-8")

        self.assertIn("Candidate creation, modification, comparison, combination", policy)
        self.assertIn("Freeze alone remains user-owned", policy)
        self.assertNotIn("The user alone decides Candidate promotion", policy)


class CompletedJobTerminalCompatibilityTests(unittest.TestCase):
    """Exercise the real status validator against immutable Git evidence."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.pwsh = shutil.which('pwsh') or str(Path(os.environ['USERPROFILE']) /
            '.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe')
        if not Path(self.pwsh).is_file():
            self.fail('Required PowerShell runtime unavailable')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root,
            stderr=subprocess.PIPE, text=True).strip()

    def save(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, indent=2) + '\n', encoding='utf8')

    def fixture(self, *, prior_done=42, prior_class='research', prior_path=None):
        self.git('init', '-b', 'main')
        self.git('config', 'user.name', 'terminal compatibility fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'core.autocrlf', 'false')
        self.prior_path = 'RESULTS/PRIOR-RESEARCH.json'
        prior = {'task_id': 'PRIOR-RESEARCH', 'status': 'COMPLETE',
            'authorized_input_blob': 'a' * 40, 'base_commit': 'b' * 40,
            'job_complete': True, 'uses_2026_outcomes': False,
            'frozen_v62': {'accepted_done': prior_done}, 'scientific_execution_count': 4}
        self.save(self.prior_path, prior)
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', {
            'mainline_job': 'JOB4_5', 'job_status': 'COMPLETE', 'status': 'COMPLETE',
            'task_id': 'PRIOR-RESEARCH', 'base_commit': 'b' * 40,
            'terminal_manifest': prior_path or self.prior_path,
            'current_task': {'task_id': 'PRIOR-RESEARCH', 'task_class': prior_class,
                'status': 'COMPLETE', 'input_blob': 'a' * 40}})
        self.git('add', '.')
        self.git('commit', '-m', 'immutable previously accepted research fixture')
        self.base = self.git('rev-parse', 'HEAD')
        self.prior_blob = self.git('rev-parse', self.base + ':' + self.prior_path)
        self.manifest = {'task_id': 'GOV-CURRENT', 'status': 'COMPLETE',
            'authorized_input_blob': 'c' * 40, 'base_commit': self.base,
            'scientific_execution_count': 0, 'research_execution_occurred': False,
            'job45_research_previously_complete': True,
            'frozen_v62_preservation': {'accepted_science': 42,
                'prior_terminal_git_blob': self.prior_blob}}
        self.pointer = {'mainline_job': 'JOB4_5', 'job_status': 'COMPLETE',
            'status': 'COMPLETE', 'task_id': 'GOV-CURRENT', 'base_commit': self.base,
            'terminal_manifest': 'RESULTS/GOV-CURRENT.json',
            'current_task': {'intent_schema': 'EXECUTION_INTENT_V1',
                'task_id': 'GOV-CURRENT', 'task_class': 'governance_repair',
                'status': 'COMPLETE', 'mainline_job': 'JOB4_5',
                'input_blob': 'c' * 40, 'dispatch_base_commit': self.base}}
        self.authority = {'mainline_job': 'JOB4_5', 'job4_5_complete': True,
            'job5_authorized': False, 'uses_2026_outcomes': False}
        (self.root / 'CENTRAL/CURRENT_STATUS.md').write_text(
            'Task: GOV-CURRENT\nTask Status: COMPLETE\nJob: JOB4_5\n'
            'Job Complete: true\nToken: COMPAT1\n\n## Next Gate\nCOMPAT1\n', encoding='utf8')

    def validate(self):
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', self.pointer)
        self.save('CENTRAL/MAINLINE_AUTHORIZATION.json', self.authority)
        self.save('RESULTS/GOV-CURRENT.json', self.manifest)
        return subprocess.run([self.pwsh, '-NoProfile', '-File',
            str(ROOT / 'tools/validate_terminal_current_status.ps1'),
            '-RepoPath', str(self.root), '-Token', 'COMPAT1'],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def reject(self, reason):
        result = self.validate()
        self.assertNotEqual(0, result.returncode, result.stdout)
        self.assertIn(reason, result.stdout)

    def test_governance_preserves_completed_science_without_replay(self):
        self.fixture()
        result = self.validate()
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn('PASS', result.stdout)

    def test_governance_cannot_claim_four_new_science_executions(self):
        self.fixture()
        self.manifest['scientific_execution_count'] = 4
        self.reject('current status governance science preservation mismatch')

    def test_research_still_requires_actual_four_executions(self):
        self.fixture()
        self.pointer['current_task']['task_class'] = 'research'
        self.manifest['frozen_v62'] = {'accepted_done': 42}
        self.reject('current status research completion evidence mismatch')

    def test_changed_prior_evidence_fails_exact_git_binding(self):
        self.fixture()
        self.save(self.prior_path, {'status': 'COMPLETE', 'forged': True})
        self.reject('current status prior research Git binding mismatch')

    def test_unaccepted_prior_science_is_not_inherited(self):
        self.fixture(prior_done=41)
        self.reject('current status prior research completion evidence mismatch')

    def test_prior_governance_cannot_substitute_for_research(self):
        self.fixture(prior_class='governance_repair')
        self.reject('current status prior governance authority mismatch')

    def test_foreign_prior_blob_is_rejected(self):
        self.fixture()
        self.manifest['frozen_v62_preservation']['prior_terminal_git_blob'] = 'd' * 40
        self.reject('current status prior research Git binding mismatch')

    def test_noncommit_base_is_rejected(self):
        self.fixture()
        self.pointer['base_commit'] = self.prior_blob
        self.pointer['current_task']['dispatch_base_commit'] = self.prior_blob
        self.manifest['base_commit'] = self.prior_blob
        self.reject('current status governance base commit unavailable')

    def test_foreign_prior_path_is_rejected(self):
        self.fixture(prior_path='../foreign.json')
        self.reject('current status prior research authority mismatch')

    def test_research_activity_cannot_hide_in_governance(self):
        self.fixture()
        self.manifest['research_execution_occurred'] = True
        self.reject('current status governance science preservation mismatch')

    def test_boolean_zero_is_not_an_execution_count(self):
        self.fixture()
        self.manifest['scientific_execution_count'] = False
        self.reject('current status governance science preservation mismatch')

    def test_job5_and_2026_gates_remain_fail_closed(self):
        self.fixture()
        self.authority['job5_authorized'] = True
        self.reject('current status research completion authority mismatch')


if __name__ == "__main__":
    unittest.main()
