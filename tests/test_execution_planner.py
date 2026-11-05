"""Behavioral and adversarial tests of the Planner product, not migration authority."""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import execution_planner as planner

ROOT = Path(__file__).resolve().parents[1]


class V62HistoricalControlBindingTests(unittest.TestCase):
    """Exact preserved Git owner, without changing any canonical evidence."""
    def setUp(self):
        self.owner='RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/job4-closure.json'
        self.pointer=('records',1,'independent_reviews','A_CLOSURE_CONTROL_PAIR','git_source_bindings')
        self.plan=json.loads((ROOT/'RESULTS/JOB4_5-V62-HELD-ROBUSTNESS-COMPLETION-20261008.json').read_text(encoding='utf8'))['execution_plan']
        self.value=json.loads((ROOT/self.owner).read_text(encoding='utf8'))['records'][1]['independent_reviews']['A_CLOSURE_CONTROL_PAIR']['git_source_bindings']
        self.entries={self.owner:('100644',subprocess.check_output(['git','rev-parse','HEAD:'+self.owner],cwd=ROOT).decode().strip())}
    def verify(self,**changes):
        args=dict(root=ROOT,plan=self.plan,owner=self.owner,pointer=self.pointer,value=self.value,entries=self.entries)
        args.update(changes)
        return planner._historical_v62_control_rows(**args)
    def test_exact_four_aliases_are_historical_and_do_not_mutate_evidence(self):
        before=copy.deepcopy(self.value); plan=copy.deepcopy(self.plan)
        result=self.verify(); self.assertEqual(4,len(result))
        self.assertEqual([r['commit'] for r in before],[r['git_commit'] for r in result])
        self.assertTrue(all('commit' not in r for r in result))
        self.assertEqual(before,self.value); self.assertEqual(plan,self.plan)
    def test_missing_extra_conflicting_or_forged_rows_reject(self):
        cases=[self.value[:-1],self.value+[self.value[0]]]
        for key,value in [('commit','f'*40),('git_blob','f'*40),('sha256','f'*64),
                          ('path','CENTRAL/MAINLINE_AUTHORIZATION.json'),('hash_mode','RAW_BYTES'),('git_commit','f'*40)]:
            bad=copy.deepcopy(self.value);bad[0][key]=value;cases.append(bad)
        bad=copy.deepcopy(self.value);del bad[0]['commit'];cases.append(bad)
        for bad in cases:
            with self.subTest(value=bad[0]),self.assertRaises(planner.PlanError):self.verify(value=bad)
    def test_alias_never_applies_to_other_owners_or_records(self):
        self.assertIsNone(self.verify(owner='RESULTS/foreign/job4-closure.json'))
        self.assertIsNone(self.verify(pointer=('records',0,*self.pointer[2:])))
    def test_foreign_task_input_base_or_owner_index_reject(self):
        for key in ('task_id','input_blob','base_commit'):
            p=copy.deepcopy(self.plan);p['binding'][key]='foreign'
            with self.subTest(key=key),self.assertRaises(planner.PlanError):self.verify(plan=p)
        with self.assertRaises(planner.PlanError):self.verify(entries={self.owner:('100644','f'*40)})


class TerminalOverlayAuthorityTests(unittest.TestCase):
    """Real immutable Git objects exercise the terminal-only authority boundary."""
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-b', 'main'); self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'terminal overlay fixture')
        self.git('config', 'core.autocrlf', 'false')
        self.git('remote','add','origin',str(self.root))
        self.binding = dict(task_id='OVERLAY-FIXTURE', input_blob='', base_commit='',
            executor_thread_id='original-thread', execution_checkout=self.root.as_posix(),
            target_repo='owner/repo', mainline_job='JOB4_5')
        self.paths = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
        self.fallback = {'tools/jev_checkpoints.py', 'tests/test_jev_checkpoints.py'}
        for path in self.paths | self.fallback | {'tools/validate_terminal_current_status.ps1','tests/test_terminal_workflow_reliability.py'}:
            self.save(path, 'original source\n')
        self.save('CENTRAL/CODEX_INPUT.md', 'original input\n')
        self.base = self.commit('main baseline')
        self.git('update-ref','refs/remotes/origin/main',self.base)
        self.binding.update(input_blob=self.git('rev-parse', self.base+':CENTRAL/CODEX_INPUT.md'), base_commit=self.base)
        self.state = dict(status='RUNNING', executor_status='ACTIVE', task_id=self.binding['task_id'],
            running_input_blob=self.binding['input_blob'], running_main_base=self.base,
            executor_thread_id=self.binding['executor_thread_id'], dispatch_base_commit=self.base,retry_accounting_b64='preserved',
            execution_checkout=self.binding['execution_checkout'],target_repo=self.binding['target_repo'])
        self.save_state(); self.lock = self.commit('original lock')
        self.plan = dict(binding=self.binding, version=1, plan_sha256='a'*64,
            units=[dict(unit_id=u, reads=['original'], mutates=[]) for u in
                ('R5_HELD_COST','R5_HELD_REMOVAL','R5_HELD_ROBUSTNESS_COVERAGE','A_R5_HELD_ROBUSTNESS_OUTCOME_REVIEW')],
            ledger=dict(units={u:dict(state='DONE') for u in
                ('R5_HELD_COST','R5_HELD_REMOVAL','R5_HELD_ROBUSTNESS_COVERAGE','A_R5_HELD_ROBUSTNESS_OUTCOME_REVIEW')},
                checks={str(i):dict(state='PASS') for i in range(7)}, executions=['sealed']))
        self.plan_path='TEMPORARY/OVERLAY-FIXTURE/execution-plan.json'
        self.save_json(self.plan_path,self.plan); self.plan_blob=self.git('hash-object','-w',self.plan_path)
        self.state.update(execution_plan_path=self.plan_path,execution_plan_blob=self.plan_blob,
            execution_plan_version='1',execution_plan_sha256=self.plan['plan_sha256'])
        self.save_state(); parent=self.commit('frozen done plan')
        self.prefix='bounded_repair_terminal_review_overlay'
        self.overlay_path='DATA/Download/OVERLAY-FIXTURE/terminal-review-overlay-authorization.json'
        common=dict(schema_version=1,kind='USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR',
            task_id=self.binding['task_id'],current_input_blob=self.binding['input_blob'],running_main_base=self.base,
            observed_main_head=self.base,original_lock_commit=self.lock,
            executor_thread_id=self.binding['executor_thread_id'],execution_checkout=self.binding['execution_checkout'],
            target_repo=self.binding['target_repo'],preserve_status='RUNNING',preserve_job='JOB4_5',
            preserve_research_intent=True,user_authority=dict(source='DIRECT_USER_MESSAGE',original_user_message='Go next',approved_context='terminal only'),
            no_new_top_level_task=True,no_second_preflight=True,no_retry_budget_reset=True,consumption=dict(count=0))
        self.overlay=dict(**common,authorization_id='JOB45_V62_TERMINAL_REVIEW_OVERLAY_20261008',expected_dispatch_head=parent,
            preserve_execution_plan=dict(path=self.plan_path,blob=self.plan_blob,version=1,sha256=self.plan['plan_sha256']),
            terminal_review_scope=dict(preserve_all_existing_review_bindings=True,
                add_exact_missing_bindings=sorted(planner.RETRY_APPEND_PATHS|{'RESULTS/OVERLAY-FIXTURE.md'}),
                terminal_manifest='RESULTS/OVERLAY-FIXTURE.json',plan_all_units_done_required=True,aggregate_done_required='42/42',review_only=True),
            fallback_only_if_jev_unavailable=dict(authorized=True,trigger=['CREDENTIALS_UNAVAILABLE','SERVICE_UNAVAILABLE','HTTP_401','HTTP_403','HTTP_429','HTTP_500','HTTP_502','HTTP_503','HTTP_504'],allowed_main_paths=sorted(self.fallback)))
        self.save_json(self.overlay_path,self.overlay); self.overlay_blob=self.git('hash-object','-w',self.overlay_path)
        self.overlay_pub=self.commit('overlay authority')
        self.state.update(terminal_review_overlay_grant=self.overlay_path,terminal_review_overlay_grant_blob=self.overlay_blob,
            terminal_review_overlay_grant_publication_commit=self.overlay_pub,terminal_review_overlay_grant_consumed='false',
            terminal_review_overlay_authorization_id=self.overlay['authorization_id'])
        self.save_state(); parent=self.commit('bind overlay')
        self.integration_path='DATA/Download/OVERLAY-FIXTURE/terminal-review-overlay-planner-integration-authorization.json'
        self.integration=dict(**common,authorization_id='JOB45_V62_TERMINAL_REVIEW_OVERLAY_PLANNER_INTEGRATION_20261008',
            expected_dispatch_head=parent,preserve_task_id=True,
            prerequisite_overlay=dict(path=self.overlay_path,blob=self.overlay_blob,publication_commit=self.overlay_pub,
                authorization_id=self.overlay['authorization_id'],must_remain_unconsumed_before_integration=True),
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(self.paths)))
        self.save_json(self.integration_path,self.integration); self.integration_blob=self.git('hash-object','-w',self.integration_path)
        self.integration_pub=self.commit('planner integration authority')
        self.state.update(terminal_review_overlay_planner_grant=self.integration_path,
            terminal_review_overlay_planner_grant_blob=self.integration_blob,
            terminal_review_overlay_planner_grant_publication_commit=self.integration_pub,
            terminal_review_overlay_planner_grant_consumed='false',
            terminal_review_overlay_planner_authorization_id=self.integration['authorization_id'])
        self.save_state(); self.head=self.commit('bind integration')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.head)
        self.git('update-ref','refs/heads/gpt-dispatch',self.head)
        self.proof=dict(dispatch_lock_commit=self.lock)
        for suffix,value in (('_grant',self.overlay_path),('_grant_publication_commit',self.overlay_pub),
                ('_original_authorization_blob',self.overlay_blob),('_authorization_id',self.overlay['authorization_id']),
                ('_planner_grant',self.integration_path),('_planner_grant_publication_commit',self.integration_pub),
                ('_planner_original_authorization_blob',self.integration_blob),('_planner_authorization_id',self.integration['authorization_id']),
                ('_jev_failure_class','CREDENTIALS_UNAVAILABLE')): self.proof[self.prefix+suffix]=value

    def git(self,*args): return subprocess.check_output(['git',*args],cwd=self.root,stderr=subprocess.PIPE).decode().strip()
    def save(self,path,text):
        p=self.root/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf8',newline='\n')
    def save_json(self,path,value): self.save(path,json.dumps(value,indent=2)+'\n')
    def save_state(self): self.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')
    def commit(self,message): self.git('add','.'); self.git('commit','-m',message); return self.git('rev-parse','HEAD')
    def verify(self,**kw): return planner.verify_terminal_review_overlay_authority(self.root,self.plan,self.proof,**kw)

    def closure_grant(self):
        observed=self.consume_pair(); self.git('update-ref','refs/remotes/origin/main',observed)
        self.git('read-tree',self.head); self.state['executor_status']='PENDING'; self.save_state()
        self.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        pending=self.git('commit-tree',self.git('write-tree'),'-p',self.head,'-m','pending terminal compatibility')
        path='DATA/Download/'+self.binding['task_id']+'/terminal-closure-compatibility-authorization.json'
        grant=dict(schema_version=1,kind='USER_EXPLICIT_SAME_LOCK_TERMINAL_ONLY_COMPATIBILITY_REPAIR',
            authorization_id='JOB45_V62_TERMINAL_CLOSURE_COMPATIBILITY_20261010',task_id=self.binding['task_id'],
            current_input_blob=self.binding['input_blob'],running_main_base=self.base,original_lock_commit=self.lock,
            executor_thread_id=self.binding['executor_thread_id'],execution_checkout=self.binding['execution_checkout'],
            target_repo=self.binding['target_repo'],preserve_job='JOB4_5',preserve_status='RUNNING',preserve_research_intent=True,
            observed_main_head=observed,expected_dispatch_head=pending,
            preserve_execution_plan=dict(path=self.plan_path,blob=self.plan_blob,version=1,sha256=self.plan['plan_sha256']),
            user_authority=dict(source='DIRECT_USER_MESSAGE',original_user_message='continue',approved_context='two terminal compatibility fixes'),
            no_new_top_level_task=True,no_second_preflight=True,no_retry_budget_reset=True,
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(self.paths|self.fallback|{'tools/validate_terminal_current_status.ps1','tests/test_terminal_workflow_reliability.py'}),
                primary_change_paths=['tools/validate_terminal_current_status.ps1','tools/jev_checkpoints.py'],
                conditional_paths_only_if_required_for_existing_grant_provenance=sorted(self.paths)),consumption={'count':0})
        self.git('read-tree',pending); self.save_json(path,grant); original=self.git('hash-object','-w',path); self.git('add','--',path)
        pub=self.git('commit-tree',self.git('write-tree'),'-p',pending,'-m','one closure grant')
        control='terminal_closure_compatibility'; self.state.update({control+'_grant':path,control+'_grant_blob':original,
            control+'_grant_publication_commit':pub,control+'_authorization_id':grant['authorization_id'],control+'_grant_consumed':'false',
            'executor_status':'ACTIVE'})
        self.git('read-tree',pub); self.save_state(); self.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        self.head=self.git('commit-tree',self.git('write-tree'),'-p',pub,'-m','resume original executor')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.head); self.git('update-ref','refs/heads/gpt-dispatch',self.head)
        prefix='bounded_repair_terminal_closure_compatibility'
        self.proof.update({prefix+'_grant':path,prefix+'_original_authorization_blob':original,
            prefix+'_grant_publication_commit':pub,prefix+'_authorization_id':grant['authorization_id']})
        return grant,path,original,pub,observed

    def test_closure_compatibility_exact_unconsumed_scope_and_foreign_rejection(self):
        self.closure_grant(); original=copy.deepcopy(self.plan)
        result=planner.verify_terminal_closure_compatibility_authority(self.root,self.plan,self.proof,require_consumed=False)
        self.assertEqual(6,len(result['allowed_paths'])); self.assertEqual(original,self.plan)
        for key,value in [('task_id','foreign'),('input_blob','f'*40),('base_commit','f'*40)]:
            bad=copy.deepcopy(self.plan); bad['binding'][key]=value
            with self.subTest(key=key),self.assertRaises(planner.PlanError):
                planner.verify_terminal_closure_compatibility_authority(self.root,bad,self.proof,require_consumed=False)
        bad=copy.deepcopy(self.plan); bad['ledger']['units']['R5_HELD_COST']['state']='READY'
        with self.assertRaises(planner.PlanError):
            planner.verify_terminal_closure_compatibility_authority(self.root,bad,self.proof,require_consumed=False)

    def test_closure_compatibility_durable_successors_and_source_drift(self):
        grant,path,original,pub,observed=self.closure_grant(); source_paths=planner.TERMINAL_CLOSURE_PATHS
        self.git('read-tree',observed)
        for p in source_paths: self.save(p,'terminal compatibility successor\n'); self.git('add','--',p)
        checkpoint=self.git('commit-tree',self.git('write-tree'),'-p',observed,'-m','bounded six-file source repair')
        self.git('read-tree',self.head)
        receipt={**grant,'consumption':dict(count=1,original_authorization_blob=original,expected_dispatch_head=self.head,
            main_checkpoint=checkpoint,changed_main_paths=sorted(source_paths),execution_plan_blob=self.plan_blob,
            source_before_git_blobs={p:self.git('rev-parse',observed+':'+p) for p in source_paths},
            source_after_git_blobs={p:self.git('rev-parse',checkpoint+':'+p) for p in source_paths},
            exact_main_ci=dict(status='PASS',sha=checkpoint,run_id=123))}
        self.save_json(path,receipt); blob=self.git('hash-object','-w',path)
        self.state.update(terminal_closure_compatibility_grant_consumed='true',terminal_closure_compatibility_grant_blob=blob)
        self.save_state(); self.git('add','--',path,'CENTRAL/CODEX_JOB_STATE.md')
        consumed=self.git('commit-tree',self.git('write-tree'),'-p',self.head,'-m','consume closure authority')
        prefix=planner.TERMINAL_CLOSURE_PROOF; self.proof.update({prefix+'_consumption_commit':consumed,prefix+'_grant_blob':blob})
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',consumed); self.git('update-ref','refs/heads/gpt-dispatch',consumed)
        result=self.verify(); self.assertEqual(source_paths,result['repair_paths'])
        self.assertEqual({'tools/validate_terminal_current_status.ps1','tests/test_terminal_workflow_reliability.py'},result['compatibility_review_paths'])
        self.git('update-ref','refs/heads/main',checkpoint)
        shallow_temp=tempfile.TemporaryDirectory(); self.addCleanup(shallow_temp.cleanup)
        clone=Path(shallow_temp.name)/'repo'
        self.git('clone','--depth=1','--single-branch','--branch','main',self.root.as_uri(),str(clone))
        self.assertEqual('true',subprocess.check_output(['git','rev-parse','--is-shallow-repository'],cwd=clone).decode().strip())
        shallow=planner.verify_terminal_review_overlay_authority(clone,self.plan,self.proof)
        self.assertEqual(result['replacements'],shallow['replacements'])
        for key in ('terminal_closure_compatibility_grant','terminal_closure_compatibility_grant_publication_commit','terminal_closure_compatibility_authorization_id'):
            saved=self.state[key]; self.state[key]='foreign'; self.save_state(); self.git('read-tree',consumed)
            self.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
            foreign=self.git('commit-tree',self.git('write-tree'),'-p',consumed,'-m','foreign control alias')
            self.git('update-ref','refs/heads/gpt-dispatch',foreign)
            with self.subTest(key=key),self.assertRaises(planner.PlanError): self.verify()
            self.state[key]=saved; self.git('update-ref','refs/heads/gpt-dispatch',consumed)
        with self.assertRaises(planner.PlanError):
            planner.verify_terminal_closure_compatibility_authority(self.root,self.plan,self.proof,require_consumed=False)
        self.save('tools/jev_checkpoints.py','foreign source\n')
        with self.assertRaises(planner.PlanError): self.verify()

    def test_exact_unconsumed_authority_admits_only_two_fallback_paths(self):
        original=copy.deepcopy(self.plan)
        result=self.verify(require_consumed=False)
        self.assertEqual(self.fallback,result['fallback_paths']); self.assertEqual(original,self.plan)

    def test_historical_reader_successor_preserves_predecessor_and_shallow_recovery(self):
        self.test_closure_compatibility_durable_successors_and_source_drift()
        self.save('tools/jev_checkpoints.py','terminal compatibility successor\n')
        old_consumption=self.proof[planner.TERMINAL_CLOSURE_PROOF+'_consumption_commit']
        prior_path=self.proof[planner.TERMINAL_CLOSURE_PROOF+'_grant']
        prior=json.loads(self.git('show',old_consumption+':'+prior_path))
        observed=prior['consumption']['main_checkpoint']
        self.git('update-ref','refs/remotes/origin/main',observed)
        self.git('read-tree',old_consumption);self.state['executor_status']='PENDING';self.save_state();self.git('add','CENTRAL/CODEX_JOB_STATE.md')
        pending=self.git('commit-tree',self.git('write-tree'),'-p',old_consumption,'-m','pending historical reader')
        path='DATA/Download/'+self.binding['task_id']+'/ci-historical-control-binding-compatibility-authorization.json'
        grant=dict(schema_version=1,kind='USER_EXPLICIT_SAME_LOCK_TERMINAL_CI_HISTORICAL_BINDING_SUCCESSOR',
            authorization_id='JOB45_V62_HISTORICAL_CONTROL_BINDING_CI_20261010',task_id=self.binding['task_id'],
            original_task_status='RUNNING',original_executor_status='PENDING',current_input_blob=self.binding['input_blob'],
            running_main_base=self.base,observed_main_head=observed,expected_dispatch_head=pending,original_lock_commit=self.lock,
            executor_thread_id=self.binding['executor_thread_id'],execution_checkout=self.binding['execution_checkout'],target_repo=self.binding['target_repo'],
            preserve_job='JOB4_5',preserve_research_intent=True,
            preserve_execution_plan=dict(path=self.plan_path,blob=self.plan_blob,version=1,sha256=self.plan['plan_sha256']),
            predecessor=dict(grant_path=prior_path,authorization_id=prior['authorization_id'],original_authorization_blob=prior['consumption']['original_authorization_blob'],
                consumed_once=True,do_not_reopen=True,final_main_commit=observed),
            verified_historical_scope=dict(owner='RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/job4-closure.json',
                owner_blob='53bb46e1445d4dbad07afe9273c239fd9f8a7ab6',json_pointer='records[1].independent_reviews.A_CLOSURE_CONTROL_PAIR.git_source_bindings',
                exact_legacy_binding_count=4,legacy_key='commit',current_expected_key='git_commit',required_fields_preserved=['path','git_blob','sha256','hash_mode'],
                all_original_git_commit_values=['78057f3e8ae7a71cd3ce53d6df741503dcac9b69']*2+['8a5743d8bf2873f7b9d18b64aa5084300be26a29']*2,no_historical_byte_mutation=True),
            user_authority=dict(source='DIRECT_USER_MESSAGE',original_user_message='continue',approved_context='exact four historical bindings'),
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,source_change_paths=sorted(self.paths),
                conditional_related_regression_test_paths=['tests/test_terminal_workflow_reliability.py'],
                conditional_final_package_only_paths=['RESULTS/'+self.binding['task_id']+'.json','RESULTS/'+self.binding['task_id']+'.md'],
                allowed_terminal_pointer_projection_only=['CENTRAL/CURRENT_STATUS.md','CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json']),
            no_new_top_level_task=True,no_second_preflight=True,no_retry_budget_reset=True,consumption={'count':0})
        self.git('read-tree',pending);self.save_json(path,grant);original=self.git('hash-object','-w',path);self.git('add',path)
        pub=self.git('commit-tree',self.git('write-tree'),'-p',pending,'-m','exact historical reader publication')
        control='ci_historical_control_binding';prefix=planner.HISTORICAL_CONTROL_PROOF
        self.state.update({control+'_grant':path,control+'_grant_blob':original,control+'_grant_consumed':'false',
            control+'_grant_publication_commit':pub,control+'_authorization_id':grant['authorization_id'],'executor_status':'ACTIVE'})
        self.git('read-tree',pub);self.save_state();self.git('add','CENTRAL/CODEX_JOB_STATE.md')
        active=self.git('commit-tree',self.git('write-tree'),'-p',pub,'-m','same-lock continue')
        self.git('update-ref','refs/heads/gpt-dispatch',active)
        self.proof.update({prefix+'_grant':path,prefix+'_original_authorization_blob':original,prefix+'_grant_publication_commit':pub,prefix+'_authorization_id':grant['authorization_id']})
        self.assertEqual(self.paths,planner.verify_ci_historical_control_binding_authority(self.root,self.plan,self.proof,require_consumed=False)['allowed_paths'])
        self.git('read-tree',observed)
        for p in self.paths:self.save(p,'exact historical reader successor\n');self.git('add',p)
        checkpoint=self.git('commit-tree',self.git('write-tree'),'-p',observed,'-m','two reader source files')
        self.git('read-tree',active)
        receipt={**grant,'consumption':dict(count=1,original_authorization_blob=original,expected_dispatch_head=active,
            main_checkpoint=checkpoint,changed_main_paths=sorted(self.paths),execution_plan_blob=self.plan_blob,
            source_before_git_blobs={p:self.git('rev-parse',observed+':'+p) for p in self.paths},
            source_after_git_blobs={p:self.git('rev-parse',checkpoint+':'+p) for p in self.paths},focused_validation=dict(status='PASS',exit_code=0))}
        self.save_json(path,receipt);consumed_blob=self.git('hash-object','-w',path)
        self.state.update({control+'_grant_blob':consumed_blob,control+'_grant_consumed':'true'});self.save_state();self.git('add',path,'CENTRAL/CODEX_JOB_STATE.md')
        consumed=self.git('commit-tree',self.git('write-tree'),'-p',active,'-m','one historical reader consumption')
        self.git('update-ref','refs/heads/gpt-dispatch',consumed)
        self.proof.update({prefix+'_consumption_commit':consumed,prefix+'_grant_blob':consumed_blob})
        result=self.verify();self.assertEqual(receipt['consumption']['source_after_git_blobs'],{p:result['replacements'][p] for p in self.paths})
        self.assertEqual(prior,json.loads(self.git('show',consumed+':'+prior_path)))
        self.git('update-ref','refs/heads/main',checkpoint)
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);clone=Path(temp.name)/'clone'
        self.git('clone','--depth=1','--single-branch','--branch','main',self.root.as_uri(),str(clone))
        self.assertEqual(result['replacements'],planner.verify_terminal_review_overlay_authority(clone,self.plan,self.proof)['replacements'])
        for key in (prefix+'_original_authorization_blob','dispatch_lock_commit',prefix+'_consumption_commit'):
            with self.subTest(key=key),self.assertRaises(planner.PlanError):
                planner.verify_terminal_review_overlay_authority(self.root,self.plan,{**self.proof,key:'f'*40})
        with self.assertRaises(planner.PlanError):planner.verify_ci_historical_control_binding_authority(self.root,self.plan,self.proof,require_consumed=False)
        self.save('tools/execution_planner.py','ungranted source\n')
        with self.assertRaises(planner.PlanError):self.verify()

    def test_foreign_identity_frozen_plan_and_failure_reason_reject(self):
        for key,value in [('task_id','foreign'),('input_blob','f'*40),('base_commit','f'*40),('executor_thread_id','foreign')]:
            with self.subTest(key=key):
                bad=copy.deepcopy(self.plan); bad['binding'][key]=value
                with self.assertRaises(planner.PlanError): planner.verify_terminal_review_overlay_authority(self.root,bad,self.proof,require_consumed=False)
        for change in ('reads','ledger','version'):
            bad=copy.deepcopy(self.plan)
            if change=='reads': bad['units'][0]['reads'].append('new science')
            elif change=='ledger': bad['ledger']['units']['R5_HELD_COST']['state']='READY'
            else: bad['version']=2
            with self.subTest(change=change),self.assertRaises(planner.PlanError):
                planner.verify_terminal_review_overlay_authority(self.root,bad,self.proof,require_consumed=False)
        bad={**self.proof,self.prefix+'_jev_failure_class':'INVALID_OUTPUT'}
        with self.assertRaises(planner.PlanError): planner.verify_terminal_review_overlay_authority(self.root,self.plan,bad,require_consumed=False)
        bad={**self.proof,'dispatch_lock_commit':'f'*40}
        with self.assertRaises(planner.PlanError): planner.verify_terminal_review_overlay_authority(self.root,self.plan,bad,require_consumed=False)

    def test_consumed_stale_and_foreign_scope_cannot_be_reused(self):
        self.state['terminal_review_overlay_grant_consumed']='true'; self.save_state()
        moved=self.commit('conflicting consumed state'); self.git('update-ref','refs/remotes/origin/gpt-dispatch',moved)
        with self.assertRaises(planner.PlanError): self.verify(require_consumed=False)
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.head)
        self.git('update-ref','refs/heads/gpt-dispatch',self.head)
        bad={**self.proof,self.prefix+'_original_authorization_blob':'f'*40}
        with self.assertRaises(planner.PlanError): planner.verify_terminal_review_overlay_authority(self.root,self.plan,bad,require_consumed=False)
        with self.assertRaises(planner.PlanError): self.verify()

    def consume_pair(self):
        parent_checkpoint=self.base
        for suffix,g,path,auth,pub,paths in [('_planner',self.integration,self.integration_path,self.integration_blob,self.integration_pub,self.paths),
                ('',self.overlay,self.overlay_path,self.overlay_blob,self.overlay_pub,self.fallback)]:
            self.git('read-tree',parent_checkpoint)
            for p in paths: self.save(p,'authorized terminal repair\n'); self.git('add','--',p)
            checkpoint=self.git('commit-tree',self.git('write-tree'),'-p',parent_checkpoint,'-m','exact two-file source checkpoint')
            before={p:self.git('rev-parse',parent_checkpoint+':'+p) for p in paths}
            after={p:self.git('rev-parse',checkpoint+':'+p) for p in paths}
            self.git('read-tree',self.head)
            receipt={**g,'consumption':dict(count=1,original_authorization_blob=auth,
                expected_dispatch_head=self.head,main_checkpoint=checkpoint,changed_main_paths=sorted(paths),
                execution_plan_blob=self.plan_blob,source_before_git_blobs=before,source_after_git_blobs=after,
                exact_main_ci=dict(status='PASS',sha=checkpoint,run_id=123))}
            self.save_json(path,receipt); consumed_blob=self.git('hash-object','-w',path)
            control='terminal_review_overlay'+('_planner' if suffix else '')
            self.state.update({control+'_grant_consumed':'true',control+'_grant_blob':consumed_blob})
            self.save_state(); self.git('add','--',path,'CENTRAL/CODEX_JOB_STATE.md')
            self.head=self.git('commit-tree',self.git('write-tree'),'-p',self.head,'-m','exact one-use consumption')
            self.proof.update({self.prefix+suffix+'_consumption_commit':self.head,self.prefix+suffix+'_grant_blob':consumed_blob})
            parent_checkpoint=checkpoint
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.head)
        self.git('update-ref','refs/heads/gpt-dispatch',self.head)
        return checkpoint

    def test_durable_pair_preserves_plan_and_projects_exact_successors(self):
        checkpoint=self.consume_pair(); original=copy.deepcopy(self.plan)
        result=self.verify(); self.assertEqual(self.paths|self.fallback,result['repair_paths'])
        self.assertEqual(self.base,result['observed_main']); self.assertEqual(original,self.plan)
        self.assertEqual(self.paths|self.fallback,set(result['replacements']))
        # Retirement preserves the published ancestry and immutable receipts.
        self.git('read-tree',checkpoint)
        terminal_path='RESULTS/OVERLAY-FIXTURE.json'
        self.save_json(terminal_path,dict(status='COMPLETE',task_id=self.binding['task_id'],
            authorized_input_blob=self.binding['input_blob'],base_commit=self.base,execution_plan=self.plan,
            frozen_v62=dict(accepted_done=42)))
        self.git('add',terminal_path)
        terminal=self.git('commit-tree',self.git('write-tree'),'-p',checkpoint,'-m','durable terminal manifest')
        self.git('read-tree',self.head)
        self.git('rm','--cached','--',self.overlay_path,self.integration_path,self.plan_path)
        self.state.update(status='COMPLETE',execution_plan_terminal_reference=terminal+':'+terminal_path+'#execution_plan')
        self.save_state(); self.git('add','CENTRAL/CODEX_JOB_STATE.md')
        retired=self.git('commit-tree',self.git('write-tree'),'-p',self.head,'-m','terminal consumed transport retirement')
        self.git('update-ref','refs/heads/gpt-dispatch',retired)
        self.assertEqual(result['replacements'],self.verify()['replacements'])

    def test_unpublished_consumption_fork_is_not_durable_authority(self):
        published=self.head; self.consume_pair()
        self.git('update-ref','refs/heads/gpt-dispatch',published)
        with self.assertRaises(planner.PlanError): self.verify()

    def test_real_depth_one_clone_recovers_exact_publication_parents(self):
        checkpoint=self.consume_pair(); self.git('update-ref','refs/heads/main',checkpoint)
        clone_temp=tempfile.TemporaryDirectory(); self.addCleanup(clone_temp.cleanup); clone=Path(clone_temp.name)/'clone'
        subprocess.run(['git','clone','--depth=1','--single-branch','--branch','main',self.root.as_uri(),str(clone)],check=True,capture_output=True)
        self.assertFalse(subprocess.run(['git','cat-file','-e',self.overlay_pub+'^{commit}'],cwd=clone,capture_output=True).returncode == 0)
        result=planner.verify_terminal_review_overlay_authority(clone,self.plan,self.proof)
        self.assertEqual(self.paths|self.fallback,result['repair_paths'])

    def test_source_drift_or_forged_consumption_and_extra_fallback_reject(self):
        self.consume_pair(); self.save('tools/jev_checkpoints.py','foreign science change\n')
        with self.assertRaises(planner.PlanError): self.verify()
        self.save('tools/jev_checkpoints.py','authorized terminal repair\n')
        bad={**self.proof,self.prefix+'_consumption_commit':self.integration_pub}
        with self.assertRaises(planner.PlanError): planner.verify_terminal_review_overlay_authority(self.root,self.plan,bad)
        # A signed-looking caller cannot widen the immutable grant's paths.
        bad={**self.proof,self.prefix+'_fallback_paths':['tools/new_runner.py']}
        with self.assertRaises(planner.PlanError): planner.verify_terminal_review_overlay_authority(self.root,self.plan,bad)


class FixedReplayCommandBindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.module = 'CODE.research.job45_held_routine_batch'
        source = self.root/'CODE/research/job45_held_routine_batch.py'
        source.parent.mkdir(parents=True); source.write_text('# existing source\n')
        self.rows = {}
        self.commands = []
        for suffix in ('COST', 'REMOVAL'):
            uid = 'R5_HELD_'+suffix
            protocol = 'RESULTS/frozen/'+suffix.lower()+'-definition.json'
            report = 'RESULTS/frozen/'+suffix.lower()+'-comparison.json'
            output = 'DATA/derived/frozen/'+suffix.lower()
            protocol_file=self.root/protocol
            protocol_file.parent.mkdir(parents=True,exist_ok=True);protocol_file.write_text('{}\n')
            self.rows[uid] = dict(unit_id=uid, goal='Fixed '+suffix+' replay', task_type='performance',
                reads=['CODE/research/job45_held_routine_batch.py', protocol], validates=[],
                mutates=[output+'/daily.csv.gz', output+'/summary.csv', report], reserved=[],
                actions=['MODEL_VALIDATE','DATA_READINESS'], inputs={}, outputs=['result'],
                side_effects=[output+'/daily.csv.gz', output+'/summary.csv', report], output_path=report)
            self.commands.append(dict(unit_id=uid,module=self.module,protocol=protocol,report=report,output=output))
        self.plan = {'binding':{'execution_checkout':self.root.as_posix()}, 'units_by_id':self.rows,
            'ledger':{'units':{}}, 'authority_envelope':{'paths':['RESULTS/frozen/**','DATA/derived/frozen/**'],
            'actions':['MODEL_VALIDATE','DATA_READINESS']}, 'hard_boundaries':[], 'reserved_decisions':[]}
        self.grant = {'command_bindings':self.commands}

    def tearDown(self): self.temp.cleanup()

    def argv(self, uid='R5_HELD_COST'):
        c = next(c for c in self.commands if c['unit_id']==uid)
        return [sys.executable,'-X','utf8','-m',c['module'],'--repo',self.root.as_posix(),
                '--protocol',c['protocol'],'--report',c['report'],'--output',c['output'],'--unit-id',uid]

    def definition(self, argv, uid='R5_HELD_COST', grant=None):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            return planner._compiled_retry_definition(self.root,self.plan,uid,argv,grant=self.grant if grant is None else grant)

    def test_exact_two_fixed_replays_bind_without_changing_plan(self):
        before=copy.deepcopy(self.plan)
        for uid in self.rows:
            try: result=self.definition(self.argv(uid),uid)
            except (TypeError,planner.PlanError) as e: self.fail('legal fixed replay rejected: '+str(e))
            self.assertEqual(self.argv(uid),result['paths']['CANONICAL_SOURCE_BOUND_ENGINE']['argv'])
            self.assertEqual(self.rows[uid]['mutates'],result['scope_paths'])
        self.assertEqual(before,self.plan)

    def test_foreign_arguments_order_extra_flags_and_shell_forms_reject(self):
        good=self.argv()
        for index,bad in [(0,'cmd.exe'),(1,'-c'),(4,'CODE.research.other'),(6,'C:/foreign'),
                          (8,'RESULTS/foreign.json'),(10,'RESULTS/other.json'),
                          (12,'DATA/derived/other'),(14,'R5_HELD_REMOVAL')]:
            with self.subTest(index=index):
                argv=good.copy();argv[index]=bad
                with self.assertRaises(planner.PlanError):self.definition(argv)
        for argv in (good+['--cost','5'],good[:7]+good[9:11]+good[7:9]+good[11:]):
            with self.assertRaises(planner.PlanError):self.definition(argv)

    def test_missing_grant_undeclared_or_redirected_source_and_foreign_mutation_reject(self):
        with self.assertRaises(planner.PlanError):self.definition(self.argv(),grant={})
        self.rows['R5_HELD_COST']['reads'].remove('CODE/research/job45_held_routine_batch.py')
        with self.assertRaises(planner.PlanError):self.definition(self.argv())
        self.rows['R5_HELD_COST']['reads'].insert(0,'CODE/research/job45_held_routine_batch.py')
        self.rows['R5_HELD_COST']['mutates'].append('DATA/derived/foreign/daily.csv.gz')
        with self.assertRaises(planner.PlanError):self.definition(self.argv())

    def test_nonempty_compiled_command_retains_exact_precedence(self):
        self.rows['R5_HELD_COST']['argv']=self.argv()
        bad=self.argv();bad[-1]='foreign'
        with self.assertRaises(planner.PlanError):self.definition(bad)

    def test_redirected_source_symlink_rejects(self):
        source=self.root/'CODE/research/job45_held_routine_batch.py'
        outside=self.root/'outside-module.py';source.rename(outside)
        try:source.symlink_to(outside)
        except OSError as e:self.skipTest('host cannot create fixture symlink: '+str(e))
        with self.assertRaises(planner.PlanError):self.definition(self.argv())


class CheckpointLineageV2Tests(unittest.TestCase):
    def setUp(self):
        class Fixture(ConsumedReplayBatchTests):
            def commit(f,message):
                if message=='baseline fixture':
                    f.save_json('CENTRAL/ACTIVE_JOB_CONTRACT.json',{'schema_version':3,'owner':'CENTRAL/ACTIVE_JOB_CONTRACT.json',
                        'active_job':'JOB4_5','mainline_job':'JOB4_5','job_status':'ACTIVE','uses_2026_outcomes':False,
                        'status':'BLOCKED','task_id':'PRIOR','current_task':{'status':'BLOCKED','task_id':'PRIOR'},
                        'base_commit':'a'*40,'last_terminal_task_id':'PRIOR','terminal_manifest':'RESULTS/prior.json',
                        'spec_reference':'CENTRAL/SPEC.md','roadmap_reference':'CENTRAL/ROADMAP.md','authorization_reference':'CENTRAL/MAINLINE_AUTHORIZATION.json'})
                    f.save_json('CENTRAL/MAINLINE_AUTHORIZATION.json',{'mainline_job':'JOB4_5','active_task_id':None,
                        'active_task_status':'BLOCKED','job4_5_authorized':True,'job5_authorized':False,'uses_2026_outcomes':False,'history':['immutable']})
                    for p in ('CENTRAL/SPEC.md','CENTRAL/ROADMAP.md'):f.save(p,(ROOT/p).read_text(encoding='utf8'))
                return super().commit(message)
        self.f=Fixture();self.f.setUp();f=self.f;b=f.plan['binding']
        f.git('read-tree',f.publication);f.git('restore','--source='+f.publication,'--worktree','--','.')
        f.state=planner.skill_router._parse_metadata(f.git('show',f.publication+':CENTRAL/CODEX_JOB_STATE.md'))
        v1path='DATA/Download/BATCH-FIXTURE/command-binding-checkpoint-lineage-authorization.json'
        f.save_json(v1path,{'task_id':b['task_id'],'consumption':{'count':0}});v1blob=f.git('hash-object','-w',v1path)
        f.state.update(command_binding_lineage_grant=v1path,command_binding_lineage_grant_blob=v1blob,
            command_binding_lineage_grant_consumed='false');f.save_state();v1pub=f.commit('original unconsumed lineage')
        f.state['executor_status']='PENDING';f.save_state();self.pending=f.commit('pending owner scope')
        self.path='DATA/Download/BATCH-FIXTURE/command-binding-checkpoint-lineage-v2-authorization.json'
        self.grant={'schema_version':1,'kind':'USER_EXPLICIT_SAME_LOCK_SUCCESSOR_REPAIR_AUTHORIZATION',
            'authorization_id':'LINEAGE_V2','task_id':b['task_id'],'input_blob':b['input_blob'],'base_commit':f.base,
            'original_lock_commit':f.lock,'executor_thread_id':b['executor_thread_id'],'execution_checkout':b['execution_checkout'],
            'target_repo':b['target_repo'],'observed_main_head':f.base,'pending_dispatch_head':self.pending,
            'current_plan':{'path':f.plan_path,'publication_commit':f.publication,'version':1,'blob':f.plan_blob,'sha256':f.plan['plan_sha256']},
            'predecessor_lineage_grant':{'path':v1path,'publication_commit':v1pub,'blob':v1blob,'authorization_id':'LINEAGE_V1','must_remain_unconsumed':True},
            'predecessor_command_grant':{'path':f.path,'publication_commit':f.publication,'blob':f.blob,'authorization_id':f.grant['authorization_id'],'must_remain_unconsumed':True},
            'user_authority':{'source':'DIRECT_USER_MESSAGE','original_user_message':'Exact two owner synchronization'},
            'one_time_bounded_repair':{'authorized':True,'max_consumptions':1,
                'pointer_checkpoint':{'required_parent':f.base,'allowed_main_paths':['CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json'],
                    'require_running_checkpoint_verifier_pass':True,'require_effective_authority_verifier_pass':True,'require_lifecycle_tests_pass':15,
                    'active_job_contract_requirement':{'outer_status':'ACTIVE','task_id':b['task_id'],'current_task_status':'RUNNING',
                        'base_commit':f.base,'input_blob':b['input_blob'],'original_lock_commit':f.lock,'plan_blob':f.plan_blob,'plan_sha256':f.plan['plan_sha256']},
                    'mainline_authorization_exact_delta':{'active_task_id':{'before':None,'after':b['task_id']},
                        'active_task_status':{'before':'BLOCKED','after':'RUNNING'},'all_other_fields':'BYTE_SEMANTICALLY_UNCHANGED'}},
                'repair_checkpoint':{'required_parent':'VERIFIED_TWO_FILE_POINTER_CHECKPOINT','allowed_main_paths':sorted(planner.RETRY_APPEND_PATHS),'preserve_before_source_from':f.base}},
            'continuation':{'same_task':True,'same_lock':True,'no_second_preflight':True,'no_retry_reset':True,'no_intermediate_user_gate':True},
            'no_new_top_level_task':True,'no_second_preflight':True,'no_retry_budget_reset':True,'consumption':{'count':0}}
        self.publish_grant()
        f.git('read-tree',f.base)
        pointer=json.loads(f.git('show',f.base+':CENTRAL/ACTIVE_JOB_CONTRACT.json'))
        pointer.update(status='ACTIVE',task_id=b['task_id'],base_commit=f.base,current_task={
            'status':'RUNNING','task_id':b['task_id'],'input_blob':b['input_blob'],'dispatch_base_commit':f.base,
            'dispatch_lock_commit':f.lock,'dispatch_input_blob':b['input_blob'],'executor_thread_id':b['executor_thread_id'],
            'execution_plan_blob':f.plan_blob,'execution_plan_sha256':f.plan['plan_sha256'],
            'execution_plan_version':'1','execution_plan_dispatch_commit':f.publication})
        auth=json.loads(f.git('show',f.base+':CENTRAL/MAINLINE_AUTHORIZATION.json'))
        auth.update(active_task_id=b['task_id'],active_task_status='RUNNING')
        f.save_json('CENTRAL/ACTIVE_JOB_CONTRACT.json',pointer);f.save_json('CENTRAL/MAINLINE_AUTHORIZATION.json',auth)
        self.pointer=self.commit_pointer();self.make_repair()

    def tearDown(self):self.f.tearDown()
    def publish_grant(self):
        f=self.f;f.git('read-tree',self.pending);f.save_json(self.path,self.grant);f.git('add','--',self.path)
        self.publication=f.git('commit-tree',f.git('write-tree'),'-p',self.pending,'-m','exact lineage V2')
    def commit_pointer(self):
        f=self.f;f.git('add','--','CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json')
        return f.git('commit-tree',f.git('write-tree'),'-p',f.base,'-m','two canonical owner checkpoint')
    def make_repair(self):
        f=self.f;f.git('read-tree',self.pointer)
        for p in planner.RETRY_APPEND_PATHS:f.save(p,'repaired fixture source\n');f.git('add','--',p)
        self.repair=f.git('commit-tree',f.git('write-tree'),'-p',self.pointer,'-m','four source repair checkpoint')
    def verify(self):
        f=self.f
        with patch.object(planner.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}):
            return planner._retry_batch_lineage(f.root,f.plan,f.grant,f.blob,self.publication,self.pointer,self.repair)
    def test_exact_two_owner_then_four_source_chain_passes(self):
        r=self.verify();self.assertEqual(self.pointer,r['pointer_checkpoint']);self.assertEqual(self.path,r['grant_path'])
    def test_additional_authorization_field_fails(self):
        f=self.f;f.git('read-tree',self.pointer)
        a=json.loads(f.git('show',self.pointer+':CENTRAL/MAINLINE_AUTHORIZATION.json'));a['job5_authorized']=True
        f.save_json('CENTRAL/MAINLINE_AUTHORIZATION.json',a);self.pointer=self.commit_pointer();self.make_repair()
        with self.assertRaisesRegex(planner.PlanError,'authorization'):self.verify()
    def test_wrong_pointer_parent_and_extra_repair_path_fail(self):
        f=self.f
        self.repair=f.git('commit-tree',f.git('rev-parse',self.repair+'^{tree}'),'-p',f.base,'-m','sibling repair')
        with self.assertRaises(planner.PlanError):self.verify()
        self.make_repair();f.git('read-tree',self.repair);f.save('extra.txt','foreign');f.git('add','extra.txt')
        self.repair=f.git('commit-tree',f.git('write-tree'),'-p',self.pointer,'-m','extra repair path')
        with self.assertRaises(planner.PlanError):self.verify()
    def test_foreign_plan_and_consumed_lineage_fail(self):
        for mutate in (lambda g:g['current_plan'].update(blob='a'*40),lambda g:g.update(consumption={'count':1})):
            original=copy.deepcopy(self.grant);mutate(self.grant);self.publish_grant()
            with self.assertRaises(planner.PlanError):self.verify()
            self.grant=original
    def test_running_verifier_rejection_is_not_ignored(self):
        f=self.f
        with patch.object(planner.skill_router,'verify_running_checkpoint',side_effect=planner.PlanError('pointer verifier STOP')):
            with self.assertRaisesRegex(planner.PlanError,'pointer verifier STOP'):
                planner._retry_batch_lineage(f.root,f.plan,f.grant,f.blob,self.publication,self.pointer,self.repair)

    def consume_lineage(self,mutate=None,*,prior_consumed=False):
        f=self.f;lineage={**self.verify(),'exact_pointer_ci':{'status':'PASS','sha':self.pointer,'run_id':122}}
        f.git('read-tree',self.publication);f.state['executor_status']='ACTIVE'
        if prior_consumed:f.state['command_binding_lineage_grant_consumed']='true'
        f.save_state()
        f.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        parent=f.git('commit-tree',f.git('write-tree'),'-p',self.publication,'-m','same lock Continue')
        f.receipt['consumption'].update(main_checkpoint=self.repair,expected_dispatch_head=parent,checkpoint_lineage=lineage,
            exact_main_ci={'status':'PASS','sha':self.repair,'run_id':123})
        lg={**copy.deepcopy(self.grant),'consumption':{'count':1,**lineage,'main_checkpoint':self.repair,
            'expected_dispatch_head':parent,'exact_main_ci':f.receipt['consumption']['exact_main_ci']}}
        if mutate:mutate(lg)
        f.git('read-tree',parent);f.save_json(self.path,lg);lineage_blob=f.git('hash-object','-w',self.path)
        f.save_json(f.path,f.receipt);consumed_blob=f.git('hash-object','-w',f.path)
        f.state.update(retry_accounting_b64=f.rg.encode(f.journal),retry_journal_append_grant_blob=consumed_blob,
            retry_journal_append_grant_consumed='true',retry_journal_append_grant_publication_commit=f.publication,
            command_binding_lineage_v2_grant=self.path,command_binding_lineage_v2_grant_blob=lineage_blob,
            command_binding_lineage_v2_grant_consumed='true',command_binding_lineage_v2_grant_publication_commit=self.publication,
            command_binding_lineage_v2_authorization_id=self.grant['authorization_id'])
        f.save_state();f.git('add','--',self.path,f.path,'CENTRAL/CODEX_JOB_STATE.md')
        consumed=f.git('commit-tree',f.git('write-tree'),'-p',parent,'-m','atomic V2 and batch')
        f.git('update-ref','refs/remotes/origin/gpt-dispatch',consumed)
        f.proof.update(retry_journal_append_consumption_commit=consumed,retry_journal_append_grant_blob=consumed_blob)

    def test_atomic_v2_receipt_verifies_preserved_v1_and_both_commands(self):
        self.consume_lineage();f=self.f
        with patch.object(planner.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}):
            self.assertEqual(planner.RETRY_APPEND_PATHS,planner._retry_append_repair(f.root,f.plan,f.proof)[2])
        self.assertEqual('false',f.state['command_binding_lineage_grant_consumed'])

    def test_unconsumed_v2_cannot_prove_consumed_command_batch(self):
        self.consume_lineage(lambda g:g['consumption'].update(count=0));f=self.f
        with patch.object(planner.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}),self.assertRaisesRegex(planner.PlanError,'atomic lineage'):
            planner._retry_append_repair(f.root,f.plan,f.proof)

    def test_science_ledger_progress_preserves_frozen_definition_and_capability(self):
        self.consume_lineage();f=self.f
        f.plan['ledger']['units']['R5_HELD_COST']={'state':'DONE','outputs':{'result':'actual fixture'}}
        with patch.object(planner.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}):
            planner._retry_append_repair(f.root,f.plan,f.proof)

    def test_consumed_v1_on_actual_parent_rejects_even_with_original_v2(self):
        self.consume_lineage(prior_consumed=True);f=self.f
        with patch.object(planner.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}),self.assertRaisesRegex(planner.PlanError,'atomic lineage'):
            planner._retry_append_repair(f.root,f.plan,f.proof)

    def test_shallow_terminal_checkout_recovers_missing_exact_pointer(self):
        f=self.f
        with tempfile.TemporaryDirectory() as td:
            remote=Path(td)/'remote.git';clone=Path(td)/'clone'
            subprocess.run(['git','init','--bare',str(remote)],check=True,capture_output=True)
            terminal=f.git('commit-tree',f.git('rev-parse',self.repair+'^{tree}'),'-p',self.repair,'-m','terminal fixture')
            f.git('push',str(remote),terminal+':refs/heads/main')
            f.git('push',str(remote),self.publication+':refs/heads/gpt-dispatch')
            subprocess.run(['git','clone','--depth=2','--branch=main',remote.as_uri(),str(clone)],check=True,capture_output=True)
            self.assertNotEqual(0,subprocess.run(['git','cat-file','-e',self.pointer],cwd=clone,capture_output=True).returncode)
            with patch.object(planner.skill_router,'verify_running_checkpoint',return_value={'status':'PASS'}):
                result=planner._retry_batch_lineage(clone,f.plan,f.grant,f.blob,self.publication,self.pointer,self.repair)
            self.assertEqual(self.pointer,result['pointer_checkpoint'])


class ConsumedReplayBatchTests(unittest.TestCase):
    def setUp(self):
        from tools import retry_guard as rg
        self.rg=rg;self.fixture=FixedReplayCommandBindingTests();self.fixture.setUp();self.root=self.fixture.root
        self.git('init','-b','main');self.git('config','user.email','fixture@example.invalid')
        self.git('config','user.name','batch fixture');self.git('config','core.autocrlf','false')
        for path in ('CENTRAL/WORKSPACE_POLICY.md','CENTRAL/SKILL_ROUTING_POLICY.json','CENTRAL/AI_RUNTIME_LEVELS.json'):
            self.save(path,(ROOT/path).read_text(encoding='utf8'))
        for path in planner.RETRY_APPEND_PATHS:self.save(path,'original fixture source\n')
        self.save('CENTRAL/CODEX_INPUT.md','immutable fixture input\n')
        self.save('DATA/Download/BATCH-FIXTURE.md','fixture ingress\n')
        self.base=self.commit('baseline fixture')
        md=metadata();md.update(task_id='BATCH-FIXTURE',task_class='research',
            dispatch_base_commit=self.base,input_blob=self.git('rev-parse','HEAD:CENTRAL/CODEX_INPUT.md'),
            execution_checkout=self.root.as_posix(),recommended_level='LEVEL_4')
        src=intent();src['authority_envelope']=self.fixture.plan['authority_envelope']
        paths=[p for row in self.fixture.rows.values() for p in row['mutates']]
        inv=dict(reads=['CODE/research/job45_held_routine_batch.py'],validations=[],mutations=paths,artifacts=[],protected_rollback=False)
        self.plan=planner.compile_plan(ROOT,md,src,inv,units=list(self.fixture.rows.values()))
        self.state={'status':'RUNNING','executor_status':'ACTIVE','task_id':md['task_id'],
            'running_input_blob':md['input_blob'],'running_main_base':self.base,
            'executor_thread_id':md['executor_thread_id'],'ingress':'DATA/Download/BATCH-FIXTURE.md'}
        self.save_state();self.lock=self.commit('original lock')
        self.plan_path='TEMPORARY/BATCH-FIXTURE/execution-plan.json';self.save_json(self.plan_path,self.plan)
        self.plan_blob=self.git('hash-object','-w',self.plan_path)
        self.state.update(execution_plan_path=self.plan_path,execution_plan_blob=self.plan_blob,
            execution_plan_version='1',execution_plan_sha256=self.plan['plan_sha256'])
        self.save_state();parent=self.commit('published plan')
        self.path='DATA/Download/BATCH-FIXTURE/authorization.json'
        b=self.plan['binding'];self.grant={**self.fixture.grant,'schema_version':1,
            'kind':'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR','authorization_id':'FIXED_BATCH',
            'task_id':b['task_id'],'current_input_blob':b['input_blob'],'running_main_base':b['base_commit'],
            'executor_thread_id':b['executor_thread_id'],'execution_checkout':b['execution_checkout'],
            'target_repo':b['target_repo'],'preserve_job':b['mainline_job'],'preserve_status':'RUNNING',
            'preserve_research_intent':True,'user_authority':{'source':'DIRECT_USER_MESSAGE','original_user_message':'Go'},
            'no_new_top_level_task':True,'no_second_preflight':True,'no_retry_budget_reset':True,
            'original_lock_commit':self.lock,'expected_dispatch_head':parent,'observed_main_head':self.base,
            'preserve_execution_plan':{'path':self.plan_path,'blob':self.plan_blob,'version':1,'sha256':self.plan['plan_sha256']},
            'one_time_bounded_repair':{'authorized':True,'max_consumptions':1,
                'allowed_main_paths':sorted(planner.RETRY_APPEND_PATHS),'allowed_control_plane_paths':['CENTRAL/CODEX_JOB_STATE.md',self.path]}}
        self.save_json(self.path,self.grant);self.blob=self.git('hash-object','-w',self.path)
        self.state.update(retry_journal_append_grant=self.path,retry_journal_append_grant_blob=self.blob,
            retry_journal_append_grant_consumed='false',retry_journal_append_authorization_id='FIXED_BATCH')
        self.save_state();self.publication=self.commit('exact batch authorization')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.publication)
        self.commands={uid:self.fixture.argv(uid) for uid in self.fixture.rows}
        binding={'task_id':b['task_id'],'input_blob':b['input_blob'],'base':b['base_commit'],
            'ingress_blob':self.git('rev-parse',self.publication+':'+self.state['ingress'])}
        entries=[]
        for uid,argv in self.commands.items():
            with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
                definition=planner._compiled_retry_definition(self.root,self.plan,uid,argv,grant=self.grant)
            entries.append({'unit':uid,'argv':argv,'definition':definition,'binding':binding,
                'plan_blob':self.plan_blob,'plan_sha256':self.plan['plan_sha256'],'unit_sha256':planner.digest(self.plan['units_by_id'][uid]),
                'authorization_blob':self.blob,'original_lock_commit':self.lock})
        self.journal=rg.initialize(binding,{e['unit']:e['definition'] for e in entries})
        self.journal['events'].append({'kind':'REGISTER_WORK_UNITS','mode':'INITIALIZE',
            'publication_commit':self.publication,'grant_publication_commit':self.publication,'bindings':entries})
        self.git('read-tree',self.base)
        for path in planner.RETRY_APPEND_PATHS:self.save(path,'repaired fixture source\n');self.git('add',path)
        self.checkpoint=self.git('commit-tree',self.git('write-tree'),'-p',self.base,'-m','four file checkpoint')
        self.git('read-tree',self.publication)
        self.receipt={**self.grant,'consumption':{'count':1,'original_authorization_blob':self.blob,
            'expected_dispatch_head':self.publication,'main_checkpoint':self.checkpoint,'changed_main_paths':sorted(planner.RETRY_APPEND_PATHS),
            'retry_journal_before_sha256':rg.digest(None),'retry_journal_registered_sha256':rg.digest(self.journal),
            'registered_units':list(self.commands),'command_bindings':[{'unit_id':u,'argv':a} for u,a in self.commands.items()],
            'execution_plan_blob':self.plan_blob,'execution_plan_sha256':self.plan['plan_sha256'],
            'exact_main_ci':{'status':'PASS','sha':self.checkpoint,'run_id':123}}}
        self.state.update(retry_journal_append_grant_consumed='true',
            retry_journal_append_grant_publication_commit=self.publication)
        self.consumption,consumed_blob=self.consume()
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.consumption)
        self.proof={'task_id':b['task_id'],'input_blob':b['input_blob'],'dispatch_base_commit':b['base_commit'],
            'executor_thread_id':b['executor_thread_id'],'dispatch_lock_commit':self.lock,
            'retry_journal_append_grant_publication_commit':self.publication,
            'retry_journal_append_original_authorization_blob':self.blob,'retry_journal_append_authorization_id':'FIXED_BATCH',
            'retry_journal_append_grant_blob':consumed_blob,'retry_journal_append_consumption_commit':self.consumption}
        self.save_json('CENTRAL/ACTIVE_JOB_CONTRACT.json',{'current_task':self.proof})

    def tearDown(self):self.fixture.tearDown()
    def git(self,*args):return subprocess.check_output(['git',*args],cwd=self.root,stderr=subprocess.PIPE).decode().strip()
    def save(self,path,text):
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
    def save_json(self,path,value):self.save(path,json.dumps(value,indent=2)+'\n')
    def save_state(self):self.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')
    def commit(self,message):self.git('add','.');self.git('commit','-m',message);return self.git('rev-parse','HEAD')
    def consume(self):
        self.git('read-tree',self.publication)
        self.save_json(self.path,self.receipt);blob=self.git('hash-object','-w',self.path)
        self.state.update(retry_accounting_b64=self.rg.encode(self.journal),retry_journal_append_grant_blob=blob)
        self.save_state();self.git('add','--',self.path,'CENTRAL/CODEX_JOB_STATE.md')
        commit=self.git('commit-tree',self.git('write-tree'),'-p',self.publication,'-m','atomic batch consumption fixture')
        return commit,blob

    def verify_command(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            return planner.verify_retry_bound_command(self.root,self.plan,'R5_HELD_COST',self.journal,self.commands['R5_HELD_COST'])

    def test_exact_consumed_batch_proves_both_missing_commands_and_scope(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            self.assertEqual(planner.RETRY_APPEND_PATHS,planner._retry_append_repair(self.root,self.plan,self.proof)[2])
            for uid,argv in self.commands.items():
                self.assertTrue(planner.verify_retry_bound_command(self.root,self.plan,uid,self.journal,argv))

    def test_foreign_command_unit_scope_and_live_journal_reject(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            bad=self.commands['R5_HELD_COST'].copy();bad[-1]='R5_HELD_REMOVAL'
            with self.assertRaises(planner.PlanError):planner.verify_retry_bound_command(self.root,self.plan,'R5_HELD_COST',self.journal,bad)
            bad_plan=copy.deepcopy(self.plan);bad_plan['units_by_id']['R5_HELD_COST']['mutates'].append('DATA/foreign.csv')
            with self.assertRaises(planner.PlanError):planner.verify_retry_bound_command(self.root,bad_plan,'R5_HELD_COST',self.journal,self.commands['R5_HELD_COST'])
            bad_journal=copy.deepcopy(self.journal);bad_journal['events']=[]
            with self.assertRaises(planner.PlanError):planner.verify_retry_bound_command(self.root,self.plan,'R5_HELD_COST',bad_journal,self.commands['R5_HELD_COST'])

    def test_partial_batch_cannot_verify_consumption(self):
        self.journal['events'][0]['bindings'].pop()
        self.proof['retry_journal_append_consumption_commit'],self.proof['retry_journal_append_grant_blob']=self.consume()
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)),self.assertRaises(planner.PlanError):
            planner._retry_append_repair(self.root,self.plan,self.proof)

    def test_missing_exact_ci_cannot_verify_consumption(self):
        self.receipt['consumption'].pop('exact_main_ci')
        self.proof['retry_journal_append_consumption_commit'],self.proof['retry_journal_append_grant_blob']=self.consume()
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.proof['retry_journal_append_consumption_commit'])
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)),self.assertRaisesRegex(planner.PlanError,'exact-main CI'):
            planner._retry_append_repair(self.root,self.plan,self.proof)

    def test_unpublished_consumption_fork_rejects(self):
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.publication)
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)),self.assertRaises(planner.PlanError):
            planner._retry_append_repair(self.root,self.plan,self.proof)

    def test_resealed_goal_acceptance_and_other_unit_cannot_replace_frozen_plan(self):
        original=self.plan
        for mutate in (lambda p:p.update(goal='Different research'),
                       lambda p:p['terminal_plan']['acceptance'].append('New acceptance'),
                       lambda p:p['units_by_id']['R5_HELD_REMOVAL'].update(goal='Different removal goal')):
            with self.subTest(mutate=mutate):
                self.plan=copy.deepcopy(original);mutate(self.plan);planner._seal(self.plan)
                with self.assertRaises(planner.PlanError):self.verify_command()
        self.plan=original

    def test_shallow_dispatch_parent_preserves_consumption_proof(self):
        self.git('read-tree',self.consumption)
        self.state['executor_note']='Ordinary same-lock activity fixture';self.save_state()
        self.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        tip=self.git('commit-tree',self.git('write-tree'),'-p',self.consumption,'-m','activity fixture')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',tip)
        (self.root/'.git/shallow').write_text(tip+'\n')
        self.assertTrue(self.verify_command())

    def test_durable_command_verification_preserves_original_interpreter_on_ci(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)),patch.object(sys,'executable','C:/CI/Python/python.exe'):
            self.assertEqual(planner.RETRY_APPEND_PATHS,planner._retry_append_repair(self.root,self.plan,self.proof)[2])
            with self.assertRaisesRegex(planner.PlanError,'bound native Python'):self.verify_command()

    def test_live_receipt_drift_rejects_an_ancestor_consumption(self):
        self.receipt['consumption']['exact_main_ci']['run_id']=456
        self.git('read-tree',self.consumption)
        self.save_json(self.path,self.receipt);blob=self.git('hash-object','-w',self.path)
        self.state['retry_journal_append_grant_blob']=blob;self.save_state()
        self.git('add','--',self.path,'CENTRAL/CODEX_JOB_STATE.md')
        moved=self.git('commit-tree',self.git('write-tree'),'-p',self.consumption,'-m','different live receipt fixture')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',moved)
        with self.assertRaises(planner.PlanError):self.verify_command()

    def test_cleared_historical_journal_stops_before_publication(self):
        historical=self.rg.initialize(self.journal['binding'],{'OLD':{
            'goal':'Previously registered task','scope_paths':['RESULTS/old.json'],
            'roots':{'cause':{'cause':'Preserved prior cause'}},'paths':{'run':{
                'mechanism':'Existing prior command','assumption':'Unchanged inputs','argv':['prior.exe'],
                'disposition':'AUTHORIZED_ACTIONABLE','unblock':'Existing grant'}}}})
        state=planner.skill_router._parse_metadata(self.git('show',self.publication+':CENTRAL/CODEX_JOB_STATE.md'))
        self.git('read-tree',self.publication);self.state=state
        self.state['retry_accounting_b64']=self.rg.encode(historical);self.save_state()
        self.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        publication=self.git('commit-tree',self.git('write-tree'),'-p',self.grant['expected_dispatch_head'],'-m','historical accounting grant fixture')
        self.state.pop('retry_accounting_b64');self.save_state();self.git('add','--','CENTRAL/CODEX_JOB_STATE.md')
        current=self.git('commit-tree',self.git('write-tree'),'-p',publication,'-m','erased historical accounting fixture')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',current)
        store=self.rg.RemoteRetryStore(self.root,self.plan['binding']['task_id'],self.plan['binding']['input_blob'],
            self.plan['binding']['executor_thread_id'],self.base);store.head=current
        original_git=store.git
        def before_transport(*args):
            if args[0] in ('fetch','worktree','push'):self.fail('invalid historical journal reached transport')
            return original_git(*args)
        with patch.object(store,'read',return_value=None),patch.object(store,'git',side_effect=before_transport):
            with self.assertRaisesRegex(self.rg.RetryError,'original journal'):
                store.register_batch(publication,publication,self.commands,self.checkpoint)

    def test_guarded_execute_uses_consumed_command_after_durable_reservation(self):
        fixture=self;uid='R5_HELD_COST';cause='SOURCE_BOUND_RESEARCH_PROTOCOL';path='CANONICAL_SOURCE_BOUND_ENGINE'
        class Store:
            repo=fixture.root
            binding=fixture.journal['binding']
            ledger=copy.deepcopy(fixture.journal)
            def read(self):return copy.deepcopy(self.ledger)
            def publish(self,before,after):
                fixture.assertEqual(self.ledger,before)
                fixture.rg.validate_transition(before,after,fixture.root)
                self.ledger=copy.deepcopy(after)
                return self.read()
        store=Store();called=[]
        def runner(argv):
            called.append(argv);self.assertEqual(self.commands[uid],argv)
            self.assertEqual('INFLIGHT',self.rg.inspect(store.read(),uid,cause,path)['state'])
            for output in self.plan['units_by_id'][uid]['mutates']:self.save(output,'fixture output\n')
            return 0,'fixture successful computation'
        row=self.plan['units_by_id'][uid]
        model,reasoning=planner.runtime_levels.routing_settings(self.root)['details'][row['runtime']['effective_profile']]
        native={'thread_id':self.plan['binding']['executor_thread_id'],'model':model,'reasoning':reasoning}
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)),patch.object(planner.runtime_levels,'native_runtime',return_value=native):
            ledger=planner.ExecutionLedger(self.plan,root=self.root)
            result=ledger.guarded_execute(uid,store,cause,path,outputs_reader=lambda:{'result':'fixture output'},runner=runner)
        self.assertEqual(0,result['exit_code']);self.assertEqual([self.commands[uid]],called)
        self.assertEqual('DONE',self.plan['ledger']['units'][uid]['state'])
        self.assertEqual(['REGISTER_WORK_UNITS','RESERVE','RESULT'],[e['kind'] for e in store.read()['events']])

    def test_done_missing_command_unit_cannot_enter_runner_or_reserve_again(self):
        from types import SimpleNamespace
        uid='R5_HELD_COST';self.plan['ledger']['units'][uid]={'state':'DONE'}
        store=SimpleNamespace(binding=self.journal['binding'],ledger=copy.deepcopy(self.journal))
        store.read=lambda:copy.deepcopy(store.ledger)
        def publish(before,after):
            self.rg.validate_transition(before,after,self.root);store.ledger=copy.deepcopy(after)
            return store.read()
        store.publish=publish;calls=[]
        def runner(argv):calls.append(argv);return 1,'unexpected second execution'
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            ledger=planner.ExecutionLedger(self.plan,root=self.root)
            with self.assertRaises(planner.PlanError):
                ledger.guarded_execute(uid,store,'SOURCE_BOUND_RESEARCH_PROTOCOL','CANONICAL_SOURCE_BOUND_ENGINE',
                    outputs_reader=lambda:{},runner=runner)
        self.assertEqual([],calls);self.assertEqual(self.journal,store.read())


def metadata():
    return {'task_id': 'PLANNER-FIXTURE', 'task_class': 'governance_repair',
            'dispatch_base_commit': 'a' * 40, 'input_blob': 'b' * 40,
            'mainline_job': 'JOB4_5', 'authority_mode': 'ACTIVE_JOB',
            'uses_2026_outcomes': 'false', 'execution_scope': 'ROADMAP_JOB',
            'executor_thread_id': 'fixture-native-thread', 'target_repo': 'WCDAI-0319/002_TW_Stock',
            'execution_checkout': str(ROOT), 'intent_schema': planner.INTENT_SCHEMA}


def intent():
    return {'goal': 'Repair a bounded governance mechanism', 'priorities': ['integrity', 'reuse'],
            'hard_boundaries': ['no research', 'no 2026'], 'acceptance': ['bounded tests PASS'],
            'reserved_decisions': ['FREEZE', 'PRODUCTION', 'HISTORY_REWRITE'],
            'authority_envelope': {'paths': ['tools/**', 'tests/**', 'RESULTS/**'],
                                   'actions': ['GOVERNANCE_SEMANTICS']}, 'dynamic_branches': {}}


def unit(name, inputs=None, mutation=None):
    return {'unit_id': name, 'goal': 'Bounded work ' + name, 'task_type': 'governance_repair',
            'reads': [], 'validates': [], 'mutates': [mutation] if mutation else [],
            'reserved': [], 'actions': ['GOVERNANCE_SEMANTICS'], 'inputs': inputs or {},
            'outputs': ['value', 'unconsumed'], 'side_effects': [mutation] if mutation else []}


def compile_units(units=None, source=None):
    rows = units or [unit('U1', mutation='tools/fixture.py')]
    inventory = {'reads': [], 'mutations': sorted({p for u in rows for p in u['mutates']}),
                 'validations': [], 'artifacts': []}
    return planner.compile_plan(ROOT, metadata(), source or intent(), inventory, units=rows,
                                adviser=lambda _: {'result': {'choice': 'CANONICAL'}, 'confidence': .8})


class RoutingAmendmentAuthorityTests(unittest.TestCase):
    def test_pending_routing_survives_published_json_round_trip(self):
        from tests.test_multiagent_conformance import compile_rows,row,facts
        plan=json.loads(json.dumps(compile_rows([row('M')],{})))
        planner.ExecutionLedger(plan).refresh_routing({'M':facts()},reason='verified recovered host')
        self.assertEqual('PASS',planner.verify_plan(plan)['status'])
        self.assertEqual('metadata-child',plan['units'][0]['runtime']['reuse_handle_or_baton_pointer'])

    def test_root_handle_cannot_masquerade_as_reused_child(self):
        from tests.test_multiagent_conformance import compile_rows,row,facts
        with self.assertRaisesRegex(ValueError,'canonical writer'):
            compile_rows([row('M')],{'M':facts('root-native')})

    def test_refining_pending_actor_cannot_rewrite_done_receipt_or_task_binding(self):
        from tests.test_multiagent_conformance import compile_rows,row,facts
        before=compile_rows([row('A'),row('B')],{})
        ledger=planner.ExecutionLedger(before)
        ledger.record_unit('A',{'result':1},runtime_profile='LUNA_MEDIUM')
        after=copy.deepcopy(before)
        planner.ExecutionLedger(after).refresh_routing({'B':facts()},reason='verified pending handle')
        for mutate in (lambda p:p['binding'].update(input_blob='c'*40),
                       lambda p:p['ledger']['units']['A']['outputs'].update(result=2),
                       lambda p:p['ledger'].update(retry_binding={'store':'replacement-owner'})):
            broken=copy.deepcopy(after);mutate(broken);planner._seal(broken)
            with self.assertRaises(ValueError):planner.validate_plan_transition(before,broken)

    def test_explicit_routing_cannot_erase_its_host_facts(self):
        from tests.test_multiagent_conformance import compile_rows,row,facts
        plan=compile_rows([row('M')],{'M':facts()})
        plan['routing_facts']={};planner._seal(plan)
        with self.assertRaisesRegex(ValueError,'routing facts'):
            planner.verify_derived_plan(ROOT,plan)


class InitialPlanRepairOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.md = {**metadata(), 'authority_mode': 'GOVERNANCE_REOPEN',
                   'reopen_from_job': 'JOB4_5'}
        self.state = {'status': 'RUNNING', 'executor_status': 'ACTIVE',
            'task_id': self.md['task_id'], 'running_input_blob': self.md['input_blob'],
            'running_main_base': self.md['dispatch_base_commit'],
            'executor_thread_id': self.md['executor_thread_id']}
        self.prior = {'task_id': 'PRIOR-TASK', 'status': 'COMPLETE',
            'mainline_job': 'JOB4_5', 'current_task': {
                'task_id': 'PRIOR-TASK', 'status': 'COMPLETE',
                'input_blob': 'c' * 40, 'dispatch_base_commit': 'd' * 40,
                'bounded_repair_grant_publication_commit': 'e' * 40,
                'w14_review_terminal_reference_grant_publication_commit': 'f' * 40,
                'w14_review_terminal_reference_grant': 'DATA/Download/PRIOR-TASK/old.json'}}

    def proof(self, pointer=None, md=None, state=None):
        with patch.object(planner, '_git', return_value=json.dumps(self.prior)):
            return planner._publication_repair_proof(ROOT, md or self.md,
                state or self.state, pointer or self.prior)

    def same(self):
        pointer = copy.deepcopy(self.prior)
        pointer['task_id'] = self.md['task_id']
        pointer['current_task'].update(task_id=self.md['task_id'],
            input_blob=self.md['input_blob'], dispatch_base_commit=self.md['dispatch_base_commit'])
        return pointer

    def test_new_first_plan_does_not_consume_prior_complete_grants(self):
        original = copy.deepcopy(self.prior)
        self.assertEqual({}, self.proof())
        self.assertEqual(original, self.prior)
        # Legacy contracts without a repair proof retain their existing path.
        legacy = {'status': 'COMPLETE', 'mainline_job': 'JOB4_5'}
        with patch.object(planner, '_git', return_value=json.dumps(legacy)):
            self.assertEqual({}, planner._publication_repair_proof(ROOT, self.md, self.state, legacy))

    def test_same_task_proof_is_preserved_and_actual_chain_still_rejects(self):
        current = self.same()
        proof = self.proof(current)
        self.assertEqual(current['current_task'], proof)
        with self.assertRaisesRegex(planner.PlanError, 'terminal reference grant ingress owner mismatch'):
            planner._bounded_repair_scope(ROOT, compile_units(), proof)

    def test_same_task_wrong_input_rejects(self):
        current = self.same()
        current['current_task']['input_blob'] = '0' * 40
        with self.assertRaisesRegex(planner.PlanError, 'same-task repair proof binding mismatch'):
            self.proof(current)

    def test_same_task_wrong_base_rejects(self):
        current = self.same()
        current['current_task']['dispatch_base_commit'] = '0' * 40
        with self.assertRaisesRegex(planner.PlanError, 'same-task repair proof binding mismatch'):
            self.proof(current)

    def test_prior_terminal_base_drift_rejects(self):
        changed = copy.deepcopy(self.prior)
        changed['extra'] = 'unexplained'
        with self.assertRaisesRegex(planner.PlanError, 'immutable task base'):
            self.proof(changed)

    def test_nonterminal_or_ambiguous_prior_rejects(self):
        for changes in ({'status': 'ACTIVE'}, {'task_id': 'FOREIGN'},
                        {'current_task': {**self.prior['current_task'], 'status': 'FAILED'}}):
            with self.subTest(changes=changes), self.assertRaises(planner.PlanError):
                self.proof({**self.prior, **changes})

    def test_foreign_noninitial_or_nonreopen_pointer_rejects(self):
        with self.assertRaises(planner.PlanError):
            self.proof(state={**self.state, 'execution_plan_path': 'TEMPORARY/current.json'})
        with self.assertRaises(planner.PlanError):
            self.proof(md={**self.md, 'authority_mode': 'ACTIVE_JOB'})

    def test_wrong_job_rejects(self):
        with self.assertRaises(planner.PlanError):
            self.proof({**self.prior, 'mainline_job': 'JOB5'})


class InitialTransitionPlanRepairOwnershipTests(unittest.TestCase):
    setUp = InitialPlanRepairOwnershipTests.setUp
    proof = InitialPlanRepairOwnershipTests.proof

    def transition(self):
        return {**self.md, 'authority_mode': 'GOVERNANCE_TRANSITION',
                'transition_from_job': 'JOB4_5', 'transition_to_job': 'JOB5',
                'mainline_job': 'JOB5'}

    def test_transition_first_plan_discards_prior_terminal_grants(self):
        before = copy.deepcopy(self.prior)
        self.assertEqual({}, self.proof(md=self.transition()))
        self.assertEqual(before, self.prior)

    def test_missing_wrong_or_same_transition_jobs_reject(self):
        md = self.transition()
        for field, value in [('transition_from_job', None), ('transition_to_job', None),
                             ('transition_from_job', 'JOB4'), ('transition_to_job', 'JOB6'),
                             ('transition_from_job', 'JOB5')]:
            with self.subTest(field=field, value=value), self.assertRaises(planner.PlanError):
                self.proof(md={**md, field: value})
        for field in ('transition_from_job', 'transition_to_job'):
            missing = dict(md); del missing[field]
            with self.subTest(missing=field), self.assertRaises(planner.PlanError):
                self.proof(md=missing)

    def test_plan_transport_present_rejects_both_modes(self):
        for md in (self.md, self.transition()):
            for field in ('execution_plan_path', 'execution_plan_blob'):
                with self.subTest(mode=md['authority_mode'], field=field), self.assertRaises(planner.PlanError):
                    self.proof(md=md, state={**self.state, field: ''})

    def test_foreign_legacy_nonterminal_or_pointer_drift_rejects(self):
        for legacy in ({'status': 'ACTIVE', 'mainline_job': 'JOB4_5'},
                       {'status': 'COMPLETE', 'mainline_job': 'JOB4_5'}):
            with self.subTest(legacy=legacy), self.assertRaises(planner.PlanError):
                self.proof(legacy)

    def test_foreign_lock_binding_and_inactive_executor_reject(self):
        for field, value in [('task_id', 'FOREIGN'), ('running_input_blob', '0' * 40),
                             ('running_main_base', '0' * 40), ('executor_thread_id', 'FOREIGN'),
                             ('executor_status', 'PENDING'), ('status', 'READY')]:
            with self.subTest(field=field), self.assertRaises(planner.PlanError):
                self.proof(md=self.transition(), state={**self.state, field: value})

    def test_transition_prior_status_and_immutable_base_remain_guarded(self):
        for changes in ({'status': 'ACTIVE'}, {'task_id': 'FOREIGN'},
                        {'current_task': {**self.prior['current_task'], 'status': 'FAILED'}},
                        {'extra': 'unexplained'}):
            with self.subTest(changes=changes), self.assertRaises(planner.PlanError):
                self.proof({**self.prior, **changes}, md=self.transition())


class PlannerBootstrapRepairScopeTests(unittest.TestCase):
    """Real Git grant/activation/consumption and exact two-source checkpoint."""
    prefix = 'planner_transition_bootstrap_repair'
    paths = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.DEVNULL).decode('utf8').strip()

    def save(self, path, value):
        full = self.root / path; full.parent.mkdir(parents=True, exist_ok=True)
        full.write_bytes((json.dumps(value, sort_keys=True) if isinstance(value, dict) else value).encode('utf8'))

    def commit(self, message):
        self.git('add', '.'); self.git('commit', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def save_state(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md', '\n'.join(k + ': ' + v for k, v in self.state.items()) + '\n')

    def create_lock(self):
        return self.commit('original lock')

    def create_activation(self):
        return self.commit('coordinator activation')

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init'); self.git('config', 'user.name', 'Fixture'); self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'core.autocrlf', 'false')
        for p in self.paths: self.save(p, 'before\n')
        if getattr(self, 'include_terminal_policy', False):
            self.save('CENTRAL/SKILL_ROUTING_POLICY.json',
                      (ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf8'))
        base = self.commit('original main')
        self.save('CENTRAL/CODEX_INPUT.md', getattr(self, 'source_input_text', 'original thin intent\n'))
        input_blob = self.git('hash-object', 'CENTRAL/CODEX_INPUT.md')
        self.binding = {'task_id': 'BOOTSTRAP-FIXTURE', 'input_blob': input_blob, 'base_commit': base,
            'executor_thread_id': 'native-original', 'execution_checkout': str(self.root),
            'target_repo': 'owner/repo', 'mainline_job': 'JOB4_5'}
        self.state = {'status': 'RUNNING', 'executor_status': 'ACTIVE',
            'task_id': self.binding['task_id'], 'running_input_blob': input_blob,
            'running_main_base': base, 'dispatch_base_commit': base,
            'executor_thread_id': self.binding['executor_thread_id'],
            'execution_checkout': str(self.root), 'target_repo': 'owner/repo', 'mainline_job': 'JOB4_5'}
        self.save_state(); self.lock = self.create_lock()
        self.state['executor_status'] = 'PENDING'; self.save_state(); pending = self.commit('pending decision')
        self.path = 'DATA/Download/' + self.binding['task_id'] + '/planner-transition-bootstrap-repair-authorization.json'
        self.grant = {'schema_version': 1, 'kind': 'USER_EXPLICIT_SAME_LOCK_PLANNER_BLOCKER_REPAIR',
            'authorization_id': 'BOOTSTRAP-ONE', 'task_id': self.binding['task_id'],
            'current_input_blob': input_blob, 'running_main_base': base, 'expected_dispatch_head': pending,
            'executor_thread_id': self.binding['executor_thread_id'], 'execution_checkout': str(self.root),
            'target_repo': 'owner/repo', 'preserve_status': 'RUNNING', 'preserve_task_id': True,
            'preserve_job': 'JOB4_5', 'preserve_research_intent': True, 'planner_plan_published': False,
            'original_lock_commit': self.lock, 'proposed_patch_sha256': 'a' * 64,
            'user_authority': {'source': 'DIRECT_USER_MESSAGE', 'original_user_message': 'Go'},
            'one_time_pre_plan_repair': {'authorized': True, 'max_consumptions': 1,
                'allowed_main_paths': sorted(self.paths), 'required_repairs': ['shared terminal boundary']},
            'no_new_top_level_task': True, 'no_second_preflight': True, 'no_retry_budget_reset': True}
        self.save(self.path, self.grant); self.publication = self.commit('coordinator grant')
        self.auth = self.git('rev-parse', self.publication + ':' + self.path)
        self.state['executor_status'] = 'ACTIVE'
        self.state.update({self.prefix + suffix: value for suffix, value in {
            '_grant': self.path, '_grant_blob': self.auth, '_authorization_id': 'BOOTSTRAP-ONE',
            '_grant_consumed': 'false', '_original_lock_commit': self.lock, '_prior_base': base,
            '_prior_input_blob': input_blob, '_proposed_patch_sha256': 'a' * 64,
            '_grant_publication_commit': self.publication}.items()})
        self.save_state(); self.activation = self.create_activation()
        self.git('checkout', '--detach', base)
        for p in self.paths: self.save(p, 'after\n')
        self.checkpoint = self.commit('exact source repair')
        before = {p: self.git('rev-parse', base + ':' + p) for p in self.paths}
        after = {p: self.git('rev-parse', self.checkpoint + ':' + p) for p in self.paths}
        raw_diff = planner._planner_bootstrap_source_delta(self.root, base, self.checkpoint)
        self.receipt = {**copy.deepcopy(self.grant), 'consumption': {
            'count': 1, 'original_authorization_blob': self.auth, 'original_lock_commit': self.lock,
            'expected_dispatch_head': self.activation, 'main_checkpoint': self.checkpoint,
            'reported_proposed_patch_sha256': 'a' * 64,
            'source_delta_sha256': hashlib.sha256(raw_diff).hexdigest(), 'source_delta_hash_mode': 'GIT_DIFF_BINARY_RAW_V1',
            'changed_main_paths': sorted(self.paths), 'source_before_git_blobs': before, 'source_after_git_blobs': after}}
        self.republish()

    def republish(self):
        self.git('checkout', '--detach', self.activation)
        self.save(self.path, self.receipt)
        self.state.update({self.prefix + suffix: value for suffix, value in {
            '_grant_blob': self.git('hash-object', self.path), '_grant_consumed': 'true',
            '_original_authorization_blob': self.auth, '_checkpoint': self.checkpoint,
            '_consumption_parent': self.activation}.items()})
        self.save_state(); self.consumption = self.commit('one-use consumption')
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.consumption)
        self.proof = {**self.state, self.prefix + '_consumption_commit': self.consumption,
                      'dispatch_lock_commit': self.lock}
        self.git('checkout', '--detach', self.checkpoint)

    def verify(self, proof=None):
        return planner._planner_bootstrap_repair_scope(self.root, self.binding, proof or self.proof)

    def test_exact_consumed_two_file_repair_passes_without_research_scope(self):
        before = copy.deepcopy(self.binding)
        self.assertEqual(self.paths, self.verify())
        self.assertEqual(before, self.binding)

    def test_activity_note_before_grant_binding_preserves_exact_authority(self):
        def activate_after_note():
            intended = copy.deepcopy(self.state)
            prior = planner.skill_router._parse_metadata(self.git('show', self.publication + ':CENTRAL/CODEX_JOB_STATE.md'))
            self.state = {**prior, 'executor_note': 'manual do job resumes the same approved lock'}
            self.save_state(); self.commit('same-lock entry note')
            self.state = intended; self.save_state()
            return self.commit('original executor binds grant')
        with patch.object(self, 'create_activation', side_effect=activate_after_note):
            self.setUp()
        self.assertEqual(self.paths, self.verify())

    def published_source_successor(self, *, terminal_policy=False):
        self.include_terminal_policy = terminal_policy
        self.source_input_text = '```execution-intent\n' + json.dumps(intent()) + '\n```\n'
        self.setUp()
        md = {**metadata(), **{'task_id': self.binding['task_id'],
            'dispatch_base_commit': self.binding['base_commit'], 'input_blob': self.binding['input_blob'],
            'executor_thread_id': self.binding['executor_thread_id'],
            'execution_checkout': self.binding['execution_checkout'], 'target_repo': self.binding['target_repo']}}
        row = unit('REPAIR'); row['mutates'] = row['side_effects'] = sorted(self.paths)
        plan = planner.compile_plan(ROOT, md, intent(),
            {'reads': [], 'mutations': sorted(self.paths), 'validations': [], 'artifacts': []}, units=[row])
        self.git('checkout', '--detach', self.consumption)
        relative = 'TEMPORARY/' + self.binding['task_id'] + '/execution-plan.json'
        self.save(relative, plan)
        self.state.update(execution_plan_path=relative, execution_plan_blob=self.git('hash-object', relative),
            execution_plan_version='1', execution_plan_sha256=plan['plan_sha256'])
        self.save_state(); publication = self.commit('first real published plan')
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', publication)
        self.proof.update({k:v for k,v in self.state.items() if k.startswith('execution_plan_')})
        self.git('checkout', '--detach', self.checkpoint)
        self.save('tools/execution_planner.py', 'planned successor source\n')
        return self.commit('source change inside published unit')

    def test_published_plan_allows_its_own_committed_source_successor_only(self):
        successor = self.published_source_successor()
        self.assertEqual(self.paths, self.verify())
        self.save('MODEL/foreign.json', '{}'); self.commit('unplanned source scope')
        with self.assertRaises(planner.PlanError): self.verify()
        self.git('checkout', '--detach', successor)
        with self.assertRaises(planner.PlanError):
            self.verify({**self.proof, 'execution_plan_blob': '0'*40})
        self.save('tools/execution_planner.py', 'unstaged source drift\n')
        with self.assertRaises(planner.PlanError): self.verify()

    def test_planned_source_successor_preserves_existing_terminal_lifecycle_owner(self):
        self.published_source_successor(terminal_policy=True)
        self.save('CENTRAL/ARCHITECTURE_REVIEW_STATE.json', '{}')
        self.commit('existing delegated terminal lifecycle')
        self.assertEqual(self.paths, self.verify())
        self.save('MODEL/foreign.json', '{}'); self.commit('not a delegated lifecycle path')
        with self.assertRaisesRegex(planner.PlanError, 'exceeded exact scope'): self.verify()

    def test_planned_source_successor_uses_raw_single_parent_shallow_ancestry(self):
        successor = self.published_source_successor()
        (self.root / '.git/shallow').write_text(successor + '\n', encoding='utf8')
        self.assertEqual('true', self.git('rev-parse', '--is-shallow-repository'))
        self.assertEqual(self.paths, self.verify())

    def test_shallow_control_and_source_objects_keep_exact_parent_verification(self):
        pending = self.grant['expected_dispatch_head']
        (self.root / '.git/shallow').write_text('\n'.join([
            self.consumption, self.activation, self.publication, pending, self.lock, self.checkpoint]) + '\n')
        self.assertEqual('true', self.git('rev-parse', '--is-shallow-repository'))
        self.assertEqual(self.paths, self.verify())
        sibling = self.git('commit-tree', self.consumption + '^{tree}', '-p', self.activation,
                           '-m', 'unpublished shallow sibling')
        with self.assertRaisesRegex(planner.PlanError, 'NOT_DURABLE'):
            self.verify({**self.proof, self.prefix + '_consumption_commit': sibling})

    def test_fresh_shallow_checkout_fetches_only_exact_control_parents(self):
        self.git('branch', 'repair', self.checkpoint)
        self.git('branch', 'gpt-dispatch', self.consumption)
        clone_temp = tempfile.TemporaryDirectory(); self.addCleanup(clone_temp.cleanup)
        clone = Path(clone_temp.name) / 'checkout'
        subprocess.run(['git', 'clone', '--depth=1', '--branch', 'repair', self.root.as_uri(), str(clone)],
                       check=True, capture_output=True)
        subprocess.run(['git', 'fetch', '--depth=1', 'origin',
                        'gpt-dispatch:refs/remotes/origin/gpt-dispatch'], cwd=clone, check=True, capture_output=True)
        self.assertNotEqual(0, subprocess.run(['git', 'cat-file', '-e', self.lock + '^{commit}'],
                                            cwd=clone, capture_output=True).returncode)
        self.assertEqual(self.paths, planner._planner_bootstrap_repair_scope(clone, self.binding, self.proof))
        self.assertEqual(self.checkpoint, subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=clone).decode().strip())

    def test_commit_message_parent_text_is_not_a_parent_header(self):
        self.checkpoint = self.git('commit-tree', self.checkpoint + '^{tree}', '-p', self.binding['base_commit'],
                                   '-m', 'repair\n\nparent ' + '0' * 40)
        self.receipt['consumption']['main_checkpoint'] = self.checkpoint
        self.republish()
        self.assertEqual(self.paths, self.verify())

    def test_shallow_successor_resolves_original_consumption_without_history_log(self):
        self.git('checkout', '--detach', self.consumption)
        self.state['executor_note'] = 'same-lock later activity'; self.save_state()
        successor = self.commit('later activity')
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', successor)
        self.git('checkout', '--detach', self.checkpoint)
        (self.root / '.git/shallow').write_text(successor + '\n')
        proof = dict(self.proof); del proof[self.prefix + '_consumption_commit']
        self.assertEqual(self.paths, self.verify(proof))

    def test_no_grant_has_no_exception_and_unconsumed_grant_rejects(self):
        self.assertEqual(set(), planner._planner_bootstrap_repair_scope(self.root, self.binding, {}))
        with self.assertRaises(planner.PlanError):
            self.verify({**self.proof, self.prefix + '_grant_consumed': 'false'})

    def test_replayed_boolean_or_wrong_proposal_consumption_rejects(self):
        for field, value in [('count', 2), ('count', True), ('reported_proposed_patch_sha256', 'b' * 64),
                             ('original_authorization_blob', '0' * 40), ('original_lock_commit', '0' * 40)]:
            original = copy.deepcopy(self.receipt)
            self.receipt['consumption'][field] = value; self.republish()
            with self.subTest(field=field), self.assertRaises(planner.PlanError): self.verify()
            self.receipt = original

    def test_foreign_task_base_input_owner_or_blob_rejects(self):
        for key, value in [('task_id', 'FOREIGN'), ('input_blob', '0' * 40), ('base_commit', '0' * 40),
                           ('executor_thread_id', 'foreign'), ('execution_checkout', 'foreign'),
                           ('target_repo', 'foreign'), ('mainline_job', 'JOB5')]:
            with self.subTest(key=key), self.assertRaises(planner.PlanError):
                planner._planner_bootstrap_repair_scope(self.root, {**self.binding, key: value}, self.proof)
        with self.assertRaises(planner.PlanError): self.verify({**self.proof, self.prefix + '_grant_blob': '0' * 40})

    def test_authority_extra_path_or_source_proof_mutation_rejects(self):
        for mutate in (lambda r: r.update(preserve_research_intent=False),
                       lambda r: r['one_time_pre_plan_repair']['allowed_main_paths'].append('tools/extra.py'),
                       lambda r: r['consumption']['changed_main_paths'].append('tools/extra.py'),
                       lambda r: r['consumption'].update(source_delta_sha256='0' * 64),
                       lambda r: r['consumption']['source_after_git_blobs'].update({'tools/execution_planner.py': '0' * 40}),
                       lambda r: r['consumption'].update(expected_dispatch_head=self.publication)):
            original = copy.deepcopy(self.receipt); mutate(self.receipt); self.republish()
            with self.subTest(mutate=mutate), self.assertRaises(planner.PlanError): self.verify()
            self.receipt = original

    def test_physical_index_and_symlink_drift_rejects(self):
        p = 'tools/execution_planner.py'
        self.save(p, 'unapproved after consumption\n')
        with self.assertRaises(planner.PlanError): self.verify()
        self.git('add', p); self.save(p, 'after\n')
        with self.assertRaises(planner.PlanError): self.verify()
        self.git('reset', 'HEAD', '--', p)
        with patch.object(Path, 'is_symlink', return_value=True), self.assertRaises(planner.PlanError): self.verify()

    def test_consumption_cannot_reset_retry_or_publish_plan(self):
        for field, value in [('retry_accounting_b64', 'reset'), ('execution_plan_path', 'TEMPORARY/foreign.json')]:
            self.state[field] = value; self.republish()
            with self.subTest(field=field), self.assertRaises(planner.PlanError): self.verify()
            del self.state[field]

    def test_sibling_consumption_is_not_authoritative_publication(self):
        sibling = self.git('commit-tree', self.consumption + '^{tree}', '-p', self.activation, '-m', 'unpublished sibling')
        with self.assertRaises(planner.PlanError):
            self.verify({**self.proof, self.prefix + '_consumption_commit': sibling})

    def test_unpublished_candidate_checks_source_before_durability_failure(self):
        sibling = self.git('commit-tree', self.consumption + '^{tree}', '-p', self.activation, '-m', 'unpublished candidate')
        self.save('tools/execution_planner.py', 'unapproved executable code\n')
        with self.assertRaisesRegex(planner.PlanError, 'physical|transform'):
            self.verify({**self.proof, self.prefix + '_consumption_commit': sibling})

    def test_disconnected_lock_and_activation_reject(self):
        def disconnected_lock():
            normal = self.commit('normal lock')
            return self.git('commit-tree', normal + '^{tree}', '-m', 'disconnected lock')
        def sibling_activation():
            normal = self.commit('normal activation')
            return self.git('commit-tree', normal + '^{tree}', '-p', self.publication + '^', '-m', 'sibling activation')
        for method, substitute in [('create_lock', disconnected_lock), ('create_activation', sibling_activation)]:
            with self.subTest(method=method), patch.object(self, method, side_effect=substitute):
                self.setUp()
                with self.assertRaises(planner.PlanError): self.verify()

    def test_clean_filter_cannot_hide_physical_source_drift(self):
        relative = 'tools/execution_planner.py'
        self.save('.git/fixture-clean.py', "import sys\nsys.stdin.read()\nsys.stdout.buffer.write(b'after\\n')\n")
        executable = sys.executable.replace('\\', '/')
        script = str(self.root / '.git/fixture-clean.py').replace('\\', '/')
        self.git('config', 'filter.bootstrap.clean', '"' + executable + '" "' + script + '"')
        self.save('.git/info/attributes', relative + ' filter=bootstrap\n')
        self.save(relative, 'unapproved executable code\n')
        self.assertEqual(self.receipt['consumption']['source_after_git_blobs'][relative],
                         self.git('hash-object', '--path=' + relative, relative))
        with self.assertRaisesRegex(planner.PlanError, 'physical|transform'): self.verify()

    def test_diff_receipt_is_independent_of_presentation_configuration(self):
        for field, value in [('diff.context', '0'), ('diff.mnemonicPrefix', 'true'),
                             ('color.ui', 'always'), ('diff.algorithm', 'histogram')]:
            self.git('config', field, value)
        self.assertEqual(self.paths, self.verify())

    def test_separated_hunks_ignore_interhunk_configuration(self):
        p = 'tools/execution_planner.py'
        original = 'before_first\n\n' + ''.join('unchanged_' + str(i) + '\n' for i in range(20)) + '\nbefore_last\n'
        self.save(p, original); base = self.commit('separated-hunk base')
        self.save(p, original.replace('before_first', 'after_first').replace('before_last', 'after_last'))
        checkpoint = self.commit('separated-hunk repair')
        expected = planner._planner_bootstrap_source_delta(self.root, base, checkpoint)
        self.assertGreaterEqual(expected.count(b'@@'), 4)
        self.git('config', 'diff.interHunkContext', '1000')
        self.git('config', 'diff.suppressBlankEmpty', 'true')
        self.assertEqual(expected, planner._planner_bootstrap_source_delta(self.root, base, checkpoint))


class GovernanceActionCompatibilityTests(unittest.TestCase):
    """A consumed exact grant interprets descriptions without changing intent/policy."""
    def setUp(self):
        self.md = {**metadata(), 'task_id': 'GOV-DISPATCH-LEAN-20261021'}
        self.source = intent()
        self.source['authority_envelope']['actions'] += ['PLANNER_RUNTIME_ROUTING',
            'TERMINAL_LIFECYCLE', 'DOCUMENTATION_DEDUP', 'BOUNDED_VALIDATION']
        self.input_text = '```execution-intent\n' + json.dumps(self.source) + '\n```\n'
        paths = ['tools/execution_planner.py', 'tests/test_execution_planner.py']
        proposal = {'schema_version': 1, 'kind': 'BOUNDED_PRE_PLAN_COMPATIBILITY_PATCH_PROPOSAL',
            'task_id': self.md['task_id'], 'input_blob': self.md['input_blob'],
            'base_commit': self.md['dispatch_base_commit'], 'original_lock_commit': 'c'*40,
            'allowed_main_paths': paths, 'required_repairs': ['exact two-file compatibility'],
            'compatibility_actions': self.source['authority_envelope']['actions'][1:],
            'canonical_action': 'GOVERNANCE_SEMANTICS'}
        self.grant = {'authorization_id': 'GOVLEAN1021_UNKNOWN_AUTHORITY_ACTION_PREPLAN_20261021',
            'task_id': self.md['task_id'], 'current_input_blob': self.md['input_blob'],
            'running_main_base': self.md['dispatch_base_commit'],
            'executor_thread_id': self.md['executor_thread_id'], 'execution_checkout': self.md['execution_checkout'],
            'target_repo': self.md['target_repo'], 'preserve_job': self.md['mainline_job'],
            'original_lock_commit': 'c'*40, 'proposed_patch': proposal,
            'proposed_patch_sha256': planner.digest(proposal),
            'proposed_patch_hash_mode': 'CANONICAL_JSON_UTF8_SORT_KEYS_V1',
            'one_time_pre_plan_repair': {'allowed_main_paths': paths, 'required_repairs': proposal['required_repairs']}}
        self.proof = {'planner_transition_bootstrap_repair_grant_publication_commit': 'd'*40,
            'planner_transition_bootstrap_repair_original_lock_commit': self.grant['original_lock_commit'],
            'planner_transition_bootstrap_repair_grant_consumed': 'true'}

    def compile(self, md=None, source=None, grant=None, proof=None, scope=None, automatic=False):
        text = self.input_text; chosen_grant = self.grant if grant is None else grant
        chosen_proof = self.proof if proof is None else proof
        def objects(root, *args):
            if args[0] == 'show' and args[1].endswith(':CENTRAL/CODEX_JOB_STATE.md'):
                return '\n'.join(k + ': ' + v for k, v in chosen_proof.items())
            if args[0] == 'show' and args[1].endswith('planner-transition-bootstrap-repair-authorization.json'):
                return json.dumps(chosen_grant)
            if args[:2] == ('cat-file', 'blob'):
                return text
            return subprocess.check_output(['git', *args], cwd=root).decode().strip()
        inventory = {'reads': [], 'mutations': ['tools/execution_planner.py'], 'validations': [], 'artifacts': []}
        rows = [unit('IMPLEMENT', mutation='tools/execution_planner.py')]
        with patch.object(planner, '_git', side_effect=objects), patch.object(planner,
                '_planner_bootstrap_repair_scope', return_value=self.grant['one_time_pre_plan_repair']['allowed_main_paths'] if scope is None else scope):
            return planner.compile_plan(ROOT, md or self.md, source or self.source, inventory,
                                        units=None if automatic else rows)

    def test_exact_authorized_descriptions_preserve_original_intent_and_owner(self):
        original = copy.deepcopy(self.source); policy = planner._policy(ROOT)
        result = self.compile()
        self.assertEqual(original, self.source)
        self.assertEqual(original['authority_envelope'], result['authority_envelope'])
        self.assertEqual(planner.digest(original), result['binding']['intent_sha256'])
        self.assertEqual(['GOVERNANCE_SEMANTICS'], result['units'][0]['actions'])
        self.assertIn('SKILLS/rule_audit/SKILL.md', result['units'][0]['skills'])
        self.assertEqual(policy, planner._policy(ROOT))
        automatic = self.compile(automatic=True)
        self.assertEqual(['GOVERNANCE_SEMANTICS'], automatic['units'][0]['actions'])

    def test_foreign_task_input_base_writer_checkout_and_job_reject(self):
        for key, value in [('task_id', 'FOREIGN'), ('input_blob', 'f'*40),
                ('dispatch_base_commit', 'f'*40), ('executor_thread_id', 'foreign'),
                ('execution_checkout', 'C:/foreign'), ('target_repo', 'foreign/repo'), ('mainline_job', 'JOB5')]:
            with self.subTest(key=key), self.assertRaises(planner.PlanError):
                self.compile(md={**self.md, key: value})

    def test_missing_consumption_foreign_lock_unknown_action_or_changed_intent_reject(self):
        bad = copy.deepcopy(self.source); bad['authority_envelope']['actions'].append('UNRECOGNIZED')
        with self.assertRaises(planner.PlanError): self.compile(source=bad)
        bad = copy.deepcopy(self.source); bad['authority_envelope']['paths'].append('MODEL/**')
        with self.assertRaises(planner.PlanError): self.compile(source=bad)
        bad = copy.deepcopy(self.source); bad['goal'] = 'changed research'
        with self.assertRaises(planner.PlanError): self.compile(source=bad)
        with self.assertRaises(planner.PlanError): self.compile(scope=[])
        for field, value in [('planner_transition_bootstrap_repair_grant_consumed', 'false'),
                ('planner_transition_bootstrap_repair_original_lock_commit', 'f'*40)]:
            with self.subTest(field=field), self.assertRaises(planner.PlanError):
                self.compile(proof={**self.proof, field: value})

    def test_proposal_digest_aliases_and_2026_cannot_be_substituted(self):
        for field, value in [('canonical_action', 'MODEL_SEMANTIC_CHANGE'),
                ('compatibility_actions', ['UNRECOGNIZED'])]:
            bad = copy.deepcopy(self.grant); bad['proposed_patch'][field] = value
            with self.subTest(field=field), self.assertRaises(planner.PlanError):
                self.compile(grant=bad)
        with self.assertRaises(planner.PlanError):
            self.compile(md={**self.md, 'uses_2026_outcomes': 'true'})


class ResearchPlannerCompatibilityTests(unittest.TestCase):
    def research_fixture(self):
        md = {**metadata(), 'task_class': 'research', 'mainline_job': 'JOB4',
              'recommended_level': 'LEVEL_4'}
        source = intent()
        source['hard_boundaries'] = ['2017-2025 only; 2026 sealed']
        source['authority_envelope'] = {
            'paths': ['RESULTS/**', 'MODEL/**', 'CENTRAL/OPEN_PROBLEMS.md'],
            'actions': ['MODEL_VALIDATE']}
        rows = []
        for name, kind, path in [
            ('R', 'research', 'RESULTS/research.json'),
            ('O', 'optimize', 'RESULTS/candidate.json'),
            ('V', 'validation', 'RESULTS/validation.json'),
            ('B', 'documentation', 'CENTRAL/OPEN_PROBLEMS.md')]:
            row = unit(name, mutation=path)
            row.update(task_type=kind, actions=[])
            rows.append(row)
        return md, source, rows

    def compile_research(self, rows=None, source=None, md=None):
        default_md, default_source, default_rows = self.research_fixture()
        rows = rows or default_rows
        return planner.compile_plan(ROOT, md or default_md, source or default_source,
            {'reads': [], 'validations': [], 'artifacts': [],
             'mutations': sorted(p for row in rows for p in row['mutates'])},
            units=rows, adviser=lambda _: {'result': {'choice': 'CANONICAL'}, 'confidence': .8})

    def test_research_outer_compiles_research_optimize_validation_and_bookkeeping(self):
        try:
            plan = self.compile_research()
        except ValueError as exc:
            self.fail('Legitimate mixed research task cannot compile: ' + str(exc))
        self.assertEqual('research', plan['binding']['task_class'])
        self.assertEqual(['research', 'optimize', 'validation', 'documentation'],
                         [row['task_type'] for row in plan['units']])
        runtime_types = [row['runtime']['task_type'] for row in plan['units']]
        self.assertNotEqual([row['task_type'] for row in plan['units']], runtime_types)
        self.assertTrue(set(runtime_types).issubset(planner.runtime_levels.routing_settings(ROOT)['task_floors']))
        for row in plan['units']:
            self.assertEqual(planner._unit_skills(row, planner._policy(ROOT)), row['skills'])
            expected = {'research':'SOL_HIGH', 'optimize':'SOL_XHIGH',
                        'validation':'SOL_XHIGH', 'documentation':'LUNA_MEDIUM'}[row['task_type']]
            self.assertEqual(expected, row['runtime']['effective_profile'])
        self.assertIn('SKILLS/optimize/SKILL.md', plan['skills'])
        self.assertIn('SKILLS/validation/SKILL.md', plan['skills'])
        self.assertIn('SKILLS/rule_audit/SKILL.md', plan['skills'])
        self.assertEqual('PASS', planner.verify_derived_plan(ROOT, plan)['status'])

    def test_child_check_selection_and_exact_predicate_dedup_ignore_outer_class(self):
        md, _, rows = self.research_fixture()
        policy = planner._policy(ROOT)
        for row in rows:
            row['skills'] = planner._unit_skills(row, policy)
        try:
            checks = planner._compile_checks(ROOT, md, rows, policy)
        except ValueError as exc:
            self.fail('Child-owned check selection rejected by outer class: ' + str(exc))
        expected = {}
        for row in rows:
            single = {'task_id': md['task_id'], 'dispatch_base_commit': md['dispatch_base_commit'],
                      'task_class': row['task_type'],
                      'scope_paths': ', '.join(row['mutates']), 'task_actions': '',
                      'use_skills': ', '.join(row['skills']), 'required_skills': ', '.join(row['skills'])}
            for check in planner.skill_router.selected_check_commands(ROOT, single, policy):
                expected[check['skill'] + ':' + check['id']] = check['argv']
        self.assertEqual(expected, {check['key']: check['argv'] for check in checks})
        self.assertEqual(len(checks), len({check['key'] for check in checks}))

    def test_research_runtime_mapping_cannot_lower_optimize_or_model_validation_floor(self):
        md, source, rows = self.research_fixture()
        md['recommended_level'] = 'LEVEL_2'
        for row in rows[1:3]:
            with self.subTest(kind=row['task_type']), self.assertRaisesRegex(planner.PlanError, 'capability floor'):
                self.compile_research(rows=[row], md=md)
        bookkeeping = copy.deepcopy(rows[3])
        bookkeeping['actions'] = ['MODEL_VALIDATE']
        with self.assertRaisesRegex(planner.PlanError, 'capability floor'):
            self.compile_research(rows=[bookkeeping], md=md)

    def test_research_dynamic_optimize_branch_preserves_prior_unit_and_receipts(self):
        md, source, rows = self.research_fixture()
        source['dynamic_branches'] = {'CANDIDATE': {
            'paths': ['RESULTS/**'], 'actions': [], 'task_type': 'optimize'}}
        try:
            plan = self.compile_research(rows=[rows[0]], source=source)
            ledger = planner.ExecutionLedger(plan, root=ROOT)
            original = copy.deepcopy(plan['units'][0])
            ledger.instantiate('CANDIDATE', rows[1], reason='New lawful research candidate')
        except ValueError as exc:
            self.fail('Authorized optimize branch cannot compile: ' + str(exc))
        self.assertEqual(original, plan['units'][0])
        self.assertEqual('optimize', plan['units'][1]['task_type'])
        self.assertIn('SKILLS/optimize/SKILL.md', plan['units'][1]['skills'])
        self.assertEqual('PASS', planner.verify_derived_plan(ROOT, plan)['status'])

    def test_resealed_research_runtime_cannot_claim_a_weaker_classification(self):
        plan = self.compile_research()
        for field, value in [('task_type', 'mechanical'), ('effective_profile', 'TERRA_MEDIUM')]:
            altered = copy.deepcopy(plan)
            altered['units_by_id']['O']['runtime'][field] = value
            planner._seal(altered)
            with self.subTest(field=field), self.assertRaisesRegex(planner.PlanError, 'runtime'):
                planner.verify_derived_plan(ROOT, altered)


class CompilerTests(unittest.TestCase):
    def test_task_runtime_configuration_cannot_lower_child_capability_floor(self):
        md = {**metadata(),'recommended_level':'LEVEL_2'}
        with self.assertRaisesRegex(planner.PlanError,'capability floor'):
            planner.compile_plan(ROOT,md,intent(),{'reads':[],'mutations':['tools/fixture.py'], 'validations':[],'artifacts':[]})

    def test_compiled_metadata_binds_job_repo_checkout_and_runtime_level(self):
        for field, value in [('mainline_job','JOB3'), ('target_repo','foreign/repo'),
                             ('execution_checkout','foreign'), ('configured_profile','TERRA_MEDIUM'),
                             ('task_class','documentation'), ('authority_mode','ACTIVE_OTHER')]:
            plan = compile_units(); plan['binding'][field] = value; planner._seal(plan)
            with self.subTest(field=field), self.assertRaises(planner.PlanError):
                planner.compiled_metadata(metadata(), plan)

    def test_resealed_plan_cannot_remove_required_check_or_owner(self):
        for field in ('checks', 'owner_classes'):
            plan = compile_units(); plan[field] = [] if field == 'checks' else {}
            planner._seal(plan)
            with self.subTest(field=field), self.assertRaises(planner.PlanError):
                planner.verify_derived_plan(ROOT, plan)

    def test_minimal_intent_derives_units_skills_runtime_checks_and_terminal(self):
        plan = planner.compile_plan(ROOT, metadata(), intent(),
                                    {'reads': ['README.md'], 'mutations': ['tools/fixture.py'],
                                     'validations': [], 'artifacts': []},
                                    adviser=lambda _: {'result': {'choice': 'CANONICAL'}, 'confidence': .8})
        self.assertEqual(list(planner.COMPILE_STAGES), plan['compiler_trace'])
        self.assertEqual(['tools/fixture.py'], plan['scope_paths'])
        self.assertIn('SKILLS/rule_audit/SKILL.md', plan['skills'])
        self.assertTrue(plan['units'])
        self.assertTrue(all(u['runtime']['effective_level'] in {'LEVEL_4', 'LEVEL_5'} for u in plan['units']))
        self.assertTrue(plan['checks'])
        self.assertEqual('VERIFY_ONLY', plan['terminal_plan']['mode'])
        self.assertEqual('deterministic_unique_answer', plan['jev']['skip_reason'])

    def test_fixed_call_order_and_sealed_plan_cannot_be_bypassed(self):
        plan = compile_units()
        plan['compiler_trace'][0], plan['compiler_trace'][1] = plan['compiler_trace'][1], plan['compiler_trace'][0]
        with self.assertRaisesRegex(planner.PlanError, 'compiler order'):
            planner.verify_plan(plan)
        plan = compile_units()
        plan['scope_paths'].append('MODEL/LATEST_MODEL.md')
        with self.assertRaises(planner.PlanError): planner.verify_plan(plan)

    def test_scope_must_be_exact_and_within_user_envelope_before_mutation(self):
        for path in ['MODEL/LATEST_MODEL.md', '../tools/x.py', 'tools/**', r'tools\x.py']:
            with self.subTest(path=path), self.assertRaises(planner.PlanError):
                compile_units([unit('U1', mutation=path)])

    def test_cyclic_hidden_dependency_or_unclassified_side_effect_fails_closed(self):
        rows = [unit('U1', {'x': {'unit': 'U2', 'projection': ['value']}}),
                unit('U2', {'x': {'unit': 'U1', 'projection': ['value']}})]
        with self.assertRaisesRegex(planner.PlanError, 'cycle'): compile_units(rows)
        rows = [unit('U1', {'x': {'unit': 'GHOST', 'projection': ['value']}})]
        with self.assertRaises(planner.PlanError): compile_units(rows)
        rows = [unit('U1', mutation='tools/x.py')]; rows[0]['side_effects'] = []
        with self.assertRaisesRegex(planner.PlanError, 'side effect'): compile_units(rows)

    def test_reserved_and_unknown_action_cannot_enter_executable_units(self):
        for action in ['FREEZE', 'HISTORY_REWRITE', 'DO_ANYTHING']:
            rows = [unit('U1')]; rows[0]['actions'] = [action]
            with self.subTest(action=action), self.assertRaises(planner.PlanError): compile_units(rows)

    def test_reserved_git_and_inline_shell_cannot_hide_in_declared_argv(self):
        for argv in [['git', 'push', '--force', 'origin', 'main'],
                     ['powershell', '-Command', 'git reset --hard'],
                     ['python', '-c', 'unknown_side_effect()']]:
            row = unit('U1'); row['argv'] = argv
            with self.subTest(argv=argv), self.assertRaises(planner.PlanError): compile_units([row])

    def test_planner_cannot_self_host_migration_or_accept_mechanical_gpt_fields(self):
        md = metadata(); md['task_id'] = planner.MIGRATION_TASK
        with self.assertRaisesRegex(planner.PlanError, 'self-host'):
            planner.compile_plan(ROOT, md, intent(), {'reads': [], 'mutations': [], 'validations': [], 'artifacts': []})
        md = metadata(); md['use_skills'] = 'SKILLS/rule_audit/SKILL.md'
        with self.assertRaisesRegex(planner.PlanError, 'derived'):
            planner.validate_intent(md, intent())

    def test_hard_boundary_and_resealed_undeclared_skill_remain_illegal(self):
        source = intent(); source['hard_boundaries'].append('GOVERNANCE_SEMANTICS')
        with self.assertRaisesRegex(planner.PlanError, 'hard boundary'): compile_units(source=source)
        plan = compile_units(); plan['units'][0]['skills'].append('SKILLS/backup/SKILL.md')
        planner._seal(plan)
        with self.assertRaisesRegex(planner.PlanError, 'derived Skill'): planner.verify_derived_plan(ROOT, plan)

    def test_standalone_children_unchanged_orchestrated_child_cannot_schedule_sibling(self):
        plan = compile_units(); child = planner.child_contract(plan, 'U1', 'SKILLS/rule_audit/SKILL.md')
        self.assertEqual('U1', child['unit_id'])
        self.assertEqual('ORCHESTRATED', child['mode'])
        self.assertEqual('LOCAL_REPAIR', planner.validate_child_result(child, {'status': 'LOCAL_REPAIR'})['status'])
        with self.assertRaisesRegex(planner.PlanError, 'sibling'):
            planner.validate_child_result(child, {'status': 'DONE', 'invoke_skill': 'SKILLS/backup/SKILL.md'})
        from tools.skill_router import required_project_skills, load_policy
        legacy = {'task_class': 'governance_repair', 'scope_paths': 'tools/x.py'}
        self.assertEqual(['SKILLS/workspace-hygiene/SKILL.md', 'SKILLS/rule_audit/SKILL.md'],
                         required_project_skills(legacy, load_policy(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json')))


class UniquenessTests(unittest.TestCase):
    def test_semantic_slice_and_unchanged_context_read_once(self):
        ledger = planner.ExecutionLedger(compile_units())
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'source'; path.write_text('one\ntwo\nthree\n')
            count = []
            def reader(p): count.append(p); return p.read_text()
            self.assertEqual('one\ntwo', ledger.read_once(path, (1, 2), reader=reader))
            self.assertEqual('one\ntwo', ledger.read_once(path, (1, 2), reader=reader))
            self.assertEqual(1, len(count))
            self.assertEqual('three', ledger.read_once(path, (3, 3), reader=reader))
            self.assertEqual(2, len(count))
            path.write_text('changed\ntwo\nthree\n')
            self.assertEqual('changed\ntwo', ledger.read_once(path, (1, 2), reader=reader))

    def test_same_artifact_and_data_derivation_reuses_one_canonical_path(self):
        ledger = planner.ExecutionLedger(compile_units())
        self.assertEqual('CREATED', ledger.artifact('logical', 'RESULTS/a.json', 'a'*64))
        self.assertEqual('REUSED', ledger.artifact('logical', 'RESULTS/a.json', 'a'*64))
        with self.assertRaisesRegex(planner.PlanError, 'canonical'):
            ledger.artifact('logical', 'RESULTS/copy.json', 'a'*64)
        count = []
        for _ in range(2):
            ledger.derive_once('data', 'definition', 'inputs', 'RESULTS/data.json', lambda: count.append(1) or {'rows': 3})
        self.assertEqual([1], count)

    def test_pass_check_same_fingerprint_once_failure_cannot_reuse(self):
        ledger = planner.ExecutionLedger(compile_units()); count = []
        run = lambda: count.append(1) or {'exit_code': 0, 'output_sha256': 'a'*64}
        self.assertEqual('EXECUTED', ledger.check_once('predicate', 'fp1', run)['execution'])
        self.assertEqual('REUSE_PRIOR_PASS', ledger.check_once('predicate', 'fp1', run)['execution'])
        self.assertEqual([1], count)
        ledger.check_once('predicate', 'fp2', run); self.assertEqual(2, len(count))
        with self.assertRaisesRegex(planner.PlanError, 'failed'):
            ledger.check_once('failure', 'fp', lambda: {'exit_code': 1, 'output_sha256': 'a'*64})

    def test_jev_unchanged_evidence_reused_unique_path_skipped(self):
        calls = []; cache = {}
        alternatives = {'CANONICAL': ['U1', 'U2'], 'REVERSE': ['U2', 'U1']}
        advise = lambda x: calls.append(x) or {'result': {'choice': 'REVERSE'}, 'confidence': .7}
        first = planner.optimize_choices(alternatives, {'inputs': 'a'*64}, adviser=advise, cache=cache)
        second = planner.optimize_choices(alternatives, {'inputs': 'a'*64}, adviser=advise, cache=cache)
        self.assertEqual('INVOKED', first['state']); self.assertEqual('REUSED', second['state'])
        self.assertEqual(1, len(calls))
        planner.optimize_choices({'ONLY': ['U1']}, {}, adviser=advise, cache=cache)
        self.assertEqual(1, len(calls))


class InvalidationTests(unittest.TestCase):
    def chain(self):
        rows = [unit('U1'), unit('U2', {'x': {'unit': 'U1', 'projection': ['value']}}),
                unit('U3', {'x': {'unit': 'U2', 'projection': ['value']}}),
                unit('U4', {'x': {'unit': 'U3', 'projection': ['value']}}),
                unit('U5', {'x': {'unit': 'U2', 'projection': ['unconsumed']}}), unit('U10')]
        plan = compile_units(rows); ledger = planner.ExecutionLedger(plan)
        for name in plan['order']:
            ledger.record_unit(name, {'value': 1, 'unconsumed': 1}, runtime_profile=plan['units_by_id'][name]['runtime']['effective_profile'])
        return ledger

    def test_step2_local_retry_equivalent_output_keeps_all_descendants(self):
        ledger = self.chain(); before = copy.deepcopy(ledger.plan['ledger']['units'])
        amendment = ledger.replan('U2', 'LOCAL_RETRY', outputs=None, reason='failed before output')
        self.assertEqual([], amendment['invalidated'])
        self.assertEqual(before, ledger.plan['ledger']['units'])
        amendment = ledger.replan('U2', 'OUTPUT_EQUIVALENT', outputs={'value': 1, 'unconsumed': 1}, reason='verified identical')
        self.assertEqual([], amendment['invalidated'])
        self.assertTrue(all(v['state'] == 'DONE' for v in ledger.plan['ledger']['units'].values()))

    def test_changed_consumed_projection_only_demand_driven_true_closure(self):
        ledger = self.chain()
        change = ledger.replan('U2', 'SELECTIVE_INVALIDATION', outputs={'value': 2, 'unconsumed': 1}, reason='changed value')
        self.assertEqual(['U3'], change['invalidated'])
        self.assertEqual('WAIT_INPUT', ledger.plan['ledger']['units']['U4']['state'])
        self.assertEqual('DONE', ledger.plan['ledger']['units']['U5']['state'])
        self.assertEqual('DONE', ledger.plan['ledger']['units']['U10']['state'])
        # No blanket recursive redo: when U3's recomputation is equivalent, U4 survives.
        ledger.record_unit('U3', {'value': 1, 'unconsumed': 1}, runtime_profile=ledger.plan['units_by_id']['U3']['runtime']['effective_profile'])
        self.assertEqual('DONE', ledger.plan['ledger']['units']['U4']['state'])

    def test_checker_change_invalidates_only_bound_predicates(self):
        ledger = self.chain()
        ledger.plan['ledger']['checks'] = {'A': {'state': 'PASS', 'sources': ['checker-A']},
                                         'B': {'state': 'PASS', 'sources': ['checker-B']}}
        amendment = ledger.replan('U2', 'CHECKER_OR_POLICY_INVALIDATION', sources=['checker-A'], reason='checker changed')
        self.assertEqual(['A'], amendment['invalidated_checks'])
        self.assertEqual('PASS', ledger.plan['ledger']['checks']['B']['state'])

    def test_unknown_side_effect_quarantines_and_reserved_change_stops(self):
        ledger = self.chain()
        with self.assertRaisesRegex(planner.PlanError, 'UNKNOWN_SIDE_EFFECT'):
            ledger.replan('U2', 'UNKNOWN_SIDE_EFFECT', reason='unclassified output')
        self.assertEqual('QUARANTINED', ledger.plan['ledger']['units']['U2']['state'])
        with self.assertRaisesRegex(planner.PlanError, 'authority'):
            ledger.replan('U1', 'RESERVED_OR_AUTHORITY_CHANGE', reason='requires new authority')

    def test_external_drift_fails_closed_without_exact_input_boundary(self):
        ledger = self.chain()
        with self.assertRaisesRegex(planner.PlanError, 'drift'):
            ledger.replan('U2', 'EXTERNAL_BASE_DRIFT', reason='unproven input change')

    def test_dynamic_class_amends_only_new_portion_cannot_widen_or_reset_retry(self):
        source = intent(); source['dynamic_branches'] = {'CANDIDATE': {'paths': ['tools/candidates/**'],
                        'actions': ['GOVERNANCE_SEMANTICS'], 'task_type': 'governance_repair'}}
        ledger = planner.ExecutionLedger(compile_units(source=source)); old = copy.deepcopy(ledger.plan['units'])
        ledger.plan['ledger']['retry_binding'] = {'store': 'existing RUNNING owner', 'fingerprint': 'q'}
        ledger.instantiate('CANDIDATE', unit('C1', mutation='tools/candidates/C1.py'), reason='lawful new candidate')
        self.assertEqual(old, ledger.plan['units'][:len(old)])
        self.assertEqual({'store': 'existing RUNNING owner', 'fingerprint': 'q'}, ledger.plan['ledger']['retry_binding'])
        self.assertEqual(2, ledger.plan['version'])
        with self.assertRaises(planner.PlanError): ledger.instantiate('CANDIDATE', unit('C2', mutation='MODEL/C2.json'), reason='widen')

    def test_plan_transition_cannot_erase_ledger_or_replace_existing_authority(self):
        ledger = self.chain(); before = copy.deepcopy(ledger.plan)
        ledger.replan('U2', 'LOCAL_RETRY', reason='bounded repair')
        self.assertEqual('PASS', planner.validate_plan_transition(before, ledger.plan)['status'])
        forged = copy.deepcopy(ledger.plan); forged['ledger']['executions'] = []
        with self.assertRaisesRegex(planner.PlanError, 'history reset'): planner.validate_plan_transition(before, forged)
        forged = copy.deepcopy(ledger.plan); forged['units'][0]['mutates'] = ['MODEL/illegal.json']; planner._seal(forged)
        with self.assertRaises(planner.PlanError): planner.validate_plan_transition(before, forged)

    def test_changed_material_file_cannot_hide_behind_equivalent_typed_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root/'tools').mkdir(); file = root/'tools/x.py'; file.write_text('original')
            rows = [unit('U1', mutation='tools/x.py'), unit('U2', {'x': {'unit': 'U1', 'projection': ['value']}})]
            rows[1]['reads'] = ['tools/x.py']
            ledger = planner.ExecutionLedger(compile_units(rows), root=root)
            for row in ledger.plan['units']:
                ledger.record_unit(row['unit_id'], {'value': 1, 'unconsumed': 1}, runtime_profile=row['runtime']['effective_profile'])
            file.write_text('changed')
            with self.assertRaisesRegex(planner.PlanError, 'side effect'):
                ledger.replan('U1', 'OUTPUT_EQUIVALENT', outputs={'value': 1, 'unconsumed': 1}, reason='false equivalence')

    def test_local_rerun_changed_output_invalidates_only_consuming_projection(self):
        ledger = self.chain(); ledger.replan('U2', 'LOCAL_RETRY', reason='guarded repair')
        row = ledger.plan['units_by_id']['U2']
        ledger.record_unit('U2', {'value': 2, 'unconsumed': 1}, runtime_profile=row['runtime']['effective_profile'])
        self.assertEqual('INVALIDATED', ledger.plan['ledger']['units']['U3']['state'])
        self.assertEqual('DONE', ledger.plan['ledger']['units']['U5']['state'])
        self.assertEqual('DONE', ledger.plan['ledger']['units']['U10']['state'])


class MaterialTextIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.ledger = planner.ExecutionLedger(compile_units(), root=self.root)

    def effect(self, path, raw):
        target = self.root/path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        return {'side_effects': [path]}

    def matches(self, row, record, bindings=None):
        return self.ledger._material_effects_match(row, record, legacy_text_bindings=bindings)

    def test_original_raw_receipt_survives_lf_crlf_and_legacy_appended_markdown(self):
        for original in (b'a\nb\nc\n', b'a\r\nb\r\nc\r\n'):
            row = self.effect('RESULTS/effect.md', original)
            record = {'material_effects': self.ledger._material_effects(row)}
            untouched = copy.deepcopy(record)
            for projection in (b'a\nb\nc\n', b'a\r\nb\r\nc\r\n'):
                self.effect('RESULTS/effect.md', projection)
                self.assertTrue(self.matches(row, record))
            self.assertEqual(untouched, record)

    def test_mixed_original_requires_exact_verified_legacy_binding(self):
        import hashlib
        row = self.effect('RESULTS/effect.md', b'a\r\nb\nc\r\n')
        record = {'material_effects': self.ledger._material_effects(row)}
        old = copy.deepcopy(record)
        self.effect('RESULTS/effect.md', b'a\nb\nc\n')
        self.assertFalse(self.matches(row, record))
        binding = {'RESULTS/effect.md': {'hash_mode': 'UTF8_LF',
            'original_raw_sha256': record['material_effects']['RESULTS/effect.md'],
            'canonical_sha256': hashlib.sha256(b'a\nb\nc\n').hexdigest()}}
        self.assertTrue(self.matches(row, record, binding))
        binding['RESULTS/effect.md']['original_raw_sha256'] = 'f'*64
        self.assertFalse(self.matches(row, record, binding))
        self.assertEqual(old, record)

    def test_new_text_binding_accepts_arbitrary_mixed_line_endings(self):
        row = self.effect('RESULTS/effect.json', b'{\r\n"a": 1,\n"b": 2\r\n}\n')
        record = {'material_effects': self.ledger._material_effects(row),
                  'material_text_identities': self.ledger._material_text_identities(row)}
        self.effect('RESULTS/effect.json', b'{\n"a": 1,\r\n"b": 2\n}\r\n')
        self.assertTrue(self.matches(row, record))
        self.effect('RESULTS/effect.json', b'{\n"a": 9,\r\n"b": 2\n}\r\n')
        self.assertFalse(self.matches(row, record))

    def test_real_text_drift_still_fails_for_original_receipts(self):
        row = self.effect('RESULTS/effect.md', b'a\r\nb\n')
        record = {'material_effects': self.ledger._material_effects(row)}
        self.effect('RESULTS/effect.md', b'a\r\nc\r\n')
        self.assertFalse(self.matches(row, record))

    def test_binary_and_invalid_text_remain_raw_exact(self):
        for path, original, drift in [('DATA/effect.bin', b'a\nb\n', b'a\r\nb\r\n'),
                ('DATA/effect.txt', b'a\x00\nb', b'a\x00\r\nb'),
                ('DATA/effect.csv', b'a\xff\nb', b'a\xff\r\nb')]:
            with self.subTest(path=path):
                row = self.effect(path, original)
                record = {'material_effects': self.ledger._material_effects(row),
                          'material_text_identities': self.ledger._material_text_identities(row)}
                self.assertEqual({}, record['material_text_identities'])
                self.assertTrue(self.matches(row, record))
                self.effect(path, drift)
                self.assertFalse(self.matches(row, record))

    def test_deletion_extra_effect_and_forged_text_mode_fail(self):
        row = self.effect('RESULTS/effect.txt', b'a\n')
        record = {'material_effects': self.ledger._material_effects(row)}
        (self.root/'RESULTS/effect.txt').unlink()
        self.assertFalse(self.matches(row, record))
        self.effect('RESULTS/effect.txt', b'a\n')
        record['material_effects']['RESULTS/extra.txt'] = 'ABSENT'
        self.assertFalse(self.matches(row, record))
        row = self.effect('DATA/effect.bin', b'a\n')
        record = {'material_effects': self.ledger._material_effects(row),
                  'material_text_identities': {'DATA/effect.bin': {'hash_mode': 'UTF8_LF', 'sha256': 'a'*64}}}
        self.assertFalse(self.matches(row, record))

class BoundedRepairScopeTests(unittest.TestCase):
    """Real Git authorization/checkpoint objects; no caller-made scope waiver."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git('init', '--initial-branch=main')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'bounded fixture')
        self.save('tools/first.py', 'before first\n')
        self.save('tools/second.py', 'before second\n')
        self.base = self.commit('base')
        self.plan = compile_units()
        self.plan['binding']['base_commit'] = self.base
        self.binding = self.plan['binding']
        self.binding['input_blob'] = self.git('hash-object', '-w', '--stdin', text='fixture input')
        self.lock = self.base
        self.path1 = 'DATA/Download/PLANNER-FIXTURE/first.json'
        self.path2 = 'DATA/Download/PLANNER-FIXTURE/second.json'
        self.first = self.grant(['tools/first.py'], self.base)
        self.save_json(self.path1, self.first)
        self.first_publication = self.commit('first authorization')
        self.first_blob = self.git('rev-parse', self.first_publication + ':' + self.path1)
        self.save('tools/first.py', 'after first\n')
        # A checkpoint has an exact main parent, separate from control history.
        self.git('read-tree', self.base)
        self.git('add', 'tools/first.py')
        tree = self.git('write-tree')
        self.first_checkpoint = self.git('commit-tree', tree, '-p', self.base, '-m', 'first repair')
        self.first_receipt = self.receipt(self.first, self.first_blob, self.first_checkpoint, ['tools/first.py'])
        self.save_json(self.path1, self.first_receipt)
        self.git('read-tree', self.first_publication)
        self.first_consumption = self.commit('first consumption')
        self.first_consumed_blob = self.git('rev-parse', self.first_consumption + ':' + self.path1)
        self.second = self.grant(['tools/second.py'], self.first_checkpoint)
        self.second.update(authorization_id='SECOND_AUTHORIZATION',
             expected_path_identities={'tools/second.py': self.pin(self.first_checkpoint, 'tools/second.py')},
             prior_consumed_repair={'grant_path': self.path1, 'consumed_grant_blob': self.first_consumed_blob,
                'original_authorization_blob': self.first_blob, 'count': 1,
                'main_checkpoint': self.first_checkpoint,
                'preserve_original_authorization_and_consumption_unchanged': True})
        self.second['user_authority']['approved_paths'] = ['tools/second.py']
        input_blob = self.binding['input_blob']
        self.save('CENTRAL/CODEX_INPUT.md', 'fixture input')
        self.save_json(self.path2, self.second)
        self.second_blob = self.git('hash-object', '-w', self.path2)
        self.state = {'status': 'RUNNING', 'task_id': self.binding['task_id'],
            'running_main_base': self.binding['base_commit'], 'running_input_blob': input_blob,
            'executor_thread_id': self.binding['executor_thread_id'],
            'bounded_repair_grant_blob': self.second_blob, 'bounded_repair_authorization_id': 'SECOND_AUTHORIZATION'}
        self.save_state()
        self.publication = self.commit('second authorization')
        self.save('tools/second.py', 'after second\n')
        self.git('read-tree', self.first_checkpoint)
        self.git('add', 'tools/second.py')
        tree = self.git('write-tree')
        self.checkpoint = self.git('commit-tree', tree, '-p', self.first_checkpoint, '-m', 'second repair')
        self.second_receipt = self.receipt(self.second, self.second_blob, self.checkpoint, ['tools/second.py'])
        self.git('read-tree', self.publication)
        self.save_json(self.path2, self.second_receipt)
        self.receipt_blob = self.git('hash-object', '-w', self.path2)
        self.state.update(bounded_repair_grant_blob=self.receipt_blob, bounded_repair_grant_consumed='true',
            bounded_repair_original_authorization_blob=self.second_blob,
            previous_bounded_repair_grant_blob=self.first_consumed_blob, previous_bounded_repair_grant_consumed='true')
        self.save_state()
        self.consumption = self.commit('second durable consumption')
        self.proof = {'dispatch_lock_commit': self.lock, 'bounded_repair_grant': self.path2,
            'bounded_repair_grant_publication_commit': self.publication,
            'bounded_repair_original_authorization_blob': self.second_blob,
            'bounded_repair_authorization_id': 'SECOND_AUTHORIZATION',
            'bounded_repair_prior_authorization_commit': self.first_publication,
            'bounded_repair_consumption_commit': self.consumption, 'bounded_repair_grant_blob': self.receipt_blob}

    def tearDown(self): self.temp.cleanup()

    def git(self, *args, text=None):
        return subprocess.check_output(['git', *args], cwd=self.root,
               input=text.encode() if text is not None else None, stderr=subprocess.PIPE).decode('utf8').strip()

    def save(self, path, text):
        p = self.root/path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding='utf8')

    def save_json(self, path, data): self.save(path, json.dumps(data, indent=2) + '\n')

    def save_state(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md', '\n'.join(k + ': ' + v for k, v in self.state.items()) + '\n')

    def commit(self, message):
        self.git('add', '.'); self.git('commit', '-m', message); return self.git('rev-parse', 'HEAD')

    def grant(self, paths, observed):
        b = self.binding
        return {'kind': 'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR', 'task_id': b['task_id'],
            'current_input_blob': b['input_blob'], 'running_main_base': b['base_commit'],
            'executor_thread_id': b['executor_thread_id'], 'execution_checkout': b['execution_checkout'],
            'target_repo': b['target_repo'], 'preserve_status': 'RUNNING', 'preserve_task_id': True,
            'preserve_research_intent': True, 'preserve_job': b['mainline_job'],
            'original_lock_commit': self.lock, 'observed_main_head': observed,
            'user_authority': {'source': 'DIRECT_USER_MESSAGE'},
            'one_time_bounded_repair': {'authorized': True, 'max_consumptions': 1, 'allowed_main_paths': paths}}

    def receipt(self, grant, blob, checkpoint, changed):
        return {**copy.deepcopy(grant), 'consumption': {'count': 1, 'original_authorization_blob': blob,
                'main_checkpoint': checkpoint, 'changed_main_paths': changed}}

    def pin(self, commit, path):
        blob = self.git('rev-parse', commit + ':' + path)
        import hashlib
        raw = subprocess.check_output(['git', 'cat-file', 'blob', blob], cwd=self.root)
        return {'git_blob': blob, 'sha256_git_bytes': hashlib.sha256(raw).hexdigest()}

    def verify(self):
        with patch.object(planner, '_policy', return_value=planner._policy(ROOT)):
            return planner._bounded_repair_scope(self.root, self.plan, self.proof)

    def republish_receipt(self):
        self.save_json(self.path2, self.second_receipt)
        self.proof['bounded_repair_grant_blob'] = self.git('hash-object', '-w', self.path2)
        self.state['bounded_repair_grant_blob'] = self.proof['bounded_repair_grant_blob']
        self.save_state()
        self.proof['bounded_repair_consumption_commit'] = self.commit('negative receipt fixture')

    def test_exact_consumed_scope_and_prior_consumption_pass(self):
        self.assertEqual({'tools/first.py', 'tools/second.py'}, self.verify())

    def test_shallow_checkpoint_objects_keep_exact_parent_verification(self):
        (self.root/'.git/shallow').write_text(self.first_checkpoint + '\n' + self.checkpoint + '\n')
        self.assertEqual({'tools/first.py', 'tools/second.py'}, self.verify())

    def test_absent_grant_gives_no_exception(self):
        self.proof.pop('bounded_repair_grant_publication_commit')
        self.assertEqual(set(), self.verify())

    def test_foreign_task_input_base_lock_thread_rejected(self):
        for key in ('task_id', 'current_input_blob', 'running_main_base', 'executor_thread_id', 'original_lock_commit'):
            with self.subTest(field=key):
                original = self.second_receipt[key]
                self.second_receipt[key] = 'foreign'; self.republish_receipt()
                with self.assertRaises(planner.PlanError): self.verify()
                self.second_receipt[key] = original

    def test_unconsumed_or_wrong_count_or_original_blob_rejected(self):
        for key, bad in [('count', 0), ('count', 2), ('original_authorization_blob', 'c'*40)]:
            with self.subTest(field=key, value=bad):
                old = self.second_receipt['consumption'][key]
                self.second_receipt['consumption'][key] = bad; self.republish_receipt()
                with self.assertRaises(planner.PlanError): self.verify()
                self.second_receipt['consumption'][key] = old

    def test_wrong_checkpoint_and_extra_paths_rejected(self):
        self.second_receipt['consumption']['main_checkpoint'] = self.base; self.republish_receipt()
        with self.assertRaises((planner.PlanError, subprocess.CalledProcessError)): self.verify()
        self.second_receipt['consumption']['main_checkpoint'] = self.checkpoint
        self.second_receipt['consumption']['changed_main_paths'].append('tools/extra.py'); self.republish_receipt()
        with self.assertRaises(planner.PlanError): self.verify()

    def test_prior_or_current_protected_byte_drift_rejected(self):
        for path in ('tools/first.py', 'tools/second.py'):
            with self.subTest(path=path):
                before = (self.root/path).read_text(); self.save(path, 'drift\n')
                with self.assertRaisesRegex(planner.PlanError, 'bytes drift'): self.verify()
                self.save(path, before)

    def test_missing_consumption_state_rejected(self):
        self.state['bounded_repair_grant_consumed'] = 'false'; self.republish_receipt()
        with self.assertRaisesRegex(planner.PlanError, 'consumption state'): self.verify()

    def test_later_consumption_cannot_rewrite_previous_grant_or_input(self):
        for path in (self.path1, 'CENTRAL/CODEX_INPUT.md'):
            with self.subTest(path=path):
                original = (self.root/path).read_text()
                self.save(path, 'rewritten authority\n'); self.republish_receipt()
                with self.assertRaisesRegex(planner.PlanError, 'consumption reference'): self.verify()
                self.save(path, original)


class FirstBoundedRepairBootstrapTests(unittest.TestCase):
    """First repair and its post-plan bootstrap use real immutable Git receipts."""
    git = BoundedRepairScopeTests.git
    save = BoundedRepairScopeTests.save
    save_json = BoundedRepairScopeTests.save_json
    commit = BoundedRepairScopeTests.commit
    pin = BoundedRepairScopeTests.pin
    paths = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
    prefix = 'first_bounded_repair_bootstrap'

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-b', 'main'); self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'first repair fixture'); self.git('config', 'core.autocrlf', 'false')
        self.save('CENTRAL/CODEX_INPUT.md', 'fixture exact input')
        for p in self.paths: self.save(p, 'original source\n')
        self.base = self.commit('source base')
        self.plan = compile_units(); self.binding = self.plan['binding']
        self.binding.update(base_commit=self.base, input_blob=self.git('rev-parse', self.base+':CENTRAL/CODEX_INPUT.md'),
                            execution_checkout=str(self.root))
        planner._seal(self.plan)
        b = self.binding; self.plan_path = 'TEMPORARY/'+b['task_id']+'/execution-plan.json'
        self.state = {'status':'RUNNING', 'executor_status':'ACTIVE', 'task_id':b['task_id'],
            'running_input_blob':b['input_blob'], 'running_main_base':b['base_commit'],
            'executor_thread_id':b['executor_thread_id'], 'execution_checkout':b['execution_checkout'],
            'target_repo':b['target_repo'], 'mainline_job':b['mainline_job']}
        self.save_state(); self.lock = self.commit('original lock')
        self.save_json(self.plan_path, self.plan)
        self.plan_blob = self.git('hash-object', '-w', self.plan_path)
        self.state.update(execution_plan_path=self.plan_path, execution_plan_blob=self.plan_blob,
            execution_plan_version=str(self.plan['version']), execution_plan_sha256=self.plan['plan_sha256'])
        self.save_state(); self.plan_publication = self.commit('plan publication')
        self.repair_path = 'DATA/Download/'+b['task_id']+'/terminal-ci-historical-certificate-repair-authorization.json'
        self.repair = BoundedRepairScopeTests.grant(self, sorted(self.paths), self.base)
        self.repair.update(authorization_id='FIRST_REPAIR', expected_path_identities={p:self.pin(self.base,p) for p in self.paths})
        self.repair['user_authority']['approved_paths'] = sorted(self.paths)
        self.save_json(self.repair_path, self.repair)
        self.repair_blob = self.git('hash-object', '-w', self.repair_path)
        self.state.update(bounded_repair_grant=self.repair_path, bounded_repair_authorization_id='FIRST_REPAIR',
            bounded_repair_grant_blob=self.repair_blob, bounded_repair_original_authorization_blob=self.repair_blob,
            bounded_repair_grant_consumed='false')
        self.save_state(); self.repair_publication = self.commit('first unconsumed repair authorization')
        self.boot_path = 'DATA/Download/'+b['task_id']+'/first-bounded-repair-bootstrap-authorization.json'
        self.boot = {'schema_version':1, 'kind':'USER_EXPLICIT_SAME_LOCK_FIRST_BOUNDED_REPAIR_BOOTSTRAP',
            'authorization_id':'FIRST_BOOTSTRAP', **{k:b[k] for k in ('task_id','input_blob','base_commit',
                'executor_thread_id','execution_checkout','target_repo','mainline_job')},
            'original_lock_commit':self.lock, 'observed_main_head':self.base, 'expected_dispatch_head':self.repair_publication,
            'current_plan':{'path':self.plan_path,'blob':self.plan_blob,'version':self.plan['version'],
                'sha256':self.plan['plan_sha256'],'publication_commit':self.plan_publication},
            'prerequisite_unconsumed_repair':{'path':self.repair_path,'authorization_id':'FIRST_REPAIR',
                'original_authorization_blob':self.repair_blob,'must_remain_unconsumed_until_bootstrap_complete':True},
            'user_authority':{'source':'DIRECT_USER_MESSAGE','original_user_message':'Go',
                'approved_context':'Exact first repair bootstrap only','approved_paths':sorted(self.paths)},
            'one_time_post_plan_bootstrap_repair':{'authorized':True,'max_consumptions':1,
                'allowed_main_paths':sorted(self.paths),'allowed_control_plane_paths':['CENTRAL/CODEX_JOB_STATE.md',self.boot_path],
                'required_repairs':['first repair exact verifier']},
            'expected_path_identities':{p:self.pin(self.base,p) for p in self.paths},
            'continuation':dict.fromkeys(('same_task','same_lock','same_writer','no_second_preflight','no_retry_reset',
                'preserve_original_intent_and_history','terminalization_only','science_execution_forbidden'),True),
            'consumption_protocol':{'source_checkpoint_parent':self.base,'source_checkpoint_changed_paths_exact':sorted(self.paths),
                'control_state_prefix':self.prefix+'_'}}
        self.boot['continuation']['preserve_terminal_status_target']='BLOCKED'
        self.save_json(self.boot_path,self.boot); self.boot_blob=self.git('hash-object','-w',self.boot_path)
        self.state.update({self.prefix+'_grant':self.boot_path,self.prefix+'_authorization_id':'FIRST_BOOTSTRAP',
            self.prefix+'_grant_blob':self.boot_blob,self.prefix+'_original_authorization_blob':self.boot_blob,
            self.prefix+'_grant_consumed':'false',self.prefix+'_observed_main_head':self.base,
            self.prefix+'_pending_dispatch_head':self.repair_publication})
        self.save_state(); self.boot_publication=self.commit('bootstrap authorization')
        self.state['executor_note']='same-lock continuation'; self.save_state(); self.activation=self.commit('activity only')
        for p in self.paths:self.save(p,'bootstrap repaired source\n')
        self.boot_checkpoint=self.source_checkpoint(self.base)
        self.boot_receipt={**copy.deepcopy(self.boot),'consumption':self.record(self.boot_blob,self.boot_checkpoint,self.base,self.activation)}
        self.git('read-tree',self.activation);self.save_json(self.boot_path,self.boot_receipt)
        self.boot_receipt_blob=self.git('hash-object','-w',self.boot_path)
        self.state.update({self.prefix+'_grant_blob':self.boot_receipt_blob,self.prefix+'_grant_consumed':'true',
            self.prefix+'_grant_publication_commit':self.boot_publication,self.prefix+'_checkpoint':self.boot_checkpoint,
            self.prefix+'_consumption_parent':self.activation})
        self.save_state();self.boot_consumption=self.control_commit('durable bootstrap consumption')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.boot_consumption)
        self.proof={'dispatch_lock_commit':self.lock, **{k:v for k,v in self.state.items() if k.startswith(self.prefix+'_')},
            self.prefix+'_consumption_commit':self.boot_consumption}

    def save_state(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')

    def control_commit(self,message):
        self.git('add','CENTRAL/CODEX_JOB_STATE.md',self.boot_path,self.repair_path)
        self.git('commit','-m',message);return self.git('rev-parse','HEAD')

    def source_checkpoint(self,parent,extra=False):
        self.git('read-tree',parent)
        self.git('add',*sorted(self.paths))
        if extra:self.save('tools/foreign.py','foreign\n');self.git('add','tools/foreign.py')
        return self.git('commit-tree',self.git('write-tree'),'-p',parent,'-m','exact source checkpoint')

    def record(self,auth,checkpoint,before,parent):
        return {'count':1,'original_authorization_blob':auth,'expected_dispatch_head':parent,'main_checkpoint':checkpoint,
            'changed_main_paths':sorted(self.paths),'source_before_git_blobs':{p:self.pin(before,p)['git_blob'] for p in self.paths},
            'source_after_git_blobs':{p:self.pin(checkpoint,p)['git_blob'] for p in self.paths}}

    def verify(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            return planner._bounded_repair_scope(self.root,self.plan,self.proof)

    def consume_first(self):
        for p in self.paths:self.save(p,'historical certificate repaired source\n')
        self.repair_checkpoint=self.source_checkpoint(self.boot_checkpoint)
        self.git('read-tree',self.boot_consumption)
        self.repair_receipt={**copy.deepcopy(self.repair),'consumption':self.record(
            self.repair_blob,self.repair_checkpoint,self.boot_checkpoint,self.boot_consumption)}
        self.save_json(self.repair_path,self.repair_receipt)
        receipt_blob=self.git('hash-object','-w',self.repair_path)
        self.state.update(bounded_repair_grant_blob=receipt_blob,bounded_repair_grant_consumed='true',
            bounded_repair_grant_publication_commit=self.repair_publication)
        self.save_state();self.repair_consumption=self.control_commit('durable first repair consumption')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.repair_consumption)
        self.proof.update({k:v for k,v in self.state.items() if k.startswith('bounded_repair_')},
            bounded_repair_consumption_commit=self.repair_consumption)

    def test_bootstrap_only_exact_two_file_scope(self):
        self.assertEqual(self.paths,self.verify())

    def test_bootstrap_proof_survives_existing_bounded_metadata_projection(self):
        self.consume_first()
        nested={k:self.proof.pop(k) for k in list(self.proof) if k.startswith(self.prefix+'_')}
        self.proof['bounded_repair_first_bootstrap']=nested
        self.assertEqual(self.paths,self.verify())
        self.proof[self.prefix+'_grant_blob']='foreign'
        with self.assertRaises(planner.PlanError):self.verify()

    def test_first_repair_without_prior_chain(self):
        self.consume_first()
        try: scope=self.verify()
        except planner.PlanError as error:self.fail('legitimate first repair rejected: '+str(error))
        self.assertEqual(self.paths,scope)

    def test_first_repair_rejects_fabricated_prior_authorization(self):
        self.consume_first();self.proof['bounded_repair_prior_authorization_commit']=self.lock
        with self.assertRaises(planner.PlanError):self.verify()

    def test_first_repair_rejects_unpublished_foreign_receipt(self):
        self.consume_first()
        tree=self.git('rev-parse',self.repair_consumption+'^{tree}')
        foreign=self.git('commit-tree',tree,'-p',self.boot_consumption,'-m','unpublished receipt fork')
        self.proof['bounded_repair_consumption_commit']=foreign
        with self.assertRaisesRegex(planner.PlanError,'NOT_DURABLE'):self.verify()

    def test_first_repair_rejects_previous_state_and_foreign_receipt(self):
        self.consume_first();self.state['previous_bounded_repair_grant_blob']=self.boot_receipt_blob
        self.save_state();commit=self.control_commit('forged prior state')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',commit)
        self.proof['bounded_repair_consumption_commit']=commit
        with self.assertRaises(planner.PlanError):self.verify()

    def test_bootstrap_rejects_source_drift_and_ledger_change(self):
        for p in self.paths:
            before=(self.root/p).read_text();self.save(p,'foreign source\n')
            with self.assertRaises(planner.PlanError):self.verify()
            self.save(p,before)
        self.plan['ledger']['executions'].append({'forged':'execution'});planner._seal(self.plan)
        with self.assertRaises(planner.PlanError):self.verify()

    def test_bootstrap_rejects_foreign_task_input_base_lock_thread_and_plan(self):
        for key in ('task_id','input_blob','base_commit','original_lock_commit','executor_thread_id','current_plan'):
            with self.subTest(field=key):
                saved=copy.deepcopy(self.boot_receipt[key]);self.boot_receipt[key]='foreign'
                self.republish_bootstrap()
                with self.assertRaises(planner.PlanError):self.verify()
                self.boot_receipt[key]=saved

    def republish_bootstrap(self):
        self.save_json(self.boot_path,self.boot_receipt)
        blob=self.git('hash-object','-w',self.boot_path);self.state[self.prefix+'_grant_blob']=blob
        self.save_state();commit=self.control_commit('negative bootstrap receipt')
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':commit})
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',commit)

    def test_bootstrap_rejects_unconsumed_reused_or_rewritten_receipt(self):
        for count in (0,2):
            self.boot_receipt['consumption']['count']=count;self.republish_bootstrap()
            with self.assertRaises(planner.PlanError):self.verify()

    def test_bootstrap_rejects_extra_checkpoint_path(self):
        self.save('tools/execution_planner.py','new bootstrap source\n')
        checkpoint=self.source_checkpoint(self.base,extra=True)
        self.boot_receipt['consumption']['main_checkpoint']=checkpoint;self.republish_bootstrap()
        with self.assertRaises(planner.PlanError):self.verify()


class TerminalRecoveryUmbrellaTests(unittest.TestCase):
    """Exact first-bootstrap lineage survives a later consumed recovery window."""
    git=FirstBoundedRepairBootstrapTests.git
    save=FirstBoundedRepairBootstrapTests.save
    save_json=FirstBoundedRepairBootstrapTests.save_json
    commit=FirstBoundedRepairBootstrapTests.commit
    pin=FirstBoundedRepairBootstrapTests.pin
    save_state=FirstBoundedRepairBootstrapTests.save_state
    control_commit=FirstBoundedRepairBootstrapTests.control_commit
    source_checkpoint=FirstBoundedRepairBootstrapTests.source_checkpoint
    record=FirstBoundedRepairBootstrapTests.record
    consume_first=FirstBoundedRepairBootstrapTests.consume_first
    paths=FirstBoundedRepairBootstrapTests.paths
    prefix=FirstBoundedRepairBootstrapTests.prefix

    def setUp(self):
        FirstBoundedRepairBootstrapTests.setUp(self);self.consume_first()
        self.previous_proof=copy.deepcopy(self.proof)
        b=self.binding;self.window_path='DATA/Download/'+b['task_id']+'/terminal-recovery-umbrella-authorization.json'
        self.window=BoundedRepairScopeTests.grant(self,sorted(self.paths),self.repair_checkpoint)
        self.window.update(schema_version=1,authorization_id='RECOVERY_WINDOW',expected_dispatch_head=self.repair_consumption,
            expected_path_identities={p:self.pin(self.repair_checkpoint,p) for p in self.paths},
            prior_consumed_repair={'grant_path':self.repair_path,'consumed_grant_blob':self.proof['bounded_repair_grant_blob'],
                'original_authorization_blob':self.repair_blob,'count':1,'main_checkpoint':self.repair_checkpoint,
                'preserve_original_authorization_and_consumption_unchanged':True},
            terminal_recovery_umbrella={'schema':'TERMINAL_RECOVERY_UMBRELLA_V1','active_after_initial_consumption':True,
                'terminal_status_target':'BLOCKED','max_distinct_repairs':8,'max_attempts_per_root_cause':2,
                'allowed_main_paths':sorted(self.paths)+['tools/skill_router.py'],
                'allowed_packaging_paths':['RESULTS/'+b['task_id']+'.json','RESULTS/'+b['task_id']+'.md',
                    'CENTRAL/CURRENT_STATUS.md','CENTRAL/ARCHITECTURE_REVIEW_STATE.json'],
                'forbidden_classes':['SCIENCE','RESEARCH_AUTHORITY','JOB_TRANSITION','MODEL_OR_BASELINE','DATA_SEMANTICS',
                    '2026','FREEZE','PRODUCTION','POLICY_OR_WORKFLOW_CHANGE'],
                'continue_until':['EXACT_MAIN_CI_PASS','MATCHING_BLOCKED_ACK','TRANSPORT_RETIRED'],
                'stop_if':['PATH_OUTSIDE_ENVELOPE','RESERVED_DECISION','ROOT_CAUSE_RETRY_EXHAUSTED','INTEGRITY_CONFLICT']},
            continuation=dict.fromkeys(('same_task','same_lock','same_writer','no_second_preflight','no_retry_reset',
                'preserve_original_intent_and_history','terminalization_only','science_execution_forbidden',
                'no_additional_user_go_for_umbrella_repairs'),True))
        self.window['user_authority'].update(approved_paths=sorted(self.paths),original_user_message='Continue bounded terminal repair')
        self.save_json(self.window_path,self.window);self.window_blob=self.git('hash-object','-w',self.window_path)
        self.state.update(bounded_repair_grant=self.window_path,bounded_repair_authorization_id='RECOVERY_WINDOW',
            bounded_repair_grant_blob=self.window_blob,bounded_repair_original_authorization_blob=self.window_blob,
            bounded_repair_grant_consumed='false',bounded_repair_prior_authorization_commit=self.repair_publication)
        self.save_state();self.git('add','CENTRAL/CODEX_JOB_STATE.md',self.window_path)
        self.git('commit','-m','recovery window authorization');self.window_publication=self.git('rev-parse','HEAD')
        for p in self.paths:self.save(p,'initial recovery repaired source\n')
        self.window_checkpoint=self.source_checkpoint(self.repair_checkpoint)
        self.git('read-tree',self.window_publication)
        record=self.record(self.window_blob,self.window_checkpoint,self.repair_checkpoint,self.window_publication)
        record['root_cause']='TERMINAL_REPAIR_RECEIPT_PROJECTION';record['attempt']=1
        record['terminal_recovery_repairs']=[]
        self.window_receipt={**copy.deepcopy(self.window),'consumption':record}
        self.save_json(self.window_path,self.window_receipt);self.receipt_blob=self.git('hash-object','-w',self.window_path)
        self.state.update(bounded_repair_grant_blob=self.receipt_blob,bounded_repair_grant_consumed='true',
            bounded_repair_grant_publication_commit=self.window_publication,
            previous_bounded_repair_grant_blob=self.previous_proof['bounded_repair_grant_blob'],previous_bounded_repair_grant_consumed='true')
        self.save_state();self.git('add','CENTRAL/CODEX_JOB_STATE.md',self.window_path)
        self.git('commit','-m','consume recovery window');self.window_consumption=self.git('rev-parse','HEAD')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',self.window_consumption)
        self.proof={k:v for k,v in self.previous_proof.items() if k.startswith(self.prefix+'_') or k=='dispatch_lock_commit'}
        self.proof.update({k:v for k,v in self.state.items() if k.startswith('bounded_repair_')},
            bounded_repair_consumption_commit=self.window_consumption,bounded_repair_previous_proof=self.previous_proof)
        self.git('read-tree',self.window_checkpoint)

    def verify(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            return planner._bounded_repair_scope(self.root,self.plan,self.proof)

    def test_new_umbrella_consumption_preserves_first_repair_chain(self):
        self.assertEqual(self.paths,self.verify())

    def single_branch_client(self,control=None):
        source=self.root
        self.git('update-ref','refs/heads/main',self.window_checkpoint)
        self.git('update-ref','refs/heads/gpt-dispatch',control or self.window_consumption)
        client=source/'single-branch-client'
        subprocess.run(['git','clone','--depth=2','--single-branch','--branch','main',source.as_uri(),str(client)],
            check=True,capture_output=True)
        self.root=client
        self.git('config','core.autocrlf','false')
        self.git('checkout-index','--force','--all')
        # The ROOT receipt reader fetches this immutable publication before
        # invoking the consumed-chain verifier in actual prepare-ci.
        self.git('fetch','--no-tags','--depth=2','origin',self.window_publication)
        # Keep immutable publication objects available, as in the observed CI
        # failure, and isolate recovery of the missing named remote ref.
        self.git('fetch','--no-tags','--depth=2','origin',self.previous_proof['bounded_repair_grant_publication_commit'])
        for pin in ('_observed_main_head','_checkpoint'):
            self.git('fetch','--no-tags','--depth=2','origin',self.previous_proof[self.prefix+pin])
        self.assertNotIn('gpt-dispatch',self.git('config','--get-all','remote.origin.fetch'))
        self.assertNotEqual(subprocess.run(['git','rev-parse','--verify','origin/gpt-dispatch'],cwd=client,
            capture_output=True).returncode,0)

    def test_single_branch_ci_recovers_dispatch_ref_before_prior_receipt_verification(self):
        self.single_branch_client()
        self.assertEqual(self.paths,self.verify())
        self.assertEqual(self.window_consumption,self.git('rev-parse','origin/gpt-dispatch'))

    def test_single_branch_ci_rejects_unpublished_consumption_after_ref_recovery(self):
        tree=self.git('rev-parse',self.window_consumption+'^{tree}')
        sibling=self.git('commit-tree',tree,'-p',self.window_publication,'-m','unpublished window sibling')
        self.single_branch_client(sibling)
        with self.assertRaisesRegex(planner.PlanError,'not durable/ancestral'):self.verify()

    def activity_commit(self,status,note,**changes):
        parent=self.git('rev-parse','origin/gpt-dispatch')
        self.git('read-tree',parent)
        self.state.update(executor_status=status,executor_note=note,executor_checkpoint=self.window_checkpoint,**changes)
        self.save_state();self.git('add','CENTRAL/CODEX_JOB_STATE.md')
        commit=self.git('commit-tree',self.git('write-tree'),'-p',parent,'-m',note)
        self.git('update-ref','HEAD',commit)
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',commit)
        self.proof['bounded_repair_terminal_recovery_commit']=commit
        self.git('read-tree',self.window_checkpoint)
        return commit

    def test_interrupted_pause_and_handoff_preserve_history_before_active_consumption(self):
        # Reproduce the STATE-only USER_SOFT_PAUSE 526f05c2 and
        # USER_RECOVER_PLAN 340bfdd4 transitions retained by the real task.
        for note in ('USER_SOFT_PAUSE','USER_RECOVER_PLAN'):
            self.activity_commit('INTERRUPTED',note)
            self.assertEqual(self.paths,self.verify())
        self.activity_commit('ACTIVE','same-lock Continue')
        self.append_repair(cause='TERMINAL_ACTIVITY_LINEAGE')
        self.assertEqual(self.paths,self.verify())

    def test_interrupted_activity_cannot_rewrite_non_activity_authority(self):
        self.activity_commit('INTERRUPTED','forged authority',bounded_repair_authorization_id='FOREIGN')
        with self.assertRaisesRegex(planner.PlanError,'activity rewrote receipt/authority'):self.verify()

    def test_interrupted_activity_cannot_rewrite_receipt(self):
        parent=self.git('rev-parse','origin/gpt-dispatch');self.git('read-tree',parent)
        self.window_receipt['consumption']['terminal_recovery_repairs'].append({'forged':'receipt'})
        self.save_json(self.window_path,self.window_receipt);self.git('add',self.window_path)
        tree=self.git('write-tree');rewritten=self.git('commit-tree',tree,'-p',parent,'-m','receipt-only rewrite')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',rewritten)
        self.activity_commit('INTERRUPTED','pause after unreceipted rewrite')
        with self.assertRaises(planner.PlanError):self.verify()

    def test_additive_repair_consumption_still_requires_active(self):
        self.activity_commit('INTERRUPTED','paused executor')
        self.append_repair(cause='TERMINAL_ACTIVITY_LINEAGE')
        with self.assertRaisesRegex(planner.PlanError,'consumption not ACTIVE'):self.verify()

    def test_activity_lineage_rejects_unknown_status(self):
        self.activity_commit('PENDING','unsupported activity in this repair window')
        with self.assertRaisesRegex(planner.PlanError,'activity status invalid'):self.verify()

    def test_window_rejects_foreign_proof_and_physical_or_index_source_drift(self):
        before=copy.deepcopy(self.proof)
        for key in ('dispatch_lock_commit','bounded_repair_consumption_commit','bounded_repair_prior_authorization_commit'):
            with self.subTest(field=key):
                self.proof[key]=self.base
                with self.assertRaises(planner.PlanError):self.verify()
                self.proof=copy.deepcopy(before)
        p=sorted(self.paths)[0];raw=(self.root/p).read_bytes()
        self.save(p,'unreceipted replacement\n')
        with self.assertRaisesRegex(planner.PlanError,'source drift'):self.verify()
        (self.root/p).write_bytes(raw);self.git('read-tree',self.repair_checkpoint)
        with self.assertRaisesRegex(planner.PlanError,'physical/index'):self.verify()

    def test_window_rejects_forged_and_mixed_outer_bootstrap_aliases(self):
        original=copy.deepcopy(self.proof)
        for key in ('grant','authorization_id','original_authorization_blob','observed_main_head','consumption_parent'):
            self.proof=copy.deepcopy(original);self.proof[self.prefix+'_'+key]='forged'
            with self.assertRaisesRegex(planner.PlanError,'projection differs'):self.verify()
        self.proof=copy.deepcopy(original)
        self.proof['bounded_repair_first_bootstrap']={k:v for k,v in self.proof.items() if k.startswith(self.prefix+'_')}
        with self.assertRaisesRegex(planner.PlanError,'ambiguous bootstrap'):self.verify()

    def append_repair(self, *, cause='TERMINAL_CALLER_RECEIPT_COVERAGE',attempt=1,extra=False):
        parent=self.git('rev-parse','origin/gpt-dispatch')
        prior=self.window_receipt['consumption']['terminal_recovery_repairs']
        old_cp=prior[-1]['main_checkpoint'] if prior else self.window_checkpoint
        self.git('read-tree',old_cp);p='tools/skill_router.py'
        exists=subprocess.run(['git','cat-file','-e',old_cp+':'+p],cwd=self.root,capture_output=True).returncode==0
        # A new source path is legal only if its historical before object exists.
        if not exists:p='tools/execution_planner.py'
        self.save(p,'later terminal repair '+cause+' '+str(attempt)+'\n');self.git('add',p)
        if extra:self.save('tools/foreign.py','foreign\n');self.git('add','tools/foreign.py')
        cp=self.git('commit-tree',self.git('write-tree'),'-p',old_cp,'-m','later source repair')
        paths=self.git('diff','--name-only',old_cp,cp).splitlines()
        row={'root_cause':cause,'attempt':attempt,'expected_dispatch_head':parent,'main_checkpoint':cp,
             'changed_main_paths':paths,'source_before_git_blobs':{q:self.git('rev-parse',old_cp+':'+q) for q in paths if q==p},
             'source_after_git_blobs':{q:self.git('rev-parse',cp+':'+q) for q in paths if q==p}}
        prior.append(row);self.git('read-tree',parent);self.save_json(self.window_path,self.window_receipt)
        blob=self.git('hash-object','-w',self.window_path);self.state['bounded_repair_grant_blob']=blob
        self.save_state();self.git('add','CENTRAL/CODEX_JOB_STATE.md',self.window_path)
        self.git('commit','-m','append durable repair ledger');c=self.git('rev-parse','HEAD')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',c);self.git('read-tree',cp)
        self.proof.update(bounded_repair_grant_blob=blob,bounded_repair_terminal_recovery_commit=c)

    def test_additive_window_repair_keeps_initial_consumption_and_rejects_retry_reset(self):
        self.append_repair();self.assertEqual(self.paths,self.verify())
        self.append_repair(attempt=2);self.assertEqual(self.paths,self.verify())
        self.append_repair(attempt=1)
        with self.assertRaisesRegex(planner.PlanError,'retry exhausted/invalid'):self.verify()

    def test_window_rejects_outside_path(self):
        self.append_repair(extra=True)
        with self.assertRaisesRegex(planner.PlanError,'outside envelope'):self.verify()

    def test_window_rejects_third_attempt_even_with_distinct_source_checkpoint(self):
        self.append_repair(cause='TERMINAL_REPAIR_RECEIPT_PROJECTION',attempt=2)
        self.assertEqual(self.paths,self.verify())
        self.append_repair(cause='TERMINAL_REPAIR_RECEIPT_PROJECTION',attempt=3)
        with self.assertRaisesRegex(planner.PlanError,'retry exhausted/invalid'):self.verify()

    def test_window_recomputes_distinct_root_cause_budget_from_durable_rows(self):
        for i in range(7):self.append_repair(cause='TERMINAL_CAUSE_'+str(i))
        self.assertEqual(self.paths,self.verify())
        self.append_repair(cause='TERMINAL_CAUSE_7')
        with self.assertRaisesRegex(planner.PlanError,'distinct repair budget exhausted'):self.verify()

    def test_prepare_ci_missing_sources_require_exact_consumed_HEAD_and_index(self):
        self.git('update-ref','HEAD',self.window_checkpoint)
        entries={p:('100644',self.git('rev-parse','HEAD:'+p)) for p in self.paths}
        for p in self.paths:(self.root/p).unlink()
        with self.assertRaises(planner.PlanError):self.verify()
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            self.assertEqual(self.paths,planner._bounded_repair_scope(self.root,self.plan,self.proof,_recovery_entries=entries))
            entries[sorted(self.paths)[0]]=('100644','f'*40)
            with self.assertRaisesRegex(planner.PlanError,'HEAD/index identical'):
                planner._bounded_repair_scope(self.root,self.plan,self.proof,_recovery_entries=entries)

    def test_two_additive_receipts_are_not_task_substance(self):
        b=self.binding;p='RESULTS/'+b['task_id']+'.json'
        original={'task_id':b['task_id'],'status':'BLOCKED','terminal_evidence':p[:-5]+'.md',
            'authorized_input_blob':b['input_blob'],'base_commit':b['base_commit'],'original_lock_commit':self.lock,
            'science':{'unchanged':True}}
        after={**copy.deepcopy(original),'terminal_repair_proof':{'actual':'transport'},'terminal_repair_review':{'actual':'review'}}
        self.assertEqual(planner.ExecutionLedger._task_manifest_identity(p,json.dumps(original)),
                         planner.ExecutionLedger._task_manifest_identity(p,json.dumps(after)))
        after['science']['unchanged']=False
        self.assertNotEqual(planner.ExecutionLedger._task_manifest_identity(p,json.dumps(original)),
                            planner.ExecutionLedger._task_manifest_identity(p,json.dumps(after)))


class TerminalRepairReceiptTests(unittest.TestCase):
    """Receipt projection cannot overwrite substantive or sealed native evidence."""
    git=BoundedRepairScopeTests.git
    save=BoundedRepairScopeTests.save
    save_json=BoundedRepairScopeTests.save_json
    commit=BoundedRepairScopeTests.commit

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.git('init','-b','main');self.git('config','user.email','fixture@example.invalid')
        self.git('config','user.name','receipt fixture');self.git('config','core.autocrlf','false')
        self.plan=compile_units();b=self.plan['binding'];self.task=b['task_id'];self.paths=FirstBoundedRepairBootstrapTests.paths
        self.lock='a'*40;self.identity={'task_id':self.task,'input_blob':b['input_blob'],
            'base_commit':b['base_commit'],'original_lock_commit':self.lock}
        outputs={'result':{'status':'PASS','unresolved_findings':0}}
        self.plan['ledger']['units']['BLOCKER_TERMINAL_PATH_REVIEW']={'state':'DONE','outputs':outputs,
            'output_fingerprint':planner.digest(outputs)};planner._seal(self.plan)
        self.root_path='RESULTS/'+self.task+'.json';self.old_path='DATA/Download/'+self.task+'/old.json'
        self.grant_path='DATA/Download/'+self.task+'/window.json'
        self.original={'schema_version':3,'task_id':self.task,'status':'BLOCKED','authorized_input_blob':b['input_blob'],
            'base_commit':b['base_commit'],'original_lock_commit':self.lock,'execution_plan':self.plan,
            'terminal_evidence':'RESULTS/'+self.task+'.md','terminal_path_review':{'preserved':'sealed'}}
        self.save_json(self.root_path,self.original)
        for p in self.paths:self.save(p,'reviewed source\n')
        for p in ('CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json','CENTRAL/CURRENT_STATUS.md',
                  'CENTRAL/ARCHITECTURE_REVIEW_STATE.json',self.original['terminal_evidence']):self.save(p,'preserved closure\n')
        self.save_json(self.old_path,{'consumption':{'main_checkpoint':'b'*40}});self.checkpoint=self.commit('original closure')
        boot={k:'c'*40 for k in ('grant_publication_commit','consumption_commit','checkpoint','grant_blob')}
        old={'dispatch_lock_commit':self.lock,'bounded_repair_grant':self.old_path,
             'bounded_repair_consumption_commit':self.checkpoint,'bounded_repair_grant_publication_commit':'d'*40,
             'bounded_repair_grant_blob':'e'*40}
        self.proof={'dispatch_lock_commit':self.lock,**{'first_bounded_repair_bootstrap_'+k:v for k,v in boot.items()},
            'bounded_repair_grant':self.grant_path,'bounded_repair_previous_proof':old}
        packaging={'observed_main_head':self.checkpoint,'task_id':self.task,
            'current_input_blob':b['input_blob'],'running_main_base':b['base_commit'],'original_lock_commit':self.lock,
            'terminal_packaging_after_repair':{'allowed_existing_plan_scope_paths':[self.root_path],
                'allowed_receipt_fields':['terminal_repair_proof','terminal_repair_review'],
                'original_terminal_path_review_must_remain_unchanged':True,'execution_plan_and_done_ledger_must_remain_unchanged':True,
                'active_job_contract_rewrite_for_transport_forbidden':True},
            'required_repair_lineage':{'first_bootstrap':{'grant_publication_commit':boot['grant_publication_commit'],
                'consumption_commit':boot['consumption_commit'],'main_checkpoint':boot['checkpoint'],'consumed_grant_blob':boot['grant_blob']},
                'historical_certificate':{'grant_publication_commit':old['bounded_repair_grant_publication_commit'],
                    'consumption_commit':self.checkpoint,'main_checkpoint':'b'*40,'consumed_grant_blob':old['bounded_repair_grant_blob']}}}
        self.save_json('DATA/Download/'+self.task+'/terminal-repair-lineage-review-packaging-authorization.json',packaging)
        packaging_commit=self.commit('exact packaging authorization')
        grant={k:packaging[k] for k in ('task_id','current_input_blob','running_main_base','original_lock_commit','observed_main_head')}
        grant.update(terminal_recovery_umbrella={},expected_dispatch_head=packaging_commit)
        self.save_json(self.grant_path,grant);pub=self.commit('window authorization')
        self.proof['bounded_repair_grant_publication_commit']=pub
        self.manifest={**copy.deepcopy(self.original),'terminal_repair_proof':{'schema':'TERMINAL_REPAIR_PROOF_V1',
            **self.identity,'original_manifest_checkpoint':self.checkpoint,'proof':self.proof},
            'terminal_repair_review':{'schema':'TERMINAL_REPAIR_REVIEW_V1',**self.identity,
                'sealed_review_unit_id':'BLOCKER_TERMINAL_PATH_REVIEW','sealed_review_output_fingerprint':planner.digest(outputs),
                'plan_sha256':self.plan['plan_sha256'],'proof_sha256':planner.digest(self.proof),'reviewed_main_sha':pub,
                'native_runtime':{'source':'NATIVE_TURN_CONTEXT','model':'gpt-6.1-sol','reasoning':'xhigh',
                    'turn_id':'native-review-turn','thread_id':'independent-child','parent_thread_id':b['executor_thread_id'],'agent_path':'/root/reviewer'},
                'read_only':True,'result':'PASS','unresolved_findings':0,
                'source_bindings':{p:{'hash_mode':'UTF8_LF','sha256':hashlib.sha256((self.root/p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()} for p in self.paths}}}

    def verify(self,metadata=None):
        # Immutable consumed source-chain verification is independently exercised
        # above with actual Git checkpoints; isolate receipt packaging here.
        with patch.object(planner,'_bounded_repair_scope',return_value=self.paths):
            return planner._terminal_repair_metadata(self.root,self.manifest,metadata or {},self.plan)

    def test_additive_exact_receipts_merge_only_verified_proof(self):
        self.assertEqual(self.proof,self.verify())

    def test_review_recovers_exact_intermediate_parent_in_depth_one_clone(self):
        self.save_json(self.root_path,{**self.original,'terminal_repair_proof':{'intermediate':1}})
        self.commit('first receipt-only package')
        self.save_json(self.root_path,self.manifest);self.commit('second receipt-only package')
        source=self.root;clone=source.parent/(source.name+'-shallow')
        self.addCleanup(lambda:__import__('shutil').rmtree(clone,ignore_errors=True))
        subprocess.run(['git','clone','--depth=1',source.as_uri(),str(clone)],check=True,capture_output=True)
        self.root=clone
        self.assertEqual('true',self.git('rev-parse','--is-shallow-repository'))
        self.assertEqual(self.proof,self.verify())

    def test_missing_unknown_foreign_conflicting_proof_rejected(self):
        original=copy.deepcopy(self.manifest)
        self.manifest.pop('terminal_repair_review')
        with self.assertRaisesRegex(planner.PlanError,'both BLOCKED'):self.verify()
        self.manifest=copy.deepcopy(original);self.manifest['terminal_repair_proof']['proof']['forged_scope']='MODEL/**'
        with self.assertRaisesRegex(planner.PlanError,'unknown proof'):self.verify()
        self.manifest=copy.deepcopy(original);self.manifest['terminal_repair_proof']['input_blob']='f'*40
        with self.assertRaisesRegex(planner.PlanError,'identity/schema'):self.verify()
        self.manifest=copy.deepcopy(original)
        with self.assertRaisesRegex(planner.PlanError,'conflicting'):self.verify({'dispatch_lock_commit':'f'*40})

    def test_stale_foreign_non_native_or_unresolved_review_rejected(self):
        original=copy.deepcopy(self.manifest)
        for key,value in [('proof_sha256','f'*64),('sealed_review_output_fingerprint','f'*64),
                          ('read_only',False),('unresolved_findings',1),('source_bindings',{})]:
            with self.subTest(field=key):
                self.manifest=copy.deepcopy(original);self.manifest['terminal_repair_review'][key]=value
                with self.assertRaises(planner.PlanError):self.verify()
        self.manifest=copy.deepcopy(original);self.manifest['terminal_repair_review']['native_runtime']['model']='foreign-model'
        with self.assertRaisesRegex(planner.PlanError,'native'):self.verify()
        self.manifest=copy.deepcopy(original);self.save('tools/execution_planner.py','changed after review\n')
        with self.assertRaisesRegex(planner.PlanError,'physical source drift'):self.verify()

    def test_original_review_ledger_and_lifecycle_cannot_be_overwritten(self):
        original=copy.deepcopy(self.manifest)
        for key in ('terminal_path_review','execution_plan'):
            self.manifest=copy.deepcopy(original);self.manifest[key]={'replaced':'forged'}
            with self.assertRaisesRegex(planner.PlanError,'sealed manifest/ledger'):self.verify()
        self.manifest=copy.deepcopy(original);self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json','transport proof here\n')
        with self.assertRaisesRegex(planner.PlanError,'lifecycle/report drift'):self.verify()

    def test_packaging_path_cannot_rewrite_architecture_lifecycle_substance(self):
        self.save('CENTRAL/ARCHITECTURE_REVIEW_STATE.json','foreign lifecycle substance\n')
        with self.assertRaisesRegex(planner.PlanError,'lifecycle/report drift'):self.verify()

    def test_transient_lifecycle_rewrite_and_restore_does_not_erase_history(self):
        p='CENTRAL/ARCHITECTURE_REVIEW_STATE.json';raw=(self.root/p).read_bytes()
        self.save(p,'transient foreign lifecycle\n');self.commit('foreign lifecycle packaging')
        (self.root/p).write_bytes(raw);self.commit('restore lifecycle packaging')
        with self.assertRaisesRegex(planner.PlanError,'historical lifecycle/manifest substance drift'):self.verify()


class HistoricalBlockedCertificateRecoveryTests(unittest.TestCase):
    """A sealed old task is independent of the successor acquired-base pointer."""
    git = BoundedRepairScopeTests.git
    save = BoundedRepairScopeTests.save
    save_json = BoundedRepairScopeTests.save_json
    commit = BoundedRepairScopeTests.commit

    def document_plan(self, task, base, reads):
        m=metadata();m.update(task_id=task,dispatch_base_commit=base,
            input_blob=self.git('rev-parse',base+':CENTRAL/CODEX_INPUT.md'),execution_checkout=str(self.root))
        row={'unit_id':'ARCHIVE_READ','goal':'Read exact historical certificate','task_type':'documentation',
            'reads':reads,'validates':[],'mutates':[],'reserved':[],'actions':[],'inputs':{},
            'outputs':['value'],'side_effects':[]}
        return planner.compile_plan(ROOT,m,intent(),{'reads':reads,'mutations':[],'validations':[],
            'artifacts':[]},units=[row],adviser=lambda _: {'result':{'choice':'CANONICAL'},'confidence':.8})

    def save_state(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.git('init','-b','main');self.git('config','user.email','fixture@example.invalid')
        self.git('config','user.name','historical certificate fixture');self.git('config','core.autocrlf','false')
        self.save('CENTRAL/CODEX_INPUT.md','historical exact input')
        self.save(planner.PLANNER_SKILL,(ROOT/planner.PLANNER_SKILL).read_text(encoding='utf8'))
        self.old_task='HISTORICAL-BLOCKED';self.state={'status':'READY','task_id':self.old_task}
        self.save_state();self.old_base=self.commit('historical base')
        self.old=self.document_plan(self.old_task,self.old_base,[]);b=self.old['binding']
        self.state={'status':'RUNNING','task_id':self.old_task,'running_input_blob':b['input_blob'],
            'running_main_base':self.old_base,'executor_thread_id':b['executor_thread_id']}
        self.save_state();self.lock=self.commit('historical lock')
        self.old_path='TEMPORARY/'+self.old_task+'/execution-plan.json';self.save_json(self.old_path,self.old)
        self.blob=self.git('hash-object','-w',self.old_path)
        self.state.update(execution_plan_path=self.old_path,execution_plan_blob=self.blob,
            execution_plan_version=str(self.old['version']),execution_plan_sha256=self.old['plan_sha256'])
        self.save_state();self.publication=self.commit('historical published plan')
        self.owner='RESULTS/'+self.old_task+'.json'
        self.archive={'task_id':self.old_task,'status':'BLOCKED','authorized_input_blob':b['input_blob'],
            'base_commit':self.old_base,'executor_thread_id':b['executor_thread_id'],'original_lock_commit':self.lock,
            'execution_plan':self.old,'unfinished_plan_units':['ARCHIVE_READ'],
            'execution_plan_role':{'role':'TERMINAL_CANONICAL_LEDGER','active_authority':True,
                'source_blob':self.blob,'publication_commit':self.publication},
            'final_execution_plan_publication':{'execution_plan_path':self.old_path,'execution_plan_blob':self.blob,
                'execution_plan_version':str(self.old['version']),'execution_plan_sha256':self.old['plan_sha256'],
                'execution_plan_dispatch_commit':self.publication}}
        self.save_json(self.owner,self.archive)
        self.save_json('CENTRAL/ACTIVE_JOB_CONTRACT.json',{'task_id':'INTERVENING-COMPLETE','status':'COMPLETE',
            'current_task':{'task_id':'INTERVENING-COMPLETE','status':'COMPLETE'}})
        self.save('CENTRAL/CODEX_INPUT.md','successor exact input');self.base=self.commit('later acquired main base')
        self.plan=self.document_plan('PLANNER-FIXTURE',self.base,[self.owner])

    def recover(self):
        entries={}
        for row in subprocess.check_output(['git','ls-files','--stage','-z'],cwd=self.root).split(b'\0'):
            if not row:continue
            header,path=row.split(b'\t');mode,blob,stage=header.decode().split()
            entries[path.decode()]=(mode,blob)
        return planner.committed_dependency_paths(self.root,self.plan,{'task_id':self.plan['binding']['task_id']},
            entries,self.plan['skills'])

    def test_historical_blocked_owner_survives_later_completed_pointer(self):
        try:paths=self.recover()
        except planner.PlanError as error:self.fail('sealed historical certificate rejected: '+str(error))
        self.assertIn(self.owner,paths)

    def test_historical_failed_modern_certificate_is_sealed_not_live(self):
        self.archive['status']='FAILED'
        self.archive['execution_plan_role'].pop('publication_commit')
        self.archive['execution_plan_role']['source_publication']=self.publication
        self.archive['final_execution_plan_publication']={'commit':self.publication,'blob':self.blob,
            'version':self.old['version'],'sha256':self.old['plan_sha256']}
        self.altered_archive();self.assertIn(self.owner,self.recover())

    def altered_archive(self):
        self.save_json(self.owner,self.archive);self.base=self.commit('substituted archive at acquired base')
        self.plan=self.document_plan('PLANNER-FIXTURE',self.base,[self.owner])

    def test_altered_task_input_base_lock_thread_ledger_role_or_publication_rejected(self):
        mutations=[lambda a:a.update(task_id='FOREIGN'),lambda a:a.update(authorized_input_blob='f'*40),
            lambda a:a.update(base_commit=self.base),lambda a:a.update(original_lock_commit=self.publication),
            lambda a:a.update(executor_thread_id='foreign'),lambda a:a.update(unfinished_plan_units=[]),
            lambda a:a['execution_plan_role'].update(role='LIVE_PLAN'),
            lambda a:a['execution_plan_role'].update(source_blob='f'*40),
            lambda a:a['execution_plan'].update(version=99),
            lambda a:a['execution_plan'].update(plan_sha256='f'*64),
            lambda a:a['final_execution_plan_publication'].update(execution_plan_version='99'),
            lambda a:a['final_execution_plan_publication'].update(execution_plan_dispatch_commit=self.lock)]
        original=copy.deepcopy(self.archive)
        for mutate in mutations:
            with self.subTest(mutation=mutations.index(mutate)):
                self.archive=copy.deepcopy(original);mutate(self.archive);self.altered_archive()
                with self.assertRaises((planner.PlanError,subprocess.CalledProcessError)):self.recover()

    def test_missing_published_plan_evidence_rejected(self):
        self.archive['execution_plan_role']['publication_commit']=self.lock
        self.archive['final_execution_plan_publication']['execution_plan_dispatch_commit']=self.lock
        self.altered_archive()
        with self.assertRaises((planner.PlanError,subprocess.CalledProcessError)):self.recover()

    def test_foreign_published_control_evidence_rejected(self):
        self.state['task_id']='FOREIGN';self.save_state()
        self.save('CENTRAL/CODEX_INPUT.md','historical exact input')
        foreign=self.commit('foreign published control')
        self.archive['execution_plan_role']['publication_commit']=foreign
        self.archive['final_execution_plan_publication']['execution_plan_dispatch_commit']=foreign
        self.altered_archive()
        with self.assertRaises(planner.PlanError):self.recover()

    def test_identical_unpublished_lock_outside_publication_ancestry_rejected(self):
        tree=self.git('rev-parse',self.lock+'^{tree}')
        fork=self.git('commit-tree',tree,'-p',self.old_base,'-m','unpublished lock with identical identity')
        self.archive['original_lock_commit']=fork;self.altered_archive()
        with self.assertRaisesRegex(planner.PlanError,'lock.*ancestry'):self.recover()


class RetryAppendAuthorityTests(unittest.TestCase):
    """Disposable Git objects prove exact grant, journal and four-file scope."""
    def setUp(self):
        from tools.retry_guard import initialize,register_work_unit,encode,digest
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.git('init','-b','main');self.git('config','user.email','fixture@example.invalid')
        self.git('config','user.name','retry append fixture');self.git('config','core.autocrlf','false')
        self.save('CENTRAL/CODEX_INPUT.md','fixture exact input')
        for path in planner.RETRY_APPEND_PATHS:self.save(path,'original source\n')
        self.base=self.commit('initial exact source');blob=self.git('rev-parse',self.base+':CENTRAL/CODEX_INPUT.md')
        self.binding={**metadata(),'base_commit':self.base,'input_blob':blob,'execution_checkout':str(self.root)}
        self.state={'status':'RUNNING','executor_status':'ACTIVE','task_id':self.binding['task_id'],
            'running_input_blob':blob,'running_main_base':self.base,'executor_thread_id':self.binding['executor_thread_id'],
            'execution_checkout':str(self.root)}
        self.save_state();self.lock=self.commit('original RUNNING')
        row=unit('NEW',mutation='RESULTS/new.json');row['argv']=[sys.executable,'fixture-command.py']
        md={**metadata(),'dispatch_base_commit':self.base,'input_blob':blob,'execution_checkout':str(self.root)}
        self.plan=planner.compile_plan(ROOT,md,intent(),{'reads':[],'validations':[],'artifacts':[],
            'mutations':row['mutates']},units=[row])
        self.binding=self.plan['binding']
        self.plan_path='TEMPORARY/'+self.binding['task_id']+'/execution-plan.json'
        self.save_json(self.plan_path,self.plan);plan_blob=self.git('hash-object','-w',self.plan_path)
        journal=initialize({'task_id':self.binding['task_id'],'input_blob':blob,'base':self.base,'ingress_blob':'c'*40},
            {'OLD':{'goal':'Old protocol','scope_paths':['old.json'],'roots':{'R':{'cause':'old cause'}},
                'paths':{'A':{'mechanism':'old','assumption':'old inputs','disposition':'AUTHORIZED_ACTIONABLE',
                    'argv':['old-command'],'unblock':'old unblock'}}}},2)
        self.before=journal;self.state.update(execution_plan_path=self.plan_path,execution_plan_blob=plan_blob,
            execution_plan_version=str(self.plan['version']),execution_plan_sha256=self.plan['plan_sha256'],retry_accounting_b64=encode(journal))
        self.save_state();self.parent=self.commit('pending original journal')
        self.path='DATA/Download/'+self.binding['task_id']+'/retry-append.json'
        self.grant={'schema_version':1,'kind':'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR','authorization_id':'FIXTURE_APPEND',
            'task_id':self.binding['task_id'],'current_input_blob':blob,'running_main_base':self.base,
            'executor_thread_id':self.binding['executor_thread_id'],'execution_checkout':str(self.root),
            'target_repo':self.binding['target_repo'],'preserve_status':'RUNNING','preserve_research_intent':True,
            'preserve_job':self.binding['mainline_job'],'original_lock_commit':self.lock,
            'observed_main_head':self.base,'expected_dispatch_head':self.parent,
            'user_authority':{'source':'DIRECT_USER_MESSAGE','original_user_message':'Go'},
            'no_new_top_level_task':True,'no_second_preflight':True,'no_retry_budget_reset':True,
            'preserve_execution_plan':{'path':self.plan_path,'blob':plan_blob,'version':self.plan['version'],'sha256':self.plan['plan_sha256']},
            'one_time_bounded_repair':{'authorized':True,'max_consumptions':1,
                'allowed_main_paths':sorted(planner.RETRY_APPEND_PATHS),
                'allowed_control_plane_paths':['CENTRAL/CODEX_JOB_STATE.md',self.path]}}
        self.save_json(self.path,self.grant);self.original_blob=self.git('hash-object','-w',self.path)
        self.state.update(retry_journal_append_grant=self.path,retry_journal_append_grant_blob=self.original_blob,
            retry_journal_append_grant_consumed='false',retry_journal_append_authorization_id='FIXTURE_APPEND')
        self.save_state();self.publication=self.commit('exact append authorization')
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            definition=planner._compiled_retry_definition(self.root,self.plan,'NEW',row['argv'])
        self.event={'kind':'REGISTER_WORK_UNIT','unit':'NEW','definition':definition,'argv':row['argv'],
            'publication_commit':self.publication,'grant_publication_commit':self.publication,
            'plan_blob':plan_blob,'plan_sha256':self.plan['plan_sha256'],
            'unit_sha256':planner.digest(self.plan['units_by_id']['NEW']),
            'original_lock_commit':self.lock,'authorization_blob':self.original_blob}
        self.after=copy.deepcopy(journal);self.after['events'].append(self.event)
        self.git('read-tree',self.base)
        for path in planner.RETRY_APPEND_PATHS:self.save(path,'repaired source\n');self.git('add',path)
        tree=self.git('write-tree');self.checkpoint=self.git('commit-tree',tree,'-p',self.base,'-m','four file repair')
        self.git('read-tree',self.publication)
        self.receipt={**copy.deepcopy(self.grant),'consumption':{'count':1,'original_authorization_blob':self.original_blob,
            'main_checkpoint':self.checkpoint,'changed_main_paths':sorted(planner.RETRY_APPEND_PATHS),
            'retry_journal_before_sha256':digest(self.before),'retry_journal_registered_sha256':digest(self.after),
            'registered_unit':'NEW'}}
        self.proof={'dispatch_lock_commit':self.lock,'retry_journal_append_grant_publication_commit':self.publication,
            'retry_journal_append_original_authorization_blob':self.original_blob,
            'retry_journal_append_authorization_id':'FIXTURE_APPEND'}
        self.republish()

    def tearDown(self):self.temp.cleanup()
    def git(self,*args):return subprocess.check_output(['git',*args],cwd=self.root,stderr=subprocess.PIPE).decode().strip()
    def save(self,path,text):
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
    def save_json(self,path,value):self.save(path,json.dumps(value,indent=2)+'\n')
    def save_state(self):self.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')
    def commit(self,message):self.git('add','.');self.git('commit','-m',message);return self.git('rev-parse','HEAD')
    def republish(self):
        from tools.retry_guard import encode
        self.save_json(self.path,self.receipt);blob=self.git('hash-object','-w',self.path)
        self.state.update(retry_journal_append_grant_blob=blob,retry_journal_append_grant_consumed='true',
            retry_accounting_b64=encode(self.after));self.save_state()
        self.proof.update(retry_journal_append_grant_blob=blob,
            retry_journal_append_consumption_commit=self.commit('consumption fixture'))
    def verify(self):
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)):
            return planner._retry_append_repair(self.root,self.plan,self.proof)

    def test_exact_four_file_consumption_passes(self):
        replacements,base,paths=self.verify()
        self.assertEqual(planner.RETRY_APPEND_PATHS,paths);self.assertEqual(self.base,base)
        self.assertEqual(4,len(replacements))

    def test_absent_grant_does_not_add_scope(self):
        self.assertEqual(({},None,set()),planner._retry_append_repair(self.root,self.plan,{}))

    def test_foreign_authority_identity_and_duplicate_consumption_reject(self):
        for field,bad in [('task_id','foreign'),('current_input_blob','e'*40),('executor_thread_id','foreign'),
                          ('original_lock_commit','e'*40)]:
            with self.subTest(field=field):
                old=self.receipt[field];self.receipt[field]=bad;self.republish()
                with self.assertRaises(planner.PlanError):self.verify()
                self.receipt[field]=old
        self.receipt['consumption']['count']=2;self.republish()
        with self.assertRaises(planner.PlanError):self.verify()

    def test_old_plan_counter_events_and_new_event_tampering_reject(self):
        for mutate in (lambda x:x['plan']['OLD'].update(goal='changed'),
                       lambda x:x.update(automatic_retries=99),lambda x:x['events'].append({'kind':'RESULT'})):
            old=copy.deepcopy(self.after);mutate(self.after);self.republish()
            with self.assertRaises(planner.PlanError):self.verify()
            self.after=old

    def test_seventh_path_or_wrong_parent_and_byte_drift_reject(self):
        self.receipt['consumption']['changed_main_paths'].append('tools/extra.py');self.republish()
        with self.assertRaises(planner.PlanError):self.verify()
        self.receipt['consumption']['changed_main_paths'].pop();self.republish()
        self.save('tools/retry_guard.py','drift')
        with self.assertRaisesRegex(planner.PlanError,'bytes drift'):self.verify()

    def test_registered_definition_and_published_intent_drift_reject(self):
        from tools.retry_guard import digest
        for field,bad in [('argv',['changed']),('plan_blob','e'*40),('authorization_blob','e'*40),
                          ('grant_publication_commit','e'*40),('unit_sha256','e'*64)]:
            with self.subTest(field=field):
                old=copy.deepcopy(self.after);self.after['events'][-1][field]=bad
                self.receipt['consumption']['retry_journal_registered_sha256']=digest(self.after);self.republish()
                with self.assertRaises((planner.PlanError,subprocess.CalledProcessError)):self.verify()
                self.after=old


class RetryCompiledDefinitionTests(unittest.TestCase):
    def setUp(self):
        self.plan=compile_units();self.row=self.plan['units_by_id']['U1']
        self.argv=[sys.executable,'-X','utf8','-m','CODE.research.job4_rotation_cost_stress','--repo',str(ROOT)]
        self.row['reads']=['CODE/research/job4_rotation_cost_stress.py']

    def test_exact_declared_source_command_passes(self):
        d=planner._compiled_retry_definition(ROOT,self.plan,'U1',self.argv)
        self.assertEqual(self.argv,d['paths']['CANONICAL_SOURCE_BOUND_ENGINE']['argv'])

    def test_historical_definition_verification_is_independent_of_ci_checkout_and_python(self):
        self.plan['binding']['execution_checkout']='C:/original-owner/repo'
        argv=[r'C:\original-owner\python.exe',*self.argv[1:-1],r'C:\original-owner\repo']
        d=planner._compiled_retry_definition(ROOT,self.plan,'U1',argv)
        self.assertEqual(argv,d['paths']['CANONICAL_SOURCE_BOUND_ENGINE']['argv'])

    def test_extra_knob_shell_unknown_source_and_foreign_checkout_reject(self):
        for argv in (self.argv+['--cost','99'],[sys.executable,'-c','print(1)'],
                     self.argv[:4]+['CODE.research.undeclared']+self.argv[5:],self.argv[:-1]+['foreign']):
            with self.subTest(argv=argv),self.assertRaises(planner.PlanError):
                planner._compiled_retry_definition(ROOT,self.plan,'U1',argv)

    def test_out_of_intent_reserved_completed_and_unknown_unit_reject(self):
        self.row['mutates']=['CENTRAL/WORKSPACE_POLICY.md'];self.row['side_effects']=self.row['mutates']
        with self.assertRaises(planner.PlanError):planner._compiled_retry_definition(ROOT,self.plan,'U1',self.argv)
        self.plan=compile_units();self.plan['ledger']['units']['U1']={'state':'DONE'}
        for uid in ('U1','RENAMED'):
            with self.assertRaises(planner.PlanError):planner._compiled_retry_definition(ROOT,self.plan,uid,self.argv)


class TerminalTests(unittest.TestCase):
    def test_output_fingerprint_cannot_disagree_with_recorded_output(self):
        ledger = self.completed()
        ledger.plan['ledger']['units']['U1']['outputs']['value'] = 99
        facts = {'changed_paths': [], 'acceptance': {'bounded tests PASS': True},
                 'check_receipts': {c['key']: {'state': 'PASS', 'fingerprint': c['fingerprint']} for c in ledger.plan['checks']}}
        with self.assertRaisesRegex(planner.PlanError, 'output fingerprint'):
            planner.verify_terminal(ledger.plan, facts)

    def completed(self):
        ledger = planner.ExecutionLedger(compile_units())
        u = ledger.plan['units'][0]
        ledger.record_unit(u['unit_id'], {'value': 1, 'unconsumed': 1}, runtime_profile=u['runtime']['effective_profile'])
        return ledger

    def test_terminal_verifies_not_executes_and_catches_extra_unit_skill_or_mutation(self):
        ledger = self.completed()
        facts = {'changed_paths': ['tools/fixture.py'], 'acceptance': {'bounded tests PASS': True},
                 'check_receipts': {c['key']: {'state': 'PASS', 'fingerprint': c['fingerprint']} for c in ledger.plan['checks']}}
        self.assertEqual('PASS', planner.verify_terminal(ledger.plan, facts)['status'])
        for delta in [{'changed_paths': ['MODEL/ghost.json']}, {'extra_units': ['GHOST']}, {'extra_skills': ['SKILLS/backup/SKILL.md']}]:
            with self.subTest(delta=delta), self.assertRaises(planner.PlanError): planner.verify_terminal(ledger.plan, {**facts, **delta})
        ledger.plan['ledger']['executions'].append(copy.deepcopy(ledger.plan['ledger']['executions'][0]))
        with self.assertRaisesRegex(planner.PlanError, 'extra execution'): planner.verify_terminal(ledger.plan, facts)

    def test_terminal_requires_dependency_receipts_acceptance_and_sealed_version_chain(self):
        ledger = self.completed()
        with self.assertRaises(planner.PlanError): planner.verify_terminal(ledger.plan, {'changed_paths': [], 'acceptance': {}})
        ledger.plan['amendments'].append({'version': 99, 'reason': 'forged'})
        with self.assertRaisesRegex(planner.PlanError, 'version'): planner.verify_plan(ledger.plan)


class CanonicalReferenceTransportTests(unittest.TestCase):
    """Exact real Git transport; existing package tests retain domain gates."""
    def setUp(self):
        from tests.test_workflow_skill_integration_v2 import RunningCheckpointCITests
        self.fixture = RunningCheckpointCITests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.tearDown)
        self.root = self.fixture.root
        self.md = copy.deepcopy(self.fixture.md)
        self.ref = {k: self.md[k] for k in ('execution_plan_path', 'execution_plan_blob',
            'execution_plan_version', 'execution_plan_sha256', 'execution_plan_dispatch_commit')}
        self.manifest = {'task_id': self.md['task_id'], 'status': 'RUNNING',
            'authorized_input_blob': self.md['input_blob'],
            'original_lock_commit': self.fixture.lock,
            'current_execution_plan_reference': copy.deepcopy(self.ref)}

    def resolve(self):
        return planner.resolve_task_plan(self.root, self.manifest, self.md)

    def test_reference_only_loads_exact_published_plan(self):
        self.assertEqual(self.fixture.plan, self.resolve())
        self.assertNotIn('execution_plan', self.manifest)

    def test_running_input_blob_and_terminal_authorized_alias_bind_literally(self):
        self.manifest['input_blob']=self.manifest.pop('authorized_input_blob')
        self.assertEqual(self.fixture.plan,self.resolve())
        self.manifest['authorized_input_blob']='c'*40
        with self.assertRaises(planner.PlanError):self.resolve()

    def test_each_missing_reference_field_rejects(self):
        for key in self.ref:
            with self.subTest(key=key):
                original = copy.deepcopy(self.manifest)
                self.manifest['current_execution_plan_reference'].pop(key)
                with self.assertRaises(planner.PlanError): self.resolve()
                self.manifest = original

    def test_each_changed_reference_rejects(self):
        for key in self.ref:
            with self.subTest(key=key):
                original = copy.deepcopy(self.manifest)
                self.manifest['current_execution_plan_reference'][key] = 'foreign'
                with self.assertRaises(planner.PlanError): self.resolve()
                self.manifest = original

    def test_unpublished_blob_and_matching_local_pointer_still_reject(self):
        self.md['execution_plan_dispatch_commit'] = self.fixture.base
        self.manifest['current_execution_plan_reference']['execution_plan_dispatch_commit'] = self.fixture.base
        with self.assertRaises(planner.PlanError): self.resolve()

    def test_extra_reference_field_rejects(self):
        self.manifest['current_execution_plan_reference']['permission'] = True
        with self.assertRaises(planner.PlanError): self.resolve()

    def test_foreign_root_identity_and_lock_reject(self):
        for field, value in [('task_id', 'foreign'), ('authorized_input_blob', 'c'*40),
                             ('original_lock_commit', 'c'*40)]:
            with self.subTest(field=field):
                original = copy.deepcopy(self.manifest)
                self.manifest[field] = value
                with self.assertRaises(planner.PlanError): self.resolve()
                self.manifest = original

    def test_published_foreign_state_rejects_even_when_pointer_matches(self):
        self.fixture.state['executor_thread_id'] = 'foreign'
        self.fixture.save_state()
        self.fixture.git('add', '.')
        self.fixture.git('commit', '-m', 'foreign owner publication')
        changed = self.fixture.git('rev-parse', 'HEAD')
        self.md['execution_plan_dispatch_commit'] = changed
        self.manifest['current_execution_plan_reference']['execution_plan_dispatch_commit'] = changed
        with self.assertRaises(planner.PlanError): self.resolve()

    def test_duplicate_manifest_fields_fail_at_both_load_seams(self):
        path = self.root/'RESULTS/duplicate.json'
        path.parent.mkdir(exist_ok=True)
        path.write_text('{"current_execution_plan_reference":{},"current_execution_plan_reference":{}}')
        with self.assertRaises(planner.PlanError): planner.load_task_manifest(path)

    def test_historical_embedded_plan_requires_exact_inactive_checkpoint(self):
        self.fixture.save('RESULTS/PLANNER-FIXTURE.json', json.dumps({'execution_plan':self.fixture.plan}))
        self.fixture.git('add', '.')
        self.fixture.git('commit', '-m', 'historical observation')
        checkpoint = self.fixture.git('rev-parse', 'HEAD')
        self.manifest['execution_plan'] = copy.deepcopy(self.fixture.plan)
        self.manifest['execution_plan_role'] = {'role':'IMMUTABLE_HISTORICAL_CHECKPOINT_SNAPSHOT',
            'active_authority':False, 'main_checkpoint':checkpoint, 'version':self.fixture.plan['version']}
        self.assertEqual(self.fixture.plan, self.resolve())
        self.manifest['execution_plan']['goal'] = 'altered history'
        with self.assertRaises(planner.PlanError): self.resolve()

    def test_inactive_history_cannot_replace_missing_current_reference(self):
        self.manifest.pop('current_execution_plan_reference')
        self.manifest['execution_plan'] = copy.deepcopy(self.fixture.plan)
        self.manifest['execution_plan_role'] = {'active_authority':False}
        with self.assertRaises(planner.PlanError): self.resolve()


class TerminalReferenceGrantTests(unittest.TestCase):
    """One-use successor receipts must preserve every prior control object."""
    def setUp(self):
        CanonicalReferenceTransportTests.setUp(self)
        self.path='DATA/Download/PLANNER-FIXTURE/w14-independent-review-terminal-reference-authorization.json'
        self.prefix='w14_review_terminal_reference'
        paths={'tools/execution_planner.py','tools/skill_router.py',
               'tests/test_execution_planner.py','tests/test_workflow_skill_integration_v2.py'}
        for path in paths:self.fixture.save(path,'before\n')
        self.fixture.git('add','.')
        self.fixture.git('commit','-m','observed source checkpoint')
        self.observed=self.fixture.git('rev-parse','HEAD')
        binding=self.fixture.plan['binding']
        self.grant=dict(schema_version=1,kind='USER_EXPLICIT_SAME_LOCK_BOUNDED_REVIEW_AND_REPAIR',
            authorization_id='EXACT_W14_REFERENCE_FIXTURE',task_id=binding['task_id'],
            current_input_blob=binding['input_blob'],running_main_base=binding['base_commit'],
            original_lock_commit=self.fixture.lock,observed_main_head=self.observed,
            executor_thread_id=binding['executor_thread_id'],execution_checkout=binding['execution_checkout'],
            target_repo=binding['target_repo'],preserve_job=binding['mainline_job'],preserve_status='RUNNING',
            preserve_research_intent=True,user_authority=dict(source='DIRECT_USER_MESSAGE',original_user_message='Go',approved_context='Exact bounded four-file reference repair and one read-only reviewer.'),
            preserve_execution_plan=dict(path=self.ref['execution_plan_path'],blob=self.ref['execution_plan_blob'],version=self.fixture.plan['version'],sha256=self.fixture.plan['plan_sha256'],publication_commit=self.fixture.publication),
            independent_review_authorization=dict(authorized=True,max_reviewers=1,mode='READ_ONLY',canonical_write_permission=False),
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(paths),allowed_control_plane_paths=['CENTRAL/CODEX_JOB_STATE.md',self.path]),consumption=dict(count=0))
        self.fixture.save(self.path,json.dumps(self.grant))
        self.fixture.state.update({self.prefix+'_grant':self.path,self.prefix+'_authorization_id':self.grant['authorization_id'],self.prefix+'_grant_consumed':'false',self.prefix+'_observed_main_head':self.observed})
        self.fixture.state['retry_accounting_b64']='original-immutable-journal-and-counters'
        self.fixture.save_state();self.fixture.git('add','.')
        self.fixture.git('commit','-m','coordinator grant')
        self.grant_pub=self.fixture.git('rev-parse','HEAD')
        original=self.fixture.git('rev-parse',self.grant_pub+':'+self.path)
        before={p:self.fixture.git('rev-parse',self.observed+':'+p) for p in paths}
        for path in paths:self.fixture.save(path,'after\n')
        self.fixture.git('read-tree',self.observed)
        self.fixture.git('add','tools','tests')
        tree=self.fixture.git('write-tree')
        self.checkpoint=self.fixture.git('commit-tree',tree,'-p',self.observed,'-m','exact four-file fix')
        self.fixture.git('read-tree',self.grant_pub)
        self.receipt=copy.deepcopy(self.grant)
        self.receipt['consumption']=dict(count=1,original_authorization_blob=original,expected_dispatch_head=self.grant_pub,main_checkpoint=self.checkpoint,changed_main_paths=sorted(paths),source_before_git_blobs=before,source_after_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in paths})
        self.fixture.save(self.path,json.dumps(self.receipt))
        consumed_blob=self.fixture.git('hash-object','-w',self.path)
        self.fixture.state.update({self.prefix+'_grant_consumed':'true',self.prefix+'_grant_blob':consumed_blob,self.prefix+'_original_authorization_blob':original,self.prefix+'_grant_publication_commit':self.grant_pub,self.prefix+'_checkpoint':self.checkpoint})
        self.fixture.save_state();self.fixture.git('add',self.path,'CENTRAL/CODEX_JOB_STATE.md')
        self.fixture.git('commit','-m','one-use consumed grant')
        self.proof={self.prefix+'_grant':self.path,self.prefix+'_grant_publication_commit':self.grant_pub,
            self.prefix+'_original_authorization_blob':original,self.prefix+'_authorization_id':self.grant['authorization_id'],self.prefix+'_consumption_commit':self.fixture.git('rev-parse','HEAD'),self.prefix+'_grant_blob':consumed_blob,'dispatch_lock_commit':self.fixture.lock}

    def test_exact_successor_receipt_accepts(self):
        replacements,base,paths=planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)
        self.assertEqual(self.observed,base);self.assertEqual(set(self.receipt['consumption']['changed_main_paths']),paths)
        self.assertEqual(self.receipt['consumption']['source_after_git_blobs'],replacements)

    def test_absent_receipt_does_not_grant_scope(self):
        self.assertEqual(({},None,set()),planner._terminal_reference_repair(self.root,self.fixture.plan,{}))

    def test_foreign_or_stale_proof_rejected(self):
        for key in (self.prefix+'_grant_blob',self.prefix+'_original_authorization_blob',self.prefix+'_consumption_commit','dispatch_lock_commit'):
            with self.subTest(key=key):
                proof={**self.proof,key:'c'*40}
                with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,proof)

    def test_current_protected_source_drift_rejected(self):
        self.fixture.save('tools/execution_planner.py','drift\n')
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)

    def republish(self, parent=None):
        parent=parent or self.grant_pub
        self.fixture.save(self.path,json.dumps(self.receipt))
        blob=self.fixture.git('hash-object','-w',self.path)
        self.fixture.state[self.prefix+'_grant_blob']=blob
        self.fixture.save_state()
        self.fixture.git('read-tree',parent)
        self.fixture.git('add',self.path,'CENTRAL/CODEX_JOB_STATE.md')
        tree=self.fixture.git('write-tree')
        commit=self.fixture.git('commit-tree',tree,'-p',parent,'-m','negative receipt')
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':commit})

    def activity_parent(self, *, altered=None, extra_path=False, status='ACTIVE'):
        original=planner.skill_router._parse_metadata(self.fixture.git('show',self.grant_pub+':CENTRAL/CODEX_JOB_STATE.md'))
        parent=self.grant_pub
        for activity in ('INTERRUPTED',status):
            self.fixture.state={**original,'executor_status':activity,'executor_note':'same-lock native runtime recovery','executor_checkpoint':self.observed}
            if altered:self.fixture.state.update(altered)
            self.fixture.save_state();self.fixture.git('read-tree',parent)
            self.fixture.git('add','CENTRAL/CODEX_JOB_STATE.md')
            if extra_path:
                self.fixture.save('DATA/Download/unapproved.json','{}');self.fixture.git('add','DATA/Download/unapproved.json')
            tree=self.fixture.git('write-tree')
            parent=self.fixture.git('commit-tree',tree,'-p',parent,'-m','same-lock activity fixture')
        self.receipt['consumption']['expected_dispatch_head']=parent
        self.fixture.state.update({self.prefix+'_grant_consumed':'true',self.prefix+'_original_authorization_blob':self.proof[self.prefix+'_original_authorization_blob'],self.prefix+'_grant_publication_commit':self.grant_pub,self.prefix+'_checkpoint':self.checkpoint})
        self.republish(parent)
        return parent

    def test_same_lock_interruption_resume_accepts(self):
        self.activity_parent()
        replacements,base,paths=planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)
        self.assertEqual(self.observed,base);self.assertEqual(planner.TERMINAL_REFERENCE_PATHS,paths)
        self.assertEqual(self.receipt['consumption']['source_after_git_blobs'],replacements)

    def test_intervening_journal_owner_or_extra_path_reject(self):
        for changes in ({'altered':{'retry_accounting_b64':'reset'}},{'altered':{'executor_thread_id':'foreign'}},{'extra_path':True}):
            with self.subTest(changes=changes):
                self.activity_parent(**changes)
                with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)

    def test_consumption_parent_binding_and_active_state_required(self):
        self.activity_parent(status='INTERRUPTED')
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)
        parent=self.activity_parent();self.receipt['consumption']['expected_dispatch_head']=self.grant_pub;self.republish(parent)
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)

    def test_second_consumption_and_boolean_count_reject(self):
        for count in (2,True):
            with self.subTest(count=count):
                self.receipt['consumption']['count']=count;self.republish()
                with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)

    def test_prior_journal_and_counters_cannot_change(self):
        self.fixture.state['retry_accounting_b64']='reset-journal-and-counters';self.republish()
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)

    def test_authorization_cannot_expand_at_consumption(self):
        self.receipt['one_time_bounded_repair']['allowed_main_paths'].append('tools/seventh.py');self.republish()
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)

    def test_consumption_cannot_rewrite_grant_identity(self):
        self.fixture.state[self.prefix+'_authorization_id']='foreign';self.republish()
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.fixture.plan,self.proof)


class RetryRegistrationSuccessorTests(unittest.TestCase):
    """Real one-use Git successor objects retain the previous four-file proof."""
    def setUp(self):
        self.old=TerminalReferenceGrantTests();self.old.setUp()
        self.addCleanup(self.old.doCleanups)
        self.fixture=self.old.fixture;self.root=self.old.root;self.plan=self.fixture.plan
        self.prefix='w14_retry_registration_successor'
        self.paths={'tools/execution_planner.py','tests/test_execution_planner.py'}
        self.path='DATA/Download/'+self.plan['binding']['task_id']+'/w14-retry-registration-successor-repair-authorization.json'
        self.pending=self.old.proof[self.old.prefix+'_consumption_commit']
        b=self.plan['binding'];self.observed=self.old.checkpoint
        self.grant=dict(schema_version=1,kind='USER_EXPLICIT_SAME_LOCK_SUCCESSOR_REPAIR_AUTHORIZATION',
            authorization_id='EXACT_RETRY_SUCCESSOR',task_id=b['task_id'],input_blob=b['input_blob'],
            base_commit=b['base_commit'],original_lock_commit=self.fixture.lock,
            executor_thread_id=b['executor_thread_id'],execution_checkout=b['execution_checkout'],target_repo=b['target_repo'],
            observed_main_head=self.observed,pending_dispatch_head=self.pending,scientific_source_checkpoint=self.observed,
            current_plan=dict(path=self.old.ref['execution_plan_path'],publication_commit=self.fixture.publication,
                version=self.plan['version'],blob=self.old.ref['execution_plan_blob'],sha256=self.plan['plan_sha256']),
            user_authority=dict(source='DIRECT_USER_MESSAGE',original_user_message='Go',approved_context='Exact same-lock two-file proof composition.'),
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(self.paths)),
            no_new_top_level_task=True,no_second_preflight=True,no_retry_budget_reset=True,consumption=dict(count=0))
        self.state=copy.deepcopy(self.fixture.state)
        self.state.update({self.prefix+'_grant':self.path,self.prefix+'_authorization_id':self.grant['authorization_id'],
            self.prefix+'_grant_consumed':'false',self.prefix+'_observed_main_head':self.observed,
            self.prefix+'_pending_dispatch_head':self.pending})
        self.save_json(self.path,self.grant);self.publication=self.publish_tree(self.pending,'successor grant')
        original=self.fixture.git('rev-parse',self.publication+':'+self.path)
        before={p:self.fixture.git('rev-parse',self.observed+':'+p) for p in self.paths}
        for path in self.paths:self.fixture.save(path,'next registered proof source\n')
        self.fixture.git('read-tree',self.observed);self.fixture.git('add',*sorted(self.paths))
        tree=self.fixture.git('write-tree')
        self.checkpoint=self.fixture.git('commit-tree',tree,'-p',self.observed,'-m','two-file successor')
        self.receipt=copy.deepcopy(self.grant)
        self.receipt['consumption']=dict(count=1,original_authorization_blob=original,
            expected_dispatch_head=self.publication,main_checkpoint=self.checkpoint,changed_main_paths=sorted(self.paths),
            source_before_git_blobs=before,source_after_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in self.paths})
        self.proof={**self.old.proof,self.prefix+'_grant':self.path,self.prefix+'_grant_publication_commit':self.publication,
            self.prefix+'_original_authorization_blob':original,self.prefix+'_authorization_id':self.grant['authorization_id']}
        self.republish()

    def save_json(self,path,value):self.fixture.save(path,json.dumps(value,indent=2)+'\n')
    def publish_tree(self,parent,message):
        self.fixture.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')
        self.fixture.git('read-tree',parent);self.fixture.git('add',self.path,'CENTRAL/CODEX_JOB_STATE.md')
        return self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',parent,'-m',message)
    def republish(self):
        self.save_json(self.path,self.receipt);blob=self.fixture.git('hash-object','-w',self.path)
        self.state.update({self.prefix+'_grant_blob':blob,self.prefix+'_grant_consumed':'true',
            self.prefix+'_original_authorization_blob':self.proof[self.prefix+'_original_authorization_blob'],
            self.prefix+'_grant_publication_commit':self.publication,self.prefix+'_checkpoint':self.checkpoint})
        commit=self.publish_tree(self.publication,'consume successor once')
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':commit})
    def verify(self):return planner._terminal_reference_repair(self.root,self.plan,self.proof)

    def test_complete_old_and_new_source_chain_accepts(self):
        replacements,base,paths=self.verify()
        self.assertEqual(self.old.observed,base);self.assertEqual(planner.TERMINAL_REFERENCE_PATHS,paths)
        for path in paths:self.assertEqual(self.fixture.git('hash-object','--path='+path,path),replacements[path])

    def test_missing_foreign_stale_or_altered_exact_successor_proof_rejects(self):
        for key in (self.prefix+'_grant_blob',self.prefix+'_original_authorization_blob',
                    self.prefix+'_consumption_commit',self.prefix+'_authorization_id',self.prefix+'_grant'):
            with self.subTest(key=key):
                for change in ('missing','foreign'):
                    proof=copy.deepcopy(self.proof)
                    if change=='missing':proof.pop(key)
                    else:proof[key]='c'*40
                    with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.plan,proof)

    def test_unconsumed_duplicate_or_boolean_consumption_rejects(self):
        for count in (0,2,True):
            with self.subTest(count=count):
                self.receipt['consumption']['count']=count;self.republish()
                with self.assertRaises(planner.PlanError):self.verify()

    def test_source_drift_and_third_path_reject(self):
        original=(self.root/'tools/execution_planner.py').read_text()
        self.fixture.save('tools/execution_planner.py','unauthorized drift\n')
        with self.assertRaises(planner.PlanError):self.verify()
        self.fixture.save('tools/execution_planner.py',original)
        self.receipt['consumption']['changed_main_paths'].append('tools/third.py');self.republish()
        with self.assertRaises(planner.PlanError):self.verify()

    def test_retry_state_owner_or_old_grant_rewrite_reject(self):
        original=copy.deepcopy(self.state)
        for field in ('retry_accounting_b64','executor_thread_id',self.old.prefix+'_grant_blob'):
            with self.subTest(field=field):
                self.state={**original,field:'reset-or-foreign'};self.republish()
                with self.assertRaises(planner.PlanError):self.verify()
        self.state=original;self.republish()
        self.fixture.save(self.old.path,'rewritten old grant')
        commit=self.publish_tree(self.publication,'extra prior grant rewrite')
        # Even an altered old grant in the exact consumed tree must reject.
        self.fixture.git('read-tree',commit);self.fixture.git('add',self.old.path)
        tree=self.fixture.git('write-tree')
        self.proof[self.prefix+'_consumption_commit']=self.fixture.git('commit-tree',tree,'-p',self.publication,'-m','old grant rewritten')
        with self.assertRaises(planner.PlanError):self.verify()

    def test_published_grant_duplicate_keys_reject(self):
        text=json.dumps(self.receipt);text=text[:-1]+',"consumption":{"count":1}}'
        self.fixture.save(self.path,text)
        blob=self.fixture.git('hash-object','-w',self.path);self.state[self.prefix+'_grant_blob']=blob
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':self.publish_tree(self.publication,'duplicate receipt')})
        with self.assertRaises(planner.PlanError):self.verify()

    def test_stale_published_plan_and_original_authority_change_reject(self):
        bad=copy.deepcopy(self.plan);bad['goal']='different original authority'
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,bad,self.proof)
        self.receipt['current_plan']['blob']='c'*40;self.republish()
        with self.assertRaises(planner.PlanError):self.verify()


class TerminalUnitProjectionGrantTests(unittest.TestCase):
    """Exact Git F3 successor must preserve the old repair chain and journal."""
    def setUp(self):
        import hashlib
        self.old = RetryRegistrationSuccessorTests(); self.old.setUp()
        self.addCleanup(self.old.doCleanups)
        self.fixture = self.old.fixture; self.root = self.old.root; self.plan = self.old.plan
        self.prefix = 'w14_f3_terminal_unit_projection'
        self.paths = set(planner.TERMINAL_REFERENCE_PATHS)
        self.path = 'DATA/Download/' + self.plan['binding']['task_id'] + '/w14-f3-terminal-unit-projection-authorization.json'
        self.pending = self.old.proof[self.old.prefix + '_consumption_commit']
        self.observed = self.old.checkpoint
        b = self.plan['binding']; ref = self.old.old.ref
        self.state = copy.deepcopy(self.old.state)
        self.grant = dict(schema_version=1, kind='USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR',
            authorization_id='EXACT_F3', **{k:b[k] for k in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout','target_repo')},
            current_input_blob=b['input_blob'], running_main_base=b['base_commit'], original_lock_commit=self.fixture.lock,
            observed_main_head=self.observed, expected_dispatch_head=self.pending,
            current_plan=dict(path=ref['execution_plan_path'], blob=ref['execution_plan_blob'], version=self.plan['version'],
                sha256=self.plan['plan_sha256'], publication_commit=self.fixture.publication),
            user_authority=dict(source='DIRECT_USER_MESSAGE', original_user_message='Go', approved_context='Exact four-file terminal integration.', approved_paths=sorted(self.paths)),
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(self.paths),allowed_control_plane_paths=['CENTRAL/CODEX_JOB_STATE.md',self.path]),
            continuation=dict(same_task=True,same_lock=True,same_writer=True,same_reviewer=True,no_second_preflight=True,no_retry_reset=True,preserve_original_intent_and_history=True))
        self.grant['expected_path_identities'] = {}
        for path in self.paths:
            blob = self.fixture.git('rev-parse', self.observed + ':' + path)
            raw = subprocess.check_output(['git','cat-file','blob',blob],cwd=self.root)
            self.grant['expected_path_identities'][path] = dict(git_blob=blob,sha256_git_bytes=hashlib.sha256(raw).hexdigest())
        self.state.update({self.prefix+'_grant':self.path,self.prefix+'_authorization_id':'EXACT_F3',
            self.prefix+'_grant_consumed':'false'})
        self.save_json(self.path,self.grant);self.publication=self.publish_tree(self.pending)
        original=self.fixture.git('rev-parse',self.publication+':'+self.path)
        self.state.update({self.prefix+'_grant_blob':original,self.prefix+'_original_authorization_blob':original})
        # Blob pins in the grant publication do not depend on its commit ID.
        self.publication=self.publish_tree(self.pending)
        before={p:self.fixture.git('rev-parse',self.observed+':'+p) for p in self.paths}
        for path in self.paths:self.fixture.save(path,'verified F3 terminal source\n')
        self.fixture.git('read-tree',self.observed);self.fixture.git('add',*sorted(self.paths))
        self.checkpoint=self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',self.observed,'-m','F3 four-file source')
        self.receipt=copy.deepcopy(self.grant)
        self.receipt['consumption']=dict(count=1,original_authorization_blob=original,expected_dispatch_head=self.publication,
            main_checkpoint=self.checkpoint,changed_main_paths=sorted(self.paths),source_before_git_blobs=before,
            source_after_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in self.paths})
        self.proof={**self.old.proof,self.prefix+'_grant':self.path,self.prefix+'_grant_publication_commit':self.publication,
            self.prefix+'_original_authorization_blob':original,self.prefix+'_authorization_id':'EXACT_F3'}
        self.republish()

    def save_json(self,path,value):self.fixture.save(path,json.dumps(value,indent=2)+'\n')
    def publish_tree(self,parent):
        self.fixture.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')
        self.fixture.git('read-tree',parent);self.fixture.git('add',self.path,'CENTRAL/CODEX_JOB_STATE.md')
        return self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',parent,'-m','F3 control fixture')
    def republish(self):
        self.save_json(self.path,self.receipt);blob=self.fixture.git('hash-object','-w',self.path)
        self.state.update({self.prefix+'_grant_blob':blob,self.prefix+'_grant_consumed':'true',
            self.prefix+'_original_authorization_blob':self.proof[self.prefix+'_original_authorization_blob'],
            self.prefix+'_grant_publication_commit':self.publication,self.prefix+'_checkpoint':self.checkpoint})
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':self.publish_tree(self.publication)})

    def test_four_file_successor_preserves_complete_previous_source_chain(self):
        try:replacements,_,paths=planner._terminal_reference_repair(self.root,self.plan,self.proof)
        except planner.PlanError as error:self.fail('Verified F3 successor rejected: '+str(error))
        self.assertEqual(self.paths,paths)
        self.assertEqual(self.receipt['consumption']['source_after_git_blobs'],replacements)

    def test_foreign_binding_missing_proof_or_unconsumed_receipt_rejects(self):
        for key in ('dispatch_lock_commit',self.prefix+'_consumption_commit',self.prefix+'_original_authorization_blob'):
            with self.subTest(key=key):
                proof={**self.proof,key:'c'*40}
                with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.plan,proof)
        for count in (0,2,True):
            self.receipt['consumption']['count']=count;self.republish()
            with self.subTest(count=count),self.assertRaises(planner.PlanError):
                planner._terminal_reference_repair(self.root,self.plan,self.proof)

    def test_extra_path_checkpoint_drift_and_reset_journal_reject(self):
        for field in ('executor_thread_id','running_input_blob','running_main_base','retry_accounting_b64'):
            state=copy.deepcopy(self.state);self.state[field]='foreign-or-reset';self.republish()
            with self.subTest(field=field),self.assertRaises(planner.PlanError):
                planner._terminal_reference_repair(self.root,self.plan,self.proof)
            self.state=state
        self.receipt['consumption']['changed_main_paths'].append('tools/fifth.py');self.republish()
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.plan,self.proof)

    def test_missing_f3_publication_wrong_checkpoint_and_unproved_source_reject(self):
        proof=copy.deepcopy(self.proof);proof.pop(self.prefix+'_grant_publication_commit')
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.plan,proof)
        self.receipt['consumption']['main_checkpoint']=self.observed;self.republish()
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.plan,self.proof)
        self.receipt['consumption']['main_checkpoint']=self.checkpoint;self.republish()
        self.fixture.save('tools/skill_router.py','unproved fifth revision\n')
        with self.assertRaises(planner.PlanError):planner._terminal_reference_repair(self.root,self.plan,self.proof)

    def test_task_input_base_or_thread_cannot_change_in_original_authority(self):
        for key in ('task_id','input_blob','base_commit','executor_thread_id'):
            plan=copy.deepcopy(self.plan);plan['binding'][key]='foreign'
            with self.subTest(key=key),self.assertRaises(planner.PlanError):
                planner._terminal_unit_projection_repair(self.root,plan,self.proof)


class HistoricalOwnerScopeHandoffTests(unittest.TestCase):
    """Real Git successor objects preserve the F3 chain and two separate grants."""
    def setUp(self):
        self.old = TerminalUnitProjectionGrantTests(); self.old.setUp()
        self.addCleanup(self.old.doCleanups)
        self.fixture = self.old.fixture; self.root = self.old.root; self.plan = self.old.plan
        self.prefix = 'w14_historical_owner_planner_handoff'
        self.semantic_prefix = 'w14_historical_owner_semantics'
        self.paths = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
        self.semantic_paths = {'tools/model_lifecycle_audit.py', 'tests/test_model_version_audit.py'}
        self.fixture.git('read-tree', self.old.checkpoint)
        for path in self.semantic_paths: self.fixture.save(path, 'original lifecycle source\n')
        self.fixture.git('add', *sorted(self.semantic_paths))
        self.observed = self.fixture.git('commit-tree', self.fixture.git('write-tree'), '-p', self.old.checkpoint, '-m', 'unchanged semantic source')
        self.state = copy.deepcopy(self.old.state); self.state['executor_status'] = 'PENDING'
        self.pending = self.control(self.old.proof[self.old.prefix+'_consumption_commit'], {})
        b = self.plan['binding']; ref = self.old.grant['current_plan']
        self.semantic_path = 'DATA/Download/'+b['task_id']+'/w14-historical-owner-semantics-repair-authorization.json'
        self.path = 'DATA/Download/'+b['task_id']+'/w14-historical-owner-planner-scope-handoff-authorization.json'
        def grant(kind, ident, paths, pending):
            return dict(schema_version=1, kind=kind, authorization_id=ident,
                **{k:b[k] for k in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout')},
                original_lock_commit=self.fixture.lock, observed_main_head=self.observed, pending_dispatch_head=pending,
                current_plan=copy.deepcopy(ref), user_authority=dict(source='DIRECT_USER_MESSAGE',approved_context='Exact original same-lock repair.'),
                one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(paths)),
                continuation=dict(same_task=True,same_lock=True,same_writer=True,same_reviewer=True,no_second_preflight=True,no_retry_reset=True),
                consumption=dict(count=0))
        self.semantic = grant('USER_EXPLICIT_SAME_LOCK_BOUNDED_LIFECYCLE_SEMANTICS_REPAIR', 'SEMANTICS', self.semantic_paths, self.pending)
        semantic_values={self.semantic_path:self.semantic}
        if getattr(self,'tamper_semantic_publication',False):semantic_values['DATA/Download/foreign.json']={'extra':True}
        self.semantic_grant_publication = self.control(self.pending, semantic_values)
        self.state['executor_status'] = 'ACTIVE'
        if getattr(self,'tamper_semantic_state',False):self.state['retry_accounting_b64']='reset-counter-evidence'
        self.state.update({self.semantic_prefix+'_grant':self.semantic_path,self.semantic_prefix+'_authorization_id':'SEMANTICS',
            self.semantic_prefix+'_grant_consumed':'false',self.semantic_prefix+'_observed_main_head':self.observed,
            self.semantic_prefix+'_pending_dispatch_head':self.pending})
        activation_values={'DATA/Download/foreign-activation.json':{'extra':True}} if getattr(self,'tamper_semantic_activation',False) else {}
        self.semantic_publication = self.control(self.semantic_grant_publication, activation_values)
        self.semantic_blob = self.fixture.git('rev-parse', self.semantic_publication+':'+self.semantic_path)
        self.state['executor_status'] = 'PENDING'
        self.handoff_pending = self.control(self.semantic_publication,{})
        self.grant = grant('USER_EXPLICIT_SAME_LOCK_BOUNDED_PLANNER_SCOPE_HANDOFF', 'HANDOFF', self.paths, self.handoff_pending)
        self.grant['prerequisite_authority'] = dict(path=self.semantic_path,authorization_id='SEMANTICS',publication_commit=self.semantic_publication,
            blob=self.semantic_blob[:8],required_consumption_before_handoff=0)
        self.grant['one_time_bounded_repair']['expected_current_blobs'] = {p:self.fixture.git('rev-parse',self.observed+':'+p) for p in self.paths}
        self.publication = self.control(self.handoff_pending, {self.path:self.grant})
        self.original_blob = self.fixture.git('rev-parse',self.publication+':'+self.path)
        self.state.update(executor_status='ACTIVE', **{self.prefix+'_grant':self.path,self.prefix+'_authorization_id':'HANDOFF',
            self.prefix+'_grant_consumed':'false',self.prefix+'_observed_main_head':self.observed,
            self.prefix+'_pending_dispatch_head':self.handoff_pending})
        self.activation = self.control(self.publication,{})
        self.fixture.git('read-tree', self.observed)
        for path in self.paths:self.fixture.save(path,'checked handoff source\n')
        self.fixture.git('add',*sorted(self.paths))
        self.checkpoint = self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',self.observed,'-m','exact handoff source')
        self.receipt = copy.deepcopy(self.grant)
        self.receipt['consumption'] = dict(count=1,original_authorization_blob=self.original_blob,expected_dispatch_head=self.activation,
            main_checkpoint=self.checkpoint,changed_main_paths=sorted(self.paths),
            source_before_git_blobs=self.grant['one_time_bounded_repair']['expected_current_blobs'],
            source_after_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in self.paths})
        self.proof = {**self.old.proof, self.prefix+'_grant':self.path,self.prefix+'_grant_publication_commit':self.publication,
            self.prefix+'_activation_commit':self.activation,self.prefix+'_original_authorization_blob':self.original_blob,
            self.prefix+'_authorization_id':'HANDOFF',self.semantic_prefix+'_grant':self.semantic_path,
            self.semantic_prefix+'_grant_publication_commit':self.semantic_publication,self.semantic_prefix+'_original_authorization_blob':self.semantic_blob,
            self.semantic_prefix+'_authorization_id':'SEMANTICS'}
        self.republish()

    def control(self,parent,values):
        self.fixture.git('read-tree',parent)
        for path,value in values.items():self.fixture.save(path,json.dumps(value,indent=2)+'\n')
        self.fixture.save('CENTRAL/CODEX_JOB_STATE.md','\n'.join(k+': '+v for k,v in self.state.items())+'\n')
        self.fixture.git('add','CENTRAL/CODEX_JOB_STATE.md',*values)
        return self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',parent,'-m','exact control fixture')

    def republish(self):
        self.fixture.save(self.path,json.dumps(self.receipt,indent=2)+'\n')
        blob=self.fixture.git('hash-object','-w',self.path)
        self.state.update({self.prefix+'_grant_blob':blob,self.prefix+'_grant_consumed':'true',
            self.prefix+'_original_authorization_blob':self.original_blob,self.prefix+'_grant_publication_commit':self.publication,
            self.prefix+'_checkpoint':self.checkpoint})
        commit=self.control(self.activation,{self.path:self.receipt})
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':commit})

    def verify(self,proof=None,plan=None):
        return planner._terminal_reference_repair(self.root,plan or self.plan,proof or self.proof)

    def test_exact_handoff_carries_only_prior_two_file_scope_and_preserves_f3(self):
        try:replacements,_,paths=self.verify()
        except planner.PlanError as error:self.fail('Exact handoff rejected: '+str(error))
        self.assertEqual(set(planner.TERMINAL_REFERENCE_PATHS)|self.semantic_paths,paths)
        for path in self.paths:self.assertEqual(self.receipt['consumption']['source_after_git_blobs'][path],replacements[path])
        self.assertEqual({'count':0},json.loads(self.fixture.git('show',self.proof[self.prefix+'_consumption_commit']+':'+self.semantic_path))['consumption'])

    def test_superset_missing_source_pins_wrong_checkpoint_and_multiple_consumption_reject(self):
        original=copy.deepcopy(self.receipt)
        for change in ('extra','missing','checkpoint','count','bool'):
            self.receipt=copy.deepcopy(original);r=self.receipt['consumption']
            if change=='extra':r['changed_main_paths'].append('tools/foreign.py')
            if change=='missing':r['source_after_git_blobs'].pop('tools/execution_planner.py')
            if change=='checkpoint':r['main_checkpoint']=self.observed
            if change=='count':r['count']=2
            if change=='bool':r['count']=True
            self.republish()
            with self.subTest(change=change),self.assertRaises(planner.PlanError):self.verify()

    def test_foreign_binding_wrong_plan_and_missing_original_proof_reject(self):
        for field in ('dispatch_lock_commit',self.prefix+'_activation_commit',self.semantic_prefix+'_original_authorization_blob',self.semantic_prefix+'_grant_publication_commit'):
            with self.subTest(field=field),self.assertRaises(planner.PlanError):self.verify({**self.proof,field:'c'*40})
        for field in ('input_blob','base_commit','executor_thread_id','task_id'):
            plan=copy.deepcopy(self.plan);plan['binding'][field]='foreign'
            with self.subTest(field=field),self.assertRaises(planner.PlanError):self.verify(plan=plan)
        plan=copy.deepcopy(self.plan);plan['units'][0]['goal']='altered original unit'
        with self.assertRaises(planner.PlanError):self.verify(plan=plan)

    def test_source_drift_and_already_consumed_original_grant_reject(self):
        for path in self.paths|self.semantic_paths:
            saved=(self.root/path).read_text();self.fixture.save(path,'unproved drift\n')
            with self.subTest(path=path),self.assertRaises(planner.PlanError):self.verify()
            self.fixture.save(path,saved)
        self.state[self.semantic_prefix+'_grant_consumed']='true';self.republish()
        with self.assertRaises(planner.PlanError):self.verify()

    def consume_semantics(self):
        parent=self.proof[self.prefix+'_consumption_commit']
        self.fixture.git('read-tree',self.checkpoint)
        for path in self.semantic_paths:self.fixture.save(path,'checked lifecycle semantics source\n')
        self.fixture.git('add',*sorted(self.semantic_paths))
        self.semantic_checkpoint=self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',self.checkpoint,'-m','exact semantic source')
        self.semantic_receipt=copy.deepcopy(self.semantic)
        self.semantic_receipt['consumption']=dict(count=1,original_authorization_blob=self.semantic_blob,expected_dispatch_head=parent,
            main_checkpoint=self.semantic_checkpoint,changed_main_paths=sorted(self.semantic_paths),
            source_before_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in self.semantic_paths},
            source_after_git_blobs={p:self.fixture.git('rev-parse',self.semantic_checkpoint+':'+p) for p in self.semantic_paths})
        self.republish_semantics(parent)

    def republish_semantics(self,parent):
        self.fixture.save(self.semantic_path,json.dumps(self.semantic_receipt,indent=2)+'\n')
        blob=self.fixture.git('hash-object','-w',self.semantic_path)
        self.state.update({self.semantic_prefix+'_grant_blob':blob,self.semantic_prefix+'_grant_consumed':'true',
            self.semantic_prefix+'_original_authorization_blob':self.semantic_blob,
            self.semantic_prefix+'_grant_publication_commit':self.semantic_publication,self.semantic_prefix+'_checkpoint':self.semantic_checkpoint})
        self.proof.update({self.semantic_prefix+'_grant_blob':blob,self.semantic_prefix+'_consumption_commit':self.control(parent,{self.semantic_path:self.semantic_receipt})})

    def test_original_semantics_grant_remains_separately_consumable_once(self):
        self.consume_semantics()
        replacements,_,paths=self.verify()
        self.assertEqual(set(planner.TERMINAL_REFERENCE_PATHS)|self.semantic_paths,paths)
        for path in self.semantic_paths:self.assertEqual(self.semantic_receipt['consumption']['source_after_git_blobs'][path],replacements[path])

    def test_semantic_consumption_wrong_count_parent_hash_or_extra_path_reject(self):
        self.consume_semantics();original=copy.deepcopy(self.semantic_receipt)
        parent=self.proof[self.prefix+'_consumption_commit']
        for change in ('count','parent','hash','extra','immutable'):
            self.semantic_receipt=copy.deepcopy(original);r=self.semantic_receipt['consumption']
            if change=='count':r['count']=2
            if change=='parent':r['main_checkpoint']=self.checkpoint
            if change=='hash':r['source_before_git_blobs']['tools/model_lifecycle_audit.py']='d'*40
            if change=='extra':r['changed_main_paths'].append('tools/foreign.py')
            if change=='immutable':self.semantic_receipt['one_time_bounded_repair']['allowed_main_paths'].append('tools/foreign.py')
            self.republish_semantics(parent)
            with self.subTest(change=change),self.assertRaises(planner.PlanError):self.verify()

    def test_two_stage_semantics_publication_rejects_extra_tree_delta_or_counter_reset(self):
        for flag in ('tamper_semantic_publication','tamper_semantic_activation','tamper_semantic_state'):
            fixture=HistoricalOwnerScopeHandoffTests();setattr(fixture,flag,True);fixture.setUp()
            self.addCleanup(fixture.doCleanups)
            with self.subTest(flag=flag),self.assertRaisesRegex(planner.PlanError,'semantics publication parent/scope mismatch'):
                fixture.verify()


class TerminalCISparseRecoveryGrantTests(unittest.TestCase):
    """A real four-file successor preserves both consumed historical grants."""
    def setUp(self):
        self.old = HistoricalOwnerScopeHandoffTests(); self.old.setUp()
        self.addCleanup(self.old.doCleanups); self.old.consume_semantics()
        self.fixture = self.old.fixture; self.root = self.old.root; self.plan = self.old.plan
        self.prefix = 'w14_terminal_ci_sparse_recovery'
        self.paths = set(planner.TERMINAL_REFERENCE_PATHS)
        self.observed = self.old.semantic_checkpoint
        self.state = copy.deepcopy(self.old.state); self.state['executor_status'] = 'PENDING'
        self.pending = self.control(self.old.proof[self.old.semantic_prefix+'_consumption_commit'], {})
        b = self.plan['binding']
        self.path = 'DATA/Download/'+b['task_id']+'/w14-terminal-ci-sparse-recovery-order-authorization.json'
        self.grant = dict(schema_version=1,kind='USER_EXPLICIT_SAME_LOCK_BOUNDED_TERMINAL_CI_RECOVERY_REPAIR',
            authorization_id='SPARSE_RECOVERY', **{k:b[k] for k in
                ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout')},
            original_lock_commit=self.fixture.lock,observed_main_head=self.observed,pending_dispatch_head=self.pending,
            current_plan=copy.deepcopy(self.old.grant['current_plan']),
            user_authority=dict(source='DIRECT_USER_MESSAGE',original_user_message='Go',approved_context='Exact four-file recovery repair.'),
            one_time_bounded_repair=dict(authorized=True,max_consumptions=1,allowed_main_paths=sorted(self.paths),
                expected_current_blobs={p:self.fixture.git('rev-parse',self.observed+':'+p) for p in self.paths}),
            continuation=dict(same_task=True,same_lock=True,same_writer=True,same_reviewer=True,no_second_preflight=True,no_retry_reset=True),
            consumption=dict(count=0))
        self.publication = self.control(self.pending,{self.path:self.grant})
        self.original_blob = self.fixture.git('rev-parse',self.publication+':'+self.path)
        self.state.update(executor_status='ACTIVE',**{self.prefix+'_grant':self.path,
            self.prefix+'_authorization_id':'SPARSE_RECOVERY',self.prefix+'_grant_consumed':'false',
            self.prefix+'_observed_main_head':self.observed,self.prefix+'_pending_dispatch_head':self.pending})
        self.activation = self.control(self.publication,{})
        self.fixture.git('read-tree',self.observed)
        for p in self.paths:self.fixture.save(p,'exact sparse recovery successor\n')
        self.fixture.git('add',*sorted(self.paths))
        self.checkpoint = self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',self.observed,'-m','four-file sparse recovery')
        self.receipt = copy.deepcopy(self.grant)
        self.receipt['consumption'] = dict(count=1,original_authorization_blob=self.original_blob,
            expected_dispatch_head=self.activation,main_checkpoint=self.checkpoint,changed_main_paths=sorted(self.paths),
            source_before_git_blobs=self.grant['one_time_bounded_repair']['expected_current_blobs'],
            source_after_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in self.paths})
        self.proof = {**self.old.proof,self.prefix+'_grant':self.path,self.prefix+'_grant_publication_commit':self.publication,
            self.prefix+'_activation_commit':self.activation,self.prefix+'_original_authorization_blob':self.original_blob,
            self.prefix+'_authorization_id':'SPARSE_RECOVERY'}
        self.republish()

    def control(self,parent,values):
        self.old.state=self.state
        return self.old.control(parent,values)

    def republish(self,parent=None):
        self.fixture.save(self.path,json.dumps(self.receipt,indent=2)+'\n')
        blob=self.fixture.git('hash-object','-w',self.path)
        self.state.update({self.prefix+'_grant_blob':blob,self.prefix+'_grant_consumed':'true',
            self.prefix+'_original_authorization_blob':self.original_blob,
            self.prefix+'_grant_publication_commit':self.publication,self.prefix+'_checkpoint':self.checkpoint})
        commit=self.control(parent or self.activation,{self.path:self.receipt})
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':commit})

    def verify(self,proof=None,plan=None):
        return planner._terminal_reference_repair(self.root,plan or self.plan,proof or self.proof)

    def test_exact_four_file_successor_preserves_all_old_consumptions(self):
        replacements,_,paths=self.verify()
        self.assertEqual(self.paths|self.old.semantic_paths,paths)
        for p in self.paths:self.assertEqual(self.receipt['consumption']['source_after_git_blobs'][p],replacements[p])
        # The existing lifecycle audit calls this original seam directly.
        carried,_,owned=planner._historical_owner_scope_handoff(self.root,self.plan,self.proof)
        self.assertEqual(paths,owned)
        for p in self.paths:self.assertEqual(replacements[p],carried[p])
        for prefix in (self.old.prefix,self.old.semantic_prefix):
            path=self.old.proof[prefix+'_grant']
            self.assertEqual(self.fixture.git('rev-parse',self.activation+':'+path),
                             self.fixture.git('rev-parse',self.proof[self.prefix+'_consumption_commit']+':'+path))

    def test_missing_foreign_publication_activation_or_old_receipt_rejects(self):
        for field in ('dispatch_lock_commit',self.prefix+'_activation_commit',self.prefix+'_original_authorization_blob',
                      self.old.prefix+'_consumption_commit',self.old.semantic_prefix+'_consumption_commit'):
            with self.subTest(field=field),self.assertRaises(planner.PlanError):self.verify({**self.proof,field:'c'*40})
        proof={k:v for k,v in self.proof.items() if k!=self.prefix+'_grant_publication_commit'}
        with self.assertRaises(planner.PlanError):self.verify(proof)

    def test_wrong_count_source_scope_checkpoint_or_immutable_grant_rejects(self):
        original=copy.deepcopy(self.receipt)
        for change in ('count','bool','before','after','extra','checkpoint','grant'):
            self.receipt=copy.deepcopy(original);r=self.receipt['consumption']
            if change=='count':r['count']=2
            if change=='bool':r['count']=True
            if change=='before':r['source_before_git_blobs']['tools/skill_router.py']='d'*40
            if change=='after':r['source_after_git_blobs'].pop('tools/skill_router.py')
            if change=='extra':r['changed_main_paths'].append('tools/foreign.py')
            if change=='checkpoint':r['main_checkpoint']=self.observed
            if change=='grant':self.receipt['base_commit']='e'*40
            self.republish()
            with self.subTest(change=change),self.assertRaises(planner.PlanError):self.verify()

    def test_four_file_source_drift_and_counter_rewrite_rejects(self):
        for p in self.paths:
            saved=(self.root/p).read_text();self.fixture.save(p,'unreceipted drift\n')
            with self.subTest(path=p),self.assertRaises(planner.PlanError):self.verify()
            self.fixture.save(p,saved)
        self.state['retry_accounting_b64']='reset counters';self.republish()
        with self.assertRaises(planner.PlanError):self.verify()

    def test_publication_and_activation_cannot_change_extra_paths_or_prior_grants(self):
        original_state=copy.deepcopy(self.state)
        self.state=planner.skill_router._parse_metadata(self.fixture.git('show',self.pending+':CENTRAL/CODEX_JOB_STATE.md'))
        extra=self.control(self.pending,{self.path:self.grant,'DATA/Download/foreign.json':{'extra':True}})
        with self.assertRaises(planner.PlanError):self.verify({**self.proof,self.prefix+'_grant_publication_commit':extra})
        self.state=original_state
        prior_path=self.old.proof[self.old.prefix+'_grant']
        receipt=self.fixture.git('show',self.activation+':'+prior_path)
        changed=json.loads(receipt);changed['consumption']['count']=0
        bad=self.control(self.activation,{self.path:self.receipt,prior_path:changed})
        proof={**self.proof,self.prefix+'_consumption_commit':bad}
        with self.assertRaises(planner.PlanError):self.verify(proof)

    def test_unit_receipts_or_execution_history_cannot_be_rewritten_by_successor(self):
        for field in ('units','executions','artifacts','retry_binding'):
            plan=copy.deepcopy(self.plan)
            if field=='units':plan['ledger'][field]['U1']={'state':'PENDING'}
            elif field=='executions':plan['ledger'][field].append({'unapproved':'new execution'})
            elif field=='artifacts':plan['ledger'][field]['foreign']={'path':'DATA/foreign'}
            else:plan['ledger'][field]={'store':'replacement'}
            with self.subTest(field=field),self.assertRaises(planner.PlanError):self.verify(plan=plan)

    def test_recovery_successor_resolves_in_a_fresh_shallow_git_checkout(self):
        self.fixture.git('update-ref','refs/heads/main',self.checkpoint)
        self.fixture.git('update-ref','refs/heads/gpt-dispatch',self.proof[self.prefix+'_consumption_commit'])
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);client=Path(temp.name)/'ci'
        subprocess.run(['git','clone','--quiet','--depth=1','--single-branch','--branch','main',self.root.as_uri(),str(client)],
            check=True,capture_output=True)
        self.assertNotEqual(0,subprocess.run(['git','cat-file','-e',self.observed+'^{commit}'],cwd=client,capture_output=True).returncode)
        replacements,_,paths=planner._terminal_ci_sparse_recovery_repair(client,self.plan,self.proof)
        self.assertEqual(self.paths,paths)
        for p in self.paths:self.assertEqual(self.receipt['consumption']['source_after_git_blobs'][p],replacements[p])


class RegistryReferenceRecoveryGrantTests(unittest.TestCase):
    """Keep the sealed sparse successor while adding one exact dependency grant."""
    def setUp(self):
        import hashlib
        self.old=TerminalCISparseRecoveryGrantTests();self.old.setUp();self.addCleanup(self.old.doCleanups)
        self.fixture=self.old.fixture;self.root=self.old.root;self.plan=self.old.plan
        self.paths=self.old.paths;self.prefix='w14_research_registry_reference_recovery'
        self.references={'DATA/derived/historical/one.csv':b'v\n1\n',
                         'DATA/derived/historical/two.bin':b'\x00\xff\r\n'}
        self.registry_path='CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
        self.fixture.git('read-tree',self.old.checkpoint)
        rows=[];questions=[]
        for i,(p,raw) in enumerate(self.references.items()):
            target=self.root/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);self.fixture.git('add',p)
            mode='UTF8_LF' if i==0 else 'RAW_BYTES';sha=hashlib.sha256(raw).hexdigest();qid='HIST_'+str(i)
            questions.append(dict(question_id=qid,evidence_pointers=[p],evidence_hashes={p:sha},hash_mode=mode))
            rows.append(dict(question_id=qid,path=p,registry_hash_mode=mode,registry_sha256=sha,
                committed_git_blob=self.fixture.git('rev-parse',':'+p),committed_hash_matches_registry=True))
        self.registry={'schema_version':1,'questions':questions};self.fixture.save(self.registry_path,json.dumps(self.registry))
        self.fixture.git('add',self.registry_path);b=self.plan['binding']
        self.manifest_path='RESULTS/'+b['task_id']+'.json'
        self.inventory=dict(original_task=b['task_id'],original_lock=self.fixture.lock,original_input=b['input_blob'],
            base_commit=b['base_commit'],original_writer=b['executor_thread_id'],expected_registry_owner=self.registry_path,
            registry_git_blob=self.fixture.git('rev-parse',':'+self.registry_path),needed_exact_reference_unique_paths=2,
            needed_exact_reference_rows=rows)
        self.fixture.save(self.manifest_path,json.dumps({'w14_research_registry_reference_recovery_blocker':self.inventory}))
        self.fixture.git('add',self.manifest_path)
        self.observed=self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',self.old.checkpoint,'-m','historical reference inventory')
        self.state=copy.deepcopy(self.old.state);self.state['executor_status']='PENDING'
        self.pending=self.control(self.old.proof[self.old.prefix+'_consumption_commit'],{})
        self.path='DATA/Download/'+b['task_id']+'/w14-research-registry-reference-recovery-authorization.json'
        self.grant=copy.deepcopy(self.old.grant);self.grant.update(kind='USER_EXPLICIT_SAME_LOCK_BOUNDED_REGISTRY_REFERENCE_RECOVERY',
            authorization_id='REGISTRY_RECOVERY',observed_main_head=self.observed,pending_dispatch_head=self.pending)
        permit=self.grant['one_time_bounded_repair'];permit['canonical_inventory_owner']=self.manifest_path+'#w14_research_registry_reference_recovery_blocker'
        permit['expected_current_blobs']={p:self.fixture.git('rev-parse',self.observed+':'+p) for p in self.paths}
        self.publication=self.control(self.pending,{self.path:self.grant});self.original_blob=self.fixture.git('rev-parse',self.publication+':'+self.path)
        self.state.update(executor_status='ACTIVE',**{self.prefix+'_grant':self.path,self.prefix+'_authorization_id':'REGISTRY_RECOVERY',
            self.prefix+'_grant_consumed':'false',self.prefix+'_observed_main_head':self.observed,self.prefix+'_pending_dispatch_head':self.pending})
        self.activation=self.control(self.publication,{})
        self.fixture.git('read-tree',self.observed)
        for p in self.paths:self.fixture.save(p,'exact registry dependency successor\n')
        self.fixture.git('add',*sorted(self.paths))
        self.checkpoint=self.fixture.git('commit-tree',self.fixture.git('write-tree'),'-p',self.observed,'-m','exact registry successor')
        self.fixture.git('update-ref','refs/heads/main',self.checkpoint)
        self.receipt=copy.deepcopy(self.grant);self.receipt['consumption']=dict(count=1,original_authorization_blob=self.original_blob,
            expected_dispatch_head=self.activation,main_checkpoint=self.checkpoint,changed_main_paths=sorted(self.paths),
            source_before_git_blobs=permit['expected_current_blobs'],source_after_git_blobs={p:self.fixture.git('rev-parse',self.checkpoint+':'+p) for p in self.paths})
        self.proof={**self.old.proof,self.prefix+'_grant':self.path,self.prefix+'_grant_publication_commit':self.publication,
            self.prefix+'_activation_commit':self.activation,self.prefix+'_original_authorization_blob':self.original_blob,self.prefix+'_authorization_id':'REGISTRY_RECOVERY'}
        self.republish()

    def control(self,parent,values):
        self.old.state=self.state
        return self.old.control(parent,values)

    def republish(self):
        self.fixture.save(self.path,json.dumps(self.receipt,indent=2)+'\n');blob=self.fixture.git('hash-object','-w',self.path)
        self.state.update({self.prefix+'_grant_blob':blob,self.prefix+'_grant_consumed':'true',self.prefix+'_original_authorization_blob':self.original_blob,
            self.prefix+'_grant_publication_commit':self.publication,self.prefix+'_checkpoint':self.checkpoint})
        commit=self.control(self.activation,{self.path:self.receipt})
        self.proof.update({self.prefix+'_grant_blob':blob,self.prefix+'_consumption_commit':commit})

    def verify(self,proof=None,plan=None):
        return planner._terminal_reference_repair(self.root,plan or self.plan,proof or self.proof)

    def entries(self):
        return {p:('100644',self.fixture.git('rev-parse',self.checkpoint+':'+p)) for p in (*self.references,self.registry_path)}

    def dependencies(self,entries=None,selected=None):
        return planner.committed_registry_reference_paths(self.root,self.plan,self.proof,entries or self.entries(),
            ['SKILLS/research/SKILL.md'] if selected is None else selected)

    def test_exact_successor_preserves_old_sparse_consumption(self):
        try:replacements,_,paths=self.verify()
        except ValueError as error:self.fail('Approved registry successor rejected: '+str(error))
        self.assertEqual(self.paths|self.old.old.semantic_paths,paths)
        for p in self.paths:self.assertEqual(self.receipt['consumption']['source_after_git_blobs'][p],replacements[p])
        self.assertEqual(self.fixture.git('rev-parse',self.activation+':'+self.old.path),
                         self.fixture.git('rev-parse',self.proof[self.prefix+'_consumption_commit']+':'+self.old.path))

    def test_only_exact_registry_dependencies_returned_without_creating_effects(self):
        original=copy.deepcopy(self.plan)
        self.assertEqual(sorted(self.references),self.dependencies())
        self.assertEqual(original,self.plan)
        self.assertEqual([],self.dependencies(selected=[]))

    def test_invalid_count_source_checkpoint_and_prior_control_reject(self):
        original=copy.deepcopy(self.receipt)
        for change in ('count','bool','before','after','extra','checkpoint','grant'):
            self.receipt=copy.deepcopy(original);r=self.receipt['consumption']
            if change=='count':r['count']=2
            if change=='bool':r['count']=True
            if change=='before':r['source_before_git_blobs']['tools/skill_router.py']='d'*40
            if change=='after':r['source_after_git_blobs'].pop('tools/skill_router.py')
            if change=='extra':r['changed_main_paths'].append('tools/foreign.py')
            if change=='checkpoint':r['main_checkpoint']=self.observed
            if change=='grant':self.receipt['base_commit']='e'*40
            self.republish()
            with self.subTest(change=change),self.assertRaises(planner.PlanError):self.verify()
        self.receipt=original;self.state['retry_accounting_b64']='counter reset';self.republish()
        with self.assertRaises(planner.PlanError):self.verify()

    def test_index_head_missing_hash_and_physical_drift_reject(self):
        p=next(iter(self.references));entries=self.entries()
        for replacement in (None,('100644','c'*40),('120000',entries[p][1])):
            changed=copy.deepcopy(entries)
            if replacement is None:changed.pop(p)
            else:changed[p]=replacement
            with self.subTest(entry=replacement),self.assertRaises(planner.PlanError):self.dependencies(entries=changed)
        (self.root/p).write_bytes(b'physical drift')
        with self.assertRaises(planner.PlanError):self.dependencies()
        self.assertEqual(b'physical drift',(self.root/p).read_bytes())

    def test_foreign_or_missing_successor_proof_and_done_rewrite_reject(self):
        for field in ('dispatch_lock_commit',self.prefix+'_activation_commit',self.prefix+'_original_authorization_blob',
                      self.old.prefix+'_consumption_commit'):
            with self.subTest(field=field),self.assertRaises(planner.PlanError):self.verify({**self.proof,field:'c'*40})
        plan=copy.deepcopy(self.plan);plan['ledger']['units']['U1']={'state':'PENDING'}
        with self.assertRaises(planner.PlanError):self.verify(plan=plan)

    def test_registry_successor_and_dependencies_resolve_in_shallow_checkout(self):
        self.fixture.git('update-ref','refs/heads/gpt-dispatch',self.proof[self.prefix+'_consumption_commit'])
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);client=Path(temp.name)/'ci'
        subprocess.run(['git','clone','--quiet','--depth=1','--single-branch','--branch','main',self.root.as_uri(),str(client)],
            check=True,capture_output=True)
        self.assertNotEqual(0,subprocess.run(['git','cat-file','-e',self.observed+'^{commit}'],cwd=client,capture_output=True).returncode)
        replacements,_,paths=planner._registry_reference_recovery_repair(client,self.plan,self.proof)
        self.assertEqual(self.paths,paths)
        self.assertEqual(sorted(self.references),planner.committed_registry_reference_paths(
            client,self.plan,self.proof,self.entries(),['SKILLS/research/SKILL.md']))


class CheckedRetryRegistrationCompositionTests(unittest.TestCase):
    def test_checked_entrypoint_forwards_only_verified_terminal_successor(self):
        fixture=RetryAppendAuthorityTests();fixture.setUp();self.addCleanup(fixture.tearDown)
        fixture.git('update-ref','refs/remotes/origin/gpt-dispatch',fixture.proof['retry_journal_append_consumption_commit'])
        fixture.save_json('CENTRAL/ACTIVE_JOB_CONTRACT.json',{'current_task':fixture.proof})
        md={**metadata(),'dispatch_base_commit':fixture.base,'execution_checkout':str(fixture.root)}
        text=''.join(k+': '+v+'\n' for k,v in md.items())+'\n```execution-intent\n'+json.dumps(intent())+'\n```\n'
        original_git=planner._git
        def git(root,*args):
            if args==('cat-file','blob',fixture.binding['input_blob']):return text
            if args[0]=='show' and args[-1].endswith(':CENTRAL/CODEX_JOB_STATE.md'):
                return original_git(root,*args)+'\ningress: DATA/fixture-ingress.md\n'
            if args[0]=='rev-parse' and args[-1].endswith(':DATA/fixture-ingress.md'):return 'c'*40
            return original_git(root,*args)
        replacements={'tools/execution_planner.py':'d'*40};base='e'*40
        # The disposable Git fixture contains authority objects; immutable
        # policy/check definitions are supplied by the existing test root.
        derived=planner.verify_derived_plan
        with patch.object(planner,'_policy',return_value=planner._policy(ROOT)),patch.object(planner,'_git',side_effect=git),\
             patch.object(planner,'verify_derived_plan',side_effect=lambda root,plan:derived(ROOT,plan)),\
             patch.object(planner,'_terminal_reference_repair',return_value=(replacements,base,planner.TERMINAL_REFERENCE_PATHS)) as successor,\
             patch.object(planner,'_retry_append_repair',return_value=({},fixture.base,planner.RETRY_APPEND_PATHS)) as previous:
            result=planner.checked_retry_registration(fixture.root,fixture.after,'NEW',
                fixture.proof['retry_journal_append_consumption_commit'],fixture.publication,fixture.plan['units_by_id']['NEW']['argv'])
            self.assertEqual(fixture.event['definition'],result['definition'])
            successor.assert_called_once()
            self.assertEqual(replacements,previous.call_args.kwargs['successor_replacements'])
            self.assertEqual(base,previous.call_args.kwargs['successor_base'])


class NativePlanIntegrationTests(unittest.TestCase):
    """Real Git/PowerShell boundaries; native journal is disposable schema data."""
    def fixture(self):
        from tests.test_bounded_retry_routing import StableLevelPreflightTests
        fixture = StableLevelPreflightTests()
        temp, repo, base, helper, journal, thread, env = fixture.fixture()
        self.addCleanup(temp.cleanup)
        for name in ('execution_planner.py', 'work_unit_router.py', 'jev_checkpoints.py',
                     'set_executor_status.ps1', 'retry_guard.py', 'job_controller.py',
                     'execution_readiness.py', 'exact_git_push.ps1'):
            (repo/'tools'/name).write_bytes((ROOT/'tools'/name).read_bytes())
        skill = repo/planner.PLANNER_SKILL; skill.parent.mkdir(parents=True)
        skill.write_bytes((ROOT/planner.PLANNER_SKILL).read_bytes())
        for check in planner.skill_router.selected_check_commands(ROOT,
                {'task_class':'governance_repair','task_id':'PLANNER-NATIVE-FIXTURE',
                 'scope_paths':'tools/fixture.py','task_actions':'GOVERNANCE_SEMANTICS',
                 'use_skills':'SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md'},
                planner._policy(ROOT)):
            for relative in check.get('sources', []):
                target = repo/relative; target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes((ROOT/relative).read_bytes())
        (repo/'RESULTS').mkdir(exist_ok=True)
        (repo/'.gitignore').write_text('tools/.runtime/\n__pycache__/\n')
        (repo/'RESULTS'/f'{planner.MIGRATION_TASK}.json').write_text(json.dumps(
            {'task_id': planner.MIGRATION_TASK, 'status': 'COMPLETE', 'planner_product_pass': True}))
        helper._git(repo, 'add', 'tools', 'tests', 'SKILLS', 'RESULTS', '.gitignore')
        helper._git(repo, 'commit', '-m', 'disposable Planner product fixture')
        base = helper._git(repo, 'rev-parse', 'HEAD'); helper._git(repo, 'push', 'origin', 'main')
        helper._git(repo, 'checkout', 'gpt-dispatch')
        for name in ('CODEX_INPUT.md', 'CODEX_JOB_STATE.md'):
            (repo/'CENTRAL'/name).write_text(f'task_id: {planner.MIGRATION_TASK}\nstatus: COMPLETE\n')
        helper._git(repo, 'add', 'CENTRAL'); helper._git(repo, 'commit', '-m', f'ack dispatch {planner.MIGRATION_TASK} COMPLETE')
        parent = helper._git(repo, 'rev-parse', 'HEAD')
        md = metadata(); md.pop('input_blob'); md.update(task_id='PLANNER-NATIVE-FIXTURE',
            dispatch_base_commit=base, mainline_job='JOB4', reopen_job='JOB4',
            dispatch_parent_commit=parent,
            authority_mode='GOVERNANCE_REOPEN', executor_thread_id=thread,
            target_repo=helper._git(repo, 'remote', 'get-url', 'origin'), execution_checkout=str(repo),
            target_branch='main', job_contract='CENTRAL/ACTIVE_JOB_CONTRACT.json',
            ingress='DATA/Download/authorized.md', recommended_level='LEVEL_4',
            recommended_runtime_display='GPT-6.1 Sol / XHigh',
            terminal_status_sync_required='true', terminal_status_sync_token='FIXTUREPLAN')
        text = 'status: READY\n' + ''.join(f'{k}: {v}\n' for k,v in md.items())
        text += '\n```execution-intent\n' + json.dumps(intent()) + '\n```\n'
        (repo/'CENTRAL/CODEX_INPUT.md').write_text(text)
        ingress = repo/md['ingress']; ingress.parent.mkdir(parents=True, exist_ok=True)
        ingress.write_text('status: USER_AUTHORIZED_REOPEN\n' + ''.join(f'{k}: {md[k]}\n' for k in
            ('task_id','authority_mode','mainline_job','reopen_job','execution_scope','uses_2026_outcomes')))
        blob = helper._git(repo, 'hash-object', 'CENTRAL/CODEX_INPUT.md')
        (repo/'CENTRAL/CODEX_JOB_STATE.md').write_text('status: READY\ninput_path: CENTRAL/CODEX_INPUT.md\n' + ''.join(f'{k}: {v}\n' for k,v in md.items()) + f'input_hash_or_blob: {blob}\n')
        helper._git(repo, 'add', 'CENTRAL', md['ingress']); helper._git(repo, 'commit', '-m', 'thin READY fixture')
        helper._git(repo, 'push', 'origin', 'gpt-dispatch'); helper._git(repo, 'checkout', 'main')
        fixture.context(journal, thread, repo, 'xhigh')
        return repo, base, helper, env, {**md, 'input_blob': blob}, text, fixture

    def run_cli(self, repo, env, *args):
        result = subprocess.run([sys.executable, '-B', str(repo/'tools/execution_planner.py'), *args],
                                cwd=repo, env=env, text=True, capture_output=True)
        rows = [r for r in result.stdout.splitlines() if r.startswith('{')]
        return result, json.loads(rows[-1]) if rows else {}

    def publish(self, repo, helper, env, md, payload):
        return subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
            str(repo/'tools/set_executor_status.ps1'), '-Action', 'PLAN_ACCOUNTING', '-RepoPath', str(repo),
            '-TaskId', md['task_id'], '-InputBlob', md['input_blob'],
            '-ExpectedDispatchHead', helper._git(repo,'rev-parse','origin/gpt-dispatch'),
            '-ExpectedThreadId', md['executor_thread_id'], '-ExpectedMainBase', md['dispatch_base_commit'],
            '-PlanPayloadPath', str(payload)], cwd=repo, env=env, text=True, capture_output=True)

    def test_real_thin_acquisition_compile_cas_resume_and_terminal_blob(self):
        repo, base, helper, env, md, text, fixture = self.fixture()
        scratch = repo/'tools/.runtime/codex'
        for name, relative in [('input.md','CENTRAL/CODEX_INPUT.md'), ('state.md','CENTRAL/CODEX_JOB_STATE.md'), ('ingress.md',md['ingress'])]:
            (scratch/name).write_text(helper._git(repo,'show','origin/gpt-dispatch:'+relative)+'\n')
        construction = subprocess.run([sys.executable,'-B',str(repo/'tools/execution_readiness.py'),
            '--repo',str(repo),'--checkout',str(repo),'--target-repo',md['target_repo'],'--base',base,
            '--dispatch-input',str(scratch/'input.md'),'--dispatch-state',str(scratch/'state.md'),
            '--dispatch-ingress',str(scratch/'ingress.md')],cwd=repo,env=env,text=True,capture_output=True)
        self.assertEqual(0,construction.returncode,construction.stdout+construction.stderr)
        result, gate = fixture.run_preflight(repo, env)
        self.assertEqual('EXECUTE', gate.get('decision'), result.stdout+result.stderr)
        self.assertTrue(gate['planner_entry_required']); self.assertFalse(gate['canonical_mutations_allowed'])
        scratch = repo/'tools/.runtime/codex'; inventory = scratch/'inventory.json'; payload = scratch/'payload.json'
        inventory.write_text(json.dumps({'reads': [], 'mutations': ['tools/fixture.py'], 'validations': [], 'artifacts': []}))
        self.assertEqual('', helper._git(repo,'status','--porcelain'), 'unplanned fixture delta')
        result, compiled = self.run_cli(repo, env, 'compile', '--repo', str(repo), '--inventory', str(inventory), '--output', str(payload))
        self.assertEqual(0, result.returncode, result.stdout+result.stderr)
        first = self.publish(repo, helper, env, md, payload)
        self.assertEqual(0, first.returncode, first.stdout+first.stderr)
        relative = f'TEMPORARY/{md["task_id"]}/execution-plan.json'
        self.assertEqual([relative], helper._git(repo, 'ls-tree', '-r', '--name-only', 'origin/gpt-dispatch', '--', f'TEMPORARY/{md["task_id"]}').splitlines())
        # The initial publication leaves the immutable prior terminal pointer
        # intact; normal execution then initializes this lock's lifecycle.
        contract_path = repo/'CENTRAL/ACTIVE_JOB_CONTRACT.json'
        contract = json.loads(contract_path.read_text())
        contract.update(task_id=md['task_id'], status='RUNNING', current_task={
            'task_id': md['task_id'], 'status': 'RUNNING', 'input_blob': md['input_blob'],
            'dispatch_base_commit': base})
        contract_path.write_text(json.dumps(contract))
        (repo/'tools/fixture.py').write_text('bounded output\n')
        plan = json.loads(payload.read_text()); ledger = planner.ExecutionLedger(plan, root=repo)
        with patch.dict(os.environ, env):
            ledger.record_unit('U1', {'result': 'done'}, runtime_profile=plan['units'][0]['runtime']['effective_profile'])
        payload.write_text(json.dumps(plan))
        final = self.publish(repo, helper, env, md, payload)
        self.assertEqual(0, final.returncode, final.stdout+final.stderr)
        md['execution_plan_blob'] = helper._git(repo,'rev-parse','origin/gpt-dispatch:'+relative)
        checks = [{'skill': c['skill'], 'checks': [{'id': c['id'], 'exit_code': 0, 'argv': c['argv']}]} for c in plan['checks']]
        manifest = {'status': 'COMPLETE', 'authorized_input_blob': md['input_blob'], 'execution_plan': plan,
                    'plan_acceptance': {a: True for a in intent()['acceptance']}, 'skill_completion': {'receipts': checks}}
        self.assertEqual('PASS', planner.verify_package(repo, manifest, metadata=md)['status'])
        # The complete native package still verifies after a text checkout
        # projection; substantive edits retain the original terminal failure.
        effect = repo/'tools/fixture.py'
        original_bytes = effect.read_bytes()
        effect.write_bytes(original_bytes.replace(b'\r\n', b'\n'))
        self.assertEqual('PASS', planner.verify_package(repo, manifest, metadata=md)['status'])
        effect.write_bytes(b'changed native effect\n')
        with self.assertRaisesRegex(planner.PlanError, 'material output/side effect drift'):
            planner.verify_package(repo, manifest, metadata=md)
        effect.write_bytes(original_bytes)
        # A durable blob alone cannot certify another native executor's runtime.
        bad = copy.deepcopy(manifest)
        bad['execution_plan']['ledger']['units']['U1']['native_runtime']['thread_id'] = 'foreign'
        forged = scratch/'forged-plan.json'; forged.write_text(json.dumps(bad['execution_plan']))
        forged_md = {**md,'execution_plan_blob':helper._git(repo,'hash-object','-w',str(forged))}
        with self.assertRaisesRegex(planner.PlanError,'native unit runtime'):
            planner.verify_package(repo,bad,metadata=forged_md)
        state = planner.skill_router._parse_metadata(helper._git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))
        forged_plan = copy.deepcopy(plan); forged_plan['hard_boundaries'] = []; planner._seal(forged_plan)
        with patch.dict(os.environ,env), self.assertRaisesRegex(planner.PlanError,'original authority'):
            planner.validate_publication(repo,forged_plan,state,text)
        result, resumed = self.run_cli(repo, env, 'compile', '--repo', str(repo), '--output', str(payload))
        self.assertEqual(0, result.returncode, result.stdout+result.stderr)
        self.assertEqual(plan, json.loads(payload.read_text()))
        self.assertEqual(base, helper._git(repo,'rev-parse','HEAD'))
        bad = copy.deepcopy(manifest); bad['execution_plan']['ledger']['units']['U1']['native_runtime']['thread_id'] = 'foreign'
        # Exact durable blob comparison rejects any modified terminal ledger.
        with self.assertRaises(planner.PlanError): planner.verify_package(repo,bad,metadata=md)

    def test_missing_plan_and_prepublication_mutation_fail_without_remote_write(self):
        repo, base, helper, env, md, text, fixture = self.fixture()
        result, gate = fixture.run_preflight(repo, env)
        self.assertEqual('EXECUTE', gate.get('decision'), result.stdout+result.stderr)
        head = helper._git(repo,'rev-parse','origin/gpt-dispatch')
        with self.assertRaisesRegex(planner.PlanError,'missing'):
            planner.verify_package(repo,{'status':'COMPLETE','authorized_input_blob':md['input_blob']},metadata=md)
        (repo/'tools/fixture.py').write_text('before plan\n')
        inventory = repo/'tools/.runtime/codex/inventory.json'; inventory.write_text(json.dumps(
            {'reads': [], 'mutations': ['tools/fixture.py'], 'validations': [], 'artifacts': []}))
        result, verdict = self.run_cli(repo,env,'compile','--repo',str(repo),'--inventory',str(inventory),
                                       '--output',str(repo/'tools/.runtime/codex/payload.json'))
        self.assertEqual('STOP', verdict.get('status')); self.assertIn('before exact plan',verdict['reason'])
        self.assertEqual(head, helper._git(repo,'rev-parse','origin/gpt-dispatch'))

    def test_exact_base_activation_rejects_legacy_and_eol_does_not_invalidate_checks(self):
        repo, base, helper, env, md, text, fixture = self.fixture()
        with self.assertRaisesRegex(planner.PlanError,'mandatory Planner'):
            planner.bootstrap(repo,{**md,'intent_schema':None},text)
        plan = planner.compile_plan(repo,md,intent(),{'reads':[],'mutations':['tools/fixture.py'],'validations':[],'artifacts':[]})
        source = repo/'tools/workflow_policy_projection.py'; raw = source.read_bytes()
        source.write_bytes(raw.replace(b'\r\n',b'\n') if b'\r\n' in raw else raw.replace(b'\n',b'\r\n'))
        self.assertEqual('PASS',planner.verify_derived_plan(repo,plan)['status'])


class UserPauseBlockedTerminalTests(unittest.TestCase):
    """Exact Git pause/one-use repair; unfinished science never becomes accepted."""
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name); self.task = 'PLANNER-FIXTURE'
        self.paths = {'tools/execution_planner.py', 'tools/jev_checkpoints.py',
                      'tests/test_execution_planner.py', 'tests/test_jev_checkpoints.py'}
        self.git('init'); self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'Fixture'); self.git('config', 'core.autocrlf', 'false')
        self.manifest_path = 'RESULTS/' + self.task + '.json'
        self.baseline={'event_id':self.task+'::JOB4_EXACT_W14_BASELINE_ADOPTED',
            'candidate_id':'EXISTING','approved':True,'decision_evidence':{'path':'RESULTS/decision.json','hash_mode':'UTF8_LF','sha256':'a'*64}}
        self.save(self.manifest_path, {'task_id': self.task, 'status': 'RUNNING',
                                     'model_lifecycle_terminal_scope':{'research_baseline_authorizations':[self.baseline]},
                                     'model_lifecycle':{'events':[{'event_id':self.baseline['event_id'],'event_type':'BASELINE_CHANGED','candidate_id':self.baseline['candidate_id'],'baseline_authorization_evidence':self.baseline['decision_evidence']}]},
                                     'science': {'unchanged': True}, 'job45_complete': False})
        for path in self.paths: self.write(path, 'before\n')
        for path in ('tools/model_lifecycle_audit.py','tests/test_model_version_audit.py','tools/model_version_audit.py','tools/skill_router.py','tests/test_workflow_skill_integration_v2.py'):self.write(path,'before\n')
        self.pause = self.commit('pause main')
        self.write('CENTRAL/CODEX_INPUT.md', 'fixture exact input\n')
        self.input = self.git('hash-object', '-w', 'CENTRAL/CODEX_INPUT.md')
        self.plan = compile_units([unit('U1'), unit('U2')])
        self.plan['binding'].update(base_commit=self.pause, input_blob=self.input,
                                   execution_checkout=str(self.root))
        planner._seal(self.plan)
        ledger = planner.ExecutionLedger(self.plan)
        ledger.record_unit('U1', {'value': 1, 'unconsumed': 1},
                           runtime_profile=self.plan['units_by_id']['U1']['runtime']['effective_profile'])
        self.plan = ledger.plan
        self.plan_path = 'TEMPORARY/' + self.task + '/execution-plan.json'
        self.save(self.plan_path, self.plan)
        self.plan_blob = self.git('hash-object', '-w', self.plan_path)
        self.state = {'status': 'RUNNING', 'executor_status': 'PENDING',
            'executor_checkpoint': 'USER_PAUSE_PLAN_V62', 'task_id': self.task,
            'running_input_blob': self.input, 'running_main_base': self.pause,
            'executor_thread_id': self.plan['binding']['executor_thread_id'],
            'execution_plan_path': self.plan_path,
            'execution_plan_blob': self.plan_blob, 'execution_plan_version': str(self.plan['version']),
            'execution_plan_sha256': self.plan['plan_sha256']}
        self.save_state(); self.lock = self.commit('lock and exact paused plan')
        self.grant_path = 'DATA/Download/' + self.task + '/blocked-terminalization-repair-authorization.json'
        self.grant = {'schema_version': 1, 'kind': 'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINALIZATION_REPAIR',
            'authorization_id': 'PAUSE-ONE', 'task_id': self.task, 'current_input_blob': self.input,
            'original_lock_commit': self.lock, 'pause_checkpoint_main': self.pause,
            'pause_plan_version': self.plan['version'], 'pause_plan_blob': self.plan_blob,
            'pause_plan_sha256': self.plan['plan_sha256'], 'expected_dispatch_head': self.lock,
            'executor_thread_id': self.plan['binding']['executor_thread_id'],
            'requested_terminal_status': 'BLOCKED', 'blocker_class': 'USER_PAUSED_FOR_GOVERNANCE_EFFICIENCY_REPAIR',
            'user_authority': {'source': 'DIRECT_USER_MESSAGE', 'original_user_messages': ['Pause; terminalize only']},
            'one_time_repair': {'authorized': True, 'max_consumptions': 1,
                                'allowed_main_paths': sorted(self.paths)},
            'no_new_top_level_task': True, 'no_second_preflight': True, 'no_retry_budget_reset': True}
        self.save(self.grant_path, self.grant); self.publication = self.commit('grant publication')
        self.auth = self.git('rev-parse', self.publication + ':' + self.grant_path)
        self.state.update(executor_status='ACTIVE', blocked_terminalization_repair_grant_consumed='false',
                          blocked_terminalization_repair_grant_blob=self.auth)
        self.save_state(); self.activation = self.commit('activate terminal repair')
        self.git('checkout', '--detach', self.pause)
        for path in self.paths: self.write(path, 'after\n')
        self.checkpoint = self.commit('four source repair checkpoint')
        self.git('checkout', '--detach', self.activation)
        consumed = {**copy.deepcopy(self.grant), 'consumption': {'count': 1,
            'original_authorization_blob': self.auth, 'expected_dispatch_head': self.activation,
            'main_checkpoint': self.checkpoint, 'changed_main_paths': sorted(self.paths),
            'source_before_git_blobs': {p: self.git('rev-parse', self.pause + ':' + p) for p in self.paths},
            'source_after_git_blobs': {p: self.git('rev-parse', self.checkpoint + ':' + p) for p in self.paths},
            'focused_tests_exit_code': 0, 'terminal_regressions_exit_code': 0}}
        self.save(self.grant_path, consumed)
        self.consumed_blob = self.git('hash-object', self.grant_path)
        self.state.update(blocked_terminalization_repair_grant_consumed='true',
            blocked_terminalization_repair_grant_blob=self.consumed_blob,
            blocked_terminalization_repair_checkpoint=self.checkpoint)
        self.save_state(); self.consumption = self.commit('consume once')
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.consumption)
        self.git('checkout', '--detach', self.checkpoint)
        self.md = {**metadata(), 'task_id': self.task, 'input_blob': self.input,
                   'dispatch_base_commit': self.pause, 'dispatch_lock_commit': self.lock,
                   'execution_checkout': str(self.root), 'execution_plan_blob': self.plan_blob}
        self.manifest = json.loads((self.root/self.manifest_path).read_text())
        self.manifest.update(schema_version=3, status='BLOCKED', authorized_input_blob=self.input,
            base_commit=self.pause, original_lock_commit=self.lock,
            executor_thread_id=self.md['executor_thread_id'], execution_plan=copy.deepcopy(self.plan))
        self.receipt = {'schema_version': 1, 'kind': 'USER_PAUSE_BLOCKED', 'task_id': self.task,
            'input_blob': self.input, 'base_commit': self.pause, 'original_lock_commit': self.lock,
            'executor_thread_id': self.md['executor_thread_id'], 'pause_main': self.pause,
            'plan_version': self.plan['version'], 'plan_blob': self.plan_blob,
            'plan_sha256': self.plan['plan_sha256'], 'incomplete_units': ['U2'],
            'grant_path': self.grant_path, 'grant_publication_commit': self.publication,
            'original_authorization_blob': self.auth, 'grant_consumption_commit': self.consumption,
            'consumed_grant_blob': self.consumed_blob, 'source_repair_checkpoint': self.checkpoint,
            'source_effect_inventory': {p: {'hash_mode': 'RAW_BYTES',
                'sha256': hashlib.sha256((self.root/p).read_bytes()).hexdigest()} for p in self.paths}}
        self.manifest['user_pause_blocked'] = self.receipt
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', {'task_id': self.task,
            'base_commit': self.pause, 'current_task': self.md})
        self.save(self.manifest_path, self.manifest)

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.PIPE).decode().strip()

    def write(self, path, text):
        target = self.root/path; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(text)

    def save(self, path, value): self.write(path, json.dumps(value, indent=2) + '\n')
    def save_state(self): self.write('CENTRAL/CODEX_JOB_STATE.md', '\n'.join(k+': '+v for k,v in self.state.items())+'\n')
    def commit(self, message):
        self.git('add', '.'); self.git('commit', '-m', message); return self.git('rev-parse', 'HEAD')
    def verify(self):
        return planner.verify_user_pause_blocked(self.root, self.manifest, self.md, self.manifest['execution_plan'])

    def add_lineage_repair(self, activation_overrides=None, pending_overrides=None):
        extra={'tools/model_lifecycle_audit.py','tests/test_model_version_audit.py',
               'tools/execution_planner.py','tests/test_execution_planner.py'}
        self.git('checkout','--',self.manifest_path)
        self.git('checkout','--detach',self.consumption)
        def control_commit(message):
            self.git('add','--','CENTRAL/CODEX_JOB_STATE.md',self.lineage_path)
            self.git('commit','-m',message);return self.git('rev-parse','HEAD')
        self.state['executor_status']='PENDING';self.state.update(pending_overrides or {});self.save_state()
        self.git('add','CENTRAL/CODEX_JOB_STATE.md');self.git('commit','-m','pending additive authority')
        pending=self.git('rev-parse','HEAD')
        self.lineage_path='DATA/Download/'+self.task+'/blocked-terminal-lineage-projection-repair-authorization.json'
        grant={'schema_version':1,'kind':'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_LINEAGE_PROJECTION_REPAIR',
            'authorization_id':'ADDITIVE-ONE','task_id':self.task,'current_input_blob':self.input,
            'original_lock_commit':self.lock,'executor_thread_id':self.md['executor_thread_id'],
            'current_main_head':self.checkpoint,'prior_terminalization_repair_checkpoint':self.checkpoint,
            'pause_main':self.pause,'pause_plan_version':self.plan['version'],'pause_plan_blob':self.plan_blob,
            'pause_plan_sha256':self.plan['plan_sha256'],'expected_dispatch_head':pending,'blocked_status_required':True,
            'exact_existing_baseline_authorization':self.baseline,
            'one_time_bounded_repair':{'authorized':True,'max_consumptions':1,'allowed_main_paths':sorted(extra)},
            'continuation':dict(same_task=True,same_lock=True,same_writer=True,no_second_preflight=True,no_retry_reset=True,terminalize_blocked_only=True),
            'consumption':{'count':0}}
        self.save(self.lineage_path,grant)
        self.save_state();pub=control_commit('publish additive grant');auth=self.git('rev-parse',pub+':'+self.lineage_path)
        self.state.update(blocked_terminal_lineage_repair_grant_consumed='false',blocked_terminal_lineage_repair_prior_main=self.checkpoint)
        self.state['executor_status']='ACTIVE';self.state['blocked_terminal_lineage_repair_grant_blob']=auth
        self.state.update(activation_overrides or {})
        self.save_state();activation=control_commit('activate additive only')
        claimed=copy.deepcopy(grant);claimed['consumption']={'count':1,'original_authorization_blob':auth,
            'expected_dispatch_head':activation,'prior_main':self.checkpoint,
            'source_before_git_blobs':{p:self.git('rev-parse',self.checkpoint+':'+p) for p in extra}}
        self.save(self.lineage_path,claimed);consumed_blob=self.git('hash-object',self.lineage_path)
        self.state.update(blocked_terminal_lineage_repair_grant_consumed='true',blocked_terminal_lineage_repair_grant_blob=consumed_blob)
        self.save_state();consume=control_commit('consume additive before source')
        self.git('checkout','--detach',self.checkpoint)
        for path in extra:self.write(path,'lineage after\n')
        self.git('add','--',*sorted(extra));self.git('commit','-m','additive source only');checkpoint=self.git('rev-parse','HEAD')
        self.git('checkout','--detach',consume)
        claimed['completion']={'main_checkpoint':checkpoint,'changed_main_paths':sorted(extra),
            'source_after_git_blobs':{p:self.git('rev-parse',checkpoint+':'+p) for p in extra},
            'focused_tests_exit_code':0,'actual_targeted_tests':10}
        self.save(self.lineage_path,claimed);sealed_blob=self.git('hash-object',self.lineage_path)
        self.state.update(blocked_terminal_lineage_repair_grant_blob=sealed_blob,blocked_terminal_lineage_repair_checkpoint=checkpoint)
        self.save_state();seal=control_commit('seal additive checkpoint')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',seal);self.git('checkout','--detach',checkpoint)
        self.receipt['lineage_projection_repair']={'grant_path':self.lineage_path,'grant_publication_commit':pub,
            'original_authorization_blob':auth,'grant_consumption_commit':consume,'consumed_grant_blob':consumed_blob,
            'completion_commit':seal,'sealed_grant_blob':sealed_blob,'prior_main':self.checkpoint,'source_repair_checkpoint':checkpoint}
        self.md['research_baseline_authorizations']=[copy.deepcopy(self.baseline)]
        self.receipt['source_effect_inventory']={p:{'hash_mode':'RAW_BYTES','sha256':hashlib.sha256((self.root/p).read_bytes()).hexdigest()} for p in self.paths|extra}
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json',{'task_id':self.task,'base_commit':self.pause,'current_task':self.md})
        self.save(self.manifest_path,self.manifest)

    def add_thin_caller_repair(self, activation_overrides=None, consume_and_restore_v1=False, claim_overrides=None):
        self.add_lineage_repair()
        lineage=self.receipt['lineage_projection_repair'];prior=lineage['source_repair_checkpoint']
        allowed={'tools/model_version_audit.py','tools/skill_router.py','tools/execution_planner.py',
                 'tests/test_model_version_audit.py','tests/test_workflow_skill_integration_v2.py','tests/test_execution_planner.py'}
        path='DATA/Download/'+self.task+'/blocked-terminal-thin-caller-repair-authorization.json'
        self.git('checkout','--',self.manifest_path)
        self.git('checkout','--detach',lineage['completion_commit'])
        def commit(message):
            self.git('add','--',path,'CENTRAL/CODEX_JOB_STATE.md');self.git('commit','-m',message)
            return self.git('rev-parse','HEAD')
        self.state['executor_status']='PENDING';self.save_state()
        self.git('add','CENTRAL/CODEX_JOB_STATE.md');self.git('commit','-m','pending caller')
        old={'schema_version':1,'kind':'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_THIN_CALLER_REPAIR',
            'authorization_id':'CALLER-ONE','task_id':self.task,'current_input_blob':self.input,
            'original_lock_commit':self.lock,'executor_thread_id':self.md['executor_thread_id'],
            'prior_main':prior,'expected_dispatch_head':self.git('rev-parse','HEAD'),
            'pause_plan_version':self.plan['version'],'pause_plan_blob':self.plan_blob,'pause_plan_sha256':self.plan['plan_sha256'],
            'blocked_status_required':True,'predecessor_repairs':{'terminalization_checkpoint':self.checkpoint,'lineage_projection_checkpoint':prior},
            'exact_existing_baseline_authorization':self.baseline,'one_time_bounded_repair':{'authorized':True,'max_consumptions':1,
                'allowed_main_paths':sorted(allowed-{'tools/execution_planner.py','tests/test_execution_planner.py'})},
            'continuation':dict(same_task=True,same_lock=True,same_writer=True,no_second_preflight=True,no_retry_reset=True,terminalize_blocked_only=True),
            'consumption':{'count':0}}
        self.save(path,old);self.save_state();oldpub=commit('old caller grant');oldblob=self.git('rev-parse',oldpub+':'+path)
        if consume_and_restore_v1:
            consumed=copy.deepcopy(old);consumed['consumption']={'count':1,'original_authorization_blob':oldblob}
            self.save(path,consumed)
            self.state.update(executor_status='ACTIVE',blocked_terminal_thin_caller_repair_grant_consumed='true')
            self.save_state();commit('consume earlier v1')
            self.save(path,old)
        self.state.update(blocked_terminal_thin_caller_repair_grant_blob=oldblob,blocked_terminal_thin_caller_repair_grant_consumed='false',executor_status='PENDING')
        self.save_state();pending=commit('pending old caller scope')
        grant=copy.deepcopy(old);grant.update(revision=2,supersedes_unconsumed_blob=oldblob,expected_dispatch_head=pending)
        grant['one_time_bounded_repair']['allowed_main_paths']=sorted(allowed)
        self.save(path,grant);self.save_state();pub=commit('revised caller grant');auth=self.git('rev-parse',pub+':'+path)
        self.state.update(executor_status='ACTIVE',blocked_terminal_thin_caller_repair_grant_blob=auth,
                          blocked_terminal_thin_caller_repair_grant_consumed='false')
        self.state.update(activation_overrides or {});self.save_state();activation=commit('activate revised caller')
        claimed=copy.deepcopy(grant);claimed['consumption']={'count':1,'original_authorization_blob':auth,
            'expected_dispatch_head':activation,'prior_main':prior,
            'source_before_git_blobs':{p:self.git('rev-parse',prior+':'+p) for p in allowed}}
        self.save(path,claimed);claimblob=self.git('hash-object',path)
        self.state.update(blocked_terminal_thin_caller_repair_grant_consumed='true',blocked_terminal_thin_caller_repair_grant_blob=claimblob,
                          blocked_terminal_thin_caller_repair_original_authorization_blob=auth,blocked_terminal_thin_caller_repair_consumption_parent=activation)
        self.state.update(claim_overrides or {});self.save_state();claim=commit('consume caller once before source')
        self.git('checkout','--detach',prior)
        for p in allowed:self.write(p,'caller successor after\n')
        self.git('add','--',*sorted(allowed));self.git('commit','-m','caller six source checkpoint');checkpoint=self.git('rev-parse','HEAD')
        self.git('checkout','--detach',claim)
        claimed['completion']={'main_checkpoint':checkpoint,'changed_main_paths':sorted(allowed),
            'source_after_git_blobs':{p:self.git('rev-parse',checkpoint+':'+p) for p in allowed},'focused_tests_exit_code':0,'actual_targeted_tests':10}
        self.save(path,claimed);sealblob=self.git('hash-object',path)
        self.state.update(blocked_terminal_thin_caller_repair_grant_blob=sealblob,blocked_terminal_thin_caller_repair_checkpoint=checkpoint)
        self.save_state();seal=commit('seal caller source');self.git('update-ref','refs/remotes/origin/gpt-dispatch',seal)
        self.git('checkout','--detach',checkpoint)
        self.receipt['thin_caller_repair']={'grant_path':path,'grant_publication_commit':pub,'original_authorization_blob':auth,
            'grant_consumption_commit':claim,'consumed_grant_blob':claimblob,'completion_commit':seal,'sealed_grant_blob':sealblob,
            'prior_main':prior,'source_repair_checkpoint':checkpoint}
        self.receipt['source_effect_inventory']={p:{'hash_mode':'RAW_BYTES','sha256':hashlib.sha256((self.root/p).read_bytes()).hexdigest()}
            for p in self.paths|allowed|{'tools/model_lifecycle_audit.py'}}
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json',{'task_id':self.task,'base_commit':self.pause,'current_task':self.md})
        self.save(self.manifest_path,self.manifest)

    def add_sparse_recovery_repair(self):
        self.add_thin_caller_repair()
        self.git('add', '--', self.manifest_path, 'CENTRAL/ACTIVE_JOB_CONTRACT.json')
        self.git('commit', '-m', 'prior BLOCKED terminal package');base=self.git('rev-parse','HEAD')
        path='DATA/Download/'+self.task+'/blocked-terminal-sparse-recovery-repair-authorization.json'
        allowed={'tools/execution_planner.py','tools/skill_router.py',
                 'tests/test_execution_planner.py','tests/test_workflow_skill_integration_v2.py'}
        self.git('checkout','--detach',self.receipt['thin_caller_repair']['completion_commit'])
        def commit(message):
            self.git('add','--',path,'CENTRAL/CODEX_JOB_STATE.md');self.git('commit','-m',message)
            return self.git('rev-parse','HEAD')
        self.state['executor_status']='PENDING';self.save_state()
        self.git('add','CENTRAL/CODEX_JOB_STATE.md');self.git('commit','-m','pending sparse recovery')
        old={'schema_version':1,'kind':'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_SPARSE_RECOVERY_REPAIR',
            'authorization_id':'SPARSE-ONE','task_id':self.task,'current_input_blob':self.input,
            'original_lock_commit':self.lock,'executor_thread_id':self.md['executor_thread_id'],
            'exact_final_main':base,'expected_dispatch_head':self.git('rev-parse','HEAD'),
            'pause_plan_version':self.plan['version'],'pause_plan_blob':self.plan_blob,'pause_plan_sha256':self.plan['plan_sha256'],
            'terminal_status':'BLOCKED','one_time_bounded_repair':{'authorized':True,'max_consumptions':1,'allowed_main_paths':sorted(allowed)},
            'continuation':dict(same_task=True,same_lock=True,same_writer=True,no_second_preflight=True,no_retry_reset=True,terminalize_blocked_only=True),
            'consumption':{'count':0}}
        self.save(path,old);oldpub=commit('initial unused sparse grant');oldblob=self.git('rev-parse',oldpub+':'+path)
        self.state.update(blocked_terminal_sparse_recovery_repair_grant_consumed='false',
                          blocked_terminal_sparse_recovery_repair_grant_blob=oldblob)
        self.save_state();pending=commit('pending DONE dependencies')
        grant=copy.deepcopy(old);grant.update(revision=2,supersedes_unconsumed_blob=oldblob,
            expected_dispatch_head=pending,exact_done_read_recovery={})
        self.save(path,grant);pub=commit('revised sparse grant');auth=self.git('rev-parse',pub+':'+path)
        self.state.update(executor_status='ACTIVE',blocked_terminal_sparse_recovery_repair_grant_blob=auth)
        self.save_state();activation=commit('activate revised sparse repair')
        claimed=copy.deepcopy(grant);claimed['consumption']={'count':1,'original_authorization_blob':auth,
            'expected_dispatch_head':activation,'prior_main':base,
            'source_before_git_blobs':{p:self.git('rev-parse',base+':'+p) for p in allowed}}
        self.save(path,claimed);claimblob=self.git('hash-object',path)
        self.state.update(blocked_terminal_sparse_recovery_repair_grant_consumed='true',
            blocked_terminal_sparse_recovery_repair_grant_blob=claimblob,
            blocked_terminal_sparse_recovery_repair_original_authorization_blob=auth,
            blocked_terminal_sparse_recovery_repair_consumption_parent=activation)
        self.save_state();claim=commit('consume sparse once')
        self.git('checkout','--detach',base)
        for p in allowed:self.write(p,'sparse successor after\n')
        self.git('add','--',*sorted(allowed));self.git('commit','-m','exact four sparse sources');checkpoint=self.git('rev-parse','HEAD')
        self.git('checkout','--detach',claim)
        claimed['completion']={'main_checkpoint':checkpoint,'changed_main_paths':sorted(allowed),
            'source_after_git_blobs':{p:self.git('rev-parse',checkpoint+':'+p) for p in allowed},'focused_tests_exit_code':0}
        self.save(path,claimed);sealblob=self.git('hash-object',path)
        self.state.update(blocked_terminal_sparse_recovery_repair_grant_blob=sealblob,
                          blocked_terminal_sparse_recovery_repair_checkpoint=checkpoint)
        self.save_state();seal=commit('seal sparse sources');self.git('update-ref','refs/remotes/origin/gpt-dispatch',seal)
        self.git('checkout','--detach',checkpoint)
        self.receipt['sparse_recovery_repair']={'grant_path':path,'grant_publication_commit':pub,'original_authorization_blob':auth,
            'grant_consumption_commit':claim,'consumed_grant_blob':claimblob,'completion_commit':seal,'sealed_grant_blob':sealblob,
            'prior_main':base,'source_repair_checkpoint':checkpoint}
        self.receipt['source_effect_inventory']={p:{'hash_mode':'RAW_BYTES','sha256':hashlib.sha256((self.root/p).read_bytes()).hexdigest()}
            for p in self.paths|allowed|set(self.receipt['source_effect_inventory'])}
        self.save(self.manifest_path,self.manifest)

    def add_closure_umbrella(self):
        self.add_sparse_recovery_repair();base=self.receipt['sparse_recovery_repair']['source_repair_checkpoint']
        path='DATA/Download/'+self.task+'/blocked-terminal-closure-umbrella-authorization.json'
        self.git('checkout','--',self.manifest_path);self.git('checkout','--detach',self.receipt['sparse_recovery_repair']['completion_commit'])
        self.state['executor_status']='PENDING';self.save_state()
        self.git('rm','--','tools/execution_planner.py')  # Real control branch contains no main source owner.
        pending=self.commit('pending terminal umbrella')
        allowed=['tools/execution_planner.py','tests/test_execution_planner.py','tests/test_workflow_skill_integration_v2.py']
        grant={'schema_version':1,'kind':'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_CLOSURE_UMBRELLA',
            'authorization_id':'ONE-CLOSURE-WINDOW','task_id':self.task,'input_blob':self.input,'original_lock_commit':self.lock,
            'prior_main':base,'expected_dispatch_head':pending,'checkpoint':'USER_PAUSE_PLAN_V62',
            'plan':{'version':self.plan['version'],'blob':self.plan_blob,'sha256':self.plan['plan_sha256']},
            'repair_window':{'consume_once':True,'valid_until':'BLOCKED_ACK_AND_TRANSPORT_RETIREMENT',
                'no_new_grant_for_terminal_only_blockers':True,'same_root_cause_max_retries':2},
            'allowed_main_paths':allowed,'exact_historical_review_rule':{'unit_id':'A_R5_MODEL_SLIM_REPAIR_PROOF','pin_count':10,
                'allowed_regions':['execution_plan ledger output','actual_independent_reviews','actual_independent_review_history']},
            'consumption':{'count':0}}
        self.save(path,grant);pub=self.commit('publish one terminal closure window');auth=self.git('rev-parse',pub+':'+path)
        prefix='blocked_terminal_closure_umbrella_'
        self.state.update(executor_status='ACTIVE');self.state.update({prefix+'grant_consumed':'false',prefix+'grant_blob':auth})
        self.save_state();activation=self.commit('activate closure window')
        claimed=copy.deepcopy(grant);claimed['consumption']={'count':1,'original_authorization_blob':auth,
            'expected_dispatch_head':activation,'prior_main':base}
        self.save(path,claimed);claimblob=self.git('hash-object',path)
        self.state.update({prefix+'grant_consumed':'true',prefix+'grant_blob':claimblob,
            prefix+'original_authorization_blob':auth,prefix+'consumption_parent':activation})
        self.save_state();claim=self.commit('consume closure once');self.git('update-ref','refs/remotes/origin/gpt-dispatch',claim)
        self.git('checkout','--detach',base)
        self.write('tools/execution_planner.py','closure successor\n')
        checkpoint=self.commit('closure source checkpoint')
        self.receipt['closure_umbrella']={'grant_path':path,'grant_publication_commit':pub,'original_authorization_blob':auth,
            'grant_consumption_commit':claim,'consumed_grant_blob':claimblob,'prior_main':base,
            'source_repair_checkpoint':checkpoint}
        self.receipt['source_effect_inventory']['tools/execution_planner.py']={'hash_mode':'RAW_BYTES',
            'sha256':hashlib.sha256((self.root/'tools/execution_planner.py').read_bytes()).hexdigest()}
        self.save(self.manifest_path,self.manifest)

    def test_closure_umbrella_allows_bounded_successor_without_reopening_plan(self):
        self.add_closure_umbrella();before=copy.deepcopy(self.plan)
        proof=self.verify();self.assertFalse(proof['scientific_acceptance'])
        self.assertEqual('ONE-CLOSURE-WINDOW',proof['closure_umbrella_authorization']['authorization_id'])
        self.assertEqual(before,self.manifest['execution_plan'])
        self.write('MODEL/not-authorized.json','{}');self.commit('outside umbrella source scope')
        with self.assertRaises(planner.PlanError):self.verify()

    def test_closure_umbrella_count_reset_and_changed_frozen_source_fail(self):
        self.add_closure_umbrella();self.verify()
        proof=self.receipt['closure_umbrella'];checkpoint=proof['source_repair_checkpoint']
        self.write('tools/execution_planner.py','uncommitted source drift')
        with self.assertRaises(planner.PlanError):self.verify()
        self.git('checkout','--','tools/execution_planner.py',self.manifest_path)
        self.git('checkout','--detach',proof['grant_consumption_commit'])
        grant=json.loads((self.root/proof['grant_path']).read_text());grant['consumption']['count']=0
        self.save(proof['grant_path'],grant);reset=self.commit('illegal closure grant reset')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',reset);self.git('checkout','--detach',checkpoint)
        self.save(self.manifest_path,self.manifest)
        with self.assertRaises(planner.PlanError):self.verify()

    def test_sparse_recovery_exact_one_use_successor_and_frozen_plan(self):
        self.add_sparse_recovery_repair()
        proof=self.verify()
        self.assertEqual(2,proof['sparse_recovery_authorization']['revision'])
        self.assertFalse(proof['scientific_acceptance'])
        self.manifest['execution_plan']['version']+=1;planner._seal(self.manifest['execution_plan'])
        with self.assertRaises(planner.PlanError):self.verify()

    def test_sparse_recovery_claim_pins_and_sealed_consumption_cannot_change(self):
        self.add_sparse_recovery_repair()
        proof=self.receipt['sparse_recovery_repair'];old=proof['consumed_grant_blob'];proof['consumed_grant_blob']=self.auth
        with self.assertRaises(planner.PlanError):self.verify()
        proof['consumed_grant_blob']=old
        self.git('checkout','--',self.manifest_path)
        self.git('checkout','--detach',proof['completion_commit'])
        grant=json.loads((self.root/proof['grant_path']).read_text());grant['consumption']['count']=0
        self.save(proof['grant_path'],grant);head=self.commit('illegal sealed sparse reset')
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',head)
        self.git('checkout','--detach',proof['source_repair_checkpoint'])
        self.save(self.manifest_path,self.manifest)
        with self.assertRaises(planner.PlanError):self.verify()

    def test_thin_caller_exact_one_use_successor_passes(self):
        self.add_thin_caller_repair()
        self.assertEqual(self.baseline,self.verify()['carried_baseline_authorization'])
        proof=self.receipt['thin_caller_repair'];original=copy.deepcopy(proof)
        for k,v in [('prior_main',self.pause),('consumed_grant_blob',self.auth),('source_repair_checkpoint',self.checkpoint)]:
            proof[k]=v
            with self.subTest(k=k),self.assertRaises(planner.PlanError):self.verify()
            proof.update(original)
        self.manifest['status']='COMPLETE'
        with self.assertRaises(planner.PlanError):self.verify()

    def test_thin_caller_v1_consume_and_restore_cannot_be_superseded(self):
        self.add_thin_caller_repair(consume_and_restore_v1=True)
        with self.assertRaisesRegex(planner.PlanError,'caller.*consum'):self.verify()

    def test_thin_caller_claim_state_must_match_exact_consumed_authority(self):
        self.add_thin_caller_repair(claim_overrides={
            'blocked_terminal_thin_caller_repair_original_authorization_blob':self.auth,
            'blocked_terminal_thin_caller_repair_consumption_parent':self.lock})
        with self.assertRaisesRegex(planner.PlanError,'caller.*consumption'):self.verify()

    def test_thin_caller_cannot_reset_predecessor_consumption(self):
        self.add_thin_caller_repair({'blocked_terminal_lineage_repair_grant_consumed':'false'})
        with self.assertRaises(planner.PlanError):self.verify()

    def test_thin_caller_extra_source_and_post_pause_execution_fail(self):
        self.add_thin_caller_repair();self.write('CODE/unapproved.py','new science\n')
        with self.assertRaises(planner.PlanError):self.verify()
        (self.root/'CODE/unapproved.py').unlink()
        self.consumption=self.receipt['thin_caller_repair']['completion_commit']
        self.test_post_consumption_execution_even_if_later_restored_fails()

    def test_additive_lineage_carries_only_exact_existing_authorization(self):
        self.add_lineage_repair()
        self.assertEqual(self.baseline,self.verify()['carried_baseline_authorization'])
        for field,value in [('candidate_id','NEW'),('event_id','NEW'),('approved',False),('decision_evidence',{})]:
            self.md['research_baseline_authorizations']=[{**self.baseline,field:value}]
            with self.subTest(field=field),self.assertRaises(planner.PlanError):self.verify()
        self.md.pop('research_baseline_authorizations')
        with self.assertRaises(planner.PlanError):self.verify()

    def test_additive_foreign_lineage_extra_source_and_complete_fail(self):
        self.add_lineage_repair();proof=self.receipt['lineage_projection_repair']
        before=copy.deepcopy(proof);proof['prior_main']=self.pause
        with self.assertRaises(planner.PlanError):self.verify()
        proof.update(before);self.manifest['status']='COMPLETE'
        with self.assertRaises(planner.PlanError):self.verify()
        self.manifest['status']='BLOCKED';self.write('CODE/extra_research.py','prohibited\n')
        with self.assertRaises(planner.PlanError):self.verify()

    def test_additive_post_pause_execution_and_restoration_still_fail(self):
        self.add_lineage_repair()
        self.consumption=self.receipt['lineage_projection_repair']['completion_commit']
        self.test_post_consumption_execution_even_if_later_restored_fails()

    def test_additive_activation_cannot_reset_original_consumption(self):
        self.add_lineage_repair({'blocked_terminalization_repair_grant_consumed':'false'})
        with self.assertRaisesRegex(planner.PlanError,'post-consumption'):self.verify()

    def test_additive_pending_cannot_reset_original_consumption(self):
        self.add_lineage_repair(pending_overrides={'blocked_terminalization_repair_grant_consumed':'false'})
        with self.assertRaisesRegex(planner.PlanError,'post-consumption'):self.verify()

    def test_exact_partial_blocked_passes_without_execution_or_acceptance(self):
        before = copy.deepcopy(self.plan)
        self.assertEqual(self.paths, set(self.verify()['repair_paths']))
        self.assertEqual(before, self.manifest['execution_plan'])

    def test_same_partial_payload_under_complete_fails(self):
        self.manifest['status'] = 'COMPLETE'
        with self.assertRaises(planner.PlanError): self.verify()
        with self.assertRaises(planner.PlanError): planner.verify_terminal(self.plan, {})

    def test_missing_foreign_stale_and_incomplete_binding_fail(self):
        for key, value in [('task_id', 'foreign'), ('input_blob', 'a'*40),
                           ('base_commit', 'a'*40), ('original_lock_commit', 'a'*40),
                           ('plan_blob', 'a'*40), ('plan_sha256', '0'*64),
                           ('pause_main', self.checkpoint), ('incomplete_units', [])]:
            with self.subTest(key=key):
                original = copy.deepcopy(self.receipt); self.receipt[key] = value
                with self.assertRaises(planner.PlanError): self.verify()
                self.receipt.clear(); self.receipt.update(original)
        self.manifest.pop('user_pause_blocked')
        with self.assertRaises(planner.PlanError): self.verify()

    def test_post_pause_execution_and_extra_canonical_mutation_fail(self):
        self.manifest['execution_plan']['ledger']['executions'].append({'unit_id': 'U2'})
        with self.assertRaises(planner.PlanError): self.verify()
        self.manifest['execution_plan'] = copy.deepcopy(self.plan)
        self.write('CODE/research/new_science.py', 'not authorized\n')
        with self.assertRaises(planner.PlanError): self.verify()

    def test_scientific_manifest_rewrite_or_stale_source_inventory_fail(self):
        self.manifest['science'] = {'unchanged': False}
        with self.assertRaises(planner.PlanError): self.verify()
        self.manifest['science'] = {'unchanged': True}
        self.receipt['source_effect_inventory']['tools/jev_checkpoints.py']['sha256'] = '0'*64
        with self.assertRaises(planner.PlanError): self.verify()

    def test_detached_consumption_and_rehashed_physical_source_drift_fail(self):
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.activation)
        with self.assertRaisesRegex(planner.PlanError, 'not durable'): self.verify()
        self.git('update-ref', 'refs/remotes/origin/gpt-dispatch', self.consumption)
        self.write('tools/jev_checkpoints.py', 'unconsumed second repair\n')
        self.receipt['source_effect_inventory']['tools/jev_checkpoints.py']['sha256'] = hashlib.sha256(
            (self.root/'tools/jev_checkpoints.py').read_bytes()).hexdigest()
        with self.assertRaisesRegex(planner.PlanError, 'physical repair source'): self.verify()

    def test_post_consumption_execution_even_if_later_restored_fails(self):
        changed = copy.deepcopy(self.plan)
        ledger = planner.ExecutionLedger(changed)
        ledger.record_unit('U2', {'value': 2, 'unconsumed': 2},
            runtime_profile=changed['units_by_id']['U2']['runtime']['effective_profile'])
        env = {**os.environ, 'GIT_INDEX_FILE': str(self.root/'.git/tail-index')}
        def tail_commit(parent, payload):
            subprocess.run(['git','read-tree',parent],cwd=self.root,env=env,check=True,capture_output=True)
            plan_blob = self.plan_blob if payload == self.plan else subprocess.check_output(
                ['git','hash-object','-w','--stdin'],cwd=self.root,input=json.dumps(payload).encode()).decode().strip()
            state = {**self.state,'execution_plan_path':self.plan_path,'execution_plan_blob':plan_blob,
                'execution_plan_version':str(payload['version']),'execution_plan_sha256':payload['plan_sha256']}
            state_blob = subprocess.check_output(['git','hash-object','-w','--stdin'],cwd=self.root,
                input=('\n'.join(k+': '+v for k,v in state.items())+'\n').encode()).decode().strip()
            for path, value in [(self.plan_path,plan_blob),('CENTRAL/CODEX_JOB_STATE.md',state_blob)]:
                subprocess.run(['git','update-index','--add','--cacheinfo','100644,'+value+','+path],
                    cwd=self.root,env=env,check=True,capture_output=True)
            tree = subprocess.check_output(['git','write-tree'],cwd=self.root,env=env).decode().strip()
            return subprocess.check_output(['git','commit-tree',tree,'-p',parent],cwd=self.root,
                input=b'post-pause control update\n').decode().strip()
        bad = tail_commit(self.consumption, ledger.plan)
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',bad)
        with self.assertRaisesRegex(planner.PlanError,'post-consumption'): self.verify()
        restored = tail_commit(bad,self.plan)
        self.git('update-ref','refs/remotes/origin/gpt-dispatch',restored)
        with self.assertRaisesRegex(planner.PlanError,'post-consumption'): self.verify()
    def test_shallow_sparse_pause_runs_through_public_jev_cli(self):
        self.git('config', 'core.sparseCheckout', 'true')
        self.git('update-index', '--skip-worktree', 'tools/jev_checkpoints.py')
        (self.root/'tools/jev_checkpoints.py').unlink()
        # Mark exactly the actual main boundary shallow, retaining pinned control
        # objects; this exercises header ancestry without requiring a remote host.
        (self.root/'.git/shallow').write_text(self.pause+'\n')
        self.manifest['terminal_path_review'] = {'kind': 'USER_PAUSE_BLOCKED',
            'task_id': self.task, 'input_blob': self.input, 'base_commit': self.pause,
            'result': 'PASS', 'unresolved_findings': 0,
            'source_bindings': self.receipt['source_effect_inventory']}
        self.save(self.manifest_path, self.manifest)
        result = subprocess.run([sys.executable, str(ROOT/'tools/jev_checkpoints.py'),
            '--repo', str(self.root), '--audit-manifest', str(self.root/self.manifest_path),
            '--validate-policy', str(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json'),
            '--require-current-schema'],capture_output=True,text=True)
        self.assertEqual(0, result.returncode, result.stdout+result.stderr)


class AdministrativeClosureBridgeTests(unittest.TestCase):
    def setUp(self):
        self.task='JOB4_5-V62-HELD-ROBUSTNESS-COMPLETION-20261008'
        self.pub='2cd5933abf5aa5c9e0494728161f10cbf9d21d49'
        self.path='DATA/Download/'+self.task+'/administrative-closure-bridge-authorization-20261011.json'
        self.grant=json.loads(planner._exact_object(ROOT,self.pub,self.path))
        self.plan=json.loads(planner._exact_object(ROOT,self.pub,self.grant['execution_plan']['path']))
        self.proof={'dispatch_lock_commit':self.grant['original_lock_commit'],
            'bounded_repair_administrative_closure_grant':self.path,
            'bounded_repair_administrative_closure_grant_publication_commit':self.pub,
            'bounded_repair_administrative_closure_original_authorization_blob':subprocess.check_output(['git','rev-parse',self.pub+':'+self.path],cwd=ROOT).decode().strip(),
            'bounded_repair_administrative_closure_authorization_id':self.grant['authorization_id']}
    def verify(self,plan=None,proof=None,require_consumed=False):
        original=planner._git
        def snapshot(root,*args):
            if args==('rev-parse','origin/gpt-dispatch'):return '45e3aa19c88503e59b391cf5d22d76537a58012d'
            if args==('ls-remote','origin','refs/heads/gpt-dispatch'):return '45e3aa19c88503e59b391cf5d22d76537a58012d\trefs/heads/gpt-dispatch'
            if args==('rev-parse','origin/main'):return self.grant['observed_main_head']
            return original(root,*args)
        planner._exact_object(ROOT,'45e3aa19c88503e59b391cf5d22d76537a58012d','CENTRAL/CODEX_JOB_STATE.md')
        with patch.object(planner,'_git',side_effect=snapshot):
            return planner.verify_administrative_closure_authority(ROOT,plan or self.plan,proof or self.proof,require_consumed=require_consumed)
    def test_real_direct_user_publication_same_frozen_plan_is_valid_unconsumed(self):
        result=self.verify()
        self.assertEqual(3,result['grant']['limited_unverified_binding_count'])
        self.assertFalse(result['grant']['disposition']['historical_reproducibility_certified'])
    def test_foreign_lock_input_plan_and_extra_proof_are_rejected(self):
        for field,value in [('dispatch_lock_commit','a'*40),('bounded_repair_administrative_closure_grant',self.path+'x'),('bounded_repair_administrative_closure_override',True)]:
            p={**self.proof,field:value}
            with self.subTest(field=field),self.assertRaises(planner.PlanError):
                self.verify(proof=p)
        changed=copy.deepcopy(self.plan);changed['binding']['input_blob']='a'*40
        with self.assertRaises(planner.PlanError):self.verify(plan=changed)
    def test_consumption_is_required_not_implied_by_user_approval(self):
        with self.assertRaises(planner.PlanError):self.verify(require_consumed=True)
    def test_consumed_alias_cannot_be_restored_to_an_unconsumed_grant(self):
        exact=planner._exact_object;head='45e3aa19c88503e59b391cf5d22d76537a58012d'
        def altered(root,commit,path):
            raw=exact(root,commit,path)
            if commit==head and path=='CENTRAL/CODEX_JOB_STATE.md':
                raw='bounded_repair_administrative_closure_grant_consumed: true\n'+raw
            return raw
        with patch.object(planner,'_exact_object',side_effect=altered),self.assertRaisesRegex(planner.PlanError,'consumed/restored'):
            self.verify()
    def scope(self):
        entries={p:(m,b) for m,b,s,p in (line.split(None,3) for line in subprocess.check_output(['git','ls-files','--stage'],cwd=ROOT).decode().splitlines())}
        return planner._AdministrativeHistoricalBindings(ROOT,self.grant['historical_bindings'],entries)
    def test_exact_four_unverified_occurrences_are_separate_from_verified_sources(self):
        scope=self.scope()
        for row in self.grant['historical_bindings'][:3]:
            owner=row['declared_by'][0]
            for pointer in row['exact_sha256_json_pointers']:
                parent=tuple(p.replace('~1','/').replace('~0','~') for p in pointer.split('/')[1:-1])
                value=scope.declaration(owner,parent)
                disposition=scope.match(owner,parent,value)
                self.assertEqual('UNVERIFIED',disposition['status'])
                self.assertNotIn('git_commit',disposition)
        scope.finish(require_verified_historical=False)
        self.assertEqual(4,len(scope.unverified))
    def test_pointer_hash_duplicate_and_missing_occurrence_fail_closed(self):
        scope=self.scope();row=self.grant['historical_bindings'][0];owner=row['declared_by'][0];pointer=('source_files','engine')
        value=scope.declaration(owner,pointer)
        self.assertIsNone(scope.match(owner,('wrong','engine'),value))
        with self.assertRaises(planner.PlanError):scope.match(owner,pointer,{**value,'sha256':'0'*64})
        scope.match(owner,pointer,value)
        with self.assertRaises(planner.PlanError):scope.match(owner,pointer,value)
        with self.assertRaises(planner.PlanError):scope.finish()
    def test_four_w14_sources_require_authentic_git_hash_proof(self):
        scope=self.scope()
        for row in self.grant['historical_bindings'][3:]:
            owner=row['declared_by'][0]; pointer=tuple(p for p in row['exact_sha256_json_pointers'][0].split('/')[1:-1])
            pin=scope.match(owner,pointer,scope.declaration(owner,pointer))
            self.assertEqual('VERIFIED_GIT_OBJECT',pin['status'])
            self.assertEqual(row['expected_sha256'],pin['sha256'])
            self.assertEqual('1b32567351b0615650f4b0dfb0640b8568311287',pin['git_commit'])
        with self.assertRaises(planner.PlanError):scope.finish()

    def consumed_fixture(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);r=Path(tmp.name)
        def git(*args,env=None,data=None):
            result=subprocess.run(['git',*args],cwd=r,env=env,input=data,capture_output=True)
            if result.returncode:raise AssertionError('fixture Git failed: '+result.stderr.decode('utf8'))
            if len(args)==3 and args[:2]==('update-ref','refs/remotes/origin/gpt-dispatch'):
                subprocess.run(['git','update-ref','refs/heads/gpt-dispatch',args[2]],cwd=r,check=True,capture_output=True)
            return result.stdout.decode().strip()
        git('init','-q');git('config','user.name','administrative bridge fixture');git('config','user.email','fixture@example.invalid')
        git('remote','add','origin',str(r))
        objects=subprocess.check_output(['git','rev-parse','--path-format=absolute','--git-path','objects'],cwd=ROOT).decode().strip()
        (r/'.git/objects/info/alternates').write_text(objects.replace('\\','/')+'\n',encoding='utf8',newline='\n')
        base=self.grant['observed_main_head'];git('read-tree',base)
        for p in self.grant['scope']['source_paths']:
            q=r/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_text('fixture exact administrative source\n')
            git('add','--',p)
        tree=git('write-tree');checkpoint=git('commit-tree',tree,'-p',base,data=b'source checkpoint fixture\n')
        git('update-ref','HEAD',checkpoint)
        receipt=copy.deepcopy(self.grant); parent='45e3aa19c88503e59b391cf5d22d76537a58012d'
        receipt['consumption']=dict(count=1,original_authorization_blob=self.proof['bounded_repair_administrative_closure_original_authorization_blob'],
            expected_dispatch_head=parent,main_checkpoint=checkpoint,source_before_git_blobs=self.grant['scope']['source_before_git_blobs'],
            source_after_git_blobs={p:git('rev-parse',checkpoint+':'+p) for p in self.grant['scope']['source_paths']},
            execution_plan_blob=self.grant['execution_plan']['blob'],focused_validation=dict(status='PASS',exit_code=0))
        state=planner.skill_router._parse_metadata(planner._exact_object(ROOT,parent,'CENTRAL/CODEX_JOB_STATE.md'))
        proof=copy.deepcopy(self.proof);env={**os.environ,'GIT_INDEX_FILE':str(r/'.git/transport-test-index')}
        def transaction(parent,files):
            git('read-tree',parent,env=env)
            for p,value in files.items():
                if value is None:git('update-index','--force-remove','--',p,env=env);continue
                blob=git('hash-object','-w','--stdin',data=value.encode())
                git('update-index','--add','--cacheinfo','100644,'+blob+','+p,env=env)
            tree=git('write-tree',env=env);return git('commit-tree',tree,'-p',parent,data=b'transport fixture\n')
        grant_blob=git('hash-object','-w','--stdin',data=json.dumps(receipt).encode())
        prefix=planner.ADMINISTRATIVE_CLOSURE_PROOF
        state.update({prefix+k:proof[prefix+k] for k in ('_grant','_grant_publication_commit','_authorization_id')})
        state.update({prefix+'_grant_blob':grant_blob,prefix+'_grant_consumed':'true'})
        serialize=lambda s:'\n'.join(k+': '+str(v) for k,v in s.items())+'\n'
        consumption=transaction(parent,{self.path:json.dumps(receipt),'CENTRAL/CODEX_JOB_STATE.md':serialize(state)})
        proof.update({prefix+'_consumption_commit':consumption,prefix+'_grant_blob':grant_blob})
        git('update-ref','refs/remotes/origin/gpt-dispatch',consumption);git('update-ref','refs/remotes/origin/main',checkpoint)
        return r,git,transaction,serialize,state,receipt,proof,consumption,checkpoint
    def test_real_git_consumption_and_physical_source_pin_are_enforced(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        self.assertEqual(checkpoint,planner.verify_administrative_closure_authority(r,self.plan,proof)['checkpoint'])
        (r/'tools/execution_planner.py').write_text('unconsumed drift\n')
        with self.assertRaisesRegex(planner.PlanError,'physical source drift'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_fresh_ci_without_cached_dispatch_ref_uses_real_advertised_head(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        git('update-ref','-d','refs/remotes/origin/gpt-dispatch')
        self.assertEqual(checkpoint,planner.verify_administrative_closure_authority(r,self.plan,proof)['checkpoint'])
    def test_full_terminal_readers_receive_only_the_verified_missing_dispatch_cache(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        git('update-ref','-d','refs/remotes/origin/gpt-dispatch')
        before=git('rev-parse','HEAD');index=git('write-tree')
        planner.verify_administrative_closure_authority(r,self.plan,proof)
        self.assertEqual(head,git('rev-parse','origin/gpt-dispatch'))
        self.assertEqual(before,git('rev-parse','HEAD'))
        self.assertEqual(index,git('write-tree'))
        self.assertEqual(head,git('rev-parse','refs/heads/gpt-dispatch'))
    def test_administrative_cache_materialization_rejects_conflict_and_remote_movement(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        subprocess.run(['git','update-ref','refs/remotes/origin/gpt-dispatch',self.pub],cwd=r,check=True,capture_output=True)
        with self.assertRaisesRegex(planner.PlanError,'cached control head conflicts'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
        self.assertEqual(self.pub,git('rev-parse','origin/gpt-dispatch'))
        git('update-ref','-d','refs/remotes/origin/gpt-dispatch')
        original=planner._git;calls=[]
        def moved(root,*args):
            if args==('ls-remote','origin','refs/heads/gpt-dispatch'):
                calls.append(args)
                if len(calls)>1:return self.pub+'\trefs/heads/gpt-dispatch'
            return original(root,*args)
        with patch.object(planner,'_git',side_effect=moved),self.assertRaisesRegex(planner.PlanError,'control head moved'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
        self.assertNotEqual(0,subprocess.run(['git','rev-parse','--verify','origin/gpt-dispatch'],cwd=r,capture_output=True).returncode)
    def test_malformed_remote_advertisement_is_not_a_cached_ref_fallback(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        original=planner._git
        def malformed(root,*args):
            if args==('ls-remote','origin','refs/heads/gpt-dispatch'):return head+'\trefs/heads/main'
            return original(root,*args)
        with patch.object(planner,'_git',side_effect=malformed),self.assertRaisesRegex(planner.PlanError,'advertised control head'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_missing_cache_is_not_created_for_invalid_authority_or_source(self):
        for failure in ('authority','source'):
            r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
            git('update-ref','-d','refs/remotes/origin/gpt-dispatch')
            if failure=='authority':proof['dispatch_lock_commit']='0'*40
            else:(r/'tools/execution_planner.py').write_text('unapproved source drift\n')
            with self.subTest(failure=failure),self.assertRaises(planner.PlanError):
                planner.verify_administrative_closure_authority(r,self.plan,proof)
            self.assertNotEqual(0,subprocess.run(['git','show-ref','--verify','refs/remotes/origin/gpt-dispatch'],cwd=r,capture_output=True).returncode)
    def test_exact_cache_fetch_failure_and_creation_race_fail_closed(self):
        native_run=subprocess.run
        for failure in ('fetch','race'):
            r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
            git('update-ref','-d','refs/remotes/origin/gpt-dispatch')
            def failing(argv,**kwargs):
                if argv[:5]==['git','fetch','--no-tags','--depth=1','origin'] and failure=='fetch':
                    return subprocess.CompletedProcess(argv,1,b'',b'fixture unavailable exact fetch')
                if argv[:4]==['git','update-ref','--no-deref','refs/remotes/origin/gpt-dispatch'] and len(argv)==6:
                    native_run(['git','update-ref','refs/remotes/origin/gpt-dispatch',self.pub],cwd=r,check=True,capture_output=True)
                return native_run(argv,**kwargs)
            with self.subTest(failure=failure),patch.object(planner.subprocess,'run',side_effect=failing),self.assertRaisesRegex(planner.PlanError,'fetch failed|creation raced'):
                planner.verify_administrative_closure_authority(r,self.plan,proof)
            if failure=='race':self.assertEqual(self.pub,git('rev-parse','origin/gpt-dispatch'))
            else:self.assertNotEqual(0,native_run(['git','show-ref','--verify','refs/remotes/origin/gpt-dispatch'],cwd=r,capture_output=True).returncode)
    def test_dangling_symbolic_cache_cannot_write_a_foreign_ref(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        git('update-ref','-d','refs/remotes/origin/gpt-dispatch')
        target='refs/heads/foreign-missing'
        git('symbolic-ref','refs/remotes/origin/gpt-dispatch',target)
        with self.assertRaisesRegex(planner.PlanError,'symbolic or unreadable'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
        self.assertEqual(target,git('symbolic-ref','refs/remotes/origin/gpt-dispatch'))
        self.assertNotEqual(0,subprocess.run(['git','show-ref','--verify','--quiet',target],cwd=r,capture_output=True).returncode)
    def test_stale_cached_ref_cannot_replace_the_real_foreign_remote_owner(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        foreign={**state,'executor_thread_id':'foreign-writer'}
        tip=tx(head,{'CENTRAL/CODEX_JOB_STATE.md':serialize(foreign)})
        git('update-ref','refs/heads/gpt-dispatch',tip)
        self.assertEqual(head,git('rev-parse','origin/gpt-dispatch'))
        with self.assertRaisesRegex(planner.PlanError,'original owner changed'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
    def technical_fixture(self,*,parent=None,extra=False):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        failed='ae8b2e8dad94387c609bb8b875f6026e0558054a'
        package=json.loads(planner._exact_object(ROOT,failed,'RESULTS/'+self.task+'.json'))
        proof=copy.deepcopy(package['terminal_review_overlay_proof'])
        git('read-tree',failed)
        for path in self.grant['scope']['source_paths']:
            raw=subprocess.check_output(['git','show',failed+':'+path],cwd=ROOT)
            (r/path).write_bytes(raw+b'\n# exact in-envelope shallow-CI compatibility fixture\n')
            git('add','--',path)
        if extra:
            (r/'foreign.txt').write_text('outside Bridge source scope\n');git('add','--','foreign.txt')
        tree=git('write-tree');repair=git('commit-tree',tree,'-p',parent or failed,data=b'exact technical repair fixture\n')
        git('update-ref','HEAD',repair)
        git('update-ref','refs/remotes/origin/gpt-dispatch','4a29bdee46426f94895f5d3f63fa1d15b518d0e0')
        proof[planner.ADMINISTRATIVE_CLOSURE_PROOF+'_technical_repair_checkpoint']=repair
        return r,git,proof,repair
    def test_one_exact_technical_successor_preserves_original_consumption(self):
        r,git,proof,repair=self.technical_fixture()
        result=planner.verify_administrative_closure_authority(r,self.plan,proof)
        self.assertEqual('987a7e81e3e40a7db583bd8fd30e50eb608716ab',result['checkpoint'])
        self.assertEqual(repair,result['technical_checkpoint'])
        self.assertEqual(self.grant['scope']['source_before_git_blobs'],result['source_before'])
        for path in self.grant['scope']['source_paths']:
            self.assertEqual(git('rev-parse',repair+':'+path),result['replacements'][path])
        receipt=json.loads(planner._exact_object(r,'4a29bdee46426f94895f5d3f63fa1d15b518d0e0',self.path))
        self.assertEqual(1,receipt['consumption']['count'])
        self.assertEqual(result['checkpoint'],receipt['consumption']['main_checkpoint'])
    def second_technical_fixture(self,*,parent=None,extra=False):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        failed='07b5fbceb4b3ba31be89a31bdb81df72977454f3'
        package=json.loads(planner._exact_object(ROOT,failed,'RESULTS/'+self.task+'.json'))
        proof=copy.deepcopy(package['terminal_review_overlay_proof']);git('read-tree',failed)
        for path in self.grant['scope']['source_paths']:
            (r/path).write_bytes(subprocess.check_output(['git','show',failed+':'+path],cwd=ROOT)+b'\n# bounded second same-cause source fixture\n')
            git('add','--',path)
        if extra:
            (r/'foreign.txt').write_text('outside source scope\n');git('add','--','foreign.txt')
        repair=git('commit-tree',git('write-tree'),'-p',parent or failed,data=b'second exact technical fixture\n')
        git('update-ref','HEAD',repair);git('update-ref','refs/remotes/origin/gpt-dispatch','4a29bdee46426f94895f5d3f63fa1d15b518d0e0')
        proof[planner.ADMINISTRATIVE_CLOSURE_PROOF+'_technical_retry_checkpoint']=repair
        return r,git,proof,repair
    def test_second_same_cause_technical_successor_keeps_both_prior_checkpoints_and_count_one(self):
        r,git,proof,repair=self.second_technical_fixture()
        result=planner.verify_administrative_closure_authority(r,self.plan,proof)
        self.assertEqual('987a7e81e3e40a7db583bd8fd30e50eb608716ab',result['checkpoint'])
        self.assertEqual('baa8db4a183dabbc0885f323c50a9e908f30d677',result['technical_checkpoint'])
        self.assertEqual(repair,result['technical_retry_checkpoint'])
        for path in self.grant['scope']['source_paths']:
            self.assertEqual(git('rev-parse',repair+':'+path),result['replacements'][path])
        self.assertEqual(1,json.loads(planner._exact_object(r,'4a29bdee46426f94895f5d3f63fa1d15b518d0e0',self.path))['consumption']['count'])
    def test_second_technical_successor_rejects_foreign_parent_scope_and_third_retry(self):
        for parent,extra in [('baa8db4a183dabbc0885f323c50a9e908f30d677',False),(None,True)]:
            r,git,proof,repair=self.second_technical_fixture(parent=parent,extra=extra)
            with self.subTest(parent=parent,extra=extra),self.assertRaisesRegex(planner.PlanError,'technical retry'):
                planner.verify_administrative_closure_authority(r,self.plan,proof)
        r,git,proof,repair=self.second_technical_fixture()
        proof[planner.ADMINISTRATIVE_CLOSURE_PROOF+'_technical_third_checkpoint']=repair
        with self.assertRaisesRegex(planner.PlanError,'extra caller authority'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_technical_successor_rejects_foreign_parent_extra_path_and_physical_drift(self):
        for parent,extra in [('987a7e81e3e40a7db583bd8fd30e50eb608716ab',False),(None,True)]:
            r,git,proof,repair=self.technical_fixture(parent=parent,extra=extra)
            with self.subTest(parent=parent,extra=extra),self.assertRaisesRegex(planner.PlanError,'technical successor'):
                planner.verify_administrative_closure_authority(r,self.plan,proof)
        r,git,proof,repair=self.technical_fixture()
        (r/'tools/execution_planner.py').write_text('unproved replacement\n')
        with self.assertRaisesRegex(planner.PlanError,'physical source drift'):
            planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_technical_successor_requires_current_head_index_and_literal_sha(self):
        for change in ('head','index','sha'):
            r,git,proof,repair=self.technical_fixture()
            if change=='head':git('update-ref','HEAD','ae8b2e8dad94387c609bb8b875f6026e0558054a')
            elif change=='index':git('read-tree','ae8b2e8dad94387c609bb8b875f6026e0558054a')
            else:proof[planner.ADMINISTRATIVE_CLOSURE_PROOF+'_technical_repair_checkpoint']=''
            with self.subTest(change=change),self.assertRaisesRegex(planner.PlanError,'technical successor'):
                planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_shallow_metadata_descendants_retain_exact_raw_source_lineage(self):
        r,git,proof,repair=self.technical_fixture()
        parent=repair;children=[]
        for text in ('first exact terminal metadata','second exact terminal metadata'):
            blob=git('hash-object','-w','--stdin',data=(text+'\n').encode())
            git('update-index','--cacheinfo','100644,'+blob+',CENTRAL/CURRENT_STATUS.md')
            tree=git('write-tree');parent=git('commit-tree',tree,'-p',parent,data=b'terminal metadata fixture\n')
            children.append(parent)
        git('update-ref','HEAD',parent)
        (r/'.git/shallow').write_text(children[0]+'\n')
        self.assertEqual(repair,planner.verify_administrative_closure_authority(r,self.plan,proof)['technical_checkpoint'])
    def test_count_one_then_restored_count_zero_is_not_reusable(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        restored={k:v for k,v in state.items() if not k.startswith(planner.ADMINISTRATIVE_CLOSURE_PROOF+'_')}
        tip=tx(head,{self.path:json.dumps(self.grant),'CENTRAL/CODEX_JOB_STATE.md':serialize(restored)})
        git('update-ref','refs/remotes/origin/gpt-dispatch',tip)
        with self.assertRaisesRegex(planner.PlanError,'consumed/restored'):
            planner.verify_administrative_closure_authority(r,self.plan,self.proof,require_consumed=False)
    def test_retry_reset_and_second_consumption_are_rejected(self):
        for change in ('retry','count'):
            r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
            if change=='retry':state['retry_accounting_b64']='e30='
            else:receipt['consumption']['count']=2
            tip=tx(receipt['consumption']['expected_dispatch_head'],{self.path:json.dumps(receipt),'CENTRAL/CODEX_JOB_STATE.md':serialize(state)})
            proof[planner.ADMINISTRATIVE_CLOSURE_PROOF+'_consumption_commit']=tip
            proof[planner.ADMINISTRATIVE_CLOSURE_PROOF+'_grant_blob']=git('rev-parse',tip+':'+self.path)
            git('update-ref','refs/remotes/origin/gpt-dispatch',tip)
            with self.subTest(change=change),self.assertRaises(planner.PlanError):planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_retirement_requires_exact_canonical_procedure_and_plan_reference(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        package=json.loads(planner._exact_object(ROOT,self.grant['observed_main_head'],'RESULTS/'+self.task+'.json'))
        package['administrative_closure']={'historical_provenance_status':'UNVERIFIED'};package['terminal_review_overlay_proof'].update(proof)
        final=tx(checkpoint,{'RESULTS/'+self.task+'.json':json.dumps(package)})
        state['status']='COMPLETE';state.pop('running_input_blob');state.pop('running_main_base')
        state['execution_plan_terminal_reference']=final+':RESULTS/'+self.task+'.json#execution_plan'
        retired=tx(head,{self.path:None,self.grant['execution_plan']['path']:None,'CENTRAL/CODEX_JOB_STATE.md':serialize(state)})
        git('update-ref','refs/remotes/origin/gpt-dispatch',retired)
        self.assertEqual(checkpoint,planner.verify_administrative_closure_authority(r,self.plan,proof)['checkpoint'])
        state.pop('execution_plan_terminal_reference')
        bad=tx(retired,{'CENTRAL/CODEX_JOB_STATE.md':serialize(state)})
        git('update-ref','refs/remotes/origin/gpt-dispatch',bad)
        with self.assertRaisesRegex(planner.PlanError,'canonical reference missing|premature retirement in lineage'):planner.verify_administrative_closure_authority(r,self.plan,proof)
    def test_dependency_branch_resolves_literal_head_and_checks_exact_disposition(self):
        r,git,tx,serialize,state,receipt,proof,head,checkpoint=self.consumed_fixture()
        package_path='RESULTS/'+self.task+'.json'
        package=json.loads(planner._exact_object(ROOT,self.grant['observed_main_head'],package_path))
        package['administrative_closure']={**self.grant['disposition'],'historical_limits':self.grant['historical_bindings'][:3]}
        package['terminal_review_overlay_proof'].update(proof)
        final=tx(checkpoint,{package_path:json.dumps(package)})
        git('update-ref','HEAD',final);git('read-tree',final)
        entries={p:(mode,blob) for mode,blob,stage,p in (l.split(None,3) for l in git('ls-files','--stage').splitlines())}
        metadata=json.loads(planner._exact_object(ROOT,self.grant['observed_main_head'],'CENTRAL/ACTIVE_JOB_CONTRACT.json'))['current_task']
        metadata.update(proof)
        # Stop at the proven declaration reader boundary; the real full closure
        # is also exercised by prepare-CI on every terminal checkpoint.
        with patch.object(planner,'_AdministrativeHistoricalBindings',side_effect=RuntimeError('exact reader reached')) as reader:
            with self.assertRaisesRegex(RuntimeError,'exact reader reached'):
                planner.committed_dependency_paths(r,self.plan,metadata,entries,self.plan['skills'])
            reader.assert_called_once_with(r,self.grant['historical_bindings'],entries)
        package['administrative_closure']['historical_limits']=[]
        bad=tx(final,{package_path:json.dumps(package)});git('update-ref','HEAD',bad);git('read-tree',bad)
        entries[package_path]=('100644',git('rev-parse',bad+':'+package_path))
        with self.assertRaisesRegex(planner.PlanError,'canonical limited disposition changed'):
            planner.committed_dependency_paths(r,self.plan,metadata,entries,self.plan['skills'])

class HigherReadOnlyChildTests(unittest.TestCase):
    def make_plan(self, *, mode='CHILD', mutation=None, handle='higher-child'):
        md = {**metadata(), 'recommended_level': 'LEVEL_3'}
        row = unit('R', mutation=mutation)
        facts = {'mode': mode, 'lineage': md['task_id'],
                 'domain': row['task_type'], 'shared_state': [],
                 'handles': ([{'handle': handle, 'lineage': md['task_id'],
                               'domain': row['task_type'], 'available': True,
                               'trustworthy': True, 'profile': 'SOL_XHIGH'}]
                             if mode == 'CHILD' else [])}
        inventory = {'reads': [], 'mutations': row['mutates'],
                     'validations': [], 'artifacts': [],
                     'routing_facts': {'R': facts}}
        return planner.compile_plan(ROOT, md, intent(), inventory, units=[row])

    def record(self, plan, *, model='gpt-6.1-sol', reasoning='xhigh',
               parent='fixture-native-thread', spawn_parent=None,
               depth=1, agent_path='/root/protected_review',
               selected_thread='higher-child'):
        from io import BytesIO
        journal = Path('/fixture-native-journal.jsonl')
        header = {'payload': {'parent_thread_id': parent,
                  'source': {'subagent': {'thread_spawn': {
                      'parent_thread_id': parent if spawn_parent is None else spawn_parent,
                      'depth': depth, 'agent_path': agent_path}}}}}
        native = {'source': 'NATIVE_TURN_CONTEXT', 'thread_id': selected_thread,
                  'turn_id': 'fixture-turn', 'model': model, 'reasoning': reasoning,
                  'journal': str(journal), 'writer_ownership_certified': False}
        real_open = Path.open
        real_exists = Path.exists
        def exists_fixture(path):
            # Explicit synthetic host presence, not native runtime evidence.
            return True if path == ROOT / '.git' else real_exists(path)
        def open_fixture(path, *args, **kwargs):
            if path == journal:
                return BytesIO((json.dumps(header) + '\n').encode('utf-8'))
            return real_open(path, *args, **kwargs)
        with patch.object(planner.runtime_levels, 'native_runtime', return_value=native), \
             patch.object(Path, 'exists', exists_fixture), \
             patch.object(Path, 'open', open_fixture):
            return planner.ExecutionLedger(plan, root=ROOT).record_unit(
                'R', {'value': 'review', 'unconsumed': None},
                runtime_profile='SOL_XHIGH', native_thread_id=selected_thread)

    def test_high_parent_can_select_xhigh_read_only_child_without_changing_binding(self):
        plan = self.make_plan()
        self.assertEqual('SOL_HIGH', plan['binding']['configured_profile'])
        runtime = plan['units_by_id']['R']['runtime']
        self.assertEqual('SOL_XHIGH', runtime['effective_profile'])
        self.assertEqual('CHILD', runtime['routing_mode'])
        self.assertFalse(runtime['continuing_owner'])
        self.assertEqual('higher-child', runtime['reuse_handle_or_baton_pointer'])
        planner.verify_derived_plan(ROOT, plan)

    def test_high_coordinator_still_cannot_execute_protected_semantics(self):
        with self.assertRaisesRegex(planner.PlanError, 'capability floor'):
            self.make_plan(mode='COORDINATOR')

    def test_unclassified_continuing_owner_still_cannot_escape_floor(self):
        with self.assertRaisesRegex(planner.PlanError, 'capability floor'):
            planner.compile_plan(ROOT, {**metadata(), 'recommended_level': 'LEVEL_3'},
                                 intent(), {'reads': [], 'mutations': [],
                                            'validations': [], 'artifacts': []},
                                 units=[unit('R')])

    def test_higher_child_cannot_take_canonical_mutations(self):
        with self.assertRaisesRegex(planner.PlanError, 'canonical writer'):
            self.make_plan(mutation='tools/fixture.py')

    def test_original_writer_cannot_masquerade_as_child(self):
        with self.assertRaisesRegex(planner.PlanError, 'canonical writer'):
            self.make_plan(handle=metadata()['executor_thread_id'])

    def test_exact_xhigh_child_native_fixture_records_read_only_result(self):
        plan = self.make_plan()
        record = self.record(plan)
        self.assertEqual('DONE', record['state'])
        self.assertEqual([], record['mutations'])
        self.assertEqual('fixture-native-thread',
                         record['native_runtime']['parent_thread_id'])
        self.assertEqual('SOL_HIGH', plan['binding']['configured_profile'])

    def test_planned_floor_never_substitutes_for_actual_child_model(self):
        for changes in ({'reasoning': 'high'}, {'model': 'gpt-6-luna'}):
            with self.subTest(changes=changes), \
                 self.assertRaisesRegex(planner.PlanError, 'actual native unit runtime'):
                self.record(self.make_plan(), **changes)

    def test_direct_native_parentage_depth_and_agent_path_remain_required(self):
        for changes in ({'parent': 'foreign-parent'},
                        {'spawn_parent': 'foreign-parent'},
                        {'depth': 2}, {'agent_path': ''}):
            with self.subTest(changes=changes), \
                 self.assertRaisesRegex(planner.PlanError, 'parent provenance'):
                self.record(self.make_plan(), **changes)

    def test_different_native_child_cannot_satisfy_selected_actor(self):
        with self.assertRaisesRegex(planner.PlanError, 'selected child'):
            self.record(self.make_plan(), selected_thread='foreign-child')


if __name__ == '__main__': unittest.main()
