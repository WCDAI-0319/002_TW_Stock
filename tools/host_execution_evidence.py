"""Supported observation seam. No transport execution, privileges or writer theft.

The caller obtains fresh native host reads and fresh canonical control. Synthetic
fixtures exercise validation, never establish actual installed-host capability.
"""
import hashlib
import json
import os
import subprocess
import re
from pathlib import Path


def _prompt_matches(task_id, text):
    return bool(re.search(r'(?<![A-Za-z0-9_.-])'+re.escape(task_id)+r'(?![A-Za-z0-9_.-])',text))


def runtime_from_rollout(path, thread_id, turn_id):
    """Read only metadata, prompt identity and tool presence from an exact rollout."""
    latest=None; session=None; active_turn=None; prompt=False; tools=False
    with Path(path).open(encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line); payload=row.get('payload',{})
            if row.get('type')=='session_meta': session=payload.get('id')
            if row.get('type')=='event_msg' and payload.get('type')=='task_started':
                active_turn=payload.get('turn_id'); prompt=False; tools=False
            if row.get('type')=='turn_context': latest=payload
            if active_turn==turn_id and row.get('type')=='response_item':
                if payload.get('role')=='user': prompt=True
                if payload.get('type') in {'function_call','custom_tool_call'}: tools=True
    if session!=thread_id or not latest or latest.get('turn_id')!=turn_id: raise ValueError('ROLLOUT_THREAD_OR_TURN_MISMATCH')
    runtime={key:latest.get(key) for key in ['model','effort','cwd','approval_policy']}
    runtime['sandbox_type']=latest.get('sandbox_policy',{}).get('type')
    return {'runtime':runtime,'metadata_sha256':hashlib.sha256(json.dumps(runtime,sort_keys=True).encode()).hexdigest(),
            'turn_id':turn_id,'thread_id':thread_id,'prompt_present':prompt,'tool_present':tools}


def _verify_snapshot(state, observation):
    """Validation of a trusted adapter's fresh reads, not authority from JSON labels."""
    def hold(reason): return {'decision':'HOLD','reason':reason,'execution_claim_allowed':False,'permission_granted':False}
    if not isinstance(observation,dict) or observation.get('source')!='SUPPORTED_HOST_READ': return hold('SECURE_HOST_OBSERVATION_UNAVAILABLE')
    for field,expected in [('task_id',state.get('task_id')),('thread_id',state.get('executor_thread_id')),
                           ('turn_id',state.get('expected_turn_id')),('base_commit',state.get('expected_base_commit')),
                           ('input_hash',state.get('expected_input_hash'))]:
        if not expected or observation.get(field)!=expected: return hold('EXACT_'+field.upper()+'_MISMATCH')
    if observation.get('control_fresh') is not True or observation.get('host_fresh') is not True: return hold('STALE_CONTROL_OR_HOST_READ')
    runtime=observation.get('runtime',{})
    for field,expected in [('model',state.get('runtime_model')),('effort',state.get('runtime_reasoning_effort')),
                           ('approval_policy',state.get('approval_policy')),('sandbox_type',state.get('sandbox_type'))]:
        if not expected or runtime.get(field)!=expected: return hold('RUNTIME_'+field.upper()+'_MISMATCH')
    if os.path.normcase(os.path.abspath(runtime.get('cwd','')))!=os.path.normcase(os.path.abspath(state.get('execution_checkout',''))): return hold('RUNTIME_CHECKOUT_MISMATCH')
    native=observation.get('native_thread',{})
    if native.get('thread',{}).get('id')!=state.get('executor_thread_id'): return hold('NATIVE_ORIGINAL_THREAD_MISSING')
    turns=native.get('turns',[])
    if not turns or turns[0].get('id')!=state.get('expected_turn_id') or turns[0].get('status')!='inProgress': return hold('NATIVE_CURRENT_TURN_NOT_ACTIVE')
    items=turns[0].get('items',[])
    prompts=[item for item in items if item.get('type')=='userMessage']
    matching=[item for item in prompts if any(_prompt_matches(state['task_id'],part.get('text','')) for part in item.get('content',[]))]
    if not matching or observation.get('prompt_persisted') is not True: return hold('EXACT_TASK_PROMPT_NOT_PERSISTED')
    tool=[item for item in items if item.get('type')=='commandExecution' and item.get('status')=='completed' and item.get('exitCode')==0
          and os.path.normcase(os.path.abspath(item.get('cwd','')))==os.path.normcase(os.path.abspath(state['execution_checkout']))]
    if not tool or observation.get('tool_activity') is not True: return hold('LOCAL_TOOL_EXECUTION_NOT_OBSERVED')
    delivery=observation.get('delivery',{})
    if delivery.get('route')=='SAME_THREAD_QUEUE':
        message=delivery.get('message_id')
        if not message or delivery.get('consumed') is not True or delivery.get('persisted_message_id')!=message or message not in [item.get('id') for item in matching]:
            return hold('QUEUE_CONSUMPTION_NOT_PROVEN')
    elif delivery.get('route')!='DIRECT_CURRENT_TURN': return hold('UNSUPPORTED_DELIVERY_ROUTE')
    if observation.get('writer_state')!='ACTIVE_CURRENT_TURN': return hold('CURRENT_WRITER_NOT_ACTIVE')
    return {'decision':'PASS','execution_claim_allowed':True,'permission_granted':False,'thread_id':state['executor_thread_id'],'turn_id':state['expected_turn_id']}


_SEAL=object()


class _HostObservation:
    def __init__(self, seal, state, read_thread, rollout_path, read_control):
        if seal is not _SEAL: raise ValueError('HOST_OBSERVATION_NOT_CAPTURED')
        self._seal=seal; self._identity=json.dumps(state,sort_keys=True)
        self._read_thread=read_thread; self._rollout_path=rollout_path; self._read_control=read_control


def fresh_control(repo):
    """Native Git failures and moved control fail closed; no canonical write."""
    def git(*args):
        result=subprocess.run(['git','-C',str(repo),*args],capture_output=True,text=True)
        if result.returncode: raise ValueError('FRESH_CONTROL_GIT_FAILED')
        return result.stdout.strip()
    git('fetch','origin','gpt-dispatch')
    rows=git('show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md').splitlines(); metadata={}
    for row in rows:
        if row.startswith('#'): break
        if ': ' in row:
            key,value=row.split(': ',1)
            if key in metadata: raise ValueError('AMBIGUOUS_CONTROL_METADATA')
            metadata[key]=value
    return {'task_id':metadata.get('task_id'),'input_hash':git('rev-parse','origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md'),
            'base_commit':metadata.get('running_main_base'),'thread_id':metadata.get('executor_thread_id'),
            'status':metadata.get('status'),'recorded_input':metadata.get('running_input_blob')}


def capture_observation(state, read_thread, rollout_path, *, read_control=None):
    """Bind trusted existing host read capability; JSON/file claims are not accepted.

    The native callback must perform the supported host's fresh read_thread call.
    Tests inject disposable host fixtures and do not claim installed capability.
    Unsupported native writer observation never enables idle/released activation.
    """
    if not callable(read_thread): raise ValueError('SUPPORTED_HOST_READER_UNAVAILABLE')
    return _HostObservation(_SEAL,state,read_thread,rollout_path,
                            read_control or (lambda: fresh_control(state['execution_checkout'])))


def _read_observation(state, observation):
    if not isinstance(observation,_HostObservation) or observation._seal is not _SEAL:
        raise ValueError('SECURE_HOST_OBSERVATION_UNAVAILABLE')
    if observation._identity!=json.dumps(state,sort_keys=True): raise ValueError('CAPTURED_IDENTITY_CHANGED')
    if not state.get('expected_task_id') or state['task_id']!=state['expected_task_id']: raise ValueError('EXPECTED_TASK_IDENTITY_MISSING_OR_MISMATCHED')
    control=observation._read_control()
    for field,expected in [('task_id',state.get('task_id')),('base_commit',state.get('expected_base_commit')),
                           ('input_hash',state.get('expected_input_hash')),('thread_id',state.get('executor_thread_id'))]:
        if not expected or control.get(field)!=expected: raise ValueError('FRESH_CONTROL_IDENTITY_MISMATCH')
    if control.get('status')!='RUNNING' or control.get('recorded_input')!=state.get('expected_input_hash'):
        raise ValueError('DURABLE_RUNNING_MISSING')
    native=observation._read_thread(state['executor_thread_id'])
    runtime=runtime_from_rollout(observation._rollout_path,state['executor_thread_id'],state['expected_turn_id'])
    turns=native.get('turns',[]); items=turns[0].get('items',[]) if turns else []
    prompts=[item for item in items if item.get('type')=='userMessage' and any(_prompt_matches(state['task_id'],part.get('text','')) for part in item.get('content',[]))]
    receipt=state.get('queue_message_id')
    delivery={'route':'DIRECT_CURRENT_TURN'} if not receipt else {'route':'SAME_THREAD_QUEUE','message_id':receipt,
            'persisted_message_id':receipt if receipt in [item.get('id') for item in prompts] else None,
            'consumed':receipt in [item.get('id') for item in prompts]}
    # Current supported API has no secure idle-held/released writer field.
    active=bool(turns and turns[0].get('status')=='inProgress')
    return {'source':'SUPPORTED_HOST_READ','task_id':state['task_id'],'thread_id':state['executor_thread_id'],
            'turn_id':turns[0].get('id') if turns else None,'base_commit':control['base_commit'],'input_hash':control['input_hash'],
            'control_fresh':True,'host_fresh':True,'runtime':runtime['runtime'],'native_thread':native,
            'prompt_persisted':bool(prompts),'tool_activity':runtime['tool_present'],'delivery':delivery,
            'writer_state':'ACTIVE_CURRENT_TURN' if active else 'UNOBSERVABLE'}


def verify_execution(state, observation):
    try: return _verify_snapshot(state,_read_observation(state,observation))
    except (ValueError,OSError,KeyError,TypeError,json.JSONDecodeError) as exc:
        return {'decision':'HOLD','reason':str(exc),'execution_claim_allowed':False,'permission_granted':False}


def plan_delivery(state, observation):
    base={'launch_new_writer':False,'permission_granted':False,'execution_claim_allowed':False}
    try: snapshot=_read_observation(state,observation)
    except (ValueError,OSError,KeyError,TypeError,json.JSONDecodeError) as exc: return {**base,'action':'HOLD','reason':str(exc)}
    if snapshot['writer_state']=='ACTIVE_CURRENT_TURN': return {**base,'action':'REJECT_CONFLICT','reason':'EXISTING_ACTIVE_WRITER'}
    return {**base,'action':'HOLD','reason':'IDLE_OR_RELEASED_WRITER_UNOBSERVABLE','thread_id':state['executor_thread_id'],
            'advisory_route':'DOCUMENTED_ORIGINAL_THREAD_QUEUE_ONLY',
            'arguments':['codex','--ask-for-approval',state['approval_policy'],'queue','--thread',state['executor_thread_id'],
                         '--model',state['runtime_model'],'-c','model_reasoning_effort="'+state['runtime_reasoning_effort']+'"',
                         '--sandbox',state['sandbox_type']]}
