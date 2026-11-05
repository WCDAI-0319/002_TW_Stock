"""Resolve stable capability levels; native runtime evidence grants no writer authority."""
from __future__ import annotations
import argparse,hashlib,json,os,sqlite3
from contextlib import closing
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MAPPING='CENTRAL/AI_RUNTIME_LEVELS.json'


def load_mapping(root=ROOT):
    data=json.loads((Path(root)/MAPPING).read_text(encoding='utf8'))
    if data.get('owner')!=MAPPING or list(data.get('levels',{}))!=[f'LEVEL_{n}' for n in range(1,7)]:
        raise ValueError('invalid stable runtime levels')
    profiles=[]
    for row in list(data['levels'].values())[:5]:
        if row.get('automatic') is not True or not all(row.get(k) for k in ('profile','model','reasoning','display')):
            raise ValueError('invalid automatic runtime mapping')
        profiles.append(row['profile'])
    if len(set(profiles))!=5 or set(profiles)&set(data['manual']) or set(data['manual'])!={'ASTRA_XHIGH','ASTRA_MAX','PRO'}:
        raise ValueError('invalid automatic/manual boundary')
    if any(row.get('automatic') is not False for row in data['manual'].values()):
        raise ValueError('manual profile cannot become automatic by alias')
    sealed=data['levels']['LEVEL_6']; manual=data['manual']['ASTRA_XHIGH']
    if (sealed.get('profile')!='ASTRA_XHIGH' or sealed.get('automatic') is not False
            or sealed.get('sealed') is not True or manual.get('sealed') is not True
            or not sealed.get('display') or any(not sealed.get(k) or sealed[k]!=manual.get(k)
                                              for k in ('model','reasoning'))):
        raise ValueError('LEVEL_6 must retain its sealed manual profile')
    if any((row['model'],row['reasoning'])==(sealed['model'],sealed['reasoning'])
           for row in list(data['levels'].values())[:5]):
        raise ValueError('automatic alias cannot enable the sealed runtime')
    if any(profile!=sealed['profile'] and (row.get('model'),row.get('reasoning'))==
           (sealed['model'],sealed['reasoning']) for profile,row in data['manual'].items()):
        raise ValueError('manual alias cannot enable the sealed runtime')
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
    levels=mapping['levels'];profiles=tuple(r['profile'] for r in levels.values() if r['automatic']);manual=tuple(mapping['manual'])
    details={r['profile']:(r['model'],r['reasoning']) for r in levels.values()}
    details.update({p:(r['model'],r['reasoning']) for p,r in mapping['manual'].items() if p!='PRO'})
    return {'profiles':profiles,'manual':manual,'details':details,'levels':levels,
            'task_levels':contract['task_levels'],
            'task_floors':{task:levels[level]['profile'] for task,level in contract['task_levels'].items()},
            'contract':contract}


def manual_runtime_authorized(profile,task_id,work_unit_id,authorization,root=ROOT):
    manual=load_mapping(root)['manual']
    return bool(profile in manual and task_id and work_unit_id
        and isinstance(authorization,dict) and authorization.get('parent_task_id')==task_id
        and authorization.get('work_unit_id')==work_unit_id and authorization.get('profile')==profile
        and authorization.get('authority')=='EXPLICIT_USER_COMMAND'
        and (not manual[profile].get('sealed') or authorization.get('unseal') is True))


def _native_journal(thread_id, home):
    """Prefer the native index, which also owns paginated journal selection."""
    database=home.parent/'state_5.sqlite'
    if database.exists():
        try:
            with closing(sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)) as db:
                rows=db.execute('SELECT rollout_path FROM threads WHERE id=?',(thread_id,)).fetchall()
        except sqlite3.Error as exc:
            raise ValueError('native runtime index unreadable') from exc
        if len(rows)!=1 or not isinstance(rows[0][0],str) or not rows[0][0]:
            raise ValueError('native runtime index identity unavailable or ambiguous')
        value=rows[0][0]
        if os.name=='nt' and value.startswith('\\\\?\\'):
            value=('\\\\'+value[8:]) if value.startswith('\\\\?\\UNC\\') else value[4:]
        path=Path(value)
        if not path.is_absolute(): raise ValueError('native runtime index path must be absolute')
        path=path.resolve()
        if not path.is_relative_to(home.resolve()) or not path.is_file() or path.suffix!='.jsonl':
            raise ValueError('native runtime indexed journal outside sessions or unavailable')
        return path
    paths=list(home.rglob('*'+thread_id+'.jsonl'))
    if len(paths)!=1: raise ValueError('native runtime journal unavailable or ambiguous')
    return paths[0]


def _latest_native_turn(lines):
    latest=None
    for line in lines:
        # Interpret metadata only, never content messages as execution evidence.
        if b'"turn_context"' not in line: continue
        try: record=json.loads(line)
        except ValueError as exc:
            raise ValueError('native runtime turn metadata malformed') from exc
        if record.get('type')=='turn_context': latest=record.get('payload')
    return latest


def native_runtime(thread_id,repo,session_home=None):
    """Read native journal metadata only. Never accept caller JSON as runtime proof."""
    if not thread_id or any(c not in '0123456789abcdef-' for c in thread_id): raise ValueError('runtime thread identity missing')
    home=Path(session_home) if session_home else Path.home()/'.codex/sessions'
    path=_native_journal(thread_id,home)
    with path.open('rb') as stream:
        first=json.loads(stream.readline());stream.seek(0,2);size=stream.tell()
        offset=max(0,size-4*1024*1024)
        stream.seek(offset)
        if offset:
            stream.seek(offset-1)
            if stream.read(1)!=b'\n': stream.readline()
        raw=stream.read()
    if not isinstance(first,dict) or first.get('type')!='session_meta' or first.get('payload',{}).get('id')!=thread_id:
        raise ValueError('native runtime session identity mismatch')
    latest=_latest_native_turn(raw.splitlines())
    if latest is None:
        # A one-turn child may emit more than the tail window. Stream metadata
        # from the native journal rather than mistaking a large result for a
        # missing runtime; content is never interpreted as execution evidence.
        with path.open('rb') as stream:
            latest=_latest_native_turn(stream)
    if (not isinstance(latest,dict) or any(not isinstance(latest.get(k),str) or not latest[k]
            for k in ('cwd','turn_id','model','effort')) or Path(latest['cwd']).resolve()!=Path(repo).resolve()):
        raise ValueError('fresh native runtime cwd/turn metadata unavailable')
    return {'model':latest.get('model'),'reasoning':latest.get('effort'),
            'thread_id':thread_id,'turn_id':latest.get('turn_id'),'source':'NATIVE_TURN_CONTEXT',
            'journal':str(path),'writer_ownership_certified':False}


def check_runtime(level,actual,root=ROOT):
    required=resolve_level(level,root)
    if required.get('sealed'):
        return {'status':'MISS_MODEL','reason':'SEALED_RUNTIME_REQUIRES_EXPLICIT_TASK_UNIT_UNSEAL',
                'recommended_level':level,'recommended_runtime_display':required['display'],
                'resolved_runtime':required,'actual_runtime':dict(actual),'retry_budget_consumed':0}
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
