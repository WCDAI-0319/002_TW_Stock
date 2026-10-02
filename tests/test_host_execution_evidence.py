import copy
import json
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from tools.job_authority import load_effective_authority
from tools.job_controller import resolve_supervisor_action
from tools.host_execution_evidence import capture_observation, verify_execution, plan_delivery

def fixed_job45_authority():
    """An intentional Job4.5 resolver fixture, independent of live Job reopen."""
    authority = copy.deepcopy(load_effective_authority(Path(__file__).resolve().parents[1]))
    authority.update(job='JOB4_5', job_active=True,
                     job_rules=authority['roadmap']['jobs']['JOB4_5'])
    authority['pointer'].update(mainline_job='JOB4_5', active_job='JOB4_5', job_status='ACTIVE')
    authority['authorization'].update(mainline_job='JOB4_5', job4_5_authorized=True)
    return authority


AUTHORITY=fixed_job45_authority()
UUID='01a0f154-2339-7241-9c66-3f0c503c2df4'


@contextmanager
def host_fixture(supplied_state=None):
    """Local disposable rollout bytes; native host reader is synthetic."""
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory); path=root/'rollout.jsonl'
        state=supplied_state if supplied_state is not None else {'task_id':'TASK','status':'RUNNING','executor_status':'INTERRUPTED',
            'mainline_job':'JOB4_5','base_commit':'b'*40,'expected_base_commit':'b'*40,'input_hash':'a'*40,'expected_input_hash':'a'*40}
        state.update(expected_task_id=state['task_id'],executor_thread_id=UUID,expected_turn_id='turn-1',execution_checkout=str(root),
                     runtime_model='gpt-6.1-sol',runtime_reasoning_effort='xhigh',approval_policy='never',sandbox_type='danger-full-access',queue_message_id='receipt-1')
        runtime={'model':'gpt-6.1-sol','effort':'xhigh','cwd':str(root),'approval_policy':'never','sandbox_policy':{'type':'danger-full-access'},'turn_id':'turn-1'}
        def write_runtime():
            rows=[{'type':'session_meta','payload':{'id':UUID}}, {'type':'event_msg','payload':{'type':'task_started','turn_id':'turn-1'}},
                  {'type':'turn_context','payload':runtime},{'type':'response_item','payload':{'type':'function_call','name':'exec'}}]
            path.write_text(''.join(json.dumps(row)+'\n' for row in rows))
        write_runtime()
        native={'thread':{'id':UUID},'turns':[{'id':'turn-1','status':'inProgress','items':[
            {'type':'userMessage','id':'receipt-1','content':[{'text':'Continue '+state['task_id']}]},
            {'type':'commandExecution','status':'completed','exitCode':0,'cwd':str(root)}]}]}
        control={'task_id':state['task_id'],'base_commit':state['expected_base_commit'],'input_hash':state['expected_input_hash'],
                 'thread_id':UUID,'status':'RUNNING','recorded_input':state['expected_input_hash']}
        observation=capture_observation(state,lambda _:copy.deepcopy(native),path,read_control=lambda:copy.deepcopy(control))
        yield state,observation,native,control,runtime,write_runtime


class HostGuardTests(unittest.TestCase):
    def test_fixture_keeps_foreign_job_identity_rejected(self):
        with host_fixture() as (state, *_):
            state['mainline_job'] = 'JOB4'
            self.assertEqual('REJECT_CONFLICT', resolve_supervisor_action(state, AUTHORITY, {})['action'])
    def test_boolean_recovery_never_proves_resume(self):
        with host_fixture() as (state,*_):
            self.assertEqual('WAIT_EXTERNAL_OR_CI',resolve_supervisor_action(state,AUTHORITY,{'recovery_verified':True})['action'])

    def test_missing_mismatched_task_and_conflicting_turn_reject(self):
        with host_fixture() as (state,*_):
            state.update(status='READY',task_id=None)
            self.assertEqual('REJECT_CONFLICT',resolve_supervisor_action(state,AUTHORITY,{})['action'])
            state.update(task_id='TASK',expected_task_id='OTHER')
            self.assertEqual('REJECT_CONFLICT',resolve_supervisor_action(state,AUTHORITY,{})['action'])
            state['expected_task_id']='TASK'
            self.assertEqual('REJECT_CONFLICT',resolve_supervisor_action(state,AUTHORITY,{'active_conflicting_turn':True})['action'])
            for task in [' ',' TASK','TASK\n','TASK OTHER']:
                state.update(task_id=task,expected_task_id=task)
                self.assertEqual('REJECT_CONFLICT',resolve_supervisor_action(state,AUTHORITY,{})['action'])

    def test_consumption_runtime_turn_control_and_tool_all_required(self):
        with host_fixture() as (state,observation,native,control,runtime,write_runtime):
            self.assertEqual('PASS',verify_execution(state,observation)['decision'])
            self.assertEqual('RESUME_INTERRUPTED',resolve_supervisor_action(state,AUTHORITY,{'host_execution':observation})['action'])
            original=copy.deepcopy(native)
            for field,value in [('id','OLD'),('status','completed')]:
                native['turns'][0][field]=value
                self.assertEqual('HOLD',verify_execution(state,observation)['decision']); native.clear(); native.update(copy.deepcopy(original))
            native['thread']['id']='OTHER'; self.assertEqual('HOLD',verify_execution(state,observation)['decision'])
            native.clear(); native.update(copy.deepcopy(original))
            native['turns'][0]['items'][0]['id']='UNCONSUMED'; self.assertEqual('HOLD',verify_execution(state,observation)['decision'])
            native.clear(); native.update(copy.deepcopy(original))
            for text in ['OTHER','TASK_EXTRA','PREFIX-TASK']:
                native['turns'][0]['items'][0]['content'][0]['text']=text
                self.assertEqual('HOLD',verify_execution(state,observation)['decision'])
                native.clear(); native.update(copy.deepcopy(original))
            native['turns'][0]['items'][1]['exitCode']=1; self.assertEqual('HOLD',verify_execution(state,observation)['decision'])
            native.clear(); native.update(copy.deepcopy(original))
            for field,value in [('task_id','OTHER'),('base_commit','c'*40),('input_hash','c'*40),('status','READY')]:
                saved=control[field]; control[field]=value
                self.assertEqual('HOLD',verify_execution(state,observation)['decision']); control[field]=saved
            for field,value in [('model','gpt-6-astra'),('effort','high'),('turn_id','STALE'),('approval_policy','on-request')]:
                saved=runtime[field]; runtime[field]=value; write_runtime()
                self.assertEqual('HOLD',verify_execution(state,observation)['decision']); runtime[field]=saved; write_runtime()
            self.assertEqual('HOLD',verify_execution(state,{'source':'SUPPORTED_HOST_READ','control_fresh':True,'host_fresh':True})['decision'])

    def test_actual_supported_api_does_not_invent_idle_or_release(self):
        with host_fixture() as (state,observation,native,*_):
            self.assertEqual('REJECT_CONFLICT',plan_delivery(state,observation)['action'])
            native['turns'][0]['status']='completed'
            result=plan_delivery(state,observation)
            self.assertEqual('HOLD',result['action']); self.assertEqual(UUID,result['thread_id'])
            self.assertIn('gpt-6.1-sol',result['arguments']); self.assertFalse(result['launch_new_writer'])
            for writer in ['IDLE_SESSION_HELD','RELEASED']:
                self.assertEqual('HOLD',plan_delivery(state,{'source':'SUPPORTED_HOST_READ','writer_state':writer,'host_fresh':True})['action'])
