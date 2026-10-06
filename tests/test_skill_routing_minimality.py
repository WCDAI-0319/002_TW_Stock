"""Action/owner routing and exact reusable check receipts, using real commands."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from tools import skill_router as router

ROOT=pathlib.Path(__file__).resolve().parents[1]
WH='SKILLS/workspace-hygiene/SKILL.md';AUDIT='SKILLS/rule_audit/SKILL.md'
VALIDATION='SKILLS/validation/SKILL.md';DATA='SKILLS/data/SKILL.md';BACKUP='SKILLS/backup/SKILL.md'


class ActionOwnerTests(unittest.TestCase):
    def setUp(self):self.policy=router.load_policy(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json')
    def skills(self,**values):return router.required_project_skills({'task_class':'documentation',**values},self.policy)
    def test_read_paths_never_trigger_owners(self):
        for path in ['README.md','AGENTS.md','MODEL/LATEST_MODEL.md','DATA/SOURCE_MANIFEST.md','CODE/research/runner.py','CENTRAL/WORKSPACE_POLICY.md']:
            self.assertEqual([],self.skills(read_paths=path),path)
    def test_explicit_readonly_validation_and_data_actions_require_owner(self):
        self.assertIn(VALIDATION,self.skills(task_actions='MODEL_VALIDATE',read_paths='MODEL/LATEST_MODEL.md'))
        for action in ['DATA_READINESS','DATA_CERTIFY']:
            self.assertIn(DATA,self.skills(task_actions=action,read_paths='DATA/SOURCE_MANIFEST.md'))
    def test_model_and_data_authority_mutations_require_owner(self):
        self.assertIn(VALIDATION,self.skills(scope_paths='MODEL/modules/Sizing/V1/MODULE_VERSION.json'))
        self.assertIn(DATA,self.skills(scope_paths='DATA/SOURCE_MANIFEST.md'))
    def test_lifecycle_and_navigation_do_not_select_governance_suite(self):
        for path in ['CENTRAL/CURRENT_STATUS.md','CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json','README.md','AGENTS.md']:
            self.assertNotIn(AUDIT,self.skills(scope_paths=path),path)
        self.assertIn(AUDIT,self.skills(scope_paths='README.md',task_actions='GOVERNANCE_SEMANTICS'))
    def test_governance_enforcement_requires_audit_but_not_backup(self):
        for path in ['CENTRAL/WORKSPACE_POLICY.md','CENTRAL/DISPATCH_CONTRACT.md','tools/skill_router.py']:
            result=self.skills(scope_paths=path);self.assertIn(AUDIT,result);self.assertNotIn(BACKUP,result)
    def test_git_reachable_repairs_do_not_select_backup(self):
        for task_class in ['governance_repair','repository_cleanup','architecture_cleanup']:
            self.assertNotIn(BACKUP,self.skills(task_class=task_class))
    def test_reserved_rollback_needs_select_backup_without_granting_action(self):
        for action in ['HISTORY_REWRITE','UNIQUE_LOCAL_MUTATION','EXTERNAL_MUTATION','RAW_REPRESENTATION_MUTATION','UNIQUE_EVIDENCE_DELETE']:
            self.assertIn(BACKUP,self.skills(task_actions=action),action)
    def test_unknown_or_duplicate_actions_fail_closed(self):
        for actions in ['TYPO_ACTION','MODEL_VALIDATE, MODEL_VALIDATE']:
            with self.assertRaises(router.RoutingError):self.skills(task_actions=actions)
    def test_invalid_read_or_mutation_paths_fail_closed(self):
        for field in ['read_paths','scope_paths']:
            with self.assertRaises(router.RoutingError):self.skills(**{field:'../outside'})
    def test_undeclared_actual_mutation_is_rejected(self):
        with self.assertRaisesRegex(router.RoutingError,'undeclared'):
            router.validate_mutation_scope({'task_id':'FIXTURE','scope_paths':'README.md'},self.policy,['MODEL/LATEST_MODEL.md'])
    def test_missing_scope_cannot_authorize_owner_mutation(self):
        with self.assertRaisesRegex(router.RoutingError,'undeclared'):
            router.validate_mutation_scope({'task_id':'FIXTURE'},self.policy,['MODEL/LATEST_MODEL.md'])
    def test_declared_read_path_cannot_authorize_mutation(self):
        with self.assertRaisesRegex(router.RoutingError,'undeclared'):
            router.validate_mutation_scope({'task_id':'FIXTURE','scope_paths':'README.md','read_paths':'MODEL/LATEST_MODEL.md'},self.policy,['MODEL/LATEST_MODEL.md'])
    def test_generic_ci_has_no_domain_suite_bypass(self):
        from tools.gov_ai_routing_audit import responsibility_conflicts
        self.assertEqual([],responsibility_conflicts(ROOT))
        domains={name for check in router.load_skill_procedure(ROOT,AUDIT)['major_checks'] for name in check['argv'][3:]}
        self.assertFalse(domains.intersection(self.policy['universal_ci_tests']))


class ReceiptReuseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=pathlib.Path(self.temp.name)
        self.policy=router.load_policy(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json')
        self.policy['project_primary_skills']['governance_audit']=[WH]
        self.metadata={'task_id':'FIXTURE','task_class':'governance_audit','use_skills':WH,'dispatch_base_commit':'a'*40}
        for name in ['first','second']:
            (self.root/(name+'.txt')).write_text(name,encoding='utf8')
            (self.root/(name+'_check.py')).write_text("from pathlib import Path\np=Path('calls.txt')\np.write_text((p.read_text() if p.exists() else '')+'"+name+"\\n')\nprint('PASS')\n",encoding='utf8')
        self.procedure={'owner':WH,'checks':[{'id':n,'argv':['python',n+'_check.py'],'sources':[n+'_check.py'],'inputs':[n+'.txt']} for n in ['first','second']],'major_checks':[],'manual_checks':[]}
        self.write_skill()
    def write_skill(self):
        path=self.root/WH;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text('Fixture procedure\n```skill-postchecks\n'+json.dumps(self.procedure)+'\n```\n',encoding='utf8')
    def run_checks(self,prior=None):
        return router.execute_skill_checks(self.root,self.metadata,self.policy,input_blob=self.metadata.get('input_blob','b'*40),status='COMPLETE',evidence='report.md',prior_completion=prior)
    def calls(self):return (self.root/'calls.txt').read_text().splitlines()
    def records(self,receipt):return receipt['receipts'][0]['checks']
    def test_multiple_checkpoints_execute_unchanged_predicate_once(self):
        original=self.run_checks();second=self.run_checks(original);third=self.run_checks(second)
        self.assertEqual(['first','second'],self.calls())
        self.assertEqual(['REUSE_PRIOR_PASS']*2,[r['execution'] for r in self.records(third)])
    def test_target_change_invalidates_only_affected_check(self):
        original=self.run_checks();(self.root/'first.txt').write_text('changed')
        second=self.run_checks(original)
        self.assertEqual(['first','second','first'],self.calls())
        self.assertEqual(['EXECUTED','REUSE_PRIOR_PASS'],[r['execution'] for r in self.records(second)])
    def test_recursive_input_projection_binds_file_addition_and_change(self):
        (self.root/'inputs').mkdir();target=self.root/'inputs/nested.txt';target.write_text('before')
        self.procedure['checks'][0]['inputs']=['inputs/**'];self.write_skill()
        original=self.run_checks();target.write_text('after');self.run_checks(original)
        self.assertEqual(['first','second','first'],self.calls())
        original=self.run_checks();(self.root/'inputs/new.txt').write_text('new');self.run_checks(original)
        self.assertEqual(['first','second','first','first','second','first'],self.calls())
    def test_checker_change_invalidates_only_affected_check(self):
        original=self.run_checks();path=self.root/'first_check.py';path.write_text(path.read_text()+'\n# new checker\n')
        self.run_checks(original);self.assertEqual(['first','second','first'],self.calls())
    def test_command_change_invalidates_only_affected_check(self):
        original=self.run_checks();self.procedure['checks'][0]['argv'].append('--changed');self.write_skill()
        self.run_checks(original);self.assertEqual(['first','second','first'],self.calls())
    def test_failed_missing_or_incomplete_receipt_reruns(self):
        original=self.run_checks();bad=copy.deepcopy(original);self.records(bad)[0]['exit_code']=1
        self.run_checks(bad);self.assertEqual(['first','second','first'],self.calls())
        bad=copy.deepcopy(original);self.records(bad).pop(0);self.run_checks(bad)
        self.assertEqual(['first','second','first','first'],self.calls())
    def test_fresh_required_gate_reruns_only_itself(self):
        self.procedure['checks'][0]['fresh_required']=True;self.write_skill()
        original=self.run_checks();self.run_checks(original)
        self.assertEqual(['first','second','first'],self.calls())
    def test_unknown_input_contract_never_reuses(self):
        self.procedure['checks'][0].pop('inputs');self.write_skill()
        original=self.run_checks();self.run_checks(original)
        self.assertEqual(['first','second','first'],self.calls())
    def test_stale_target_is_rejected_by_terminal_without_execution(self):
        original=self.run_checks();(self.root/'first.txt').write_text('changed')
        manifest={'task_id':'FIXTURE','authorized_input_blob':'b'*40,'base_commit':'a'*40,'status':'COMPLETE','skill_completion':original}
        with self.assertRaisesRegex(router.RoutingError,'fingerprint'):
            router.verify_skill_completion(self.root,self.metadata,self.policy,manifest,input_blob='b'*40,status='COMPLETE')
        self.assertEqual(['first','second'],self.calls())

    def ci_fixture(self):
        import re
        from tools.workflow_policy_projection import canonical_contract,generate
        for name in ['WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json']:
            target=self.root/'CENTRAL'/name;target.parent.mkdir(exist_ok=True);target.write_bytes((ROOT/'CENTRAL'/name).read_bytes())
        path=self.root/'CENTRAL/WORKSPACE_POLICY.md';text=path.read_text(encoding='utf8');contract,_=canonical_contract(text)
        contract['project_primary_skills']['governance_audit']=[WH];contract['universal_ci_tests']=['tests.fixture_universal']
        path.write_text(re.sub(r'```workflow-routing-projection\s*\n.*?\n```',lambda _: '```workflow-routing-projection\n'+json.dumps(contract)+'\n```',text,flags=re.S),encoding='utf8');generate(self.root)
        self.policy=router.load_policy(self.root/'CENTRAL/SKILL_ROUTING_POLICY.json')
        (self.root/'tests').mkdir();(self.root/'tests/__init__.py').write_text('')
        (self.root/'tests/fixture_universal.py').write_text('import unittest\nclass Lifecycle(unittest.TestCase):\n def test_identity(self): self.assertTrue(True)\n')
        (self.root/'.gitignore').write_text('calls.txt\n**/__pycache__/\n')
        def git(*args):return subprocess.check_output(['git',*args],cwd=self.root,text=True).strip()
        git('init','--initial-branch=main');git('config','core.autocrlf','false');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
        git('add','.');git('commit','-m','base')
        self.metadata.update(dispatch_base_commit=git('rev-parse','HEAD'),scope_paths='first.txt, second.txt, first_check.py, second_check.py',
                             input_blob='b'*40,status='COMPLETE',terminal_status_sync_token='TOKEN')
        receipt=self.run_checks();folder=self.root/'RESULTS';folder.mkdir()
        self.package={'task_id':'FIXTURE','authorized_input_blob':'b'*40,'base_commit':self.metadata['dispatch_base_commit'],'status':'COMPLETE',
                      'terminal_manifest':'RESULTS/FIXTURE.json','terminal_evidence':'RESULTS/FIXTURE.md','terminal_status_sync_token':'TOKEN','skill_completion':receipt}
        (folder/'FIXTURE.json').write_text(json.dumps(self.package))
        (folder/'FIXTURE.md').write_text('Task: FIXTURE\nStatus: COMPLETE\nterminal_status_sync_token: TOKEN\n')
        (self.root/'CENTRAL/CURRENT_STATUS.md').write_text('terminal_status_sync_token: TOKEN\n')
        (self.root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps({'task_id':'FIXTURE','status':'COMPLETE','base_commit':self.metadata['dispatch_base_commit'],
             'current_task':self.metadata,'terminal_manifest':'RESULTS/FIXTURE.json','terminal_evidence':'RESULTS/FIXTURE.md'}))
        git('add','.');git('commit','-m','terminal')
    def ci(self):
        result=subprocess.run([sys.executable,str(ROOT/'tools/skill_router.py'),'ci','--repo',str(self.root)],capture_output=True,text=True,encoding='utf8')
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)
        return json.loads(result.stdout.splitlines()[-1])
    def test_ci_reuses_unchanged_selected_checks_without_execution(self):
        self.ci_fixture();result=self.ci()
        self.assertEqual(['first','second'],self.calls());self.assertEqual([],result['executed_skill_checks'])
        self.assertEqual(['first','second'],result['reused_skill_checks'])
    def test_ci_reruns_only_changed_target_check(self):
        self.ci_fixture();(self.root/'first.txt').write_text('changed');result=self.ci()
        self.assertEqual(['first','second','first'],self.calls());self.assertEqual(['first'],result['executed_skill_checks'])
        self.assertEqual(['second'],result['reused_skill_checks'])
    def test_ci_missing_or_failed_check_reruns_affected_predicate(self):
        self.ci_fixture();self.records(self.package['skill_completion']).pop(0)
        (self.root/'RESULTS/FIXTURE.json').write_text(json.dumps(self.package));result=self.ci()
        self.assertEqual(['first'],result['executed_skill_checks']);self.assertEqual(['first','second','first'],self.calls())


class CompactRollbackTests(unittest.TestCase):
    def test_eol_layout_restores_exact_raw_original_without_physical_copy(self):
        import hashlib,importlib.util
        with tempfile.TemporaryDirectory() as temporary:
            root=pathlib.Path(temporary)
            def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
            git('init','--initial-branch=main');git('config','core.autocrlf','false');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
            (root/'original.txt').write_bytes(b'one\ntwo\nthree\n');git('add','.');git('commit','-m','base')
            base=git('rev-parse','HEAD');blob=git('rev-parse','HEAD:original.txt');raw=b'one\r\ntwo\nthree\r\n'
            manifest={'task_id':'FIXTURE','base_commit':base,'input_blob':'b'*40,'files':[{'source':'original.txt','rollback_mode':'PINNED_GIT',
                'git_blob':blob,'raw_representation':'EOL_LAYOUT','crlf_lines':[0,2],'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}]}
            (root/'rollback.json').write_text(json.dumps(manifest));(root/'terminal.json').write_text(json.dumps({'task_id':'FIXTURE','base_commit':base,'authorized_input_blob':'b'*40,'backup_manifest':'rollback.json'}))
            spec=importlib.util.spec_from_file_location('compact_backup',ROOT/'SKILLS/backup/check.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            self.assertEqual('PASS',module.verify(root,'terminal.json')['status'])
            manifest['files'][0]['crlf_lines']=[0,1]
            (root/'rollback.json').write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):module.verify(root,'terminal.json')


class DispatchReceiptBindingTests(unittest.TestCase):
    def test_dispatch_base_rejects_action_projection_drift(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            root=pathlib.Path(folder)
            for name in ['WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json']:
                target=root/'CENTRAL'/name;target.parent.mkdir(exist_ok=True)
                target.write_bytes((ROOT/'CENTRAL'/name).read_bytes())
            path=root/'CENTRAL/SKILL_ROUTING_POLICY.json';policy=json.loads(path.read_text())
            policy['action_owner_routing']['actions']['MODEL_VALIDATE']=[]
            path.write_text(json.dumps(policy),encoding='utf8')
            def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
            git('init','--initial-branch=main');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
            git('add','.');git('commit','-m','fixture drifted projection')
            instruction=root/'input.md';instruction.write_text('task_class: documentation\ntask_actions: MODEL_VALIDATE\nuse_skills: \n')
            args=SimpleNamespace(command='selection',repo=str(root),input=str(instruction),base=git('rev-parse','HEAD'))
            with self.assertRaisesRegex(router.RoutingError,'projection drift'):
                router._completion_command(args)

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=pathlib.Path(self.temp.name)
        def git(*args):return subprocess.check_output(['git',*args],cwd=self.root,text=True).strip()
        git('init','--initial-branch=main');git('remote','add','origin',str(self.root))
        self.metadata={'task_id':'FIXTURE','task_class':'governance_repair','scope_paths':'README.md','dispatch_base_commit':'a'*40,'status':'COMPLETE'}
        source='status: READY\n'+''.join(k+': '+v+'\n' for k,v in self.metadata.items() if k!='status')
        self.blob=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=self.root,input=source.encode()).decode().strip()
    def test_exact_input_blob_binds_class_and_mutation_scope(self):
        router.verify_dispatch_metadata(self.root,self.metadata,self.blob)
        for key,value in [('task_class','documentation'),('scope_paths','MODEL/**')]:
            with self.assertRaisesRegex(router.RoutingError,'dispatch metadata'):
                router.verify_dispatch_metadata(self.root,{**self.metadata,key:value},self.blob)
    def test_absent_authority_blob_fails_closed(self):
        with self.assertRaisesRegex(router.RoutingError,'authority blob'):
            router.verify_dispatch_metadata(self.root,self.metadata,'b'*40)
    def test_ready_action_pair_mismatch_is_rejected_before_acquisition(self):
        from tools.execution_readiness import assess_construction
        metadata={'status':'READY','task_id':'FIXTURE','task_class':'documentation','target_repo':'WCDAI-0319/002_TW_Stock','target_branch':'main',
            'dispatch_base_commit':'a'*40,'dispatch_parent_commit':'b'*40,'mainline_job':'JOB4_5','authority_mode':'ACTIVE_JOB','job_contract':'CENTRAL/ACTIVE_JOB_CONTRACT.json',
            'execution_scope':'ROADMAP_JOB','uses_2026_outcomes':'false','scope_paths':'README.md','read_paths':'MODEL/LATEST_MODEL.md','task_actions':'MODEL_VALIDATE',
            'use_skills':VALIDATION,'executor_thread_id':'fixture','execution_checkout':str(self.root),'recommended_level':'LEVEL_4','terminal_status_sync_token':'TOKEN'}
        input_path=self.root/'input.md';state_path=self.root/'state.md'
        input_path.write_text(''.join(k+': '+v+'\n' for k,v in metadata.items()))
        state_path.write_text(''.join(k+': '+('DATA_READINESS' if k=='task_actions' else v)+'\n' for k,v in metadata.items()))
        with self.assertRaisesRegex(ValueError,'READY_PAIR_MISMATCH:task_actions'):
            assess_construction(self.root,input_path,state_path)


class CompiledThinReceiptBindingTests(DispatchReceiptBindingTests):
    """Canonical CI fields must come from verified plan authority, not a flag."""
    def setUp(self):
        super().setUp()
        self.metadata={'task_id':'FIXTURE','task_class':'governance_repair',
                       'dispatch_base_commit':'a'*40,'status':'BLOCKED',
                       'intent_schema':'EXECUTION_INTENT_V1'}
        source='status: READY\n'+''.join(k+': '+v+'\n' for k,v in self.metadata.items() if k!='status')
        self.blob=subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=self.root,input=source.encode()).decode().strip()
        self.derived={'scope_paths':'README.md','task_actions':'MODEL_VALIDATE',
                      'use_skills':VALIDATION,'required_skills':VALIDATION,'planner_compiled':'true'}
        self.canonical={**self.metadata,**self.derived}
        self.compiled={**self.canonical,'scope_paths':'README.md, tools/skill_router.py'}

    def verify(self, metadata):
        from unittest.mock import patch
        from tools import execution_planner as ep
        with patch.object(router,'_compiled_task_metadata',return_value=self.compiled) as compiler, \
             patch.object(ep,'resolve_task_plan',return_value={'scope_paths':['README.md']}):
            result=router._verified_skill_metadata(self.root,metadata,self.blob,manifest={})
        return result,compiler

    def test_canonical_compiled_and_raw_thin_callers_use_verified_scope(self):
        for md in (self.metadata,self.canonical,self.compiled):
            with self.subTest(compiled=md.get('planner_compiled'),scope=md.get('scope_paths')):
                result,compiler=self.verify(md)
                self.assertEqual(self.compiled,result)
                compiler.assert_called_once()

    def test_each_forged_derived_field_is_rejected(self):
        for key,value in [('scope_paths','MODEL/**'),('task_actions','DATA_READINESS'),
                          ('use_skills','SKILLS/data/SKILL.md'),('required_skills','SKILLS/data/SKILL.md')]:
            with self.subTest(key=key),self.assertRaisesRegex(router.RoutingError,'dispatch metadata mismatch: '+key):
                self.verify({**self.canonical,key:value})

    def test_immutable_fields_rejected_before_plan_compilation(self):
        from unittest.mock import patch
        for key,value in [('task_class','documentation'),('read_paths','DATA/**'),
                          ('additional_skills',VALIDATION),('skill_route_override','documentation')]:
            with self.subTest(key=key),patch.object(router,'_compiled_task_metadata') as compiler:
                with self.assertRaisesRegex(router.RoutingError,'dispatch metadata mismatch: '+key):
                    router._verified_skill_metadata(self.root,{**self.canonical,key:value},self.blob,manifest={})
                compiler.assert_not_called()

    def test_compiled_flag_cannot_replace_verified_plan(self):
        from unittest.mock import patch
        with patch.object(router,'_compiled_task_metadata',side_effect=ValueError('exact plan proof missing')):
            with self.assertRaisesRegex(ValueError,'exact plan proof missing'):
                router._verified_skill_metadata(self.root,self.canonical,self.blob,manifest={})


if __name__=='__main__':unittest.main()
