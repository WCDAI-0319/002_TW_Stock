"""Bounded operational regressions; transactions use disposable local Git remotes."""
import json
import subprocess
import unittest
import tempfile
import shutil
from unittest.mock import patch
from pathlib import Path
from tests import test_preflight_governance_reopen as reopen_fixtures

ROOT = Path(__file__).resolve().parents[1]


class RunningPublicationTests(unittest.TestCase):
    _git=reopen_fixtures.GovernanceReopenTests._git
    _commit=reopen_fixtures.GovernanceReopenTests._commit
    def _repo(self,**kwargs):
        result=reopen_fixtures.GovernanceReopenTests._repo(self,**kwargs)
        self.bind(result[1])
        return result
    def normal(self, repo):
        result = subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',
                                 str(ROOT/'tools/do_job_preflight.ps1'),'-RepoPath',str(repo)],
                                cwd=repo,capture_output=True,text=True)
        rows=[line for line in result.stdout.splitlines() if line.startswith('{')]
        return result, json.loads(rows[-1]) if rows else {}

    def test_rejected_native_push_never_claims_execute(self):
        tmp,repo,base=self._repo()
        with tmp:
            remote=Path(self._git(repo,'remote','get-url','origin'))
            (remote/'hooks/pre-receive').write_text('#!/bin/sh\ncat >/dev/null\nexit 1\n',encoding='utf-8',newline='\n')
            before=self._git(repo,'rev-parse','origin/gpt-dispatch')
            result,payload=self.normal(repo)
            self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
            self.assertEqual('STOP',payload.get('decision'))
            self.assertIn('native git failed',payload.get('reason',''))
            self.assertEqual(before,self._git(repo,'rev-parse','origin/gpt-dispatch'))
            self.assertIn('status: READY',self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))

    def bind(self,repo,checkout=None):
        self._git(repo,'checkout','gpt-dispatch')
        fields={'execution_checkout':str(checkout or repo),'executor_thread_id':'01a0f154-2339-7241-9c66-3f0c503c2df4',
                'target_repo':self._git(repo,'remote','get-url','origin')}
        for name in ['CODEX_INPUT.md','CODEX_JOB_STATE.md']:
            p=repo/'CENTRAL'/name
            lines=[line for line in p.read_text().splitlines() if line.split(':',1)[0] not in fields]
            p.write_text('\n'.join(lines+[f'{k}: {v}' for k,v in fields.items()])+'\n')
        blob=self._git(repo,'hash-object','CENTRAL/CODEX_INPUT.md')
        p=repo/'CENTRAL/CODEX_JOB_STATE.md'
        import re
        p.write_text(re.sub(r'input_hash_or_blob: .*','input_hash_or_blob: '+blob,p.read_text()))
        self._git(repo,'add','CENTRAL'); self._git(repo,'commit','-m','bound fixture identity')
        self._git(repo,'push','origin','gpt-dispatch'); self._git(repo,'checkout','main')

    def test_clean_staging_cannot_substitute_dirty_bound_target(self):
        tmp,repo,base=self._repo()
        with tmp:
            target=repo/'tools/.runtime/codex/actual'
            target.parent.mkdir(parents=True)
            self._git(repo,'clone','--branch','main',self._git(repo,'remote','get-url','origin'),str(target))
            (target/'unique.txt').write_text('preserve')
            self.bind(repo,target)
            before=self._git(repo,'rev-parse','origin/gpt-dispatch')
            result,payload=self.normal(repo)
            self.assertEqual('STOP',payload.get('decision'),result.stdout+result.stderr)
            self.assertEqual(before,self._git(repo,'rev-parse','origin/gpt-dispatch'))
            self.assertTrue((target/'unique.txt').exists())

    def test_exact_clean_target_one_normal_lock_only(self):
        tmp,repo,base=self._repo()
        with tmp:
            first,payload=self.normal(repo)
            self.assertEqual('EXECUTE',payload.get('decision'),first.stdout+first.stderr)
            head=self._git(repo,'rev-parse','origin/gpt-dispatch')
            second,payload2=self.normal(repo)
            self.assertEqual('STOP',payload2.get('decision'))
            self.assertEqual(head,self._git(repo,'rev-parse','origin/gpt-dispatch'))

    def test_each_native_failure_and_changed_ref_race_fail_closed(self):
        for variant in ['fetch','worktree','add','commit','push','dispatch_before_lock','dispatch_at_worktree','dispatch_after_push','main_after_push']:
            with self.subTest(variant=variant):
                tmp,repo,base=self._repo()
                with tmp:
                    remote=Path(self._git(repo,'remote','get-url','origin'))
                    before=self._git(repo,'rev-parse','origin/gpt-dispatch')
                    parent=base if variant=='main_after_push' else before
                    tree=self._git(repo,'rev-parse',parent+'^{tree}')
                    race=self._git(repo,'commit-tree',tree,'-p',parent,'-m','disposable race')
                    self._git(repo,'push','origin',race+':refs/heads/race-evidence')
                    with tempfile.TemporaryDirectory() as script_dir:
                        script=Path(script_dir)/'fault.ps1'
                        def q(value): return "'"+str(value).replace("'","''")+"'"
                        script.write_text('\n'.join([
                            '$taskGit=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
                            '$global:taskFetchCount=0',
                            'function git {',
                            '  if ($args[0] -eq "fetch") { $global:taskFetchCount++ }',
                            f'  $taskVariant={q(variant)}',
                            '  $taskFail=($taskVariant -eq "fetch" -and $args[0] -eq "fetch") -or ($taskVariant -eq "worktree" -and $args[0] -eq "worktree" -and $args[1] -eq "add") -or ($args[0] -eq "-C" -and ($args[2] -eq $taskVariant -or ($taskVariant -eq "push" -and "push" -in $args)))',
                            '  if ($taskFail) { $global:LASTEXITCODE=91; return }',
                            f'  if ($taskVariant -eq "dispatch_before_lock" -and $args[0] -eq "fetch" -and $global:taskFetchCount -eq 2) {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(race)} | Out-Null }}',
                            f'  if ($taskVariant -eq "dispatch_at_worktree" -and $args[0] -eq "worktree" -and $args[1] -eq "add") {{ & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(race)} | Out-Null; & $taskGit fetch origin gpt-dispatch | Out-Null }}',
                            '  $taskOutput=& $taskGit @args; $taskCode=$LASTEXITCODE',
                            f'  if ($taskVariant -in @("dispatch_after_push","main_after_push") -and $args[0] -eq "-C" -and "push" -in $args -and $taskCode -eq 0) {{ $taskRef=if ($taskVariant -eq "main_after_push") {{"main"}} else {{"gpt-dispatch"}}; & $taskGit --git-dir {q(remote)} update-ref "refs/heads/$taskRef" {q(race)} | Out-Null }}',
                            '  $global:LASTEXITCODE=$taskCode; $taskOutput',
                            '}',
                            f'& {q(ROOT/"tools/do_job_preflight.ps1")} -RepoPath {q(repo)}',
                            'exit $LASTEXITCODE',
                        ]),encoding='utf-8')
                        result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],cwd=repo,capture_output=True,text=True)
                        rows=[line for line in result.stdout.splitlines() if line.startswith('{')]
                        payload=json.loads(rows[-1]) if rows else {}
                        self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
                        self.assertEqual('STOP',payload.get('decision'),result.stdout+result.stderr)
                        if variant in ['fetch','worktree','add','commit','push']:
                            self.assertIn('native git failed',payload.get('reason',''))
                            self.assertEqual(before,self._git(repo,'rev-parse','origin/gpt-dispatch'))
                        if variant=='main_after_push':
                            self.assertIn('remote main changed',payload.get('reason',''))
                            self.assertIn('status: RUNNING',self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))
                        if variant=='dispatch_at_worktree':
                            self.assertEqual(race,self._git(repo,'rev-parse','origin/gpt-dispatch'))
                            self.assertIn('status: READY',self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))

    def test_pre_ready_read_only_readiness_and_missing_identity(self):
        tmp,repo,base=self._repo()
        with tmp:
            before=self._git(repo,'rev-parse','origin/gpt-dispatch')
            command=['python',str(ROOT/'tools/execution_readiness.py'),'--repo',str(repo),'--checkout',str(repo),
                     '--target-repo',self._git(repo,'remote','get-url','origin'),'--base',base,'--phase','pre-ready']
            result=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(0,result.returncode,result.stdout)
            unique=repo/'unique-user-file.txt'; unique.write_bytes(b'preserved')
            result=subprocess.run(command,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode); self.assertEqual(b'preserved',unique.read_bytes())
            self.assertEqual(before,self._git(repo,'rev-parse','origin/gpt-dispatch'))
            # The preparation owner invokes the actual same read-only seam.
            input_path=repo/'tools/.runtime/codex/pre-ready.md'; input_path.parent.mkdir(parents=True,exist_ok=True)
            input_path.write_text(self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md'))
            preparation=['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/validate_dispatch_content.ps1'),
                         '-InputPath',str(input_path),'-AuthorityPath',str(repo/'CENTRAL/ROADMAP.md'),'-CheckExecutionReadiness','-ExecutionRepoPath',str(repo)]
            result=subprocess.run(preparation,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode); self.assertIn('pre-READY',result.stdout+result.stderr)
            # Removing only this disposable fixture file restores the positive path.
            unique.unlink()
            result=subprocess.run(preparation,capture_output=True,text=True)
            self.assertEqual(0,result.returncode,result.stdout+result.stderr)

    def test_wrong_checkout_repo_and_base_never_claim_ready(self):
        tmp,repo,base=self._repo()
        with tmp:
            before=self._git(repo,'rev-parse','origin/gpt-dispatch')
            from tools.execution_readiness import assess
            for checkout,target,declared_base in [(str(repo/'missing'),'other/repo',base),(str(repo),'other/repo',base),(str(repo),self._git(repo,'remote','get-url','origin'),'0'*40)]:
                with self.subTest(checkout=checkout,target=target),self.assertRaises(ValueError): assess(repo,checkout,target,declared_base)
            self.assertEqual(before,self._git(repo,'rev-parse','origin/gpt-dispatch'))

    def test_normal_missing_checkout_or_task_fails_before_lock(self):
        for field in ['execution_checkout','task_id']:
            with self.subTest(field=field):
                tmp,repo,base=self._repo()
                with tmp:
                    self._git(repo,'checkout','gpt-dispatch')
                    for name in ['CODEX_INPUT.md','CODEX_JOB_STATE.md']:
                        p=repo/'CENTRAL'/name
                        p.write_text('\n'.join(line for line in p.read_text().splitlines() if not line.startswith(field+':'))+'\n')
                    self._commit(repo,'disposable missing identity')
                    self._git(repo,'push','origin','gpt-dispatch'); self._git(repo,'checkout','main')
                    before=self._git(repo,'rev-parse','origin/gpt-dispatch')
                    result,payload=self.normal(repo)
                    self.assertEqual('STOP',payload.get('decision'),result.stdout+result.stderr)
                    self.assertEqual(before,self._git(repo,'rev-parse','origin/gpt-dispatch'))

    def test_handoff_stage_inventory_requires_exact_task_and_input(self):
        tmp,repo,base=self._repo()
        with tmp:
            path=repo/'task-owned.txt'; path.write_text('bounded task evidence')
            manifest=repo/'tools/.runtime/codex/stage.json'; manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps({'task_id':'TASK','authorized_input_blob':'a'*40,'task_changed_paths':['task-owned.txt']}))
            self._git(repo,'add','task-owned.txt')
            cmd=['python',str(ROOT/'tools/execution_readiness.py'),'--repo',str(repo),'--checkout',str(repo),
                 '--target-repo',self._git(repo,'remote','get-url','origin'),'--phase','handoff','--task-id','TASK',
                 '--stage-manifest','tools/.runtime/codex/stage.json','--input-blob','a'*40]
            self.assertEqual(0,subprocess.run(cmd,capture_output=True).returncode)
            cmd[-1]='b'*40
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode); self.assertIn('STAGE_MANIFEST_TASK_INPUT_NOT_BOUND',result.stdout)
            self.assertTrue(path.is_file())

    def test_committed_backup_managed_temporary_and_runtime_pass_handoff(self):
        from tools.execution_readiness import assess
        tmp,repo,base=self._repo()
        with tmp:
            backup=repo/'HISTORY/backup/scoped'; backup.mkdir(parents=True)
            (backup/'manifest.json').write_text(json.dumps({'task_id':'TASK'}))
            (backup/'original.txt').write_bytes(b'preserved original')
            self._commit(repo,'committed scoped backup')
            temporary=repo/'TEMPORARY'; temporary.mkdir()
            (temporary/'allowed.txt').write_bytes(b'managed artifact')
            (temporary/'MANIFEST.csv').write_text('task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status\n'
                f'TASK,{base},TEMPORARY/allowed.txt,fixture,guards,fixture,regression,synthetic,PROMOTED\n')
            runtime=repo/'tools/.runtime/codex/local.json'; runtime.parent.mkdir(parents=True)
            runtime.write_text('{}')
            result=assess(repo,str(repo),self._git(repo,'remote','get-url','origin'),phase='handoff',task_id='TASK')
            self.assertEqual('PASS',result['decision'],result)
            (temporary/'unmanaged.txt').write_bytes(b'unknown unique evidence')
            result=assess(repo,str(repo),self._git(repo,'remote','get-url','origin'),phase='handoff',task_id='TASK')
            self.assertEqual('STOP',result['decision']); self.assertTrue((temporary/'unmanaged.txt').is_file())

    def test_unknown_staged_file_cannot_pass_handoff(self):
        from tools.execution_readiness import assess
        tmp,repo,base=self._repo()
        with tmp:
            (repo/'unrelated-personal-file.txt').write_text('preserve')
            self._git(repo,'add','unrelated-personal-file.txt')
            result=assess(repo,str(repo),self._git(repo,'remote','get-url','origin'),phase='handoff')
            self.assertEqual('STOP',result['decision'])

    def test_handoff_rename_requires_both_source_and_destination_scope(self):
        from tools.execution_readiness import assess
        tmp,repo,base=self._repo()
        with tmp:
            (repo/'unrelated-owner.txt').write_bytes(b'unique original')
            self._commit(repo,'fixture original owner')
            self._git(repo,'mv','unrelated-owner.txt','task-owned.txt')
            args=(repo,str(repo),self._git(repo,'remote','get-url','origin'))
            rejected=assess(*args,phase='handoff',allowed_staged_paths={'task-owned.txt'})
            self.assertEqual('STOP',rejected['decision']); self.assertEqual(b'unique original',(repo/'task-owned.txt').read_bytes())
            accepted=assess(*args,phase='handoff',allowed_staged_paths={'task-owned.txt','unrelated-owner.txt'})
            self.assertEqual('PASS',accepted['decision'])

    def test_same_lock_external_wait_and_verified_continuation(self):
        tmp,repo,base=self._repo()
        with tmp:
            first,payload=self.normal(repo); self.assertEqual('EXECUTE',payload.get('decision'))
            blob=payload['input_blob']
            for action,expected in [('INTERRUPT','INTERRUPTED'),('CONTINUE','ACTIVE')]:
                result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/set_executor_status.ps1'),
                    '-Action',action,'-TaskId','TRANSITION-TEST','-InputBlob',blob,'-Reason','disposable external dependency wait',
                    '-CheckpointSha',base,'-RepoPath',str(repo)],cwd=repo,capture_output=True,text=True)
                self.assertEqual(0,result.returncode,result.stdout+result.stderr)
                state=self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
                for required in ['status: RUNNING','executor_status: '+expected,'running_input_blob: '+blob,'running_main_base: '+base,
                                 'executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4']:
                    self.assertIn(required,state)
            self.assertEqual('STOP',self.normal(repo)[1].get('decision'))

    def test_activity_helper_never_mutates_interleaved_other_lock(self):
        tmp,repo,base=self._repo()
        with tmp:
            first,payload=self.normal(repo); self.assertEqual('EXECUTE',payload.get('decision'))
            blob=payload['input_blob']; remote=Path(self._git(repo,'remote','get-url','origin'))
            self._git(repo,'checkout','-b','foreign','origin/gpt-dispatch')
            for name in ['CODEX_INPUT.md','CODEX_JOB_STATE.md']:
                p=repo/'CENTRAL'/name; p.write_text(p.read_text().replace('TRANSITION-TEST','OTHER-TASK'))
            import re
            p=repo/'CENTRAL/CODEX_JOB_STATE.md'; foreign_blob=self._git(repo,'hash-object','CENTRAL/CODEX_INPUT.md')
            p.write_text(re.sub(r'running_input_blob: .*','running_input_blob: '+foreign_blob,p.read_text()))
            foreign=self._commit(repo,'foreign disposable task')
            self._git(repo,'push','origin',foreign+':refs/heads/race-evidence'); self._git(repo,'checkout','main')
            with tempfile.TemporaryDirectory() as directory:
                script=Path(directory)/'interleave.ps1'
                def q(value): return "'"+str(value).replace("'","''")+"'"
                script.write_text('\n'.join([
                    '$taskGit=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
                    'function git {',
                    ' if ($args[0] -eq "worktree" -and $args[1] -eq "add") {',
                    f'  & $taskGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(foreign)} | Out-Null',
                    '  & $taskGit fetch origin gpt-dispatch | Out-Null',
                    ' }',
                    ' & $taskGit @args; $global:LASTEXITCODE=$LASTEXITCODE',
                    '}',
                    f'& {q(ROOT/"tools/set_executor_status.ps1")} -Action PENDING -TaskId TRANSITION-TEST -InputBlob {q(blob)} -Reason "fixture gate" -RepoPath {q(repo)}',
                    'exit $LASTEXITCODE',
                ]),encoding='utf-8')
                result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],cwd=repo,capture_output=True,text=True)
                self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
                self._git(repo,'fetch','origin','gpt-dispatch')
                self.assertEqual(foreign,self._git(repo,'rev-parse','origin/gpt-dispatch'))
                state=self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
                self.assertIn('task_id: OTHER-TASK',state); self.assertIn('executor_status: ACTIVE',state)

    def test_continue_preserves_pending_proposal_without_granting_destructive_approval(self):
        import base64
        from tools.job_controller import verify_reserved_action
        tmp,repo,base=self._repo()
        with tmp:
            first,payload=self.normal(repo); self.assertEqual('EXECUTE',payload.get('decision'))
            blob=payload['input_blob']
            request={'task_id':'TRANSITION-TEST','pending_decision_id':'DELETE-REF-1','input_blob':blob,
              'base_commit':base,'action':'DELETE_REF','target':'refs/heads/task/retired',
              'expected_current_identity':base,'proposed_identity':'ABSENT'}
            path=repo/'tools/.runtime/codex/pending.json'; path.write_text(json.dumps(request),encoding='utf8')
            for action in ['PENDING','CONTINUE']:
                cmd=['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/set_executor_status.ps1'),
                    '-Action',action,'-TaskId','TRANSITION-TEST','-InputBlob',blob,'-Reason','exact reserved fixture request',
                    '-RepoPath',str(repo)]
                if action=='PENDING': cmd+=['-PendingDecisionPath',str(path)]
                result=subprocess.run(cmd,cwd=repo,capture_output=True,text=True)
                self.assertEqual(0,result.returncode,result.stdout+result.stderr)
                text=self._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
                row=[s for s in text.splitlines() if s.startswith('pending_decision_b64: ')]
                self.assertEqual(1,len(row))
                self.assertEqual(request,json.loads(base64.b64decode(row[0].split(': ',1)[1])))
            self.assertIn('executor_status: ACTIVE',text)
            self.assertEqual('STOP',verify_reserved_action(repo,request)['decision'])


class DispatchConstructionTests(unittest.TestCase):
    def test_valid_draft_and_malformed_construction_classes_are_read_only(self):
        from tools.execution_readiness import assess_construction
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'executor'; root.mkdir()
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
            git('init', '-b', 'main'); git('config', 'user.name', 'Fixture')
            git('config', 'user.email', 'fixture@example.invalid')
            for rel in ('CENTRAL/WORKSPACE_POLICY.md', 'CENTRAL/SKILL_ROUTING_POLICY.json',
                        'CENTRAL/AI_RUNTIME_LEVELS.json', 'CENTRAL/ROADMAP.md'):
                destination = root / rel; destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, destination)
            for name in ('workspace-hygiene', 'rule_audit', 'backup', 'cleanup', 'validation', 'data'):
                target = root / 'SKILLS' / name / 'SKILL.md'
                target.parent.mkdir(parents=True); target.write_text('# Fixture\n', encoding='utf-8')
            (root / '.gitignore').write_text('tools/.runtime/\n', encoding='utf-8')
            auth = {'mainline_job': 'JOB4_5', 'active_task_id': None, 'uses_2026_outcomes': False}
            pointer = {'mainline_job': 'JOB4_5', 'task_id': 'OLD', 'status': 'COMPLETE', 'uses_2026_outcomes': False}
            (root / 'CENTRAL/MAINLINE_AUTHORIZATION.json').write_text(json.dumps(auth))
            (root / 'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps(pointer))
            git('add', '-A'); git('commit', '-m', 'base'); base = git('rev-parse', 'HEAD')
            remote = Path(folder) / 'origin.git'
            git('init', '--bare', str(remote)); git('remote', 'add', 'origin', str(remote))
            git('push', 'origin', 'main'); git('checkout', '-b', 'gpt-dispatch')
            (root / 'CENTRAL/CODEX_JOB_STATE.md').write_text('status: COMPLETE\ntask_id: OLD\n')
            git('add', '-A'); git('commit', '-m', 'prior control'); git('push', 'origin', 'gpt-dispatch')
            parent = git('rev-parse', 'HEAD'); git('checkout', 'main')
            runtime = root / 'tools/.runtime/codex'; runtime.mkdir(parents=True)
            input_path, state_path, ingress_path = [runtime / name for name in ('input.md', 'state.md', 'grant.md')]
            skills = ', '.join('SKILLS/' + n + '/SKILL.md' for n in
                               ('workspace-hygiene', 'rule_audit', 'backup', 'cleanup', 'validation', 'data'))
            metadata = {
                'status': 'READY', 'task_id': 'NEW', 'task_class': 'repository_cleanup',
                'target_repo': str(remote), 'target_branch': 'main',
                'dispatch_base_commit': base, 'dispatch_parent_commit': parent,
                'mainline_job': 'JOB4_5', 'reopen_job': 'JOB4_5',
                'authority_mode': 'GOVERNANCE_REOPEN', 'job_contract': 'CENTRAL/ACTIVE_JOB_CONTRACT.json',
                'execution_scope': 'ROADMAP_JOB', 'uses_2026_outcomes': 'false',
                'scope_paths': 'MODEL/**, CODE/**, DATA/**', 'use_skills': skills, 'required_skills': skills,
                'task_actions': 'DATA_SEMANTIC_CHANGE, UNIQUE_LOCAL_MUTATION',
                'executor_thread_id': 'fixture-thread', 'execution_checkout': str(root),
                'recommended_level': 'LEVEL_4', 'recommended_runtime_display': 'GPT-6.1 Sol / XHigh',
                'terminal_status_sync_token': 'FIXTURE', 'ingress': 'DATA/Download/grant.md'}
            grant = {k: metadata[k] for k in ('task_id', 'authority_mode', 'reopen_job', 'mainline_job',
                                             'execution_scope', 'uses_2026_outcomes')}
            grant['status'] = 'USER_AUTHORIZED_REOPEN'
            native = {'model': 'gpt-6.1-sol', 'reasoning': 'xhigh', 'source': 'NATIVE_TURN_CONTEXT'}
            def write(values, authorization, *, bad_blob=False, pair_override=None):
                input_path.write_text(''.join(k + ': ' + v + '\n' for k, v in values.items()) + '\n# Task\n', encoding='utf-8')
                blob = git('hash-object', '--path=CENTRAL/CODEX_INPUT.md', str(input_path))
                state = {**values, 'input_path': 'CENTRAL/CODEX_INPUT.md',
                         'input_hash_or_blob': '0' * 40 if bad_blob else blob, **(pair_override or {})}
                state_path.write_text(''.join(k + ': ' + v + '\n' for k, v in state.items()), encoding='utf-8')
                ingress_path.write_text(''.join(k + ': ' + v + '\n' for k, v in authorization.items()) + '\n# Grant\n', encoding='utf-8')
            before = git('rev-parse', 'origin/gpt-dispatch')
            write(metadata, grant)
            with patch('tools.runtime_levels.native_runtime', return_value=native):
                self.assertEqual('PASS', assess_construction(root, input_path, state_path, ingress_path)['construction'])
                cases = [
                    ({k: v for k, v in metadata.items() if k != 'scope_paths'}, grant, False, None),
                    ({k: v for k, v in metadata.items() if k != 'executor_thread_id'}, grant, False, None),
                    ({**metadata, 'use_skills': skills.replace(', SKILLS/data/SKILL.md', '')}, grant, False, None),
                    ({**metadata, 'use_skills': skills + ', SKILLS/research/SKILL.md'}, grant, False, None),
                    ({**metadata, 'use_skills': skills + ', SKILLS/data/SKILL.md'}, grant, False, None),
                    (metadata, {**grant, 'task_id': 'OTHER'}, False, None),
                    (metadata, {**grant, 'status': 'READY'}, False, None),
                    (metadata, grant, True, None),
                    (metadata, grant, False, {'execution_checkout': str(root / 'missing')}),
                    ({**metadata, 'dispatch_base_commit': '0' * 40}, grant, False, None),
                    ({**metadata, 'uses_2026_outcomes': 'true'}, grant, False, None),
                    ({**metadata, 'authority_mode': 'ACTIVE_JOB'}, grant, False, None),
                    ({**metadata, 'reopen_job': 'JOB3'}, {**grant, 'reopen_job': 'JOB3'}, False, None),
                ]
                for values, authorization, bad_blob, pair_override in cases:
                    with self.subTest(values=values, bad_blob=bad_blob, pair_override=pair_override):
                        write(values, authorization, bad_blob=bad_blob, pair_override=pair_override)
                        with self.assertRaises(ValueError):
                            assess_construction(root, input_path, state_path, ingress_path)
                write(metadata, grant)
                with self.assertRaises(ValueError):
                    assess_construction(root, input_path, state_path)
                dirty = root / 'user-evidence.txt'; dirty.write_text('preserve')
                with self.assertRaises(ValueError):
                    assess_construction(root, input_path, state_path, ingress_path)
                self.assertEqual('preserve', dirty.read_text()); dirty.unlink()
            with patch('tools.runtime_levels.native_runtime', return_value={**native, 'model': 'wrong'}):
                with self.assertRaisesRegex(ValueError, 'MISS_MODEL'):
                    assess_construction(root, input_path, state_path, ingress_path)
            self.assertEqual(before, git('rev-parse', 'origin/gpt-dispatch'))
            self.assertEqual('', git('status', '--porcelain'))

    def test_header_scope_and_duplicate_fields_fail_before_ready(self):
        from tools.execution_readiness import construction_header
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'input.md'
            for text in ('status: READY\n\nscope_paths: MODEL/**\n',
                         'status: READY\ntask_id: A\ntask_id: B\n\n# Task\n'):
                with self.subTest(text=text):
                    path.write_text(text, encoding='utf-8')
                    with self.assertRaises(ValueError):
                        construction_header(path)
            path.write_text('status: READY\nscope_paths: MODEL/**, DATA/**\n\n# Task\n', encoding='utf-8')
            self.assertEqual('MODEL/**, DATA/**', construction_header(path)['scope_paths'])

    def test_repository_cleanup_exact_owner_skill_derivation(self):
        from tools.skill_router import required_project_skills, load_policy
        policy = load_policy(ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json')
        metadata = {'task_class': 'repository_cleanup',
                    'scope_paths': 'MODEL/**, CODE/**, DATA/**, CENTRAL/WORKSPACE_POLICY.md',
                    'task_actions': 'DATA_SEMANTIC_CHANGE, UNIQUE_LOCAL_MUTATION'}
        self.assertEqual({
            'SKILLS/workspace-hygiene/SKILL.md', 'SKILLS/rule_audit/SKILL.md',
            'SKILLS/backup/SKILL.md', 'SKILLS/cleanup/SKILL.md',
            'SKILLS/validation/SKILL.md', 'SKILLS/data/SKILL.md'},
            set(required_project_skills(metadata, policy)))


class HandoffTests(unittest.TestCase):
    def test_orphan_backup_stops_finalizer_without_losing_evidence(self):
        from tests.test_terminal_workflow_reliability import FinalizerArchitectureReviewStateTests
        fixture=FinalizerArchitectureReviewStateTests()
        tmp,repo,base=fixture._fixture(True)
        with tmp:
            path=repo/'HISTORY/backup/orphan/unique.txt'; path.parent.mkdir(parents=True); path.write_bytes(b'unique')
            result=fixture._run_finalizer(repo)
            self.assertNotEqual(0,result.returncode,result.stdout+result.stderr)
            self.assertIn('handoff_readiness',result.stdout+result.stderr)
            self.assertEqual(b'unique',path.read_bytes())
            self.assertEqual(base,fixture._git(repo,'rev-parse','HEAD'))


if __name__=='__main__': unittest.main()
