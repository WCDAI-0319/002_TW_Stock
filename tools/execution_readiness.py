"""Read-only actual-checkout readiness; never acquires locks or disposes artifacts."""
import argparse
import csv
import json
import os
import re
import subprocess
from pathlib import Path


def git(root, *args):
    result=subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True,encoding='utf-8')
    if result.returncode: raise ValueError('NATIVE_GIT_FAILED: '+ ' '.join(args))
    return result.stdout.strip()


def literal_directory(value):
    if not value or not Path(value).is_absolute(): raise ValueError('CHECKOUT_MISSING_OR_RELATIVE')
    path=Path(value)
    for part in [path,*path.parents]:
        if part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()):
            raise ValueError('CHECKOUT_REPARSE_POINT')
    if not path.is_dir(): raise ValueError('CHECKOUT_MISSING')
    return path.resolve()


def repo_identity(value):
    # Repository URLs are compared as identities, never evaluated as commands.
    match=re.fullmatch(r'(?:https://github.com/|git@github.com:)([^/]+/[^/]+?)(?:\.git)?/?',value)
    if match: return match[1].casefold()
    return os.path.normcase(os.path.abspath(value)) if Path(value).is_absolute() else value.casefold().removesuffix('.git')


def managed_temporary(root):
    manifest=root/'TEMPORARY/MANIFEST.csv'
    if not manifest.is_file(): return set()
    with manifest.open(encoding='utf-8-sig',newline='') as stream: rows=list(csv.DictReader(stream))
    required={'task_id','main_base_commit','path','created_at','topic','artifact_type','purpose','source_or_basis','status'}
    names=set()
    for row in rows:
        path=row.get('path','').replace('\\','/')
        if (not required.issubset(row) or row['status'] not in {'PROMOTED','SUPERSEDED','DISCARDABLE'}
            or not path.startswith('TEMPORARY/') or '..' in Path(path).parts or path in names):
            return set()
        names.add(path)
    return names|{'TEMPORARY/MANIFEST.csv'} if names else set()


def assess_identity(repo, checkout, target_repo):
    """Bind the caller's actual checkout and origin without requiring a clean task."""
    root=literal_directory(str(repo)); actual=literal_directory(checkout)
    if root!=actual: raise ValueError('EXECUTION_CHECKOUT_MISMATCH')
    if literal_directory(git(root,'rev-parse','--show-toplevel'))!=root: raise ValueError('CHECKOUT_NOT_REPO_ROOT')
    if not target_repo or repo_identity(git(root,'remote','get-url','origin'))!=repo_identity(target_repo):
        raise ValueError('TARGET_REPO_MISMATCH')
    return root


def assess(repo, checkout, target_repo, base=None, *, phase='pre-ready', evidence=None, task_id=None, allowed_staged_paths=()):
    root=assess_identity(repo,checkout,target_repo)
    head=git(root,'rev-parse','HEAD')
    if phase!='handoff':
        if not base or not re.fullmatch('[0-9a-f]{40}',base) or head!=base: raise ValueError('CHECKOUT_BASE_MISMATCH')
        remote=git(root,'ls-remote','origin','refs/heads/main').split()
        if not remote or remote[0]!=base: raise ValueError('REMOTE_MAIN_BASE_MISMATCH')
    allowed=managed_temporary(root)
    # -z preserves spaces, quoting and rename paths. Staged paths are task-owned
    # through the existing terminal scope/ownership gates; unstaged paths are not.
    raw=subprocess.run(['git','-C',str(root),'status','--porcelain=v1','-z','--untracked-files=all'],capture_output=True)
    if raw.returncode: raise ValueError('NATIVE_GIT_STATUS_FAILED')
    entries=iter(raw.stdout.decode('utf-8').split('\0')); blocked=[]
    for row in entries:
        if not row: continue
        status,path=row[:2],row[3:].replace('\\','/')
        affected=[path]
        if 'R' in status or 'C' in status:
            original=next(entries,None)
            if original is None: raise ValueError('GIT_RENAME_SOURCE_MISSING')
            affected.append(original.replace('\\','/'))
        for path in affected:
            if path.startswith('tools/.runtime/codex/') or path in allowed: continue
            if phase=='handoff' and status!='??' and status[1]==' ' and path in allowed_staged_paths: continue
            if phase=='handoff' and evidence and path==evidence and status in {'??',' M','AM',' M'}: continue
            classification='UNKNOWN_OR_UNRELATED'
            if path.startswith('HISTORY/backup/'):
                for parent in (root/path).parents:
                    if parent==root: break
                    manifest=parent/'manifest.json'
                    if manifest.is_file():
                        try:
                            if json.loads(manifest.read_text(encoding='utf-8-sig')).get('task_id')==task_id: classification='TASK_OWNED_ORPHAN_BACKUP'
                        except (ValueError,OSError): pass
                        break
            blocked.append({'path':path,'status':status,'classification':classification,'disposition':'PRESERVE_AND_STOP'})
    if blocked: return {'decision':'STOP','reason':'ACTUAL_CHECKOUT_NOT_READY','paths':blocked,'head':head}
    return {'decision':'PASS','phase':phase,'checkout':str(root),'head':head,'mutation_performed':False}

CONSTRUCTION_FIELDS = {
    'status', 'task_id', 'task_class', 'target_repo', 'target_branch',
    'dispatch_base_commit', 'dispatch_parent_commit', 'mainline_job',
    'authority_mode', 'reopen_job', 'reopen_from_job', 'transition_from_job',
    'transition_to_job', 'job_contract', 'execution_scope', 'uses_2026_outcomes',
    'scope_paths', 'read_paths', 'task_actions', 'use_skills', 'required_skills', 'additional_skills',
    'ingress', 'executor_thread_id', 'execution_checkout', 'recommended_level',
    'recommended_runtime_display', 'input_path', 'input_hash_or_blob',
    'runtime_model', 'runtime_reasoning_effort', 'execution_profile',
    'recommended_profile', 'terminal_status_sync_required', 'terminal_status_sync_token',
    'intent_schema',
}


def construction_header(path):
    """Reject malformed draft headers before a coordinator publishes READY."""
    metadata = {}
    closed = False
    for line in Path(path).read_text(encoding='utf-8-sig').splitlines():
        if line.lstrip().startswith('#'):
            break
        if not line.strip():
            closed = True
            continue
        match = re.fullmatch(r'([A-Za-z0-9_]+):\s*(.*)', line)
        if not match:
            break
        key, value = match.groups()
        if closed:
            if key in CONSTRUCTION_FIELDS:
                raise ValueError('READY_METADATA_OUTSIDE_HEADER:' + key)
            break
        if key in metadata:
            raise ValueError('READY_DUPLICATE_METADATA:' + key)
        metadata[key] = value.strip()
    return metadata


def assess_construction(repo, input_path, state_path, ingress_path=None):
    """Compose existing authority, Skill selection and native runtime checks."""
    try:
        from tools.skill_router import required_project_skills, _entries, _project_tokens
        from tools.workflow_policy_projection import canonical_contract
        from tools.runtime_levels import native_runtime, check_runtime
    except ModuleNotFoundError:
        from skill_router import required_project_skills, _entries, _project_tokens
        from workflow_policy_projection import canonical_contract
        from runtime_levels import native_runtime, check_runtime
    root = Path(repo).resolve()
    instruction = construction_header(input_path)
    state = construction_header(state_path)
    required = {'status', 'task_id', 'task_class', 'target_repo', 'target_branch',
                'dispatch_base_commit', 'dispatch_parent_commit', 'mainline_job',
                'authority_mode', 'job_contract', 'execution_scope', 'uses_2026_outcomes',
                'scope_paths', 'use_skills', 'executor_thread_id', 'execution_checkout',
                'recommended_level', 'terminal_status_sync_token'}
    if instruction.get('intent_schema') == 'EXECUTION_INTENT_V1':
        required -= {'scope_paths', 'use_skills'}
        required.add('intent_schema')
    missing = sorted(k for k in required if not instruction.get(k))
    if missing:
        raise ValueError('READY_REQUIRED_METADATA_MISSING:' + ','.join(missing))
    if instruction['status'] != 'READY' or state.get('status') != 'READY':
        raise ValueError('READY_PAIR_STATUS')
    if instruction['target_branch'] != 'main':
        raise ValueError('READY_TARGET_BRANCH')
    for key in required - {'status', 'scope_paths', 'use_skills'}:
        if state.get(key) != instruction[key]:
            raise ValueError('READY_PAIR_MISMATCH:' + key)
    for key in ('scope_paths', 'read_paths', 'task_actions', 'reopen_job', 'reopen_from_job',
                'transition_from_job', 'transition_to_job', 'ingress'):
        if state.get(key) != instruction.get(key):
            raise ValueError('READY_PAIR_MISMATCH:' + key)
    if state.get('input_path') != 'CENTRAL/CODEX_INPUT.md':
        raise ValueError('READY_INPUT_PATH')
    input_blob = git(root, 'hash-object', '--path=CENTRAL/CODEX_INPUT.md', str(Path(input_path).resolve()))
    if state.get('input_hash_or_blob') != input_blob:
        raise ValueError('READY_STALE_INPUT_BLOB')
    remote_control = git(root, 'ls-remote', 'origin', 'refs/heads/gpt-dispatch').split()
    if not remote_control or remote_control[0] != git(root, 'rev-parse', 'origin/gpt-dispatch'):
        raise ValueError('READY_CONTROL_MISSING_OR_STALE')
    control_text = git(root, 'show', remote_control[0] + ':CENTRAL/CODEX_JOB_STATE.md')
    control_status = re.findall(r'^status:\s*([^\r\n]+)', control_text, re.M)
    if len(control_status) != 1 or control_status[0] == 'RUNNING':
        raise ValueError('READY_OCCUPIED_OR_AMBIGUOUS_LOCK')
    base = instruction['dispatch_base_commit']
    policy = json.loads(git(root, 'show', base + ':CENTRAL/SKILL_ROUTING_POLICY.json'))
    human = git(root, 'show', base + ':CENTRAL/WORKSPACE_POLICY.md') + '\n'
    contract, digest = canonical_contract(human)
    if (policy['workflow_projection']['sha256'] != digest or policy['workflow_projection']['contract'] != contract or
            any(policy.get(k) != contract.get(k) for k in
                ('project_primary_skills', 'task_classes', 'path_skill_requirements', 'skill_responsibility','action_owner_routing'))):
        raise ValueError('READY_BASE_POLICY_DRIFT')
    skills = required_project_skills(instruction, policy)
    try: from tools.execution_planner import bootstrap
    except ModuleNotFoundError: from execution_planner import bootstrap
    planner_bootstrap = bootstrap(root, instruction, Path(input_path).read_text(encoding='utf8'), base=base)
    selected = skills if planner_bootstrap['mode'] == 'EXECUTION_INTENT_V1' else _project_tokens(_entries(instruction['use_skills']), policy)
    if len(selected) != len(set(selected)) or set(selected) != set(skills):
        raise ValueError('READY_SKILL_SELECTION_MISMATCH')
    safety = _project_tokens(_entries(instruction.get('required_skills')), policy)
    if len(safety) != len(set(safety)) or set(safety) - set(skills):
        raise ValueError('READY_REQUIRED_SKILL_MISMATCH')
    for relative in skills:
        git(root, 'cat-file', '-e', base + ':' + relative)
    scopes = _entries(instruction.get('scope_paths'))+_entries(instruction.get('read_paths'))
    if any(p.startswith(('/', '\\')) or ':' in p or '..' in Path(p).parts for p in scopes):
        raise ValueError('READY_INVALID_SCOPE')
    authorization = json.loads(git(root, 'show', base + ':CENTRAL/MAINLINE_AUTHORIZATION.json'))
    pointer = json.loads(git(root, 'show', base + ':CENTRAL/ACTIVE_JOB_CONTRACT.json'))
    mode = instruction['authority_mode']
    current = authorization['mainline_job']
    if pointer['mainline_job'] != current:
        raise ValueError('READY_CURRENT_AUTHORITY_MISMATCH')
    if (instruction['uses_2026_outcomes'] != str(authorization['uses_2026_outcomes']).lower() or
            pointer.get('uses_2026_outcomes') != authorization['uses_2026_outcomes']):
        raise ValueError('READY_2026_MISMATCH')
    if authorization.get('active_task_id') not in (None, '', instruction['task_id']):
        raise ValueError('READY_ACTIVE_TASK_CONFLICT')
    if instruction['job_contract'] != 'CENTRAL/ACTIVE_JOB_CONTRACT.json':
        raise ValueError('READY_CONTRACT_OWNER')
    if mode in ('GOVERNANCE_REOPEN', 'GOVERNANCE_TRANSITION'):
        if pointer['status'] not in ('COMPLETE', 'BLOCKED', 'FAILED') or instruction['execution_scope'] != 'ROADMAP_JOB':
            raise ValueError('READY_NONTERMINAL_REOPEN_OR_TRANSITION')
        if pointer['task_id'] == instruction['task_id']:
            raise ValueError('READY_CONSUMED_GRANT')
        declared = instruction.get('ingress', '')
        if not declared.startswith('DATA/Download/') or '..' in Path(declared).parts or not ingress_path:
            raise ValueError('READY_AUTHORIZATION_INGRESS_MISSING')
        ingress = construction_header(ingress_path)
        expected_status = 'USER_AUTHORIZED_REOPEN' if mode == 'GOVERNANCE_REOPEN' else 'USER_AUTHORIZED_TRANSITION'
        if ingress.get('status') != expected_status:
            raise ValueError('READY_INGRESS_AUTHORIZATION_STATUS')
        for key in ('task_id', 'authority_mode', 'mainline_job', 'execution_scope', 'uses_2026_outcomes'):
            if ingress.get(key) != instruction[key]:
                raise ValueError('READY_INGRESS_TASK_BINDING:' + key)
        road = git(root, 'show', base + ':CENTRAL/ROADMAP.md')
        jobs = ['JOB' + value.replace('.', '_') for value in re.findall(r'^## Job ([0-9]+(?:\.[0-9]+)?)\s', road, re.M)]
        if mode == 'GOVERNANCE_REOPEN':
            target = instruction.get('reopen_job')
            origin = instruction.get('reopen_from_job') or target
            if target != instruction['mainline_job'] or origin != current or target not in jobs or (
                    target != current and jobs.index(target) != jobs.index(current) - 1):
                raise ValueError('READY_INVALID_REOPEN_ADJACENCY')
            bind = ('reopen_job', 'reopen_from_job')
        else:
            origin, target = instruction.get('transition_from_job'), instruction.get('transition_to_job')
            if origin != current or target != instruction['mainline_job'] or target not in jobs or jobs.index(target) != jobs.index(current) + 1:
                raise ValueError('READY_INVALID_TRANSITION_ADJACENCY')
            bind = ('transition_from_job', 'transition_to_job')
        for key in bind:
            if ingress.get(key) != instruction.get(key):
                raise ValueError('READY_INGRESS_TASK_BINDING:' + key)
    elif mode != 'ACTIVE_JOB' or pointer['status'] != 'ACTIVE' or instruction['mainline_job'] != current:
        raise ValueError('READY_AUTHORITY_MODE_OR_JOB')
    runtime = check_runtime(instruction['recommended_level'],
                            native_runtime(instruction['executor_thread_id'], root), root)
    if runtime['status'] != 'PASS':
        raise ValueError('MISS_MODEL')
    if instruction.get('recommended_runtime_display') != runtime['recommended_runtime_display']:
        raise ValueError('READY_RUNTIME_DISPLAY_MISMATCH')
    readiness = assess(root, instruction['execution_checkout'], instruction['target_repo'], base,
                       phase='pre-ready', task_id=instruction['task_id'])
    if readiness['decision'] != 'PASS':
        raise ValueError(readiness['reason'])
    return {**readiness, 'selected_skills': skills, 'input_blob': input_blob,
            'construction': 'PASS', 'runtime_status': runtime['status']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True); parser.add_argument('--checkout',required=True)
    parser.add_argument('--target-repo',required=True); parser.add_argument('--base')
    parser.add_argument('--identity-only',action='store_true')
    parser.add_argument('--phase',choices=['pre-ready','preflight','handoff'],default='pre-ready')
    parser.add_argument('--evidence'); parser.add_argument('--task-id')
    parser.add_argument('--stage-manifest')
    parser.add_argument('--input-blob')
    parser.add_argument('--allowed-staged-path',action='append',default=[])
    parser.add_argument('--dispatch-input')
    parser.add_argument('--dispatch-state')
    parser.add_argument('--dispatch-ingress')
    args=parser.parse_args()
    try:
        if args.dispatch_input or args.dispatch_state or args.dispatch_ingress:
            if args.phase != 'pre-ready' or not args.dispatch_input or not args.dispatch_state:
                raise ValueError('READY_CONSTRUCTION_REQUIRES_INPUT_STATE_AND_PRE_READY')
            result = assess_construction(args.repo, args.dispatch_input, args.dispatch_state, args.dispatch_ingress)
            print(json.dumps(result))
            return 0
        if args.identity_only:
            root=assess_identity(args.repo,args.checkout,args.target_repo)
            print(json.dumps({'decision':'PASS','checkout':str(root),'mutation_performed':False}))
            return 0
        allowed=set(args.allowed_staged_path)
        if args.evidence: allowed.add(args.evidence)
        if args.stage_manifest:
            manifest_path=Path(args.repo)/args.stage_manifest
            if not manifest_path.resolve().is_relative_to(Path(args.repo).resolve()): raise ValueError('STAGE_MANIFEST_OUTSIDE_REPO')
            manifest=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
            if manifest.get('task_id')!=args.task_id or not args.input_blob or manifest.get('authorized_input_blob')!=args.input_blob: raise ValueError('STAGE_MANIFEST_TASK_INPUT_NOT_BOUND')
            for path in manifest['task_changed_paths']:
                if Path(path).is_absolute() or '..' in Path(path).parts: raise ValueError('STAGE_PATH_OUTSIDE_REPO')
                allowed.add(path)
        result=assess(args.repo,args.checkout,args.target_repo,args.base,phase=args.phase,evidence=args.evidence,task_id=args.task_id,allowed_staged_paths=allowed)
    except (ValueError,OSError) as exc: result={'decision':'STOP','reason':str(exc),'mutation_performed':False}
    print(json.dumps(result)); return 0 if result['decision']=='PASS' else 2


if __name__=='__main__': raise SystemExit(main())
