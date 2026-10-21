"""Original-lock, zero-effect pre-plan terminal evidence and runtime integration."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PreplanAbortTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root,
            stderr=subprocess.DEVNULL, text=True, encoding='utf8').strip()

    def save(self, path, data):
        full = self.root/path; full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(json.dumps(data, indent=2) if isinstance(data, dict) else data, encoding='utf8')

    def commit(self, message):
        self.git('add', '.'); self.git('commit', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def setUp(self):
        from tests.test_execution_planner import intent
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.task = 'PREPLAN-ABORT-FIXTURE'
        self.git('init', '-b', 'main'); self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid'); self.git('config', 'core.autocrlf', 'false')
        self.git('remote', 'add', 'origin', 'https://github.com/fixture/repo.git')
        self.save('tools/execution_planner.py', 'original compiler\n')
        self.save('CENTRAL/SKILL_ROUTING_POLICY.json', {'action_owner_routing': {'actions': {'GOVERNANCE_SEMANTICS': []}}})
        self.authority = {'mainline_job': 'JOB4_5', 'uses_2026_outcomes': False,
            'job4_5_complete': True, 'job5_authorized': False, 'active_task_id': None}
        self.pointer = {'schema_version': 3, 'mainline_job': 'JOB4_5', 'active_job': 'JOB4_5',
            'job_status': 'COMPLETE', 'uses_2026_outcomes': False, 'task_id': 'PREVIOUS', 'status': 'COMPLETE'}
        self.save('CENTRAL/MAINLINE_AUTHORIZATION.json', self.authority)
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', self.pointer)
        self.save('MODEL/frozen.json', {'sealed': True}); self.base = self.commit('immutable base')
        self.md = {'task_id': self.task, 'task_class': 'governance_repair', 'status': 'READY',
            'intent_schema': 'EXECUTION_INTENT_V1', 'mainline_job': 'JOB4_5', 'authority_mode': 'GOVERNANCE_REOPEN',
            'dispatch_base_commit': self.base, 'executor_thread_id': 'original-native-thread',
            'execution_checkout': str(self.root), 'target_repo': 'fixture/repo',
            'uses_2026_outcomes': 'false', 'terminal_status_sync_token': 'ABORTFIXTURE'}
        source = intent(); source['authority_envelope']['actions'].append('UNREGISTERED_DESCRIPTION')
        text = '\n'.join(k+': '+v for k,v in self.md.items()) + '\n\n```execution-intent\n'+json.dumps(source)+'\n```\n'
        self.save('CENTRAL/CODEX_INPUT.md', text); self.blob = self.git('hash-object', 'CENTRAL/CODEX_INPUT.md')
        self.state = {**self.md, 'status': 'READY', 'input_hash_or_blob': self.blob}
        self.state_text(); self.ready = self.commit('READY pair')
        self.state.update(status='RUNNING', executor_status='ACTIVE', running_main_base=self.base, running_input_blob=self.blob)
        self.state_text(); self.lock = self.commit('original lock')
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.lock)
        self.git('checkout', '--detach', self.base)
        self.manifest_path = 'RESULTS/'+self.task+'.json'; self.evidence_path = 'RESULTS/'+self.task+'.md'
        stdout = json.dumps({'status': 'STOP', 'reason': 'unknown authority action', 'canonical_mutations_allowed': False})
        self.manifest = {'schema_version': 3, 'task_id': self.task, 'status': 'BLOCKED',
            'authorized_input_blob': self.blob, 'base_commit': self.base,
            'executor_thread_id': self.md['executor_thread_id'], 'original_lock_commit': self.lock,
            'terminal_evidence': self.evidence_path, 'terminal_status_sync_token': 'ABORTFIXTURE',
            'preplan_abort': {'kind': 'PLANNER_COMPILE_FAILED_BEFORE_MUTATION', 'schema_version': 1,
                'observed_dispatch_head': self.lock, 'execution_stopped': True,
                'canonical_mutations_before_failure': [], 'no_other_productive_path': True,
                'blocked_prerequisite': 'Compiler rejected unknown authority action',
                'required_evidence_to_unblock': 'A lawful correction of the original authority incompatibility',
                'compiler_failure': {'argv': [sys.executable, '-B', 'tools/execution_planner.py', 'compile'],
                    'cwd': str(self.root), 'exit_code': 2, 'stdout': stdout,
                    'stdout_sha256': hashlib.sha256(stdout.encode()).hexdigest(),
                    'compiler_git_blob': self.git('rev-parse', self.base+':tools/execution_planner.py'),
                    'policy_git_blob': self.git('rev-parse', self.base+':CENTRAL/SKILL_ROUTING_POLICY.json')}}}
        self.pointer.update(task_id=self.task, status='BLOCKED', base_commit=self.base,
            terminal_manifest=self.manifest_path, terminal_evidence=self.evidence_path,
            current_task={**self.md, 'status': 'BLOCKED', 'input_blob': self.blob, 'dispatch_lock_commit': self.lock})
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', self.pointer)
        self.save('CENTRAL/CURRENT_STATUS.md', 'Task: '+self.task+'\nTask Status: BLOCKED\nterminal_status_sync_token: ABORTFIXTURE\n')
        self.save(self.evidence_path, 'Task: '+self.task+'\nStatus: BLOCKED\nterminal_status_sync_token: ABORTFIXTURE\n')
        self.save_manifest()

    def state_text(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md', '\n'.join(k+': '+v for k,v in self.state.items())+'\n')

    def save_manifest(self):
        self.save(self.manifest_path, self.manifest)

    def run_guard(self):
        return subprocess.run([sys.executable, '-B', str(ROOT/'tools/job_controller.py'),
            'verify-preplan-abort', '--repo', str(self.root), '--manifest', self.manifest_path],
            cwd=ROOT, text=True, capture_output=True)

    def publish_control(self, changes, *, files=None, message='later control'):
        """Build a disposable control commit without altering canonical files."""
        env = {**os.environ, 'GIT_INDEX_FILE': str(self.root/'.git/control-index')}
        def command(*args, data=None):
            return subprocess.check_output(['git', *args], cwd=self.root, env=env,
                input=data, text=True, encoding='utf8', stderr=subprocess.DEVNULL).strip()
        parent = self.git('rev-parse', 'origin/gpt-dispatch')
        command('read-tree', parent)
        state = {k:v for k,v in {**self.state, **changes}.items() if v is not None}
        sources = {'CENTRAL/CODEX_JOB_STATE.md': '\n'.join(k+': '+v for k,v in state.items())+'\n', **(files or {})}
        for path, text in sources.items():
            blob = command('hash-object', '-w', '--stdin', data=text)
            command('update-index', '--add', '--cacheinfo', '100644,'+blob+','+path)
        tree = command('write-tree'); commit = command('commit-tree', tree, '-p', parent, '-m', message)
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', commit)
        return commit

    def test_stale_observed_head_cannot_hide_later_plan_or_available_grant(self):
        for changes in ({'execution_plan_path': 'TEMPORARY/plan.json'},
                        {'planner_repair_grant_consumed': 'false'}, {'status': 'COMPLETE'}):
            with self.subTest(changes=changes):
                self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.lock)
                self.publish_control(changes)
                self.assertNotEqual(0, self.run_guard().returncode)
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.lock)
        grant = {'task_id': self.task, 'current_input_blob': self.blob,
            'one_time_pre_plan_repair': {'allowed_main_paths': ['tools/execution_planner.py']},
            'consumption': {'count': 0}}
        self.publish_control({}, files={'DATA/Download/'+self.task+'/repair-authorization.json': json.dumps(grant)})
        self.assertNotEqual(0, self.run_guard().returncode)

    def test_compiler_invocation_rejects_foreign_repo_and_unsupported_arguments(self):
        original = copy.deepcopy(self.manifest)
        for tail in (['--repo', str(self.root.parent)], ['--repo'], ['--wat', 'x'],
                     ['--repo', str(self.root), '--repo', str(self.root)],
                     ['--units', 'tools/.runtime/codex/units.json']):
            with self.subTest(tail=tail):
                self.manifest = copy.deepcopy(original)
                self.manifest['preplan_abort']['compiler_failure']['argv'] += tail
                self.save_manifest(); self.assertNotEqual(0, self.run_guard().returncode)

    def test_explicit_original_repo_and_bound_input_snapshot_pass(self):
        failure = self.manifest['preplan_abort']['compiler_failure']
        relative = 'tools/.runtime/codex/inventory.json'; snapshot = json.dumps({'reads': [], 'mutations': []})
        failure['argv'] += ['--repo', str(self.root), '--inventory', relative,
                            '--output', 'tools/.runtime/codex/plan.json']
        failure['compilation_inputs'] = {'inventory': {'path': relative, 'text': snapshot,
            'sha256': hashlib.sha256(snapshot.encode()).hexdigest(),
            'binding': {'task_id': self.task, 'input_blob': self.blob, 'base_commit': self.base,
                'original_lock_commit': self.lock, 'executor_thread_id': self.md['executor_thread_id']}}}
        self.save_manifest(); result = self.run_guard()
        self.assertEqual(0, result.returncode, result.stdout+result.stderr)
        failure['compilation_inputs']['inventory']['binding']['input_blob'] = 'f'*40
        self.save_manifest(); self.assertNotEqual(0, self.run_guard().returncode)

    def test_unbound_compilation_inputs_reject(self):
        self.manifest['preplan_abort']['compiler_failure']['argv'] += ['--inventory', 'tools/.runtime/codex/inventory.json']
        self.save_manifest(); self.assertNotEqual(0, self.run_guard().returncode)

    def test_matching_blocked_ack_replays_integrity_without_authorizing_release(self):
        text = self.git('show', self.lock+':CENTRAL/CODEX_INPUT.md')+'\n'
        changes = {key: None for key in ('executor_status','executor_note','executor_checkpoint',
                                        'running_main_base','running_input_blob')}
        changes['status'] = 'BLOCKED'
        self.publish_control(changes, files={'CENTRAL/CODEX_INPUT.md': text.replace('status: READY\n','status: BLOCKED\n',1)},
                             message='ack dispatch '+self.task+' BLOCKED')
        result = self.run_guard(); self.assertEqual(0,result.returncode,result.stdout+result.stderr)
        self.assertTrue(json.loads(result.stdout)['exact_main_ci_and_ack_required'])

    def test_original_zero_effect_compile_failure_can_close_without_fake_plan(self):
        before = self.git('status', '--porcelain'); result = self.run_guard()
        self.assertEqual(0, result.returncode, result.stdout+result.stderr)
        verdict = json.loads(result.stdout)
        self.assertEqual('PREPLAN_ABORT_INTEGRITY_ONLY', verdict['mode'])
        self.assertEqual('BLOCKED', verdict['task_status'])
        self.assertEqual(before, self.git('status', '--porcelain'))
        from tools import execution_planner, skill_router
        self.assertEqual(verdict, execution_planner.verify_package(self.root, self.manifest))
        self.assertEqual(verdict, skill_router.verify_skill_completion(self.root, self.pointer['current_task'],
            {}, self.manifest, input_blob=self.blob, status='BLOCKED'))

    def test_future_unknown_actions_are_rejected_before_lock_acquisition(self):
        from tools import execution_planner
        from unittest.mock import patch
        md = {**self.md, 'input_blob': self.blob}
        text = self.git('show', self.lock+':CENTRAL/CODEX_INPUT.md')
        with patch.object(execution_planner, 'base_planner_policy', return_value={'active':True}):
            with self.assertRaisesRegex(execution_planner.PlanError, 'unknown authority action'):
                execution_planner.bootstrap(self.root, md, text)

    def test_stale_input_base_foreign_writer_lock_and_complete_reject(self):
        for key, value in [('authorized_input_blob', 'f'*40), ('base_commit', 'f'*40),
                ('executor_thread_id', 'foreign'), ('original_lock_commit', 'f'*40), ('status', 'COMPLETE')]:
            original = copy.deepcopy(self.manifest); self.manifest[key] = value; self.save_manifest()
            with self.subTest(key=key): self.assertNotEqual(0, self.run_guard().returncode)
            self.manifest = original


    def test_canonical_science_mutation_failed_output_and_fake_plan_reject(self):
        self.save('MODEL/frozen.json', {'sealed': False})
        self.assertNotEqual(0, self.run_guard().returncode)
        self.git('checkout', '--', 'MODEL/frozen.json')
        for change in ('failed_exit', 'stdout_hash', 'fake_plan', 'false_domain_pass'):
            original = copy.deepcopy(self.manifest)
            if change == 'failed_exit': self.manifest['preplan_abort']['compiler_failure']['exit_code'] = 0
            elif change == 'stdout_hash': self.manifest['preplan_abort']['compiler_failure']['stdout_sha256'] = '0'*64
            elif change == 'fake_plan': self.manifest['execution_plan'] = {}
            else: self.manifest['skill_completion'] = {'receipts': [{'status': 'PASS'}]}
            self.save_manifest()
            with self.subTest(change=change): self.assertNotEqual(0, self.run_guard().returncode)
            self.manifest = original


    def test_equivalent_absolute_checkout_log_does_not_self_block(self):
        self.manifest['preplan_abort']['compiler_failure']['cwd'] = str(self.root)+'/.'
        self.save_manifest(); result = self.run_guard()
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)

    def test_preplan_package_cannot_claim_reserved_2026_access(self):
        self.manifest['uses_2026_outcomes'] = True; self.save_manifest()
        self.assertNotEqual(0,self.run_guard().returncode)


class DispatchCacheScopeTests(unittest.TestCase):
    def test_ordinary_task_does_not_invent_a_consumed_control_dependency(self):
        from tools import skill_router
        from unittest.mock import patch
        with patch.object(skill_router.subprocess,'run') as call:
            self.assertIsNone(skill_router._prepare_ci_dispatch_cache(ROOT,{'intent_schema':'EXECUTION_INTENT_V1'}))
            call.assert_not_called()

    def test_consumed_repair_and_explicit_preplan_recovery_still_require_exact_lock(self):
        from tools import skill_router
        with self.assertRaises(skill_router.RoutingError):
            skill_router._prepare_ci_dispatch_cache(ROOT,{'planner_transition_bootstrap_repair_grant_consumed':'true'})
        with self.assertRaises(skill_router.RoutingError):
            skill_router._prepare_ci_dispatch_cache(ROOT,{},required=True)


class HistoricalRuntimeContextTests(unittest.TestCase):
    """Synthetic seals test cold recovery; they confer no native authority."""
    def setUp(self):
        from tools import execution_planner as p
        from tests.test_execution_planner import compile_units, unit
        self.p=p;self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        subprocess.run(['git','init','-b','main'],cwd=self.root,capture_output=True,check=True)
        for key,value in [('user.name','Fixture'),('user.email','fixture@example.invalid'),('core.autocrlf','false')]:
            subprocess.run(['git','config',key,value],cwd=self.root,check=True)
        (self.root/'.gitignore').write_text('tools/.runtime/\n',encoding='utf8')
        config=self.root/'CENTRAL/AI_RUNTIME_LEVELS.json';config.parent.mkdir()
        config.write_bytes((ROOT/'CENTRAL/AI_RUNTIME_LEVELS.json').read_bytes())
        (self.root/'CENTRAL/SKILL_ROUTING_POLICY.json').write_bytes((ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json').read_bytes())
        (self.root/'CENTRAL/WORKSPACE_POLICY.md').write_bytes((ROOT/'CENTRAL/WORKSPACE_POLICY.md').read_bytes())
        self.context='tools/.runtime/codex/PLANNER-FIXTURE/reference.md'
        self.owner='RESULTS/PLANNER-FIXTURE.json'
        read=unit('CONTEXT');read['reads']=[self.context]
        terminal=unit('TERMINAL', {'source':{'unit':'CONTEXT','projection':['value']}},self.owner)
        self.plan=compile_units([read,terminal]);binding=self.plan['binding'];text='Exact diagnostic context\n'
        raw=text.encode();snapshot={'text':text,'sha256':hashlib.sha256(raw).hexdigest(),
            'git_blob':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
        self.package={'task_id':binding['task_id'],'status':'COMPLETE','authorized_input_blob':binding['input_blob'],
            'base_commit':binding['base_commit'],'original_lock_commit':'c'*40,
            'terminal_evidence':'RESULTS/PLANNER-FIXTURE.md','scientific_execution_count':0,
            'research_execution_occurred':False,'uses_2026_outcomes':False,
            'historical_runtime_reads':{'schema_version':1,'kind':'SEALED_GOVERNANCE_CONTEXT_ONLY','inputs':{self.context:snapshot}}}
        self.metadata={'task_id':binding['task_id'],'input_blob':binding['input_blob'],'dispatch_base_commit':binding['base_commit'],'dispatch_lock_commit':'c'*40}
        self.native={'source':'NATIVE_TURN_CONTEXT','thread_id':binding['executor_thread_id'],'turn_id':'synthetic-test-turn',
                     'model':'gpt-6.1-sol','reasoning':'xhigh'}
        self.seal()

    def seal(self):
        for name in ('CONTEXT','TERMINAL'):
            self.plan['ledger']['units'][name]={'state':'DONE','native_runtime':copy.deepcopy(self.native),'material_text_identities':{}}
        self.plan['ledger']['units']['TERMINAL']['material_text_identities'][self.owner]=self.p.ExecutionLedger._task_manifest_identity(self.owner,json.dumps(self.package).encode())

    def verify(self):
        return self.p._sealed_runtime_read_inputs(self.root,self.plan,self.metadata,self.package)

    def recover(self):
        paths=set(self.plan['skills'])|{p for c in self.plan['checks'] for p in c['sources']+c.get('inputs',[]) if not any(x in p for x in '*?[') and not p.startswith('@')}
        for relative in paths:
            full=self.root/relative;full.parent.mkdir(parents=True,exist_ok=True);full.write_bytes((ROOT/relative).read_bytes())
        full=self.root/self.owner;full.parent.mkdir(parents=True,exist_ok=True);full.write_text(json.dumps(self.package),encoding='utf8')
        subprocess.run(['git','add','.'],cwd=self.root,check=True)
        subprocess.run(['git','commit','-m','sealed context fixture'],cwd=self.root,capture_output=True,check=True)
        rows=subprocess.check_output(['git','ls-files','-s','-z'],cwd=self.root).split(b'\0');entries={}
        for row in rows:
            if not row:continue
            info,name=row.split(b'\t',1);mode,blob,_=info.decode().split();entries[name.decode()]=(mode,blob)
        return self.p.committed_dependency_paths(self.root,self.plan,self.metadata,entries,self.plan['skills'])

    def test_cold_context_is_available_from_exact_sealed_snapshot_without_live_authority(self):
        self.assertEqual({self.context},self.verify())
        self.assertFalse((self.root/self.context).exists())
        recovered=self.recover();self.assertIn(self.owner,recovered);self.assertNotIn(self.context,recovered)

    def test_original_unsealed_runtime_read_fails_cold_recovery(self):
        del self.package['historical_runtime_reads'];self.seal()
        with self.assertRaisesRegex(self.p.PlanError,'missing exact tracked owner'):
            self.recover()

    def test_tampered_snapshot_foreign_identity_unsealed_or_unfinished_reader_reject(self):
        for change in ('text','foreign_input','missing_seal','unfinished','fake_native','fake_model'):
            package=copy.deepcopy(self.package);plan=copy.deepcopy(self.plan)
            if change=='text':self.package['historical_runtime_reads']['inputs'][self.context]['text']='tampered'
            elif change=='foreign_input':self.package['authorized_input_blob']='f'*40
            elif change=='missing_seal':self.plan['ledger']['units']['TERMINAL']['material_text_identities']={}
            elif change=='unfinished':self.plan['ledger']['units']['CONTEXT']['state']='PENDING'
            elif change=='fake_native':self.plan['ledger']['units']['TERMINAL']['native_runtime']['thread_id']='foreign'
            else:self.plan['ledger']['units']['TERMINAL']['native_runtime']['model']='fake'
            with self.subTest(change=change),self.assertRaises(self.p.PlanError):self.verify()
            self.package=package;self.plan=plan

    def test_snapshot_never_substitutes_for_check_source_validation_or_scientific_input(self):
        for change in ('check','validates','science','foreign_path','physical_drift'):
            package=copy.deepcopy(self.package);plan=copy.deepcopy(self.plan)
            if change=='check':self.plan['checks'][0]['sources'].append(self.context)
            elif change=='validates':self.plan['units'][0]['validates']=[self.context]
            elif change=='science':self.package['scientific_execution_count']=1;self.seal()
            elif change=='foreign_path':self.package['historical_runtime_reads']['inputs']['tools/authority.py']=self.package['historical_runtime_reads']['inputs'].pop(self.context);self.seal()
            else:
                full=self.root/self.context;full.parent.mkdir(parents=True);full.write_text('drift',encoding='utf8')
            with self.subTest(change=change),self.assertRaises(self.p.PlanError):self.verify()
            if change=='physical_drift':full.unlink()
            self.package=package;self.plan=plan


class ReviewedIntegrationTests(unittest.TestCase):
    """Synthetic native journals prove guards; they are not host activation evidence."""
    def setUp(self):
        from tests.test_execution_planner import metadata, intent, unit
        from tools import execution_planner as p
        self.p = p
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); (self.root/'.git').mkdir()
        for relative in ('CENTRAL/SKILL_ROUTING_POLICY.json','CENTRAL/WORKSPACE_POLICY.md','CENTRAL/AI_RUNTIME_LEVELS.json'):
            full = self.root/relative; full.parent.mkdir(parents=True,exist_ok=True)
            full.write_bytes((ROOT/relative).read_bytes())
        self.path = 'tools/execution_planner.py'
        self.target = self.root/self.path; self.target.parent.mkdir(); self.target.write_bytes(b'original\n')
        md = {**metadata(), 'recommended_level':'LEVEL_3', 'execution_checkout':str(self.root)}
        review = unit('REVIEW'); review.update(reads=[self.path], outputs=['approved_patch'])
        integrate = unit('INTEGRATE', {'review':{'unit':'REVIEW','projection':['approved_patch']}}, self.path)
        integrate.update(actions=[], runtime_kind='REVIEWED_INTEGRATION',
            reviewed_integration={'unit':'REVIEW','field':'approved_patch'}, outputs=['integrated_git_blobs'])
        self.rows = [review, integrate]; self.md = md; self.source = intent()
        self.inventory = {'reads':[self.path], 'mutations':[self.path], 'validations':[], 'artifacts':[],
            'routing_facts':{
                'REVIEW':{'mode':'CHILD','lineage':md['task_id'],'domain':'review','shared_state':[],
                    'handles':[{'handle':'native-child','lineage':md['task_id'],'domain':'review',
                                'available':True,'trustworthy':True,'profile':'SOL_XHIGH'}]},
                'INTEGRATE':{'mode':'COORDINATOR','lineage':md['task_id'],'domain':'integration',
                             'handles':[],'shared_state':['canonical-repo']}}}

    def compile(self):
        return self.p.compile_plan(ROOT, self.md, self.source, self.inventory, units=self.rows)

    def prepare(self):
        from unittest.mock import patch
        plan = self.compile(); binding = plan['binding']; data = b'exact L4 approved content\n'
        blob = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        packet = {k:binding[k] for k in ('task_id','input_blob','base_commit','executor_thread_id')}
        packet.update(target_unit_id='INTEGRATE', files={self.path:{'git_blob':blob,'sha256':hashlib.sha256(data).hexdigest()}})
        outputs = {'approved_patch':packet}; journal = self.root/'native-child.jsonl'
        header = {'type':'session_meta','payload':{'id':'native-child','parent_thread_id':binding['executor_thread_id'],
            'source':{'subagent':{'thread_spawn':{'parent_thread_id':binding['executor_thread_id'],
                                                'depth':1,'agent_path':'/root/native_review'}}}}}
        events = [header, {'type':'turn_context','payload':{'turn_id':'child-turn','model':'gpt-6.1-sol','reasoning_effort':'xhigh'}},
            {'type':'response_item','payload':{'type':'message','role':'assistant','channel':'final',
                'content':[{'type':'output_text','text':json.dumps(outputs)}]}}]
        journal.write_text('\n'.join(json.dumps(r) for r in events)+'\n',encoding='utf8')
        def native(thread, root):
            child = thread == 'native-child'
            return {'thread_id':thread,'turn_id':'child-turn' if child else 'root-turn',
                'model':'gpt-6.1-sol','reasoning':'xhigh' if child else 'high','source':'NATIVE_TURN_CONTEXT',
                'journal':str(journal),'writer_ownership_certified':False}
        self.native = native; self.packet = packet; self.data = data; self.outputs = outputs
        ledger = self.p.ExecutionLedger(plan,root=self.root)
        with patch.object(self.p.runtime_levels,'native_runtime',side_effect=native):
            ledger.record_unit('REVIEW',outputs,runtime_profile='SOL_XHIGH',native_thread_id='native-child')
        return ledger

    def test_l3_integrates_exact_l4_native_result_without_semantic_rewrite(self):
        from unittest.mock import patch
        ledger = self.prepare(); self.target.write_bytes(self.data)
        self.assertEqual('SOL_HIGH',ledger.plan['units_by_id']['INTEGRATE']['runtime']['effective_profile'])
        with patch.object(self.p.runtime_levels,'native_runtime',side_effect=self.native):
            ledger.record_unit('INTEGRATE',{'integrated_git_blobs':{self.path:self.packet['files'][self.path]['git_blob']}},
                               runtime_profile='SOL_HIGH')
        self.p.verify_plan(ledger.plan)

    def test_l3_cannot_rewrite_approved_bytes_or_native_child_outputs(self):
        from unittest.mock import patch
        ledger = self.prepare(); self.target.write_bytes(b'L3 semantic rewrite\n')
        with patch.object(self.p.runtime_levels,'native_runtime',side_effect=self.native), self.assertRaises(self.p.PlanError):
            ledger.record_unit('INTEGRATE',{'integrated_git_blobs':{self.path:self.packet['files'][self.path]['git_blob']}},
                               runtime_profile='SOL_HIGH')
        self.target.write_bytes(self.data)
        source = ledger.plan['ledger']['units']['REVIEW']; source['outputs']['approved_patch']['target_unit_id']='FOREIGN'
        with patch.object(self.p.runtime_levels,'native_runtime',side_effect=self.native), self.assertRaises(self.p.PlanError):
            ledger.record_unit('INTEGRATE',{'integrated_git_blobs':{self.path:self.packet['files'][self.path]['git_blob']}},
                               runtime_profile='SOL_HIGH')

    def test_semantic_action_missing_review_scope_or_low_review_floor_reject(self):
        for change in ('semantic_action','missing_scope','low_floor'):
            original = copy.deepcopy(self.rows)
            if change == 'semantic_action': self.rows[1]['actions']=['GOVERNANCE_SEMANTICS']
            elif change == 'missing_scope': self.rows[0]['reads']=[]
            else: self.rows[0].update(task_type='code_workflow', actions=[])
            with self.subTest(change=change), self.assertRaises(self.p.PlanError): self.compile()
            self.rows = original
