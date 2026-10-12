"""PROPOSAL ONLY. No supported authority until exact Coordinator delegation."""
import argparse,base64,hashlib,json,re,subprocess,sys
from pathlib import Path
EXPECTED_CHECKOUT=Path('C:/Users/User/Desktop/OPEN_AI/TW_Stock')
if __name__=='__main__':
    _parser=argparse.ArgumentParser(description='PROPOSAL ONLY: exact Coordinator delegation required')
    _parser.add_argument('--repo',required=True,type=Path);_parser.add_argument('--request',required=True,type=Path)
    _cli_args=_parser.parse_args()
    if _cli_args.repo.resolve()!=EXPECTED_CHECKOUT.resolve():
        print(json.dumps({'status':'FAIL','reason':'recovery bootstrap foreign literal checkout','source_installed':False,'grant_consumed':False}))
        raise SystemExit(1)
sys.path.insert(0,str(EXPECTED_CHECKOUT))
from tools.execution_planner import (PlanError,PRE_PLAN_ABORT_SOURCES,_abort_object,_abort_parents,_abort_chain,_abort_user_decision,_abort_proposed_sources,_planner_bootstrap_repair_scope,_planner_bootstrap_source_delta,_abort_native_caller,_git)
from tools import execution_planner as installed_planner,skill_router,runtime_levels
if __name__=='__main__' and Path(installed_planner.__file__).resolve()!=EXPECTED_CHECKOUT/'tools/execution_planner.py':
    print(json.dumps({'status':'FAIL','reason':'recovery bootstrap imported foreign helper source','source_installed':False,'grant_consumed':False}))
    raise SystemExit(1)

def _abort_control_history(root, binding, grant, seed, head):
    """Enumerated factual transports, never wildcard permission or approval."""
    entries=grant.get('control_history',[])
    if not isinstance(entries,list) or len(entries)>8:
        raise PlanError('pre-plan abort history bounded inventory invalid')
    chain=set(_abort_chain(root,head,binding['dispatch_lock_commit']))
    permits={};retire={};seen_paths=set();task=binding['task_id']
    state_path='CENTRAL/CODEX_JOB_STATE.md'
    seed_path='DATA/Download/'+task+'/planner-transition-bootstrap-repair-authorization.json'
    seed_pub=seed['planner_transition_bootstrap_repair_grant_publication_commit']
    original=_abort_object(root,seed_pub,seed_path,json_value=True)
    for entry in entries:
        if not isinstance(entry,dict):raise PlanError('pre-plan abort history malformed entry')
        commit=entry.get('commit');parent=entry.get('parent');kind=entry.get('kind')
        if commit not in chain or commit in permits or _abort_parents(root,commit)!=[parent]:
            raise PlanError('pre-plan abort history foreign/duplicate transaction or parent')
        if (_git(root,'rev-parse',commit+':CENTRAL/CODEX_INPUT.md')!=binding['input_blob']
                or _git(root,'rev-parse',commit+':'+state_path)!=_git(root,'rev-parse',parent+':'+state_path)):
            raise PlanError('pre-plan abort history transport changed input/control')
        changed=set(_git(root,'diff','--name-only',parent,commit).splitlines())
        if kind=='SUPERSEDED_UNUSED_SEED_GRANT':
            if (set(entry)!={'kind','commit','parent','path','git_blob','sha256'}
                    or entry.get('path')!=seed_path or changed!={seed_path}
                    or _git(root,'ls-tree','--name-only',parent,'--',seed_path)
                    or _git(root,'diff','--name-only',commit,seed_pub,'--',seed_path)!=seed_path
                    or commit not in _abort_chain(root,seed_pub,binding['dispatch_lock_commit'])):
                raise PlanError('pre-plan abort history unused seed supersession invalid')
            raw=_abort_object(root,commit,seed_path);old=json.loads(raw)
            if (not isinstance(old,dict) or old.get('consumption')!={'count':0}
                    or type(old['consumption'].get('count')) is not int
                    or {k:v for k,v in old.items() if k not in {'consumption','expected_dispatch_head'}}
                        !={k:v for k,v in original.items() if k!='expected_dispatch_head'}
                    or _git(root,'rev-parse',commit+':'+seed_path)!=entry.get('git_blob')
                    or hashlib.sha256(raw).hexdigest()!=entry.get('sha256')):
                raise PlanError('pre-plan abort history superseded seed bytes/count differ')
            prefix='planner_transition_bootstrap_repair'
            for c in reversed(_abort_chain(root,seed_pub,commit)):
                state=skill_router._parse_metadata(_abort_object(root,c,state_path).decode('utf8'))
                if state.get(prefix+'_grant_blob')==entry['git_blob'] or state.get(prefix+'_original_authorization_blob')==entry['git_blob']:
                    raise PlanError('pre-plan abort history invalid seed was activated/consumed')
            permits[commit]={seed_path}
            continue
        # A failed own packet remains FAILED. This separate factual history kind
        # permits exact retirement only, never approval or source acceptance.
        eol=kind=='NON_AUTHORITY_GIT_EOL_NORMALIZED_PACKET'
        fields={'kind','commit','parent','proposal_path','transport_bindings'}
        if eol:fields.add('normalized_paths')
        if kind not in {'NON_AUTHORITY_PACKET','NON_AUTHORITY_GIT_EOL_NORMALIZED_PACKET'} or set(entry)!=fields:
            raise PlanError('pre-plan abort history unsupported evidence kind')
        path=entry.get('proposal_path','');pins=entry.get('transport_bindings')
        prefix='TEMPORARY/'+task+'/'
        parts=path.removeprefix(prefix).split('/')
        if (not path.startswith(prefix) or len(parts)!=2 or parts[1]!='proposal.json'
                or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,95}',parts[0])
                or not isinstance(pins,dict) or not pins or len(pins)>64
                or changed!=set(pins) or path not in pins):
            raise PlanError('pre-plan abort history exact packet path/inventory invalid')
        packet=_abort_object(root,commit,path,json_value=True);files=packet.get('files',{})
        folder=path.removesuffix('proposal.json')
        if (packet.get('kind')!='EXECUTOR_PATCH_PROPOSAL_NOT_AUTHORITY'
                or ('authority_granted' in packet and packet['authority_granted'] is not False)
                or packet.get('authorization_granted') is not False
                or any(packet.get(k)!=v for k,v in {
                    'task_id':task,'input_blob':binding['input_blob'],'base_commit':binding['dispatch_base_commit'],
                    'original_lock_commit':binding['dispatch_lock_commit'],'executor_thread_id':binding['executor_thread_id'],
                    'execution_checkout':binding['execution_checkout']}.items())
                or not isinstance(files,dict) or set(pins)!={folder+n for n in files}|{path}
                or any(not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',n) or '..' in n for n in files)):
            raise PlanError('pre-plan abort history packet contains authority/foreign identity')
        normalized=entry.get('normalized_paths',[])
        if eol and (not isinstance(normalized,list) or not 1<=len(normalized)<=8
                or any(not isinstance(p,str) for p in normalized)
                or normalized!=sorted(set(normalized)) or path in normalized
                or not set(normalized)<=set(pins)-{path}
                or any(not p.endswith('.json') for p in normalized)):
            raise PlanError('pre-plan abort history exact own EOL inventory invalid')
        for p,pin in pins.items():
            if (p in seen_paths or not isinstance(pin,dict) or set(pin)!={'git_blob','sha256'}
                    or _git(root,'ls-tree','--name-only',parent,'--',p)
                    or _git(root,'ls-tree',commit,'--',p).split()[0]!='100644'):
                raise PlanError('pre-plan abort history duplicate/replaced/nonregular evidence')
            raw=_abort_object(root,commit,p)
            if (_git(root,'rev-parse',commit+':'+p)!=pin.get('git_blob')
                    or hashlib.sha256(raw).hexdigest()!=pin.get('sha256')
                    or _git(root,'rev-parse',head+':'+p)!=pin['git_blob']):
                raise PlanError('pre-plan abort history evidence blob/hash drift')
            if p!=path:
                declared=files[p.removeprefix(folder)]
                if p in normalized:
                    # Real Git bytes stay exact. The preserved original declared
                    # raw digest must be the uniform CRLF encoding of this JSON.
                    # Mixed EOL, arbitrary whitespace and source bytes reject.
                    try:json.loads(raw.decode('utf8'))
                    except (ValueError,UnicodeError) as error:
                        raise PlanError('pre-plan abort history EOL attachment is not JSON') from error
                    if (b'\r' in raw or b'\n' not in raw or declared==pin['sha256']
                            or hashlib.sha256(raw.replace(b'\n',b'\r\n')).hexdigest()!=declared):
                        raise PlanError('pre-plan abort history original EOL hash proof differs')
                elif declared!=pin['sha256']:
                    raise PlanError('pre-plan abort history evidence blob/hash drift')
            seen_paths.add(p);retire[p]=pin['git_blob']
        permits[commit]=set(pins)
    return permits,retire


def _validate_exact_recovery_delta(root,seed_checkpoint,bootstrap_patch,r,pins):
    paths={'tools/execution_planner.py','tests/test_execution_planner.py'}
    # All apply/object creation remains in an isolated repository. The exact
    # canonical serialization must agree with the postinstall reader too.
    import tempfile
    with tempfile.TemporaryDirectory(prefix='recovery-readonly-copy-') as temp:
        copy=Path(temp)
        def git(*args,data=None):
            return subprocess.check_output(['git',*args],cwd=copy,input=data,stderr=subprocess.PIPE)
        git('init','-b','proposal');git('config','user.name','Synthetic isolated validation')
        git('config','user.email','validation@example.invalid');git('config','core.autocrlf','false')
        for p in sorted(paths):
            full=copy/p;full.parent.mkdir(parents=True,exist_ok=True)
            full.write_bytes(_abort_object(root,seed_checkpoint,p))
        git('add','--all');git('commit','-m','Exact seed copy');before=git('rev-parse','HEAD').decode().strip()
        git('apply','--index','--binary','--whitespace=error-all','-',data=bootstrap_patch)
        if set(git('diff','--cached','--name-only').decode().splitlines())!=paths:
            raise PlanError('recovery bootstrap partial patch widened')
        git('commit','-m','Exact proposed copy');after_commit=git('rev-parse','HEAD').decode().strip()
        if _planner_bootstrap_source_delta(copy,before,after_commit)!=bootstrap_patch:
            raise PlanError('recovery bootstrap partial patch noncanonical serialization')
        for p in paths:
            after=git('rev-parse',after_commit+':'+p).decode().strip()
            if (_git(root,'rev-parse',seed_checkpoint+':'+p)!=r['source_before_git_blobs'][p]
                    or after!=r['source_after_git_blobs'][p] or pins[p]['git_blob']!=after):
                raise PlanError('recovery bootstrap exact before/after source pins differ')


def validate_independent_recovery_preinstall(root, request):
    """PROPOSED entry. Must be expressly delegated by the Coordinator before use.

    This file never approves a grant, installs source, consumes a grant, pushes,
    acquires a lock, runs a product unit, or calls the replacement admission gate.
    Its own exact Git blob and raw hash must be pinned by a genuine publication.
    """
    root=Path(root).resolve();b=request['binding'];head=request['expected_dispatch_head']
    pub=request['grant_publication_commit'];task=b['task_id']
    path='DATA/Download/'+task+'/pre-plan-abort-authorization.json'
    g=_abort_object(root,pub,path,json_value=True)
    required={'status':'RUNNING','task_id':task,'running_input_blob':b['input_blob'],
        'running_main_base':b['dispatch_base_commit'],'executor_thread_id':b['executor_thread_id'],
        'execution_checkout':b['execution_checkout'],'target_repo':b['target_repo']}
    state=skill_router._parse_metadata(_abort_object(root,head,'CENTRAL/CODEX_JOB_STATE.md').decode('utf8'))
    if (g.get('schema_version')!=2 or type(g.get('schema_version')) is not int
            or g.get('kind')!='USER_EXPLICIT_SAME_LOCK_PRE_PLAN_ABORT_REPAIR' or g.get('binding')!=b
            or not g.get('authorization_id') or g.get('requested_terminal_status')!='BLOCKED'
            or g.get('abort_disposition')!='USER_AUTHORIZED_PRE_PLAN_ABORT'
            or g.get('consume_once') is not True or type(g.get('consumption_count')) is not int
            or g['consumption_count']!=0 or 'consumption' in g
            or g.get('allowed_source_paths')!=sorted(PRE_PLAN_ABORT_SOURCES)
            or any(g.get(k) is not True for k in ('no_new_lock','no_writer_transfer','no_product_execution',
                    'preserve_runtime_floors','preserve_retry_accounting'))
            or _git(root,'rev-parse',pub+':'+path)!=request.get('original_authorization_blob')
            or _git(root,'rev-parse',head+':'+path)!=request.get('original_authorization_blob')
            or any(state.get(k)!=v for k,v in required.items())
            or state.get('executor_status') not in {'ACTIVE','PENDING','INTERRUPTED'}
            or any(k.startswith(('execution_plan_','pre_plan_abort_')) for k in state)
            or _git(root,'rev-parse',head+':CENTRAL/CODEX_INPUT.md')!=b['input_blob']
            or pub not in _abort_chain(root,head,b['dispatch_lock_commit'])):
        raise PlanError('recovery bootstrap exact unconsumed delegated authority missing')
    if (_abort_parents(root,pub)!=[g.get('expected_dispatch_head')]
            or skill_router._parse_metadata(_abort_object(root,g['expected_dispatch_head'],'CENTRAL/CODEX_JOB_STATE.md').decode('utf8')).get('executor_status')!='PENDING'):
        raise PlanError('recovery bootstrap publication must follow exact PENDING')
    review_ref=g.get('review',{});review=_abort_object(root,pub,review_ref.get('path',''),json_value=True)
    if (_git(root,'rev-parse',pub+':'+review_ref['path'])!=review_ref.get('git_blob')
            or g.get('native_review_verified')!=review_ref.get('git_blob')
            or review.get('kind')!='INDEPENDENT_PRE_PLAN_ABORT' or review.get('result')!='PASS'
            or type(review.get('unresolved_findings')) is not int or review['unresolved_findings']!=0
            or review.get('binding')!=b or review.get('patch_sha256')!=g.get('proposal',{}).get('sha256')
            or review.get('read_only') is not True or review.get('material_effect') is not False):
        raise PlanError('recovery bootstrap independent exact-source review missing')
    n=review.get('native_runtime',{})
    if ((n.get('model'),n.get('reasoning'))!=('gpt-6.1-sol','xhigh')
            or n.get('source')!='NATIVE_TURN_CONTEXT' or not n.get('turn_id') or not n.get('agent_path')
            or n.get('thread_id')==b['executor_thread_id'] or n.get('parent_thread_id')!=b['executor_thread_id']):
        raise PlanError('recovery bootstrap L4 independent provenance missing')
    _abort_user_decision(root,pub,g,b,review)
    if (Path.home()/'.codex/state_5.sqlite').is_file():
        actual=runtime_levels.native_runtime(n['thread_id'],root)
        with Path(actual['journal']).open('rb') as stream:header=json.loads(stream.readline())['payload']
        spawn=header.get('source',{}).get('subagent',{}).get('thread_spawn',{})
        if (any(actual.get(k)!=n.get(k) for k in ('thread_id','turn_id','model','reasoning','source'))
                or header.get('parent_thread_id')!=b['executor_thread_id']
                or spawn.get('parent_thread_id')!=b['executor_thread_id'] or spawn.get('depth')!=1
                or spawn.get('agent_path')!=n['agent_path']):
            raise PlanError('recovery bootstrap actual independent native identity mismatch')
    seed={k:v for k,v in state.items() if k.startswith('planner_transition_bootstrap_repair_')}
    seed_checkpoint=seed.get('planner_transition_bootstrap_repair_checkpoint')
    if (_git(root,'rev-parse','HEAD')!=seed_checkpoint or _git(root,'status','--porcelain','--untracked-files=all')
            or _planner_bootstrap_repair_scope(root,{**b,'base_commit':b['dispatch_base_commit']},seed,authority_head=head)
                !={'tools/execution_planner.py','tests/test_execution_planner.py'}):
        raise PlanError('recovery bootstrap exact installed original consumed seed differs')
    r=g.get('recovery_bootstrap',{});paths={'tools/execution_planner.py','tests/test_execution_planner.py'}
    if (set(r)!={'kind','allowed_source_paths','source_parent','patch_sha256','source_before_git_blobs',
            'source_after_git_blobs','verifier','consume_once','no_product_execution','consumption_owner'}
            or r.get('kind')!='EXACT_INDEPENDENT_PREINSTALL_RECOVERY_BOOTSTRAP_V1'
            or r.get('allowed_source_paths')!=sorted(paths) or r.get('source_parent')!=seed_checkpoint
            or r.get('consumption_owner')!='GPT_DISPATCH_COORDINATOR'
            or r.get('consume_once') is not True or r.get('no_product_execution') is not True
            or set(r.get('source_before_git_blobs',{}))!=paths or set(r.get('source_after_git_blobs',{}))!=paths):
        raise PlanError('recovery bootstrap exact two-file delegation missing')
    proposal=g['proposal'];expected_path=proposal.get('path','')
    if not re.fullmatch('TEMPORARY/'+re.escape(task)+'/recovery-bootstrap-routing-proposal-v[12]/proposal.json',expected_path):
        raise PlanError('recovery bootstrap exact current proposal version invalid')
    v=r['verifier'];vpath=v.get('path','')
    raw=Path(__file__).read_bytes()
    if (set(v)!={'path','git_blob','sha256'}
            or vpath!=expected_path.removesuffix('proposal.json')+'recovery-bootstrap-verifier.py'
            or _git(root,'rev-parse',pub+':'+vpath)!=v.get('git_blob')
            or hashlib.sha256(raw).hexdigest()!=v.get('sha256')
            or _abort_object(root,pub,vpath)!=raw):
        raise PlanError('recovery bootstrap delegated verifier source drift')
    proposal=g['proposal'];attachment=proposal.get('attachment_commit')
    if proposal.get('path')!=expected_path or attachment not in _abort_chain(root,pub,b['dispatch_lock_commit']):
        raise PlanError('recovery bootstrap exact current proposal missing')
    packet=_abort_object(root,attachment,expected_path,json_value=True)
    if packet.get('kind')!='EXECUTOR_PATCH_PROPOSAL_NOT_AUTHORITY' or packet.get('authorization_granted') is not False:
        raise PlanError('recovery bootstrap proposal cannot be authority')
    packet_entry={'kind':'NON_AUTHORITY_PACKET','commit':attachment,'parent':_abort_parents(root,attachment)[0],
        'proposal_path':expected_path,'transport_bindings':proposal.get('transport_bindings',{})}
    history_grant={**g,'control_history':g.get('control_history',[])+[packet_entry]}
    permits,_=_abort_control_history(root,b,history_grant,seed,head)
    patch=base64.b64decode(_abort_object(root,attachment,expected_path.removesuffix('proposal.json')+'repair.patch.b64').strip(),validate=True)
    if hashlib.sha256(patch).hexdigest()!=proposal.get('sha256') or packet.get('patch_sha256')!=proposal.get('sha256'):
        raise PlanError('recovery bootstrap proposed full patch hash drift')
    pins=review.get('source_bindings',{});_abort_proposed_sources(root,b['dispatch_base_commit'],patch,pins)
    bootstrap_patch=base64.b64decode(_abort_object(root,attachment,expected_path.removesuffix('proposal.json')+'recovery-bootstrap.patch.b64').strip(),validate=True)
    if hashlib.sha256(bootstrap_patch).hexdigest()!=r.get('patch_sha256'):
        raise PlanError('recovery bootstrap approved partial patch drift')
    _validate_exact_recovery_delta(root,seed_checkpoint,bootstrap_patch,r,pins)
    state_path='CENTRAL/CODEX_JOB_STATE.md';locked=skill_router._parse_metadata(_abort_object(root,b['dispatch_lock_commit'],state_path).decode())
    activity={'executor_status','executor_note','executor_checkpoint'};seed_fields=set(seed)
    previous=b['dispatch_lock_commit'];sealed=False
    for c in reversed(_abort_chain(root,head,previous)):
        current=skill_router._parse_metadata(_abort_object(root,c,state_path).decode())
        if (any(k.startswith(('execution_plan_','pre_plan_abort_')) for k in current)
                or _git(root,'rev-parse',c+':CENTRAL/CODEX_INPUT.md')!=b['input_blob']
                or {k:v for k,v in current.items() if k not in activity|seed_fields}
                    !={k:v for k,v in locked.items() if k not in activity|seed_fields}
                or (sealed and any(current.get(k)!=seed[k] for k in seed_fields))):
            raise PlanError('recovery bootstrap original control/seed/retry drift')
        allowed={state_path}|permits.get(c,set())
        if c in {seed['planner_transition_bootstrap_repair_grant_publication_commit'],
                next(x for x in _abort_chain(root,head,b['dispatch_lock_commit']) if _abort_parents(root,x)==[seed['planner_transition_bootstrap_repair_consumption_parent']])}:
            allowed.add(seed['planner_transition_bootstrap_repair_grant'])
        if c==pub:allowed|={path,g['review']['path'],g['user_evidence']['path'],g['coordinator_verification']['path']}
        if set(_git(root,'diff','--name-only',previous,c).splitlines())-allowed:
            raise PlanError('recovery bootstrap undeclared historical control mutation')
        if current.get('planner_transition_bootstrap_repair_grant_consumed')=='true':sealed=True
        previous=c
    receipt_path='TEMPORARY/'+task+'/pre-plan-recovery-bootstrap-consumption.json'
    if _git(root,'ls-tree','--name-only',head,'--',receipt_path):
        raise PlanError('recovery bootstrap one-use receipt already exists')
    expected=head+'\trefs/heads/gpt-dispatch'
    if (_git(root,'ls-remote','origin','refs/heads/gpt-dispatch')!=expected
            or _git(root,'ls-remote','origin','refs/heads/main')!=seed_checkpoint+'\trefs/heads/main'):
        raise PlanError('recovery bootstrap conflicting remote movement')
    imported=Path(installed_planner.__file__).read_bytes()
    original=_abort_object(root,seed_checkpoint,'tools/execution_planner.py')
    if imported not in (original,original.replace(b'\n',b'\r\n')):
        raise PlanError('recovery bootstrap imported helper is not exact Git LF/CRLF bytes')
    caller=_abort_native_caller(root,b)
    return {'status':'PASS','mode':'PROPOSED_EXACT_RECOVERY_PREINSTALL_CHECK_ONLY','binding':b,
        'grant_publication_commit':pub,'original_authorization_blob':request['original_authorization_blob'],
        'verifier':v,'consumption_owner':r['consumption_owner'],
        'expected_dispatch_head':head,'direct_source_parent':seed_checkpoint,'patch_sha256':r['patch_sha256'],
        'before_source_git_blobs':r['source_before_git_blobs'],
        'installed_helper_git_blob':_git(root,'rev-parse',seed_checkpoint+':tools/execution_planner.py'),
        'installed_helper_raw_sha256':hashlib.sha256(Path(installed_planner.__file__).read_bytes()).hexdigest(),
        'installed_helper_hash_mode':'UTF8_LF',
        'installed_helper_sha256':hashlib.sha256(Path(installed_planner.__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
        'allowed_source_paths':sorted(paths),'after_source_git_blobs':r['source_after_git_blobs'],
        'native_caller':caller,'acquire_lock':False,'consume_grant':False,'install_source':False,
        'canonical_product_execution_allowed':False,'required_entry_authority':'EXPLICIT_COORDINATOR_DELEGATION_OF_THIS_EXACT_VERIFIER'}


if __name__=='__main__':
    args=_cli_args
    try:
        print(json.dumps(validate_independent_recovery_preinstall(args.repo,json.loads(args.request.read_text(encoding='utf8'))),sort_keys=True))
    except (PlanError,ValueError,KeyError,OSError,subprocess.CalledProcessError) as error:
        print(json.dumps({'status':'FAIL','reason':str(error),'source_installed':False,'grant_consumed':False}))
        raise SystemExit(1)
