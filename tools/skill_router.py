"""Deterministic selection/receipt library; Execution Planner owns orchestration."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


class RoutingError(ValueError):
    """Raised when an explicit dispatch route cannot be resolved safely."""


@dataclass(frozen=True)
class ResolvedSkill:
    name: str
    record: str
    source: str


@dataclass(frozen=True)
class ArchitectureGate:
    required: bool
    due: bool
    reasons: list[str]
    review_jobs_required: int


def _parse_time(value: str | None) -> datetime | None:
    if value is None:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise RoutingError("architecture review time must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _format_time(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def read_metadata(path: Path) -> dict[str, str]:
    return _parse_metadata(path.read_text(encoding='utf8'))


def _parse_metadata(text):
    metadata: dict[str, str] = {}
    for line in text.lstrip('\ufeff').splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            break
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key and key.replace("_", "").isalnum():
            if key in metadata:raise RoutingError('duplicate dispatch metadata: '+key)
            metadata[key] = value.strip()
    return metadata


def verify_dispatch_metadata(root, metadata, input_blob):
    """Bind receipt routing fields to the canonical control-plane input object."""
    if not (Path(root)/'.git').exists():return
    origin=subprocess.run(['git','config','--get','remote.origin.url'],cwd=root,capture_output=True)
    if origin.returncode:return  # Disposable no-origin fixtures have no control plane.
    if not re.fullmatch('[0-9a-f]{40}',input_blob):raise RoutingError('invalid dispatch authority blob')
    source=subprocess.run(['git','cat-file','blob',input_blob],cwd=root,capture_output=True)
    if source.returncode:raise RoutingError('dispatch authority blob unavailable')
    authority=_parse_metadata(source.stdout.decode('utf8'))
    for key,value in authority.items():
        if key=='status':continue  # READY authority is consumed by the same terminal task.
        if metadata.get(key)!=value:raise RoutingError('dispatch metadata mismatch: '+key)
    for key in ('scope_paths','read_paths','task_actions','use_skills','required_skills','additional_skills','skill_route_override'):
        if (metadata.get(key) or '')!=(authority.get(key) or ''):raise RoutingError('dispatch metadata mismatch: '+key)


def load_policy(path: Path) -> dict[str, Any]:
    policy = json.loads(path.read_text(encoding="utf-8"))
    if policy.get("schema_version") != 1:
        raise RoutingError("unsupported skill-routing policy schema")
    if not isinstance(policy.get("task_classes"), dict):
        raise RoutingError("skill-routing policy has no task_classes map")
    return policy


def load_state(path: Path) -> dict[str, Any]:
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("schema_version") not in {1, 2}:
        raise RoutingError("unsupported architecture-review state schema")
    required = {
        "last_architecture_review_at",
        "qualifying_dispatch_count_since_review",
        "counted_task_ids_since_review",
        "last_reviewed_roadmap_phase",
        "last_architecture_review_task_id",
        "last_architecture_review_main_sha",
    }
    missing = sorted(required - set(state))
    if missing:
        raise RoutingError("architecture-review state missing: " + ", ".join(missing))
    if state["schema_version"] == 1:
        state.update({"architecture_review_due": False, "architecture_review_due_reasons": [], "architecture_review_due_at": None})
        state["schema_version"] = 2
    if not isinstance(state.get("architecture_review_due"), bool) or not isinstance(state.get("architecture_review_due_reasons"), list):
        raise RoutingError("architecture-review due state is invalid")
    return state


def write_state(path: Path, state: dict[str, Any]) -> None:
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def validate_roadmap_phase(roadmap_path: Path, phase: str) -> None:
    match = re.fullmatch(r"JOB([0-9]+)(?:_([0-9]+))?", phase)
    if not match:
        raise RoutingError("mainline_job is not a stable ROADMAP phase identifier")
    roadmap_job = match.group(1)
    if match.group(2) is not None:
        roadmap_job += "." + match.group(2)
    heading = re.compile(rf"^## Job {re.escape(roadmap_job)}(?:\s|$)", re.MULTILINE)
    if not roadmap_path.is_file() or not heading.search(roadmap_path.read_text(encoding="utf-8")):
        raise RoutingError(f"ROADMAP does not expose stable phase heading for {phase}")


def _entries(value: str | None) -> list[str]:
    return [entry.strip() for entry in (value or "").split(",") if entry.strip()]


def _skill_name(token: str) -> str:
    if token.startswith("global:"):
        return token.removeprefix("global:")
    return Path(token).parent.name


def _project_tokens(tokens, policy):
    """Normalize exact-name project precedence before enforcing WHEN/receipts."""
    owners={p for chain in policy.get('project_primary_skills',{}).values() for p in chain}
    result=[]
    for token in tokens:
        if token.startswith('global:'):
            local='SKILLS/'+token.removeprefix('global:')+'/SKILL.md'
            if local in owners:result.append(local)
        else:result.append(token.removeprefix('project:'))
    return result


def _resolve_one(token: str, project_root: Path, global_skills_root: Path) -> ResolvedSkill:
    if token.startswith("global:"):
        name = token.removeprefix("global:")
        if not name or any(char in name for char in "/\\"):
            raise RoutingError(f"invalid global skill reference: {token}")
        local = project_root / "SKILLS" / name / "SKILL.md"
        global_path = global_skills_root / name / "SKILL.md"
        if local.is_file():
            return ResolvedSkill(name, f"SKILLS/{name}/SKILL.md", "project_local_precedence")
        if not global_path.is_file():
            raise RoutingError(f"required global skill not found: {name}")
        return ResolvedSkill(name, f"global:{name}", "global")

    relative = token.removeprefix("project:")
    candidate = project_root / relative
    if not relative.startswith("SKILLS/") or not candidate.is_file():
        raise RoutingError(f"required project skill not found: {token}")
    return ResolvedSkill(_skill_name(relative), relative.replace("\\", "/"), "project")


def resolve_skill_chain(
    metadata: dict[str, str], policy: dict[str, Any], project_root: Path, global_skills_root: Path
) -> list[ResolvedSkill]:
    if metadata.get('intent_schema') == 'EXECUTION_INTENT_V1' and metadata.get('planner_compiled') != 'true':
        return [_resolve_one('SKILLS/execution-planner/SKILL.md', project_root, global_skills_root)]
    task_class = metadata.get("task_class")
    routes = policy["task_classes"]
    if task_class not in routes:
        raise RoutingError("task_class must be one of: " + ", ".join(sorted(routes)))
    route_class = metadata.get("skill_route_override", task_class)
    if route_class not in routes:
        raise RoutingError("skill_route_override is not a known task_class")

    # A declared project procedure is the domain owner; global skills are
    # supporting methods. Coordinator planning is deliberately absent from
    # policy routes and therefore cannot become an executor-side HITL flow.
    required = required_project_skills(metadata, policy)
    selected = _entries(metadata.get('use_skills'))
    if policy.get('skill_responsibility'):
        project_selected = _project_tokens(selected,policy)
        missing = set(required) - set(project_selected)
        extra = set(project_selected) - set(required)
        if missing: raise RoutingError('required project skill omitted: ' + ', '.join(sorted(missing)))
        if extra: raise RoutingError('irrelevant project skill: ' + ', '.join(sorted(extra)))
        declared_required=_project_tokens(_entries(metadata.get('required_skills')),policy)
        if set(declared_required)-set(required):raise RoutingError('irrelevant required project skill')
        additional = _entries(metadata.get('additional_skills'))
        if set(_project_tokens(additional,policy))-set(required):
            raise RoutingError('irrelevant additional project skill')
    declared = _entries(metadata.get("required_skills")) + selected
    project_declared = [token for token in declared if not token.startswith("global:")]
    global_declared = [token for token in declared if token.startswith("global:")]
    tokens = list(policy.get("project_primary_skills", {}).get(task_class, []))
    tokens.extend(project_declared)
    tokens.extend(routes[route_class])
    tokens.extend(global_declared)
    tokens.extend(_entries(metadata.get("additional_skills")))

    resolved: list[ResolvedSkill] = []
    seen: set[str] = set()
    for token in tokens:
        skill = _resolve_one(token, project_root, global_skills_root)
        if skill.name not in seen:
            resolved.append(skill)
            seen.add(skill.name)
    return resolved


def required_project_skills(metadata, policy, *, changed_paths=()):
    """Enforce only WORKSPACE_POLICY's checked selection; no domain procedure."""
    task_class = metadata.get('task_class')
    if task_class not in policy['task_classes']: raise RoutingError('unknown task_class')
    for field in ('scope_paths','read_paths'):
        for path in _entries(metadata.get(field)):
            if path.startswith(('/','\\')) or ':' in path or '\\' in path or '..' in Path(path).parts:
                raise RoutingError('invalid '+field+' repo-relative path')
    planner = metadata.get('intent_schema') == 'EXECUTION_INTENT_V1'
    if planner and metadata.get('planner_compiled') != 'true':
        return ['SKILLS/execution-planner/SKILL.md']
    required = (['SKILLS/execution-planner/SKILL.md'] if planner else []) + list(policy.get('project_primary_skills', {}).get(task_class, []))
    changed_paths=list(changed_paths)+_entries(metadata.get('scope_paths'))
    action_owner=policy.get('action_owner_routing')
    if action_owner:
        actions=_entries(metadata.get('task_actions'))
        if len(actions)!=len(set(actions)):raise RoutingError('duplicate task action')
        for action in actions:
            if action not in action_owner['actions']:raise RoutingError('unknown task action: '+action)
            required.extend(action_owner['actions'][action])
        for path in changed_paths:
            for row in action_owner['owners']:
                if any(fnmatch.fnmatchcase(path.replace('\\','/'),p) for p in row['patterns']):
                    required.extend(row['skills']);break
        return list(dict.fromkeys(required))
    for row in policy.get('path_skill_requirements', []):
        if any(fnmatch.fnmatchcase(p.replace('\\', '/'), pattern)
               for p in changed_paths for pattern in row['patterns']):
            required.extend(row['skills'])
    return list(dict.fromkeys(required))


def validate_mutation_scope(metadata, policy, changed_paths):
    """Read paths and an executor inventory cannot authorize owner mutations."""
    rule=policy.get('action_owner_routing')
    scopes=_entries(metadata.get('scope_paths'))
    if not rule:return
    allowed=set(rule['implicit_lifecycle_paths'])
    task=metadata.get('task_id','')
    if re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',task):
        allowed.update('RESULTS/'+task+suffix for suffix in rule['generated_task_suffixes'])
    for path in changed_paths:
        _repo_file(Path.cwd(),path)
        if path in allowed or any(fnmatch.fnmatchcase(path,p) for p in scopes):continue
        raise RoutingError('undeclared mutation: '+path)


def _terminal_unit_plan(root, metadata):
    """Recover verified published units; a caller flag is never a selection grant."""
    try:from tools import execution_planner as planner
    except ModuleNotFoundError:import execution_planner as planner
    keys = ('execution_plan_path','execution_plan_blob','execution_plan_version','execution_plan_sha256','execution_plan_dispatch_commit')
    manifest = {'task_id':metadata.get('task_id'),'status':'RUNNING',
        'authorized_input_blob':metadata.get('input_blob'),'original_lock_commit':metadata.get('dispatch_lock_commit'),
        'current_execution_plan_reference':{k:metadata.get(k) for k in keys}}
    _, compiled = planner.verify_package(root,manifest,metadata=metadata,verify_checks=False,return_compiled_metadata=True)
    plan = planner.resolve_task_plan(root,manifest,metadata)
    for key in ('scope_paths','task_actions'):
        if metadata.get(key) != compiled[key]: raise RoutingError('terminal unit projection differs from verified '+key)
    return plan, compiled


def completion_project_skills(root, metadata, policy, *, changed_paths=()):
    """Freeze only verified legacy acquisition selection, never future routes."""
    if metadata.get('planner_compiled') == 'true':
        if metadata.get('intent_schema') != 'EXECUTION_INTENT_V1':
            raise RoutingError('compiled terminal selection requires original thin intent')
        plan,compiled = _terminal_unit_plan(root,metadata)
        validate_mutation_scope(compiled,policy,changed_paths)
        for key in ('use_skills','required_skills'):
            selected=_project_tokens(_entries(metadata.get(key)),policy)
            if set(selected)!=set(plan['skills']) or len(selected)!=len(set(selected)):
                raise RoutingError('selected project skill omitted/irrelevant/duplicate')
        return plan['skills']
    required=required_project_skills(metadata,policy,changed_paths=changed_paths)
    selected=_project_tokens(_entries(metadata.get('use_skills')),policy)
    base=metadata.get('dispatch_base_commit','')
    if set(required)==set(selected) or not policy.get('action_owner_routing'):
        validate_mutation_scope(metadata,policy,changed_paths);return required
    if not re.fullmatch('[0-9a-f]{40}',base) or not (Path(root)/'.git').exists():
        validate_mutation_scope(metadata,policy,changed_paths);return required
    result=subprocess.run(['git','show',base+':CENTRAL/SKILL_ROUTING_POLICY.json'],cwd=root,capture_output=True,text=True,encoding='utf8')
    if result.returncode:
        validate_mutation_scope(metadata,policy,changed_paths);return required
    original=json.loads(result.stdout)
    if original.get('action_owner_routing'):
        validate_mutation_scope(metadata,policy,changed_paths);return required
    human=subprocess.check_output(['git','show',base+':CENTRAL/WORKSPACE_POLICY.md'],cwd=root,text=True,encoding='utf8')
    try:from tools.workflow_policy_projection import canonical_contract
    except ModuleNotFoundError:from workflow_policy_projection import canonical_contract
    contract,digest=canonical_contract(human)
    if original.get('workflow_projection',{}).get('sha256')!=digest or original['workflow_projection']['contract']!=contract:
        raise RoutingError('legacy acquisition policy drift')
    frozen=required_project_skills(metadata,original)
    if set(frozen)!=set(selected) or not set(required).issubset(set(frozen)):
        raise RoutingError('legacy acquisition selection cannot omit new owners')
    return frozen


def _repo_file(root, relative):
    if not isinstance(relative, str) or not relative or '\\' in relative:
        raise RoutingError('invalid repo-relative skill/evidence path')
    candidate = (root / relative).resolve()
    if Path(relative).is_absolute() or '..' in Path(relative).parts or not candidate.is_relative_to(root.resolve()):
        raise RoutingError('skill/evidence path outside repo')
    return candidate


def _digest(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def load_skill_procedure(root, relative):
    path = _repo_file(root, relative)
    blocks = re.findall(r'```skill-postchecks\s*\n(.*?)\n```', path.read_text(encoding='utf-8'), re.S)
    if len(blocks) != 1: raise RoutingError('one skill procedure block required: ' + relative)
    procedure = json.loads(blocks[0])
    if procedure.get('owner') != relative: raise RoutingError('skill HOW owner mismatch')
    for key in ('checks', 'major_checks'):
        if not isinstance(procedure.get(key), list): raise RoutingError('skill check list missing')
    return procedure


def selected_check_commands(root, metadata, policy, *, changed_paths=(), validation_layer='TERMINAL'):
    if validation_layer not in {'UNIT', 'MILESTONE', 'TERMINAL'}:
        raise RoutingError('unknown validation layer')
    required = completion_project_skills(root, metadata, policy, changed_paths=changed_paths)
    selected = _project_tokens(_entries(metadata.get('use_skills')),policy)
    if set(selected) != set(required) or len(selected) != len(set(selected)):
        raise RoutingError('selected project skill omitted/irrelevant/duplicate')
    major = metadata['task_class'] in policy.get('major_task_classes', [])
    predicates = None
    if metadata.get('planner_compiled') == 'true':
        plan,_ = _terminal_unit_plan(root,metadata)
        predicates = set(plan['terminal_plan']['required_predicates'])
    result = []
    for relative in required:
        procedure = load_skill_procedure(root, relative)
        checks = procedure['checks'] + (procedure['major_checks'] if validation_layer == 'TERMINAL' and (major or predicates is not None) else [])
        ids = [c.get('id') for c in checks]
        if not all(isinstance(x, str) and x for x in ids) or len(ids) != len(set(ids)):
            raise RoutingError('duplicate/invalid skill check id')
        for check in checks:
            layers = check.get('validation_layers', ['MILESTONE','TERMINAL'])
            if (not isinstance(layers,list) or not layers or set(layers)-{'UNIT','MILESTONE','TERMINAL'}
                    or 'TERMINAL' not in layers):
                raise RoutingError('invalid Skill validation layers')
            if validation_layer not in layers: continue
            if predicates is not None and relative+':'+check['id'] not in predicates:continue
            if check.get('statuses') and metadata.get('terminal_status','COMPLETE') not in check['statuses']:continue
            if check.get('execution_scopes') and metadata.get('execution_scope') not in check['execution_scopes']:continue
            argv = check.get('argv')
            if not isinstance(argv, list) or not argv or not all(isinstance(a, str) and a for a in argv):
                raise RoutingError('invalid skill-owned argv')
            result.append({**check, 'skill': relative})
    if validation_layer == 'TERMINAL' and predicates is not None and {c['skill']+':'+c['id'] for c in result} != predicates:
        raise RoutingError('verified unit terminal predicates omitted')
    return result


def _canonical_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def skill_semantics_hash(root, relative):
    text=_repo_file(root,relative).read_text(encoding='utf8')
    procedure=load_skill_procedure(root,relative)
    prose=re.sub(r'```skill-postchecks\s*\n.*?\n```','<owned-check-declarations>',text,flags=re.S)
    return _canonical_hash({'prose':prose,'procedure':{k:v for k,v in procedure.items() if k not in ('checks','major_checks')}})


def input_path_matches(relative, pattern):
    """Repo input globs: * matches one segment, ** matches recursive paths."""
    parts=relative.split('/'); scope=pattern.split('/')
    def match(i,j):
        if j==len(scope):return i==len(parts)
        if scope[j]=='**':
            return match(i,j+1) or (i<len(parts) and match(i+1,j))
        return i<len(parts) and fnmatch.fnmatchcase(parts[i],scope[j]) and match(i+1,j+1)
    return match(0,0)


def check_input_fingerprint(root, metadata, policy, check, context):
    """Skill-owned input projection; undeclared input scope is never reusable."""
    inputs=check.get('inputs')
    if inputs is not None and (not isinstance(inputs,list) or not all(isinstance(x,str) and x for x in inputs)):
        raise RoutingError('invalid Skill check input projection')
    state={};expanded=[]
    for pattern in inputs or []:
        if pattern=='@model_reference_paths':
            if (Path(root)/'.git').exists() and (Path(root)/'MODEL/LATEST_MODEL.md').is_file():
                if check['skill']!='SKILLS/validation/SKILL.md':raise RoutingError('model reference preparation requires selected Validation ownership')
                try:from tools.model_reference_ownership_audit import sparse_paths,prepare_sparse_recovery
                except ModuleNotFoundError:from model_reference_ownership_audit import sparse_paths,prepare_sparse_recovery
                if '_validation_reference_paths' not in context:
                    prepare_sparse_recovery(root)
                    context['_validation_reference_paths']=[p.lstrip('/') for p in sparse_paths(root)]
                expanded.extend(context['_validation_reference_paths'])
            else:state[pattern]='ABSENT_AUTHORITY'
        else:expanded.append(pattern)
    for pattern in expanded:
        if pattern=='@terminal_model_lifecycle':
            terminal=context.get('terminal_manifest','')
            if terminal and _repo_file(root,terminal).is_file():
                package=json.loads(_repo_file(root,terminal).read_text(encoding='utf8'))
                state[pattern]={k:package.get(k) for k in ['task_id','base_commit','authorized_input_blob','status','model_lifecycle','model_lifecycle_terminal_scope']}
                for row in package.get('model_lifecycle',{}).get('evidence_inventory',[]):
                    path=_repo_file(root,row['path']);state[row['path']]={'sha256':_digest(path),'hash_mode':'UTF8_LF'}
            else:state[pattern]='MISSING'
            continue
        if pattern=='@rollback_manifest':
            terminal=context.get('terminal_manifest','')
            if terminal and _repo_file(root,terminal).is_file():
                package=json.loads(_repo_file(root,terminal).read_text(encoding='utf8'))
                pattern=package.get('backup_manifest','')
            else:pattern=''
            if not pattern:state['@rollback_manifest']='MISSING';continue
        if pattern=='@mutation_paths':
            result=subprocess.run(['git','diff','--name-only',metadata.get('dispatch_base_commit',''),'--'],cwd=root,capture_output=True,text=True,encoding='utf8')
            paths=set(result.stdout.splitlines()) if result.returncode==0 else set()
            paths.update(_entries(metadata.get('scope_paths')))
            rule=policy.get('action_owner_routing',{})
            paths.update(rule.get('implicit_lifecycle_paths',[]))
            suffixes=rule.get('generated_task_suffixes',[])
            generated={'RESULTS/'+metadata.get('task_id','')+s for s in suffixes}
            state[pattern]=sorted(paths-generated);continue
        if pattern.startswith('@'):raise RoutingError('unknown Skill check input projection')
        _repo_file(root,pattern.replace('*','X').replace('?','X'))
        if not any(c in pattern for c in '*?['):
            paths=[Path(root)/pattern]
        elif (Path(root)/'.git').exists():
            if '_path_inventory' not in context:
                context['_path_inventory']=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=root).decode('utf8').split('\0')
            paths=sorted(Path(root)/p for p in set(context['_path_inventory']) if p and input_path_matches(p,pattern))
        else:
            search=pattern+'/*' if pattern.endswith('/**') else pattern
            paths=sorted(p for p in Path(root).glob(search) if (p.is_file() or p.is_symlink()) and '__pycache__' not in p.parts)
        if not paths:state[pattern]={'presence':'ABSENT'}
        for path in paths:
            relative=path.relative_to(root).as_posix();_repo_file(root,relative)
            link=os.readlink(path) if path.is_symlink() else None
            if not path.is_file():state[relative]={'presence':'DANGLING' if link else 'ABSENT','link':link};continue
            raw=path.read_bytes()
            try:raw.decode('utf8');text=b'\0' not in raw
            except UnicodeDecodeError:text=False
            if text:raw=raw.replace(b'\r\n',b'\n')
            state[relative]={'sha256':hashlib.sha256(raw).hexdigest(),'hash_mode':'UTF8_LF' if text else 'RAW_BYTES','link':link}
    payload={'task_id':metadata['task_id'],'input_blob':context['input_blob'],'base_commit':metadata.get('dispatch_base_commit'),
             'status':context['status'],'skill':check['skill'],'skill_semantics_sha256':skill_semantics_hash(root,check['skill']),
             'check_sha256':_canonical_hash(check),'argv':check['argv'],
             'source_hashes':{p:_digest(_repo_file(root,p)) for p in check.get('sources',[])},
             'inputs':state,'environment':{'python':list(sys.version_info[:2]),'implementation':sys.implementation.name,'os':os.name}}
    return {'sha256':_canonical_hash(payload),'checked_state_identity':_canonical_hash(state),'payload':payload,
            'reusable':inputs is not None and not check.get('fresh_required',False)}


def _compiled_task_metadata(root, metadata, input_blob, terminal_manifest='', *, manifest=None, verify_checks=True):
    """Only a verified plan may derive fields absent from the exact thin input."""
    if metadata.get('intent_schema') != 'EXECUTION_INTENT_V1': return metadata
    try:
        from tools.execution_planner import load_task_manifest, verify_package
    except ModuleNotFoundError:
        from execution_planner import load_task_manifest, verify_package
    if manifest is None:
        manifest = load_task_manifest(_repo_file(root, terminal_manifest))
    if not metadata.get('execution_plan_blob'):
        # Thin input owns immutable intent, while the verified current pointer
        # owns published plan transport. Public terminal CLI consumes both.
        pointer = load_task_manifest(_repo_file(root,'CENTRAL/ACTIVE_JOB_CONTRACT.json'))
        owner = pointer.get('current_task',{})
        if (pointer.get('task_id') != metadata.get('task_id')
                or owner.get('task_id') != metadata.get('task_id')
                or owner.get('input_blob') != input_blob
                or pointer.get('base_commit') != metadata.get('dispatch_base_commit')
                or owner.get('dispatch_base_commit') != metadata.get('dispatch_base_commit')):
            raise RoutingError('thin terminal CLI canonical pointer identity mismatch')
        _verify_checkpoint_authority(root,pointer)
        proof = {k:v for k,v in owner.items() if k == 'dispatch_lock_commit'
                 or k.startswith(('execution_plan_','planner_','executor_handoff_','retry_journal_',
                                  'bounded_repair_','terminal_text_identity_','w14_'))}
        if (pointer.get('schema_version') == 3 and pointer.get('status') in {'BLOCKED','FAILED'}
                and manifest.get('user_pause_blocked',{}).get('thin_caller_repair')):
            if owner.get('status') != pointer['status'] or manifest.get('status') != pointer['status']:
                raise RoutingError('thin paused caller canonical status mismatch')
            if 'research_baseline_authorizations' not in owner:
                raise RoutingError('thin paused caller canonical authorization missing')
            proof['research_baseline_authorizations'] = owner['research_baseline_authorizations']
        if any(k in metadata and metadata[k] != v for k,v in proof.items()):
            raise RoutingError('thin terminal CLI conflicting current transport proof')
        metadata = {**proof,**metadata}
    _, compiled = verify_package(root, manifest, metadata={**metadata, 'input_blob': input_blob},
        verify_checks=verify_checks, return_compiled_metadata=True)
    return compiled


def verify_terminal_repair_review(root, manifest, metadata):
    """Exact consumed BLOCKED exception retains the original audit and all pins."""
    if (manifest.get('schema_version')!=3 or manifest.get('status')!='BLOCKED'
            or metadata.get('intent_schema')!='EXECUTION_INTENT_V1'
            or manifest.get('terminal_repair_proof',{}).get('schema')!='TERMINAL_REPAIR_PROOF_V1'
            or metadata.get('task_id')!=manifest.get('task_id')
            or metadata.get('input_blob')!=manifest.get('authorized_input_blob')
            or metadata.get('dispatch_base_commit')!=manifest.get('base_commit')):
        raise RoutingError('terminal repair exact BLOCKED caller identity mismatch')
    # Authority/proof/native-review verification precedes the original audit.
    compiled=_compiled_task_metadata(root,metadata,metadata['input_blob'],manifest=manifest,verify_checks=False)
    try:from tools.jev_checkpoints import audit_manifest,load_jev_policy
    except ModuleNotFoundError:from jev_checkpoints import audit_manifest,load_jev_policy
    load_jev_policy(_repo_file(root,'CENTRAL/SKILL_ROUTING_POLICY.json'))
    audit_manifest(manifest,root=root)
    bindings={}
    for review in (manifest['terminal_path_review'],manifest['terminal_repair_review']):
        for p,pin in review['source_bindings'].items():
            if p in bindings and bindings[p]!=pin:raise RoutingError('terminal repair conflicting source reviews')
            source=_repo_file(root,p)
            if not source.is_file() or source.is_symlink() or not isinstance(pin,dict):
                raise RoutingError('terminal repair review source missing')
            raw=source.read_bytes()
            if pin.get('hash_mode')=='UTF8_LF':raw=raw.replace(b'\r\n',b'\n')
            elif pin.get('hash_mode')!='RAW_BYTES':raise RoutingError('terminal repair review hash mode invalid')
            if hashlib.sha256(raw).hexdigest()!=pin.get('sha256'):
                raise RoutingError('terminal repair review source changed: '+p)
            bindings[p]=pin
    changed=set(subprocess.check_output(['git','diff','--name-only',manifest['base_commit'],'--'],cwd=root,text=True).splitlines())
    changed.update(subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=root,text=True).splitlines())
    transport={'CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json','CENTRAL/CURRENT_STATUS.md',
        'CENTRAL/ARCHITECTURE_REVIEW_STATE.json','RESULTS/'+manifest['task_id']+'.json'}
    if changed-transport-set(bindings):raise RoutingError('terminal repair review omitted task source/authority effects')
    return compiled


def _verified_skill_metadata(root, metadata, input_blob, terminal_manifest='', *, manifest=None, verify_checks=True):
    """Bind immutable input first, then accept only verified plan derivations."""
    derived = ('scope_paths', 'task_actions', 'use_skills', 'required_skills')
    thin = metadata.get('intent_schema') == 'EXECUTION_INTENT_V1'
    authority_view = {k:v for k,v in metadata.items() if not thin or k not in derived}
    verify_dispatch_metadata(root, authority_view, input_blob)
    compiled = _compiled_task_metadata(root, metadata, input_blob, terminal_manifest,
                                       manifest=manifest, verify_checks=verify_checks)
    if thin:
        for key in derived:
            if key not in metadata or metadata[key] == compiled.get(key): continue
            # Canonical pointers carry the published plan's scope; the verified
            # terminal compiler additionally includes authorized repair paths.
            if key == 'scope_paths':
                try:
                    from tools.execution_planner import load_task_manifest, resolve_task_plan
                except ModuleNotFoundError:
                    from execution_planner import load_task_manifest, resolve_task_plan
                package = manifest
                if package is None:
                    package = load_task_manifest(_repo_file(root, terminal_manifest))
                plan_scope = ', '.join(resolve_task_plan(root, package, compiled)['scope_paths'])
                if metadata[key] == plan_scope: continue
            raise RoutingError('dispatch metadata mismatch: ' + key)
    return compiled


def execute_skill_checks(root, metadata, policy, *, input_blob, status, evidence, terminal_manifest='', changed_paths=(), prior_completion=None):
    """Execute only commands defined by selected canonical Skills, without a shell."""
    metadata={**metadata,'terminal_status':status}
    metadata = _verified_skill_metadata(root, metadata, input_blob, terminal_manifest, verify_checks=False)
    checks = selected_check_commands(root, metadata, policy, changed_paths=changed_paths)
    context = {'repo': str(root), 'task_id': metadata['task_id'], 'status': status,
               'evidence': evidence, 'base': metadata.get('dispatch_base_commit', ''),
               'terminal_manifest': terminal_manifest,'input_blob':input_blob}
    binding={'task_id':metadata['task_id'],'input_blob':input_blob,'base_commit':metadata.get('dispatch_base_commit'),'status':status,
             'major':metadata['task_class'] in policy.get('major_task_classes',[])}
    prior=prior_completion if isinstance(prior_completion,dict) and all(prior_completion.get(k)==v for k,v in binding.items()) else {}
    receipts = []
    for relative in completion_project_skills(root, metadata, policy, changed_paths=changed_paths):
        if relative == 'SKILLS/validation/SKILL.md':
            try:
                from tools.model_reference_ownership_audit import prepare_sparse_recovery
            except ModuleNotFoundError:
                from model_reference_ownership_audit import prepare_sparse_recovery
            prepare_sparse_recovery(root)
        records = []
        for check in [x for x in checks if x['skill'] == relative]:
            fingerprint=check_input_fingerprint(root,metadata,policy,check,context)
            candidates=[c for r in prior.get('receipts',[]) if r.get('skill')==relative for c in r.get('checks',[]) if c.get('id')==check['id']]
            old=candidates[0] if len(candidates)==1 else {}
            if (fingerprint['reusable'] and old.get('input_fingerprint')==fingerprint and type(old.get('exit_code')) is int and old['exit_code']==0
                and old.get('argv')==check['argv'] and old.get('source_hashes')==fingerprint['payload']['source_hashes']
                and re.fullmatch('[0-9a-f]{64}',old.get('output_sha256',''))):
                records.append({**old,'execution':'REUSE_PRIOR_PASS'})
                print(check['id']+': REUSE_PRIOR_PASS',file=sys.stderr);continue
            argv = [x.format(**context) for x in check['argv']]
            if argv[0] == 'python': argv[0] = sys.executable
            result = subprocess.run(argv, cwd=root, capture_output=True, text=True, encoding='utf-8', errors='replace')
            output = result.stdout + result.stderr
            print(check['id'] + ': ' + ('PASS' if result.returncode == 0 else 'FAIL'), file=sys.stderr)
            if result.returncode: print(output[-6000:], file=sys.stderr)
            records.append({'id': check['id'], 'argv': check['argv'], 'exit_code': result.returncode,
                            'output_sha256': hashlib.sha256(output.encode()).hexdigest(),
                            'source_hashes': {p: _digest(_repo_file(root, p)) for p in check.get('sources', [])},
                            'input_fingerprint':fingerprint,'execution':'EXECUTED'})
        receipts.append({'skill': relative, 'skill_sha256': _digest(_repo_file(root, relative)),
                         'skill_semantics_sha256':skill_semantics_hash(root,relative),
                         'checks': records, 'observations':next((r.get('observations',[]) for r in prior.get('receipts',[]) if r.get('skill')==relative),[])})
    return {**binding,'receipts': receipts,'supporting_methods':prior.get('supporting_methods',[])}


def selected_supporting_methods(metadata, policy):
    route=metadata.get('skill_route_override',metadata['task_class'])
    if route not in policy['task_classes']:raise RoutingError('unknown supporting method route')
    tokens=policy['task_classes'][route]+_entries(metadata.get('required_skills'))+_entries(metadata.get('use_skills'))+_entries(metadata.get('additional_skills'))
    return list(dict.fromkeys(t for t in tokens if t.startswith('global:') and not _project_tokens([t],policy)))


def verify_skill_completion(root, metadata, policy, manifest, *, input_blob, status, changed_paths=(), allow_invalidated=False):
    if manifest.get('preplan_abort'):
        if status != 'BLOCKED' or input_blob != manifest.get('authorized_input_blob'):
            raise RoutingError('pre-plan terminal identity mismatch')
        try: from tools.job_controller import verify_preplan_abort
        except ModuleNotFoundError: from job_controller import verify_preplan_abort
        return verify_preplan_abort(root, manifest, metadata)
    metadata={**metadata,'terminal_status':status}
    metadata = _verified_skill_metadata(root, metadata, input_blob, manifest=manifest)
    completion = manifest.get('skill_completion')
    if not isinstance(completion, dict): raise RoutingError('selected skill completion receipt missing')
    binding = {'task_id': metadata['task_id'], 'input_blob': input_blob,
               'base_commit': metadata.get('dispatch_base_commit'), 'status': status,
               'major': metadata['task_class'] in policy.get('major_task_classes', [])}
    if any(completion.get(k) != v for k, v in binding.items()): raise RoutingError('skill receipt binding mismatch')
    if any(manifest.get(k) != v for k,v in [('task_id', metadata['task_id']), ('authorized_input_blob', input_blob),
                                           ('base_commit', binding['base_commit']), ('status', status)]):
        raise RoutingError('terminal/skill receipt binding mismatch')
    supporting=selected_supporting_methods(metadata,policy)
    method_receipts=completion.get('supporting_methods',[])
    if len(method_receipts)!=len(supporting) or {r.get('skill') for r in method_receipts}!=set(supporting):
        raise RoutingError('supporting skill receipt set mismatch')
    for receipt in method_receipts:
        if receipt.get('status')!='PASS' or not receipt.get('detail'):raise RoutingError('supporting skill completion missing')
        if not re.fullmatch('[0-9a-f]{64}',receipt.get('source_sha256','')):raise RoutingError('supporting skill source receipt missing')
        name=receipt['skill'].removeprefix('global:')
        if not name or any(c in name for c in '/\\'):raise RoutingError('invalid supporting skill')
        source=root/'SKILLS'/name/'SKILL.md'
        if not source.is_file():source=_global_root(None)/name/'SKILL.md'
        # CI verifies the committed source fingerprint; the native executor also
        # verifies installed bytes whenever the selected method is available.
        if source.is_file() and receipt['source_sha256']!=_digest(source):raise RoutingError('supporting skill source hash stale')
        if receipt.get('evidence_sha256')!=_digest(_repo_file(root,receipt.get('evidence_path'))):raise RoutingError('supporting skill evidence hash stale')
    required = completion_project_skills(root, metadata, policy, changed_paths=changed_paths)
    declared = _project_tokens(_entries(metadata.get('use_skills')),policy)
    if set(required) != set(declared): raise RoutingError('changed-owner required skill omitted/irrelevant')
    receipts = completion.get('receipts', [])
    if not isinstance(receipts, list) or len(receipts) != len(required) or {r.get('skill') for r in receipts} != set(required):
        raise RoutingError('selected skill receipt set mismatch')
    expected = selected_check_commands(root, metadata, policy, changed_paths=changed_paths)
    invalidated=[]
    context={'repo':str(root),'task_id':metadata['task_id'],'input_blob':input_blob,'status':status,'base':binding['base_commit'],
             'evidence':manifest.get('terminal_evidence',''),'terminal_manifest':manifest.get('terminal_manifest','')}
    # A committed pointer is the exact package path for CI/terminal checks.
    pointer=root/'CENTRAL/ACTIVE_JOB_CONTRACT.json'
    if pointer.is_file():
        owner=json.loads(pointer.read_text(encoding='utf8'))
        if owner.get('task_id')==metadata['task_id']:context['terminal_manifest']=owner.get('terminal_manifest','')
    for receipt in receipts:
        relative = receipt['skill']
        skill_stale=receipt.get('skill_sha256') != _digest(_repo_file(root, relative))
        if skill_stale and not allow_invalidated:raise RoutingError('skill receipt hash stale')
        if (skill_stale and load_skill_procedure(root,relative).get('manual_checks') and
            receipt.get('skill_semantics_sha256')!=skill_semantics_hash(root,relative)):
            raise RoutingError('changed Skill semantics require fresh local manual evidence')
        want = [c for c in expected if c['skill'] == relative]
        records = receipt.get('checks', [])
        if len(records)!=len({c.get('id') for c in records}) or set(c.get('id') for c in records)-set(c['id'] for c in want):
            raise RoutingError('skill check receipt set mismatch')
        if not allow_invalidated and (len(records)!=len(want) or {c.get('id') for c in records}!={c['id'] for c in want}):
            raise RoutingError('skill check receipt set mismatch')
        for check in want:
            record=next((c for c in records if c['id']==check['id']),{})
            hashes = {p: _digest(_repo_file(root, p)) for p in check.get('sources', [])}
            fingerprint=check_input_fingerprint(root,metadata,policy,check,context)
            reason=('skill check command mismatch' if record.get('argv')!=check['argv'] else
                    'skill check source hash stale' if record.get('source_hashes')!=hashes else
                    'skill check fingerprint stale/missing' if record.get('input_fingerprint')!=fingerprint else
                    'skill closure check failed/missing' if type(record.get('exit_code')) is not int or record['exit_code']!=0 else
                    'skill check output receipt missing' if not re.fullmatch('[0-9a-f]{64}',record.get('output_sha256','')) else '')
            if reason:
                if not allow_invalidated:raise RoutingError(reason)
                invalidated.append({'skill':relative,'id':check['id'],'reason':reason})
        manual = load_skill_procedure(root, relative).get('manual_checks', [])
        observations = receipt.get('observations', [])
        if len(observations) != len(manual) or {x.get('id') for x in observations} != set(manual):
            raise RoutingError('skill manual receipt missing/duplicate')
        for observation in observations:
            if observation.get('status') != 'PASS': raise RoutingError('skill manual closure check not complete')
            if not observation.get('detail'): raise RoutingError('skill manual evidence detail missing')
            if observation.get('evidence_sha256') != _digest(_repo_file(root, observation.get('evidence_path'))):
                raise RoutingError('skill manual evidence hash stale')
    return {'status': 'PASS', 'selected_skills': required, 'major': binding['major'],'invalidated_checks':invalidated}


def evaluate_architecture_gate(
    state: dict[str, Any], roadmap_phase: str, task_class: str, now: datetime, task_id: str | None = None,
    policy: dict[str, Any] | None = None,
) -> ArchitectureGate:
    review = (policy or {"architecture_review": {"calendar_days": 7, "qualifying_dispatches": 50}})["architecture_review"]
    if task_class == "architecture_review":
        return ArchitectureGate(False, False, [], 0)

    reasons: list[str] = []
    last_review = _parse_time(state["last_architecture_review_at"])
    if last_review is None:
        reasons.append("unreviewed_baseline")
    elif now.astimezone(timezone.utc) - last_review >= timedelta(days=review["calendar_days"]):
        reasons.append("calendar_age")

    counted = set(state["counted_task_ids_since_review"])
    prospective_count = state["qualifying_dispatch_count_since_review"]
    if not task_id or task_id not in counted:
        prospective_count += 1
    if prospective_count >= review["qualifying_dispatches"]:
        reasons.append("dispatch_count")

    last_phase = state["last_reviewed_roadmap_phase"]
    if last_phase is not None and last_phase != roadmap_phase:
        reasons.append("roadmap_phase")

    return ArchitectureGate(False, bool(reasons), reasons, 0)


def describe_review_completion(
    state: dict[str, Any], metadata: dict[str, str], terminal_status: str, roadmap_phase: str, now: datetime,
    policy: dict[str, Any] | None = None,
) -> dict[str, Any]:
    review = (policy or {"architecture_review": {"review_mode": "review_only", "next_job_plan_policy": "separate_dispatch_with_user_authorization"}})["architecture_review"]
    return {
        "mode": review["review_mode"],
        "terminal_status": terminal_status,
        "task_id": metadata.get("task_id"),
        "roadmap_phase": roadmap_phase,
        "automatic_refactor_actions": [],
        "next_job_plan_policy": review["next_job_plan_policy"],
        "completed_at": _format_time(now),
    }


def apply_terminal_transition(
    state: dict[str, Any], metadata: dict[str, str], terminal_status: str, roadmap_phase: str, now: datetime,
    policy: dict[str, Any] | None = None, due_reasons: list[str] | None = None,
) -> dict[str, Any]:
    task_id = metadata.get("task_id")
    if not task_id:
        raise RoutingError("terminal transition requires task_id")
    task_class = metadata.get("task_class")
    # A governance boundary may include and bind its required read-only review.
    # Its recorded pre-lock triggers are then consumed by that same completed review.
    if (terminal_status == "COMPLETE" and state["last_architecture_review_task_id"] == task_id
        and state["last_architecture_review_main_sha"]
        and state["last_reviewed_roadmap_phase"] == roadmap_phase
        and state["qualifying_dispatch_count_since_review"] == 0
        and state["counted_task_ids_since_review"] == []):
        return state
    if task_class == "architecture_review" and terminal_status == "COMPLETE":
        if (
            state["last_architecture_review_task_id"] == task_id
            and state["qualifying_dispatch_count_since_review"] == 0
            and state["counted_task_ids_since_review"] == []
            and state["last_architecture_review_main_sha"]
        ):
            return state
        state["last_architecture_review_at"] = _format_time(now)
        state["qualifying_dispatch_count_since_review"] = 0
        state["counted_task_ids_since_review"] = []
        state["last_reviewed_roadmap_phase"] = roadmap_phase
        state["last_architecture_review_task_id"] = task_id
        state["last_architecture_review_main_sha"] = None
        state["architecture_review_due"] = False
        state["architecture_review_due_reasons"] = []
        state["architecture_review_due_at"] = None
        return state

    counted = list(state["counted_task_ids_since_review"])
    if task_id not in counted:
        counted.append(task_id)
        state["counted_task_ids_since_review"] = counted
        state["qualifying_dispatch_count_since_review"] = len(counted)
    if due_reasons:
        prior = set(state["architecture_review_due_reasons"])
        updated_reasons = prior | set(due_reasons)
        if not state["architecture_review_due"] or updated_reasons != prior:
            state["architecture_review_due_reasons"] = sorted(updated_reasons)
            state["architecture_review_due"] = True
            state["architecture_review_due_at"] = _format_time(now)
    return state


def bind_review_main_sha(state: dict[str, Any], task_id: str, main_sha: str) -> dict[str, Any]:
    if state["last_architecture_review_task_id"] != task_id:
        raise RoutingError("review SHA can only bind the recorded completed review")
    if len(main_sha) != 40:
        raise RoutingError("review main SHA must be a full 40-character SHA")
    state["last_architecture_review_main_sha"] = main_sha
    return state


def _global_root(argument: str | None) -> Path:
    if argument:
        return Path(argument)
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "skills"


def _command_resolve(args: argparse.Namespace) -> dict[str, Any]:
    policy = load_policy(Path(args.policy))
    metadata = read_metadata(Path(args.input))
    state = load_state(Path(args.state))
    now = _parse_time(args.now) or datetime.now(timezone.utc)
    if args.roadmap:
        validate_roadmap_phase(Path(args.roadmap), metadata["mainline_job"])
    chain = resolve_skill_chain(metadata, policy, Path(args.project_root), _global_root(args.global_skills_root))
    gate = evaluate_architecture_gate(
        state, metadata["mainline_job"], metadata["task_class"], now, metadata.get("task_id"), policy
    )
    return {
        "task_class": metadata["task_class"],
        "resolved_skill_chain": [item.record for item in chain],
        "resolved_skill_sources": [asdict(item) for item in chain],
        "governance_stage_bundle": policy.get("governance_skill_bundles", {}).get(metadata["task_class"], []),
        "architecture_review_gate": asdict(gate),
    }


def _command_terminal(args: argparse.Namespace) -> dict[str, Any]:
    policy = load_policy(Path(args.policy))
    state_path = Path(args.state)
    state = load_state(state_path)
    metadata = read_metadata(Path(args.input))
    now = _parse_time(args.now) or datetime.now(timezone.utc)
    due_reasons = [reason for reason in (args.due_reasons or "").split(",") if reason]
    updated = apply_terminal_transition(state, metadata, args.status, metadata["mainline_job"], now, policy, due_reasons)
    write_state(state_path, updated)
    return {
        "review_completed": metadata.get("task_class") == "architecture_review" and args.status == "COMPLETE",
        "review_completion": describe_review_completion(updated, metadata, args.status, metadata["mainline_job"], now, policy),
    }


def _command_bind_review_sha(args: argparse.Namespace) -> dict[str, Any]:
    state_path = Path(args.state)
    state = bind_review_main_sha(load_state(state_path), args.task_id, args.main_sha)
    write_state(state_path, state)
    return {"bound": True, "task_id": args.task_id, "main_sha": args.main_sha}


def verify_running_checkpoint(root, pointer):
    """Verify nonterminal authority without claiming selected-Skill completion.

    ACTIVE is the Job pointer's truthful lifecycle; RUNNING is the acquired
    task's lifecycle. Terminal package checks remain in the terminal path.
    """
    root = Path(root).resolve()
    metadata = pointer.get('current_task', {})
    if (pointer.get('status') != 'ACTIVE' or metadata.get('status') != 'RUNNING'
            or not pointer.get('task_id') or metadata.get('task_id') != pointer['task_id']
            or metadata.get('dispatch_base_commit') != pointer.get('base_commit')):
        raise RoutingError('RUNNING checkpoint task/status/base identity mismatch')
    return {**_verify_checkpoint_authority(root,pointer),'mode':'RUNNING_CHECKPOINT'}


def _verify_checkpoint_authority(root, pointer):
    """Shared original-lock/intent/plan identity; never certify terminal completion."""
    root=Path(root).resolve();metadata=pointer.get('current_task',{})
    if (not pointer.get('task_id') or metadata.get('task_id')!=pointer['task_id']
            or metadata.get('dispatch_base_commit')!=pointer.get('base_commit')):
        raise RoutingError('checkpoint task/base identity mismatch')
    if metadata.get('intent_schema') != 'EXECUTION_INTENT_V1':
        raise RoutingError('RUNNING checkpoint requires exact execution-plan authority')
    for field in ('input_blob', 'dispatch_lock_commit', 'execution_plan_blob', 'execution_plan_dispatch_commit'):
        if not re.fullmatch('[0-9a-f]{40}', metadata.get(field, '')):
            raise RoutingError('RUNNING checkpoint exact authority missing: ' + field)
    if metadata.get('dispatch_input_blob') != metadata['input_blob']:
        raise RoutingError('RUNNING checkpoint dispatch input identity mismatch')
    path = metadata.get('execution_plan_path')
    if path != 'TEMPORARY/' + pointer['task_id'] + '/execution-plan.json':
        raise RoutingError('RUNNING checkpoint execution-plan path mismatch')

    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.PIPE).decode('utf8').strip()

    def state_at(commit):
        text = git('show', commit + ':CENTRAL/CODEX_JOB_STATE.md')
        # Historical same-lock amendments have blank-separated state fields.
        # Input headers remain contiguous; state ownership covers the full file.
        return _parse_metadata('\n'.join(line for line in text.splitlines()
                              if re.match(r'^[a-z_0-9]+:', line)))

    original_text = git('cat-file', 'blob', metadata['input_blob']) + '\n'
    original = _parse_metadata(original_text)
    if any(metadata.get(key) != value for key, value in original.items() if key != 'status'):
        raise RoutingError('RUNNING checkpoint differs from exact dispatch input')
    publication = metadata['execution_plan_dispatch_commit']
    published = state_at(publication)
    if (published.get('status') != 'RUNNING' or published.get('task_id') != pointer['task_id']
            or published.get('running_main_base') != pointer['base_commit']
            or published.get('running_input_blob') != metadata['input_blob']
            or published.get('executor_thread_id') != metadata.get('executor_thread_id')):
        raise RoutingError('RUNNING checkpoint publication identity mismatch')
    for field in ('execution_plan_path', 'execution_plan_blob', 'execution_plan_version', 'execution_plan_sha256'):
        if not metadata.get(field) or metadata[field] != published.get(field):
            raise RoutingError('RUNNING checkpoint publication plan mismatch: ' + field)
    if (git('rev-parse', publication + ':' + path) != metadata['execution_plan_blob']
            or git('rev-parse', publication + ':CENTRAL/CODEX_INPUT.md') != metadata['input_blob']):
        raise RoutingError('RUNNING checkpoint exact published object mismatch')
    lock = state_at(metadata['dispatch_lock_commit'])
    identity = ('task_id', 'task_class', 'target_repo', 'target_branch', 'executor_thread_id', 'execution_checkout')
    if lock.get('status') != 'RUNNING' or any(lock.get(key) != metadata.get(key) for key in identity):
        raise RoutingError('RUNNING checkpoint original lock identity mismatch')
    if (lock.get('running_input_blob') != metadata['input_blob']
            or lock.get('running_main_base') != pointer['base_commit']):
        # An explicitly published same-lock rebind is an exact reference, not
        # an executor-authored replacement input or a second acquisition.
        rebind = metadata.get('planner_rebind_commit', '')
        if not re.fullmatch('[0-9a-f]{40}', rebind):
            raise RoutingError('RUNNING checkpoint lacks exact original-lock rebind')
        rebound = state_at(rebind)
        if (rebound.get('status') != 'RUNNING'
                or any(rebound.get(key) != metadata.get(key) for key in identity)
                or rebound.get('running_input_blob') != metadata['input_blob']
                or rebound.get('running_main_base') != pointer['base_commit']
                or (rebound.get('planner_repair_original_lock_commit') != metadata['dispatch_lock_commit']
                    and rebound.get('planner_bootstrap_repair_original_lock_commit') != metadata['dispatch_lock_commit'])
                or git('rev-parse', rebind + ':CENTRAL/CODEX_INPUT.md') != metadata['input_blob']):
            raise RoutingError('RUNNING checkpoint original-lock rebind mismatch')
        if rebound.get('planner_bootstrap_repair_original_lock_commit'):
            _verify_bootstrap_rebind(root, metadata, lock, rebound, rebind, git)
    try:
        from tools import execution_planner as planner
    except ModuleNotFoundError:
        import execution_planner as planner
    plan = json.loads(git('cat-file', 'blob', metadata['execution_plan_blob']))
    planner.verify_plan(plan)
    planner.compiled_metadata(metadata, plan, root=root)
    if (str(plan['version']) != metadata['execution_plan_version']
            or plan['plan_sha256'] != metadata['execution_plan_sha256']):
        raise RoutingError('RUNNING checkpoint plan version/hash mismatch')
    intent = planner.validate_intent({**original, 'input_blob': metadata['input_blob']},
                                     planner.extract_intent(original_text))
    if (plan['binding']['intent_sha256'] != planner.digest(intent)
            or any(plan[field] != intent[field] for field in ('goal', 'priorities', 'authority_envelope',
                         'hard_boundaries', 'reserved_decisions', 'dynamic_branches'))
            or plan['terminal_plan']['acceptance'] != intent['acceptance']):
        raise RoutingError('RUNNING checkpoint plan differs from original intent')
    return {'status': 'PASS', 'mode': 'EXACT_TASK_AUTHORITY', 'task_id': pointer['task_id'],
            'input_blob': metadata['input_blob'], 'base_commit': pointer['base_commit'],
            'dispatch_lock_commit': metadata['dispatch_lock_commit'],
            'execution_plan_blob': metadata['execution_plan_blob'], 'plan_version': plan['version'],
            'terminal_completion_verified': False}


def _verify_bootstrap_rebind(root, metadata, lock, rebound, rebind, git):
    """Recover the exact consumed grant; a matching label alone grants nothing."""
    try:
        from tools.job_controller import _decision_json
    except ModuleNotFoundError:
        from job_controller import _decision_json
    prefix = 'planner_bootstrap_repair_'
    if any(metadata.get(key) != value for key,value in rebound.items() if key.startswith(prefix)):
        raise RoutingError('bootstrap rebind canonical consumed proof drift')
    path = 'DATA/Download/'+metadata['task_id']+'/initial-plan-bootstrap-repair-authorization.json'
    publication = rebound.get(prefix+'grant_publication_commit', '')
    if not re.fullmatch('[0-9a-f]{40}', publication) or rebound.get(prefix+'grant') != path:
        raise RoutingError('bootstrap rebind exact grant pointer missing')
    original_blob = git('rev-parse', publication+':'+path)
    grant = _decision_json(git('cat-file', 'blob', original_blob))
    consumed_blob = git('rev-parse', rebind+':'+path)
    consumed = _decision_json(git('cat-file', 'blob', consumed_blob))
    receipt = consumed.get('consumption', {})
    if ({k:v for k,v in consumed.items() if k != 'consumption'} != grant
            or 'consumption' in grant or receipt.get('count') != 1
            or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_PLANNER_BLOCKER_REPAIR'
            or grant.get('task_id') != metadata['task_id']
            or grant.get('original_lock_commit') != metadata['dispatch_lock_commit']
            or grant.get('current_input_blob') != lock.get('running_input_blob')
            or grant.get('running_main_base') != lock.get('running_main_base')
            or grant.get('executor_thread_id') != metadata['executor_thread_id']
            or grant.get('execution_checkout') != metadata['execution_checkout']
            or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
            or grant.get('one_time_pre_plan_repair', {}).get('max_consumptions') != 1
            or rebound.get(prefix+'grant_consumed') != 'true'
            or rebound.get(prefix+'grant_blob') != consumed_blob
            or rebound.get(prefix+'original_authorization_blob') != original_blob
            or receipt.get('original_authorization_blob') != original_blob
            or receipt.get('prior_base') != lock.get('running_main_base')
            or receipt.get('prior_input_blob') != lock.get('running_input_blob')
            or receipt.get('repair_commit') != metadata['dispatch_base_commit']
            or receipt.get('focused_exit_code') != 0
            or receipt.get('directly_invalidated_planner_regressions_exit_code') != 0):
        raise RoutingError('bootstrap rebind consumed authority mismatch')
    checkpoint = receipt['repair_commit']
    allowed = grant['one_time_pre_plan_repair']['allowed_main_paths']
    if (allowed != ['tools/execution_planner.py', 'tests/test_execution_planner.py']
            or git('rev-parse', checkpoint+'^') != grant['running_main_base']
            or set(git('diff', '--name-only', checkpoint+'^', checkpoint).splitlines()) != set(allowed)):
        raise RoutingError('bootstrap rebind source checkpoint exceeded exact grant')
    before = _parse_metadata(git('cat-file', 'blob', grant['current_input_blob']))
    after = _parse_metadata(git('cat-file', 'blob', metadata['input_blob']))
    if {k:v for k,v in before.items() if k != 'dispatch_base_commit'} != {k:v for k,v in after.items() if k != 'dispatch_base_commit'}:
        raise RoutingError('bootstrap rebind changed original task intent')
    prior_text = git('cat-file', 'blob', grant['current_input_blob'])
    new_text = git('cat-file', 'blob', metadata['input_blob'])
    normalized = re.sub(r'^dispatch_base_commit:.*$', 'dispatch_base_commit: '+metadata['dispatch_base_commit'], prior_text, flags=re.M)
    if normalized != new_text:
        raise RoutingError('bootstrap rebind changed original intent body')


def _prepare_ci_dispatch_cache(root, metadata, *, required=False):
    """Prepare only a missing control cache; receipt validators still own truth."""
    consumed=metadata.get('bounded_repair_consumption_commit') or any(
        metadata.get(key)=='true' for key in ('planner_bootstrap_repair_grant_consumed',
        'planner_transition_bootstrap_repair_grant_consumed','planner_transition_plan_repair_grant_consumed'))
    if not required and not consumed:
        return None
    keys = ['input_blob','dispatch_lock_commit','dispatch_base_commit']
    if metadata.get('bounded_repair_consumption_commit'): keys.append('bounded_repair_consumption_commit')
    for key in keys:
        if not re.fullmatch('[a-f0-9]{40}',metadata.get(key,'')):
            raise RoutingError('task recovery exact consumed control binding missing: '+key)
    cache='refs/remotes/origin/gpt-dispatch'; remote='refs/heads/gpt-dispatch'
    symbolic=subprocess.run(['git','symbolic-ref','--quiet',cache],cwd=root,capture_output=True)
    if symbolic.returncode!=1:
        raise RoutingError('task recovery control cache is symbolic or unreadable')
    exists=subprocess.run(['git','show-ref','--verify','--quiet',cache],cwd=root,capture_output=True)
    if exists.returncode not in (0,1):
        raise RoutingError('task recovery control cache read failed')
    try:
        def observe():
            rows=subprocess.check_output(['git','ls-remote','origin',remote],cwd=root,
                stderr=subprocess.PIPE).decode('utf8').splitlines()
            if len(rows)!=1 or not re.fullmatch('[a-f0-9]{40}\t'+re.escape(remote),rows[0]):
                raise RoutingError('task recovery exact remote control head unavailable')
            return rows[0].split('\t')[0]
        head=observe()
        if exists.returncode==0:
            cached=subprocess.check_output(['git','rev-parse','--verify',cache],cwd=root,
                stderr=subprocess.PIPE).decode('utf8').strip()
            if cached!=head:
                raise RoutingError('task recovery existing control cache conflicts with remote')
            return None
        # Exact object fetch does not move a ref. Create only after the advertised
        # head is unchanged, with native empty-old CAS so concurrent refs survive.
        subprocess.run(['git','fetch','--no-tags','--depth=2','origin',head],cwd=root,
            check=True,capture_output=True)
        if observe()!=head:
            raise RoutingError('task recovery remote control head changed')
        subprocess.run(['git','update-ref',cache,head,'0'*40],cwd=root,
            check=True,capture_output=True)
        if observe()!=head:
            raise RoutingError('task recovery remote control head changed after cache preparation')
        return head
    except subprocess.CalledProcessError as error:
        raise RoutingError('task recovery native control cache preparation failed') from error


def prepare_ci_recovery(root):
    """Materialize exact committed task receipts before selected Backup recovery.

    This is path preparation only. Selected Skills still own every validator;
    no data, authority or release decision is created here. A missing local remote
    cache may be prepared for consumed receipts; existing refs are never replaced.
    """
    root=Path(root).resolve()
    sparse=subprocess.run(['git','config','--bool','core.sparseCheckout'],cwd=root,capture_output=True,text=True)
    if sparse.returncode==1 or sparse.stdout.strip()!='true':
        return {'status':'PASS','sparse':False,'materialized_paths':[]}
    entries={}
    for row in subprocess.check_output(['git','ls-files','-s','-z'],cwd=root).split(b'\0'):
        if not row:continue
        metadata,path=row.split(b'\t',1);mode,blob,stage=metadata.decode('ascii').split()
        if stage!='0':raise RoutingError('unmerged task recovery index')
        entries[path.decode('utf8')]=(mode,blob)
    def committed(relative):
        _repo_file(root,relative)
        if relative not in entries or entries[relative][0] not in {'100644','100755'} or (root/relative).is_symlink():
            raise RoutingError('task recovery pointer is not an exact tracked JSON owner: '+str(relative))
        try:from tools.job_controller import _decision_json
        except ModuleNotFoundError:from job_controller import _decision_json
        if subprocess.check_output(['git','rev-parse','HEAD:'+relative],cwd=root,text=True).strip()!=entries[relative][1]:
            raise RoutingError('task recovery pointer index differs from committed HEAD')
        return _decision_json(subprocess.check_output(['git','cat-file','blob',entries[relative][1]],cwd=root).decode('utf8'))
    pointer=committed('CENTRAL/ACTIVE_JOB_CONTRACT.json');metadata=pointer['current_task']
    if metadata.get('status') == 'RUNNING':
        return {**verify_running_checkpoint(root, pointer), 'sparse': True, 'materialized_paths': []}
    if any(metadata.get(k)!=pointer.get(k) for k in ('task_id','status')) or metadata.get('dispatch_base_commit')!=pointer.get('base_commit'):
        raise RoutingError('committed task recovery identity mismatch')
    policy=committed('CENTRAL/SKILL_ROUTING_POLICY.json')
    path=pointer['terminal_manifest'];package=committed(path)
    if package.get('preplan_abort'):
        _prepare_ci_dispatch_cache(root, metadata, required=True)
        paths = [path, pointer['terminal_evidence'], 'CENTRAL/CURRENT_STATUS.md',
                 'CENTRAL/ACTIVE_JOB_CONTRACT.json', 'CENTRAL/MAINLINE_AUTHORIZATION.json',
                 'CENTRAL/SKILL_ROUTING_POLICY.json', 'tools/execution_planner.py']
        if any(p not in entries for p in paths): raise RoutingError('pre-plan recovery owner not committed')
        subprocess.run(['git','sparse-checkout','add','--stdin'],cwd=root,
            input='\n'.join('/'+p for p in paths)+'\n',text=True,check=True,capture_output=True)
        try: from tools.job_controller import verify_preplan_abort
        except ModuleNotFoundError: from job_controller import verify_preplan_abort
        result = verify_preplan_abort(root, package, metadata)
        return {**result, 'sparse':True, 'materialized_paths':paths}
    effects=[]
    dependencies=[]
    if metadata.get('intent_schema')=='EXECUTION_INTENT_V1':
        try:from tools import execution_planner as planner
        except ModuleNotFoundError:import execution_planner as planner
        _verify_checkpoint_authority(root,pointer)
        _prepare_ci_dispatch_cache(root,metadata)
        # Recover declared read/check/Skill closure before any full effect or
        # domain validator. HEAD/index identities are verified by the planner.
        plan=planner.resolve_task_plan(root,package,metadata)
        # Preserve strict historical one-use recovery grants before the new
        # read-only dependency closure can materialize anything.
        planner.committed_registry_reference_paths(root,plan,metadata,entries,plan['skills'])
        dependency_options={}
        if package.get('status') in {'BLOCKED','FAILED'} and package.get('user_pause_blocked',{}).get('sparse_recovery_repair'):
            dependency_options['terminal_manifest']=package
        dependencies=planner.committed_dependency_paths(root,plan,metadata,entries,plan['skills'],**dependency_options)
        if dependencies:
            subprocess.run(['git','sparse-checkout','add','--stdin'],cwd=root,
                input='\n'.join('/'+p for p in dependencies)+'\n',text=True,check=True,capture_output=True)
        metadata,effects=planner.committed_task_effect_paths(root,package,metadata,entries)
    else:
        metadata=_compiled_task_metadata(root,metadata,metadata['input_blob'],manifest=package,verify_checks=False)
    selected=completion_project_skills(root,metadata,policy)
    if set(selected)!=set(_project_tokens(_entries(metadata.get('use_skills')),policy)):
        raise RoutingError('task recovery cannot bypass selected Skill ownership')
    references=[]
    if metadata.get('intent_schema')=='EXECUTION_INTENT_V1':
        try:from tools import execution_planner as planner
        except ModuleNotFoundError:import execution_planner as planner
        plan=planner.resolve_task_plan(root,package,metadata)
        references=planner.committed_registry_reference_paths(root,plan,metadata,entries,selected)
    for key,value in [('task_id',pointer['task_id']),('status',pointer['status']),
                      ('base_commit',pointer['base_commit']),('authorized_input_blob',metadata['input_blob'])]:
        if package.get(key)!=value:raise RoutingError('task recovery receipt binding mismatch')
    folders={Path(path).parent.as_posix()} if path.startswith('DATA/derived/') else set()
    exact_files={path,*effects,*references,*dependencies}
    if '.' in folders:raise RoutingError('task recovery cannot expand the repository root')
    if 'SKILLS/backup/SKILL.md' in selected:
        backup_path=package['backup_manifest'];backup=committed(backup_path)
        if any(backup.get(k)!=v for k,v in [('task_id',pointer['task_id']),
                    ('base_commit',pointer['base_commit']),('input_blob',metadata['input_blob'])]):
            raise RoutingError('task recovery backup binding mismatch')
        if backup_path=='RESULTS/'+pointer['task_id']+'.rollback.json' and not backup.get('base_archive') and all(r.get('rollback_mode')=='PINNED_GIT' for r in backup.get('files',[])):
            exact_files.add(backup_path)
        elif backup_path.startswith('HISTORY/backup/') and len(Path(backup_path).parts)>=4:
            folders.add(Path(backup_path).parent.as_posix())
        else:raise RoutingError('task recovery backup must have an exact scoped rollback owner')
    paths=['/'+p+'/' for p in sorted(folders)]
    paths.extend('/'+p for p in sorted(exact_files))
    evidence=pointer.get('terminal_evidence')
    if evidence:
        _repo_file(root,evidence)
        if evidence not in entries:raise RoutingError('untracked terminal evidence recovery pointer')
        paths.append('/'+evidence)
    if any('\n' in p or '\r' in p for p in paths):
        raise RoutingError('task recovery requires one exact path per sparse pattern')
    subprocess.run(['git','sparse-checkout','add','--stdin'],cwd=root,
                    input='\n'.join(paths)+'\n',text=True,check=True,capture_output=True)
    if references:
        # Recheck the same committed dependency identities after materialization.
        planner.committed_registry_reference_paths(root,plan,metadata,entries,selected)
    # Preparation never supplies a completion receipt. The unchanged full
    # COMPLETE verifier now sees the exact committed physical effects.
    _compiled_task_metadata(root,metadata,metadata['input_blob'],manifest=package,verify_checks=False)
    return {'status':'PASS','sparse':True,'task_id':pointer['task_id'],
            'materialized_paths':paths,'selected_skills':selected,'terminal_completion_verified':False}


def _completion_command(args):
    root=Path(args.repo).resolve()
    policy=load_policy(root/'CENTRAL/SKILL_ROUTING_POLICY.json')
    try:
        from tools.workflow_policy_projection import verify
    except ModuleNotFoundError:
        from workflow_policy_projection import verify
    if args.command=='selection':
        metadata=read_metadata(Path(args.input))
        if args.base:
            raw=subprocess.check_output(['git','show',args.base+':CENTRAL/SKILL_ROUTING_POLICY.json'],cwd=root,text=True,encoding='utf-8')
            policy=json.loads(raw)
            if policy.get('skill_responsibility'):
                human=subprocess.check_output(['git','show',args.base+':CENTRAL/WORKSPACE_POLICY.md'],cwd=root,text=True,encoding='utf-8')
                try:
                    from tools.workflow_policy_projection import canonical_contract
                except ModuleNotFoundError:
                    from workflow_policy_projection import canonical_contract
                contract,digest=canonical_contract(human)
                if policy['workflow_projection']['sha256']!=digest or policy['workflow_projection']['contract']!=contract or any(policy.get(k)!=contract.get(k) for k in ('project_primary_skills','task_classes','path_skill_requirements','skill_responsibility','major_task_classes','action_owner_routing')):
                    raise RoutingError('dispatch-base Skill trigger projection drift')
                try: from tools.execution_planner import bootstrap
                except ModuleNotFoundError: from execution_planner import bootstrap
                bootstrap_result = bootstrap(root, metadata, Path(args.input).read_text(encoding='utf8'), base=args.base)
                if bootstrap_result['mode'] == 'EXECUTION_INTENT_V1': return bootstrap_result
                required=required_project_skills(metadata,policy)
                selected=_project_tokens(_entries(metadata.get('use_skills')),policy)
                if set(required)!=set(selected):raise RoutingError('required project skill omitted/irrelevant')
                if set(_project_tokens(_entries(metadata.get('required_skills'))+_entries(metadata.get('additional_skills')),policy))-set(required):raise RoutingError('irrelevant required/additional project skill')
                for relative in required:
                    subprocess.check_call(['git','cat-file','-e',args.base+':'+relative],cwd=root)
                return {'status':'PASS','selected_skills':required,'base':args.base}
            return {'status':'PASS','legacy_base':args.base}
        verify(root)
        chain=resolve_skill_chain(metadata,policy,root,_global_root(None))
        return {'status':'PASS','selected_skills':[s.record for s in chain]}
    verify(root)
    if args.command=='ci':
        pointer=json.loads((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf-8'))
        metadata=pointer.get('current_task',{})
        if metadata.get('status') == 'RUNNING':
            try:
                from tools.job_authority import load_effective_authority
            except ModuleNotFoundError:
                from job_authority import load_effective_authority
            load_effective_authority(root)
            verdict = verify_running_checkpoint(root, pointer)
            result = subprocess.run([sys.executable, '-m', 'unittest', *policy['universal_ci_tests']], cwd=root)
            if result.returncode: raise RoutingError('universal lifecycle CI failed')
            return {**verdict, 'universal_lifecycle_integrity': 'PASS',
                    'selected_skill_completion': 'DEFERRED_TO_TERMINAL'}
        if any(metadata.get(k)!=pointer.get(k) for k in ('task_id','status')) or metadata.get('dispatch_base_commit')!=pointer.get('base_commit'):
            raise RoutingError('CI committed task/status/base identity mismatch')
        manifest_path=pointer['terminal_manifest'];status=pointer['status'];input_blob=metadata['input_blob']
        evidence=pointer['terminal_evidence']
    else:
        metadata=read_metadata(Path(args.input));manifest_path=args.manifest
        status=args.status;input_blob=args.input_blob;evidence=args.evidence
    manifest=json.loads(_repo_file(root,manifest_path).read_text(encoding='utf-8'))
    if args.command!='checks':
        if metadata.get('dispatch_input_blob',input_blob)!=input_blob:raise RoutingError('terminal input identity mismatch')
        if manifest.get('terminal_evidence')!=evidence:raise RoutingError('terminal evidence pointer mismatch')
        report=_repo_file(root,evidence).read_text(encoding='utf-8')
        for label,want in [('Task',metadata['task_id']),('Status',status)]:
            rows=re.findall(r'^'+label+r':\s*([^\r\n]+)\r?$',report,re.M)
            if len(rows)!=1 or rows[0].strip()!=want:raise RoutingError('terminal report '+label+' identity mismatch')
        token=metadata.get('terminal_status_sync_token')
        if not token or manifest.get('terminal_status_sync_token')!=token:raise RoutingError('terminal token identity mismatch')
        for text in (report,_repo_file(root,'CENTRAL/CURRENT_STATUS.md').read_text(encoding='utf-8')):
            rows=re.findall(r'^terminal_status_sync_token:\s*([^\r\n]+)\r?$',text,re.M)
            if len(rows)!=1 or rows[0].strip()!=token:raise RoutingError('terminal status-sync token mismatch')
        if status=='BLOCKED' and metadata.get('execution_scope')=='ROADMAP_JOB':
            closure=subprocess.run([sys.executable,str(_repo_file(root,'tools/job_controller.py')),'validate-blocker','--evidence',str(_repo_file(root,evidence))],cwd=root,capture_output=True,text=True)
            if closure.returncode:raise RoutingError('Roadmap BLOCKED closure evidence incomplete')
    base=metadata.get('dispatch_base_commit')
    changed=[]
    if (root/'.git').exists():
        changed=subprocess.check_output(['git','diff','--name-only',base,'--'],cwd=root,text=True).splitlines()
        changed+=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=root,text=True).splitlines()
    if args.command=='checks':
        receipt=execute_skill_checks(root,metadata,policy,input_blob=input_blob,status=status,evidence=evidence,terminal_manifest=manifest_path,changed_paths=changed,prior_completion=manifest.get('skill_completion'))
        Path(args.output).write_text(json.dumps(receipt,indent=2)+'\n')
        return {'status':'PASS' if all(c['exit_code']==0 for r in receipt['receipts'] for c in r['checks']) else 'FAIL','output':args.output}
    if manifest.get('preplan_abort'):
        verdict = verify_skill_completion(root, metadata, policy, manifest, input_blob=input_blob,
                                          status=status, changed_paths=changed)
        if args.command == 'ci':
            result = subprocess.run([sys.executable,'-m','unittest',*policy['universal_ci_tests']],cwd=root)
            if result.returncode: raise RoutingError('universal lifecycle CI failed')
            verdict['universal_lifecycle_integrity'] = 'PASS'
        return verdict
    if manifest.get('terminal_repair_proof'):
        rows=re.findall(r'^jev_checkpoint_manifest:\s*([^\r\n]+)\r?$',report,re.M)
        if len(rows)!=1 or rows[0].strip()!=manifest_path:
            raise RoutingError('terminal repair report manifest pointer mismatch')
        if metadata.get('input_blob',input_blob)!=input_blob:
            raise RoutingError('terminal input identity mismatch')
        metadata=verify_terminal_repair_review(root,manifest,{**metadata,'input_blob':input_blob})
    verdict=verify_skill_completion(root,metadata,policy,manifest,input_blob=input_blob,status=status,changed_paths=changed,allow_invalidated=args.command=='ci')
    if args.command=='ci':
        result=subprocess.run([sys.executable,'-m','unittest',*policy['universal_ci_tests']],cwd=root)
        if result.returncode:raise RoutingError('universal lifecycle CI failed')
        receipt=execute_skill_checks(root,metadata,policy,input_blob=input_blob,status=status,evidence=evidence,terminal_manifest=manifest_path,changed_paths=changed,prior_completion=manifest['skill_completion'])
        if any(c['exit_code'] for r in receipt['receipts'] for c in r['checks']):raise RoutingError('selected-Skill CI failed')
        verified={**manifest,'skill_completion':receipt}
        verdict=verify_skill_completion(root,metadata,policy,verified,input_blob=input_blob,status=status,changed_paths=changed)
        verdict['executed_skill_checks']=[c['id'] for r in receipt['receipts'] for c in r['checks'] if c['execution']=='EXECUTED']
        verdict['reused_skill_checks']=[c['id'] for r in receipt['receipts'] for c in r['checks'] if c['execution']=='REUSE_PRIOR_PASS']
    return verdict


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    resolve = subparsers.add_parser("resolve")
    resolve.add_argument("--input", required=True)
    resolve.add_argument("--policy", required=True)
    resolve.add_argument("--state", required=True)
    resolve.add_argument("--project-root", required=True)
    resolve.add_argument("--global-skills-root")
    resolve.add_argument("--roadmap")
    resolve.add_argument("--now")
    terminal = subparsers.add_parser("terminal")
    terminal.add_argument("--input", required=True)
    terminal.add_argument("--policy", required=True)
    terminal.add_argument("--state", required=True)
    terminal.add_argument("--status", required=True, choices=["COMPLETE", "BLOCKED", "FAILED"])
    terminal.add_argument("--due-reasons", default="")
    terminal.add_argument("--now")
    bind = subparsers.add_parser("bind-review-sha")
    bind.add_argument("--state", required=True)
    bind.add_argument("--task-id", required=True)
    bind.add_argument("--main-sha", required=True)
    prepare=subparsers.add_parser('prepare-ci',help='Exact committed selected-task artifact recovery')
    prepare.add_argument('--repo',required=True)
    for command in ('selection','verify-completion','checks','ci'):
        sub=subparsers.add_parser(command);sub.add_argument('--repo',required=True)
        if command=='selection':sub.add_argument('--base')
        if command!='ci':sub.add_argument('--input',required=True)
        if command in ('verify-completion','checks'):
            sub.add_argument('--manifest',required=True);sub.add_argument('--input-blob',required=True)
            sub.add_argument('--status',required=True,choices=['COMPLETE','BLOCKED','FAILED'])
            sub.add_argument('--evidence',default='')
        if command=='checks':sub.add_argument('--output',required=True)
    args = parser.parse_args()
    try:
        if args.command == "resolve":
            payload = _command_resolve(args)
        elif args.command == "terminal":
            payload = _command_terminal(args)
        elif args.command=='bind-review-sha':
            payload = _command_bind_review_sha(args)
        elif args.command=='prepare-ci':
            payload = prepare_ci_recovery(Path(args.repo))
        else:
            payload = _completion_command(args)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "FAIL", "reason": str(error)}))
        return 2
    print(json.dumps(payload, sort_keys=True))
    return 2 if payload.get('status')=='FAIL' else 0


if __name__ == "__main__":
    raise SystemExit(main())
