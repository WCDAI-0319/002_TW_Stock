"""Adversarial bounded retry and stable capability-level regressions."""
import unittest
import copy,hashlib,json,subprocess,sys,tempfile,os,re
from pathlib import Path
from unittest.mock import patch
from tools import job_controller
from tools.work_unit_router import WorkUnit, route_work_unit, PROFILES, NON_AUTOMATIC
from tools.retry_guard import (RetryError,initialize,reserve,record_result,inspect,
    after_exhaustion,causal_input_changed,user_reopen,validate_transition,encode,decode,retry_disposition)
from tools.runtime_levels import resolve_level,check_runtime,native_runtime
from tools.workflow_policy_projection import generate,verify,ProjectionError

ROOT=Path(__file__).resolve().parents[1]
BINDING={'task_id':'FIXTURE','input_blob':'a'*40,'base':'b'*40,'ingress_blob':'c'*40}


class AtomicFixedReplayRegistrationTests(unittest.TestCase):
    def setUp(self):
        from tools import retry_guard
        self.retry=retry_guard
        self.commands={'R5_HELD_COST':['python','cost'], 'R5_HELD_REMOVAL':['python','removal']}
        self.proofs={u:{'definition':{'goal':'Execute '+u,'scope_paths':[u+'.json'],
            'roots':{'SOURCE_BOUND_RESEARCH_PROTOCOL':{'cause':'Fixed '+u}},
            'paths':{'CANONICAL_SOURCE_BOUND_ENGINE':{'mechanism':'Fixed '+u,'assumption':'Frozen '+u,
                'disposition':'AUTHORIZED_ACTIONABLE','unblock':'Lawful causal repair','argv':argv}}},
            'binding':BINDING,'plan_blob':'d'*40,'plan_sha256':'e'*64,'unit_sha256':u,
            'authorization_blob':'f'*40,'original_lock_commit':'1'*40}
            for u,argv in self.commands.items()}

    def register(self,before=None):
        fn=getattr(self.retry,'register_work_units',None)
        if fn is None:self.fail('atomic checked replay registration is unavailable')
        def proof(repo,ledger,unit,*args):return copy.deepcopy(self.proofs[unit])
        with patch('tools.execution_planner.checked_retry_registration',side_effect=proof):
            return fn(before,'2'*40,'3'*40,self.commands,ROOT)

    def test_absent_journal_binds_both_once_then_enforces_retry_ceiling(self):
        after=self.register()
        self.assertEqual({'R5_HELD_COST','R5_HELD_REMOVAL'},set(self.retry.effective_plan(after)))
        self.assertEqual(1,len(after['events']))
        with self.assertRaises(RetryError):self.register(after)
        u='R5_HELD_COST';ledger=after
        for _ in range(3):ledger=failed(ledger,u,'SOURCE_BOUND_RESEARCH_PROTOCOL','CANONICAL_SOURCE_BOUND_ENGINE')
        self.assertEqual('EXHAUSTED',inspect(ledger,u,'SOURCE_BOUND_RESEARCH_PROTOCOL','CANONICAL_SOURCE_BOUND_ENGINE')['state'])
        self.assertEqual('AVAILABLE',inspect(ledger,'R5_HELD_REMOVAL','SOURCE_BOUND_RESEARCH_PROTOCOL','CANONICAL_SOURCE_BOUND_ENGINE')['state'])

    def test_existing_failed_journal_is_preserved_as_exact_prefix(self):
        before=failed(initialize(BINDING,plan()));after=self.register(before)
        self.assertEqual(before['plan'],after['plan']);self.assertEqual(before['events'],after['events'][:-1])
        self.assertEqual(before['automatic_retries'],after['automatic_retries'])
        self.assertEqual(1,len(inspect(after,'U','R','A')['attempts']))

    def test_second_binding_failure_returns_no_partial_journal(self):
        before=failed(initialize(BINDING,plan()));saved=copy.deepcopy(before)
        fn=getattr(self.retry,'register_work_units',None)
        if fn is None:self.fail('atomic checked replay registration is unavailable')
        def proof(repo,ledger,unit,*args):
            if unit=='R5_HELD_REMOVAL':raise ValueError('foreign second binding')
            return copy.deepcopy(self.proofs[unit])
        with patch('tools.execution_planner.checked_retry_registration',side_effect=proof),self.assertRaises(ValueError):
            fn(before,'2'*40,'3'*40,self.commands,ROOT)
        self.assertEqual(saved,before)


class LineageBatchPublicationTests(unittest.TestCase):
    """V2 consumption uses the existing native exact push against a disposable remote."""
    def setUp(self):
        from tests.test_execution_planner import CheckpointLineageV2Tests
        from tools import retry_guard as rg,execution_planner as ep
        self.rg=rg;self.ep=ep;self.lineage=CheckpointLineageV2Tests();self.lineage.setUp();f=self.lineage.f;self.f=f
        f.git('read-tree',self.lineage.publication);f.state['executor_status']='ACTIVE';f.save_state()
        f.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        self.active=f.git('commit-tree',f.git('write-tree'),'-p',self.lineage.publication,'-m','fixture Continue')
        self.remote_temp=tempfile.TemporaryDirectory();remote=Path(self.remote_temp.name)/'remote.git'
        subprocess.run(['git','init','--bare',str(remote)],check=True,capture_output=True)
        f.git('remote','add','origin',str(remote));f.git('push','origin',self.active+':refs/heads/gpt-dispatch',self.lineage.repair+':refs/heads/main')
        f.save('tools/exact_git_push.ps1',(ROOT/'tools/exact_git_push.ps1').read_text(encoding='utf8'))
        (f.root/'tools/.runtime/codex').mkdir(parents=True,exist_ok=True)
        self.store=rg.RemoteRetryStore(f.root,f.plan['binding']['task_id'],f.plan['binding']['input_blob'],f.plan['binding']['executor_thread_id'],f.base)
        def read():
            self.store.git('fetch','origin','gpt-dispatch');self.store.head=self.store.git('rev-parse','origin/gpt-dispatch')
            state=ep.skill_router._parse_metadata(self.store.git('show',self.store.head+':CENTRAL/CODEX_JOB_STATE.md'))
            self.store.binding=f.journal['binding'];self.store.ingress_text='fixture ingress'
            return rg.decode(state.get('retry_accounting_b64'))
        self.store.read=read
    def tearDown(self):self.lineage.tearDown();self.remote_temp.cleanup()
    def publish(self,status='PASS'):
        f=self.f
        def proof(repo,ledger,unit,*args):
            entry=next(x for x in f.journal['events'][0]['bindings'] if x['unit']==unit)
            return {k:v for k,v in entry.items() if k not in ('unit','argv')}
        def verdict(runs,sha,branch):return {'status':status,'sha':sha,'run_id':123,'reason':'fixture exact CI'}
        with patch.object(self.ep.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}),\
             patch.object(self.ep,'checked_retry_registration',side_effect=proof),\
             patch('tools.remote_governance_verification.remote_repo',return_value='fixture/repo'),\
             patch('tools.remote_governance_verification.fetch_runs',return_value=[]),\
             patch('tools.remote_governance_verification.classify_runs',side_effect=verdict):
            return self.store.register_batch(self.active,f.publication,f.commands,self.lineage.repair,lineage_publication=self.lineage.publication)
    def test_both_capabilities_and_commands_publish_in_one_exact_transaction(self):
        result=self.publish();f=self.f
        head=f.git('rev-parse','origin/gpt-dispatch');state=self.ep.skill_router._parse_metadata(f.git('show',head+':CENTRAL/CODEX_JOB_STATE.md'))
        self.assertEqual(self.active,f.git('rev-parse',head+'^'))
        self.assertEqual({f.path,self.lineage.path,'CENTRAL/CODEX_JOB_STATE.md'},set(f.git('diff','--name-only',self.active,head).splitlines()))
        self.assertEqual('true',state['command_binding_lineage_v2_grant_consumed']);self.assertEqual('false',state['command_binding_lineage_grant_consumed'])
        self.assertEqual({'R5_HELD_COST','R5_HELD_REMOVAL'},set(self.rg.effective_plan(result['journal'])))
    def test_missing_pointer_ci_leaves_both_unconsumed_and_no_journal(self):
        with self.assertRaisesRegex(RetryError,'pointer exact-main CI'):self.publish('WAIT')
        self.assertEqual(self.active,self.f.git('rev-parse','origin/gpt-dispatch'));self.assertIsNone(self.store.read())
    def test_rejected_native_push_preserves_remote_and_retry_budget(self):
        remote=Path(self.f.git('remote','get-url','origin'))
        (remote/'hooks/pre-receive').write_text('#!/bin/sh\ncat >/dev/null\nexit 1\n',encoding='utf8',newline='\n')
        with self.assertRaisesRegex(RetryError,'preserve owned recovery worktree'):self.publish()
        self.assertEqual(self.active,self.f.git('rev-parse','origin/gpt-dispatch'));self.assertIsNone(self.store.read())
    def test_current_v1_consumption_or_rewritten_blob_cannot_survive_batch(self):
        f=self.f;v1=f.state['command_binding_lineage_grant']
        for changed_blob in (False,True):
            f.git('read-tree',self.active)
            state=self.ep.skill_router._parse_metadata(f.git('show',self.active+':CENTRAL/CODEX_JOB_STATE.md'))
            if changed_blob:
                f.save_json(v1,{'task_id':'BATCH-FIXTURE','consumption':{'count':0},'foreign':'rewrite'})
                f.git('add','--',v1);state['command_binding_lineage_grant_blob']=f.git('hash-object','-w',v1)
            else:state['command_binding_lineage_grant_consumed']='true'
            f.state=state;f.save_state();f.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
            parent=f.git('commit-tree',f.git('write-tree'),'-p',self.active,'-m','conflicting V1 fixture')
            f.git('push','origin',parent+':refs/heads/gpt-dispatch');self.active=parent
            with self.assertRaisesRegex(RetryError,'superseded V1'):self.publish()
            self.assertEqual(parent,f.git('rev-parse','origin/gpt-dispatch'));self.assertIsNone(self.store.read())
    def test_unpublished_sibling_v2_leaves_one_use_capabilities_unconsumed(self):
        f=self.f
        self.lineage.publication=f.git('commit-tree',f.git('rev-parse',self.lineage.publication+'^{tree}'),
            '-p',self.lineage.pending,'-m','unpublished sibling V2 fixture')
        with self.assertRaisesRegex(self.ep.PlanError,'not an ancestor'):self.publish()
        self.assertEqual(self.active,f.git('rev-parse','origin/gpt-dispatch'));self.assertIsNone(self.store.read())


def plan(alternate=True):
    paths={'A':{'aliases':['same-path wrapper'],'mechanism':'native causal check','assumption':'same source',
        'disposition':'AUTHORIZED_ACTIONABLE','argv':[sys.executable,'-c','print("fixture")'],'unblock':'new causal input'}}
    if alternate:paths['B']={'mechanism':'independent archive','assumption':'different evidence',
        'disposition':'AUTHORIZED_ACTIONABLE','argv':[sys.executable,'-c','print("alternative")'],'unblock':'archive available'}
    paths['C']={'mechanism':'paid source','assumption':'new access','disposition':'USER_RESERVED','unblock':'explicit access authorization'}
    return {'U':{'aliases':['same work'],'goal':'Verify fixture cause','scope_paths':['fixture.json'],
        'roots':{'R':{'aliases':['renamed-failure'],'cause':'schema version changed','causal_inputs':{'fixture.json':{'sha256':hashlib.sha256(b'{"version":1}').hexdigest(),'selector':['version'],'causal_value':1}}},
                 'S':{'cause':'genuinely different transport failure'}},'paths':paths}}


def failed(ledger,unit='U',root='R',path='A'):
    next_state,receipt=reserve(ledger,unit,root,path)
    return record_result(next_state,receipt,1,{'sha256':'e'*64,'summary':'fixture deterministic failure'})


class FileStore:
    def __init__(self,repo,plan=None):
        self.repo=Path(repo);self.binding=dict(BINDING);self.path=self.repo/'journal.json'
        if not (self.repo/'CENTRAL').exists():
            (self.repo/'CENTRAL').mkdir()
            for name in ('WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json'):(self.repo/'CENTRAL'/name).write_bytes((ROOT/'CENTRAL'/name).read_bytes())
            (self.repo/'fixture.json').write_bytes(b'{"version":1}')
    def read(self):return json.loads(self.path.read_text()) if self.path.exists() else None
    def publish(self,before,after):
        if self.read()!=before:raise RetryError('raced control state')
        validate_transition(before,after,self.repo)
        self.path.write_text(json.dumps(after));return after


class DurableRetryTests(unittest.TestCase):
    def test_changed_cause_cannot_erase_other_path_inflight(self):
        ledger,receipt=reserve(initialize(BINDING,plan()),'U','R','B')
        with self.assertRaisesRegex(RetryError,'INFLIGHT'):causal_input_changed(ledger,'U','R','A','fixture.json','f'*64,2,'external change')
        with self.assertRaisesRegex(RetryError,'INFLIGHT'):user_reopen(ledger,'U','R','A','retry_reopen: U|R|A|grant','c'*40,'grant')
        self.assertEqual('INFLIGHT',inspect(ledger,'U','R','B')['state'])

    def test_initial_baseline_is_verified_and_signs_are_causal(self):
        with tempfile.TemporaryDirectory() as temp:
            store=FileStore(temp);ledger=initialize(BINDING,plan())
            (store.repo/'fixture.json').write_bytes(b'{"version":2}')
            with self.assertRaisesRegex(RetryError,'initial causal baseline'):validate_transition(None,ledger,store.repo)
            newplan=plan();newplan['U']['roots']['R']['causal_inputs']['fixture.json'].update(sha256=hashlib.sha256(b'{"version":-1}').hexdigest(),causal_value=-1)
            (store.repo/'fixture.json').write_bytes(b'{"version":-1}');ledger=initialize(BINDING,newplan)
            self.assertTrue(validate_transition(None,ledger,store.repo))
            for _ in range(3):ledger=failed(ledger)
            (store.repo/'fixture.json').write_bytes(b'{"version":1}')
            changed=causal_input_changed(ledger,'U','R','A','fixture.json',hashlib.sha256(b'{"version":1}').hexdigest(),1,'signed external fact changed')
            self.assertTrue(validate_transition(ledger,changed,store.repo));self.assertEqual('AVAILABLE',inspect(changed,'U','R','A')['state'])
    def test_unit_rename_cannot_register_duplicate_work(self):
        duplicate=plan();duplicate['RENAMED']=copy.deepcopy(duplicate['U']);duplicate['RENAMED']['aliases']=[]
        duplicate['RENAMED']['goal']=' Verify fixture cause!!! '
        with self.assertRaisesRegex(RetryError,'same work'):initialize(BINDING,duplicate)
    def test_scope_spelling_and_multiplicity_cannot_create_budget(self):
        for scope in (['nested/../fixture.json'],[r'nested\..\fixture.json'],
                      ['./FIXTURE.JSON'],['fixture.json','fixture.json']):
            with self.subTest(scope=scope):
                duplicate=plan();duplicate['RENAMED']=copy.deepcopy(duplicate['U'])
                duplicate['RENAMED']['aliases']=[];duplicate['RENAMED']['scope_paths']=scope
                with self.assertRaisesRegex(RetryError,'same work'):initialize(BINDING,duplicate)
    def test_scope_must_stay_repo_relative(self):
        for scope in ('../fixture.json',r'nested\..\..\fixture.json','/fixture.json',
                      r'C:\fixture.json',r'\\host\share\fixture.json','C:fixture.json'):
            with self.subTest(scope=scope):
                invalid=plan();invalid['U']['scope_paths']=[scope]
                with self.assertRaisesRegex(RetryError,'scope'):initialize(BINDING,invalid)
    def test_initial_two_retries_and_no_third(self):
        ledger=initialize(BINDING,plan())
        for number in range(3):
            ledger,receipt=reserve(ledger,'U','R','A');self.assertEqual(number,receipt['attempt'])
            self.assertEqual('INITIAL' if number==0 else 'RETRY_'+str(number),receipt['attempt_name'])
            ledger=record_result(ledger,receipt,1,{'sha256':'e'*64,'summary':'failure evidence'})
        self.assertEqual('EXHAUSTED',inspect(ledger,'U','R','A')['state'])
        with self.assertRaisesRegex(RetryError,'EXHAUSTED'):reserve(ledger,'U','R','A')

    def test_resume_process_and_host_labels_do_not_reset(self):
        with tempfile.TemporaryDirectory() as temp:
            ledger=initialize(BINDING,plan());file=Path(temp)/'state.json'
            for _ in range(3):
                ledger=failed(ledger);file.write_text(json.dumps(ledger))
                # Separate native process reload; no in-process cache/handle.
                raw=subprocess.check_output([sys.executable,'-c','import json,sys;print(json.dumps(json.load(open(sys.argv[1]))))',str(file)])
                ledger=json.loads(raw)
            with self.assertRaises(RetryError):reserve(ledger,'same work','renamed failure','same path wrapper')
            self.assertEqual(3,len(inspect(decode(encode(ledger)),'U','R','A')['attempts']))

    def test_unknown_rename_and_duplicate_mechanism_rejected(self):
        ledger=initialize(BINDING,plan())
        for args in [('new agent','R','A'),('U','new error text','A'),('U','R','wrapper2')]:
            with self.assertRaisesRegex(RetryError,'unknown'):reserve(ledger,*args)
        duplicate=plan();duplicate['U']['paths']['D']=copy.deepcopy(duplicate['U']['paths']['A']);duplicate['U']['paths']['D']['aliases']=[]
        with self.assertRaisesRegex(RetryError,'same mechanism'):initialize(BINDING,duplicate)

    def test_a_b_a_preserves_a_exhaustion(self):
        ledger=initialize(BINDING,plan())
        for _ in range(3):ledger=failed(ledger)
        self.assertEqual('B',after_exhaustion(ledger,'U','R','A')['selected_path'])
        ledger=failed(ledger,path='B')
        with self.assertRaisesRegex(RetryError,'EXHAUSTED'):reserve(ledger,'U','R','A')

    def test_real_new_root_and_path_not_suppressed(self):
        ledger=initialize(BINDING,plan())
        for _ in range(3):ledger=failed(ledger)
        self.assertEqual(0,reserve(ledger,'U','S','A')[1]['attempt'])
        self.assertEqual(0,reserve(ledger,'U','R','B')[1]['attempt'])

    def test_new_causal_fact_requires_exact_bytes_and_selector(self):
        ledger=initialize(BINDING,plan())
        for _ in range(3):ledger=failed(ledger)
        with tempfile.TemporaryDirectory() as temp:
            repo=Path(temp);(repo/'CENTRAL').mkdir()
            for name in ('WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json'):(repo/'CENTRAL'/name).write_bytes((ROOT/'CENTRAL'/name).read_bytes())
            file=repo/'fixture.json';file.write_text('{"version":2}')
            sha=hashlib.sha256(file.read_bytes()).hexdigest()
            changed=causal_input_changed(ledger,'U','R','A','fixture.json',sha,2,'schema version is materially changed')
            self.assertTrue(validate_transition(ledger,changed,repo))
            self.assertEqual(0,reserve(changed,'U','R','A')[1]['attempt'])
            file.write_text('{"version":3}')
            with self.assertRaisesRegex(RetryError,'not independently verified'):validate_transition(ledger,changed,repo)
        with self.assertRaisesRegex(RetryError,'noncausal'):causal_input_changed(ledger,'U','R','A','fixture.json','e'*64,1,'cosmetic bytes only')
        with self.assertRaisesRegex(RetryError,'plan-declared'):causal_input_changed(ledger,'U','R','A','other.json','e'*64,2,'different filename')

    def test_user_reopen_bound_once_not_bool_or_prior_grant(self):
        ledger=initialize(BINDING,plan())
        for _ in range(3):ledger=failed(ledger)
        grant='status: USER_AUTHORIZED_REOPEN\ntask_id: FIXTURE\nretry_reopen: U|R|A|one-exact-command'
        opened=user_reopen(ledger,'U','R','A',grant,'c'*40,'one-exact-command')
        self.assertTrue(validate_transition(ledger,opened,ROOT,grant))
        for _ in range(3):opened=failed(opened)
        with self.assertRaisesRegex(RetryError,'already consumed'):user_reopen(opened,'U','R','A',grant,'c'*40,'one-exact-command')
        with self.assertRaises(RetryError):user_reopen(ledger,'U','R','A','user_authorized: true','c'*40,'one-exact-command')
        with self.assertRaises(RetryError):user_reopen(ledger,'U','R','A',grant,'a'*40,'one-exact-command')

    def test_quoted_or_unbound_reopen_is_not_user_authority(self):
        ledger=initialize(BINDING,plan())
        quoted='status: USER_AUTHORIZED_REOPEN\ntask_id: FIXTURE\n\n# Example only\nretry_reopen: U|R|A|sample'
        with self.assertRaises(RetryError):user_reopen(ledger,'U','R','A',quoted,'c'*40,'sample')
        for markup in ('```text','> quoted example','Example only:'):
            quoted='status: USER_AUTHORIZED_REOPEN\ntask_id: FIXTURE\n'+markup+'\nretry_reopen: U|R|A|sample\n```\n# Body'
            with self.subTest(markup=markup),self.assertRaises(RetryError):user_reopen(ledger,'U','R','A',quoted,'c'*40,'sample')
        for extra in ('status: REFERENCE','task_id: FOREIGN','STATUS: REFERENCE','retry_reopen: U|R|B|foreign'):
            prefix='status: USER_AUTHORIZED_REOPEN\ntask_id: FIXTURE\nretry_reopen: U|R|A|sample\n'+extra
            with self.subTest(extra=extra),self.assertRaisesRegex(RetryError,'duplicate'):user_reopen(ledger,'U','R','A',prefix,'c'*40,'sample')

    def test_unknown_inflight_result_does_not_repeat_or_switch_writer(self):
        ledger,receipt=reserve(initialize(BINDING,plan()),'U','R','A')
        for root,path in [('R','A'),('R','B'),('S','A')]:
            with self.assertRaisesRegex(RetryError,'INFLIGHT'):reserve(ledger,'U',root,path)
        wrong=dict(receipt,reservation_id='0'*32)
        with self.assertRaisesRegex(RetryError,'exact unresolved'):record_result(ledger,wrong,1,{'sha256':'e'*64,'summary':'wrong receipt'})

    def test_journal_erase_or_counter_injection_rejected(self):
        ledger=failed(initialize(BINDING,plan()))
        for changed in [dict(ledger,events=[]),dict(ledger,automatic_retries=99)]:
            with self.assertRaises(RetryError):validate_transition(ledger,changed,ROOT)
        changed,receipt=reserve(ledger,'U','R','A');changed['events'][-1]['attempt']=0
        with self.assertRaisesRegex(RetryError,'does not reproduce'):validate_transition(ledger,changed,ROOT)

    def test_complete_blocker_and_no_unauthorized_alternative(self):
        ledger=initialize(BINDING,plan(False))
        for _ in range(3):ledger=failed(ledger)
        blocker=after_exhaustion(ledger,'U','R','A')
        self.assertEqual('EVIDENCE_BLOCKER',blocker['action']);self.assertEqual(3,len(blocker['attempts']))
        for field in ('normalized_root_cause','exhausted_path','why_repeat_noncausal','alternatives','exact_unblock'):self.assertTrue(blocker[field])
        self.assertEqual('USER_RESERVED',blocker['alternatives'][0]['disposition'])

    def test_existing_entry_publishes_before_exec_and_switches_alternative(self):
        with tempfile.TemporaryDirectory() as temp:
            store=FileStore(temp);calls=[]
            def runner(argv):
                current=store.read();self.assertEqual('RESERVE',current['events'][-1]['kind']);calls.append(argv[-1])
                return (0,'alternative succeeded') if 'alternative' in argv[-1] else (1,'original failed')
            for _ in range(3):result=job_controller.execute_guarded_attempt(store,'U','R','A',plan=plan(),runner=runner)
            self.assertEqual(0,result['exit_code']);self.assertEqual(4,len(calls))
            self.assertEqual('EXHAUSTED',inspect(store.read(),'U','R','A')['state'])
            self.assertEqual('SUCCEEDED',inspect(store.read(),'U','R','B')['state'])
            result=job_controller.execute_guarded_attempt(FileStore(temp),'U','R','A',runner=runner)
            self.assertEqual('EVIDENCE_BLOCKER',result['blocker']['action']);self.assertEqual(4,len(calls))

    def test_rejected_or_unconfirmed_publication_never_executes(self):
        with tempfile.TemporaryDirectory() as temp:
            store=FileStore(temp);ledger=initialize(BINDING,plan());store.path.write_text(json.dumps(ledger));calls=[]
            def reject(*args):raise RetryError('publication rejected/unconfirmed')
            store.publish=reject
            with self.assertRaises(RetryError):job_controller.execute_guarded_attempt(store,'U','R','A',runner=lambda argv:calls.append(argv))
            self.assertFalse(calls)

    def test_shared_router_and_supervisor_cannot_relabel_exhaustion(self):
        ledger=initialize(BINDING,plan(False))
        for _ in range(3):ledger=failed(ledger)
        request={'unit':'same work','root':'renamed failure','path':'same path wrapper'}
        self.assertEqual('EVIDENCE_BLOCKER',retry_disposition(ledger,request)['action'])
        routed=route_work_unit(WorkUnit('U','FIXTURE','Route retry','governance_repair'),continuing_owner_handle='original',retry_request=request,retry_accounting=ledger)
        self.assertEqual('EVIDENCE_BLOCKER',routed['retry_disposition']['action'])


class AppendRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.ledger=failed(initialize(BINDING,plan()))
        self.definition={'goal':'Evaluate a distinct compiled protocol', 'scope_paths':['distinct.json'],
            'roots':{'R':{'cause':'Execute distinct source-bound protocol'}},
            'paths':{'A':{'mechanism':'distinct compiled source','assumption':'exact legal inputs',
                'disposition':'AUTHORIZED_ACTIONABLE','unblock':'lawful scoped causal repair',
                'argv':[sys.executable,'-m','CODE.research.distinct','--repo',str(ROOT)]}}}
        self.proof={'definition':self.definition,'plan_blob':'d'*40}

    def register(self,ledger=None):
        from tools.retry_guard import register_work_unit
        with patch('tools.execution_planner.checked_retry_registration',return_value=self.proof):
            return register_work_unit(ledger or self.ledger,'NEW','e'*40,'f'*40,
                self.definition['paths']['A']['argv'],ROOT)

    def test_append_preserves_original_plan_and_failed_event_prefix(self):
        after=self.register()
        self.assertEqual(self.ledger['plan'],after['plan'])
        self.assertEqual(self.ledger['events'],after['events'][:-1])
        with patch('tools.execution_planner.checked_retry_registration',return_value=self.proof):
            self.assertTrue(validate_transition(self.ledger,after,ROOT))
        proposed,receipt=reserve(after,'NEW','R','A')
        self.assertEqual('INITIAL',receipt['attempt_name'])
        self.assertTrue(validate_transition(after,proposed,ROOT))
        self.assertEqual(1,len(inspect(proposed,'U','R','A')['attempts']))
        self.assertEqual('INFLIGHT',inspect(proposed,'NEW','R','A')['state'])

    def test_old_plan_events_and_ceiling_mutations_fail_closed(self):
        for mutate in (lambda x:x['plan']['U'].update(goal='replacement'),
                       lambda x:x['events'][0].update(attempt=0,argv=['changed']),
                       lambda x:x.update(automatic_retries=999)):
            after=self.register();mutate(after)
            with patch('tools.execution_planner.checked_retry_registration',return_value=self.proof),self.assertRaises(RetryError):
                validate_transition(self.ledger,after,ROOT)

    def test_duplicate_identity_goal_scope_alias_and_command_rejected(self):
        for field,value in [('aliases',['same work']),('goal',' Verify fixture cause!!! '),
                            ('scope_paths',['./FIXTURE.JSON'])]:
            with self.subTest(field=field):
                old=copy.deepcopy(self.definition);self.definition[field]=value
                with self.assertRaises(RetryError):self.register()
                self.definition.clear();self.definition.update(old)
        self.definition['paths']['A']['argv']=plan()['U']['paths']['A']['argv']
        with self.assertRaises(RetryError):self.register()

    def test_registered_definition_cannot_be_replaced_or_renamed(self):
        after=self.register()
        with self.assertRaises(RetryError):self.register(after)
        proposed,receipt=reserve(after,'NEW','R','A')
        proposed['events'][2]['definition']['paths']['A']['argv']=['changed']
        with self.assertRaises(RetryError):validate_transition(after,proposed,ROOT)

    def test_registered_unit_retains_exact_three_attempt_ceiling(self):
        ledger=self.register()
        for _ in range(3):ledger=failed(ledger,'NEW','R','A')
        self.assertEqual('EXHAUSTED',inspect(ledger,'NEW','R','A')['state'])
        with self.assertRaises(RetryError):reserve(ledger,'NEW','R','A')
        self.assertEqual('AVAILABLE',inspect(ledger,'U','R','A')['state'])


class LevelMappingTests(unittest.TestCase):
    def fixture(self,temp):
        root=Path(temp);(root/'CENTRAL').mkdir()
        for name in ('WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json'):(root/'CENTRAL'/name).write_bytes((ROOT/'CENTRAL'/name).read_bytes())
        return root

    def test_five_levels_and_mapping_only_upgrade_preserves_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            root=self.fixture(temp);before=resolve_level('LEVEL_3',root);self.assertEqual(5,len([resolve_level('LEVEL_'+str(i),root) for i in range(1,6)]))
            receipt={'actual_model':before['model'],'actual_reasoning':before['reasoning']};policy=(root/'CENTRAL/WORKSPACE_POLICY.md').read_bytes()
            file=root/'CENTRAL/AI_RUNTIME_LEVELS.json';mapping=json.loads(file.read_text());mapping['levels']['LEVEL_3'].update(model='future-sol',display='Future Sol / High');file.write_text(json.dumps(mapping))
            with self.assertRaises(ProjectionError):verify(root)
            generate(root);self.assertEqual(policy,(root/'CENTRAL/WORKSPACE_POLICY.md').read_bytes())
            routed=route_work_unit(WorkUnit('U','T','Implement','implementation'),continuing_owner_handle='original',root=root)
            self.assertEqual('LEVEL_3',routed['recommended_level']);self.assertEqual('future-sol',routed['recommended_model_class'])
            self.assertEqual('gpt-6.1-sol',receipt['actual_model'])

    def test_miss_model_fresh_correction_has_zero_retry_consumption(self):
        self.assertEqual('MISS_MODEL',check_runtime('LEVEL_4',{'model':'gpt-6.1-sol','reasoning':'high'})['status'])
        corrected=check_runtime('LEVEL_4',{'model':'gpt-6.1-sol','reasoning':'xhigh'})
        self.assertEqual('PASS',corrected['status']);self.assertEqual(0,corrected['retry_budget_consumed'])
        self.assertTrue(resolve_level('LEVEL_6')['sealed'])
        sealed=check_runtime('LEVEL_6',{'model':'gpt-6-astra','reasoning':'xhigh'})
        self.assertEqual('MISS_MODEL',sealed['status']);self.assertIn('SEALED',sealed['reason'])

    def test_native_metadata_matches_current_thread_not_caller_booleans(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);thread='01234567-abcd';journal=root/('rollout-'+thread+'.jsonl')
            journal.write_text(json.dumps({'type':'session_meta','payload':{'id':thread}})+'\n'+json.dumps({'type':'turn_context','payload':{'turn_id':'turn','cwd':str(root),'model':'gpt-6.1-sol','effort':'high'}})+'\n')
            self.assertEqual('high',native_runtime(thread,root,root)['reasoning'])
            self.assertFalse(native_runtime(thread,root,root)['writer_ownership_certified'])
            with self.assertRaises(ValueError):native_runtime('foreign',root,root)
            journal.write_text(journal.read_text()+json.dumps({'type':'turn_context','payload':{'turn_id':'new','cwd':str(root),'model':'gpt-6.1-sol','effort':'xhigh'}})+'\n')
            self.assertEqual('xhigh',native_runtime(thread,root,root)['reasoning'])


class NativeRetryPublicationTests(unittest.TestCase):
    """Real disposable Git remotes exercise existing publisher, not mocked success."""
    def fixture(self):
        from tests.test_execution_recovery_guards import RunningPublicationTests
        helper=RunningPublicationTests();temp,repo,base=helper._repo()
        result,payload=helper.normal(repo)
        self.assertEqual('EXECUTE',payload.get('decision'),result.stdout+result.stderr)
        for name in ('WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json'):
            (repo/'CENTRAL'/name).write_bytes((ROOT/'CENTRAL'/name).read_bytes())
        (repo/'fixture.json').write_bytes(b'{"version":1}')
        head=helper._git(repo,'rev-parse','origin/gpt-dispatch');blob=helper._git(repo,'rev-parse',head+':CENTRAL/CODEX_INPUT.md')
        ingress=helper._git(repo,'rev-parse',head+':DATA/Download/TRANSITION.md')
        binding={'task_id':'TRANSITION-TEST','input_blob':blob,'base':base,'ingress_blob':ingress}
        return temp,repo,base,helper,binding

    def publish(self,repo,helper,binding,ledger,head=None):
        head=head or helper._git(repo,'rev-parse','origin/gpt-dispatch')
        target=repo/'tools/.runtime/codex/fixture-retry.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(ledger))
        result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/set_executor_status.ps1'),
            '-Action','RETRY_ACCOUNTING','-TaskId',binding['task_id'],'-InputBlob',binding['input_blob'],'-RepoPath',str(repo),
            '-ExpectedDispatchHead',head,'-ExpectedThreadId','01a0f154-2339-7241-9c66-3f0c503c2df4','-ExpectedMainBase',binding['base'],'-RetryPayloadPath',str(target)],capture_output=True,text=True)
        return result

    def test_real_git_journal_survives_separate_native_processes(self):
        temp,repo,base,helper,binding=self.fixture()
        with temp:
            ledger=initialize(binding,plan(),2);result=self.publish(repo,helper,binding,ledger)
            self.assertEqual(0,result.returncode,result.stdout+result.stderr)
            for _ in range(3):
                proposed,receipt=reserve(ledger,'U','R','A');result=self.publish(repo,helper,binding,proposed)
                self.assertEqual(0,result.returncode,result.stdout+result.stderr)
                ledger=record_result(proposed,receipt,1,{'sha256':'e'*64,'summary':'real native publication fixture failed action'})
                result=self.publish(repo,helper,binding,ledger);self.assertEqual(0,result.returncode,result.stdout+result.stderr)
            state=helper._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
            raw=next(x.split(': ',1)[1] for x in state.splitlines() if x.startswith('retry_accounting_b64:'))
            self.assertEqual('EXHAUSTED',inspect(decode(raw),'same work','renamed failure','same path wrapper')['state'])
            self.assertIn('executor_status: ACTIVE',state);self.assertEqual(base,helper._git(repo,'rev-parse','HEAD'))
            # The control journal is durable; no source/authority file was pushed.
            changed=helper._git(repo,'diff-tree','--no-commit-id','--name-only','-r','origin/gpt-dispatch')
            self.assertEqual('CENTRAL/CODEX_JOB_STATE.md',changed)
            # Read via the actual production store in a fresh native process.
            # Disposable journal metadata is schema-fixture evidence only.
            profile=repo/'tools/.runtime/codex/native-store-profile';sessions=profile/'.codex/sessions';sessions.mkdir(parents=True)
            thread='01a0f154-2339-7241-9c66-3f0c503c2df4'
            (sessions/('rollout-'+thread+'.jsonl')).write_text(json.dumps({'type':'session_meta','payload':{'id':thread}})+'\n'+json.dumps({'type':'turn_context','payload':{'turn_id':'FIXTURE_ONLY','cwd':str(repo),'model':'gpt-6.1-sol','effort':'xhigh'}})+'\n')
            script='import json,sys;from tools.retry_guard import RemoteRetryStore;print(json.dumps(RemoteRetryStore(*sys.argv[1:]).read()))'
            env={**os.environ,'USERPROFILE':str(profile),'HOME':str(profile),'PYTHONPATH':str(ROOT),'PYTHONDONTWRITEBYTECODE':'1'}
            fresh=json.loads(subprocess.check_output([sys.executable,'-B','-c',script,str(repo),binding['task_id'],binding['input_blob'],thread,base],cwd=repo,env=env,text=True))
            self.assertEqual(ledger,fresh)

    def test_rejected_native_publication_does_not_record_success(self):
        temp,repo,base,helper,binding=self.fixture()
        with temp:
            before=helper._git(repo,'rev-parse','origin/gpt-dispatch');remote=Path(helper._git(repo,'remote','get-url','origin'))
            (remote/'hooks/pre-receive').write_text('#!/bin/sh\ncat >/dev/null\nexit 1\n',encoding='utf8',newline='\n')
            result=self.publish(repo,helper,binding,initialize(binding,plan(),2))
            self.assertNotEqual(0,result.returncode)
            self.assertEqual(before,helper._git(repo,'rev-parse','origin/gpt-dispatch'))
            self.assertNotIn('retry_accounting_b64:',helper._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))

    def test_foreign_changed_transaction_cannot_overwrite(self):
        temp,repo,base,helper,binding=self.fixture()
        with temp:
            before=helper._git(repo,'rev-parse','origin/gpt-dispatch')
            helper._git(repo,'checkout','--detach',before);file=repo/'CENTRAL/CODEX_JOB_STATE.md'
            file.write_text(file.read_text()+'\nforeign_change: preserve\n');helper._git(repo,'add','CENTRAL/CODEX_JOB_STATE.md');helper._git(repo,'commit','-m','foreign transaction');helper._git(repo,'push','origin','HEAD:gpt-dispatch');helper._git(repo,'checkout','main')
            changed=helper._git(repo,'rev-parse','origin/gpt-dispatch')
            result=self.publish(repo,helper,binding,initialize(binding,plan(),2),before)
            self.assertNotEqual(0,result.returncode);self.assertEqual(changed,helper._git(repo,'rev-parse','origin/gpt-dispatch'))


class StableLevelPreflightTests(unittest.TestCase):
    """Real preflight with disposable native-journal schema fixtures only."""
    def fixture(self):
        from tests.test_execution_recovery_guards import RunningPublicationTests
        helper=RunningPublicationTests();temp,repo,base=helper._repo()
        for name in ('WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json'):
            (repo/'CENTRAL'/name).write_bytes((ROOT/'CENTRAL'/name).read_bytes())
        for name in ('governance_contract_audit.py','runtime_levels.py','workflow_policy_projection.py','skill_router.py'):
            target=repo/'tools'/name;target.parent.mkdir(exist_ok=True);target.write_bytes((ROOT/'tools'/name).read_bytes())
        state=json.loads((ROOT/'CENTRAL/ARCHITECTURE_REVIEW_STATE.json').read_text());state.update(last_reviewed_roadmap_phase='JOB4',qualifying_dispatch_count_since_review=0,counted_task_ids_since_review=[],architecture_review_due=False)
        (repo/'CENTRAL/ARCHITECTURE_REVIEW_STATE.json').write_text(json.dumps(state))
        for skill in ('workspace-hygiene','rule_audit','backup'):
            target=repo/'SKILLS'/skill/'SKILL.md';target.parent.mkdir(parents=True);target.write_bytes((ROOT/'SKILLS'/skill/'SKILL.md').read_bytes())
        helper._git(repo,'add','CENTRAL','tools','SKILLS')
        helper._git(repo,'commit','-m','fixture mapping owners');base=helper._git(repo,'rev-parse','HEAD');helper._git(repo,'push','origin','main')
        helper._git(repo,'checkout','gpt-dispatch')
        for name in ('CODEX_INPUT.md','CODEX_JOB_STATE.md'):
            p=repo/'CENTRAL'/name;raw=p.read_text();raw=re.sub(r'dispatch_base_commit: .*','dispatch_base_commit: '+base,raw)
            raw=raw.replace('status: READY','status: READY\ntask_class: governance_repair\nrecommended_level: LEVEL_4\nrecommended_runtime_display: OLD DERIVED DISPLAY\nuse_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md',1);p.write_text(raw)
        blob=helper._git(repo,'hash-object','CENTRAL/CODEX_INPUT.md');p=repo/'CENTRAL/CODEX_JOB_STATE.md';p.write_text(re.sub(r'input_hash_or_blob: .*','input_hash_or_blob: '+blob,p.read_text()))
        helper._git(repo,'add','CENTRAL/CODEX_INPUT.md','CENTRAL/CODEX_JOB_STATE.md');helper._git(repo,'commit','-m','fixture level READY');helper._git(repo,'push','origin','gpt-dispatch');helper._git(repo,'checkout','main')
        profile=repo/'tools/.runtime/codex/native-profile';sessions=profile/'.codex/sessions';sessions.mkdir(parents=True)
        thread='01a0f154-2339-7241-9c66-3f0c503c2df4';journal=sessions/('rollout-'+thread+'.jsonl')
        env={**os.environ,'USERPROFILE':str(profile),'HOME':str(profile),'PYTHONDONTWRITEBYTECODE':'1'}
        return temp,repo,base,helper,journal,thread,env

    def context(self,journal,thread,repo,effort):
        journal.write_text(json.dumps({'type':'session_meta','payload':{'id':thread}})+'\n'+json.dumps({'type':'turn_context','payload':{'turn_id':'FIXTURE_ONLY','cwd':str(repo),'model':'gpt-6.1-sol','effort':effort}})+'\n')

    def run_preflight(self,repo,env):
        result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/do_job_preflight.ps1'),'-RepoPath',str(repo)],cwd=repo,env=env,capture_output=True,text=True)
        rows=[r for r in result.stdout.splitlines() if r.startswith('{')];return result,json.loads(rows[-1]) if rows else {}

    def test_miss_model_clears_fresh_and_old_display_is_diagnostic(self):
        temp,repo,base,helper,journal,thread,env=self.fixture()
        with temp:
            before=helper._git(repo,'rev-parse','origin/gpt-dispatch');self.context(journal,thread,repo,'high')
            result,payload=self.run_preflight(repo,env);self.assertEqual('STOP',payload.get('decision'),result.stdout+result.stderr)
            self.assertEqual('MISS_MODEL',payload['reason']);self.assertEqual(0,payload['retry_budget_consumed'])
            self.assertEqual(before,helper._git(repo,'rev-parse','origin/gpt-dispatch'))
            self.context(journal,thread,repo,'xhigh');result,payload=self.run_preflight(repo,env)
            self.assertEqual('EXECUTE',payload.get('decision'),result.stdout+result.stderr)
            self.assertTrue(payload['stale_dispatch_runtime_display']);self.assertEqual('GPT-6.1 Sol / XHigh',payload['runtime_check']['recommended_runtime_display'])
            state=helper._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md');self.assertNotIn('retry_accounting_b64:',state)

    def test_miss_model_reports_independently_known_dirty_blocker(self):
        temp,repo,base,helper,journal,thread,env=self.fixture()
        with temp:
            self.context(journal,thread,repo,'high');(repo/'unknown-user-file.txt').write_text('must preserve')
            before=helper._git(repo,'rev-parse','origin/gpt-dispatch');result,payload=self.run_preflight(repo,env)
            self.assertEqual('STOP',payload.get('decision'));self.assertIn('MISS_MODEL',payload['blockers']);self.assertTrue(any('dirty' in r for r in payload['blockers']))
            self.assertEqual(before,helper._git(repo,'rev-parse','origin/gpt-dispatch'));self.assertTrue((repo/'unknown-user-file.txt').exists())


class ApprovedRoutingDeltaTests(unittest.TestCase):
    def test_automatic_actual_high_can_execute_advisory_xhigh(self):
        result=route_work_unit(WorkUnit('U','T','Repair guard','governance_repair'),
            continuing_owner_handle='original', adviser=None, available_profiles=['SOL_HIGH'],
            verified_runtime={'source':'HOST_RUNTIME_PROBE','available':True,'model':'gpt-6.1-sol','reasoning':'high'})
        self.assertEqual('LEVEL_4',result['recommended_level'])
        self.assertEqual('LEVEL_3',result['effective_level'])
        self.assertTrue(result['effective_model_and_reasoning']['verified'])

    def test_level5_is_automatic_higher_profiles_are_manual(self):
        self.assertIn('SOL_MAX',PROFILES)
        self.assertNotIn('SOL_MAX',NON_AUTOMATIC)
        self.assertEqual(('ASTRA_XHIGH','ASTRA_MAX','PRO'),NON_AUTOMATIC)

    def test_controller_has_shared_retry_guard(self):
        self.assertTrue(callable(getattr(job_controller,'execute_guarded_attempt',None)),
                        'executor and supervisor need one durable attempt entry')


if __name__=='__main__': unittest.main()
