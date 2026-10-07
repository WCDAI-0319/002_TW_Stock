import json
import copy
import hashlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class TerminalRepairCallerCoverageTests(unittest.TestCase):
    """A proven additive review augments the unchanged original audit and pins."""
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        def git(*args):return subprocess.check_output(['git',*args],cwd=self.root,stderr=subprocess.PIPE).decode().strip()
        self.git=git;git('init','-b','main');git('config','user.name','caller fixture');git('config','user.email','fixture@example.invalid')
        git('config','core.autocrlf','false')
        for p,raw in {'RESULTS/T.md':b'preserved report\n','tools/repair.py':b'original source\n',
            'CENTRAL/SKILL_ROUTING_POLICY.json':(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json').read_bytes()}.items():
            target=self.root/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        git('add','.');git('commit','-m','base');base=git('rev-parse','HEAD')
        (self.root/'tools/repair.py').write_bytes(b'consumed repair source\n');git('add','.');git('commit','-m','source checkpoint')
        self.metadata={'task_id':'T','input_blob':'a'*40,'dispatch_base_commit':base,'intent_schema':'EXECUTION_INTENT_V1'}
        def pin(p):return {'hash_mode':'UTF8_LF','sha256':hashlib.sha256((self.root/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()}
        self.manifest={'schema_version':3,'task_id':'T','status':'BLOCKED','authorized_input_blob':'a'*40,'base_commit':base,
            'terminal_repair_proof':{'schema':'TERMINAL_REPAIR_PROOF_V1'},
            'terminal_path_review':{'source_bindings':{'RESULTS/T.md':pin('RESULTS/T.md')}},
            'terminal_repair_review':{'source_bindings':{'tools/repair.py':pin('tools/repair.py')}}}

    def verify(self):
        from tools import skill_router,jev_checkpoints
        with patch.object(skill_router,'_compiled_task_metadata',return_value=self.metadata) as proof, \
             patch.object(jev_checkpoints,'audit_manifest') as original:
            result=skill_router.verify_terminal_repair_review(self.root,self.manifest,self.metadata)
            proof.assert_called_once();original.assert_called_once_with(self.manifest,root=self.root)
            return result

    def test_original_and_additive_verified_source_union_covers_actual_delta(self):
        self.assertEqual(self.metadata,self.verify())

    def test_legacy_caller_cannot_enter_consumed_terminal_repair_exception(self):
        from tools import skill_router,jev_checkpoints
        self.metadata.pop('intent_schema')
        with patch.object(skill_router,'_compiled_task_metadata') as proof,patch.object(jev_checkpoints,'audit_manifest') as original:
            with self.assertRaisesRegex(ValueError,'exact BLOCKED caller identity'):
                skill_router.verify_terminal_repair_review(self.root,self.manifest,self.metadata)
            proof.assert_not_called();original.assert_not_called()

    def test_raw_thin_completion_binds_its_verified_cli_input_without_overwriting_a_conflict(self):
        from tools import skill_router,workflow_policy_projection
        metadata={k:v for k,v in self.metadata.items() if k!='input_blob'}
        metadata['terminal_status_sync_token']='TOKEN'
        self.manifest.update(terminal_evidence='RESULTS/T.md',terminal_status_sync_token='TOKEN')
        (self.root/'RESULTS/T.json').write_text(json.dumps(self.manifest),encoding='utf-8')
        (self.root/'RESULTS/T.md').write_text('Task: T\nStatus: BLOCKED\nterminal_status_sync_token: TOKEN\njev_checkpoint_manifest: RESULTS/T.json\n',encoding='utf-8')
        (self.root/'CENTRAL/CURRENT_STATUS.md').write_text('terminal_status_sync_token: TOKEN\n',encoding='utf-8')
        args=SimpleNamespace(command='verify-completion',repo=str(self.root),input='unused',manifest='RESULTS/T.json',
            input_blob='a'*40,status='BLOCKED',evidence='RESULTS/T.md')
        def exact_caller(root,manifest,owned):
            self.assertEqual(owned['input_blob'],args.input_blob)
            return owned
        with patch.object(skill_router,'load_policy',return_value={}),patch.object(skill_router,'read_metadata',return_value=metadata),\
             patch.object(workflow_policy_projection,'verify'),patch.object(skill_router,'verify_terminal_repair_review',side_effect=exact_caller) as repair,\
             patch.object(skill_router,'verify_skill_completion',return_value={'status':'PASS'}):
            self.assertEqual(skill_router._completion_command(args),{'status':'PASS'})
            repair.assert_called_once()
            metadata['input_blob']='b'*40;repair.reset_mock()
            with self.assertRaisesRegex(ValueError,'terminal input identity mismatch'):
                skill_router._completion_command(args)
            repair.assert_not_called()

    def test_missing_additive_source_coverage_stops(self):
        self.manifest['terminal_repair_review']['source_bindings']={}
        with self.assertRaisesRegex(ValueError,'omitted'):self.verify()

    def test_original_and_additive_physical_drift_each_stop(self):
        for p in ('RESULTS/T.md','tools/repair.py'):
            raw=(self.root/p).read_bytes();(self.root/p).write_bytes(b'foreign drift\n')
            with self.assertRaisesRegex(ValueError,'source changed'):self.verify()
            (self.root/p).write_bytes(raw)

    def test_forged_consumption_cannot_be_ignored_in_favor_of_old_audit(self):
        from tools import skill_router,jev_checkpoints
        with patch.object(skill_router,'_compiled_task_metadata',side_effect=ValueError('forged proof')), \
             patch.object(jev_checkpoints,'audit_manifest') as original:
            with self.assertRaisesRegex(ValueError,'forged proof'):
                skill_router.verify_terminal_repair_review(self.root,self.manifest,self.metadata)
            original.assert_not_called()

    @unittest.skipUnless(shutil.which('powershell'), 'PowerShell retirement boundary')
    def test_post_ack_control_replacement_cannot_retire_consumed_transport(self):
        source=(ROOT/'tools/finalize_dispatch.ps1').read_text(encoding='utf-8')
        helpers=source[source.index('function Get-DispatchValue'):source.index('function Resolve-PythonExecutable')]
        script=self.root/'retirement-guard.ps1'
        script.write_text(helpers+"\n$data=Get-Content -LiteralPath $args[0] -Raw | ConvertFrom-Json\n"
            "Assert-RepairRetirementIdentity $data.terminal $data.running $data.parent $data.expected_parent 'T' ('a'*40)\n",encoding='utf-8')
        running=['task_id: T','status: RUNNING','executor_thread_id: original-thread','execution_checkout: original-checkout',
            'target_repo: original-repo','dispatch_base_commit: '+('b'*40),'input_hash_or_blob: '+('a'*40)]
        terminal=[row.replace('status: RUNNING','status: BLOCKED') for row in running]
        payload=self.root/'retirement-state.json'
        cases=[('matching',terminal,'c'*40,True),('foreign-task',[r.replace('task_id: T','task_id: FOREIGN') for r in terminal],'c'*40,False),
            ('duplicate-status',terminal+['status: BLOCKED'],'c'*40,False),
            ('replaced-owner',[r.replace('original-thread','replacement-thread') for r in terminal],'c'*40,False),
            ('replaced-input',[r.replace('a'*40,'d'*40) for r in terminal],'c'*40,False),('post-ack-commit',terminal,'e'*40,False),
            ('merged-ack',terminal,('c'*40)+' '+('e'*40),False)]
        for name,rows,parent,accepted in cases:
            with self.subTest(name=name):
                payload.write_text(json.dumps({'terminal':rows,'running':running,'parent':parent,'expected_parent':'c'*40}),encoding='utf-8')
                result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script),str(payload)],capture_output=True,text=True)
                self.assertEqual(result.returncode==0,accepted,result.stdout+result.stderr)
                if not accepted:self.assertIn('repair_retirement_ack_',result.stderr)

    @unittest.skipUnless(shutil.which('powershell'), 'PowerShell retirement boundary')
    def test_retirement_requires_the_exact_ack_sha_returned_by_its_transaction(self):
        source=(ROOT/'tools/finalize_dispatch.ps1').read_text(encoding='utf-8')
        guard=source[source.index('    $ackReceipts ='):source.index('    $ackParents =')]
        script=self.root/'exact-ack-guard.ps1'
        script.write_text("$data=Get-Content -LiteralPath $args[0] -Raw | ConvertFrom-Json\n"
            "$ackOutput=@($data.receipts);$transportHead=$data.head\n"+guard,encoding='utf-8')
        payload=self.root/'exact-ack-state.json';receipt='ACK_DURABLE:'+('c'*40)
        for name,receipts,head,accepted in [('matching',[receipt],'c'*40,True),('same-parent-fork',[receipt],'e'*40,False),
            ('missing',[],'c'*40,False),('duplicate',[receipt,receipt],'c'*40,False),('malformed',['ACK_DURABLE:c'],'c'*40,False)]:
            with self.subTest(name=name):
                payload.write_text(json.dumps({'receipts':receipts,'head':head}),encoding='utf-8')
                result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script),str(payload)],capture_output=True,text=True)
                self.assertEqual(result.returncode==0,accepted,result.stdout+result.stderr)
                if not accepted:self.assertIn('repair_retirement_exact_ack_changed',result.stderr)


class WorkflowSkillIntegrationV2Tests(unittest.TestCase):
    def _skill(self, name: str) -> str:
        return (ROOT / "SKILLS" / name / "SKILL.md").read_text(encoding="utf-8")

    def test_candidate_validation_is_autonomous_but_freeze_requires_user_approval(self):
        text = self._skill("validation")
        self.assertIn("authorized active Job Contract", text)
        self.assertNotIn("user-approved Candidate", text)
        self.assertIn("explicit user approval", text)

    def test_performance_evaluates_fixed_candidate_without_tuning_or_promotion(self):
        text = self._skill("performance")
        self.assertIn("fixed Candidate/package", text)
        self.assertNotIn("frozen Run Two candidate", text)
        self.assertIn("does not tune", text)
        self.assertIn("does not itself Freeze", text)

    def test_optimize_allows_job2_recursive_iteration_without_crossing_job1_boundary(self):
        text = self._skill("optimize")
        self.assertIn("recursively", text)
        self.assertIn("Job1 Select/Entry/Profit/Exit remain frozen", text)

    def test_profit_sum_makes_job2_yearly_reset_primary(self):
        text = self._skill("profit_sum")
        self.assertIn("YEARLY_RESET", text)
        self.assertIn("2017-2025", text)
        self.assertIn("NT$1,000,000", text)

    def test_router_has_no_duplicate_domain_classes_or_auto_planning_methods(self):
        policy = json.loads((ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json").read_text(encoding="utf-8"))
        self.assertFalse({"model_bug", "model_optimization", "candidate_validation", "portfolio_evaluation"} & set(policy["task_classes"]))
        for task_class in ("architecture_decision", "large_feature"):
            self.assertFalse({"global:grill-with-docs", "global:to-spec", "global:to-tickets"} & set(policy["task_classes"][task_class]))
        self.assertFalse(any(path.name in {"model_bug", "model_optimization", "candidate_validation", "portfolio_evaluation"} for path in (ROOT / "SKILLS").iterdir()))

    def test_planner_is_one_post_lock_how_owner_not_a_new_controller(self):
        policy = json.loads((ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf8'))
        contract = policy['workflow_projection']['contract']['execution_planner']
        self.assertEqual('SKILLS/execution-planner/SKILL.md', contract['orchestration_how_owner'])
        self.assertEqual('ROADMAP_JOB', contract['required_scope'])
        self.assertEqual('TERMINAL_PRODUCT_PASS_EXACT_CI_ACK', contract['activation_gate'])
        skill = self._skill('execution-planner')
        self.assertIn('standalone behavior is unchanged', skill)
        self.assertIn('does not schedule a sibling', skill)
        self.assertIn('PLAN_ACCOUNTING', skill)
        self.assertEqual('CENTRAL/WORKSPACE_POLICY.md', policy['skill_responsibility']['when_owner'])

    def test_terminal_and_ci_verify_frozen_plan_without_compiler_entry(self):
        for path in ['tools/finalize_dispatch.ps1', '.github/workflows/governance.yml']:
            text = (ROOT/path).read_text(encoding='utf8')
            self.assertIn('verify-package', text)
            self.assertNotIn('execution_planner.py compile', text)
        preflight = (ROOT/'tools/do_job_preflight.ps1').read_text(encoding='utf8')
        self.assertIn('planner_entry_required', preflight)
        self.assertIn('canonical_mutations_allowed', preflight)

    def test_thin_intent_has_no_hand_authored_mechanical_scope_or_skill_set(self):
        from tools.execution_planner import validate_intent
        from tests.test_execution_planner import metadata, intent
        source = intent()
        self.assertEqual(source, validate_intent(metadata(), source))
        for field in ('scope_paths', 'use_skills', 'required_skills'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_intent({**metadata(), field: 'caller-selected'}, source)

    def test_selected_rule_audit_covers_planner_product_regressions(self):
        # This selected Skill's existing responsibility check owns the new
        # governance product regressions; generic CI does not add a domain suite.
        suite = unittest.defaultTestLoader.loadTestsFromName('tests.test_execution_planner')
        expected = suite.countTestCases()
        self.assertGreaterEqual(expected, 24)
        result = unittest.TestResult(); suite.run(result)
        self.assertEqual(expected, result.testsRun)
        self.assertFalse(result.failures, result.failures)
        self.assertFalse(result.errors, result.errors)
        print('execution_planner_product: ' + str(result.testsRun) + ' PASS')

    def test_verified_terminal_unit_union_keeps_optimize_and_major_predicates(self):
        from tools import execution_planner as ep, skill_router as sr
        from tests.test_execution_planner import ResearchPlannerCompatibilityTests
        fixture=ResearchPlannerCompatibilityTests();plan=fixture.compile_research()
        md,_,_=fixture.research_fixture()
        md=ep.compiled_metadata(md,plan,root=ROOT)
        # A published-package boundary is covered separately with real Git;
        # this fixture isolates the actual Skill declaration/selection behavior.
        with patch.object(sr,'_terminal_unit_plan',return_value=(plan,md),create=True):
            required=sr.completion_project_skills(ROOT,md,ep._policy(ROOT))
            self.assertIn('SKILLS/optimize/SKILL.md',required)
            checks=sr.selected_check_commands(ROOT,md,ep._policy(ROOT))
            keys={c['skill']+':'+c['id'] for c in checks}
            self.assertIn('SKILLS/validation/SKILL.md:model_full_regressions',keys)
            self.assertIn('SKILLS/research/SKILL.md:research_full_regressions',keys)
            for selection in ('SKILLS/research/SKILL.md',md['use_skills']+', SKILLS/performance/SKILL.md',md['use_skills']+', SKILLS/optimize/SKILL.md'):
                with self.subTest(selection=selection),self.assertRaises(sr.RoutingError):
                    sr.selected_check_commands(ROOT,{**md,'use_skills':selection},ep._policy(ROOT))

    def test_caller_compiled_flag_cannot_supply_unpublished_or_foreign_units(self):
        from tools import execution_planner as ep,skill_router as sr
        from tests.test_execution_planner import ResearchPlannerCompatibilityTests
        fixture=ResearchPlannerCompatibilityTests();plan=fixture.compile_research()
        md,_,_=fixture.research_fixture();md=ep.compiled_metadata(md,plan,root=ROOT)
        with self.assertRaises(ValueError):sr.selected_check_commands(ROOT,md,ep._policy(ROOT))


class CompleteSparseRecoveryTests(unittest.TestCase):
    """Real separate Git control/main trees and excluded, immutable DATA effects."""
    def setUp(self):
        from tools import execution_planner as ep, runtime_levels as rt
        from tests.test_execution_planner import metadata, intent, unit
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.git('init','--initial-branch=main');self.git('config','user.email','fixture@example.invalid')
        self.git('config','user.name','sparse fixture');self.git('config','core.autocrlf','false')
        for p in ('CENTRAL/SKILL_ROUTING_POLICY.json','CENTRAL/WORKSPACE_POLICY.md','CENTRAL/AI_RUNTIME_LEVELS.json'):
            self.save(p,(ROOT/p).read_bytes())
        # These are real declared read/check dependencies now recovered before
        # effects. Keep them in the fixture's immutable base, not mocked away.
        from tools.skill_router import load_skill_procedure
        for name in ('execution-planner','workspace-hygiene','rule_audit','research','data','validation'):
            relative='SKILLS/'+name+'/SKILL.md'
            self.save(relative,(ROOT/relative).read_bytes())
            procedure=load_skill_procedure(ROOT,relative)
            for check in procedure['checks']+procedure['major_checks']:
                for p in check.get('sources',[]):self.save(p,(ROOT/p).read_bytes())
        self.save('.gitattributes',b'*.md text eol=lf\n*.json text eol=lf\n*.bin -text\n')
        if getattr(self,'registry_fixture',False):
            import hashlib
            self.references={'DATA/derived/historical/one.csv':b'v\n1\n',
                             'DATA/derived/historical/two.bin':b'\x00\xff\r\n'}
            self.registry_path='CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
            self.registry={'schema_version':1,'questions':[
                dict(question_id='HIST_'+str(i),hash_mode='UTF8_LF' if i==0 else 'RAW_BYTES',
                     evidence_pointers=[p],evidence_hashes={p:hashlib.sha256(raw).hexdigest()})
                for i,(p,raw) in enumerate(self.references.items())]}
            for p,raw in self.references.items():self.save(p,raw)
            self.save('DATA/derived/historical/unregistered.bin',b'unregistered')
            self.save(self.registry_path,json.dumps(self.registry).encode())
        self.git('add','.');self.git('commit','-m','fixture canonical policy');self.base=self.git('rev-parse','HEAD')
        self.md={**metadata(),'dispatch_base_commit':self.base,'execution_checkout':str(self.root),'target_branch':'main'}
        self.source=intent();self.source['authority_envelope']['paths']+=['DATA/REQUESTS/**','DATA/derived/**']
        if getattr(self,'registry_fixture',False):
            self.md.update(task_class='research',recommended_level='LEVEL_4');self.source['hard_boundaries']=['2017-2025 only; 2026 sealed']
            self.source['authority_envelope']['actions']=['MODEL_VALIDATE']
        self.git('checkout','-b','gpt-dispatch')
        text='\n'.join(k+': '+v for k,v in self.md.items() if k!='input_blob')+'\n\n```execution-intent\n'+json.dumps(self.source)+'\n```\n'
        self.save('CENTRAL/CODEX_INPUT.md',text.encode());self.md['input_blob']=self.git('hash-object','-w','CENTRAL/CODEX_INPUT.md')
        self.state={**self.md,'status':'RUNNING','executor_status':'ACTIVE','running_input_blob':self.md['input_blob'],'running_main_base':self.base}
        self.save_state();self.git('add','CENTRAL');self.git('commit','-m','original exact lock');self.lock=self.git('rev-parse','HEAD')
        self.effects={'DATA/REQUESTS/PLANNER-FIXTURE-BOOK.md':b'original request\r\nsecond line\r\n',
                      'DATA/derived/PLANNER-FIXTURE/effects.json':b'{"immutable":true}\n',
                      'DATA/derived/PLANNER-FIXTURE/raw.bin':b'\x00\xff\r\n'}
        rows=[unit('W02_BOOK_REQUEST' if i==0 else 'EFFECT_'+str(i),mutation=p) for i,p in enumerate(self.effects)]
        if getattr(self,'registry_fixture',False):
            for row in rows:row.update(task_type='research',actions=[])
        self.plan=ep.compile_plan(ROOT,self.md,self.source,{'reads':[],'validations':[],'artifacts':[],'mutations':list(self.effects)},
            units=rows,adviser=lambda _:{'result':{'choice':'CANONICAL'},'confidence':.8})
        self.git('checkout','main')
        for p,b in self.effects.items():self.save(p,b)
        profile=self.plan['units'][0]['runtime']['effective_profile']
        model,reasoning=rt.routing_settings(ROOT)['details'][profile]
        native={'source':'NATIVE_TURN_CONTEXT','thread_id':self.md['executor_thread_id'],'turn_id':'fixture-turn',
                'model':model,'reasoning':reasoning}
        with patch.object(rt,'native_runtime',return_value=native):
            ledger=ep.ExecutionLedger(self.plan,root=self.root)
            for row in self.plan['units']:ledger.record_unit(row['unit_id'],{'value':1,'unconsumed':1},runtime_profile=row['runtime']['effective_profile'])
        # Retain a historical raw CRLF receipt: the committed LF serialization
        # must match by the existing identity rule, without rewriting the receipt.
        self.plan['ledger']['units']['W02_BOOK_REQUEST'].pop('material_text_identities',None);ep._seal(self.plan)
        self.md.update(status='COMPLETE',dispatch_input_blob=self.md['input_blob'],dispatch_lock_commit=self.lock)
        self.publish_plan()
        self.manifest_path='RESULTS/PLANNER-FIXTURE.json'
        self.manifest={'task_id':self.md['task_id'],'status':'COMPLETE','base_commit':self.base,
            'authorized_input_blob':self.md['input_blob'],'original_lock_commit':self.lock,
            'current_execution_plan_reference':{k:self.md[k] for k in ('execution_plan_path','execution_plan_blob',
                'execution_plan_version','execution_plan_sha256','execution_plan_dispatch_commit')},
            'plan_acceptance':{a:True for a in self.source['acceptance']},
            'skill_completion':{'receipts':[{'skill':c['skill'],'checks':[{'id':c['id'],'argv':c['argv'],'exit_code':0}]} for c in self.plan['checks']]}}
        self.pointer={'task_id':self.md['task_id'],'status':'COMPLETE','base_commit':self.base,
            'terminal_manifest':self.manifest_path,'terminal_evidence':'RESULTS/PLANNER-FIXTURE.md','current_task':self.md}
        self.save(self.manifest_path,json.dumps(self.manifest).encode());self.save('RESULTS/PLANNER-FIXTURE.md',b'Status: COMPLETE\n')
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json',json.dumps(self.pointer).encode())
        self.git('add','DATA','RESULTS','CENTRAL/ACTIVE_JOB_CONTRACT.json');self.git('commit','-m','exact terminal fixture')
        # Fixture policy reads use the real unchanged definitions; every plan,
        # input, lock, effect, sparse checkout and material verifier remains real.
        derived=ep.verify_derived_plan
        self.addCleanup(patch.stopall)
        patch.object(ep,'verify_derived_plan',side_effect=lambda root,plan,**kwargs:derived(ROOT,plan,**kwargs)).start()
        self.git('sparse-checkout','init','--no-cone');self.git('sparse-checkout','set','/CENTRAL/','/RESULTS/','!/DATA/')
        self.assertTrue(all(not (self.root/p).exists() for p in self.effects))

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,stderr=subprocess.PIPE).decode().strip()

    def save(self,path,raw):
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)

    def save_state(self):self.save('CENTRAL/CODEX_JOB_STATE.md',('\n'.join(k+': '+v for k,v in self.state.items())+'\n').encode())

    def publish_plan(self):
        self.git('checkout','gpt-dispatch')
        p='TEMPORARY/PLANNER-FIXTURE/execution-plan.json';self.save(p,json.dumps(self.plan).encode())
        self.state.update(execution_plan_path=p,execution_plan_blob=self.git('hash-object','-w',p),
            execution_plan_version=str(self.plan['version']),execution_plan_sha256=self.plan['plan_sha256'])
        self.save_state();self.git('add',p,'CENTRAL/CODEX_JOB_STATE.md');self.git('commit','-m','frozen exact plan')
        self.md.update({k:self.state[k] for k in ('execution_plan_path','execution_plan_blob','execution_plan_version','execution_plan_sha256')})
        self.md['execution_plan_dispatch_commit']=self.git('rev-parse','HEAD');self.git('checkout','main')

    def recover(self):
        from tools import skill_router
        return skill_router.prepare_ci_recovery(self.root)

    def test_complete_recovers_every_exact_effect_before_strict_verification(self):
        from tools import execution_planner as ep
        original=copy.deepcopy(self.plan)
        result=self.recover()
        self.assertTrue(set('/'+p for p in self.effects)<=set(result['materialized_paths']))
        self.assertFalse(result['terminal_completion_verified'])
        self.assertEqual(original,self.plan)
        self.assertEqual('PASS',ep.verify_package(self.root,self.manifest,metadata=self.md)['status'])
        for p in self.effects:self.assertTrue((self.root/p).is_file())
        self.assertFalse((self.root/'TEMPORARY/PLANNER-FIXTURE/execution-plan.json').exists())

    def test_uncommitted_index_blob_cannot_be_recovered(self):
        p=next(iter(self.effects));self.save(p,b'altered index\n');self.git('add','--sparse',p)
        with self.assertRaisesRegex(ValueError,'committed|drift|index'):self.recover()

    def test_missing_committed_effect_cannot_be_recovered(self):
        p=next(iter(self.effects));self.git('update-index','--force-remove',p);self.git('commit','-m','missing recorded effect')
        with self.assertRaisesRegex(ValueError,'committed|drift|missing'):self.recover()

    def test_physical_drift_is_not_overwritten_by_recovery(self):
        p=next(iter(self.effects));self.save(p,b'physical drift\n')
        with self.assertRaisesRegex(ValueError,'drift'):self.recover()
        self.assertEqual(b'physical drift\n',(self.root/p).read_bytes())

    def test_foreign_original_identity_fails_before_recovery(self):
        original=copy.deepcopy(self.pointer)
        for field in ('dispatch_lock_commit','input_blob','task_id','dispatch_base_commit','executor_thread_id'):
            self.pointer=copy.deepcopy(original);self.pointer['current_task'][field]=self.base if field=='dispatch_lock_commit' else 'foreign'
            self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json',json.dumps(self.pointer).encode())
            self.git('add','CENTRAL/ACTIVE_JOB_CONTRACT.json');self.git('commit','-m','foreign '+field)
            with self.subTest(field=field),self.assertRaises((ValueError,subprocess.CalledProcessError)):self.recover()
            self.assertTrue(all(not (self.root/p).exists() for p in self.effects))

    def test_changed_committed_text_or_binary_effect_is_rejected_before_recovery(self):
        original_head=self.git('rev-parse','HEAD')
        for p in (next(iter(self.effects)),'DATA/derived/PLANNER-FIXTURE/raw.bin'):
            original=subprocess.check_output(['git','show',original_head+':'+p],cwd=self.root)
            self.save(p,original+b'changed');self.git('add','--sparse',p);self.git('commit','-m','committed material drift')
            with self.subTest(path=p),self.assertRaisesRegex(ValueError,'drift'):self.recover()
            self.save(p,original);self.git('add','--sparse',p);self.git('commit','-m','restore fixture bytes')

    def test_extra_unreceipted_path_does_not_expand_sparse_recovery(self):
        foreign='DATA/derived/foreign/unreceipted.json';self.save(foreign,b'{"foreign":true}')
        with self.assertRaisesRegex(ValueError,'undeclared'):self.recover()
        self.assertTrue(all(not (self.root/p).exists() for p in self.effects))

    def test_duplicate_committed_manifest_owner_is_rejected(self):
        raw=json.dumps(self.manifest)[:-1]+',"task_id":"foreign"}'
        self.save(self.manifest_path,raw.encode());self.git('add',self.manifest_path);self.git('commit','-m','duplicate manifest fixture')
        with self.assertRaisesRegex(ValueError,'duplicate'):self.recover()
        self.assertTrue(all(not (self.root/p).exists() for p in self.effects))


class BlockedSparseDependencyRecoveryTests(unittest.TestCase):
    """Missing future effects never become accepted or mask a live dependency."""
    def setUp(self):
        from tests.test_execution_planner import compile_units, unit
        from tools import execution_planner as ep
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '--initial-branch=main'); self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'blocked sparse fixture'); self.git('config', 'core.autocrlf', 'false')
        self.future = 'RESULTS/PLANNER-FIXTURE/r5-held-robustness-replay.formation.json'
        done = unit('DONE_READ'); done['reads'] = ['RESULTS/hash-owner.json']
        future = unit('FUTURE', mutation=self.future)
        review = unit('FUTURE_REVIEW'); review['reads'] = [self.future]
        self.plan = compile_units([done, future, review])
        self.plan['ledger']['units']['DONE_READ'] = {'state': 'DONE'}; ep._seal(self.plan)
        self.metadata = {'task_id': self.plan['binding']['task_id']}
        self.manifest = {'task_id': self.metadata['task_id'], 'status': 'BLOCKED',
                         'unfinished_plan_units': ['FUTURE', 'FUTURE_REVIEW']}
        self.authorization = {'exact_unfinished_units': [
            {'unit_id': 'FUTURE', 'declared_missing_paths': [self.future]},
            {'unit_id': 'FUTURE_REVIEW', 'declared_missing_paths': []}], 'exact_done_read_recovery': {}}
        for relative in set(self.plan['skills']) | {p for c in self.plan['checks'] for p in c['sources']}:
            self.save(relative, (ROOT/relative).read_bytes())
        self.save('DATA/live.csv', b'live\n')
        self.owner = {'path': 'DATA/live.csv', 'sha256': __import__('hashlib').sha256(b'live\n').hexdigest()}
        self.commit_owner()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.PIPE).decode().strip()

    def save(self, relative, raw):
        path = self.root/relative; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)

    def commit_owner(self):
        self.save('RESULTS/hash-owner.json', json.dumps(self.owner).encode())
        self.git('add', '.'); self.git('commit', '--allow-empty', '-m', 'exact dependency fixture')

    def dependencies(self):
        from tools import execution_planner as ep
        entries = {}
        for row in subprocess.check_output(['git', 'ls-files', '-s', '-z'], cwd=self.root).split(b'\0'):
            if row:
                info, path = row.split(b'\t', 1); mode, blob, _ = info.decode().split()
                entries[path.decode()] = (mode, blob)
        # Authority lineage is exercised separately with real Git grants. This
        # seam isolates dependency origins, not the recovery implementation.
        with patch.object(ep, 'verify_user_pause_blocked', return_value={
                'sparse_recovery_authorization': self.authorization,
                'closure_umbrella_authorization': getattr(self, 'umbrella', None)}):
            return ep.committed_dependency_paths(self.root, self.plan, self.metadata,
                entries, self.plan['skills'], terminal_manifest=self.manifest)

    def test_blocked_omits_only_missing_future_output_and_keeps_done_dependencies(self):
        original = copy.deepcopy(self.plan)
        paths = self.dependencies()
        self.assertNotIn(self.future, paths); self.assertIn('DATA/live.csv', paths)
        self.assertFalse((self.root/self.future).exists()); self.assertEqual(original, self.plan)

    def test_complete_wrong_unfinished_set_and_done_missing_read_fail(self):
        from tools import execution_planner as ep
        original = copy.deepcopy(self.manifest)
        for changes in ({'status': 'COMPLETE'}, {'unfinished_plan_units': ['FUTURE']}):
            self.manifest.update(changes)
            with self.subTest(changes=changes), self.assertRaises(ep.PlanError): self.dependencies()
            self.manifest = copy.deepcopy(original)
        self.plan['units'][0]['reads'].append(self.future); ep._seal(self.plan)
        with self.assertRaises(ep.PlanError): self.dependencies()

    def test_foreign_scientific_owner_cannot_use_future_omission(self):
        from tools import execution_planner as ep
        self.owner = {'path': self.future, 'sha256': 'a'*64}; self.commit_owner()
        with self.assertRaises(ep.PlanError): self.dependencies()

    def test_done_symlink_owner_cannot_use_future_omission(self):
        from tools import execution_planner as ep
        link='DATA/current-owner-link'
        target='../'+self.future
        blob=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=self.root,input=target.encode()).decode().strip()
        self.git('update-index','--add','--cacheinfo','120000,'+blob+','+link)
        self.git('commit','-m','exact current source link')
        self.plan['units'][0]['reads'].append(link);ep._seal(self.plan)
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_named_fresh_check_cannot_use_future_omission(self):
        from tools import execution_planner as ep
        self.plan['checks'][0]['inputs'].append(self.future);ep._seal(self.plan)
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_undeclared_missing_read_and_tracked_future_hash_drift_fail(self):
        from tools import execution_planner as ep
        self.plan['units'][-1]['reads'].append('RESULTS/unapproved.json'); ep._seal(self.plan)
        with self.assertRaises(ep.PlanError): self.dependencies()
        self.plan['units'][-1]['reads'].pop(); ep._seal(self.plan)
        self.save(self.future, b'{}\n'); self.owner = {'path': self.future, 'sha256': 'a'*64}
        self.commit_owner()
        with self.assertRaises(ep.PlanError): self.dependencies()

    def add_historical_reads(self):
        import hashlib
        from tests.test_execution_planner import compile_units, unit
        from tools import execution_planner as ep
        control_paths=['CENTRAL/CODEX_INPUT.md','CENTRAL/CODEX_JOB_STATE.md'];control_pins=[]
        for version in (1,2):
            for path in control_paths:self.save(path,('sealed '+str(version)+'\n').encode())
            self.git('add','CENTRAL');self.git('commit','-m','historical control '+str(version));commit=self.git('rev-parse','HEAD')
            for path in control_paths:
                raw=(self.root/path).read_bytes();control_pins.append({'commit':commit,'path':path,
                    'git_blob':self.git('rev-parse',commit+':'+path),'hash_mode':'UTF8_LF','sha256':hashlib.sha256(raw).hexdigest()})
        self.git('rm','--',*control_paths);self.git('commit','-m','control is not a main owner')
        prefix='tools/.runtime/codex/'+self.metadata['task_id']+'/before/'
        runtime_pins=[{'path':prefix+str(i)+'.bin','hash_mode':'RAW_BYTES','sha256':hashlib.sha256(str(i).encode()).hexdigest()} for i in range(10)]
        live=[]
        for i in range(7):
            path='DATA/counterparts/'+str(i)+'.csv';raw=('live '+str(i)+'\n').encode();self.save(path,raw)
            live.append({'path':path,'hash_mode':'UTF8_LF','sha256':hashlib.sha256(raw).hexdigest()})
        rows=[unit('DONE_READ'),unit('FUTURE',mutation=self.future),unit('FUTURE_REVIEW')]
        rows[0]['reads']=['RESULTS/hash-owner.json'];rows[-1]['reads']=[self.future]
        control=unit('A_CLOSURE_CONTROL_PAIR');control['reads']=control_paths
        runtime=unit('A_R5_MODEL_SLIM_REPAIR_PROOF');runtime['reads']=[r['path'] for r in runtime_pins]
        rows.extend([control,runtime]);self.plan=compile_units(rows)
        self.plan['ledger']['units']['DONE_READ']={'state':'DONE'}
        specs=[('control_plane',control['unit_id'],{'git_source_bindings':control_pins},
                {'allowed_paths':control_paths,'git_source_bindings':control_pins}),
               ('historical_runtime',runtime['unit_id'],{'binding_basis':'Prior sealed proof retained; not reread.',
                    'source_bindings':{r['path']:{k:v for k,v in r.items() if k!='path'} for r in runtime_pins+live}},
                {'binding_basis':'Prior sealed proof retained; not reread.','allowed_historical_runtime_bindings':runtime_pins,
                 'required_live_counterparts':live})]
        for kind,uid,result,extra in specs:
            outputs={'result':result};fp=ep.digest(outputs)
            self.plan['ledger']['units'][uid]={'state':'DONE','outputs':outputs,'output_fingerprint':fp}
            record={'plan_version':1,'output_fingerprint':fp}
            self.plan['ledger']['executions'].append({'unit_id':uid,**record})
            key='plan_execution_record' if kind=='control_plane' else 'plan_execution_records'
            self.authorization['exact_done_read_recovery'][kind]={'unit_id':uid,'ledger_state':'DONE',
                key:record if kind=='control_plane' else [record],**extra}
        ep._seal(self.plan)
        self.manifest['execution_plan']=copy.deepcopy(self.plan)
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()

    def test_exact_historical_control_and_runtime_reads_are_not_materialized(self):
        self.add_historical_reads()
        paths=self.dependencies()
        self.assertNotIn('CENTRAL/CODEX_INPUT.md',paths)
        self.assertFalse(any(p.startswith('tools/.runtime/') for p in paths))
        self.assertTrue(set(r['path'] for r in self.authorization['exact_done_read_recovery']['historical_runtime']['required_live_counterparts'])<=set(paths))

    def add_sealed_control_carrier(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions()
        path='RESULTS/'+self.metadata['task_id']+'/job4-closure.json'
        pins=self.authorization['exact_done_read_recovery']['control_plane']['git_source_bindings']
        self.save(path,json.dumps({'records':[{}, {'independent_reviews':{
            'A_CLOSURE_CONTROL_PAIR':{'git_source_bindings':pins}}}]}).encode())
        self.plan['units'][0]['reads'].append(path);ep._seal(self.plan)
        self.commit_owner();self.manifest['user_pause_blocked']={'pause_main':self.git('rev-parse','HEAD')}
        self.manifest['execution_plan']=copy.deepcopy(self.plan)
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        return path,pins

    def test_preserved_job4_closure_control_carrier_is_historical_only(self):
        path,pins=self.add_sealed_control_carrier()
        paths=self.dependencies()
        self.assertIn(path,paths);self.assertNotIn('CENTRAL/CODEX_INPUT.md',paths)
        self.assertNotIn('CENTRAL/CODEX_JOB_STATE.md',paths)

    def test_control_carrier_drift_and_foreign_owner_fail(self):
        from tools import execution_planner as ep
        path,pins=self.add_sealed_control_carrier();raw=(self.root/path).read_bytes()
        self.save(path,raw+b'\n');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.save(path,raw);self.commit_owner()
        self.owner={'records':[{}, {'independent_reviews':{
            'A_CLOSURE_CONTROL_PAIR':{'git_source_bindings':pins}}}]};self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_historical_fingerprint_or_git_binding_drift_fails(self):
        from tools import execution_planner as ep
        self.add_historical_reads()
        row=self.authorization['exact_done_read_recovery']['control_plane'];old=copy.deepcopy(row)
        row['plan_execution_record']['output_fingerprint']='a'*64
        with self.assertRaises(ep.PlanError):self.dependencies()
        row.update(old);row['git_source_bindings'][0]['git_blob']='a'*40
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_historical_runtime_cannot_satisfy_foreign_current_source(self):
        from tools import execution_planner as ep
        self.add_historical_reads()
        pin=self.authorization['exact_done_read_recovery']['historical_runtime']['allowed_historical_runtime_bindings'][0]
        self.owner=pin;self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.owner={'source_bindings':{pin['path']:{k:v for k,v in pin.items() if k!='path'}}};self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.owner={'source_bindings':{pin['path']:pin['sha256']}};self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_live_counterpart_is_verified_and_historical_set_is_exact(self):
        from tools import execution_planner as ep
        self.add_historical_reads()
        row=self.authorization['exact_done_read_recovery']['historical_runtime']
        pin=row['required_live_counterparts'][0];self.save(pin['path'],b'drift\n');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        row['allowed_historical_runtime_bindings'].pop()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def add_sealed_review_regions(self):
        from tools import execution_planner as ep
        self.add_historical_reads()
        self.plan['units'][0]['reads'].append('RESULTS/'+self.metadata['task_id']+'.json');ep._seal(self.plan)
        self.manifest['execution_plan']=copy.deepcopy(self.plan)
        uid='A_R5_MODEL_SLIM_REPAIR_PROOF';result=copy.deepcopy(self.plan['ledger']['units'][uid]['outputs']['result'])
        native={'task_id':self.metadata['task_id'],'unit_id':uid,'state':'DONE','result':result}
        self.manifest['actual_independent_reviews']={uid:{'actual_native_report':copy.deepcopy(native)}}
        previous=copy.deepcopy(native);previous['result']['prior_observation']='sealed earlier review, not current result'
        self.manifest['actual_independent_review_history']={uid:[{'actual_native_report':previous}]}
        self.umbrella={'exact_historical_review_rule':{'unit_id':uid,'pin_count':10,
            'allowed_regions':['execution_plan ledger output','actual_independent_reviews','actual_independent_review_history']}}
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()

    def test_umbrella_recovers_exact_ten_pins_in_both_sealed_review_regions(self):
        self.add_sealed_review_regions();before=copy.deepcopy(self.manifest)
        paths=self.dependencies()
        self.assertFalse(any(p.startswith('tools/.runtime/') for p in paths))
        self.assertEqual(before,self.manifest)
        self.assertTrue(all((self.root/r['path']).exists() for r in self.authorization['exact_done_read_recovery']['historical_runtime']['required_live_counterparts']))

    def test_review_regions_need_umbrella_and_exact_both_sites(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions();grant=self.umbrella;self.umbrella=None
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.umbrella=grant;self.manifest['actual_independent_review_history'].clear()
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_review_region_pin_hash_and_foreign_native_identity_fail(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions();uid='A_R5_MODEL_SLIM_REPAIR_PROOF'
        report=self.manifest['actual_independent_review_history'][uid][0]['actual_native_report'];original=copy.deepcopy(report)
        pin=next(p for p in report['result']['source_bindings'] if p.startswith('tools/.runtime/'))
        report['result']['source_bindings'][pin]['sha256']='a'*64
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        report.clear();report.update(original);report['task_id']='FOREIGN'
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_review_carriers_cannot_exempt_third_owner_or_fresh_check(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions();uid='A_R5_MODEL_SLIM_REPAIR_PROOF'
        pin=self.authorization['exact_done_read_recovery']['historical_runtime']['allowed_historical_runtime_bindings'][0]
        self.manifest['fresh_current_review']={'source_bindings':{pin['path']:{k:v for k,v in pin.items() if k!='path'}}}
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.manifest.pop('fresh_current_review');self.plan['checks'][0]['inputs'].append(pin['path']);ep._seal(self.plan)
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_umbrella_keeps_complete_and_live_counterpart_strict(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions();self.manifest['status']='COMPLETE'
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.manifest['status']='BLOCKED';pin=self.authorization['exact_done_read_recovery']['historical_runtime']['required_live_counterparts'][0]
        self.save(pin['path'],b'drift');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def component_history_fixture(self):
        from tools import execution_planner as ep
        task=self.metadata['task_id'];uid='A_R4_SOURCE_ARCHITECTURE_REVIEW'
        paths=['CODE/research/job45_portfolio_batch.py','tests/test_job45_portfolio_batch.py',
               'RESULTS/'+task+'/r4-portfolio-batch-definition.json']
        paths+=['RESULTS/'+task+'/unchanged-'+str(i)+'.json' for i in range(4)]
        old={p:{'hash_mode':'UTF8_LF','sha256':'a'*64} for p in paths}
        new={p:{'hash_mode':'UTF8_LF','sha256':('b' if i<3 else 'a')*64} for i,p in enumerate(paths)}
        original={'task_id':task,'unit_id':uid,'state':'DONE','result':{
            'status':'LOCAL_REPAIR','source_bindings':old,'findings':[{'id':'R4_ADAPTER_STRING_REPO_FAILURE'}]}}
        current={'task_id':task,'unit_id':uid,'state':'DONE','result':{
            'status':'PASS','unresolved_findings':0,'source_bindings':new}}
        producer={'state':'DONE','outputs':{'result':{'evidence':[]}},
            'material_effects':{p:pin['sha256'] for p,pin in new.items()},'material_text_identities':new}
        reviewer={'state':'DONE','outputs':{'result':current['result']}}
        for row in (producer,reviewer):row['output_fingerprint']=ep.digest(row['outputs'])
        plan={'binding':{'task_id':task},'units':[{'unit_id':'R4_BUILD_PORTFOLIO_BATCH','mutates':paths},{'unit_id':uid,'mutates':[]}],
              'ledger':{'units':{'R4_BUILD_PORTFOLIO_BATCH':producer,uid:reviewer}}}
        manifest={'r4_source_model_component_verification':{
            'status':'SOURCE_FULL_ARCHITECTURE_COMPONENT_PASS_INDEPENDENT_REVIEW_REMAINS',
            'evidence':[{'path':p,**pin} for p,pin in old.items()]},
            'r4_independent_source_acceptance':{'original_review':original,'actual_native_report':current},
            'r4_adapter_repair':{'status':'FIXED_INDEPENDENTLY_ACCEPTED','finding':'R4_ADAPTER_STRING_REPO_FAILURE'}}
        return plan,manifest

    def test_superseded_component_pins_keep_current_done_bindings(self):
        from tools import execution_planner as ep
        plan,manifest=self.component_history_fixture();before=copy.deepcopy(manifest)
        pins=ep._blocked_superseded_component_pins(plan,manifest)
        self.assertEqual(len(pins),3);self.assertEqual(manifest,before)
        self.assertTrue(all(old['sha256']=='a'*64 and current['sha256']=='b'*64 for old,current,_ in pins.values()))
        plan['ledger']['units']['R4_BUILD_PORTFOLIO_BATCH']['material_effects'][
            'RESULTS/'+self.metadata['task_id']+'/r4-portfolio-batch-definition.json']='c'*64
        self.assertEqual(len(ep._blocked_superseded_component_pins(plan,manifest)),3)

    def test_superseded_component_drift_unaccepted_or_wrong_current_binding_fail(self):
        from tools import execution_planner as ep
        for change in ('old_pin','unfinished','new_pin'):
            plan,manifest=self.component_history_fixture()
            if change=='old_pin':manifest['r4_source_model_component_verification']['evidence'][0]['sha256']='c'*64
            elif change=='unfinished':plan['ledger']['units']['R4_BUILD_PORTFOLIO_BATCH']['state']='PENDING'
            else:manifest['r4_independent_source_acceptance']['actual_native_report']['result']['source_bindings']['CODE/research/job45_portfolio_batch.py']['sha256']='c'*64
            with self.subTest(change=change),self.assertRaises(ep.PlanError):ep._blocked_superseded_component_pins(plan,manifest)

    def test_superseded_observation_does_not_exempt_fresh_or_current_source(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions()
        old={'path':'DATA/live.csv','hash_mode':'UTF8_LF','sha256':'a'*64}
        current={'hash_mode':'UTF8_LF','sha256':__import__('hashlib').sha256(b'live\n').hexdigest()}
        self.manifest['r4_source_model_component_verification']={'evidence':[old]}
        owner='RESULTS/'+self.metadata['task_id']+'.json'
        def save():self.save(owner,json.dumps(self.manifest).encode());self.commit_owner()
        save()
        projection={('r4_source_model_component_verification','evidence',0):(old,current,current['sha256'])}
        with patch.object(ep,'_blocked_superseded_component_pins',return_value=projection):
            self.assertIn('DATA/live.csv',self.dependencies())
            self.manifest['fresh_current_source']=old;save()
            with self.assertRaises(ep.PlanError):self.dependencies()
            self.manifest.pop('fresh_current_source');save()
            projection[('r4_source_model_component_verification','evidence',0)]=(old,current,'c'*64)
            with self.assertRaises(ep.PlanError):self.dependencies()
            projection[('r4_source_model_component_verification','evidence',0)]=(old,current,current['sha256'])
            self.save('DATA/live.csv',b'drift\n');self.commit_owner()
            with self.assertRaises(ep.PlanError):self.dependencies()

    def add_legacy_registry_archive(self):
        from tools import execution_planner as ep
        self.add_sealed_review_regions();task='OLD-TASK';owner='DATA/derived/old/research_execution_manifest.json'
        report='RESULTS/'+task+'.md';old={'path':'DATA/absent-history.csv','sha256':'a'*64}
        archive={'task_id':task,'source_files':{'old':old},'outputs':[copy.deepcopy(self.owner)]}
        raw=json.dumps(archive).encode();text=('task_id: `'+task+'`\nstatus: `COMPLETE`\n').encode()
        self.save(owner,raw);self.save(report,text)
        hashes={owner:__import__('hashlib').sha256(raw).hexdigest(),report:__import__('hashlib').sha256(text).hexdigest()}
        registry={'schema_version':1,'owner':'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json','questions':[{
            'established_by_tasks':[task],'evidence_pointers':[owner,report],'evidence_hashes':hashes,'hash_mode':'UTF8_LF'}]}
        self.save('CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json',json.dumps(registry).encode())
        self.plan['units'][0]['reads'].append(owner);self.commit_owner()
        self.plan['binding']['base_commit']=self.git('rev-parse','HEAD');ep._seal(self.plan)
        self.manifest['execution_plan']=copy.deepcopy(self.plan)
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        return owner,archive,old

    def test_registered_legacy_sources_are_history_and_outputs_stay_checked(self):
        from tools import execution_planner as ep
        owner,archive,old=self.add_legacy_registry_archive()
        paths=self.dependencies();self.assertIn(owner,paths);self.assertNotIn(old['path'],paths)
        self.save('DATA/live.csv',b'drift\n');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_legacy_archive_drift_and_fresh_source_cannot_use_history(self):
        from tools import execution_planner as ep
        owner,archive,old=self.add_legacy_registry_archive()
        self.save(owner,json.dumps(archive).encode()+b'\n');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.save(owner,json.dumps(archive).encode());self.commit_owner()
        self.manifest['fresh_source']=old
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_hash_bound_symbolic_evidence_checks_target_bytes_and_cycles(self):
        from tools import execution_planner as ep
        self.git('config','core.symlinks','false')
        link='DATA/alias.csv';target='live.csv'
        def set_link(path,text):
            blob=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=self.root,input=text.encode()).decode().strip()
            self.git('update-index','--add','--cacheinfo','120000,'+blob+','+path)
            self.git('checkout-index','--force','--',path)
        set_link(link,target);self.git('commit','-m','exact evidence alias')
        self.owner={'path':link,'sha256':__import__('hashlib').sha256(b'live\n').hexdigest()};self.commit_owner()
        self.assertIn('DATA/live.csv',self.dependencies())
        self.save('DATA/live.csv',b'drift\n');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        set_link(link,'cycle.csv');set_link('DATA/cycle.csv','alias.csv');self.git('commit','-m','cyclic evidence aliases')
        with self.assertRaisesRegex(ep.PlanError,'symbolic reference cycle'):self.dependencies()

    def add_foreign_sealed_effect(self,raw_output_pin=False):
        from tools import execution_planner as ep
        from tests.test_execution_planner import compile_units,unit
        self.add_sealed_review_regions();task='OLD-TASK';owner='RESULTS/'+task+'/history.json'
        row=unit('OLD_RECEIPT',mutation=owner);row['output_path']=owner;old=compile_units([row])
        old['binding']['task_id']=task
        value={'task_id':task,'unit_id':row['unit_id'],'input_blob':old['binding']['input_blob'],
               'base_commit':old['binding']['base_commit'],'source_references':[{'path':'DATA/live.csv','sha256':'a'*64}]}
        lf=(json.dumps(value,indent=2)+'\n').encode();raw=lf.replace(b'\n',b'\r\n')
        sha=__import__('hashlib').sha256(raw).hexdigest();lf_sha=__import__('hashlib').sha256(lf).hexdigest()
        outputs={'artifact':{'path':owner,'hash_mode':'UTF8_LF','sha256':sha if raw_output_pin else lf_sha}}
        old['ledger']['units'][row['unit_id']]={'state':'DONE','outputs':outputs,'output_fingerprint':ep.digest(outputs),
            'material_effects':{owner:sha},'material_text_identities':{owner:{'hash_mode':'UTF8_LF','sha256':lf_sha}}};ep._seal(old)
        archive={'task_id':task,'status':'COMPLETE','input_blob':old['binding']['input_blob'],
                 'base_commit':old['binding']['base_commit'],'execution_plan':old}
        self.save(owner,raw);self.save('RESULTS/'+task+'.json',json.dumps(archive).encode())
        self.plan['units'][0]['reads'].append(owner);self.commit_owner();self.plan['binding']['base_commit']=self.git('rev-parse','HEAD');ep._seal(self.plan)
        self.manifest['execution_plan']=copy.deepcopy(self.plan)
        self.save('RESULTS/'+self.metadata['task_id']+'.json',json.dumps(self.manifest).encode());self.commit_owner()
        return owner,raw

    def test_foreign_done_effect_is_history_and_drift_fails(self):
        from tools import execution_planner as ep
        owner,raw=self.add_foreign_sealed_effect();self.assertIn(owner,self.dependencies())
        self.save(owner,raw+b'\n');self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_foreign_old_raw_pin_label_is_retained_as_history(self):
        owner,raw=self.add_foreign_sealed_effect(raw_output_pin=True)
        self.assertIn(owner,self.dependencies())

    def test_exact_preintegration_self_observation_keeps_integrated_hash(self):
        from tools import execution_planner as ep
        from tests.test_execution_planner import compile_units,unit
        owner='RESULTS/'+self.metadata['task_id']+'/job4-closure.json'
        observed={'path':owner,'hash_mode':'UTF8_LF','sha256':'a'*64}
        raw=json.dumps({'post_change_acceptance':{'reviewed_before_integration':observed}}).encode()
        sha=__import__('hashlib').sha256(raw).hexdigest();pin={'path':owner,'hash_mode':'UTF8_LF','sha256':sha}
        read=unit('DONE_READ');read['reads']=[owner]
        self.plan=compile_units([read,unit('G_CLOSURE',mutation=owner)])
        outputs={'result':{'closure_evidence':pin}}
        self.plan['ledger']['units']['G_CLOSURE']={'state':'DONE','outputs':outputs,'output_fingerprint':ep.digest(outputs),
            'material_text_identities':{owner:{'hash_mode':'UTF8_LF','sha256':sha}}};ep._seal(self.plan)
        self.save(owner,raw);self.commit_owner();self.manifest['user_pause_blocked']={'pause_main':self.git('rev-parse','HEAD')}
        with patch.object(ep,'_blocked_sparse_declarations',return_value=({}, {}, [], [], {('sealed',)}, {})):
            self.assertIn(owner,self.dependencies())
            self.save(owner,raw+b'\n');self.commit_owner()
            with self.assertRaises(ep.PlanError):self.dependencies()

    def test_actual_prepare_ci_keeps_done_dependencies_and_missing_formation_unmaterialized(self):
        from tools import execution_planner as ep, skill_router as sr
        self.manifest.update(execution_plan=copy.deepcopy(self.plan),
            user_pause_blocked={'sparse_recovery_repair':{'grant_path':'authority seam'}},
            base_commit=self.git('rev-parse','HEAD'),authorized_input_blob=self.plan['binding']['input_blob'])
        md={**self.metadata,'status':'BLOCKED','dispatch_base_commit':self.manifest['base_commit'],
            'input_blob':self.manifest['authorized_input_blob'],'intent_schema':'EXECUTION_INTENT_V1',
            'use_skills':', '.join(self.plan['skills'])}
        owner='RESULTS/'+md['task_id']+'.json'
        pointer={'task_id':md['task_id'],'status':'BLOCKED','base_commit':md['dispatch_base_commit'],
                 'current_task':md,'terminal_manifest':owner}
        self.save(owner,json.dumps(self.manifest).encode())
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json',json.dumps(pointer).encode())
        self.save('CENTRAL/SKILL_ROUTING_POLICY.json',(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json').read_bytes())
        self.commit_owner();self.git('sparse-checkout','init','--no-cone')
        subprocess.run(['git','sparse-checkout','set','--stdin'],cwd=self.root,
            input='/CENTRAL/\n/SKILLS/\n/tools/\n/tests/\n/RESULTS/\n',text=True,check=True,capture_output=True)
        self.assertFalse((self.root/'DATA/live.csv').exists())
        # Keep the existing authority/effect verification seams separate from
        # this regression's real sparse Git and dependency recovery path.
        with patch.object(sr,'_verify_checkpoint_authority'), \
             patch.object(ep,'committed_registry_reference_paths',return_value=[]), \
             patch.object(ep,'verify_user_pause_blocked',return_value={'sparse_recovery_authorization':self.authorization}), \
             patch.object(ep,'committed_task_effect_paths',return_value=(md,[])), \
             patch.object(sr,'_compiled_task_metadata',return_value=md), \
             patch.object(sr,'completion_project_skills',return_value=self.plan['skills']):
            result=sr.prepare_ci_recovery(self.root)
        self.assertEqual('PASS',result['status']);self.assertIn('/DATA/live.csv',result['materialized_paths'])
        self.assertNotIn('/'+self.future,result['materialized_paths'])
        self.assertTrue((self.root/'DATA/live.csv').exists());self.assertFalse((self.root/self.future).exists())


class TypedHashDependencyRecoveryTests(unittest.TestCase):
    """Recover historical hash objects through real committed Git dependencies."""
    def setUp(self):
        import hashlib
        from tests.test_execution_planner import compile_units, unit
        from tools import execution_planner as ep
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '--initial-branch=main')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'typed hash fixture')
        self.git('config', 'core.autocrlf', 'false')
        row = unit('READ_HASH_OWNER'); row['reads'] = ['RESULTS/hash-owner.json']
        self.plan = compile_units([row])
        self.metadata = {'task_id': self.plan['binding']['task_id']}
        for relative in set(self.plan['skills']) | {p for c in self.plan['checks'] for p in c['sources']}:
            self.save(relative, (ROOT/relative).read_bytes())
        self.files = {'DATA/text.csv': b'v\r\n1\r\n',
                      'DATA/raw.bin': b'\x00\xff\r\n', 'DATA/flat.csv': b'flat\n',
                      'RESULTS/bundle/evidence.csv': b'owner-relative\n'}
        for relative, raw in self.files.items(): self.save(relative, raw)
        self.owner = {'evidence_hash_mode': 'UTF8_LF', 'evidence_hashes': {
            relative: (hashlib.sha256(raw).hexdigest() if relative.endswith('flat.csv') else
                       {'sha256': hashlib.sha256(raw.replace(b'\r\n', b'\n') if relative.endswith('.csv') else raw).hexdigest(),
                        'hash_mode': 'UTF8_LF' if relative.endswith('.csv') else 'RAW_BYTES'})
            for relative, raw in self.files.items() if relative.startswith('DATA/')},
            'files': [{'path':'bundle/evidence.csv', 'hash_mode':'UTF8_LF',
                       'sha256':hashlib.sha256(self.files['RESULTS/bundle/evidence.csv']).hexdigest()}]}
        self.commit_owner()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.PIPE).decode('utf8').strip()

    def save(self, relative, raw):
        path = self.root/relative; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)

    def commit_owner(self):
        self.save('RESULTS/hash-owner.json', json.dumps(self.owner).encode())
        self.git('add', '.'); self.git('commit', '--allow-empty', '-m', 'exact historical hash owner')

    def dependencies(self):
        from tools import execution_planner as ep
        entries = {}
        for row in subprocess.check_output(['git', 'ls-files', '-s', '-z'], cwd=self.root).split(b'\0'):
            if row:
                info, path = row.split(b'\t', 1); mode, blob, _ = info.decode().split()
                entries[path.decode()] = (mode, blob)
        return ep.committed_dependency_paths(self.root, self.plan, self.metadata, entries, self.plan['skills'])

    def test_mixed_typed_text_binary_and_flat_hashes_recover_exact_dependencies(self):
        original = copy.deepcopy(self.plan)
        self.assertTrue(set(self.files) <= set(self.dependencies()))
        self.assertEqual(original, self.plan)

    def test_malformed_typed_hashes_fail_closed(self):
        from tools import execution_planner as ep
        original = copy.deepcopy(self.owner)
        for bad in ({'hash_mode': 'UTF8_LF'}, {'sha256': {}},
                    {'sha256': 'a'*64, 'hash_mode': 'UNKNOWN'},
                    {'sha256': 'a'*64, 'permission': True}):
            self.owner = copy.deepcopy(original)
            self.owner['evidence_hashes']['DATA/text.csv'] = bad
            self.commit_owner()
            with self.subTest(bad=bad), self.assertRaises(ep.PlanError): self.dependencies()

    def test_typed_hash_mismatch_and_physical_drift_remain_rejected(self):
        from tools import execution_planner as ep
        original = copy.deepcopy(self.owner)
        self.owner['evidence_hashes']['DATA/raw.bin']['sha256'] = 'a'*64
        self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError, 'evidence hash mismatch'): self.dependencies()
        self.owner = original; self.commit_owner()
        self.save('DATA/raw.bin', b'physical drift')
        with self.assertRaisesRegex(ep.PlanError, 'physical drift'): self.dependencies()

    def test_owner_relative_ambiguity_missing_canonical_owner_and_escape_reject(self):
        from tools import execution_planner as ep
        self.save('bundle/evidence.csv', b'foreign repo-root owner')
        self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError, 'ambiguous'): self.dependencies()
        self.git('rm', 'bundle/evidence.csv'); self.git('commit', '-m', 'remove fixture ambiguity')
        original = copy.deepcopy(self.owner)
        for canonical in ('DATA', 'TEMPORARY', 'docs'):
            self.owner = copy.deepcopy(original)
            self.save('RESULTS/'+canonical+'/missing.csv', b'cannot substitute canonical repo root')
            self.owner['files'][0]['path'] = canonical+'/missing.csv'
            self.commit_owner()
            with self.subTest(canonical=canonical), self.assertRaisesRegex(ep.PlanError, 'missing exact tracked owner'):
                self.dependencies()
        self.owner = original; self.owner['files'][0]['path'] = '../escape.csv'
        self.commit_owner()
        with self.assertRaises(ep.PlanError): self.dependencies()

    def test_windows_owner_relative_inventory_is_exact_and_never_a_root_alias(self):
        from tools import execution_planner as ep
        original=copy.deepcopy(self.owner)
        self.owner['files'][0]['path']='bundle\\evidence.csv';self.commit_owner()
        self.assertIn('RESULTS/bundle/evidence.csv',self.dependencies())
        for relative in ('DATA\\missing.csv','..\\escape.csv','C:\\escape.csv','\\absolute.csv'):
            self.owner=copy.deepcopy(original);self.owner['files'][0]['path']=relative;self.commit_owner()
            with self.subTest(path=relative),self.assertRaises(ep.PlanError):self.dependencies()
        self.owner=copy.deepcopy(original);self.owner['files'][0]['path']='bundle\\evidence.csv'
        self.save('bundle/evidence.csv',b'ambiguous');self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'ambiguous'):self.dependencies()

    def test_input_globs_distinguish_single_segment_and_recursive_scope(self):
        from tools import skill_router
        self.save('DATA/top.json', b'{"top":true}')
        self.save('DATA/derived/historical.json', b'{"path":"HISTORY/retired.json","sha256":"' + b'a'*64 + b'"}')
        self.commit_owner()
        check={'id':'scope','skill':'SKILLS/rule_audit/SKILL.md','inputs':['DATA/*.json'],
               'sources':[],'argv':['python','check.py']}
        context={'input_blob':'b'*40,'status':'COMPLETE'}
        md={'task_id':self.metadata['task_id'],'dispatch_base_commit':'a'*40}
        scoped=skill_router.check_input_fingerprint(self.root,md,{},check,context)['payload']['inputs']
        self.assertIn('DATA/top.json',scoped)
        self.assertNotIn('DATA/derived/historical.json',scoped)
        recursive=skill_router.check_input_fingerprint(self.root,md,{},
            {**check,'inputs':['DATA/**']},context)['payload']['inputs']
        self.assertIn('DATA/top.json',recursive)
        self.assertIn('DATA/derived/historical.json',recursive)

    def test_pinned_historical_reference_verifies_original_git_object(self):
        import hashlib
        from tools import execution_planner as ep
        relative='HISTORY/backup/old/source.py'; raw=b'preserved source\n'
        self.save(relative,raw); self.commit_owner()
        pin={'path':relative,'git_commit':self.git('rev-parse','HEAD'),
             'git_blob':self.git('rev-parse','HEAD:'+relative),
             'sha256':hashlib.sha256(raw).hexdigest(),'hash_mode':'UTF8_LF'}
        self.git('rm',relative); self.owner['matching_historical_sources']=[pin]; self.commit_owner()
        self.assertNotIn(relative,self.dependencies())
        for key,bad in (('git_commit','a'*40),('git_blob','b'*40),
                        ('sha256','c'*64),('hash_mode','UNKNOWN'),('hash_mode',{}),('git_commit',None)):
            self.owner['matching_historical_sources']=[{**pin,key:bad}]; self.commit_owner()
            with self.subTest(key=key),self.assertRaises(ep.PlanError):self.dependencies()
        self.owner['matching_historical_sources']=[{k:v for k,v in pin.items() if k!='git_blob'}]
        self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        for bad in ([{k:v for k,v in pin.items() if k!='sha256'}],
                    [{k:v for k,v in pin.items() if k!='path'}],[None],pin,'invalid'):
            self.owner['matching_historical_sources']=bad; self.commit_owner()
            with self.subTest(bad=bad),self.assertRaises(ep.PlanError):self.dependencies()
        del self.owner['matching_historical_sources']
        self.owner['current_source']=pin; self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):self.dependencies()
        self.save(relative,b'new current bytes\n'); self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'committed evidence hash mismatch'):self.dependencies()
        self.save(relative,raw); self.commit_owner()
        self.save(relative,b'uncommitted physical drift')
        with self.assertRaisesRegex(ep.PlanError,'physical drift'):self.dependencies()

    def test_foreign_transaction_runtime_observations_are_not_current_dependencies(self):
        from tools import execution_planner as ep
        from tests.test_execution_planner import compile_units,unit
        foreign='OLD_TASK'; owner='RESULTS/'+foreign+'/transaction.json'
        row=unit('READ_HASH_OWNER'); row['reads']=[owner]; self.plan=compile_units([row])
        observation={'path':'tools/.runtime/codex/'+foreign+'/checks.log',
                     'sha256':'a'*64,'hash_mode':'RAW_BYTES',
                     'historical_observation':'Ignored historical stdout; canonical outcome is this transaction.'}
        record={'task_id':foreign,'fresh_receipt_hashes':[observation]}
        def commit(record):
            self.save(owner,json.dumps(record).encode()); self.commit_owner()
        commit(record)
        self.assertIn(owner,self.dependencies())
        for bad in ({**record,'task_id':self.metadata['task_id']},
                    {'task_id':foreign,'evidence':[observation]},
                    {**record,'fresh_receipt_hashes':[{**observation,'path':'DATA/missing.csv'}]},
                    {**record,'fresh_receipt_hashes':[{**observation,'historical_observation':''}]},
                    {**record,'fresh_receipt_hashes':[{**observation,'sha256':None}]},
                    {**record,'fresh_receipt_hashes':[{k:v for k,v in observation.items() if k!='sha256'}]},
                    {**record,'fresh_receipt_hashes':[{k:v for k,v in observation.items() if k!='path'}]},
                    {**record,'fresh_receipt_hashes':[None]},
                    {**record,'fresh_receipt_hashes':observation},
                    {**record,'task_id':self.metadata['task_id'],
                     'nested':{'task_id':foreign,'fresh_receipt_hashes':[observation]},'fresh_receipt_hashes':[]}):
            commit(bad)
            with self.subTest(record=bad),self.assertRaises(ep.PlanError):self.dependencies()

    def test_shallow_checkout_fetches_only_exact_pinned_historical_commit(self):
        import hashlib
        relative='HISTORY/retired/source.py'; raw=b'original source\n'
        self.save(relative,raw); self.commit_owner()
        commit=self.git('rev-parse','HEAD')
        pin={'path':relative,'git_commit':commit,'git_blob':self.git('rev-parse','HEAD:'+relative),
             'sha256':hashlib.sha256(raw).hexdigest(),'hash_mode':'RAW_BYTES'}
        self.git('rm',relative); self.owner['matching_historical_sources']=[pin]; self.commit_owner()
        clone=self.root/'shallow'; original=self.root
        subprocess.run(['git','clone','--depth=1',original.as_uri(),str(clone)],check=True,capture_output=True)
        self.root=clone
        try:
            self.assertEqual('true',self.git('rev-parse','--is-shallow-repository'))
            self.assertNotEqual(0,subprocess.run(['git','cat-file','-e',commit],cwd=clone,capture_output=True).returncode)
            self.assertNotIn(relative,self.dependencies())
            self.assertEqual(pin['git_blob'],self.git('rev-parse',commit+':'+relative))
            self.assertFalse((clone/relative).exists())
        finally:self.root=original

    def test_declared_local_carrier_recovers_inventory_without_claiming_raw_availability(self):
        import hashlib
        from tools import execution_planner as ep
        from tests.test_execution_planner import compile_units,unit
        relative='DATA/derived/local/bundle/carrier.csv.gz'; raw=b'\x00\xfflocal carrier'
        sha=hashlib.sha256(raw).hexdigest(); inventory='DATA/derived/local/runtime_artifact_manifest.csv'
        header='relative_path,sha256,size,status\n'
        exact=f'{relative},{sha},{len(raw)},LOCAL_RUNTIME_CARRIER_PRESERVED_NOT_TRACKED\n'
        self.owner['files'].append({'path':relative,'sha256':sha,'hash_mode':'RAW_BYTES'})
        self.save(inventory,(header+exact).encode()); self.commit_owner()
        self.assertIn(inventory,self.dependencies()); self.assertNotIn(relative,self.dependencies())
        self.owner['files'][-1]['hash_mode']='UTF8_LF'; self.commit_owner()
        with self.assertRaises(ep.PlanError):self.dependencies()
        self.owner['files'][-1]['hash_mode']='RAW_BYTES'; self.commit_owner()
        self.git('rm',inventory); self.git('commit','-m','missing carrier inventory')
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):self.dependencies()
        self.save(inventory,(header+exact).encode()); self.commit_owner()
        nested='DATA/derived/local/bundle/runtime_artifact_manifest.csv'
        self.save(nested,(header+exact).encode()); self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'ambiguous'):self.dependencies()
        self.git('rm',nested); self.git('commit','-m','remove ambiguous fixture inventory')
        (self.root/'.git/info/exclude').write_text('/'+relative+'\n')
        self.save(relative,raw)
        self.assertIn(inventory,self.dependencies())
        self.save(relative,b'changed local bytes')
        with self.assertRaisesRegex(ep.PlanError,'local carrier'):self.dependencies()
        (self.root/relative).unlink()
        for bad in (exact.replace(sha,'a'*64),exact.replace(str(len(raw)), '0'),
                    exact.replace('LOCAL_RUNTIME_CARRIER_PRESERVED_NOT_TRACKED','UNKNOWN'),exact+exact,
                    exact.replace(relative,'DATA/derived/foreign/carrier.csv.gz')):
            self.save(inventory,(header+bad).encode()); self.commit_owner()
            with self.subTest(row=bad),self.assertRaises(ep.PlanError):self.dependencies()
        self.save(inventory,(header+exact).encode()); self.commit_owner()
        self.save(inventory,(header+exact.replace(sha,'b'*64)).encode()); self.git('add',inventory)
        with self.assertRaisesRegex(ep.PlanError,'index'):self.dependencies()
        self.git('reset','HEAD','--',inventory); self.save(inventory,(header+exact).encode())
        row=unit('READ_HASH_OWNER'); row['reads']=['RESULTS/hash-owner.json',relative]
        self.plan=compile_units([row])
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):self.dependencies()

    def test_historical_candidate_and_extracted_source_roles_keep_original_pins(self):
        import hashlib
        from tools import execution_planner as ep
        from tools.model_reference_ownership_audit import MANIFEST,TASK_ID
        from tests.test_execution_planner import compile_units,unit,intent
        relative='CODE/research/original.py'; raw=b'old source\n'
        self.save(relative,raw); self.commit_owner(); commit=self.git('rev-parse','HEAD')
        pin={'path':relative,'git_commit':commit,'git_blob':self.git('rev-parse','HEAD:'+relative),
             'sha256':hashlib.sha256(raw).hexdigest(),'hash_mode':'RAW_BYTES'}
        self.git('rm',relative);self.commit_owner();event_commit=self.git('rev-parse','HEAD')
        snapshot='MODEL/modules/Fixture/V1/MODULE_VERSION.json'
        row=unit('READ_HASH_OWNER'); row['reads']=[snapshot]; row['actions'].append('MODEL_VALIDATE')
        source=intent();source['authority_envelope']['actions'].append('MODEL_VALIDATE')
        self.plan=compile_units([row],source)
        for p in set(self.plan['skills']) | {p for c in self.plan['checks'] for p in c['sources']}:
            self.save(p,(ROOT/p).read_bytes())
        candidate={'research_role':'HISTORICAL_RESEARCH_CANDIDATE',
                   'historical_provenance':{'commit':event_commit,'task_id':'OLD_TASK'},
                   'definition':{'source_implementation':[pin]}}
        def store(value):self.save(snapshot,json.dumps({'candidates':[value]}).encode());self.commit_owner()
        store(candidate);self.assertNotIn(relative,self.dependencies())
        store({**candidate,'definition':{'sources':[pin]}});self.assertNotIn(relative,self.dependencies())
        for bad in ({**candidate,'research_role':'CURRENT_CANDIDATE'},
                    {**candidate,'historical_provenance':{'commit':'invalid','task_id':'OLD_TASK'}},
                    {**candidate,'historical_provenance':{'commit':'c'*40,'task_id':'OLD_TASK'}},
                    {**candidate,'historical_provenance':{'commit':commit,'task_id':''}},
                    {**candidate,'historical_provenance':{'commit':commit,'task_id':'../OLD_TASK'}},
                    {**candidate,'historical_provenance':{'commit':commit,'task_id':self.metadata['task_id']}}):
            store(bad)
            with self.subTest(candidate=bad),self.assertRaises(ep.PlanError):self.dependencies()
        self.save(snapshot,json.dumps({'current_source':candidate}).encode());self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):self.dependencies()
        store({**candidate,'definition':{},'sources':[pin]})
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):self.dependencies()
        store({**candidate,'definition':{'nested':{'definition':{'sources':[pin]}}}})
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):self.dependencies()
        store(candidate)
        fragment={'pointer':'/candidates/0/definition/source_implementation',
                  'classification':'CODE_POINTER','value':[pin]}
        def extraction(fragment):return [{'candidate_entries':[{'removed':[fragment]}]}]
        extracted={'schema_version':1,'task_id':TASK_ID,'snapshots':extraction(fragment)}
        self.save(MANIFEST,json.dumps(extracted).encode());self.commit_owner()
        row['reads'].append(MANIFEST);self.plan=compile_units([row],source)
        self.assertNotIn(relative,self.dependencies())
        for bad in ({**extracted,'schema_version':2},
                    {**extracted,'snapshots':extraction({**fragment,'classification':'UNKNOWN'})},
                    {**extracted,'snapshots':extraction({**fragment,'pointer':'/current/source_implementation'})},
                    {**extracted,'snapshots':[],'current_sources':[fragment]}):
            self.save(MANIFEST,json.dumps(bad).encode());self.commit_owner()
            with self.subTest(manifest=bad),self.assertRaises(ep.PlanError):self.dependencies()

    def test_certified_foreign_unit_sources_preserve_declarations_only(self):
        import hashlib
        from tools import execution_planner as ep
        from tests.test_execution_planner import compile_units,unit
        foreign='OLD-TASK'; owner='RESULTS/'+foreign+'/unit.json'
        source='MODEL/old-source.md'
        row=unit('OLD_UNIT',mutation=owner);row['reads']=[source];row['output_path']=owner
        old=compile_units([row]);old['binding']['task_id']=foreign
        receipt={'task_id':foreign,'input_blob':old['binding']['input_blob'],
                 'base_commit':old['binding']['base_commit'],'unit_id':'OLD_UNIT',
                 'sources':[{'path':source,'sha256':'c'*64}]}
        raw=json.dumps(receipt).encode();self.save(owner,raw)
        old['ledger']['units']['OLD_UNIT']={'state':'DONE',
            'material_effects':{owner:hashlib.sha256(raw).hexdigest()},
            'outputs':{'value':{'path':owner,'sha256':hashlib.sha256(raw).hexdigest()}}}
        ep._seal(old)
        archive={'task_id':foreign,'status':'COMPLETE','input_blob':old['binding']['input_blob'],
                 'base_commit':old['binding']['base_commit'],'execution_plan':old,
                 'historical_observation':{'path':'tools/retired-checker.py','sha256':'c'*64}}
        root_owner='RESULTS/'+foreign+'.json'
        def publish(record,root_record):
            self.save(owner,json.dumps(record).encode());self.save(root_owner,json.dumps(root_record).encode())
            self.git('add','.');self.git('commit','--allow-empty','-m','preserve foreign unit observations')
        def dependencies():
            self.plan['binding']['base_commit']=self.git('rev-parse','HEAD');ep._seal(self.plan)
            return self.dependencies()
        publish(receipt,archive)
        read=unit('READ_HISTORY');read['reads']=[owner];self.plan=compile_units([read])
        self.plan['binding']['base_commit']=self.git('rev-parse','HEAD');ep._seal(self.plan)
        original=copy.deepcopy(self.plan)
        paths=dependencies()
        self.assertIn(owner,paths);self.assertIn(root_owner,paths)
        self.assertNotIn(source,paths);self.assertEqual(original,self.plan)
        read['reads']=[root_owner];self.plan=compile_units([read])
        self.assertIn(owner,dependencies())  # Root first establishes its role on demand.
        read['reads']=[owner];self.plan=compile_units([read])
        self.git('config','core.autocrlf','true')
        self.assertIn(owner,dependencies())  # LF original raw receipt survives CRLF checkout.
        for key,bad in [('task_id',self.metadata['task_id']),('input_blob','d'*40),
                        ('base_commit','e'*40),('unit_id','OTHER')]:
            changed=copy.deepcopy(receipt);changed[key]=bad;publish(changed,archive)
            with self.subTest(key=key),self.assertRaises(ep.PlanError):dependencies()
        for edit in ('hash','state','reads','plan','duplicate','wrong-slot','output-path','text-identity'):
            changed=copy.deepcopy(receipt);root_record=copy.deepcopy(archive)
            if edit=='hash':root_record['execution_plan']['ledger']['units']['OLD_UNIT']['material_effects'][owner]='f'*64
            elif edit=='state':root_record['execution_plan']['ledger']['units']['OLD_UNIT']['state']='RUNNING'
            elif edit=='reads':root_record['execution_plan']['units'][0]['reads']=[];root_record['execution_plan']['units_by_id']['OLD_UNIT']['reads']=[]
            elif edit=='plan':root_record['execution_plan']['plan_sha256']='f'*64
            elif edit=='duplicate':changed['sources'].append(copy.deepcopy(changed['sources'][0]))
            elif edit=='output-path':root_record['execution_plan']['units'][0]['output_path']='RESULTS/other.json';root_record['execution_plan']['units_by_id']['OLD_UNIT']['output_path']='RESULTS/other.json'
            elif edit=='text-identity':root_record['execution_plan']['ledger']['units']['OLD_UNIT']['material_text_identities']={owner:{}}
            else:changed['nested']={'sources':changed.pop('sources')}
            if edit!='plan':ep._seal(root_record['execution_plan'])
            publish(changed,root_record)
            with self.subTest(edit=edit),self.assertRaises(ep.PlanError):dependencies()
        publish(receipt,archive)
        read['reads'].append(source);self.plan=compile_units([read])
        with self.assertRaisesRegex(ep.PlanError,'missing exact tracked owner'):dependencies()

    def test_exact_historical_checker_review_preserves_observations_only(self):
        import hashlib
        from tools import execution_planner as ep
        from tests.test_execution_planner import compile_units,unit,intent
        directory='DATA/derived/gov_model_lifecycle_reconcile_20260930/'
        owner=directory+'independent_review.json';terminal=directory+'terminal_manifest.json'
        task='GOV-MODEL-LIFECYCLE-RECONCILE-JOB3-JOB4-JOB45-20260930'
        review={'task_id':task,'status':'ACCEPTED_METADATA_RECONCILIATION',
                'guard_source_pins':[{'path':'tools/old-checker.py','sha256':'c'*64,'hash_mode':'UTF8_LF'}]}
        row=unit('READ_REVIEW');row['reads']=[owner];row['actions'].append('MODEL_VALIDATE')
        source=intent();source['authority_envelope']['actions'].append('MODEL_VALIDATE')
        self.plan=compile_units([row],source)
        for p in set(self.plan['skills']) | {p for c in self.plan['checks'] for p in c['sources']}:
            self.save(p,(ROOT/p).read_bytes())
        def publish(value,edit=None):
            raw=json.dumps(value).encode();self.save(owner,raw);sha=hashlib.sha256(raw).hexdigest()
            archive={'schema_version':1,'task_id':task,'status':'COMPLETE',
                'verification':{'independent_review':{'path':owner,'sha256':sha,'hash_mode':'UTF8_LF'}},
                'semantic_review':{'review_record_path':owner,'review_record_sha256':sha,'hash_mode':'UTF8_LF'}}
            if edit:edit(archive)
            self.save(terminal,json.dumps(archive).encode());self.commit_owner()
            self.plan['binding']['base_commit']=self.git('rev-parse','HEAD');ep._seal(self.plan)
        publish(review);paths=self.dependencies()
        self.assertIn(owner,paths);self.assertIn(terminal,paths);self.assertNotIn('tools/old-checker.py',paths)
        for key,bad in [('task_id',self.metadata['task_id']),('status','CURRENT_REVIEW')]:
            changed=copy.deepcopy(review);changed[key]=bad;publish(changed)
            with self.subTest(key=key),self.assertRaises(ep.PlanError):self.dependencies()
        for bad in ({'path':'tools/old-checker.py','sha256':'bad','hash_mode':'UTF8_LF'},
                    {'path':'tools/old-checker.py','sha256':'c'*64,'hash_mode':{}},
                    {'path':'DATA/old.csv','sha256':'c'*64,'hash_mode':'UTF8_LF'},
                    {'path':'tools/old-checker.py','sha256':'c'*64,'hash_mode':'UTF8_LF','git_commit':'a'*40}):
            changed=copy.deepcopy(review);changed['guard_source_pins']=[bad];publish(changed)
            with self.subTest(pin=bad),self.assertRaises(ep.PlanError):self.dependencies()
        changed=copy.deepcopy(review);changed['guard_source_pins']*=2;publish(changed)
        with self.assertRaisesRegex(ep.PlanError,'duplicate'):self.dependencies()
        for edit in (lambda a:a.update(schema_version=2),lambda a:a.update(status='RUNNING'),
                     lambda a:a['semantic_review'].update(review_record_sha256='f'*64)):
            publish(review,edit)
            with self.assertRaises(ep.PlanError):self.dependencies()
        changed=copy.deepcopy(review);changed['nested']={'guard_source_pins':changed.pop('guard_source_pins')};publish(changed)
        with self.assertRaises(ep.PlanError):self.dependencies()
        publish(review);base=self.plan['binding']['base_commit']
        self.save(owner,json.dumps({**review,'note':'changed after base'}).encode());self.commit_owner()
        self.assertEqual(base,self.plan['binding']['base_commit'])
        with self.assertRaises(ep.PlanError):self.dependencies()

    def test_raw_text_hash_can_bind_exact_git_checkout_representation(self):
        import hashlib,sys
        from tools import execution_planner as ep
        relative='DATA/checkout.csv'; raw=b'v\r\n1\r\n'
        self.git('config','core.autocrlf','true')
        self.save(relative,raw)
        self.owner['files'].append({'path':relative,'hash_mode':'RAW_BYTES',
                                   'sha256':hashlib.sha256(raw).hexdigest()})
        self.commit_owner()
        committed=subprocess.check_output(['git','cat-file','blob','HEAD:'+relative],cwd=self.root)
        self.assertNotEqual(raw,committed)
        self.assertIn(relative,self.dependencies())
        self.git('config','core.autocrlf','false')
        self.assertIn(relative,self.dependencies())  # LF host proves the original Git CRLF representation.
        self.assertEqual('false',self.git('config','core.autocrlf'))
        self.git('config','core.eol','crlf')
        self.assertIn(relative,self.dependencies())
        self.assertEqual('crlf',self.git('config','core.eol'))
        self.git('config','core.autocrlf','true')
        original=copy.deepcopy(self.owner)
        self.owner['files'][-1]['sha256']=hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest();self.commit_owner()
        self.assertIn(relative,self.dependencies())  # CRLF host also retains the LF original receipt.
        self.owner['files'][-1]['sha256']=hashlib.sha256(b'v\r\n1\n').hexdigest();self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'evidence hash mismatch'):self.dependencies()
        self.owner=copy.deepcopy(original);self.commit_owner()
        nul='DATA/with-null-byte.csv';self.save(nul,b'v\x00\r\n1\r\n')
        self.owner['files'].append({'path':nul,'hash_mode':'RAW_BYTES','sha256':hashlib.sha256(b'v\x00\n1\n').hexdigest()})
        self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'evidence hash mismatch'):self.dependencies()
        self.owner=copy.deepcopy(original);self.git('rm',nul);self.commit_owner()
        for attributes in (b'*.csv -text\n',b'*.csv text eol=lf\n'):
            self.save('.gitattributes',attributes);self.commit_owner()
            # -text may store the exact CRLF blob; force the LF source object to
            # exercise the declared attributes rather than a direct raw match.
            self.save(relative,raw.replace(b'\r\n',b'\n'));self.commit_owner()
            with self.subTest(attributes=attributes),self.assertRaisesRegex(ep.PlanError,'evidence hash mismatch'):
                self.dependencies()
            self.git('rm','.gitattributes');self.save(relative,raw);self.commit_owner()
        self.save(relative,b'changed content\r\n')
        with self.assertRaisesRegex(ep.PlanError,'physical drift'):self.dependencies()
        self.save(relative,raw)
        self.save('.gitattributes',b'*.csv filter=forbidden\n');self.commit_owner()
        with self.assertRaisesRegex(ep.PlanError,'evidence hash mismatch'):self.dependencies()
        self.git('rm','.gitattributes');self.commit_owner()
        marker=self.root/'filter-executed.txt'
        command=f'"{sys.executable}" -c "import sys; from pathlib import Path; Path(\'{marker.as_posix()}\').write_text(\'executed\'); sys.stdout.buffer.write(sys.stdin.buffer.read())"'
        self.git('config','filter.forbidden.smudge',command)
        self.save('DATA/.gitattributes',b'*.csv filter=forbidden\n')
        with self.assertRaisesRegex(ep.PlanError,'evidence hash mismatch'):self.dependencies()
        self.assertFalse(marker.exists(),'untracked attributes must not execute a filter')


class RegistrySparsePreparationTests(unittest.TestCase):
    """Real sparse recovery and auditor; authority seam has separate Git tests."""
    def setUp(self):
        import hashlib
        from tools import execution_planner as ep
        self.fixture=CompleteSparseRecoveryTests();self.fixture.registry_fixture=True;self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups);self.root=self.fixture.root
        self.rows=[]
        for q in self.fixture.registry['questions']:
            p=q['evidence_pointers'][0]
            self.rows.append(dict(question_id=q['question_id'],path=p,registry_hash_mode=q['hash_mode'],
                registry_sha256=q['evidence_hashes'][p],committed_git_blob=self.fixture.git('rev-parse','HEAD:'+p),
                committed_hash_matches_registry=True))
        b=self.fixture.plan['binding']
        self.inventory=dict(original_task=b['task_id'],original_lock=self.fixture.lock,original_input=b['input_blob'],
            base_commit=b['base_commit'],original_writer=b['executor_thread_id'],expected_registry_owner=self.fixture.registry_path,
            registry_git_blob=self.fixture.git('rev-parse','HEAD:'+self.fixture.registry_path),
            needed_exact_reference_unique_paths=2,needed_exact_reference_rows=self.rows)
        self.fixture.manifest['w14_research_registry_reference_recovery_blocker']=self.inventory
        self.commit_manifest()
        # The exact publication/activation/count/source chain is exercised by
        # RegistryReferenceRecoveryGrantTests. Keep actual preparation, index,
        # bytes, selected Skills, material verification and Research audit here.
        patch.object(ep,'_registry_reference_recovery_repair',side_effect=lambda *a:({},self.observed,set())).start()

    def commit_manifest(self):
        self.fixture.save(self.fixture.manifest_path,json.dumps(self.fixture.manifest).encode())
        self.fixture.git('add',self.fixture.manifest_path);self.fixture.git('commit','-m','pinned reference fixture inventory')
        self.observed=self.fixture.git('rev-parse','HEAD')

    def test_recovery_prepares_only_registry_inputs_before_unchanged_auditor(self):
        from tools.research_conclusion_regression_audit import evidence_errors
        original=copy.deepcopy(self.fixture.plan)
        self.assertTrue(any(evidence_errors(q,self.root) for q in self.fixture.registry['questions']))
        foreign='DATA/derived/historical/unregistered.bin'
        # Committed but unreferenced paths are never materialized.
        self.assertFalse((self.root/foreign).exists())
        result=self.fixture.recover()
        self.assertTrue(set('/'+p for p in self.fixture.references)<=set(result['materialized_paths']))
        self.assertNotIn('/'+foreign,result['materialized_paths']);self.assertFalse((self.root/foreign).exists())
        self.assertFalse(result['terminal_completion_verified']);self.assertEqual(original,self.fixture.plan)
        self.assertEqual([],sum((evidence_errors(q,self.root) for q in self.fixture.registry['questions']),[]))

    def test_altered_duplicate_or_extra_inventory_cannot_materialize_any_input(self):
        original=copy.deepcopy(self.inventory)
        for change in ('hash','blob','duplicate','extra','missing'):
            inv=copy.deepcopy(original)
            if change=='hash':inv['needed_exact_reference_rows'][0]['registry_sha256']='a'*64
            if change=='blob':inv['needed_exact_reference_rows'][0]['committed_git_blob']='b'*40
            if change=='duplicate':inv['needed_exact_reference_rows'][1]=copy.deepcopy(inv['needed_exact_reference_rows'][0])
            if change=='extra':inv['needed_exact_reference_rows'][1]['path']='DATA/derived/foreign.bin'
            if change=='missing':inv['needed_exact_reference_rows'].pop()
            self.fixture.manifest['w14_research_registry_reference_recovery_blocker']=inv;self.commit_manifest()
            with self.subTest(change=change),self.assertRaises(ValueError):self.fixture.recover()
            self.assertTrue(all(not (self.root/p).exists() for p in self.fixture.references))

    def test_reference_physical_drift_and_index_substitution_are_not_overwritten(self):
        p=next(iter(self.fixture.references));self.fixture.save(p,b'physical drift')
        with self.assertRaisesRegex(ValueError,'undeclared|drift'):self.fixture.recover()
        self.assertEqual(b'physical drift',(self.root/p).read_bytes())
        self.fixture.git('add','--sparse',p)
        with self.assertRaisesRegex(ValueError,'undeclared|index|blob'):self.fixture.recover()

    def dependencies(self):
        from tools import execution_planner as ep
        entries={}
        for row in subprocess.check_output(['git','ls-files','-s','-z'],cwd=self.root).split(b'\0'):
            if not row:continue
            info,path=row.split(b'\t',1);mode,blob,stage=info.decode().split();entries[path.decode()]=(mode,blob)
        return ep.committed_registry_reference_paths(self.root,self.fixture.plan,self.fixture.md,entries,['SKILLS/research/SKILL.md'])

    def test_duplicate_registry_bindings_missing_hash_and_unsafe_paths_reject(self):
        original=copy.deepcopy(self.fixture.registry)
        for change in ('question','pointer','missing_hash','hash_mismatch','escape','pattern','newline'):
            registry=copy.deepcopy(original);q=registry['questions'][0];p=q['evidence_pointers'][0]
            if change=='question':registry['questions'].append(copy.deepcopy(q))
            if change=='pointer':q['evidence_pointers'].append(p)
            if change=='missing_hash':q['evidence_hashes']={}
            if change=='hash_mismatch':
                q['evidence_hashes'][p]='a'*64
                self.inventory['needed_exact_reference_rows'][0]['registry_sha256']='a'*64
            if change in ('escape','pattern','newline'):
                bad={'escape':'DATA/derived/../../../outside','pattern':'DATA/derived/*','newline':'DATA/derived/one\n/DATA/'}[change]
                q['evidence_pointers']=[bad];q['evidence_hashes']={bad:'a'*64}
            self.fixture.save(self.fixture.registry_path,json.dumps(registry).encode())
            self.fixture.git('add',self.fixture.registry_path)
            self.inventory['registry_git_blob']=self.fixture.git('rev-parse',':'+self.fixture.registry_path)
            self.fixture.manifest['w14_research_registry_reference_recovery_blocker']=self.inventory;self.commit_manifest()
            with self.subTest(change=change),self.assertRaises(ValueError):self.dependencies()
            self.assertTrue(all(not (self.root/path).exists() for path in self.fixture.references))

    def test_symlink_reference_is_rejected_without_writing_target(self):
        p=next(iter(self.fixture.references));target=self.root/'outside.bin';target.write_bytes(b'untouched')
        full=self.root/p;full.parent.mkdir(parents=True,exist_ok=True)
        try:full.symlink_to(target)
        except OSError as error:self.skipTest('Host cannot create fixture symlink: '+str(error))
        with self.assertRaisesRegex(ValueError,'symlink'):self.dependencies()
        self.assertEqual(b'untouched',target.read_bytes())

    def test_registry_utf8_lf_label_never_normalizes_binary_physical_drift(self):
        import hashlib
        q=self.fixture.registry['questions'][1];p=q['evidence_pointers'][0]
        raw=self.fixture.references[p];q['hash_mode']='UTF8_LF'
        q['evidence_hashes'][p]=hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()
        self.inventory['needed_exact_reference_rows'][1].update(registry_hash_mode='UTF8_LF',registry_sha256=q['evidence_hashes'][p])
        self.fixture.save(self.fixture.registry_path,json.dumps(self.fixture.registry).encode());self.fixture.git('add',self.fixture.registry_path)
        self.inventory['registry_git_blob']=self.fixture.git('rev-parse',':'+self.fixture.registry_path)
        self.fixture.manifest['w14_research_registry_reference_recovery_blocker']=self.inventory;self.commit_manifest()
        self.fixture.save(p,raw.replace(b'\r\n',b'\n'))
        with self.assertRaisesRegex(ValueError,'physical.*drift'):self.dependencies()
        self.assertEqual(raw.replace(b'\r\n',b'\n'),(self.root/p).read_bytes())

    def test_known_text_checkout_serialization_remains_accepted(self):
        p=next(iter(self.fixture.references));self.fixture.save(p,b'v\r\n1\r\n')
        self.assertEqual(sorted(self.fixture.references),self.dependencies())


class RunningCheckpointCITests(unittest.TestCase):
    """Use real Git authority objects; terminal completion is a separate path."""

    def setUp(self):
        from tests.test_execution_planner import compile_units, metadata, intent
        from tools import execution_planner as ep
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git('init', '--initial-branch=main')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'checkpoint fixture')
        self.save('base.txt', 'base')
        self.git('add', '.')
        self.git('commit', '-m', 'base')
        self.base = self.git('rev-parse', 'HEAD')
        self.md = {**metadata(), 'dispatch_base_commit': self.base}
        self.source = intent()
        text = '\n'.join(f'{k}: {v}' for k, v in self.md.items() if k != 'input_blob')
        text += '\n\n```execution-intent\n' + json.dumps(self.source) + '\n```\n'
        self.save('CENTRAL/CODEX_INPUT.md', text)
        self.md['input_blob'] = self.git('hash-object', '-w', 'CENTRAL/CODEX_INPUT.md')
        lock = {**self.md, 'status': 'RUNNING', 'executor_status': 'ACTIVE',
                'running_input_blob': self.md['input_blob'], 'running_main_base': self.base}
        self.state = lock
        self.save_state()
        self.git('add', '.')
        self.git('commit', '-m', 'original lock')
        self.lock = self.git('rev-parse', 'HEAD')
        plan = compile_units()
        plan['binding']['base_commit'] = self.base
        plan['binding']['input_blob'] = self.md['input_blob']
        ep._seal(plan)
        self.plan = plan
        path = 'TEMPORARY/PLANNER-FIXTURE/execution-plan.json'
        self.save(path, json.dumps(plan))
        blob = self.git('hash-object', '-w', path)
        self.state.update(execution_plan_path=path, execution_plan_blob=blob,
                          execution_plan_version=str(plan['version']),
                          execution_plan_sha256=plan['plan_sha256'])
        self.save_state()
        self.git('add', '.')
        self.git('commit', '-m', 'exact plan publication')
        self.publication = self.git('rev-parse', 'HEAD')
        self.md.update(status='RUNNING', dispatch_input_blob=self.md['input_blob'],
                       dispatch_lock_commit=self.lock,
                       execution_plan_dispatch_commit=self.publication)
        for k in ('execution_plan_path', 'execution_plan_blob', 'execution_plan_version', 'execution_plan_sha256'):
            self.md[k] = self.state[k]
        self.pointer = {'status': 'ACTIVE', 'task_id': self.md['task_id'],
                        'base_commit': self.base, 'current_task': self.md}
        self.save_pointer()

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.PIPE).decode('utf8').strip()

    def save(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf8')

    def save_pointer(self):
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', json.dumps(self.pointer))

    def save_state(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md', '\n'.join(f'{k}: {v}' for k, v in self.state.items()) + '\n')

    def verify(self):
        from tools import skill_router
        return skill_router.verify_running_checkpoint(self.root, self.pointer)

    def test_true_running_checkpoint_needs_no_terminal_package(self):
        result = self.verify()
        self.assertEqual('RUNNING_CHECKPOINT', result['mode'])
        self.assertFalse(result['terminal_completion_verified'])
        self.assertNotIn('terminal_manifest', self.pointer)

    def test_compiled_metadata_uses_verifiers_single_canonical_plan(self):
        from tools import execution_planner as ep, skill_router
        manifest = {'status':'RUNNING','authorized_input_blob':self.md['input_blob']}
        verified = {**self.md, 'planner_compiled':'true', 'scope_paths':'exact canonical scope'}
        with patch.object(ep,'verify_package',return_value=({'status':'PASS'},verified)) as verify:
            result = skill_router._compiled_task_metadata(self.root,self.md,self.md['input_blob'],manifest=manifest,verify_checks=False)
        self.assertEqual(verified,result)
        self.assertTrue(verify.call_args.kwargs['return_compiled_metadata'])

    def test_duplicate_terminal_manifest_cannot_be_normalized_by_router(self):
        from tools import skill_router
        self.save('RESULTS/duplicate.json','{"execution_plan":{},"execution_plan":{}}')
        with self.assertRaises(ValueError):
            skill_router._compiled_task_metadata(self.root,self.md,self.md['input_blob'],'RESULTS/duplicate.json',verify_checks=False)

    def test_sparse_recovery_accepts_running_without_materializing_terminal(self):
        from tools import skill_router
        self.git('add', 'CENTRAL/ACTIVE_JOB_CONTRACT.json')
        self.git('commit', '-m', 'running checkpoint')
        self.git('sparse-checkout', 'init', '--no-cone')
        self.git('sparse-checkout', 'set', '/CENTRAL/')
        result = skill_router.prepare_ci_recovery(self.root)
        self.assertEqual('RUNNING_CHECKPOINT', result['mode'])
        self.assertEqual([], result['materialized_paths'])

    def test_root_task_base_or_status_mismatch_rejected(self):
        for key, value in [('task_id', 'foreign'), ('base_commit', 'c' * 40), ('status', 'COMPLETE')]:
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer[key] = value
                with self.assertRaises(ValueError): self.verify()
                self.pointer = original

    def test_dispatch_input_alias_or_exact_input_mismatch_rejected(self):
        for key in ('input_blob', 'dispatch_input_blob'):
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer['current_task'][key] = 'c' * 40
                with self.assertRaises((ValueError, subprocess.CalledProcessError)): self.verify()
                self.pointer = original

    def test_missing_each_plan_authority_field_rejected(self):
        for key in ('execution_plan_dispatch_commit', 'execution_plan_path', 'execution_plan_blob',
                    'execution_plan_version', 'execution_plan_sha256'):
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer['current_task'].pop(key)
                with self.assertRaises(ValueError): self.verify()
                self.pointer = original

    def test_mismatched_plan_blob_version_or_hash_rejected(self):
        for key, value in [('execution_plan_blob', 'c' * 40), ('execution_plan_version', '99'),
                           ('execution_plan_sha256', 'c' * 64)]:
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer['current_task'][key] = value
                with self.assertRaises(ValueError): self.verify()
                self.pointer = original

    def test_foreign_original_lock_rejected(self):
        self.pointer['current_task']['dispatch_lock_commit'] = self.base
        with self.assertRaises((ValueError, subprocess.CalledProcessError)): self.verify()

    def test_publication_with_mismatched_running_identity_rejected(self):
        self.state['running_input_blob'] = 'c' * 40
        self.save_state()
        self.git('add', 'CENTRAL/CODEX_JOB_STATE.md')
        self.git('commit', '-m', 'foreign publication identity')
        self.pointer['current_task']['execution_plan_dispatch_commit'] = self.git('rev-parse', 'HEAD')
        with self.assertRaises(ValueError): self.verify()

    def test_exact_same_lock_rebind_with_historical_blank_fields(self):
        current = copy.deepcopy(self.state)
        self.state.update(running_input_blob='c' * 40, running_main_base='d' * 40)
        self.save_state()
        self.git('add', 'CENTRAL/CODEX_JOB_STATE.md')
        self.git('commit', '-m', 'original pre-repair lock fixture')
        original_lock = self.git('rev-parse', 'HEAD')
        self.state = current
        self.save_state()
        with (self.root / 'CENTRAL/CODEX_JOB_STATE.md').open('a', encoding='utf8') as stream:
            stream.write('\nplanner_repair_original_lock_commit: ' + original_lock + '\n')
        self.git('add', 'CENTRAL/CODEX_JOB_STATE.md')
        self.git('commit', '-m', 'exact same-lock rebind fixture')
        self.pointer['current_task'].update(dispatch_lock_commit=original_lock,
                                           planner_rebind_commit=self.git('rev-parse', 'HEAD'))
        self.assertEqual('PASS', self.verify()['status'])
        self.pointer['current_task']['planner_rebind_commit'] = self.publication
        with self.assertRaises(ValueError): self.verify()

    def test_ci_running_executes_universal_integrity_without_terminal_completion(self):
        from tools import skill_router
        native_run = subprocess.run
        def integrity_run(argv, **kwargs):
            if 'fixture.integrity' in argv:
                return SimpleNamespace(returncode=0)
            return native_run(argv, **kwargs)
        with patch('tools.workflow_policy_projection.verify'), patch('tools.job_authority.load_effective_authority'), patch.object(skill_router, 'load_policy',
                return_value={'universal_ci_tests': ['fixture.integrity']}), patch.object(skill_router.subprocess, 'run',
                side_effect=integrity_run) as run:
            result = skill_router._completion_command(SimpleNamespace(command='ci', repo=str(self.root)))
        self.assertEqual('RUNNING_CHECKPOINT', result['mode'])
        self.assertIn('fixture.integrity', run.call_args.args[0])
        self.assertFalse(result['terminal_completion_verified'])

    def test_running_ci_keeps_existing_job_authorization_gate(self):
        from tools import skill_router
        with patch('tools.workflow_policy_projection.verify'), patch.object(skill_router, 'load_policy', return_value={}), \
                patch('tools.job_authority.load_effective_authority', side_effect=ValueError('active task mismatch')):
            with self.assertRaisesRegex(ValueError, 'active task mismatch'):
                skill_router._completion_command(SimpleNamespace(command='ci', repo=str(self.root)))

    def test_terminal_missing_package_is_still_rejected(self):
        from tools import skill_router
        self.pointer['status'] = self.pointer['current_task']['status'] = 'COMPLETE'
        self.save_pointer()
        with patch('tools.workflow_policy_projection.verify'), patch.object(skill_router, 'load_policy', return_value={}):
            with self.assertRaises((KeyError, ValueError)):
                skill_router._completion_command(SimpleNamespace(command='ci', repo=str(self.root)))

    def test_workflow_terminal_plan_verification_remains_lifecycle_guarded(self):
        text = (ROOT / '.github/workflows/governance.yml').read_text(encoding='utf8')
        self.assertIn("$taskPointer.current_task.status -ne 'RUNNING'", text)
        self.assertIn('verify-package --repo . --manifest $taskPointer.terminal_manifest', text)


if __name__ == "__main__":
    unittest.main()
class ThinPausedCallerProjectionTests(unittest.TestCase):
    def test_canonical_blocked_status_selects_exact_pause_owner_without_cli_status(self):
        from tools import execution_planner as ep
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch);(root/'CENTRAL').mkdir();(root/'RESULTS').mkdir()
            md={'task_id':'T','input_blob':'a'*40,'execution_plan_blob':'b'*40,'status':'BLOCKED'}
            projection={'task_id':'T','status':'RUNNING','authorized_input_blob':'a'*40,
                        'current_execution_plan_reference':{}}
            owner={'task_id':'T','status':'BLOCKED','authorized_input_blob':'a'*40,'user_pause_blocked':{'exact':'owner'}}
            pointer={'status':'BLOCKED','terminal_manifest':'RESULTS/T.json'}
            (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps(pointer))
            (root/'RESULTS/T.json').write_text(json.dumps(owner))
            def pause(_root,actual,metadata,plan):
                self.assertEqual(owner,actual)
                raise ep.PlanError('exact pause owner selected')
            with patch.object(ep,'resolve_task_plan',return_value={}), \
                 patch.object(ep,'compiled_metadata',return_value={}), \
                 patch.object(ep,'verify_user_pause_blocked',side_effect=pause) as proof, \
                 patch.object(ep,'verify_derived_plan',side_effect=ep.PlanError('frozen predecessors missing')):
                with self.assertRaisesRegex(ep.PlanError,'exact pause owner selected'):
                    ep._verify_package_structure(root,projection,md)
                proof.assert_called_once()
                proof.reset_mock()
                with self.assertRaisesRegex(ep.PlanError,'projection owner mismatch'):
                    ep._verify_package_structure(root,projection,{**md,'terminal_status':'FAILED'})
                proof.assert_not_called()
                with self.assertRaisesRegex(ep.PlanError,'frozen predecessors missing'):
                    ep._verify_package_structure(root,projection,{**md,'status':'COMPLETE'})
                proof.assert_not_called()

    def test_thin_caller_preserves_canonical_row_and_rejects_conflict(self):
        from tools import skill_router,execution_planner
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch);(root/'CENTRAL').mkdir()
            md={'task_id':'T','input_blob':'a'*40,'dispatch_base_commit':'b'*40,'intent_schema':'EXECUTION_INTENT_V1','terminal_status':'BLOCKED'}
            row={'event_id':'T::JOB4_EXACT_W14_BASELINE_ADOPTED','candidate_id':'EXISTING','approved':True,'decision_evidence':{'path':'RESULTS/d.json','sha256':'c'*64}}
            owner={**md,'status':'BLOCKED','execution_plan_blob':'d'*40,'research_baseline_authorizations':[row]}
            pointer={'schema_version':3,'task_id':'T','status':'BLOCKED','base_commit':'b'*40,'current_task':owner}
            (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps(pointer))
            manifest={'status':'BLOCKED','user_pause_blocked':{'thin_caller_repair':{'grant_path':'EXACT'}}}
            def verify(_root,_manifest,**kwargs):return {'status':'PASS'},kwargs['metadata']
            with patch.object(skill_router,'_verify_checkpoint_authority'),patch.object(execution_planner,'verify_package',side_effect=verify):
                result=skill_router._compiled_task_metadata(root,md,md['input_blob'],manifest=manifest,verify_checks=False)
                self.assertEqual([row],result.get('research_baseline_authorizations'))
                with self.assertRaises(ValueError):
                    skill_router._compiled_task_metadata(root,{**md,'research_baseline_authorizations':[{'candidate_id':'NEW'}]},md['input_blob'],manifest=manifest,verify_checks=False)
