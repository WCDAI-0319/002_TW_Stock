"""Prospective governance behavior, with legacy packages retaining their rules."""
import copy
import hashlib
import json
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch

from tools import execution_planner as planner, job_controller, skill_router
from tools import jev_checkpoints as jev, model_lifecycle_audit as lifecycle
from tests.test_execution_planner import compile_units, metadata, unit

ROOT = Path(__file__).resolve().parents[1]


class GovernanceSimplificationTests(unittest.TestCase):
    def test_indexed_native_receipt_retains_selected_actor_and_runtime_floor(self):
        from tools import runtime_levels
        thread='12345678-1234-1234-1234-123456789abc'
        with tempfile.TemporaryDirectory() as temporary:
            home=Path(temporary)/'sessions'; home.mkdir()
            journal=home/('rollout-'+thread+'_current.jsonl')
            journal.write_text('\n'.join(json.dumps(r) for r in [
                {'type':'session_meta','payload':{'id':thread}},
                {'type':'turn_context','payload':{'cwd':str(ROOT),'model':'gpt-6.1-sol',
                    'effort':'xhigh','turn_id':'current'}}])+'\n',encoding='utf8')
            with closing(sqlite3.connect(Path(temporary)/'state_5.sqlite')) as db:
                with db:
                    db.execute('CREATE TABLE threads (id TEXT, rollout_path TEXT)')
                    db.execute('INSERT INTO threads VALUES (?, ?)',(thread,str(journal)))
            native=runtime_levels.native_runtime(thread,ROOT,home)
            self.assertEqual('PASS',runtime_levels.check_runtime('LEVEL_4',native,ROOT)['status'])
            decision={'routing_mode':'CHILD','continuing_owner':False,'reused_agent_or_thread':True,
                      'reuse_handle_or_baton_pointer':thread}
            planner.verify_routed_activation(decision,native,'original-parent')
            with self.assertRaises(planner.PlanError):
                planner.verify_routed_activation(decision,{**native,'thread_id':'foreign'},'original-parent')
            self.assertEqual('MISS_MODEL',runtime_levels.check_runtime('LEVEL_4',
                {**native,'model':'gpt-6-luna','reasoning':'low'},ROOT)['status'])
            self.assertFalse(native['writer_ownership_certified'])

    def test_terminal_sync_clears_only_this_task_and_preserves_job(self):
        authority = {'active_task_id': 'T', 'mainline_job': 'JOB4', 'uses_2026_outcomes': False}
        pointer = {'task_id': 'T', 'mainline_job': 'JOB4', 'job_status': 'ACTIVE'}
        result = job_controller.terminal_current_state(authority, pointer, 'T', 'COMPLETE')
        self.assertIsNone(result['authorization']['active_task_id'])
        self.assertEqual('T',result['authorization']['last_completed_task_id'])
        self.assertEqual('COMPLETE',result['authorization']['last_completed_task_status'])
        self.assertEqual('ACTIVE', result['pointer']['job_status'])
        self.assertFalse(result['job_complete'])
        self.assertEqual('T', authority['active_task_id'])
        failed=job_controller.terminal_current_state({**authority,'last_completed_task_id':'PRIOR'},pointer,'T','FAILED')
        self.assertEqual('PRIOR',failed['authorization']['last_completed_task_id'])
        with self.assertRaises(ValueError):
            job_controller.terminal_current_state({**authority, 'active_task_id': 'OTHER'}, pointer, 'T', 'COMPLETE')
        with self.assertRaises(ValueError):
            job_controller.terminal_current_state(authority,{**pointer,'current_task':{
                'intent_schema':'EXECUTION_INTENT_V1','task_id':'OLD_TASK'}},'T','COMPLETE')

    def test_current_same_lock_bootstrap_checkpoint_is_verifiable(self):
        pointer = json.loads((ROOT/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
        if pointer.get('task_id') != 'GOV-PRE-JOB45-GOVERNANCE-SIMPLIFICATION-20261005':
            self.skipTest('live bootstrap integration is scoped to its active task')
        verifier = skill_router.verify_running_checkpoint if pointer.get('status') == 'ACTIVE' else skill_router._verify_checkpoint_authority
        self.assertEqual('PASS', verifier(ROOT, pointer)['status'])

    def test_parent_ceiling_does_not_force_child_runtime(self):
        row = unit('M')
        row.update(task_type='documentation', actions=[])
        routed = planner._route_unit(ROOT, {**metadata(), 'configured_profile': 'SOL_XHIGH'}, row, cache={})
        self.assertEqual('LUNA_MEDIUM', routed['effective_profile'])
        self.assertEqual('LUNA_MEDIUM', routed['minimum_model_floor'])

    def test_thin_terminal_cli_resolves_only_verified_current_transport(self):
        pointer=json.loads((ROOT/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
        if pointer.get('task_id')!='GOV-PRE-JOB45-GOVERNANCE-SIMPLIFICATION-20261005' or not pointer.get('terminal_manifest'):
            self.skipTest('task-bound public CLI integration needs its prepared terminal')
        md=skill_router._parse_metadata(planner._git(ROOT,'cat-file','blob',pointer['current_task']['input_blob']))
        # Hydration does not own the separately tested source/receipt validator.
        with patch('tools.execution_planner.verify_package',side_effect=lambda root,manifest,**kw:({'status':'PASS'},kw['metadata'])):
            compiled=skill_router._compiled_task_metadata(ROOT,md,pointer['current_task']['input_blob'],
                pointer['terminal_manifest'],verify_checks=False)
        self.assertEqual(pointer['current_task']['execution_plan_blob'],compiled['execution_plan_blob'])
        with self.assertRaisesRegex(ValueError,'pointer identity'):
            skill_router._compiled_task_metadata(ROOT,{**md,'dispatch_base_commit':'0'*40},
                pointer['current_task']['input_blob'],pointer['terminal_manifest'],verify_checks=False)
        with self.assertRaisesRegex(ValueError,'conflicting'):
            skill_router._compiled_task_metadata(ROOT,{**md,'execution_plan_path':'TEMPORARY/OTHER/plan.json'},
                pointer['current_task']['input_blob'],pointer['terminal_manifest'],verify_checks=False)
        historical=copy.deepcopy(pointer)
        proofs={'bounded_repair_grant_publication_commit':'c'*40,
                'terminal_text_identity_grant_blob':'d'*40,'w14_registry_recovery_grant_blob':'e'*40}
        historical['current_task'].update(proofs)
        manifest=json.loads((ROOT/pointer['terminal_manifest']).read_text(encoding='utf8'))
        with patch('tools.execution_planner.load_task_manifest',return_value=historical), \
             patch('tools.execution_planner.verify_package',side_effect=lambda root,manifest,**kw:({'status':'PASS'},kw['metadata'])):
            compiled=skill_router._compiled_task_metadata(ROOT,md,pointer['current_task']['input_blob'],
                manifest=manifest,verify_checks=False)
            self.assertTrue(all(compiled[k]==v for k,v in proofs.items()))
            with self.assertRaisesRegex(ValueError,'conflicting'):
                skill_router._compiled_task_metadata(ROOT,{**md,'bounded_repair_grant_publication_commit':'f'*40},
                    pointer['current_task']['input_blob'],manifest=manifest,verify_checks=False)

    def test_mechanical_class_cannot_hide_mutation_or_semantic_validation(self):
        row = unit('META')
        row.update(actions=[], runtime_kind='MECHANICAL_METADATA')
        self.assertEqual('mechanical', planner._runtime_unit(metadata(), row).task_type)
        for changes in ({'mutates':['tools/x.py']}, {'validates':['CENTRAL/SPEC.md']},
                        {'actions':['MODEL_VALIDATE']}, {'argv':['python','runner.py']}):
            with self.subTest(changes=changes), self.assertRaises(planner.PlanError):
                planner._runtime_unit(metadata(), {**row, **changes})

    def test_validation_layers_keep_terminal_full_and_unit_focused(self):
        policy = skill_router.load_policy(ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json')
        md = {**metadata(), 'task_class':'governance_repair', 'scope_paths':'tools/execution_planner.py',
              'task_actions':'GOVERNANCE_SEMANTICS',
              'use_skills':'SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md',
              'required_skills':'SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md'}
        md.pop('intent_schema')
        terminal = skill_router.selected_check_commands(ROOT, md, policy)
        focused = skill_router.selected_check_commands(ROOT, md, policy, validation_layer='UNIT')
        self.assertGreater(len(terminal), len(focused))
        self.assertIn('governance_full_regressions', [c['id'] for c in terminal])
        self.assertNotIn('governance_full_regressions', [c['id'] for c in focused])
        with self.assertRaises(skill_router.RoutingError):
            skill_router.selected_check_commands(ROOT, md, policy, validation_layer='UNKNOWN')

    def test_optional_unavailable_advice_is_cached_without_a_second_call(self):
        cache = {}; calls = []
        def unavailable(payload):
            calls.append(payload)
            from tools.jev_adapter import JevUnavailable
            raise JevUnavailable('SERVICE_UNAVAILABLE')
        args = dict(checkpoint='NEXT_RUNTIME_RECOMMENDATION', input_scope={'choices':['A','B']},
                    evidence_hashes={'source':'a'*64}, deterministic_facts={}, adviser=unavailable, cache=cache)
        first = jev.evaluate_checkpoint(**args)
        second = jev.evaluate_checkpoint(**args)
        self.assertEqual('jev_unavailable', first['skip_reason'])
        self.assertEqual(1, len(calls))
        self.assertEqual('SERVICE_UNAVAILABLE', second['failure_class'])
        self.assertFalse(second['jev_invoked'])

    def test_research_record_needs_exact_evidence_and_single_owners(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); (root/'RESULTS').mkdir()
            evidence = root/'RESULTS/result.json'; evidence.write_bytes(b'{"observed":true}\n')
            binding = {'path':'RESULTS/result.json', 'sha256':hashlib.sha256(evidence.read_bytes()).hexdigest()}
            record = {'candidate_id':'C1', 'task_id':'T', 'definition':{'rule':'bounded'},
                      'parameters':{'k':3}, 'parents':[], 'input_bindings':[binding], 'result_bindings':[binding],
                      'disposition':'REJECTED', 'definition_owner':'RESULTS/candidates.json#C1',
                      'evidence_owner':'RESULTS/result.json', 'disposition_owner':'RESULTS/candidates.json#C1'}
            record['definition_sha256'] = planner.digest({k:record[k] for k in ('candidate_id','task_id','definition','parameters')})
            record['disposition_sha256'] = planner.digest({k:record[k] for k in ('candidate_id','task_id','disposition')})
            (root/'RESULTS/candidates.json').write_text(json.dumps({'records':[record]}))
            self.assertEqual([], lifecycle.audit_research_records(root, [record], task_id='T'))
            for change in ({'task_id':'FOREIGN'}, {'definition_owner':''}, {'parents':['C1']},
                           {'disposition':'PROMOTED'}, {'input_bindings':[{**binding,'sha256':'0'*64}]}):
                self.assertTrue(lifecycle.audit_research_records(root, [{**record, **change}], task_id='T'))
            self.assertTrue(lifecycle.audit_research_records(root, [record, copy.deepcopy(record)], task_id='T'))
            for change in ({'definition_owner':'RESULTS/missing.json#C1'},
                           {'definition_owner':'RESULTS/candidates.json#OTHER'},
                           {'definition':{'rule':'changed'}}, {'parameters':{'k':4}},
                           {'disposition':'RETAINED'}, {'definition_sha256':'0'*64},
                           {'parents':[{**binding,'candidate_id':'SPOOFED'}]}):
                with self.subTest(change=change):
                    self.assertTrue(lifecycle.audit_research_records(root,[{**record,**change}],task_id='T'))

    def test_lightweight_research_terminal_retains_reverse_coverage_without_a_snapshot(self):
        from tests.test_model_version_audit import ReverseModelCompletenessTests
        fixture = ReverseModelCompletenessTests(); fixture.setUp(); self.addCleanup(fixture.doCleanups)
        fixture.latest(fixture.v2); (fixture.root/fixture.v3).unlink()
        block = fixture.manifest['model_lifecycle']; event = block['events'][0]
        event.update(record_format='RESEARCH_RECORD_V1', event_type='RESEARCH_CANDIDATE',
            task_id='TASK', definition={'size':.5}, parameters={}, parents=[], disposition='REJECTED',
            definition_owner='DATA/terminal_manifest.json#A', disposition_owner='DATA/terminal_manifest.json#A',
            evidence_owner='DATA/candidates.csv', input_bindings=[fixture.binding('DATA/candidates.csv')],
            result_bindings=[fixture.binding('DATA/candidates.csv')])
        event['definition_sha256'] = planner.digest({k:event[k] for k in ('candidate_id','task_id','definition','parameters')})
        event['disposition_sha256'] = planner.digest({k:event[k] for k in ('candidate_id','task_id','disposition')})
        event.pop('snapshots'); block.update(schema_version=2, disposition='RESEARCH_RECORDS_REGISTERED')
        fixture.refresh_coverage()
        (fixture.root/'DATA/terminal_manifest.json').write_text(json.dumps(fixture.manifest))
        self.assertEqual([], fixture.errors())
        event['promotion'] = True
        self.assertTrue(any('CURRENT_COMPOSITION' in e for e in fixture.errors()), fixture.errors())

    def test_terminal_manifest_receipts_do_not_create_a_hash_cycle_or_hide_result_changes(self):
        relative = 'RESULTS/T.json'
        package = {'task_id':'T', 'terminal_evidence':'RESULTS/T.md', 'status':'COMPLETE',
                   'authorized_input_blob':'a'*40, 'base_commit':'b'*40,
                   'original_lock_commit':'c'*40, 'findings':{'repair':'exact'},
                   'execution_plan':{'ledger':{'units':{}}}, 'skill_completion':{}}
        raw = json.dumps(package).encode()
        identity = planner.ExecutionLedger._task_manifest_identity(relative, raw)
        self.assertIsNotNone(identity)
        updated = copy.deepcopy(package); updated['execution_plan']['ledger']['units']['T'] = {'state':'DONE'}
        self.assertEqual(identity, planner.ExecutionLedger._task_manifest_identity(relative, json.dumps(updated).encode()))
        updated['findings']['repair'] = 'changed'
        self.assertNotEqual(identity, planner.ExecutionLedger._task_manifest_identity(relative, json.dumps(updated).encode()))
        self.assertIsNone(planner.ExecutionLedger._task_manifest_identity('RESULTS/OTHER.json', raw))

    def test_actual_high_runtime_cannot_be_hidden_behind_low_recommendation(self):
        from tools import work_unit_router as router
        row = unit('M'); row.update(task_type='documentation',actions=[])
        decision = planner._route_unit(ROOT, {**metadata(),'configured_profile':'SOL_XHIGH'},row,cache={})
        record = {'runtime_profile':'SOL_XHIGH','native_runtime':{'model':'gpt-6.1-sol','reasoning':'xhigh'}}
        with self.assertRaisesRegex(ValueError,'escalation'):
            router.audit_runtime_execution([decision], {'M':record}, ROOT)
        record['escalation_reason'] = 'independent evidence conflict confirmed by semantic review'
        self.assertEqual('PASS',router.audit_runtime_execution([decision], {'M':record}, ROOT)['status'])

    def test_dynamic_child_work_is_scoped_and_retry_binding_is_not_replaced(self):
        from tests.test_execution_planner import intent
        source=intent(); source['dynamic_branches']={'CHILD':{
            'task_type':'governance_repair','paths':['tests/**'],'actions':['GOVERNANCE_SEMANTICS']}}
        plan=compile_units(source=source); ledger=planner.ExecutionLedger(plan,root=ROOT)
        plan['ledger']['retry_binding']={'store':'original-immutable-owner'}
        planner._seal(plan)
        original=copy.deepcopy(plan)
        ledger.instantiate('CHILD',unit('NEXT',mutation='tests/child.py'),reason='new lawful regression within original intent')
        self.assertEqual(original['binding'],plan['binding'])
        self.assertEqual(original['ledger']['retry_binding'],plan['ledger']['retry_binding'])
        self.assertEqual('PASS',planner.validate_plan_transition(original,plan)['status'])
        with self.assertRaises(planner.PlanError):
            ledger.instantiate('CHILD',unit('FOREIGN',mutation='tools/foreign.py'),reason='outside class')
        with self.assertRaises(planner.PlanError):
            ledger.replan('U1','RESERVED_OR_AUTHORITY_CHANGE',reason='unapproved authority')

    def test_focused_review_needs_a_real_independent_identity(self):
        manifest={'schema_version':3,'task_id':'T','authorized_input_blob':'a'*40,'base_commit':'b'*40,
            'executor_thread_id':'parent', 'terminal_path_review':{
                'task_id':'T','input_blob':'a'*40,'base_commit':'b'*40,'kind':'INDEPENDENT_REVIEW',
                'result':'PASS','unresolved_findings':0,'source_bindings':{'tools/x.py':{'sha256':'c'*64,'hash_mode':'UTF8_LF'}},
                'native_runtime':{'source':'NATIVE_TURN_CONTEXT','turn_id':'native-turn','thread_id':'child',
                                  'parent_thread_id':'parent','agent_path':'/root/reviewer'}}}
        native = manifest['terminal_path_review']['native_runtime']; native['unit_id'] = 'REVIEW'
        manifest['execution_plan'] = {'ledger':{'units':{'REVIEW':{
            'state':'DONE','native_runtime':copy.deepcopy(native),'outputs':{'result':{'status':'PASS','unresolved_findings':0,
            'source_bindings':copy.deepcopy(manifest['terminal_path_review']['source_bindings'])}}}}}}
        jev.audit_manifest(manifest)
        reference=copy.deepcopy(manifest); canonical=reference['execution_plan']
        reference['current_execution_plan_reference']={'exact':'current'}
        reference['execution_plan']={'ledger':{'units':{}}}
        with self.assertRaisesRegex(ValueError,'canonical resolved'):
            jev.audit_manifest(reference)
        jev.audit_manifest(reference,resolved_plan=canonical)
        manifest['terminal_path_review']['native_runtime']['thread_id']='parent'
        with self.assertRaisesRegex(ValueError,'independent'):
            jev.audit_manifest(manifest)

    def test_focused_jev_review_rejects_a_forged_unbound_advisory(self):
        manifest={'schema_version':3,'task_id':'T','authorized_input_blob':'a'*40,'base_commit':'b'*40,
            'terminal_path_review':{'task_id':'T','input_blob':'a'*40,'base_commit':'b'*40,
                'kind':'JEV_ADVISORY','result':'PASS','unresolved_findings':0,
                'source_bindings':{'tools/x.py':{'sha256':'c'*64,'hash_mode':'UTF8_LF'}},
                'jev_record':{'checkpoint':'NEXT_TASK_REVIEW','state':'INVOKED',
                    'result':{'choice':'REJECT','authorizes_reserved_action':True},'material_effect':False,
                    'input_fingerprint':'FOREIGN_TASK'}}}
        with self.assertRaisesRegex(ValueError,'advisory'):
            jev.audit_manifest(manifest)
        scope={k:manifest['terminal_path_review'][k] for k in ('task_id','input_blob','base_commit','source_bindings')}
        record=jev.evaluate_checkpoint(checkpoint='NEXT_TASK_REVIEW',input_scope=scope,
            evidence_hashes={'tools/x.py':'c'*64},deterministic_facts={'reserved_actions_authorized':False},
            adviser=lambda _: {'result':{'choice':'PASS','unresolved_findings':0}})
        manifest['terminal_path_review']['jev_record']=record
        jev.audit_manifest(manifest)
        record['input_scope']['task_id']='OTHER'
        with self.assertRaisesRegex(ValueError,'fingerprint'):
            jev.audit_manifest(manifest)

    def test_large_one_turn_native_child_retains_model_and_effort_evidence(self):
        from tools import runtime_levels
        thread='12345678-1234-1234-1234-123456789abc'
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/('rollout-'+thread+'.jsonl')
            records=[{'type':'session_meta','payload':{'id':thread}},
                     {'type':'turn_context','payload':{'cwd':str(ROOT),'model':'gpt-6-luna','effort':'low','turn_id':'turn'}},
                     {'type':'response_item','payload':{'text':'x'*(5*1024*1024)}}]
            path.write_text('\n'.join(json.dumps(r) for r in records)+'\n',encoding='utf8')
            native=runtime_levels.native_runtime(thread,ROOT,temporary)
            self.assertEqual(('gpt-6-luna','low'),(native['model'],native['reasoning']))
            self.assertEqual('NATIVE_TURN_CONTEXT',native['source'])

    def test_token_only_or_stale_active_task_cannot_satisfy_terminal_current_status(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary); (root/'CENTRAL').mkdir()
            pointer={'task_id':'T','mainline_job':'JOB4','status':'COMPLETE',
                     'base_commit':'a'*40, 'current_task':{'task_id':'T','mainline_job':'JOB4',
                     'dispatch_base_commit':'a'*40,'input_blob':'b'*40,'intent_schema':'EXECUTION_INTENT_V1','status':'COMPLETE'}}
            authority={'mainline_job':'JOB4','active_task_id':None}
            (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps(pointer))
            auth=root/'CENTRAL/MAINLINE_AUTHORIZATION.json'; auth.write_text(json.dumps(authority))
            current=root/'CENTRAL/CURRENT_STATUS.md'
            current.write_text('Task: T\nTask Status: COMPLETE\nJob: JOB4\nJob Complete: false\n## Next Gate\nTOKEN: explicit next-Job user gate\n')
            argv=['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/validate_terminal_current_status.ps1'),'-Token','TOKEN','-RepoPath',str(root)]
            self.assertEqual(0,subprocess.run(argv,capture_output=True).returncode)
            auth.write_text(json.dumps({**authority,'active_task_id':'T'}))
            self.assertNotEqual(0,subprocess.run(argv,capture_output=True).returncode)
            auth.write_text(json.dumps(authority)); current.write_text('TOKEN\n## Next Gate\nTOKEN\n')
            self.assertNotEqual(0,subprocess.run(argv,capture_output=True).returncode)


if __name__ == '__main__':
    unittest.main()
