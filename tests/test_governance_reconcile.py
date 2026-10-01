"""Minimal permanent regressions for one-shot reconciliation, with disposable Git."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests import test_execution_recovery_guards as fixtures
from tests import test_terminal_workflow_reliability as terminal_fixtures

ROOT = Path(__file__).resolve().parents[1]


class ReconciliationPublicationTests(unittest.TestCase):
    _git = fixtures.RunningPublicationTests._git
    _commit = fixtures.RunningPublicationTests._commit
    _repo = fixtures.RunningPublicationTests._repo
    bind = fixtures.RunningPublicationTests.bind

    def test_initial_acquisition_does_not_overwrite_changed_ancestor(self):
        tmp, repo, _ = self._repo()
        with tmp:
            remote = Path(self._git(repo, 'remote', 'get-url', 'origin'))
            ready = self._git(repo, 'rev-parse', 'origin/gpt-dispatch')
            ancestor = self._git(repo, 'rev-parse', ready+'^')
            q = lambda v: "'"+str(v).replace("'", "''")+"'"
            script = repo/'tools/.runtime/codex/race.ps1'
            script.parent.mkdir(parents=True, exist_ok=True)
            script.write_text('\n'.join([
                '$taskNative=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
                '$global:taskInjected=$false',
                'function git {',
                ' if ("push" -in $args -and -not $global:taskInjected) {',
                f'  & $taskNative --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(ancestor)} | Out-Null',
                '  $global:taskInjected=$true',
                ' }',
                ' $taskOut=& $taskNative @args; $taskCode=$LASTEXITCODE',
                ' $global:LASTEXITCODE=$taskCode; $taskOut',
                '}',
                f'& {q(ROOT/"tools/do_job_preflight.ps1")} -RepoPath {q(repo)}',
                'exit $LASTEXITCODE',
            ]), encoding='utf-8')
            result = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],
                                    cwd=repo, capture_output=True, text=True)
            rows = [s for s in result.stdout.splitlines() if s.startswith('{')]
            payload = json.loads(rows[-1]) if rows else {}
            self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
            self.assertEqual('STOP',payload.get('decision'),result.stdout+result.stderr)
            self.assertEqual(ancestor,self._git(repo,'ls-remote','origin','refs/heads/gpt-dispatch').split()[0])

    def test_ack_does_not_overwrite_changed_running_ancestor(self):
        tmp, repo, _ = self._repo()
        with tmp:
            result,payload=fixtures.RunningPublicationTests.normal(self,repo)
            self.assertEqual('EXECUTE',payload.get('decision'),result.stdout+result.stderr)
            remote=Path(self._git(repo,'remote','get-url','origin'))
            running=self._git(repo,'rev-parse','origin/gpt-dispatch')
            ancestor=self._git(repo,'rev-parse',running+'^')
            blob=self._git(repo,'rev-parse','origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md')
            q=lambda v:"'"+str(v).replace("'","''")+"'"
            script=repo/'tools/.runtime/codex/ack-race.ps1'
            script.write_text('\n'.join([
                '$taskNative=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
                'function git {',
                f' if ("push" -in $args) {{ & $taskNative --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(ancestor)} | Out-Null }}',
                ' $taskOut=& $taskNative @args; $taskCode=$LASTEXITCODE; $global:LASTEXITCODE=$taskCode; $taskOut',
                '}',
                f'& {q(ROOT/"tools/ack_dispatch.ps1")} -RepoPath {q(repo)} -TaskId TRANSITION-TEST -InputBlob {q(blob)} -Status COMPLETE -TestMode',
            ]),encoding='utf8')
            result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],cwd=repo,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
            self.assertEqual(ancestor,self._git(repo,'ls-remote','origin','refs/heads/gpt-dispatch').split()[0])

    def test_production_ack_cannot_use_prior_task_green_checkpoint(self):
        tmp,repo,_=self._repo()
        with tmp:
            result,payload=fixtures.RunningPublicationTests.normal(self,repo)
            self.assertEqual('EXECUTE',payload.get('decision'),result.stdout+result.stderr)
            before=self._git(repo,'rev-parse','origin/gpt-dispatch')
            blob=self._git(repo,'rev-parse','origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md')
            for name in ('ack_dispatch.ps1','exact_git_push.ps1','execution_readiness.py'):
                shutil.copy2(ROOT/'tools'/name,repo/'tools'/name)
            # Offline CI is an isolated fixture seam; actual task/status/source
            # guards run without TestMode and must reject before publication.
            (repo/'tools/remote_governance_verification.py').write_text('print("fixture prior main CI green")\n',encoding='utf8')
            result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(repo/'tools/ack_dispatch.ps1'),
                '-RepoPath',str(repo),'-TaskId','TRANSITION-TEST','-InputBlob',blob,'-Status','COMPLETE'],cwd=repo,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
            self.assertIn('committed terminal task/status mismatch',result.stdout+result.stderr)
            self.assertEqual(before,self._git(repo,'ls-remote','origin','refs/heads/gpt-dispatch').split()[0])


class NativePublicationTests(unittest.TestCase):
    _git = fixtures.RunningPublicationTests._git

    def probe(self,ref,variant):
        with tempfile.TemporaryDirectory() as d:
            repo=Path(d)/'repo'; repo.mkdir(); remote=Path(d)/'origin.git'
            self._git(repo,'init','-b','main'); self._git(repo,'config','user.name','fixture'); self._git(repo,'config','user.email','fixture@example.invalid')
            marker=repo/'marker'; marker.write_text('root'); self._git(repo,'add','marker'); self._git(repo,'commit','-m','root')
            ancestor=self._git(repo,'rev-parse','HEAD')
            marker.write_text('old'); self._git(repo,'add','marker'); self._git(repo,'commit','-m','old')
            old=self._git(repo,'rev-parse','HEAD'); self._git(repo,'init','--bare',str(remote)); self._git(repo,'remote','add','origin',str(remote)); self._git(repo,'push','origin',old+':'+ref)
            marker.write_text('new'); self._git(repo,'add','marker'); self._git(repo,'commit','-m','new'); new=self._git(repo,'rev-parse','HEAD')
            saved=repo/'saved-hooks'; saved.mkdir(); hook=saved/'pre-push'; captured=repo/'hook-input'; args_file=repo/'hook-args'
            self._git(repo,'config','core.hooksPath','saved-hooks')
            sh=lambda p:"'"+str(p).replace('\\','/').replace("'","'\"'\"'")+"'"
            hook_text='#!/bin/sh\ncat > '+sh(captured)+'\nprintf "%s\\n" "$@" > '+sh(args_file)+'\n'
            if variant=='hook_reject': hook_text+='exit 67\n'
            elif variant=='server_race': hook_text+='git --git-dir '+sh(remote)+' update-ref '+sh(ref)+' '+ancestor+'\nexit 0\n'
            else: hook_text+='exit 0\n'
            hook.write_text(hook_text,encoding='utf8',newline='\n'); config=(repo/'.git/config').read_bytes()
            if variant=='ancestor': self._git(remote,'update-ref',ref,ancestor)
            q=lambda v:"'"+str(v).replace("'","''")+"'"
            script=Path(d)/'push.ps1'
            script.write_text(f'. {q(ROOT/"tools/exact_git_push.ps1")}\nInvoke-ExactGitPush {q(repo)} {q(new)} {q(old)} {q(ref)}\n',encoding='utf8')
            result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],capture_output=True,text=True)
            actual=self._git(remote,'rev-parse',ref)
            self.assertEqual(config,(repo/'.git/config').read_bytes()); self.assertEqual(hook_text,hook.read_text())
            if variant=='success': self.assertEqual(0,result.returncode,result.stdout+result.stderr); self.assertEqual(new,actual)
            else: self.assertNotEqual(0,result.returncode,result.stdout+result.stderr); self.assertEqual(ancestor if variant in {'ancestor','server_race'} else old,actual)
            if variant!='ancestor':
                self.assertEqual([new,new,ref,old],captured.read_text().split())
                self.assertEqual(['origin',str(remote)],args_file.read_text().splitlines())

    def test_both_exact_refs_preserve_hooks_and_reject_publication_races(self):
        for ref in ('refs/heads/main','refs/heads/gpt-dispatch'):
            for variant in ('success','ancestor','hook_reject','server_race'):
                with self.subTest(ref=ref,variant=variant): self.probe(ref,variant)


class FinalizerPublicationTests(unittest.TestCase):
    task_id=terminal_fixtures.FinalizerArchitectureReviewStateTests.task_id
    _git=staticmethod(terminal_fixtures.FinalizerArchitectureReviewStateTests._git)
    _fixture=terminal_fixtures.FinalizerArchitectureReviewStateTests._fixture
    _run_finalizer=terminal_fixtures.FinalizerArchitectureReviewStateTests._run_finalizer

    def test_main_ancestor_race_cannot_publish_terminal_checkpoint(self):
        tmp,repo,ancestor=self._fixture(include_route_metadata=True,complete_ack=False)
        with tmp:
            evidence=repo/'RESULTS/evidence.md'; evidence.write_text(evidence.read_text()+'\nfixture checkpoint\n')
            self._git(repo,'add','RESULTS/evidence.md'); self._git(repo,'commit','-m','checkpoint'); self._git(repo,'push','origin','main')
            evidence.write_text(evidence.read_text()+'\nfinal evidence\n')
            remote=Path(self._git(repo,'remote','get-url','origin'))
            q=lambda v:"'"+str(v).replace("'","''")+"'"
            script=Path(tmp.name)/'main-race.ps1'
            blob=self._git(repo,'rev-parse','origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md')
            script.write_text('\n'.join([
                '$taskNative=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
                'function git {',
                f' if ("push" -in $args) {{ & $taskNative --git-dir {q(remote)} update-ref refs/heads/main {q(ancestor)} | Out-Null }}',
                ' $taskOut=& $taskNative @args; $taskCode=$LASTEXITCODE; $global:LASTEXITCODE=$taskCode; $taskOut',
                '}',
                f'& {q(repo/"tools/finalize_dispatch.ps1")} -TaskId {q(self.task_id)} -Status COMPLETE -Evidence RESULTS/evidence.md -InputBlob {q(blob)}',
            ]),encoding='utf8')
            r=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],cwd=repo,capture_output=True,text=True)
            self.assertNotEqual(0,r.returncode,r.stdout+r.stderr)
            self.assertEqual(ancestor,self._git(repo,'ls-remote','origin','refs/heads/main').split()[0])
            self.assertIn('status: RUNNING',self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))

    def test_foreign_thread_fails_before_main_commit(self):
        tmp,repo,_=self._fixture(include_route_metadata=True,complete_ack=False)
        with tmp:
            before=self._git(repo,'rev-parse','main')
            self._git(repo,'checkout','gpt-dispatch')
            p=repo/'CENTRAL/CODEX_JOB_STATE.md'; p.write_text(p.read_text().replace('executor_thread_id: FINALIZER-FIXTURE','executor_thread_id: OTHER-WRITER'))
            self._git(repo,'add','CENTRAL/CODEX_JOB_STATE.md'); self._git(repo,'commit','-m','foreign thread'); self._git(repo,'push','origin','gpt-dispatch'); self._git(repo,'checkout','main')
            r=self._run_finalizer(repo)
            self.assertNotEqual(0,r.returncode,r.stdout+r.stderr)
            self.assertEqual(before,self._git(repo,'rev-parse','main'))
            self.assertIn('exact_running_owner_mismatch',r.stdout+r.stderr)


if __name__ == '__main__': unittest.main()
