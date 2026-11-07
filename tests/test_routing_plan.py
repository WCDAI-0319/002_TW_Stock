"""Unique work classes and dependency-aware native planning; no live calls."""
import copy,inspect,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import dispatch as d

class RoutingPlanTests(unittest.TestCase):
    def route(self,kind='code',work_class='L2',**kwargs):
        self.assertIn('work_class',inspect.signature(d.route_task).parameters,'explicit class API missing')
        return d.route_task(kind,work_class=work_class,main_work_class='L3',main_reason='parent owns authorization integration',**kwargs)
    def spec(self,**extra):
        value=dict(task_id='routing-task',subtask_id='reference-inventory',role='read_only_reviewer',objective='Locate references',read_scopes=['AGENTS.md','README.md','AGENTS.md'],write_scopes=[],dependencies=[],completed_dependencies=[],parallel_independent=False,current_main_profile='SOL_HIGH',current_main_configuration=dict(profile='SOL_HIGH',model='gpt-6.1-sol',reasoning='high'),deliverable='exact matching lines',completion_criteria=['Return matching lines only'],decomposition_reason='different requested class',reuse='checked existing agent',expected_tokens='UNKNOWN',expected_wall_seconds=120)
        value.update(extra);return value
    def test_each_class_has_exactly_one_runtime_and_kind_only_selects_skills(self):
        expected={'L1':('LUNA_MEDIUM','gpt-6-luna','medium',True),'L2':('TERRA_MEDIUM','gpt-6.1-terra','medium',True),'L3':('SOL_HIGH','gpt-6.1-sol','high',True),'L4':('SOL_XHIGH','gpt-6.1-sol','xhigh',True),'L5':('SOL_MAX','gpt-6.1-sol','max',True),'L6':('ASTRA_XHIGH','gpt-6-astra','xhigh',False)}
        for cls,want in expected.items():
            with self.subTest(cls=cls):
                route=self.route(work_class=cls,reason='specific located complexity or design tradeoff')
                self.assertEqual((route['profile'],route['requested_model'],route['requested_reasoning'],route['automatic']),want)
                self.assertEqual(route['eligible_profiles'],[want[0]])
        for kind in ['code','research','validate']:
            self.assertEqual(self.route(kind,'L2')['profile'],'TERRA_MEDIUM')
    def test_missing_unknown_and_conflicting_class_do_not_default_or_override(self):
        self.assertIn('work_class',inspect.signature(d.route_task).parameters)
        for kwargs in [{},{'work_class':'unknown'},{'work_class':['L2','L3']},{'work_class':'L2','profile':'SOL_HIGH'},{'work_class':'L3','profile':'ASTRA_XHIGH'},{'work_class':'L3','deep':True,'reason':'unsupported escalation'}]:
            with self.assertRaises(ValueError):d.route_task('code',**kwargs)
        for cls in ['L4','L5']:
            with self.assertRaises(ValueError):self.route(work_class=cls)
    def test_priority_independent_of_difficulty_and_doc_semantics_not_extension(self):
        for priority in ['必修','順手修']:
            route=self.route(work_class='L1',reason='literal typo replacement only',fix_priority=priority,fix_reason='same approved scope',governance_impact='format')
            self.assertEqual(route['profile'],'LUNA_MEDIUM')
        with self.assertRaises(ValueError):self.route(work_class='L1',fix_priority='必修',fix_reason='auth rule in AGENTS.md',governance_impact='boundary')
        with self.assertRaises(ValueError):self.route(work_class='L3',governance_impact='boundary')
        boundary=self.route(work_class='L3',reason='auth rule changed in markdown',fix_priority='必修',fix_reason='user requested permission boundary',governance_impact='boundary')
        self.assertEqual(boundary['profile'],'SOL_HIGH')
    def test_main_recommendation_and_subtask_target_are_independent(self):
        route=self.route(work_class='L1')
        self.assertEqual(route['recommended_main_profile'],'SOL_HIGH')
        self.assertEqual(route['profile'],'LUNA_MEDIUM')
        self.assertIsNone(route['observed_runtime'])
        self.assertFalse(route['native_work_started'])
    def test_sol_max_automatic_only_for_l5_and_xhigh_stays_sealed(self):
        self.assertTrue(self.route(work_class='L5',reason='unresolved design choices')['execution_allowed'])
        route=self.route(work_class='L6',reason='cross-layer problem still unresolved',request_jev=True)
        self.assertTrue(route['requires_user_decision']);self.assertFalse(route['execution_allowed'])
        with self.assertRaises(ValueError):d.prepare_subtask(self.spec(),route)
    def test_unique_route_never_constructs_jev_even_for_material_change(self):
        with patch('dispatch.JevAdapter') as factory:
            for cls in ['L1','L2','L3','L4','L5']:
                route=self.route(work_class=cls,reason='explicit mapped work',request_jev=True,material_change=True)
                self.assertEqual(route['jev']['reason'],'UNIQUE_ROUTE')
            factory.assert_not_called()
    def test_either_parallel_or_different_profile_requires_dispatch(self):
        different=d.prepare_subtask(self.spec(),self.route(work_class='L1'))
        parallel=d.prepare_subtask(self.spec(parallel_independent=True),self.route(work_class='L3'))
        neither=d.prepare_subtask(self.spec(),self.route(work_class='L3'))
        self.assertTrue(different['dispatch_required']);self.assertEqual(different['schedule'],'sequential')
        self.assertTrue(parallel['dispatch_required']);self.assertEqual(parallel['schedule'],'parallel')
        self.assertFalse(neither['dispatch_required'])
    def test_dependencies_and_scope_conflict_do_not_create_false_parallelism(self):
        packet=d.prepare_subtask(self.spec(parallel_independent=True,dependencies=['patch'],completed_dependencies=[]),self.route(work_class='L1'))
        self.assertTrue(packet['dispatch_required']);self.assertFalse(packet['ready_to_dispatch']);self.assertEqual(packet['schedule'],'after_dependencies')
        inline_wait=d.prepare_subtask(self.spec(dependencies=['patch'],completed_dependencies=[]),self.route(work_class='L3'))
        self.assertFalse(inline_wait['dispatch_required']);self.assertFalse(inline_wait['ready_to_dispatch']);self.assertEqual(inline_wait['schedule'],'after_dependencies')
        conflict=self.spec(role='writer',write_scopes=['tools/dispatch/new.py'],active_write_scopes=['tools/dispatch'],parallel_independent=True)
        packet=d.prepare_subtask(conflict,self.route(work_class='L2'))
        self.assertTrue(packet['dispatch_required']);self.assertFalse(packet['ready_to_dispatch']);self.assertEqual(packet['schedule'],'blocked_scope_conflict')
    def test_reuse_profile_mismatch_is_explicit_and_read_batch_is_deduplicated(self):
        agent=dict(agent_id='/root/old',status='completed',saved=True,context_fit=True,requested_profile='SOL_HIGH',requested_configuration=dict(profile='SOL_HIGH',model='gpt-6.1-sol',reasoning='high'),can_reconfigure=False)
        packet=d.prepare_subtask(self.spec(existing_agent=agent),self.route(work_class='L1'))
        self.assertEqual(packet['reuse_decision'],'new_agent_required')
        self.assertEqual(packet['read_scopes'],['AGENTS.md','README.md'])
        same=d.prepare_subtask(self.spec(existing_agent=agent,parallel_independent=True),self.route(work_class='L3'))
        self.assertEqual(same['reuse_decision'],'reuse_requested_configuration')
        self.assertEqual(same['observed_model'],'UNKNOWN')
    def test_prepare_requires_parent_recommendation_and_records_it(self):
        import tempfile
        route=self.route(work_class='L2')
        with tempfile.TemporaryDirectory() as temp:
            result=d.prepare_task('future-task','new task','report','/root', ['tools/new.py'],route,root=Path(temp))
            self.assertIn('recommended_main_profile: SOL_HIGH',result.read_text(encoding='utf-8'))
    def test_prechange_accepted_mapping_preserves_all_three_replaced_runtime_choices(self):
        current,policy=d._policies();old=copy.deepcopy(current)
        prior={'L1':('LUNA_HIGH','gpt-6-luna','high'),'L2':('SOL_MEDIUM','gpt-6.1-sol','medium'),'L5':('ASTRA_MEDIUM','gpt-6-astra','medium')}
        for cls,(profile,model,effort) in prior.items():
            old['work_classes'][cls]['profile']=profile
            old['profiles'][profile]=dict(model=model,reasoning=effort,automatic=True)
        plan=self.make_plan(levels=['L1','L2','L3','L5','L6'],accepted_snapshot=old);before=copy.deepcopy(plan)
        for cls,(profile,model,effort) in prior.items():
            route=self.route(work_class=cls,reason='resume exact accepted historical scope',runtime_plan=plan,task_id='mapping-job',accepted_mapping_digest=plan['mapping_digest'])
            self.assertEqual((route['profile'],route['requested_model'],route['requested_reasoning']),(profile,model,effort))
            self.assertTrue(route['execution_allowed'])
        self.assertEqual(plan,before)
        with self.assertRaisesRegex(ValueError,'PROFILE_CLASS_CONFLICT'):
            self.route(work_class='L3',profile='SOL_MAX')

    def test_replaced_current_profiles_are_manual_legacy_only(self):
        for profile in ['LUNA_HIGH','SOL_MEDIUM','ASTRA_MEDIUM']:
            self.assertFalse(self.route(profile=profile)['execution_allowed'])

    def make_plan(self,task='mapping-job',levels=None,**kwargs):
        self.assertTrue(callable(getattr(d,'resolve_runtime_plan',None)),'versioned batch resolution missing')
        return d.resolve_runtime_plan(task,levels or ['L1','L3'],**kwargs)
    def test_one_mapping_change_updates_main_child_without_rewriting_accepted_snapshot(self):
        old=self.make_plan();before=copy.deepcopy(old);runtimes,policy=d._policies();changed=copy.deepcopy(runtimes)
        profile=changed['work_classes']['L3']['profile'];changed['profiles'][profile]['model']='gpt-6-luna'
        with patch('dispatch._policies',return_value=(changed,policy)):
            new=self.make_plan(previous=old)
            route=self.route(work_class='L3',runtime_plan=new,task_id='mapping-job')
            self.assertEqual(route['requested_model'],'gpt-6-luna');self.assertEqual(route['recommended_main_model'],'gpt-6-luna')
            self.assertNotEqual(new['mapping_digest'],old['mapping_digest']);self.assertFalse(new['resolution_reused'])
            with self.assertRaisesRegex(ValueError,'STALE_RUNTIME_PLAN'):self.route(work_class='L3',runtime_plan=old,task_id='mapping-job')
            resumed=self.route(work_class='L3',runtime_plan=old,task_id='mapping-job',accepted_mapping_digest=old['mapping_digest'])
            self.assertEqual(resumed['requested_model'],'gpt-6.1-sol')
        self.assertEqual(old,before)
    def test_same_task_and_fingerprint_reuse_but_not_another_task_or_changed_payload(self):
        plan=self.make_plan();same=self.make_plan(previous=plan)
        self.assertTrue(same['resolution_reused']);self.assertEqual(same['plan_digest'],plan['plan_digest'])
        other=self.make_plan(task='another-job',previous=plan);self.assertFalse(other['resolution_reused'])
        with self.assertRaises(ValueError):self.route(work_class='L3',runtime_plan=plan,task_id='another-job')
        old_route=self.route(work_class='L3',runtime_plan=plan,task_id='mapping-job',accepted_mapping_digest=plan['mapping_digest'])
        with self.assertRaisesRegex(ValueError,'RUNTIME_TASK_IDENTITY_MISMATCH'):
            d.prepare_subtask(self.spec(task_id='another-job'),old_route)
        corrupt=copy.deepcopy(plan);corrupt['resolved_classes']['L3']['model']='different'
        with self.assertRaises(ValueError):self.route(work_class='L3',runtime_plan=corrupt,task_id='mapping-job')
    def test_l6_stays_sealed_when_its_mapped_runtime_becomes_automatic(self):
        self.make_plan();runtimes,policy=d._policies();changed=copy.deepcopy(runtimes)
        changed['work_classes']['L6']['profile']='TERRA_MEDIUM'
        with patch('dispatch._policies',return_value=(changed,policy)):
            plan=self.make_plan(levels=['L3','L6'])
            route=self.route(work_class='L6',reason='specific unresolved cross-layer scope',runtime_plan=plan,task_id='mapping-job',profile='TERRA_MEDIUM',request_jev=True)
            self.assertTrue(route['requires_user_decision']);self.assertFalse(route['execution_allowed'])
            self.assertFalse(route['automatic']);self.assertFalse(plan['resolved_classes']['L6']['automatic'])
        manual=self.route(work_class='L3',profile='ASTRA_HIGH');self.assertFalse(manual['execution_allowed'])
    def test_same_class_and_profile_cannot_reuse_agent_with_old_resolved_configuration(self):
        old=self.make_plan();runtimes,policy=d._policies();changed=copy.deepcopy(runtimes)
        changed['profiles']['SOL_HIGH']['model']='gpt-6-luna'
        agent=dict(agent_id='/root/old',status='completed',saved=True,context_fit=True,requested_profile='SOL_HIGH',requested_configuration=dict(profile='SOL_HIGH',model='gpt-6.1-sol',reasoning='high'),mapping_digest=old['mapping_digest'],can_reconfigure=False)
        with patch('dispatch._policies',return_value=(changed,policy)):
            plan=self.make_plan(previous=old);route=self.route(work_class='L3',runtime_plan=plan,task_id='mapping-job')
            packet=d.prepare_subtask(self.spec(task_id='mapping-job',existing_agent=agent),route)
            self.assertTrue(packet['dispatch_required']);self.assertEqual(packet['reuse_decision'],'new_agent_required')
            self.assertEqual(packet['observed_model'],'UNKNOWN')


class NativeCallTests(unittest.TestCase):
    route = RoutingPlanTests.route
    spec = RoutingPlanTests.spec
    def schema(self,tool='collaboration.spawn_agent'):
        fields = (dict(task_name={'type':'string'}, message={'type':'string'}, fork_turns={'type':'string','enum':['none']}, model={'type':'string','enum':['gpt-6-luna','gpt-6.1-terra','gpt-6.1-sol','gpt-6-astra']}, reasoning_effort={'type':'string','enum':['medium','high','xhigh','max']}) if tool.endswith('spawn_agent') else dict(target={'type':'string'}, message={'type':'string'}))
        return dict(native_tool=tool,evidence_ref='SYNTHETIC_TEST_SCHEMA',parameters=dict(type='object',properties=fields,required=list(fields),additionalProperties=False))
    def packet(self,**spec):
        return d.prepare_subtask(self.spec(**spec),self.route(work_class='L1'))
    def test_native_spawn_translates_pinned_model_and_effort_without_changing_packet(self):
        p=self.packet();before=copy.deepcopy(p)
        call=d.prepare_native_call(p,self.schema())
        self.assertEqual(call['arguments']['model'],p['route']['requested_model'])
        self.assertEqual(call['arguments']['reasoning_effort'],p['route']['requested_reasoning'])
        self.assertEqual(call['arguments']['fork_turns'],'none');self.assertEqual(p,before)
        self.assertIn(p['packet_sha256'],call['arguments']['message'])
        self.assertFalse(call['native_work_started'])
    def test_current_terra_and_sol_max_native_arguments_are_pinned_or_blocked(self):
        for cls,model,effort in [('L2','gpt-6.1-terra','medium'),('L5','gpt-6.1-sol','max')]:
            route=self.route(work_class=cls,reason='specific approved bounded scope')
            packet=d.prepare_subtask(self.spec(),route)
            call=d.prepare_native_call(packet,self.schema())
            self.assertEqual((call['arguments']['model'],call['arguments']['reasoning_effort']),(model,effort))
            unavailable=self.schema();unavailable['parameters']['properties']['model']['enum']=['unsupported']
            with self.assertRaisesRegex(ValueError,'BLOCKED_NATIVE'):
                d.prepare_native_call(packet,unavailable)

    def test_missing_capability_or_blocked_dependency_never_silently_drops_configuration(self):
        for field in ['model','reasoning_effort']:
            schema=self.schema();schema['parameters']['properties'].pop(field)
            with self.assertRaisesRegex(ValueError,'BLOCKED_NATIVE'):d.prepare_native_call(self.packet(),schema)
        schema=self.schema();schema['parameters']['properties']['model']['enum']=['other']
        with self.assertRaisesRegex(ValueError,'BLOCKED_NATIVE'):d.prepare_native_call(self.packet(),schema)
        with self.assertRaisesRegex(ValueError,'NOT_READY'):d.prepare_native_call(self.packet(dependencies=['missing']),self.schema())
        with self.assertRaisesRegex(ValueError,'SCHEMA'):d.prepare_native_call(self.packet(),{})
    def test_same_configuration_followup_has_exact_target_and_cannot_reconfigure_implicitly(self):
        agent=dict(agent_id='/root/existing',status='completed',saved=True,context_fit=True,requested_configuration=dict(profile='LUNA_MEDIUM',model='gpt-6-luna',reasoning='medium'))
        p=self.packet(existing_agent=agent);call=d.prepare_native_call(p,self.schema('collaboration.followup_task'))
        self.assertEqual(call['arguments']['target'],'/root/existing')
        self.assertEqual(set(call['arguments']),{'target','message'})
        agent['requested_configuration']['reasoning']='high';agent['can_reconfigure']=True
        with self.assertRaisesRegex(ValueError,'BLOCKED_NATIVE'):d.prepare_native_call(self.packet(existing_agent=agent),self.schema('collaboration.followup_task'))
    def test_bound_receipt_checks_exact_call_tool_target_and_observed_configuration(self):
        p=self.packet();call=d.prepare_native_call(p,self.schema())
        receipt=dict(task_id=p['task_id'],subtask_id=p['subtask_id'],packet_sha256=p['packet_sha256'],native_call_sha256=call['native_call_sha256'],native_tool=call['native_tool'],agent_id='/root/native-child',status='accepted',report='',native_response={'task_name':'/root/native-child'})
        result=d.integrate_subtask(p,receipt,native_call=call)
        self.assertFalse(result['completed']);self.assertEqual(result['observed_model'],'UNKNOWN');self.assertTrue(result['native_admitted'])
        for change in [dict(native_call_sha256='wrong'),dict(agent_id='/root/foreign'),dict(native_tool='collaboration.followup_task')]:
            with self.assertRaisesRegex(ValueError,'NATIVE_'):d.integrate_subtask(p,dict(receipt,**change),native_call=call)
        mismatch=dict(receipt,runtime_observation=dict(source='host_tool_result',evidence_ref='SYNTHETIC',model='wrong',effort='high'))
        with self.assertRaisesRegex(ValueError,'CONFIGURATION'):d.integrate_subtask(p,mismatch,native_call=call)
        corrupt=copy.deepcopy(call);corrupt['arguments']['model']='wrong'
        with self.assertRaisesRegex(ValueError,'NATIVE_CALL_CHANGED'):d.integrate_subtask(p,receipt,native_call=corrupt)

    def test_rehashed_foreign_call_cannot_change_the_packets_planned_tool_target_or_prompt(self):
        p=self.packet();call=d.prepare_native_call(p,self.schema())
        receipt=dict(task_id=p['task_id'],subtask_id=p['subtask_id'],packet_sha256=p['packet_sha256'],native_tool=call['native_tool'],agent_id='/root/native-child',status='accepted',report='',native_response={'task_name':'/root/native-child'})
        for field,value in [('task_name','foreign_scope'),('message','unrelated work'),('fork_turns','all')]:
            altered=copy.deepcopy(call);altered['arguments'][field]=value
            altered['native_call_sha256']=d._digest({k:v for k,v in altered.items() if k!='native_call_sha256'})
            with self.assertRaisesRegex(ValueError,'NATIVE_CALL_INTENT'):
                d.integrate_subtask(p,dict(receipt,native_call_sha256=altered['native_call_sha256']),native_call=altered)
