"""Production Planner/router behavior at the existing delegation boundary."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import execution_planner as ep, work_unit_router as router
from tools.jev_checkpoints import CheckpointError
from tools import gov_ai_routing_audit as audit

ROOT = Path(__file__).resolve().parents[1]


def row(name, *, writes=(), reads=(), deps=()):
    return dict(unit_id=name, goal='Read exact metadata '+name, task_type='repository_cleanup',
                runtime_kind='MECHANICAL_METADATA', reads=list(reads), validates=[],
                mutates=list(writes), reserved=[], actions=[],
                inputs={d:dict(unit=d,projection=['result']) for d in deps},
                outputs=['result'], side_effects=list(writes))


def facts(handle='metadata-child', *, domain='repository_cleanup', **changes):
    result=dict(mode='CHILD', lineage='CONFORMANCE-FIXTURE', domain=domain,
                handles=[dict(handle=handle,lineage='CONFORMANCE-FIXTURE',domain=domain,
                              available=True,trustworthy=True,profile='LUNA_MEDIUM')],
                new_agent_reason='prior_unavailable',baton_pointer='RESULTS/exact-baton.json',shared_state=[])
    result.update(changes)
    return result


def binding():
    return dict(task_id='CONFORMANCE-FIXTURE', executor_thread_id='root-native', configured_profile='SOL_XHIGH')


def compile_rows(rows, routing):
    md={**binding(), 'task_class':'governance_repair', 'dispatch_base_commit':'a'*40,
        'input_blob':'b'*40, 'mainline_job':'JOB4', 'authority_mode':'ACTIVE_JOB',
        'uses_2026_outcomes':'false', 'execution_scope':'ROADMAP_JOB',
        'target_repo':'WCDAI-0319/002_TW_Stock','execution_checkout':str(ROOT),
        'intent_schema':ep.INTENT_SCHEMA}
    intent=dict(goal='Repair existing routing',priorities=['reuse'],hard_boundaries=['no science'],
                acceptance=['conformance PASS'],reserved_decisions=['FREEZE'],dynamic_branches={},
                authority_envelope=dict(paths=['tools/**','tests/**','RESULTS/**'],actions=['GOVERNANCE_SEMANTICS']))
    inventory=dict(reads=[],mutations=sorted({p for r in rows for p in r['mutates']}),
                   validations=[],artifacts=[],routing_facts=routing)
    return ep.compile_plan(ROOT,md,intent,inventory,units=rows,adviser=None)


class MultiAgentConformanceTests(unittest.TestCase):
    def test_serialized_transition_rejects_runtime_neutral_done_fact_or_subject(self):
        p=compile_rows([row('A')],{'A':facts()})
        ep.ExecutionLedger(p).record_unit('A',{'result':1},runtime_profile='LUNA_MEDIUM')
        before=json.loads(json.dumps(p))
        for change in (False,True):
            bad=copy.deepcopy(before)
            ledger=ep.ExecutionLedger(bad)
            if change:bad['routing_facts']['A']['new_agent_reason']='prior_missing'
            ledger._amend('Attempt neutral completed snapshot rewrite','ROUTING_FACTS',added=['A'])
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,'completed'):
                ep.validate_plan_transition(before,bad)

    def test_bound_replacements_use_actual_actor_for_waves_and_count(self):
        for same in (True,False):
            a=facts(handles=[],domain='domain-a',baton_pointer='RESULTS/a.json',activated_thread_id='host-a')
            b=facts(handles=[],domain='domain-b',baton_pointer='RESULTS/b.json',activated_thread_id='host-a' if same else 'host-b')
            p=compile_rows([row('A'),row('B')],{'A':a,'B':b})
            self.assertEqual([['A'],['B']] if same else [['A','B']],p['execution_waves'])
            stats=router.routing_manifest('CONFORMANCE-FIXTURE',[r['runtime'] for r in p['units']])['stats']
            self.assertEqual(1 if same else 2,stats['planned_new_actor_count'])

    def test_reused_handle_remains_selected_actor_despite_unused_activation_fact(self):
        p=compile_rows([row('A'),row('B')],{'A':facts(activated_thread_id='unused-a'),
                                             'B':facts(activated_thread_id='unused-b')})
        self.assertEqual([['A'],['B']],p['execution_waves'])

    def test_completed_routing_snapshot_does_not_join_pending_inventory(self):
        p=compile_rows([row('A'),row('B')],{'A':facts('old-child'),'B':facts('old-child')})
        ledger=ep.ExecutionLedger(p)
        ledger.record_unit('A',{'result':1},runtime_profile='LUNA_MEDIUM')
        before=copy.deepcopy(p)
        ledger.refresh_routing({'B':facts('new-child')},reason='Fresh pending host inventory')
        self.assertEqual(before['routing_facts']['A'],p['routing_facts']['A'])
        self.assertEqual(before['units_by_id']['A'],p['units_by_id']['A'])
        self.assertEqual(before['ledger']['units']['A'],p['ledger']['units']['A'])
        self.assertEqual('PASS',ep.validate_plan_transition(before,p)['status'])
        self.assertEqual('PASS',ep.verify_derived_plan(ROOT,p)['status'])

    def test_pending_peer_amendment_names_every_changed_subject(self):
        p=compile_rows([row('A'),row('B')],{'A':facts(handles=[]),'B':facts(handles=[])})
        before=copy.deepcopy(p)
        ep.ExecutionLedger(p).refresh_routing({'A':facts('new-child')},reason='Available same-domain child')
        self.assertEqual(['A','B'],p['amendments'][-1]['added'])
        self.assertEqual('new-child',p['units_by_id']['B']['runtime']['reuse_handle_or_baton_pointer'])
        self.assertEqual('PASS',ep.validate_plan_transition(before,p)['status'])
        self.assertEqual('PASS',ep.verify_derived_plan(ROOT,p)['status'])

    def test_dynamic_child_inherits_pending_inventory_before_replacement(self):
        p=compile_rows([row('A')],{'A':facts()})
        p['dynamic_branches']['META']={'task_type':'repository_cleanup','paths':['tools/**'], 'actions':[]}
        ep._seal(p);before=copy.deepcopy(p)
        ep.ExecutionLedger(p).instantiate('META',row('D'),reason='Authorized exact metadata delta',routing_facts=facts(handles=[]))
        self.assertTrue(p['units_by_id']['D']['runtime']['reused_agent_or_thread'])
        self.assertEqual('metadata-child',p['units_by_id']['D']['runtime']['reuse_handle_or_baton_pointer'])
        self.assertEqual('PASS',ep.validate_plan_transition(before,p)['status'])
        self.assertEqual('PASS',ep.verify_derived_plan(ROOT,p)['status'])

    def test_new_child_requires_host_returned_native_thread_binding(self):
        d=ep._route_unit(ROOT,binding(),row('M'),cache={},routing_facts=facts(handles=[]))
        with self.assertRaisesRegex(ValueError,'activation'):
            ep.verify_routed_activation(d,{'thread_id':'unrelated-child','activation_baton_pointer':d['reuse_handle_or_baton_pointer']},'root-native')
        d=ep._route_unit(ROOT,binding(),row('M'),cache={},routing_facts=facts(handles=[],activated_thread_id='host-returned-child'))
        ep.verify_routed_activation(d,{'thread_id':'host-returned-child'},'root-native')
        with self.assertRaisesRegex(ValueError,'activation'):
            ep.verify_routed_activation(d,{'thread_id':'unrelated-child','activation_baton_pointer':d['reuse_handle_or_baton_pointer']},'root-native')

    def test_audit_real_cli_imports_existing_planner(self):
        result=subprocess.run([sys.executable,'-B','tools/gov_ai_routing_audit.py','--repo',str(ROOT)],cwd=ROOT,capture_output=True,text=True,encoding='utf8')
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)

    def test_record_new_native_child_enforces_binding_parent_and_profile(self):
        with tempfile.TemporaryDirectory() as temp:
            journal=Path(temp)/'native.jsonl'
            def header(depth=1):
                journal.write_text(json.dumps({'payload':{'parent_thread_id':'root-native','source':{
                    'subagent':{'thread_spawn':{'parent_thread_id':'root-native','depth':depth,'agent_path':'/root/fixture'}}}}})+'\n',encoding='utf8')
            def record(thread='host-child', *, bound=True, depth=1, profile='LUNA_MEDIUM'):
                header(depth)
                f=facts(handles=[])
                if bound:f['activated_thread_id']='host-child'
                p=compile_rows([row('M')],{'M':f})
                model,effort=ep.runtime_levels.routing_settings(ROOT)['details'][profile]
                native=dict(thread_id=thread,journal=str(journal),model=model,reasoning=effort)
                with patch.object(ep.runtime_levels,'native_runtime',return_value=native):
                    ep.ExecutionLedger(p,root=ROOT).record_unit('M',{'result':1},runtime_profile='LUNA_MEDIUM',native_thread_id=thread)
                return p['ledger']['units']['M']['native_runtime']
            native=record()
            self.assertEqual('host-child',native['thread_id'])
            self.assertNotIn('activation_baton_pointer',native)
            for changes,message in (({'thread':'other-child'},'activation'),({'bound':False},'activation'),
                                    ({'depth':2},'parent'),({'profile':'SOL_XHIGH'},'profile')):
                with self.subTest(changes=changes),self.assertRaisesRegex(ValueError,message):record(**changes)

    def test_planner_selects_existing_child_before_requested_replacement(self):
        plan=compile_rows([row('M')],{'M':facts()})
        routed=plan['units_by_id']['M']['runtime']
        self.assertTrue(routed['reused_agent_or_thread'])
        self.assertEqual('metadata-child',routed['reuse_handle_or_baton_pointer'])
        self.assertFalse(routed['continuing_owner'])
        self.assertEqual('LUNA_MEDIUM',routed['effective_profile'])
        self.assertEqual([['M']],plan['execution_waves'])
        self.assertEqual('PASS',ep.verify_derived_plan(ROOT,plan)['status'])

    def test_missing_untrustworthy_foreign_or_incompatible_child_needs_exact_baton(self):
        for changes in ({'available':False},{'trustworthy':False},{'lineage':'foreign'},
                        {'domain':'foreign'},{'profile':'SOL_XHIGH'}):
            f=facts(baton_pointer=None)
            f['handles'][0].update(changes)
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError,'baton'):
                ep._route_unit(ROOT,binding(),row('M'),cache={},routing_facts=f)
        for reason in ('stage','fold','Candidate','substep'):
            with self.subTest(reason=reason),self.assertRaisesRegex(ValueError,'permitted'):
                ep._route_unit(ROOT,binding(),row('M'),cache={},
                    routing_facts=facts(handles=[],new_agent_reason=reason))

    def test_canonical_mutation_cannot_be_assigned_to_child(self):
        writer=row('W',writes=['tools/fixture.py'])
        writer.pop('runtime_kind');writer['actions']=['GOVERNANCE_SEMANTICS']
        with self.assertRaisesRegex(ValueError,'canonical writer'):
            ep._route_unit(ROOT,binding(),writer,cache={},routing_facts=facts())

    def test_ready_waves_parallelize_reads_but_serialize_actor_dependencies_and_state(self):
        rows=[row('A',reads=['CENTRAL/SPEC.md']),row('B',reads=['CENTRAL/SPEC.md']),row('C',deps=['A'])]
        p=compile_rows(rows,{'A':facts('child-a'),'B':facts('child-b',domain='independent-review'),
                             'C':facts('child-a')})
        self.assertEqual([['A','B'],['C']],p['execution_waves'])
        p=compile_rows([row('A'),row('B')],{'A':facts(),'B':facts()})
        self.assertEqual([['A'],['B']],p['execution_waves'])
        p=compile_rows([row('A'),row('B')],{'A':facts('a',shared_state=['cache']),
                         'B':facts('b',domain='review',shared_state=['cache'])})
        self.assertEqual([['A'],['B']],p['execution_waves'])

    def test_manifest_rejects_same_actor_and_transitive_declared_parallel(self):
        def decision(name, handle, deps=(), peers=()):
            u=router.WorkUnit(name,'T','bounded metadata','mechanical',lineage='T',domain=name,
                              dependencies=tuple(deps),parallel_with=tuple(peers))
            return router.route_work_unit(u,handles=[router.ReuseHandle(handle,'T',name)],planner_deterministic_floor=True)
        for ds in ([decision('A','same',peers=['B']),decision('B','same')],
                   [decision('A','a',peers=['C']),decision('B','b',['A']),decision('C','c',['B'])]):
            with self.assertRaises(CheckpointError):router.routing_manifest('T',ds)

    def test_read_write_and_wildcard_conflicts_stay_sequential(self):
        a=router.route_work_unit(router.WorkUnit('A','T','write','implementation',scope_paths=('tools/**',)),continuing_owner_handle='a',planner_deterministic_floor=True)
        b=router.route_work_unit(router.WorkUnit('B','T','read','mechanical',read_paths=('tools/x.py',)),continuing_owner_handle='b',planner_deterministic_floor=True)
        self.assertEqual([['A'],['B']],router.routing_manifest('T',[a,b])['execution_waves'])

    def test_stage_fold_candidate_growth_reuses_one_actor(self):
        ds=[ep._route_unit(ROOT,binding(),row('Stage'+str(n)),cache={},routing_facts=facts()) for n in range(192)]
        manifest=router.routing_manifest('CONFORMANCE-FIXTURE',ds)
        self.assertEqual(0,manifest['stats']['new_agent_count'])
        self.assertEqual(1,manifest['stats']['distinct_reused_handles'])
        self.assertEqual(192,len(manifest['execution_waves']))

    def test_pending_routing_amendment_preserves_done_scope_and_retry(self):
        p=compile_rows([row('A'),row('B')],{})
        ledger=ep.ExecutionLedger(p)
        ledger.record_unit('A',{'result':1},runtime_profile='LUNA_MEDIUM')
        saved=copy.deepcopy(p['units_by_id']['A']);receipt=copy.deepcopy(p['ledger']['units']['A'])
        p['ledger']['retry_binding']={'store':'same-original-counter'}
        before=copy.deepcopy(p)
        ledger.refresh_routing({'B':facts()},reason='Host verified existing pending child')
        self.assertEqual(saved,p['units_by_id']['A'])
        self.assertEqual(receipt,p['ledger']['units']['A'])
        self.assertEqual({'store':'same-original-counter'},p['ledger']['retry_binding'])
        self.assertEqual('PASS',ep.validate_plan_transition(before,p)['status'])
        with self.assertRaisesRegex(ValueError,'completed'):
            ledger.refresh_routing({'A':facts()},reason='cannot rewrite done')
        bad=copy.deepcopy(p);bad['units_by_id']['B']['reads'].append('CENTRAL/SPEC.md')
        bad['units']=[bad['units_by_id'][r['unit_id']] for r in bad['units']];ep._seal(bad)
        with self.assertRaises(ValueError):ep.validate_plan_transition(before,bad)

    def test_actual_activation_must_equal_selected_child(self):
        d=ep._route_unit(ROOT,binding(),row('M'),cache={},routing_facts=facts())
        with self.assertRaisesRegex(ValueError,'selected'):
            ep.verify_routed_activation(d,{'thread_id':'other-child'},'root-native')
        ep.verify_routed_activation(d,{'thread_id':'metadata-child'},'root-native')

    def test_cross_layer_audit_detects_the_hardcoded_parent_baseline(self):
        self.assertEqual('PASS',audit.orchestration_conformance(ROOT)['status'])
        real=ep._route_unit
        def old(root,binding,row,*,cache,routing_facts=None):
            return real(root,binding,row,cache=cache)
        with patch.object(ep,'_route_unit',side_effect=old),self.assertRaisesRegex(ValueError,'reuse'):
            audit.orchestration_conformance(ROOT)


if __name__=='__main__':unittest.main()
