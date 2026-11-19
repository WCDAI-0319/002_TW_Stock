"""Pure lifecycle decisions for a dispatch that executes an approved Roadmap Job.

This tool has no scheduler, persistence, or authority of its own.  Its only
input authority is the dispatch scope and the already-approved Job envelope.
The executor records work-unit evidence separately and uses this decision to
avoid treating those internal checkpoints as control-plane terminals.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from collections.abc import Mapping, Sequence
import json
import math
import re
from pathlib import Path
from typing import Any


def _decision_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate decision field: ' + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def _request_bytes(request):
    return json.dumps(request, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf8')


def validate_pending_request(request, task_id, input_blob, base):
    """Exact pending proposal only; validation never grants approval."""
    fields = {'task_id', 'pending_decision_id', 'input_blob', 'base_commit', 'action',
              'target', 'expected_current_identity', 'proposed_identity'}
    if not isinstance(request, dict) or set(request) != fields:
        raise ValueError('pending reserved request has missing or unknown fields')
    if (request['task_id'], request['input_blob'], request['base_commit']) != (task_id, input_blob, base):
        raise ValueError('pending reserved request task/input/base mismatch')
    for key in ('task_id', 'pending_decision_id'):
        if not isinstance(request[key], str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', request[key]):
            raise ValueError('invalid exact decision identity')
    for key in ('input_blob', 'base_commit'):
        if not isinstance(request[key], str) or not re.fullmatch('[0-9a-f]{40}', request[key]):
            raise ValueError('invalid decision Git binding')
    if request['action'] not in {'DELETE_REF', 'FORCE_UPDATE_REF', 'DELETE_UNIQUE_EVIDENCE', 'FREEZE', 'PRODUCTION'}:
        raise ValueError('unsupported reserved action')
    if any(not isinstance(request[k], str) or not request[k] or request[k].strip() != request[k]
           for k in ('target', 'expected_current_identity', 'proposed_identity')):
        raise ValueError('invalid reserved target or identity')
    git_action = request['action'] in {'DELETE_REF', 'FORCE_UPDATE_REF'}
    width = 40 if git_action else 64
    if not re.fullmatch('[0-9a-f]{' + str(width) + '}', request['expected_current_identity']):
        raise ValueError('reserved current identity must be exact')
    delete = request['action'] in {'DELETE_REF', 'DELETE_UNIQUE_EVIDENCE'}
    if delete and request['proposed_identity'] != 'ABSENT':
        raise ValueError('deletion proposed identity must be ABSENT')
    if not delete and not re.fullmatch('[0-9a-f]{' + str(width) + '}', request['proposed_identity']):
        raise ValueError('reserved proposed identity must be exact')
    return request


def verify_reserved_action(repo, request):
    """Read-only gate consuming the sole remote coordinator ingress owner.

    A local JSON claim, Continue, ACTIVE, a Git author name, or an advisory
    boolean cannot substitute for the exact remote decision and user evidence.
    Receipt publication must directly follow its durable PENDING proposal.
    """
    import subprocess
    root = Path(repo).resolve()
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.PIPE).decode('utf8').strip()
    def metadata(commit, path):
        result = {}
        for line in git('show', commit + ':' + path).splitlines():
            match = re.fullmatch(r'([A-Za-z0-9_]+):\s*(.*)', line)
            if match:
                key, value = match.groups()
                if key in result: raise ValueError('duplicate control metadata: ' + key)
                result[key] = value
        return result
    def ingress_path(path, task_id):
        if not isinstance(path, str) or '\\' in path or '..' in path.split('/') or not path.startswith('DATA/Download/' + task_id + '/'):
            raise ValueError('decision evidence must be exact coordinator-owned task ingress')
        return path
    try:
        git('fetch', 'origin', 'gpt-dispatch')
        head = git('rev-parse', 'origin/gpt-dispatch')
        inbox = metadata(head, 'CENTRAL/CODEX_INPUT.md')
        state = metadata(head, 'CENTRAL/CODEX_JOB_STATE.md')
        blob = git('rev-parse', head + ':CENTRAL/CODEX_INPUT.md')
        base = inbox['dispatch_base_commit']; task = inbox['task_id']
        if (inbox['status'] != 'READY' or state['status'] != 'RUNNING' or
            state['task_id'] != task or state['running_input_blob'] != blob or state['running_main_base'] != base):
            raise ValueError('reserved action requires the exact live RUNNING pair')
        validate_pending_request(request, task, blob, base)
        pending = _decision_json(base64.b64decode(state.get('pending_decision_b64', ''), validate=True))
        if request != validate_pending_request(pending, task, blob, base):
            raise ValueError('reserved action differs from the durable pending proposal')
        receipt_path = 'DATA/Download/' + task + '/reserved-decision-' + request['pending_decision_id'] + '.json'
        receipt = _decision_json(git('show', head + ':' + receipt_path))
        if not isinstance(receipt, dict) or type(receipt.get('schema_version')) is not int or receipt.get('schema_version') != 1 or receipt.get('decision') != 'APPROVE':
            raise ValueError('exact coordinator receipt does not APPROVE')
        if any(receipt.get(k) != v for k, v in request.items()):
            raise ValueError('reserved receipt action/task/ref/identity mismatch')
        if receipt.get('request_sha256') != hashlib.sha256(_request_bytes(request)).hexdigest():
            raise ValueError('reserved receipt proposal fingerprint mismatch')
        publication = git('log', '-1', '--format=%H', head, '--', receipt_path)
        parent = git('rev-parse', publication + '^')
        if parent != receipt.get('pending_dispatch_commit'):
            raise ValueError('stale receipt or decision not published directly after its pending proposal')
        prior = metadata(parent, 'CENTRAL/CODEX_JOB_STATE.md')
        if (prior.get('executor_status') != 'PENDING' or prior.get('task_id') != task or
            prior.get('running_input_blob') != blob or prior.get('running_main_base') != base or
            _decision_json(base64.b64decode(prior.get('pending_decision_b64', ''), validate=True)) != request or
            git('rev-parse', parent + ':CENTRAL/CODEX_INPUT.md') != blob or
            git('rev-parse', publication + ':CENTRAL/CODEX_INPUT.md') != blob):
            raise ValueError('receipt has no exact PENDING task/input/base provenance')
        changed = git('diff', '--name-only', parent, publication).splitlines()
        authority_ref = receipt.get('user_authority_evidence', {})
        if not isinstance(authority_ref, dict):
            raise ValueError('malformed user authority reference')
        authority_path = ingress_path(authority_ref.get('path'), task)
        allowed = {receipt_path, authority_path, 'CENTRAL/CODEX_JOB_STATE.md'}
        if receipt_path not in changed or authority_path not in changed or not set(changed).issubset(allowed):
            raise ValueError('decision publication is outside its sole coordinator ingress scope')
        raw = subprocess.check_output(['git','show',publication + ':' + authority_path],cwd=root,stderr=subprocess.PIPE)
        current_raw = subprocess.check_output(['git','show',head + ':' + authority_path],cwd=root,stderr=subprocess.PIPE)
        if current_raw != raw:
            raise ValueError('current user authority evidence changed or was revoked')
        if hashlib.sha256(raw).hexdigest() != authority_ref.get('sha256'):
            raise ValueError('user authority evidence hash mismatch')
        user = _decision_json(raw)
        if (not isinstance(user, dict) or user.get('kind') != 'USER_EXPLICIT_RESERVED_DECISION' or user.get('decision') != 'APPROVE' or
            any(user.get(k) != v for k, v in request.items())):
            raise ValueError('user evidence does not explicitly approve the exact reserved proposal')
        message = user.get('original_user_message', '')
        if not isinstance(message, str) or re.fullmatch(r'\s*(go|continue|resume|do(?: job)?)[.!。\s]*', message, re.I):
            raise ValueError('generic continuation is not destructive approval')
        if not all(request[k] in message for k in ('task_id', 'pending_decision_id', 'action', 'target', 'expected_current_identity', 'proposed_identity')):
            raise ValueError('original user decision lacks exact action/target/identity context')
        if request['action'] in {'DELETE_REF', 'FORCE_UPDATE_REF'}:
            target = request['target']
            if not target.startswith(('refs/heads/', 'refs/tags/')):
                raise ValueError('reserved target must be an exact remote branch/tag ref')
            git('check-ref-format', target)
            observed = git('ls-remote', '--refs', 'origin', target).splitlines()
            if len(observed) != 1 or observed[0].split() != [request['expected_current_identity'], target]:
                raise ValueError('reserved target current remote SHA changed')
        else:
            target = (root / request['target']).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                raise ValueError('reserved path is absent or outside the repository')
            if hashlib.sha256(target.read_bytes()).hexdigest() != request['expected_current_identity']:
                raise ValueError('reserved path current raw SHA changed')
        if git('ls-remote', 'origin', 'refs/heads/gpt-dispatch').split()[0] != head:
            raise ValueError('coordinator decision changed during verification')
        return {'decision':'PASS','task_id':task,'pending_decision_id':request['pending_decision_id'],
                'action':request['action'],'target':request['target'],'dispatch_head':head,
                'receipt_commit':publication,'receipt_path':receipt_path,
                'request_sha256':hashlib.sha256(_request_bytes(request)).hexdigest(),
                'execution_required':'Exact atomic expected-current identity check remains mandatory; this read-only verdict performs no action.'}
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        return {'decision':'STOP','reason':'RESERVED_DECISION_UNAPPROVED_OR_STALE: ' + str(exc)}


ROADMAP_JOB = "ROADMAP_JOB"
TASK = "TASK"
BLOCKER_EVIDENCE_FIELDS = (
    "blocked_prerequisite",
    "attempted_paths",
    "unattempted_paths",
    "required_evidence_to_unblock",
    "no_other_productive_path",
)
BLOCKER_EVIDENCE_HEADINGS = (
    "## Blocked prerequisite",
    "## Attempted in-envelope paths",
    "## Unattempted paths and disposition",
    "## Exact evidence needed to unblock",
    "## No other productive in-envelope path",
)


def terminal_current_state(authorization, pointer, task_id, status):
    """Prepare canonical terminal truth before the exact-main CI and ACK gate."""
    if (status not in {'COMPLETE', 'BLOCKED', 'FAILED'} or not task_id
            or pointer.get('task_id') != task_id
            or authorization.get('active_task_id') not in {None, task_id}
            or pointer.get('mainline_job') != authorization.get('mainline_job')):
        raise ValueError('terminal current-state task/Job ownership mismatch')
    current = pointer.get('current_task', {})
    if current.get('intent_schema') == 'EXECUTION_INTENT_V1' and (
            current.get('task_id') != task_id or current.get('mainline_job') != pointer.get('mainline_job')
            or current.get('dispatch_base_commit') != pointer.get('base_commit')
            or not re.fullmatch('[a-f0-9]{40}',current.get('input_blob',''))):
        raise ValueError('terminal current-state nested task identity mismatch')
    authorization = dict(authorization); pointer = dict(pointer)
    authorization.update(active_task_id=None, last_terminal_task_id=task_id, last_terminal_task_status=status)
    if 'active_task_status' in authorization: authorization['active_task_status'] = status
    if status == 'COMPLETE':
        authorization.update(last_completed_task_id=task_id,last_completed_task_status=status)
    pointer.update(status=status, last_terminal_task_id=task_id, last_terminal_task_status=status)
    if isinstance(pointer.get('current_task'), dict):
        pointer['current_task'] = {**pointer['current_task'], 'status':status}
    return {'authorization':authorization, 'pointer':pointer,
            'task_status':status, 'job_complete':False}


def verify_preplan_abort(root, manifest, metadata=None):
    """Verify an original-lock BLOCKED package with no executable plan or effects.

    This certifies terminal integrity only. Unexecuted Skills never receive PASS;
    the ordinary exact-main CI, matching ACK and conditional release still apply.
    """
    import subprocess
    try:
        from tools import skill_router, execution_planner
        from tools.execution_readiness import assess_identity, literal_directory
    except ModuleNotFoundError:
        import skill_router, execution_planner
        from execution_readiness import assess_identity, literal_directory
    root = Path(root).resolve()
    def git(*args):
        result = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True, encoding='utf8')
        if result.returncode: raise ValueError('pre-plan Git evidence unavailable: ' + ' '.join(args))
        return result.stdout.strip()
    def ensure(ref):
        if not re.fullmatch('[a-f0-9]{40}', ref or ''): raise ValueError('pre-plan exact object identity required')
        if subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=root,capture_output=True).returncode:
            git('fetch','--no-tags','--depth=1','origin',ref)
    def parents(ref):
        ensure(ref)
        return re.findall(r'^parent ([a-f0-9]{40})$',git('cat-file','-p',ref).split('\n\n',1)[0],re.M)
    def obj(ref, path):
        ensure(ref)
        return git('show', ref + ':' + path)
    def state(ref): return skill_router._parse_metadata(obj(ref, 'CENTRAL/CODEX_JOB_STATE.md'))
    packet = manifest.get('preplan_abort', {})
    if (manifest.get('status') != 'BLOCKED' or packet.get('schema_version') != 1
            or manifest.get('uses_2026_outcomes', False) is not False
            or packet.get('kind') != 'PLANNER_COMPILE_FAILED_BEFORE_MUTATION'
            or packet.get('execution_stopped') is not True
            or packet.get('canonical_mutations_before_failure') != []
            or packet.get('no_other_productive_path') is not True
            or not packet.get('blocked_prerequisite') or not packet.get('required_evidence_to_unblock')
            or any(k in manifest for k in ('execution_plan','current_execution_plan_reference'))
            or manifest.get('skill_completion', {}).get('receipts')):
        raise ValueError('invalid zero-effect pre-plan BLOCKED package')
    head = packet.get('observed_dispatch_head'); lock = manifest.get('original_lock_commit')
    if any(not re.fullmatch('[a-f0-9]{40}', value or '') for value in (head, lock)):
        raise ValueError('pre-plan original lock/head missing')
    live = state(head); original = state(lock)
    text = obj(lock, 'CENTRAL/CODEX_INPUT.md'); md = skill_router._parse_metadata(text)
    blob = git('rev-parse', lock + ':CENTRAL/CODEX_INPUT.md'); md['input_blob'] = blob
    source = execution_planner.validate_intent(md, execution_planner.extract_intent(text))
    base = md['dispatch_base_commit']; task = md['task_id']
    if any(manifest.get(k) != value for k,value in [('task_id',task),('authorized_input_blob',blob),
            ('base_commit',base),('executor_thread_id',md['executor_thread_id'])]):
        raise ValueError('pre-plan task/input/base/writer mismatch')
    assess_identity(root, md['execution_checkout'], md['target_repo'])
    expected = {'status':'RUNNING','task_id':task,'running_input_blob':blob,'running_main_base':base,
        'dispatch_base_commit':base,'executor_thread_id':md['executor_thread_id'],
        'execution_checkout':md['execution_checkout'],'target_repo':md['target_repo'],'mainline_job':md['mainline_job']}
    lock_parents = parents(lock)
    if len(lock_parents) != 1: raise ValueError('pre-plan lock must have one READY parent')
    ready_commit = lock_parents[0]; ready = state(ready_commit)
    if (ready.get('status') != 'READY' or ready.get('input_hash_or_blob') != blob
            or git('rev-parse', ready_commit+':CENTRAL/CODEX_INPUT.md') != blob):
        raise ValueError('pre-plan lock lacks original READY pair')
    cursor = git('rev-parse', 'origin/gpt-dispatch'); latest = cursor
    seen = set(); observed = False
    while True:
        if cursor in seen: raise ValueError('pre-plan cyclic control history')
        seen.add(cursor); observed |= cursor == head; current = state(cursor)
        # Historical verification may see the one matching ACK at the tip. It
        # certifies no new release: the live ACK command still requires RUNNING,
        # committed terminal truth and exact-main successful remote CI.
        if cursor == latest and current.get('status') == 'BLOCKED':
            previous = parents(cursor)
            if len(previous) != 1: raise ValueError('pre-plan invalid terminal ACK ancestry')
            prior = state(previous[0]); removed = {'executor_status','executor_note','executor_checkpoint',
                                                'running_main_base','running_input_blob'}
            ack_state = {k:v for k,v in prior.items() if k not in removed}
            ack_state['status'] = 'BLOCKED'
            ack_input = obj(cursor, 'CENTRAL/CODEX_INPUT.md').splitlines()
            expected_input = ['status: BLOCKED' if line == 'status: READY' else line for line in text.splitlines()]
            ack_paths = set(git('diff','--name-only',previous[0],cursor,'--').splitlines())
            permitted = {'CENTRAL/CODEX_INPUT.md','CENTRAL/CODEX_JOB_STATE.md','TEMPORARY/MANIFEST.csv'}
            if md.get('ingress'): permitted.add(md['ingress'])
            if (current != ack_state or prior.get('status') != 'RUNNING' or ack_input != expected_input
                    or git('show','-s','--format=%s',cursor) != 'ack dispatch '+task+' BLOCKED'
                    or ack_paths - permitted):
                raise ValueError('pre-plan terminal ACK identity mismatch')
            cursor = previous[0]
            continue
        if (any(current.get(k) != value for k,value in expected.items())
                or git('rev-parse', cursor+':CENTRAL/CODEX_INPUT.md') != blob
                or any(k.startswith('execution_plan_') for k in current)
                or current.get('planner_compiled') == 'true'):
            raise ValueError('pre-plan foreign, released or already-planned control')
        if any(k.endswith('_grant_consumed') and value == 'false' for k,value in current.items()):
            raise ValueError('authorized in-envelope repair remains available')
        # Publication can precede state binding. Inspect task ingress as well,
        # rather than letting an unbound Coordinator grant disappear from view.
        for path in git('ls-tree','-r','--name-only',cursor,'--','DATA/Download/'+task+'/', 'TEMPORARY/'+task+'/').splitlines():
            if not path.endswith('.json'): continue
            try: grant = json.loads(obj(cursor,path))
            except (ValueError, TypeError): continue
            if (isinstance(grant,dict) and grant.get('task_id') == task
                    and grant.get('one_time_pre_plan_repair')
                    and grant.get('consumption',{}).get('count') == 0):
                raise ValueError('published in-envelope repair remains available')
        if cursor == lock: break
        previous = parents(cursor)
        if len(previous) != 1: raise ValueError('pre-plan disconnected control history')
        cursor = previous[0]
    if not observed or any(original.get(k) != value for k,value in expected.items()):
        raise ValueError('pre-plan observed head not in original lock lineage')
    evidence = 'RESULTS/' + task + '.md'; package = 'RESULTS/' + task + '.json'
    if manifest.get('terminal_evidence') != evidence:
        raise ValueError('pre-plan evidence owner mismatch')
    allowed = {'CENTRAL/CURRENT_STATUS.md','CENTRAL/ACTIVE_JOB_CONTRACT.json',
               'CENTRAL/MAINLINE_AUTHORIZATION.json', evidence, package}
    changed = git('diff','--name-only',base,'--').splitlines() + git('ls-files','--others','--exclude-standard').splitlines()
    if set(changed) - allowed: raise ValueError('canonical mutation before pre-plan abort')
    pointer = _decision_json((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_bytes())
    authority = _decision_json((root/'CENTRAL/MAINLINE_AUTHORIZATION.json').read_bytes())
    old_pointer = _decision_json(obj(base,'CENTRAL/ACTIVE_JOB_CONTRACT.json'))
    old_authority = _decision_json(obj(base,'CENTRAL/MAINLINE_AUTHORIZATION.json'))
    pointer_fields = {'task_id','status','base_commit','current_task','terminal_manifest','terminal_evidence',
                      'last_terminal_task_id','last_terminal_task_status'}
    authority_fields = {'active_task_id','active_task_status','last_terminal_task_id','last_terminal_task_status'}
    def unchanged(a,b,fields): return {k:v for k,v in a.items() if k not in fields} == {k:v for k,v in b.items() if k not in fields}
    current = pointer.get('current_task', {})
    if (not unchanged(pointer,old_pointer,pointer_fields) or not unchanged(authority,old_authority,authority_fields)
            or pointer.get('task_id') != task or pointer.get('status') != 'BLOCKED'
            or pointer.get('base_commit') != base or pointer.get('terminal_manifest') != package
            or authority.get('active_task_id') is not None
            or current.get('dispatch_lock_commit') != lock or current.get('input_blob') != blob
            or any(current.get(k) != value for k,value in md.items() if k not in {'status','input_blob'})
            or current.get('status') != 'BLOCKED' or any(k.startswith('execution_plan_') for k in current)
            or current.get('planner_compiled') == 'true'
            or any(current.get(k) for k in execution_planner.DERIVED_FIELDS)
            or (metadata and any(metadata.get(k) != md[k] for k in ('task_id','dispatch_base_commit','executor_thread_id')))):
        raise ValueError('pre-plan terminal truth changed Job/authority or original identity')
    failure = packet.get('compiler_failure', {}); argv = failure.get('argv', [])
    if (len(argv) < 4 or Path(argv[0]).name.lower() not in {'python','python3','python.exe'}
            or argv[1:4] != ['-B','tools/execution_planner.py','compile']
            or literal_directory(failure.get('cwd')) != root
            or type(failure.get('exit_code')) is not int or failure['exit_code'] != 2
            or not isinstance(failure.get('stdout'), str)
            or hashlib.sha256(failure['stdout'].encode()).hexdigest() != failure.get('stdout_sha256')):
        raise ValueError('pre-plan compiler failure evidence mismatch')
    options = {}; tail = iter(argv[4:])
    for option in tail:
        key, separator, value = option.partition('=')
        if key not in {'--repo','--inventory','--units','--output'} or key in options:
            raise ValueError('unsupported pre-plan compiler invocation')
        if not separator: value = next(tail, None)
        if not isinstance(value,str) or not value or value.startswith('--'):
            raise ValueError('incomplete pre-plan compiler invocation')
        options[key] = value
    effective = Path(options.get('--repo', str(root)))
    if not effective.is_absolute(): effective = root/effective
    if literal_directory(str(effective)) != root:
        raise ValueError('pre-plan compiler targets a foreign checkout')
    inputs = failure.get('compilation_inputs', {})
    expected_inputs = {name[2:] for name in options if name in {'--inventory','--units'}}
    if (not isinstance(inputs,dict) or set(inputs) != expected_inputs
            or ('--units' in options and '--inventory' not in options)):
        raise ValueError('pre-plan compilation inputs are not bound')
    binding = {'task_id':task,'input_blob':blob,'base_commit':base,'original_lock_commit':lock,
               'executor_thread_id':md['executor_thread_id']}
    runtime = (root/'tools/.runtime/codex').resolve()
    for name in ('inventory','units','output'):
        if '--'+name not in options: continue
        path = Path(options['--'+name]); path = path if path.is_absolute() else root/path
        if path.is_symlink() or not path.resolve().is_relative_to(runtime):
            raise ValueError('pre-plan compilation file outside ignored runtime')
        if name == 'output': continue
        snapshot = inputs[name]
        if (not isinstance(snapshot,dict) or snapshot.get('path') != options['--'+name]
                or snapshot.get('binding') != binding or not isinstance(snapshot.get('text'),str)
                or hashlib.sha256(snapshot['text'].encode('utf8')).hexdigest() != snapshot.get('sha256')
                or (path.exists() and path.read_bytes() != snapshot['text'].encode('utf8'))):
            raise ValueError('pre-plan compilation input snapshot mismatch')
        _decision_json(snapshot['text'])
    result = _decision_json(failure['stdout'])
    if result.get('status') != 'STOP' or result.get('canonical_mutations_allowed') is not False or not result.get('reason'):
        raise ValueError('pre-plan compiler did not report a safe STOP')
    for path,key in [('tools/execution_planner.py','compiler_git_blob'),
                     ('CENTRAL/SKILL_ROUTING_POLICY.json','policy_git_blob')]:
        original_blob = git('rev-parse',base+':'+path)
        raw = subprocess.check_output(['git','cat-file','blob',original_blob],cwd=root)
        full = root/path
        attrs = git('check-attr','filter','working-tree-encoding','--',path).splitlines()
        if (failure.get(key) != original_blob or git('rev-parse',':'+path) != original_blob
                or full.is_symlink() or not full.is_file()
                or len(attrs) != 2 or any(row.rsplit(': ',1)[-1] not in {'unset','unspecified'} for row in attrs)
                or full.read_bytes().replace(b'\r\n',b'\n') != raw.replace(b'\r\n',b'\n')):
            raise ValueError('pre-plan compiler/policy source drift')
    return {'status':'PASS','mode':'PREPLAN_ABORT_INTEGRITY_ONLY','task_id':task,'task_status':'BLOCKED',
            'executed_work_units':0,'selected_domain_checks':'NOT_EXECUTED','exact_main_ci_and_ack_required':True}


def controller_metadata() -> dict[str, Any]:
    """Describe the controller's deliberately narrow operating boundary."""
    return {
        "decision_envelope": ['CENTRAL/SPEC.md','CENTRAL/ROADMAP.md','CENTRAL/MAINLINE_AUTHORIZATION.json',
                              'CENTRAL/ACTIVE_JOB_CONTRACT.json','TASK_DELTA'],
        "background_service": False,
        "coordinator_planning": False,
    }


def _valid_blocker_evidence(evidence: Mapping[str, Any] | None) -> bool:
    if not evidence or not all(evidence.get(field) for field in BLOCKER_EVIDENCE_FIELDS):
        return False
    return isinstance(evidence["attempted_paths"], Sequence) and not isinstance(evidence["attempted_paths"], str) and isinstance(evidence["unattempted_paths"], Sequence) and not isinstance(evidence["unattempted_paths"], str)


def validate_blocker_evidence_text(text: str) -> bool:
    """Fail closed unless a Roadmap-Job blocker proves path exhaustion."""
    positions = [text.find(heading) for heading in BLOCKER_EVIDENCE_HEADINGS]
    if any(position < 0 for position in positions):
        return False
    ordered = sorted(zip(positions, BLOCKER_EVIDENCE_HEADINGS))
    for index, (position, heading) in enumerate(ordered):
        start = position + len(heading)
        end = ordered[index + 1][0] if index + 1 < len(ordered) else len(text)
        if not text[start:end].strip():
            return False
    return True


def _decision(outer_status: str, action: str, *, checkpoints: list[str] | None = None) -> dict[str, Any]:
    return {
        "outer_status": outer_status,
        "action": action,
        "terminal_ack_required": outer_status in {"COMPLETE", "BLOCKED", "FAILED"},
        "checkpoint_ids": checkpoints or [],
    }


def assess_job_progress(
    execution_scope: str,
    work_units: Sequence[Mapping[str, Any]],
    *,
    blocker_evidence: Mapping[str, Any] | None = None,
    reserved_user_decision: str | None = None,
    reserved_user_decisions: Sequence[str] = (),
    job_complete: bool = False,
) -> dict[str, Any]:
    """Return the single outer lifecycle action justified by internal evidence.

    A `ROADMAP_JOB` retains its outer RUNNING transaction through COMPLETE and
    recoverable BLOCKED_PATH checkpoints.  Only an explicit reserved decision,
    an all-paths-exhausted evidence matrix, or an actual Job conclusion can
    change the outer disposition.
    """
    if execution_scope not in {TASK, ROADMAP_JOB}:
        raise ValueError(f"unknown execution scope: {execution_scope}")
    if reserved_user_decision:
        if reserved_user_decision not in reserved_user_decisions:
            raise ValueError("pending decision is not reserved by the Job envelope")
        return _decision("PENDING", "REQUEST_USER_DECISION")

    checkpoints = [str(unit["work_unit_id"]) for unit in work_units if unit.get("status") == "COMPLETE"]
    blocked_paths = [unit for unit in work_units if unit.get("status") == "BLOCKED_PATH"]
    actionable_paths = [
        path
        for unit in blocked_paths
        for path in unit.get("remaining_authorized_paths", [])
    ]

    if execution_scope == TASK:
        if any(unit.get("status") == "COMPLETE" for unit in work_units):
            return _decision("COMPLETE", "TERMINALIZE", checkpoints=checkpoints)
        if blocked_paths and _valid_blocker_evidence(blocker_evidence):
            return _decision("BLOCKED", "TERMINALIZE", checkpoints=checkpoints)
        return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)

    if actionable_paths:
        return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)
    if blocked_paths and _valid_blocker_evidence(blocker_evidence):
        return _decision("BLOCKED", "TERMINALIZE", checkpoints=checkpoints)
    if job_complete:
        return _decision("COMPLETE", "TERMINALIZE", checkpoints=checkpoints)
    return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Job-scoped blocker evidence package.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    blocker = subparsers.add_parser("validate-blocker")
    blocker.add_argument("--evidence", type=Path, required=True)
    attempt = subparsers.add_parser('attempt', help='One durable guarded work-unit attempt; no scheduler')
    for name in ('repo','task','input-blob','thread','base','unit','root-cause','path'):
        attempt.add_argument('--'+name,required=True)
    attempt.add_argument('--plan',type=Path)
    reserved = subparsers.add_parser('validate-reserved-action', help='Read-only exact coordinator decision gate')
    reserved.add_argument('--repo', type=Path, required=True)
    reserved.add_argument('--request', type=Path, required=True)
    pending = subparsers.add_parser('validate-pending-request', help='Bind a pending proposal; never approval')
    for name in ('task','input-blob','base'):
        pending.add_argument('--' + name, required=True)
    pending.add_argument('--request', type=Path, required=True)
    terminal = subparsers.add_parser('verify-terminal-state', help='Task terminal synchronization, without Job promotion')
    terminal.add_argument('--repo', type=Path, required=True)
    terminal.add_argument('--task', required=True)
    terminal.add_argument('--status', choices=['COMPLETE','BLOCKED','FAILED'], required=True)
    preplan = subparsers.add_parser('verify-preplan-abort', help='Original-lock zero-effect BLOCKED integrity only')
    preplan.add_argument('--repo', type=Path, required=True)
    preplan.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()

    if args.command == 'verify-preplan-abort':
        try:
            manifest_path = args.manifest if args.manifest.is_absolute() else args.repo/args.manifest
            result = verify_preplan_abort(args.repo, _decision_json(manifest_path.read_bytes()))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print(json.dumps({'status':'STOP','reason':str(exc)})); return 2
        print(json.dumps(result)); return 0

    if args.command == 'verify-terminal-state':
        authority = _decision_json((args.repo/'CENTRAL/MAINLINE_AUTHORIZATION.json').read_bytes())
        pointer = _decision_json((args.repo/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_bytes())
        result = terminal_current_state(authority, pointer, args.task, args.status)
        if result['authorization'] != authority or result['pointer'] != pointer:
            raise ValueError('terminal current state was not synchronized before publication')
        print(json.dumps({'status':'PASS','task_id':args.task,'task_status':args.status,'job_complete':False}))
        return 0

    if args.command == 'validate-reserved-action':
        result = verify_reserved_action(args.repo, _decision_json(args.request.read_bytes()))
        print(json.dumps(result)); return 0 if result['decision'] == 'PASS' else 2
    if args.command == 'validate-pending-request':
        validate_pending_request(_decision_json(args.request.read_bytes()), args.task, args.input_blob, args.base)
        print(json.dumps({'status':'PASS', 'reserved_action_approved':False})); return 0

    if args.command == 'attempt':
        try:
            from tools.retry_guard import RemoteRetryStore
        except ModuleNotFoundError:
            from retry_guard import RemoteRetryStore
        store = RemoteRetryStore(args.repo,args.task,args.input_blob,args.thread,args.base)
        result = execute_guarded_attempt(store,args.unit,args.root_cause,args.path,
            plan=json.loads(args.plan.read_text(encoding='utf8')) if args.plan else None)
        print(json.dumps(result));return 0 if result['exit_code']==0 else 2

    if args.command == "validate-blocker":
        passed = args.evidence.is_file() and validate_blocker_evidence_text(args.evidence.read_text(encoding="utf-8"))
        print(json.dumps({"status": "PASS" if passed else "FAIL", "evidence": str(args.evidence)}))
        return 0 if passed else 2
    return 2


def execute_guarded_attempt(store,unit,root_cause,path,*,plan=None,runner=None):
    """Lifecycle/retry library entry, consumed by Planner; no orchestration ownership."""
    try:
        from tools.retry_guard import initialize,reserve,record_result,inspect,after_exhaustion,RetryError
    except ModuleNotFoundError:
        from retry_guard import initialize,reserve,record_result,inspect,after_exhaustion,RetryError
    import subprocess,hashlib
    ledger=store.read()
    if ledger is None:
        if plan is None:raise RetryError('durable closed retry plan required; missing ledger never implies a fresh budget')
        ledger=store.publish(None,initialize(store.binding,plan))
    elif plan is not None and plan!=ledger['plan']:
        raise RetryError('cannot replace a durable plan or reset counters')
    state=inspect(ledger,unit,root_cause,path)
    if state['state']=='EXHAUSTED':
        next_action=after_exhaustion(ledger,unit,root_cause,path)
        if next_action['action']!='EXECUTE_ALTERNATIVE':return {'exit_code':2,'blocker':next_action}
        path=next_action['selected_path']
    updated,receipt=reserve(ledger,unit,root_cause,path)
    ledger=store.publish(ledger,updated)  # Verified durable reservation BEFORE command.
    if runner is None:
        def runner(argv):
            result=subprocess.run(argv,cwd=store.repo,capture_output=True,text=True,encoding='utf8',errors='replace')
            return result.returncode,result.stdout+result.stderr
    code,output=runner(receipt['argv'])
    evidence={'sha256':hashlib.sha256(output.encode()).hexdigest(),'summary':output[-1500:] or ('exit '+str(code))}
    ledger=store.publish(ledger,record_result(ledger,receipt,code,evidence))
    state=inspect(ledger,receipt['unit'],receipt['root'],receipt['path'])
    # A failed exhausted path continues an already-authorized alternative in the
    # same flow. It never repeats itself or silently returns a progress handoff.
    if state['state']=='EXHAUSTED':
        next_action=after_exhaustion(ledger,unit,root_cause,path)
        if next_action['action']=='EXECUTE_ALTERNATIVE':
            return execute_guarded_attempt(store,unit,root_cause,next_action['selected_path'],runner=runner)
        return {'exit_code':code,'receipt':receipt,'blocker':next_action}
    return {'exit_code':code,'receipt':receipt,'budget_state':state['state']}


def lawful_next_actions(state: Mapping[str, Any], authority: Mapping[str, Any],
                       actions: list[dict[str, Any]], seen_fingerprints=()) -> list[dict[str, Any]]:
    """Filter proposed deltas with the same deterministic guards as a READY task."""
    lawful = []
    seen = set(seen_fingerprints)
    for action in actions:
        if not isinstance(action, Mapping):
            continue
        if (action.get('job') != authority['job'] or action.get('prerequisites_met') is not True
            or action.get('task_id') in {None, state.get('task_id')}
            or not action.get('fingerprint') or action['fingerprint'] in seen
            or not action.get('goal') or not action.get('acceptance')
            or action.get('reserved_gate') or action.get('hard_constraint_violation')
            or action.get('closed_by_evidence')):
            continue
        guard_evidence = action.get('action_evidence', {})
        if not isinstance(guard_evidence, Mapping):
            continue
        decision = resolve_supervisor_action({**state, 'status':'READY'}, authority, guard_evidence)
        if decision['action'] == 'START_READY':
            lawful.append(action)
    return lawful


def resolve_supervisor_action(state: Mapping[str, Any], authority: Mapping[str, Any],
                              evidence: Mapping[str, Any]) -> dict[str, Any]:
    """Pure supervisor permission: same canonical input gives the same action for every host."""
    job=authority['job']
    candidate_only=bool(evidence.get('annual_deficits') or evidence.get('jackpot_dependence'))
    def result(action,reason,**extra):
        return {'action':action,'reason':reason,'notify_user':action=='USER_GATE',
                'writer_start_allowed':False,'canonical_ready_eligible':action=='START_READY','task_id':state.get('task_id'),
                'mainline_job':job,'evidence_pointers':evidence.get('evidence_pointers',[]),
                'fingerprint':evidence.get('fingerprint'),**extra}
    def disposition(action,reason,**extra):
        return result(action,reason,candidate_disposition='CANDIDATE_ONLY' if candidate_only else 'RESEARCH_ONLY',**extra)
    if state.get('mainline_job')!=job:
        return result('REJECT_CONFLICT','JOB_IDENTITY_MISMATCH')
    task_id=state.get('task_id')
    if not isinstance(task_id,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',task_id):
        return result('REJECT_CONFLICT','TASK_IDENTITY_MISSING')
    if state.get('expected_task_id',task_id)!=task_id:
        return result('REJECT_CONFLICT','TASK_IDENTITY_MISMATCH')
    if evidence.get('scope_expansion'):
        return result('USER_GATE','PROPOSED_SCOPE_EXPANSION')
    if evidence.get('reserved_action') is not None:
        return result('USER_GATE','EXACT_REMOTE_RESERVED_DECISION_RECEIPT_REQUIRED')
    if evidence.get('active_conflicting_turn') or evidence.get('stale_host_turn') or evidence.get('stale_control'):
        return result('REJECT_CONFLICT','STALE_OR_CONFLICTING_HOST_CONTROL')
    for name in ('base_commit','input_hash'):
        if not state.get(name) or state[name]!=state.get('expected_'+name):
            return result('REJECT_CONFLICT','STALE_'+name.upper())
    if state.get('task_id')=='GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930':
        return result('REJECT_CONFLICT','SUPERSEDED_GOVAUTO1')
    if evidence.get('backward_refit'):
        return result('REJECT_CONFLICT','BACKWARD_REFIT_PROHIBITED')
    if evidence.get('retry_request') is not None:
        try:
            try:
                from tools.retry_guard import decode, retry_disposition
            except ModuleNotFoundError:
                from retry_guard import decode, retry_disposition
            retry_decision=retry_disposition(decode(state.get('retry_accounting_b64')),evidence['retry_request'])
            if retry_decision['action']=='EVIDENCE_BLOCKER':
                return result('BLOCKED_EXHAUSTED','WORK_PATH_RETRY_EXHAUSTED',retry=retry_decision)
            # Advisories never activate a writer or execute a retry. Continue
            # below through existing writer/manual/reserved gates.
        except (ValueError,KeyError,TypeError) as exc:
            return result('REJECT_CONFLICT','RETRY_ACCOUNTING_UNVERIFIED',detail=str(exc))
    requested_profile = evidence.get('requested_profile')
    if requested_profile is not None:
        # Runtime permission is actor/vendor-independent, using the same exact
        # unit/task guard as manual Codex routing. Recommendations never enter it.
        try:
            from tools.runtime_levels import routing_settings, manual_runtime_authorized
        except ModuleNotFoundError:
            from runtime_levels import routing_settings, manual_runtime_authorized
        settings = routing_settings(); PROFILES = settings['profiles']; NON_AUTOMATIC = settings['manual']
        if requested_profile not in PROFILES + NON_AUTOMATIC:
            return result('REJECT_CONFLICT', 'UNKNOWN_RUNTIME_PROFILE')
        if evidence.get('nonautomatic_runtime') and requested_profile not in NON_AUTOMATIC:
            return result('REJECT_CONFLICT', 'RUNTIME_PROFILE_CLASS_CONFLICT')
        if requested_profile in NON_AUTOMATIC and not manual_runtime_authorized(
                requested_profile, state.get('task_id'), evidence.get('work_unit_id'),
                evidence.get('user_runtime_authorization')):
            return result('USER_GATE', 'NONAUTOMATIC_RUNTIME_EXACT_UNIT_AUTHORITY_REQUIRED')
    for gate in ('primary_kpi_change','freeze_or_production','new_paid_source_or_credential',
                 'unique_evidence_deletion','irreversible_action','hard_guard_relaxation'):
        if evidence.get(gate):return result('USER_GATE',gate.upper())
    if evidence.get('nonautomatic_runtime') and requested_profile is None:
        return result('USER_GATE','NONAUTOMATIC_RUNTIME')
    if evidence.get('requested_job',job)!=job:
        return result('USER_GATE','CROSS_JOB_TRANSITION')
    try:
        from tools.job_authority import (active_holdings_ceiling, evaluate_matched_history,
                                         opening_2026_authorized, prospective_research_policy)
    except ModuleNotFoundError:
        from job_authority import (active_holdings_ceiling, evaluate_matched_history,
                                   opening_2026_authorized, prospective_research_policy)
    spec = authority['spec']
    prospective = prospective_research_policy(spec, job)
    opening_allowed = opening_2026_authorized(spec, job, authority['authorization'])
    if spec.get('2026_separate_open_authority_required'):
        opening_allowed = opening_allowed and all(
            owner.get('mainline_job') == job and owner.get('uses_2026_outcomes') is True
            for owner in (authority['pointer'], authority['authorization'])
        )
    if evidence.get('request_2026_outcomes') and not opening_allowed:
        return result('USER_GATE','SEALED_2026_OR_OPENING_AUTHORITY_REQUIRED')
    if evidence.get('request_live_execution') and prospective is not None:
        return result('USER_GATE','SEPARATE_LIVE_EXECUTION_AUTHORITY_REQUIRED')
    holdings=evidence.get('active_holdings')
    ceiling = active_holdings_ceiling(spec, job)
    if holdings is not None and (ceiling is not None or prospective is not None):
        if isinstance(holdings,bool) or not isinstance(holdings,int) or holdings<0:
            return result('REJECT_CONFLICT','INVALID_ACTIVE_HOLDINGS')
        if ceiling is not None and holdings > ceiling:
            return result('REJECT_CONFLICT','HOLDINGS_HARD_CEILING')
    g=evidence.get('g_change_disposition')
    if g:
        if g=='G_DEFENSE_INFERIOR_REJECT':return result('REJECT_CONFLICT',g)
        if g=='G_DEFENSE_TRADEOFF_REQUIRES_USER':return result('USER_GATE',g)
        if g!='G_DEFENSE_EQUIVALENT_OR_BETTER' or evidence.get('g_validation_verified') is not True or (
            evidence.get('g_validation_years')!=authority['spec']['evaluation_years'] or
            not set(authority['spec']['g_validation_dimensions']).issubset(evidence.get('g_validation_dimensions',[]))):
            return result('REJECT_CONFLICT','G_MATCHED_DEFENSE_EVIDENCE_MISSING')
    if evidence.get('research_baseline_adoption') and evidence.get('evidence_dominant') is not True:
        return result('USER_GATE','UNRESOLVED_MATERIAL_RESEARCH_CHOICE')
    if (authority['job_rules'].get('material_return_degradation_requires_user') is True
        and evidence.get('material_return_degradation')):
        return result('USER_GATE','MATERIAL_RETURN_SACRIFICE')
    if not authority.get('job_active'):
        job_status=authority['pointer'].get('job_status')
        if job_status=='COMPLETE':
            return result('JOB_COMPLETE','RECORDED_JOB_COMPLETE')
        if job_status=='BLOCKED':
            return result('USER_GATE','BLOCKED_JOB_REARM_REQUIRES_USER')
        return result('REJECT_CONFLICT','JOB_ACTIVITY_POINTER_MISMATCH')
    exhausted=evidence.get('serious_paths_exhausted') is True
    if exhausted or evidence.get('job_objective_satisfied'):
        review=evidence.get('jev_completion_review',{})
        if (evidence.get('exhaustion_evidence_verified') is not True or
            review.get('verified') is not True or review.get('no_material_path') is not True):
            return result('REJECT_CONFLICT','EXHAUSTION_OR_COMPLETION_UNPROVEN')
        if lawful_next_actions(state, authority, evidence.get('next_actions', []), evidence.get('seen_fingerprints', [])):
            return result('REJECT_CONFLICT','MATERIAL_LAWFUL_PATH_REMAINS')
        if prospective is not None and (evidence.get('jackpot_dependence') or evidence.get('unresolved_material_tradeoff')):
            return disposition('USER_GATE','FINALIZATION_DEFICIT_AFTER_EXHAUSTION')
        rules = authority['job_rules']
        comparison = None
        requires_balanced = rules.get('requires_balanced_performance_targets') is True
        if (prospective is not None and job != spec['2026_open_job']
                and (evidence.get('job_objective_satisfied') or (requires_balanced and exhausted))):
            if evidence.get('full_period_evaluation_verified') is not True:
                return result('REJECT_CONFLICT','COMPLETION_EVALUATION_NOT_VERIFIED')
            try:
                comparison = evaluate_matched_history(
                    spec, evidence.get('matched_annual_returns'), evidence.get('closed_holding_outcomes'))
            except (ValueError, TypeError, OverflowError):
                return result('REJECT_CONFLICT','MATCHED_ANNUAL_HISTORY_MISSING_OR_INVALID')
            candidate_only = candidate_only or not comparison['historical_pass']
            if requires_balanced and not comparison['performance_target_pass']:
                return disposition('USER_GATE', 'JOB_BALANCED_PERFORMANCE_TARGETS_UNMET',
                                   historical_comparison=comparison)
        floor=rules.get('completion_cagr_floor')
        if floor is not None:
            cagr=comparison['same_chain_cagr'] if comparison is not None else evidence.get('same_chain_cagr')
            if isinstance(cagr,bool) or not isinstance(cagr,(int,float)) or not math.isfinite(cagr):
                return result('REJECT_CONFLICT','MATCHED_SAME_CHAIN_CAGR_MISSING')
            at_boundary = comparison is not None and math.isclose(cagr, floor, rel_tol=1e-12, abs_tol=1e-15)
            if cagr < floor and not at_boundary:
                return result('USER_GATE','JOB_COMPLETION_CAGR_FLOOR_UNMET')
        if evidence.get('job_objective_satisfied'):
            if prospective is not None and job == spec['2026_open_job'] and not opening_allowed:
                return result('USER_GATE','SEALED_2026_OR_OPENING_AUTHORITY_REQUIRED')
            if evidence.get('full_period_evaluation_verified') is not True:
                return result('REJECT_CONFLICT','COMPLETION_EVALUATION_NOT_VERIFIED')
            if rules.get('requires_architecture_comparison') and evidence.get('architecture_comparison_verified') is not True:
                return result('REJECT_CONFLICT','ARCHITECTURE_COMPARISON_NOT_VERIFIED')
            if prospective is not None and job == spec['2026_open_job']:
                pair = evidence.get('oos_pair_returns')
                if (evidence.get('oos_pair_verified') is not True or not isinstance(pair, (list, tuple)) or len(pair) != 2
                        or any(isinstance(x, bool) or not isinstance(x, (int, float))
                               or not math.isfinite(x) or x < -1 for x in pair)):
                    return result('REJECT_CONFLICT','MATCHED_OOS_EVIDENCE_MISSING_OR_INVALID')
                strategy, benchmark = pair
                oos = {'strategy_return': strategy, 'benchmark_return': benchmark,
                       'excess': strategy - benchmark, 'strict_win': strategy > benchmark}
                if not oos['strict_win']:
                    return disposition('USER_GATE','OOS_MATCHED_BENCHMARK_UNMET', oos_comparison=oos)
                return disposition('JOB_COMPLETE','JOB_OBJECTIVE_SATISFIED', oos_comparison=oos)
            if comparison is not None:
                if rules.get('completion_requires_aggregate_benchmark') and not comparison['aggregate_beats_benchmark']:
                    return disposition('USER_GATE','FINAL_AGGREGATE_BENCHMARK_FLOOR_UNMET', historical_comparison=comparison)
                return disposition('JOB_COMPLETE','JOB_OBJECTIVE_SATISFIED', historical_comparison=comparison)
            if job in {'JOB4','JOB4_5','JOB5'}:
                wealth=evidence.get('same_chain_terminal_wealth')
                if isinstance(wealth,bool) or not isinstance(wealth,(int,float)) or not math.isfinite(wealth) or wealth<=0:
                    return result('REJECT_CONFLICT','MATCHED_SAME_CHAIN_TERMINAL_WEALTH_MISSING')
            if job=='JOB5' and evidence.get('aggregate_beats_benchmark') is not True:
                return result('USER_GATE','FINAL_AGGREGATE_BENCHMARK_FLOOR_UNMET')
            if candidate_only and job!='JOB4':return disposition('USER_GATE','FINALIZATION_DEFICIT_AFTER_EXHAUSTION')
            return disposition('JOB_COMPLETE','JOB_OBJECTIVE_SATISFIED')
        if candidate_only:return disposition('USER_GATE','UNRESOLVED_ANNUAL_OR_JACKPOT_TRADEOFF_AFTER_EXHAUSTION')
        return result('BLOCKED_EXHAUSTED','SERIOUS_LAWFUL_PATHS_EXHAUSTED')
    if evidence.get('external_pending') or evidence.get('ci_pending'):
        return result('WAIT_EXTERNAL_OR_CI','RECOVERABLE_EXTERNAL_WAIT')
    if state.get('status')=='RUNNING':
        if evidence.get('request_new_writer'):
            return result('REJECT_CONFLICT','OCCUPIED_RUNNING_LOCK')
        activity=state.get('executor_status','ACTIVE')
        if activity=='PENDING':
            return result('USER_GATE','RECORDED_RESERVED_USER_DECISION')
        if activity=='INTERRUPTED':
            try:
                from tools.host_execution_evidence import verify_execution
            except ModuleNotFoundError:
                from host_execution_evidence import verify_execution
            recovery=verify_execution(state,evidence.get('host_execution'))
            if recovery['decision']!='PASS':
                return result('WAIT_EXTERNAL_OR_CI','RECOVERY_NOT_VERIFIED',host_hold=recovery['reason'])
            return result('RESUME_INTERRUPTED','SAME_TASK_RECOVERY')
        if activity!='ACTIVE':
            return result('REJECT_CONFLICT','UNKNOWN_EXECUTOR_ACTIVITY')
        return disposition('MONITOR_RUNNING','EXISTING_EXECUTOR_CONTINUES',executor_permission='CONTINUE_LAWFUL_WORK')
    if state.get('status')=='READY':
        if evidence.get('request_new_writer'):
            try:
                from tools.host_execution_evidence import plan_delivery
            except ModuleNotFoundError:
                from host_execution_evidence import plan_delivery
            delivery=plan_delivery(state,evidence.get('host_execution'))
            return result('REJECT_CONFLICT' if delivery['action']=='REJECT_CONFLICT' else 'WAIT_EXTERNAL_OR_CI',
                          'HOST_WRITER_START_NOT_AUTHORIZED',host_hold=delivery.get('reason'))
        return disposition('START_READY','VALID_SAME_JOB_READY')
    if state.get('status') not in {'COMPLETE','BLOCKED','FAILED'}:
        return result('REJECT_CONFLICT','UNKNOWN_TASK_STATE')
    governance_classes = {'governance_audit','governance_repair','repository_cleanup',
                          'architecture_cleanup','architecture_review'}
    if task_id.startswith('GOV-') or state.get('task_class') in governance_classes:
        return result('USER_GATE','NEW_GOVERNANCE_TASK_REQUIRES_EXPLICIT_USER_COMMAND')
    if any(isinstance(a, Mapping) and (str(a.get('task_id','')).startswith('GOV-')
            or a.get('task_class') in governance_classes) for a in evidence.get('next_actions',[])):
        return result('USER_GATE','PROPOSED_SCOPE_EXPANSION')
    lawful=lawful_next_actions(state,authority,evidence.get('next_actions',[]),evidence.get('seen_fingerprints',[]))
    if not lawful:
        return result('REJECT_CONFLICT','NO_VERIFIED_LAWFUL_NEXT_ACTION')
    review=evidence.get('jev_review',{})
    if review.get('state') not in {'INVOKED','REUSED'} and not (
        review.get('state')=='SKIPPED' and review.get('skip_reason') in {'jev_unavailable','malformed_output'}):
        return result('REJECT_CONFLICT','MANDATORY_NEXT_TASK_JEV_REVIEW_MISSING')
    dispositions=review.get('dispositions',{})
    for action in lawful:
        typed=dispositions.get(action['task_id'])
        if typed=='CLOSED_BY_EVIDENCE' and action.get('closure_evidence_verified') is not True:
            return result('REJECT_CONFLICT','JEV_CLOSURE_NEEDS_DETERMINISTIC_CORROBORATION')
        if typed is not None and typed not in {'DO_NOW','DEFER','NO_ACTIONABLE_VALUE','CLOSED_BY_EVIDENCE'}:
            return result('REJECT_CONFLICT','INVALID_JEV_NEXT_TASK_DISPOSITION')
    selected=[a for a in lawful if dispositions.get(a['task_id']) in {None,'DO_NOW'}]
    if not selected:return result('REJECT_CONFLICT','NEXT_ACTION_ADVISORY_DEFERRED_NOT_EXHAUSTION')
    selected.sort(key=lambda a:(a.get('priority',0),a['fingerprint'],a['task_id']))
    return disposition('PUBLISH_NEXT_SAME_JOB_READY','LAWFUL_BOUNDED_CONTINUATION',next_action=selected[0])


if __name__ == "__main__":
    raise SystemExit(main())
