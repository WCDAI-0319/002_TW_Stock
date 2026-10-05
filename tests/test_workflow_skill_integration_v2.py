import json
import copy
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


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
        patch.object(ep,'verify_derived_plan',side_effect=lambda root,plan:derived(ROOT,plan)).start()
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
