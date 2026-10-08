"""Closed-plan retry accounting in the existing RUNNING control state.

Pure transitions do not grant command, writer, research or reset authority.
Production reservations use the checked, exact-ref activity publisher.
"""
from __future__ import annotations
import base64,copy,hashlib,json,re,subprocess,sys,unicodedata,uuid
from pathlib import Path
if __package__ in (None,''):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
try:
    from tools.runtime_levels import routing_settings,native_runtime
    from tools.execution_readiness import assess_identity
except ModuleNotFoundError:
    from runtime_levels import routing_settings,native_runtime
    from execution_readiness import assess_identity


class RetryError(ValueError): pass


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def normalize(label):
    return ''.join(c for c in unicodedata.normalize('NFKC',str(label)).casefold() if c.isalnum())


def _names(rows,label):
    matches=[name for name,row in rows.items() if normalize(label) in {normalize(name),*(normalize(a) for a in row.get('aliases',[]))}]
    if len(matches)!=1:raise RetryError('unknown/ambiguous identity; cosmetic label cannot create a tuple')
    return matches[0]


def _scope_identity(paths):
    """Windows checkout scope is a relative path set, independent of spelling."""
    if not isinstance(paths,list) or not paths:raise RetryError('scope path set required')
    normalized=set()
    for path in paths:
        if not isinstance(path,str) or not path or '\x00' in path:
            raise RetryError('invalid scope path')
        path=path.replace('\\','/').casefold()
        if path.startswith('/') or ':' in path:raise RetryError('scope must be repo relative')
        parts=[]
        for part in path.split('/'):
            if part in ('','.'):continue
            if part=='..':
                if not parts:raise RetryError('scope escapes repository')
                parts.pop()
            else:parts.append(part)
        normalized.add('/'.join(parts) or '.')
    return tuple(sorted(normalized))


def initialize(binding,plan,retry_limit=None):
    if set(binding)!={'task_id','input_blob','base','ingress_blob'} or not binding['task_id']:
        raise RetryError('exact task/input/base/ingress binding required')
    if any(not re.fullmatch('[0-9a-f]{40}',binding[k]) for k in ('input_blob','base','ingress_blob')):
        raise RetryError('invalid immutable identity')
    if not isinstance(plan,dict) or not plan:raise RetryError('closed work-unit plan required')
    for unit,row in plan.items():
        if not row.get('goal') or not row.get('scope_paths') or not row.get('roots') or not row.get('paths'):
            raise RetryError('work plan requires goal, scope, roots and paths')
        for collection in (row['roots'],row['paths']):
            aliases=[normalize(a) for name,item in collection.items() for a in [name,*item.get('aliases',[])]]
            if len(aliases)!=len(set(aliases)):raise RetryError('colliding aliases')
        mechanisms=[]
        for path,item in row['paths'].items():
            if not item.get('mechanism') or not item.get('assumption') or not item.get('disposition') or not item.get('unblock'):
                raise RetryError('path mechanism/assumption/disposition/unblock required')
            mechanisms.append((normalize(item['mechanism']),normalize(item['assumption'])))
            if item['disposition']=='AUTHORIZED_ACTIONABLE' and (not isinstance(item.get('argv'),list) or not item['argv'] or not all(isinstance(s,str) and s for s in item['argv'])):
                raise RetryError('authorized path must fix its command')
        if len(mechanisms)!=len(set(mechanisms)):raise RetryError('same mechanism/assumption cannot become a new path')
        predicates=[normalize(item.get('cause','')) for item in row['roots'].values()]
        if not all(predicates) or len(set(predicates))!=len(predicates):raise RetryError('causal predicates must be distinct')
    aliases=[normalize(a) for name,row in plan.items() for a in [name,*row.get('aliases',[])]]
    if len(aliases)!=len(set(aliases)):raise RetryError('work-unit aliases collide')
    work_keys=[(normalize(row['goal']),_scope_identity(row['scope_paths'])) for row in plan.values()]
    if len(work_keys)!=len(set(work_keys)):raise RetryError('same work/goal/scope cannot acquire another unit budget')
    ceiling=routing_settings()['contract']['retry_accounting']['automatic_retries'] if retry_limit is None else retry_limit
    if not isinstance(ceiling,int) or isinstance(ceiling,bool) or ceiling<0:raise RetryError('invalid automatic retry ceiling')
    return {'schema_version':1,'binding':dict(binding),'plan':copy.deepcopy(plan),'automatic_retries':ceiling,'events':[]}


def effective_plan(ledger):
    """Project registered definitions without rewriting the original plan."""
    result=copy.deepcopy(ledger['plan'])
    for event in ledger['events']:
        if event['kind']=='REGISTER_WORK_UNIT':
            name=event['unit']
            if name in result:raise RetryError('duplicate registered unit')
            result[name]=copy.deepcopy(event['definition'])
        elif event['kind']=='REGISTER_WORK_UNITS':
            for item in event['bindings']:
                name=item['unit']
                if event['mode']=='INITIALIZE':
                    if result.get(name)!=item['definition']:raise RetryError('initial batch definition drift')
                else:
                    if name in result:raise RetryError('duplicate batch registered unit')
                    result[name]=copy.deepcopy(item['definition'])
    return result


def register_work_units(ledger,publication,grant_publication,commands,repo):
    """One checked append binds both frozen replay commands, or binds neither."""
    from tools.execution_planner import checked_retry_registration
    if set(commands)!={'R5_HELD_COST','R5_HELD_REMOVAL'}:
        raise RetryError('exact two frozen replay commands required')
    existing=effective_plan(ledger) if ledger else {};items=[]
    for unit,argv in commands.items():
        if unit in existing:raise RetryError('duplicate batch registered unit')
        proof=checked_retry_registration(repo,ledger,unit,publication,grant_publication,argv)
        definition=proof['definition']
        for row in {**existing,**{i['unit']:i['definition'] for i in items}}.values():
            if (normalize(row['goal'])==normalize(definition['goal'])
                    or _scope_identity(row['scope_paths'])==_scope_identity(definition['scope_paths'])
                    or any(p.get('argv')==q.get('argv') for p in row['paths'].values()
                           for q in definition['paths'].values() if p.get('argv'))):
                raise RetryError('batch cannot launder an existing work budget')
        items.append({'unit':unit,'argv':list(argv),**copy.deepcopy(proof)})
    if any(i['binding']!=items[0]['binding'] for i in items) or (ledger and ledger['binding']!=items[0]['binding']):
        raise RetryError('batch journal binding mismatch')
    definitions={i['unit']:i['definition'] for i in items}
    if ledger:
        initialize(ledger['binding'],{**existing,**definitions},ledger['automatic_retries'])
        result=copy.deepcopy(ledger)
    else: result=initialize(items[0]['binding'],definitions,routing_settings(repo)['contract']['retry_accounting']['automatic_retries'])
    return _append(result,{'kind':'REGISTER_WORK_UNITS','mode':'APPEND' if ledger else 'INITIALIZE',
        'publication_commit':publication,'grant_publication_commit':grant_publication,'bindings':items})


def register_work_unit(ledger,unit,publication,grant_publication,argv,repo):
    """Append one checked compiled unit; this is never a new retry-plan owner."""
    from tools.execution_planner import checked_retry_registration
    proof=checked_retry_registration(repo,ledger,unit,publication,grant_publication,argv)
    definition=proof['definition'];existing=effective_plan(ledger)
    if unit in existing:raise RetryError('duplicate registered unit')
    candidate={**existing,unit:definition}
    initialize(ledger['binding'],candidate,ledger['automatic_retries'])
    # A renamed goal, output or command cannot launder an existing budget.
    commands={tuple(x.replace('\\','/').casefold() for x in p['argv'])
        for row in existing.values() for p in row['paths'].values() if p.get('argv')}
    for row in existing.values():
        if (normalize(row['goal'])==normalize(definition['goal']) or
                _scope_identity(row['scope_paths'])==_scope_identity(definition['scope_paths'])):
            raise RetryError('cosmetic work/goal/scope registration')
    if any(tuple(x.replace('\\','/').casefold() for x in p['argv']) in commands
           for p in definition['paths'].values() if p.get('argv')):
        raise RetryError('existing command cannot acquire another unit budget')
    return _append(ledger,{'kind':'REGISTER_WORK_UNIT','unit':unit,
        'publication_commit':publication,'grant_publication_commit':grant_publication,
        'argv':list(argv),**copy.deepcopy(proof)})


def identity(ledger,unit,root,path):
    rows=effective_plan(ledger);unit=_names(rows,unit);plan=rows[unit]
    return unit,_names(plan['roots'],root),_names(plan['paths'],path)


def inspect(ledger,unit,root,path):
    unit,root,path=identity(ledger,unit,root,path);generation='initial';attempts=[];pending=None
    for event in ledger['events']:
        if event['kind'] in {'REGISTER_WORK_UNIT','REGISTER_WORK_UNITS'}:continue
        if (event['unit'],event['root'])!=(unit,root):continue
        if event['kind']=='CAUSAL_INPUT_CHANGED':
            generation=digest(event);attempts=[];pending=None
        elif event['path']!=path:continue
        elif event['kind']=='USER_REOPEN':
            generation=digest(event);attempts=[];pending=None
        elif event['kind']=='RESERVE':
            pending=event;attempts.append({'reservation':event,'result':None})
        elif event['kind']=='RESULT':attempts[-1]['result']=event;pending=None
    state='INFLIGHT' if pending else ('SUCCEEDED' if attempts and attempts[-1]['result']['exit_code']==0 else
        'EXHAUSTED' if len(attempts)>=ledger['automatic_retries']+1 else 'AVAILABLE')
    return {'unit':unit,'root':root,'path':path,'generation':generation,'state':state,'attempts':attempts,
            'cause':effective_plan(ledger)[unit]['roots'][root]['cause']}


def _require_unit_idle(ledger,unit):
    for root_id in effective_plan(ledger)[unit]['roots']:
        for path_id in effective_plan(ledger)[unit]['paths']:
            if inspect(ledger,unit,root_id,path_id)['state']=='INFLIGHT':
                raise RetryError('INFLIGHT work-unit action must be resolved before replacement/retry/reset')


def _causal_fact(repo,input_path,fact):
    source=(Path(repo)/input_path).resolve()
    if not source.is_relative_to(Path(repo).resolve()) or not fact.get('selector'):
        raise RetryError('invalid causal source/selector')
    raw=source.read_bytes();value=json.loads(raw)
    for part in fact['selector']:value=value[part]
    return hashlib.sha256(raw).hexdigest(),value


def _append(ledger,event):
    result=copy.deepcopy(ledger);result['events'].append(event);return result


def reserve(ledger,unit,root,path):
    state=inspect(ledger,unit,root,path)
    _require_unit_idle(ledger,state['unit'])
    if state['state']!='AVAILABLE':raise RetryError(state['state']+'; no same-path attempt')
    plan=effective_plan(ledger)[state['unit']]['paths'][state['path']]
    if plan['disposition']!='AUTHORIZED_ACTIONABLE':raise RetryError('path is not already-authorized/actionable')
    event={'kind':'RESERVE','unit':state['unit'],'root':state['root'],'path':state['path'],
        'attempt':len(state['attempts']),'attempt_name':'INITIAL' if not state['attempts'] else 'RETRY_'+str(len(state['attempts'])),
        'reservation_id':uuid.uuid4().hex,'argv':plan['argv'],'generation':state['generation']}
    return _append(ledger,event),event


def record_result(ledger,receipt,exit_code,evidence):
    state=inspect(ledger,receipt['unit'],receipt['root'],receipt['path'])
    if state['state']!='INFLIGHT' or state['attempts'][-1]['reservation']!=receipt:
        raise RetryError('result is not bound to exact unresolved reservation')
    if isinstance(exit_code,bool) or not isinstance(exit_code,int) or not re.fullmatch('[0-9a-f]{64}',evidence.get('sha256','')) or not evidence.get('summary'):
        raise RetryError('exact action result/hash/summary required')
    return _append(ledger,{'kind':'RESULT','unit':receipt['unit'],'root':receipt['root'],'path':receipt['path'],
        'reservation_id':receipt['reservation_id'],'exit_code':exit_code,'evidence':dict(evidence)})


def causal_input_changed(ledger,unit,root,path,input_path,observed_hash,observed_value,reason):
    state=inspect(ledger,unit,root,path)
    _require_unit_idle(ledger,state['unit'])
    facts=effective_plan(ledger)[state['unit']]['roots'][state['root']].get('causal_inputs',{})
    if input_path not in facts or not reason:raise RetryError('new evidence must be a plan-declared causal input')
    prior=facts[input_path]
    for event in ledger['events']:
        if event['kind']=='CAUSAL_INPUT_CHANGED' and event['unit']==state['unit'] and event['root']==state['root'] and event['input_path']==input_path:
            prior={'sha256':event['observed_hash'],'causal_value':event['observed_value']}
    if observed_hash==prior['sha256'] or json.dumps(observed_value,sort_keys=True)==json.dumps(prior['causal_value'],sort_keys=True):
        raise RetryError('cosmetic/noncausal input change cannot reset a budget')
    if not re.fullmatch('[0-9a-f]{64}',observed_hash):raise RetryError('new causal evidence hash required')
    return _append(ledger,{'kind':'CAUSAL_INPUT_CHANGED','unit':state['unit'],'root':state['root'],'path':state['path'],
        'input_path':input_path,'observed_hash':observed_hash,'observed_value':observed_value,'reason':reason})


def user_reopen(ledger,unit,root,path,ingress_text,grant_blob,nonce):
    state=inspect(ledger,unit,root,path)
    _require_unit_idle(ledger,state['unit'])
    grant=f"retry_reopen: {state['unit']}|{state['root']}|{state['path']}|{nonce}"
    # Only the governed authorization prefix is a command record. Quoted
    # examples/body text and boolean declarations confer no reopen authority.
    prefix=[]
    for line in ingress_text.splitlines():
        if line.lstrip().startswith('#'):break
        prefix.append(line)
    metadata={}
    for line in prefix:
        if not line.strip():continue
        match=re.fullmatch(r'\s*([a-z_][a-z0-9_]*)\s*:\s*(.*?)\s*',line,re.IGNORECASE)
        if not match:raise RetryError('authorization prefix must contain literal metadata only')
        key=match[1].casefold()
        if key in metadata:raise RetryError('ambiguous duplicate user-reopen metadata key')
        metadata[key]=match[2]
    if (grant_blob!=ledger['binding']['ingress_blob'] or not nonce
            or metadata.get('retry_reopen')!=grant.split(': ',1)[1]
            or metadata.get('status')!='USER_AUTHORIZED_REOPEN'
            or metadata.get('task_id')!=ledger['binding']['task_id']):
        raise RetryError('exact authoritative task-ingress user reopen required')
    token=digest({'grant_blob':grant_blob,'grant':grant})
    if any(e.get('grant_token')==token for e in ledger['events']):raise RetryError('user reopen already consumed')
    return _append(ledger,{'kind':'USER_REOPEN','unit':state['unit'],'root':state['root'],'path':state['path'],
        'grant_blob':grant_blob,'nonce':nonce,'grant_token':token})


def after_exhaustion(ledger,unit,root,path):
    state=inspect(ledger,unit,root,path)
    if state['state']!='EXHAUSTED':raise RetryError('path not exhausted')
    paths=effective_plan(ledger)[state['unit']]['paths'];alternatives=[]
    for name,item in paths.items():
        if name==state['path']:continue
        other=inspect(ledger,state['unit'],state['root'],name)
        alternatives.append({'path':name,'disposition':item['disposition'],'budget_state':other['state'],
            'mechanism':item['mechanism'],'assumption':item['assumption'],'unblock':item['unblock']})
    selected=next((a['path'] for a in alternatives if a['disposition']=='AUTHORIZED_ACTIONABLE' and a['budget_state']=='AVAILABLE'),None)
    return {'action':'EXECUTE_ALTERNATIVE' if selected else 'EVIDENCE_BLOCKER','selected_path':selected,
        'normalized_root_cause':state['cause'],'exhausted_path':state['path'],'attempts':state['attempts'],
        'why_repeat_noncausal':'same closed-plan mechanism/assumption and unchanged causal input; ceiling reached',
        'alternatives':alternatives,'exact_unblock':[a['unblock'] for a in alternatives] or ['material plan-bound causal evidence or exact task/unit/path user reopen']}


def retry_disposition(ledger,request):
    """Pure route/continuation check; only production reserve grants an attempt."""
    if not ledger:raise RetryError('durable retry accounting missing; no reset on Continue')
    state=inspect(ledger,request['unit'],request['root'],request['path'])
    if state['state']=='EXHAUSTED':return after_exhaustion(ledger,request['unit'],request['root'],request['path'])
    if state['state']!='AVAILABLE':raise RetryError(state['state']+'; no replacement/retry')
    return {'action':'GUARDED_ATTEMPT_REQUIRED','unit':state['unit'],'root':state['root'],'path':state['path']}


def validate_transition(before,after,repo,ingress_text=''):
    """Reproduce one append; a proposed snapshot cannot erase/rename counters."""
    if after['automatic_retries']!=routing_settings(repo)['contract']['retry_accounting']['automatic_retries']:
        raise RetryError('retry ceiling differs from checked policy')
    if before is None:
        if after['events']:
            event=after['events'][0]
            if len(after['events'])!=1 or event['kind']!='REGISTER_WORK_UNITS':raise RetryError('invalid initial checked batch')
            expected=register_work_units(None,event['publication_commit'],event['grant_publication_commit'],
                {i['unit']:i['argv'] for i in event['bindings']},repo)
        else:expected=initialize(after['binding'],after['plan'],after['automatic_retries'])
        for unit in after['plan'].values():
            for root in unit['roots'].values():
                for path,fact in root.get('causal_inputs',{}).items():
                    actual_hash,value=_causal_fact(repo,path,fact)
                    if actual_hash!=fact.get('sha256') or json.dumps(value,sort_keys=True)!=json.dumps(fact.get('causal_value'),sort_keys=True):
                        raise RetryError('initial causal baseline not independently verified')
    else:
        if after['events'][:-1]!=before['events'] or len(after['events'])!=len(before['events'])+1:
            raise RetryError('one immutable journal append required')
        event=after['events'][-1]
        args=[event.get('unit'),event.get('root'),event.get('path')]
        if event['kind']=='REGISTER_WORK_UNITS':
            expected=register_work_units(before,event['publication_commit'],event['grant_publication_commit'],
                {i['unit']:i['argv'] for i in event['bindings']},repo)
        elif event['kind']=='REGISTER_WORK_UNIT':
            expected=register_work_unit(before,event['unit'],event['publication_commit'],
                event['grant_publication_commit'],event['argv'],repo)
        elif event['kind']=='RESERVE':
            expected,receipt=reserve(before,*args);expected['events'][-1]['reservation_id']=event['reservation_id']
            if not re.fullmatch('[0-9a-f]{32}',event['reservation_id']):raise RetryError('invalid reservation')
        elif event['kind']=='RESULT':
            prior=inspect(before,*args)['attempts'][-1]['reservation']
            expected=record_result(before,prior,event['exit_code'],event['evidence'])
        elif event['kind']=='CAUSAL_INPUT_CHANGED':
            fact=effective_plan(before)[args[0]]['roots'][args[1]]['causal_inputs'][event['input_path']]
            actual_hash,value=_causal_fact(repo,event['input_path'],fact)
            if actual_hash!=event['observed_hash'] or json.dumps(value,sort_keys=True)!=json.dumps(event['observed_value'],sort_keys=True):
                raise RetryError('new causal fact/bytes not independently verified')
            expected=causal_input_changed(before,*args,event['input_path'],event['observed_hash'],value,event['reason'])
        elif event['kind']=='USER_REOPEN':expected=user_reopen(before,*args,ingress_text,event['grant_blob'],event['nonce'])
        else:raise RetryError('unknown retry journal action')
    if expected!=after:raise RetryError('retry snapshot does not reproduce the checked transition')
    return True


def decode(payload):return json.loads(base64.b64decode(payload,validate=True)) if payload else None


def encode(ledger):return base64.b64encode(json.dumps(ledger,separators=(',',':'),ensure_ascii=False).encode()).decode()


class RemoteRetryStore:
    """Single owning executor; resume reads Git state, never a fresh local counter."""
    def __init__(self,repo,task_id,input_blob,thread_id,base):
        self.repo=Path(repo).resolve();self.task_id=task_id;self.input_blob=input_blob;self.thread_id=thread_id;self.base=base
    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.repo,text=True,encoding='utf8',stderr=subprocess.PIPE).strip()
    def read(self):
        self.git('fetch','origin','gpt-dispatch');self.head=self.git('rev-parse','origin/gpt-dispatch')
        def metadata(path):
            return dict(re.findall(r'^([a-z_][a-z0-9_]*):\s*(.*)$',self.git('show',self.head+':'+path),re.M))
        state=metadata('CENTRAL/CODEX_JOB_STATE.md');inbox=metadata('CENTRAL/CODEX_INPUT.md')
        if state.get('status')!='RUNNING' or state.get('executor_status')!='ACTIVE' or any(state.get(k)!=v for k,v in {'task_id':self.task_id,'running_input_blob':self.input_blob,'executor_thread_id':self.thread_id,'running_main_base':self.base}.items()):
            raise RetryError('fresh exact ACTIVE RUNNING ownership required')
        if self.git('rev-parse',self.head+':CENTRAL/CODEX_INPUT.md')!=self.input_blob or any(inbox.get(k)!=state.get(k) for k in ('task_id','execution_checkout','target_repo','executor_thread_id','dispatch_base_commit')):
            raise RetryError('fresh exact input/checkout/target mismatch')
        assess_identity(self.repo,inbox['execution_checkout'],inbox['target_repo'])
        native_runtime(self.thread_id,self.repo)  # Native current executor identity, never caller JSON.
        self.binding={'task_id':self.task_id,'input_blob':self.input_blob,'base':self.base,'ingress_blob':self.git('rev-parse',self.head+':'+inbox['ingress'])}
        self.ingress_text=self.git('show',self.binding['ingress_blob'])
        ledger=decode(state.get('retry_accounting_b64'))
        if ledger and ledger['binding']!=self.binding:raise RetryError('durable retry binding changed; never reset')
        return ledger
    def publish(self,before,after):
        current=self.read()
        if current!=before:raise RetryError('durable retry journal changed')
        validate_transition(before,after,self.repo,self.ingress_text)
        target=self.repo/'tools/.runtime/codex/retry_transition.json';target.write_text(json.dumps(after),encoding='utf8')
        cmd=['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(self.repo/'tools/set_executor_status.ps1'),
            '-Action','RETRY_ACCOUNTING','-TaskId',self.task_id,'-InputBlob',self.input_blob,'-RepoPath',str(self.repo),
            '-ExpectedDispatchHead',self.head,'-ExpectedThreadId',self.thread_id,'-ExpectedMainBase',self.base,'-RetryPayloadPath',str(target)]
        subprocess.run(cmd,cwd=self.repo,check=True,capture_output=True,text=True,encoding='utf8',errors='replace')
        if self.read()!=after:raise RetryError('retry publication unconfirmed; no execution')
        return after

    def register_batch(self,publication,grant_publication,commands,checkpoint,*,lineage_publication=None):
        """Consume the existing two-command capability and journal in one Git CAS."""
        from tools import execution_planner as ep, skill_router, remote_governance_verification as ci
        import tempfile
        before=self.read();parent=self.head
        state=skill_router._parse_metadata(self.git('show',parent+':CENTRAL/CODEX_JOB_STATE.md'))
        plan=json.loads(self.git('cat-file','blob',state['execution_plan_blob']))
        grant,blob,grant_state,original=ep._retry_append_authority(self.repo,plan['binding'],grant_publication)
        if before!=decode(grant_state.get('retry_accounting_b64')):
            raise RetryError('batch original journal changed; no retry budget reset')
        if (state.get('retry_journal_append_grant_consumed')!='false'
                or state['execution_plan_blob']!=grant['preserve_execution_plan']['blob']
                or state.get('retry_journal_append_grant')!=grant_state['retry_journal_append_grant']):
            raise RetryError('batch requires the original unconsumed capability and plan')
        self.git('fetch','origin','main')
        parents=re.findall(r'^parent ([0-9a-f]{40})$',self.git('cat-file','-p',checkpoint),re.M)
        lineage=None;source_parent=grant['observed_main_head']
        if lineage_publication:
            if len(parents)!=1:raise RetryError('batch repair checkpoint is not a direct child')
            source_parent=parents[0]
            lineage=ep._retry_batch_lineage(self.repo,original,grant,blob,lineage_publication,source_parent,checkpoint)
            ep._retry_lineage_ancestor(self.repo,parent,lineage_publication,grant['original_lock_commit'])
            if self.git('rev-parse',parent+':'+lineage['grant_path'])!=lineage['original_authorization_blob']:
                raise RetryError('batch lineage already consumed or changed')
            predecessor=json.loads(self.git('show',lineage_publication+':'+lineage['grant_path']))['predecessor_lineage_grant']
            if (state.get('command_binding_lineage_grant')!=predecessor['path']
                    or state.get('command_binding_lineage_grant_blob')!=predecessor['blob']
                    or state.get('command_binding_lineage_grant_consumed')!='false'
                    or self.git('rev-parse',parent+':'+predecessor['path'])!=predecessor['blob']):
                raise RetryError('batch superseded V1 lineage changed or consumed')
            pointer_ci=ci.classify_runs(ci.fetch_runs(ci.remote_repo(''),'governance.yml',source_parent),source_parent,'main')
            if pointer_ci['status']!='PASS':raise RetryError('batch pointer exact-main CI is not successful: '+pointer_ci['reason'])
            lineage['exact_pointer_ci']={'status':'PASS','sha':source_parent,'run_id':pointer_ci['run_id']}
        if (self.git('rev-parse','origin/main')!=checkpoint or parents!=[source_parent]
                or set(self.git('diff','--name-only',source_parent,checkpoint).splitlines())!=ep.RETRY_APPEND_PATHS):
            raise RetryError('batch requires exact four-file main checkpoint')
        for path in ep.RETRY_APPEND_PATHS:
            if self.git('hash-object','--path='+path,path)!=self.git('rev-parse',checkpoint+':'+path):
                raise RetryError('batch repair source differs from checkpoint')
        verdict=ci.classify_runs(ci.fetch_runs(ci.remote_repo(''),'governance.yml',checkpoint),checkpoint,'main')
        if verdict['status']!='PASS':raise RetryError('batch exact-main CI is not successful: '+verdict['reason'])
        after=register_work_units(before,publication,grant_publication,commands,self.repo)
        validate_transition(before,after,self.repo,self.ingress_text)
        record={'count':1,'original_authorization_blob':blob,'main_checkpoint':checkpoint,
            'changed_main_paths':sorted(ep.RETRY_APPEND_PATHS),'expected_dispatch_head':parent,
            'retry_journal_before_sha256':digest(before),'retry_journal_registered_sha256':digest(after),
            'registered_units':list(commands),'command_bindings':[{'unit_id':u,'argv':a} for u,a in commands.items()],
            'execution_plan_blob':state['execution_plan_blob'],'execution_plan_sha256':plan['plan_sha256'],
            'exact_main_ci':{'status':'PASS','sha':checkpoint,'run_id':verdict['run_id']}}
        if lineage:record['checkpoint_lineage']=lineage
        work=Path(tempfile.mkdtemp(prefix='tw-stock-retry-batch-'))
        self.git('worktree','add','--detach',str(work),parent)
        def work_git(*args):
            return subprocess.check_output(['git','-C',str(work),*args],text=True,encoding='utf8',stderr=subprocess.PIPE).strip()
        try:
            path=state['retry_journal_append_grant'];receipt={**copy.deepcopy(grant),'consumption':record}
            (work/path).write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
            work_git('add','--',path);receipt_blob=work_git('rev-parse',':'+path)
            updates={'retry_accounting_b64':encode(after),'retry_journal_append_grant_blob':receipt_blob,
                     'retry_journal_append_grant_consumed':'true','retry_journal_append_grant_publication_commit':grant_publication}
            changed_paths={path,'CENTRAL/CODEX_JOB_STATE.md'}
            if lineage:
                lineage_path=lineage['grant_path'];lineage_grant=json.loads((work/lineage_path).read_text(encoding='utf8'))
                lineage_grant['consumption']={'count':1,**lineage,'main_checkpoint':checkpoint,
                    'expected_dispatch_head':parent,'exact_main_ci':record['exact_main_ci']}
                (work/lineage_path).write_text(json.dumps(lineage_grant,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
                work_git('add','--',lineage_path);lineage_blob=work_git('rev-parse',':'+lineage_path)
                updates.update(command_binding_lineage_v2_grant=lineage_path,command_binding_lineage_v2_grant_blob=lineage_blob,
                    command_binding_lineage_v2_grant_consumed='true',command_binding_lineage_v2_grant_publication_commit=lineage_publication,
                    command_binding_lineage_v2_authorization_id=lineage['authorization_id'])
                changed_paths.add(lineage_path)
            lines=(work/'CENTRAL/CODEX_JOB_STATE.md').read_text(encoding='utf8').splitlines()
            lines=[line for line in lines if line.split(':',1)[0] not in updates]
            (work/'CENTRAL/CODEX_JOB_STATE.md').write_text('\n'.join(lines+[k+': '+v for k,v in updates.items()])+'\n',encoding='utf8')
            work_git('add','--','CENTRAL/CODEX_JOB_STATE.md');work_git('commit','-m','consume exact two-command retry capability')
            head=work_git('rev-parse','HEAD')
            if (work_git('rev-parse',head+'^')!=parent
                    or set(work_git('diff','--name-only',parent,head).splitlines())!=changed_paths):
                raise RetryError('batch publication scope or parent changed')
            if self.read()!=before or self.head!=parent or self.git('rev-parse','origin/main')!=checkpoint:
                raise RetryError('batch remote ownership/journal moved before publication')
            publisher=self.repo/'tools/.runtime/codex/retry_batch_push.ps1'
            publisher.write_text('param([string]$RepoRoot,[string]$Work,[string]$NewHead,[string]$OldHead)\n'
                '. (Join-Path $RepoRoot "tools/exact_git_push.ps1")\n'
                'Invoke-ExactGitPush $Work $NewHead $OldHead "refs/heads/gpt-dispatch"\n',encoding='utf8')
            subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(publisher),'-RepoRoot',str(self.repo),
                '-Work',str(work),'-NewHead',head,'-OldHead',parent],cwd=self.repo,check=True,
                capture_output=True,text=True,encoding='utf8',errors='replace')
            if self.read()!=after or self.head!=head:raise RetryError('batch durable publication unconfirmed')
            proof={'dispatch_lock_commit':grant['original_lock_commit'],
                'retry_journal_append_grant_publication_commit':grant_publication,
                'retry_journal_append_original_authorization_blob':blob,
                'retry_journal_append_authorization_id':grant['authorization_id'],
                'retry_journal_append_grant_blob':receipt_blob,'retry_journal_append_consumption_commit':head}
            ep._retry_append_repair(self.repo,plan,proof)
            return {'journal':after,'proof':proof,'worktree':str(work),'exact_main_ci':record['exact_main_ci']}
        except Exception as exc:
            raise RetryError('batch publication failed; preserve owned recovery worktree '+str(work)+': '+str(exc)) from exc


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--before',type=Path,required=True);parser.add_argument('--after',type=Path,required=True);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--ingress',type=Path,required=True);args=parser.parse_args()
    try:
        old=json.loads(args.before.read_text(encoding='utf8'));new=json.loads(args.after.read_text(encoding='utf8'))
        validate_transition(old,new,args.repo,args.ingress.read_text(encoding='utf8'));print(json.dumps({'status':'PASS','sha256':digest(new)}))
    except (OSError,ValueError,KeyError,IndexError) as exc:print(json.dumps({'status':'FAIL','reason':str(exc)}));raise SystemExit(2)
