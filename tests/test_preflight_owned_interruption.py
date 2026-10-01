"""Native disposable transactions for STOP after owned RUNNING publication."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from tests import test_execution_recovery_guards as fixtures

ROOT = Path(__file__).resolve().parents[1]


class OwnedInterruptionTests(unittest.TestCase):
    _git = fixtures.RunningPublicationTests._git
    _commit = fixtures.RunningPublicationTests._commit
    _repo = fixtures.RunningPublicationTests._repo
    bind = fixtures.RunningPublicationTests.bind

    def probe(self, variant):
        tmp, repo, base = self._repo()
        self.addCleanup(tmp.cleanup)
        remote = Path(self._git(repo, 'remote', 'get-url', 'origin'))
        ready = self._git(repo, 'rev-parse', 'origin/gpt-dispatch')
        blob = self._git(repo, 'rev-parse', 'origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md')
        self._git(repo, 'checkout', '-b', 'foreign', 'origin/gpt-dispatch')
        for name in ['CODEX_INPUT.md', 'CODEX_JOB_STATE.md']:
            p = repo/'CENTRAL'/name
            p.write_text(p.read_text().replace('TRANSITION-TEST', 'FOREIGN-TASK').replace(
                '01a0f154-2339-7241-9c66-3f0c503c2df4', '01a0f154-2339-7241-9c66-3f0c503c9999'))
        p = repo/'CENTRAL/CODEX_JOB_STATE.md'
        foreign_blob = self._git(repo, 'hash-object', 'CENTRAL/CODEX_INPUT.md')
        p.write_text(p.read_text().replace('status: READY', 'status: RUNNING') +
                     f'executor_status: ACTIVE\nrunning_main_base: {base}\nrunning_input_blob: {foreign_blob}\n')
        foreign = self._commit(repo, 'foreign disposable lock')
        self._git(repo, 'push', 'origin', foreign+':refs/heads/foreign-evidence')
        self._git(repo, 'checkout', 'main')
        self._git(repo, 'checkout', '-b', 'main-race')
        (repo/'main-race.txt').write_text('disposable main advance')
        race = self._commit(repo, 'disposable main race')
        self._git(repo, 'push', 'origin', race+':refs/heads/main-race-evidence')
        self._git(repo, 'checkout', 'main')
        def q(v): return "'" + str(v).replace("'", "''") + "'"
        script = repo/'tools/.runtime/codex/interleave.ps1'
        script.parent.mkdir(parents=True, exist_ok=True)
        original_hook = repo/'.git/hooks/pre-push'
        captured = repo/'.git/original-hook-input'
        original_text = f'#!/bin/sh\ncat > "{captured.as_posix()}"\nexit 1\n'
        script.write_text('\n'.join([
            '$taskGit=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
            '$global:taskPushes=0; $global:taskWorktrees=0; $global:taskRemoved=0; $global:taskFinalFailure=0',
            f'$taskVariant={q(variant)}',
            'function git {',
            ' $taskIsPush=($args[0] -eq "-C" -and "push" -in $args)',
            ' if ($args[0] -eq "worktree" -and $args[1] -eq "add") {',
            '  $global:taskWorktrees++',
            f'  if ($taskVariant -eq "transition_race" -and $global:taskWorktrees -eq 2) {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(foreign)} | Out-Null; & $taskGit fetch origin gpt-dispatch | Out-Null }}',
            ' }',
            ' if ($args[0] -eq "worktree" -and $args[1] -eq "remove") {',
            '  $global:taskRemoved++',
            '  if ($taskVariant -eq "cleanup" -and $global:taskRemoved -eq 1) { $global:LASTEXITCODE=97; return }',
            ' }',
            ' if ($taskVariant -eq "unreadable" -and $global:taskPushes -ge 1 -and $args[0] -eq "fetch" -and $args[2] -eq "gpt-dispatch") { $global:LASTEXITCODE=98; return }',
            ' if ($taskVariant -eq "final_read" -and $global:taskRemoved -ge 1 -and $args[0] -eq "fetch" -and $args[2] -eq "gpt-dispatch") { $global:LASTEXITCODE=98; return }',
            ' if ($taskVariant -eq "final_read_once" -and $global:taskRemoved -ge 1 -and $global:taskFinalFailure -eq 0 -and $args[0] -eq "fetch" -and $args[2] -eq "gpt-dispatch") { $global:taskFinalFailure++; $global:LASTEXITCODE=98; return }',
            ' if ($taskVariant -eq "posttransition_unreadable" -and $global:taskPushes -ge 2 -and $args[0] -eq "fetch" -and $args[2] -eq "gpt-dispatch") { $global:LASTEXITCODE=98; return }',
            f' if ($taskVariant -eq "ancestor_before_transition" -and $global:taskPushes -eq 1 -and $taskIsPush) {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(ready)} | Out-Null }}',
            ' $taskOutput=& $taskGit @args; $taskCode=$LASTEXITCODE',
            ' if ($taskIsPush -and $taskCode -eq 0) {',
            '  $global:taskPushes++',
            '  if ($global:taskPushes -eq 1) {',
            f'   if ($taskVariant -eq "foreign") {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(foreign)} | Out-Null }}',
            f'   if ($taskVariant -in @("main","transition_race","transition_reject","posttransition_unreadable","posttransition_foreign","ancestor_before_transition","original_hook_reject")) {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/main {q(race)} | Out-Null }}',
            f'   if ($taskVariant -eq "transition_reject") {{ [System.IO.File]::WriteAllText({q(remote/"hooks/pre-receive")}, "#!/bin/sh`ncat >/dev/null`nexit 1`n") }}',
            f'   if ($taskVariant -eq "original_hook_reject") {{ [System.IO.File]::WriteAllText({q(original_hook)}, {q(original_text)}) }}',
            '  }',
            f'  if ($global:taskPushes -eq 2 -and $taskVariant -eq "posttransition_foreign") {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(foreign)} | Out-Null }}',
            ' }',
            ' $global:LASTEXITCODE=$taskCode; $taskOutput',
            '}',
            f'& {q(ROOT/"tools/do_job_preflight.ps1")} -RepoPath {q(repo)}',
            'exit $LASTEXITCODE',
        ]), encoding='utf-8')
        if variant == 'prepublication':
            (remote/'hooks/pre-receive').write_text('#!/bin/sh\ncat >/dev/null\nexit 1\n', encoding='utf-8', newline='\n')
        r = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],
                           cwd=repo, capture_output=True, text=True)
        payload = json.loads([s for s in r.stdout.splitlines() if s.startswith('{')][-1])
        self.assertNotEqual(0, r.returncode, r.stdout+r.stderr)
        self.assertEqual('STOP', payload['decision'], r.stdout+r.stderr)
        self.assertIn('RUNNING', payload['reason'], payload)
        self._git(repo, 'fetch', 'origin', 'gpt-dispatch', 'main')
        head = self._git(repo,'rev-parse','origin/gpt-dispatch')
        state = self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
        failure_path = repo/'tools/.runtime/codex/running_publish_failure.json'
        failure = json.loads(failure_path.read_text(encoding='utf-8-sig')) if failure_path.exists() else {}
        if variant == 'original_hook_reject':
            self.assertEqual(original_text,original_hook.read_text())
            self.assertNotIn('core.hookspath',self._git(repo,'config','--list').lower())
            received=captured.read_text().split()
            self.assertEqual(4,len(received)); self.assertEqual('refs/heads/gpt-dispatch',received[2])
            self.assertEqual(failure['expected_running_head'],received[3])
            self.assertEqual(head,received[3])
        return repo, base, blob, ready, foreign, race, head, state, failure

    def assert_owned(self, variant):
        repo, base, blob, ready, foreign, race, head, state, failure = self.probe(variant)
        for row in ['status: RUNNING','task_id: TRANSITION-TEST','executor_status: INTERRUPTED',
                    'running_input_blob: '+blob,'running_main_base: '+base,
                    'executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4']:
            self.assertIn(row, state)
        self.assertEqual('VERIFIED_INTERRUPTED',failure['interruption']['outcome'])
        self.assertEqual(head,failure['interruption']['dispatch_head'])
        checkpoint = race if variant == 'main' else base
        self.assertIn('executor_checkpoint: '+checkpoint,state)
        self.assertEqual(failure['expected_running_head'], self._git(repo,'rev-parse',head+'^'))
        if variant != 'final_read_once': self.assertTrue(Path(failure['owned_worktree']).is_dir())

    def test_main_changes_after_owned_publish_persists_interrupted(self):
        self.assert_owned('main')

    def test_owned_cleanup_failure_persists_interrupted(self):
        self.assert_owned('cleanup')

    def test_final_transient_check_failure_persists_owned_interrupted(self):
        self.assert_owned('final_read_once')

    def test_prepublication_rejection_preserves_ready(self):
        _, _, _, ready, _, _, head, state, failure = self.probe('prepublication')
        self.assertEqual(ready,head); self.assertIn('status: READY',state)
        self.assertNotEqual('VERIFIED_INTERRUPTED',failure.get('interruption',{}).get('outcome'))

    def test_foreign_publication_and_transition_race_never_write_other_owner(self):
        for variant in ['foreign','transition_race']:
            with self.subTest(variant=variant):
                _, _, _, _, foreign, _, head, state, failure = self.probe(variant)
                self.assertEqual(foreign,head); self.assertIn('task_id: FOREIGN-TASK',state)
                self.assertIn('executor_status: ACTIVE',state)
                self.assertEqual('NOT_CONFIRMED',failure['interruption']['outcome'])

    def test_unreadable_control_or_rejected_transition_is_honest(self):
        for variant in ['unreadable','transition_reject','final_read']:
            with self.subTest(variant=variant):
                _, _, _, _, _, _, _, state, failure = self.probe(variant)
                self.assertIn('executor_status: ACTIVE',state)
                self.assertEqual('NOT_CONFIRMED',failure['interruption']['outcome'])
                self.assertTrue(failure['interruption']['error'])

    def test_pushed_transition_without_fresh_confirmation_claims_no_persistence_result(self):
        for variant in ['posttransition_unreadable','posttransition_foreign']:
            with self.subTest(variant=variant):
                _, _, _, _, foreign, _, head, state, failure = self.probe(variant)
                self.assertEqual('NOT_CONFIRMED',failure['interruption']['outcome'])
                if variant == 'posttransition_foreign':
                    self.assertEqual(foreign,head); self.assertIn('executor_status: ACTIVE',state)
                else:
                    self.assertIn('task_id: TRANSITION-TEST',state)
                    self.assertIn('executor_status: INTERRUPTED',state)

    def test_changed_ancestor_ref_is_not_overwritten_by_activity_fast_forward(self):
        _, _, _, ready, _, _, head, state, failure = self.probe('ancestor_before_transition')
        self.assertEqual(ready,head)
        self.assertIn('status: READY',state)
        self.assertEqual('NOT_CONFIRMED',failure['interruption']['outcome'])

    def test_existing_hook_rejection_input_bytes_and_configuration_are_preserved(self):
        _, _, _, _, _, _, _, state, failure = self.probe('original_hook_reject')
        self.assertIn('executor_status: ACTIVE',state)
        self.assertEqual('NOT_CONFIRMED',failure['interruption']['outcome'])


if __name__ == '__main__': unittest.main()
