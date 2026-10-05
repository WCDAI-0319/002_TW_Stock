"""Resolve stable capability levels; native runtime evidence grants no writer authority."""
from __future__ import annotations
import argparse,hashlib,json,os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MAPPING='CENTRAL/AI_RUNTIME_LEVELS.json'


def load_mapping(root=ROOT):
    data=json.loads((Path(root)/MAPPING).read_text(encoding='utf8'))
    if data.get('owner')!=MAPPING or list(data.get('levels',{}))!=[f'LEVEL_{n}' for n in range(1,6)]:
        raise ValueError('invalid stable runtime levels')
    profiles=[]
    for row in data['levels'].values():
        if row.get('automatic') is not True or not all(row.get(k) for k in ('profile','model','reasoning','display')):
            raise ValueError('invalid automatic runtime mapping')
        profiles.append(row['profile'])
    if len(set(profiles))!=5 or set(profiles)&set(data['manual']) or set(data['manual'])!={'ASTRA_XHIGH','ASTRA_MAX','PRO'}:
        raise ValueError('invalid automatic/manual boundary')
    if any(row.get('automatic') is not False for row in data['manual'].values()):
        raise ValueError('manual profile cannot become automatic by alias')
    return data


def mapping_digest(mapping):
    return hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def resolve_level(level,root=ROOT):
    mapping=load_mapping(root)
    if level not in mapping['levels']: raise ValueError('unknown stable runtime level')
    return {'level':level,**mapping['levels'][level]}


def routing_settings(root=ROOT):
    try:
        from tools.workflow_policy_projection import verify
    except ModuleNotFoundError:
        from workflow_policy_projection import verify
    verify(Path(root))
    projection=json.loads((Path(root)/'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf8'))
    mapping=load_mapping(root);contract=projection['workflow_projection']['contract']
    levels=mapping['levels'];profiles=tuple(r['profile'] for r in levels.values());manual=tuple(mapping['manual'])
    details={r['profile']:(r['model'],r['reasoning']) for r in levels.values()}
    details.update({p:(r['model'],r['reasoning']) for p,r in mapping['manual'].items() if p!='PRO'})
    return {'profiles':profiles,'manual':manual,'details':details,'levels':levels,
            'task_levels':contract['task_levels'],
            'task_floors':{task:levels[level]['profile'] for task,level in contract['task_levels'].items()},
            'contract':contract}


def manual_runtime_authorized(profile,task_id,work_unit_id,authorization,root=ROOT):
    return bool(profile in load_mapping(root)['manual'] and task_id and work_unit_id
        and isinstance(authorization,dict) and authorization.get('parent_task_id')==task_id
        and authorization.get('work_unit_id')==work_unit_id and authorization.get('profile')==profile
        and authorization.get('authority')=='EXPLICIT_USER_COMMAND')


def native_runtime(thread_id,repo,session_home=None):
    """Read native journal metadata only. Never accept caller JSON as runtime proof."""
    if not thread_id or any(c not in '0123456789abcdef-' for c in thread_id): raise ValueError('runtime thread identity missing')
    home=Path(session_home) if session_home else Path.home()/'.codex/sessions'
    paths=list(home.rglob('*'+thread_id+'.jsonl'))
    if len(paths)!=1: raise ValueError('native runtime journal unavailable or ambiguous')
    path=paths[0]
    with path.open('rb') as stream:
        first=json.loads(stream.readline());stream.seek(0,2);size=stream.tell();stream.seek(max(0,size-4*1024*1024));raw=stream.read()
    if first.get('type')!='session_meta' or first['payload'].get('id')!=thread_id:
        raise ValueError('native runtime session identity mismatch')
    latest=None
    for line in raw.splitlines():
        # Skip content messages entirely; only metadata is interpreted.
        if b'"turn_context"' not in line: continue
        try:record=json.loads(line)
        except ValueError:continue
        if record.get('type')=='turn_context':latest=record['payload']
    if latest is None:
        # A one-turn child may emit more than the tail window. Stream metadata
        # from the native journal rather than mistaking a large result for a
        # missing runtime; content is never interpreted as execution evidence.
        with path.open('rb') as stream:
            for line in stream:
                if b'"turn_context"' not in line: continue
                try: record=json.loads(line)
                except ValueError: continue
                if record.get('type')=='turn_context': latest=record['payload']
    if not latest or Path(latest.get('cwd','')).resolve()!=Path(repo).resolve():
        raise ValueError('fresh native runtime cwd/turn metadata unavailable')
    return {'model':latest.get('model'),'reasoning':latest.get('effort'),
            'thread_id':thread_id,'turn_id':latest.get('turn_id'),'source':'NATIVE_TURN_CONTEXT',
            'journal':str(path),'writer_ownership_certified':False}


def check_runtime(level,actual,root=ROOT):
    required=resolve_level(level,root)
    match=actual.get('model')==required['model'] and actual.get('reasoning')==required['reasoning']
    return {'status':'PASS' if match else 'MISS_MODEL','recommended_level':level,
            'recommended_runtime_display':required['display'],'resolved_runtime':required,
            'actual_runtime':dict(actual),'retry_budget_consumed':0}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,default=ROOT)
    parser.add_argument('--level',required=True);parser.add_argument('--thread',required=True);args=parser.parse_args()
    try:
        routing_settings(args.repo)
        result=check_runtime(args.level,native_runtime(args.thread,args.repo),args.repo)
    except (OSError,ValueError,KeyError) as exc:result={'status':'MISS_MODEL','reason':str(exc),'retry_budget_consumed':0}
    print(json.dumps(result));raise SystemExit(0 if result['status']=='PASS' else 2)
