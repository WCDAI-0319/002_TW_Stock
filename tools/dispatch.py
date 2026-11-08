"""Select a requested runtime and prepare one task. Native Agent dispatch is host-owned."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath

ROOT = Path(__file__).resolve().parents[1]
try:
    from tools.dispatch_jev import JevAdapter, reject_credentials
    from tools.dispatch_002_authority import write_scopes as _write_scopes
    from tools.dispatch_transaction import TASK_ID
except ModuleNotFoundError:
    from dispatch_jev import JevAdapter, reject_credentials
    from dispatch_002_authority import write_scopes as _write_scopes
    from dispatch_transaction import TASK_ID


def _policies():
    mapping = json.loads((ROOT / 'CENTRAL/AI_RUNTIME_LEVELS.json').read_text(encoding='utf-8'))
    declared = mapping['native_dispatch']
    profiles = dict(declared['legacy_profiles'])
    for profile, row in mapping['manual'].items():
        profiles[profile] = {**profiles.get(profile, {}), **row}
    for row in mapping['levels'].values():
        profiles[row['profile']] = {key: value for key, value in row.items() if key != 'profile'}
    work_classes = {name: dict(row, profile=mapping['levels']['LEVEL_' + name[1:]]['profile'])
                    for name, row in declared['work_classes'].items()}
    if set(work_classes) != {'L1', 'L2', 'L3', 'L4', 'L5', 'L6'}:
        raise ValueError('NATIVE_RUNTIME_CLASS_MAPPING_INVALID')
    runtimes = {**declared, 'profiles': profiles, 'work_classes': work_classes}
    policy = json.loads((ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf-8'))
    return runtimes, policy['native_dispatch']


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _automatic(work_class, runtime):
    # The sealed level survives a change of its mapped profile or model.
    return work_class != 'L6' and runtime['automatic'] and not runtime.get('legacy', False)


def _validate_runtime_plan(plan):
    body = {k: v for k, v in plan.items() if k not in ['plan_digest', 'resolution_reused']}
    if (_digest(body) != plan.get('plan_digest')
            or _digest(plan.get('runtime_snapshot')) != plan.get('mapping_digest')):
        raise ValueError('RUNTIME_PLAN_CHANGED')


def resolve_runtime_plan(task_id, work_classes, *, previous=None, accepted_snapshot=None):
    """One task-local batch; explicit accepted snapshots resume without remapping.

    No global cache, authorization grant, model call or host configuration claim.
    """
    if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
        raise ValueError('RUNTIME_TASK_ID_REQUIRED')
    runtimes = copy.deepcopy(accepted_snapshot if accepted_snapshot is not None else _policies()[0])
    if (not isinstance(work_classes, list) or not work_classes
            or any(not isinstance(c, str) or c not in runtimes['work_classes'] for c in work_classes)):
        raise ValueError('EXPLICIT_UNIQUE_WORK_CLASS_REQUIRED')
    classes = sorted(set(work_classes)); fingerprint = _digest(runtimes)
    if previous is not None:
        _validate_runtime_plan(previous)
        if (previous['task_id'] == task_id and previous['mapping_digest'] == fingerprint
                and sorted(previous['resolved_classes']) == classes):
            return dict(copy.deepcopy(previous), resolution_reused=True)
    resolved = {}
    for cls in classes:
        profile = runtimes['work_classes'][cls]['profile']; runtime = runtimes['profiles'][profile]
        resolved[cls] = dict(profile=profile, model=runtime['model'], reasoning=runtime['reasoning'],
                             automatic=_automatic(cls, runtime))
    plan = dict(task_id=task_id, mapping_digest=fingerprint, runtime_snapshot=runtimes,
                resolved_classes=resolved)
    return dict(plan, plan_digest=_digest(plan), resolution_reused=False)


def _class_profile(work_class, runtimes, reason=None):
    if not isinstance(work_class, str) or work_class not in runtimes['work_classes']:
        raise ValueError('EXPLICIT_UNIQUE_WORK_CLASS_REQUIRED')
    entry = runtimes['work_classes'][work_class]
    if entry.get('reason_required') and (not isinstance(reason, str) or not reason.strip()):
        raise ValueError('SPECIFIC_CLASS_REASON_REQUIRED')
    return entry['profile']


def route_task(kind, *, work_class=None, main_work_class=None, main_reason=None,
               fix_priority=None, fix_reason=None, governance_impact=None,
               runtime_plan=None, task_id=None, accepted_mapping_digest=None,
               deep=False, reason=None, profile=None, adviser=None, objective='',
               request_jev=False, material_change=False, uncertain=False, sensitive_inputs=None):
    reject_credentials({'objective': objective, 'reason': reason, 'main_reason': main_reason,
                        'fix_reason': fix_reason})
    runtimes, policy = _policies()
    if runtime_plan is not None:
        _validate_runtime_plan(runtime_plan)
        if task_id != runtime_plan['task_id']:
            raise ValueError('RUNTIME_TASK_IDENTITY_MISMATCH')
        expected = accepted_mapping_digest or _digest(runtimes)
        if runtime_plan['mapping_digest'] != expected:
            raise ValueError('STALE_RUNTIME_PLAN')
        if any(c not in runtime_plan['resolved_classes'] for c in [work_class, main_work_class] if c is not None):
            raise ValueError('WORK_CLASS_NOT_IN_BATCH_PLAN')
        runtimes = runtime_plan['runtime_snapshot']
    elif accepted_mapping_digest is not None:
        raise ValueError('ACCEPTED_RUNTIME_PLAN_REQUIRED')
    if kind not in policy['tasks']:
        raise ValueError('unknown task kind')
    task = policy['tasks'][kind]
    selected = _class_profile(work_class, runtimes, reason)
    if deep and work_class != 'L4':
        raise ValueError('DEEP_CLASS_CONFLICT: use L4 with a specific reason')
    if any(x is not None for x in [fix_priority, fix_reason, governance_impact]):
        if (fix_priority not in runtimes['fix_priorities'] or not isinstance(fix_reason, str)
                or not fix_reason.strip() or governance_impact not in runtimes['governance_impacts']):
            raise ValueError('GOVERNANCE_PRIORITY_IMPACT_AND_REASON_REQUIRED')
        if runtimes['governance_impacts'][governance_impact] != work_class:
            raise ValueError('GOVERNANCE_IMPACT_CLASS_CONFLICT')
    eligible = [selected]
    if profile is not None:
        if profile not in runtimes['profiles']:
            raise ValueError('unknown runtime profile')
        # Historical manual profiles retain their original meanings, never aliases.
        if profile != selected and not runtimes['profiles'][profile].get('legacy'):
            raise ValueError('PROFILE_CLASS_CONFLICT')
        selected = profile
    main = dict(recommended_main_work_class='UNKNOWN', recommended_main_profile='UNKNOWN',
                recommended_main_model='UNKNOWN', recommended_main_effort='UNKNOWN',
                main_recommendation_reason=main_reason)
    if main_work_class is not None:
        if not isinstance(main_reason, str) or not main_reason.strip():
            raise ValueError('MAIN_RECOMMENDATION_REASON_REQUIRED')
        main_profile = _class_profile(main_work_class, runtimes, main_reason)
        entry = (runtime_plan['resolved_classes'][main_work_class] if runtime_plan is not None
                 else runtimes['profiles'][main_profile])
        main.update(recommended_main_work_class=main_work_class, recommended_main_profile=main_profile,
                    recommended_main_model=entry['model'], recommended_main_effort=entry['reasoning'])
    # Metadata or a narrow change+domain description establishes need. A task
    # kind alone never loads credentials; ordinary read/status remains local.
    change = re.search(r'integrat|modif|chang|fix|optimiz|整合|修改|修補|優化', objective, re.I)
    domain = re.search(r'account|settle|funding|reservation|capital|跨策略|帳務|交割|買力|預留', objective, re.I)
    read_only = re.match(r'^\s*(?:(?:read|check|inspect|show|list|status)\b|dispatch\s+status\b|查看|查詢|讀取|檢查|列出)', objective, re.I)
    need = []
    if request_jev or adviser is not None: need.append('explicit_request')
    if uncertain: need.append('uncertain_runtime_choice')
    if material_change or (change and domain and not read_only): need.append('material_interface_or_accounting_change')
    triggers = [n for n in need if n in policy['jev']['triggers']]
    adapter = None
    advice = {'status': 'not_requested'}
    automatic = _automatic(work_class, runtimes['profiles'][selected])
    if triggers:
        if profile is not None:
            advice = {'status': 'skipped', 'reason': 'EXPLICIT_PROFILE'}
        elif not automatic:
            advice = {'status': 'skipped', 'reason': 'MANUAL_PROFILE'}
        elif len(eligible) == 1:
            advice = {'status': 'skipped', 'reason': 'UNIQUE_ROUTE'}
        else:
            if adviser is None:
                settings = policy['jev']
                adapter = JevAdapter(model=settings['model'], timeout=settings['timeout_seconds'],
                                     max_payload_bytes=settings['max_payload_bytes'])
                adviser = adapter.choose
            state = {'kind': kind, 'objective_summary': objective[:1500],
                     'deep_reason': reason, 'default_profile': selected, 'skills': task['skills']}
            options = {p: ' / '.join([runtimes['profiles'][p]['model'],
                                      runtimes['profiles'][p]['reasoning']]) for p in eligible}
            try:
                received = adviser(state, options, 'Which eligible runtime best fits this task?')
                if not isinstance(received, dict):
                    raise ValueError('invalid advice')
                reject_credentials(received)
                if received.get('status') == 'success' and received.get('choice') in eligible:
                    selected = received['choice']
                    advice = {key: received[key] for key in [
                        'status', 'choice', 'confidence', 'probabilities', 'model', 'usage', 'latency_ms',
                        'credential_source']
                              if key in received}
                elif received.get('status') == 'unavailable':
                    safe_reason = received.get('reason', '')
                    if not re.fullmatch(r'[A-Z_0-9]{1,50}', str(safe_reason)):
                        safe_reason = 'SERVICE_UNAVAILABLE'
                    advice = {'status': 'unavailable', 'reason': safe_reason}
                else:
                    advice = {'status': 'invalid', 'reason': 'INELIGIBLE_OR_INVALID_ADVICE'}
            except Exception:
                advice = {'status': 'unavailable', 'reason': 'ADVISER_FAILED'}
    runtime = (runtime_plan['resolved_classes'][work_class] if runtime_plan is not None and selected == eligible[0]
               else runtimes['profiles'][selected])
    result = {'kind': kind, 'profile': selected, 'requested_model': runtime['model'],
            'requested_reasoning': runtime['reasoning'], 'reason': reason,
            'skills': list(task['skills']), 'automatic': automatic,
            'work_class': work_class, 'eligible_profiles': eligible, **main,
            'fix_priority': fix_priority, 'fix_reason': fix_reason, 'governance_impact': governance_impact,
            'requires_user_decision': not automatic,
            'execution_allowed': automatic, 'authorization_changed': False,
            'task_id': task_id, 'mapping_digest': _digest(runtimes),
            'runtime_plan_digest': runtime_plan['plan_digest'] if runtime_plan is not None else None,
            'configuration_source': 'accepted_snapshot' if accepted_mapping_digest else 'current_mapping',
            'resolution_reused': runtime_plan.get('resolution_reused', False) if runtime_plan is not None else False,
            'native_work_started': False, 'observed_runtime': None, 'jev': advice, 'jev_triggers': triggers,
            'note': 'Runtime request only; task scope and actual host admission remain separate.'}
    if adapter is not None:
        adapter.check_sensitive({'objective': objective, 'reason': reason,
                                 'inputs': sensitive_inputs, 'route': result})
    return result


def _reserved(name):
    return name.split('.')[0].casefold() in {
        'con', 'prn', 'aux', 'nul', *(f'com{x}' for x in range(1, 10)),
        *(f'lpt{x}' for x in range(1, 10))}


def _check_route_identity(route, task_id):
    if route.get('task_id') is not None and route['task_id'] != task_id:
        raise ValueError('RUNTIME_TASK_IDENTITY_MISMATCH')
    if (route.get('configuration_source') != 'accepted_snapshot'
            and route.get('mapping_digest') != _digest(_policies()[0])):
        raise ValueError('STALE_RUNTIME_ROUTE')


def git_blob_sha(path):
    data = Path(path).read_bytes()
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def _header(path):
    text = Path(path).read_text(encoding='utf-8').split('\n## ', 1)[0]
    fields = {}
    for key, value in re.findall(r'^([a-z_]+):\s*(.*?)\s*$', text, re.M):
        if key in fields:
            raise ValueError('AMBIGUOUS_STATE_HEADER')
        fields[key] = value
    return fields


def check_publication(next_task_id, *, expected_input_sha, expected_state_sha,
                      remote_input_sha, remote_state_sha, user_says_running=False, root=ROOT):
    """Read-only optimistic check; caller must supply fresh remote blobs.

    This does not publish or constrain a GitHub connector that bypasses it.
    A later publisher still needs conditional blob updates/non-force push.
    """
    if user_says_running:
        raise ValueError('WRITER_REPORTED_RUNNING')
    if not TASK_ID.fullmatch(next_task_id) or _reserved(next_task_id):
        raise ValueError('INVALID_NEXT_TASK')
    root = Path(root).resolve()
    inp, state = (root / 'CENTRAL' / x for x in ['CODEX_INPUT.md', 'CODEX_JOB_STATE.md'])
    if not inp.exists() or not state.exists():
        raise ValueError('STATE_EVIDENCE_REQUIRED')
    expected = [expected_input_sha, expected_state_sha]
    if any(not isinstance(x, str) or not re.fullmatch('[0-9a-f]{40}', x) for x in expected):
        raise ValueError('EXPECTED_BLOBS_REQUIRED')
    actual = [git_blob_sha(inp), git_blob_sha(state)]
    if actual != expected:
        raise ValueError('STALE_BLOB')
    if [remote_input_sha, remote_state_sha] != actual:
        raise ValueError('REMOTE_NOT_SYNCHRONIZED')
    i, st = _header(inp), _header(state)
    old = i.get('task_id')
    if not old or st.get('task_id') != old or st.get('input_blob_sha') != actual[0]:
        raise ValueError('STATE_IDENTITY_MISMATCH')
    if next_task_id.casefold() == old.casefold() or st.get('status') not in ['COMPLETE', 'CANCELLED']:
        raise ValueError('PUBLISHED_INPUT_IMMUTABLE')
    if not TASK_ID.fullmatch(old):
        raise ValueError('INVALID_PREDECESSOR_TASK')
    task = root / 'RESULTS' / old / 'TASK.md'
    if not task.exists():
        raise ValueError('STOP_EVIDENCE_REQUIRED')
    evidence = _header(task)
    if evidence.get('writer_stopped') != 'true' or evidence.get('status') != st['status']:
        raise ValueError('STOP_EVIDENCE_REQUIRED')
    if st['status'] == 'COMPLETE' and (not re.fullmatch('[0-9a-f]{40}', st.get('completion_sha', ''))
                                     or evidence.get('completion_sha') != st['completion_sha']):
        raise ValueError('COMPLETION_IDENTITY_MISMATCH')
    return dict(status='READY_FOR_CONDITIONAL_PUBLICATION', next_task_id=next_task_id,
                predecessor=old, expected_input_sha=actual[0], expected_state_sha=actual[1],
                published=False, native_work_started=False,
                boundary='Local guard; fresh remote evidence and conditional publication remain caller-owned')


def prepare_subtask(spec, route, *, root=ROOT):
    """Package one planned job in the existing TASK, without writing or spawning."""
    reject_credentials({'spec': spec, 'route': route})
    required = ['task_id', 'subtask_id', 'role', 'objective', 'deliverable', 'decomposition_reason', 'reuse']
    if any(not isinstance(spec.get(k), str) or not spec[k].strip() for k in required):
        raise ValueError('SPECIFIC_SUBTASK_CONTRACT_REQUIRED')
    for key in ['task_id', 'subtask_id']:
        if not TASK_ID.fullmatch(spec[key]) or _reserved(spec[key]):
            raise ValueError('INVALID_SUBTASK_ID')
    if spec['role'] not in ['read_only_reviewer', 'writer']:
        raise ValueError('EXPLICIT_ROLE_REQUIRED')
    if not route.get('execution_allowed'):
        raise ValueError('RUNTIME_USER_DECISION_REQUIRED')
    _check_route_identity(route, spec['task_id'])
    if route.get('recommended_main_profile', 'UNKNOWN') == 'UNKNOWN':
        raise ValueError('MAIN_RECOMMENDATION_REQUIRED')
    root = Path(root).resolve()
    reads = spec.get('read_scopes')
    if not isinstance(reads, list) or not reads:
        raise ValueError('EXACT_READ_SCOPES_REQUIRED')
    for name in reads:
        if not isinstance(name, str) or PureWindowsPath(name).drive or ':' in name:
            raise ValueError('INVALID_READ_SCOPE')
        path = Path(name.replace('\\', '/'))
        if path.is_absolute() or '..' in path.parts or not path.parts or not (root / path).resolve().is_relative_to(root):
            raise ValueError('INVALID_READ_SCOPE')
    reads = list(dict.fromkeys(reads))
    writes = spec.get('write_scopes')
    if not isinstance(writes, list) or (spec['role'] == 'read_only_reviewer' and writes):
        raise ValueError('READ_ONLY_ROLE_CANNOT_WRITE')
    if spec['role'] == 'writer':
        writes = _write_scopes(writes, root)
    criteria = spec.get('completion_criteria')
    if not isinstance(criteria, list) or not criteria or any(not isinstance(x, str) or not x.strip() for x in criteria):
        raise ValueError('CHECKABLE_COMPLETION_REQUIRED')
    deps = spec.get('dependencies')
    if not isinstance(deps, list) or any(not isinstance(x, str) or not x for x in deps):
        raise ValueError('EXPLICIT_DEPENDENCIES_REQUIRED')
    for key in ['expected_wall_seconds', 'expected_tokens']:
        value = spec.get(key, 'UNKNOWN')
        if value != 'UNKNOWN' and (not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0):
            raise ValueError('ESTIMATE_OR_UNKNOWN_REQUIRED')
    independent = spec.get('parallel_independent')
    current = spec.get('current_main_configuration')
    def identity(config):
        if not isinstance(config, dict) or any(not isinstance(config.get(k), str) or not config[k]
                                               for k in ['profile', 'model', 'reasoning']):
            return None
        return tuple(config[k] for k in ['profile', 'model', 'reasoning'])
    target = (route['profile'], route['requested_model'], route['requested_reasoning'])
    known_current = identity(current)
    if not isinstance(independent, bool):
        raise ValueError('EXPLICIT_PARALLEL_REQUIRED')
    if known_current and spec.get('current_main_profile', known_current[0]) != known_current[0]:
        raise ValueError('CURRENT_CONFIGURATION_CONFLICT')
    done = spec.get('completed_dependencies', [])
    if not isinstance(done, list) or any(not isinstance(x, str) for x in done):
        raise ValueError('COMPLETED_DEPENDENCIES_REQUIRED')
    different = known_current != target if known_current else None
    required = independent or different is True
    ready = set(deps).issubset(done)
    schedule = 'parallel' if independent else 'sequential'
    if not ready:
        schedule = 'after_dependencies'
    elif not required:
        schedule = 'parent_inline'
    if known_current is None and not independent:
        ready, schedule = False, 'blocked_current_configuration_unknown'
    active = spec.get('active_write_scopes', [])
    if active:
        active = _write_scopes(active, root)
    def overlaps(a, b):
        a, b = a.casefold(), b.casefold()
        return a == b or a.startswith(b + '/') or b.startswith(a + '/')
    if any(overlaps(a, b) for a in writes for b in active):
        ready, schedule = False, 'blocked_scope_conflict'
    if route.get('fix_priority') == '暫不修':
        ready, schedule = False, 'deferred_not_authorized'
    existing = spec.get('existing_agent') or {}
    reuse = 'new_agent_required'
    if (existing.get('status') in ['idle', 'completed'] and existing.get('saved') is True
            and existing.get('context_fit') is True and existing.get('agent_id')):
        if identity(existing.get('requested_configuration')) == target:
            reuse = 'reuse_requested_configuration'
        elif existing.get('can_reconfigure') is True:
            reuse = 'requires_host_reconfiguration'
    plan = dict(dispatch_required=required, ready_to_dispatch=required and ready, schedule=schedule,
                reuse_decision=reuse, runtime_configuration_certification='UNKNOWN',
                delegation_triggers=dict(parallel_independent=independent,
                                         different_requested_configuration=different))
    packet = dict(spec, read_scopes=reads, write_scopes=writes, route=route, **plan, native_work_started=False,
                  observed_model='UNKNOWN', observed_effort='UNKNOWN', native_agent_id=None,
                  host_scope_enforcement='read/write contract; host sandbox not certified')
    packet['packet_sha256'] = hashlib.sha256(json.dumps(packet, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return packet


def _validate_packet(packet):
    content = {k: v for k, v in packet.items() if k != 'packet_sha256'}
    if packet.get('packet_sha256') != _digest(content):
        raise ValueError('SUBTASK_PACKET_CHANGED')


def _native_message(packet):
    return ('Execute only this existing TASK subtask contract. Do not expand scope. '
               'Return findings and native runtime evidence separately; UNKNOWN stays UNKNOWN.\n'
               + json.dumps(packet, ensure_ascii=False, sort_keys=True))


def prepare_native_call(packet, host_schema):
    """Serialize the original harness's declared tool, without executing it.

    The caller supplies that harness's actual schema and evidence reference.
    This correlation helper does not authenticate the schema or grant scope.
    """
    reject_credentials({'packet': packet, 'host_schema': host_schema})
    _validate_packet(packet)
    route = packet['route']
    if not packet.get('ready_to_dispatch') or not route.get('execution_allowed'):
        raise ValueError('NATIVE_NOT_READY')
    if not isinstance(host_schema, dict) or not host_schema.get('evidence_ref'):
        raise ValueError('NATIVE_SCHEMA_EVIDENCE_REQUIRED')
    reuse = packet['reuse_decision'] == 'reuse_requested_configuration'
    tool = 'collaboration.followup_task' if reuse else 'collaboration.spawn_agent'
    if host_schema.get('native_tool') != tool:
        raise ValueError('BLOCKED_NATIVE_TOOL_UNAVAILABLE')
    message = _native_message(packet)
    if reuse:
        agent = packet.get('existing_agent', {})
        expected = dict(profile=route['profile'], model=route['requested_model'], reasoning=route['requested_reasoning'])
        if (not agent.get('agent_id') or agent.get('requested_configuration') != expected
                or agent.get('status') not in ['idle', 'completed'] or not agent.get('saved')
                or not agent.get('context_fit')):
            raise ValueError('BLOCKED_NATIVE_REUSE_CONFIGURATION')
        arguments = dict(target=agent['agent_id'], message=message)
    else:
        arguments = dict(task_name=packet['subtask_id'].replace('-', '_'), message=message,
                         fork_turns='none', model=route['requested_model'],
                         reasoning_effort=route['requested_reasoning'])
    schema = host_schema.get('parameters', {})
    fields = schema.get('properties', {})
    if schema.get('type') != 'object' or not isinstance(fields, dict):
        raise ValueError('BLOCKED_NATIVE_SCHEMA_UNSUPPORTED')
    if any(k not in arguments for k in schema.get('required', [])):
        raise ValueError('BLOCKED_NATIVE_REQUIRED_ARGUMENT_UNSUPPORTED')
    for key, value in arguments.items():
        field = fields.get(key)
        if (not isinstance(field, dict) or field.get('type') != 'string'
                or 'enum' in field and value not in field['enum']
                or 'const' in field and value != field['const']
                or 'minLength' in field and len(value) < field['minLength']
                or 'maxLength' in field and len(value) > field['maxLength']
                or 'pattern' in field and re.search(field['pattern'], value) is None):
            raise ValueError('BLOCKED_NATIVE_ARGUMENT_UNSUPPORTED:' + key)
        if set(field) - {'type', 'enum', 'const', 'minLength', 'maxLength', 'pattern', 'description', 'default', 'title'}:
            raise ValueError('BLOCKED_NATIVE_SCHEMA_UNSUPPORTED:' + key)
    call = dict(task_id=packet['task_id'], subtask_id=packet['subtask_id'],
                packet_sha256=packet['packet_sha256'], native_tool=tool, arguments=arguments,
                requested_configuration=dict(profile=route['profile'], model=route['requested_model'], reasoning=route['requested_reasoning']),
                host_schema_digest=_digest(host_schema), host_schema_evidence_ref=host_schema['evidence_ref'],
                native_work_started=False, observed_model='UNKNOWN', observed_effort='UNKNOWN')
    return dict(call, native_call_sha256=_digest(call))


def integrate_subtask(packet, receipt, *, native_call=None, consumed_events=()):
    """Correlate a call and its actual completion; parent owns review and event ledger.

    consumed_events comes from this TASK's already-integrated event digests. No
    global registry or host authentication is implied by caller-supplied evidence.
    Unbound historical receipts remain readable, but are not verified completions.
    """
    reject_credentials({'packet': packet, 'receipt': receipt})
    content = {key: value for key, value in packet.items() if key != 'packet_sha256'}
    digest = hashlib.sha256(json.dumps(content, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    if packet.get('packet_sha256') != digest:
        raise ValueError('SUBTASK_PACKET_CHANGED')
    for key in ['task_id', 'subtask_id', 'packet_sha256']:
        if receipt.get(key) != packet.get(key):
            raise ValueError('NATIVE_RECEIPT_IDENTITY_MISMATCH')
    if (receipt.get('native_tool') not in ['collaboration.spawn_agent', 'collaboration.followup_task']
            or not isinstance(receipt.get('agent_id'), str) or not receipt['agent_id']):
        raise ValueError('NATIVE_EVIDENCE_REQUIRED')
    admitted = False
    completion_verified = False
    event_digest = None
    if native_call is not None:
        body = {k: v for k, v in native_call.items() if k != 'native_call_sha256'}
        if native_call.get('native_call_sha256') != _digest(body):
            raise ValueError('NATIVE_CALL_CHANGED')
        if (native_call.get('packet_sha256') != packet['packet_sha256']
                or any(native_call.get(k) != packet[k] for k in ['task_id', 'subtask_id'])
                or receipt.get('native_call_sha256') != native_call['native_call_sha256']
                or receipt['native_tool'] != native_call['native_tool']):
            raise ValueError('NATIVE_CALL_RECEIPT_MISMATCH')
        expected = dict(profile=packet['route']['profile'], model=packet['route']['requested_model'], reasoning=packet['route']['requested_reasoning'])
        if native_call.get('requested_configuration') != expected:
            raise ValueError('NATIVE_CONFIGURATION_MISMATCH')
        reuse = packet['reuse_decision'] == 'reuse_requested_configuration'
        expected_tool = 'collaboration.followup_task' if reuse else 'collaboration.spawn_agent'
        arguments = native_call.get('arguments', {})
        expected_args = (dict(target=packet.get('existing_agent', {}).get('agent_id'), message=_native_message(packet)) if reuse
                         else dict(task_name=packet['subtask_id'].replace('-', '_'), message=_native_message(packet), fork_turns='none', model=expected['model'], reasoning_effort=expected['reasoning']))
        if (not packet.get('ready_to_dispatch') or not packet['route'].get('execution_allowed')
                or native_call['native_tool'] != expected_tool or arguments != expected_args):
            raise ValueError('NATIVE_CALL_INTENT_MISMATCH')
        response = receipt.get('native_response')
        if response is not None and (not isinstance(response, dict) or response.get('error')):
            raise ValueError('NATIVE_RESPONSE_EVIDENCE_REQUIRED')
        if native_call['native_tool'].endswith('spawn_agent'):
            if not response:
                raise ValueError('NATIVE_RESPONSE_EVIDENCE_REQUIRED')
            if (native_call['arguments'].get('model') != expected['model']
                    or native_call['arguments'].get('reasoning_effort') != expected['reasoning']
                    or response.get('task_name') != receipt['agent_id']):
                raise ValueError('NATIVE_RESPONSE_IDENTITY_MISMATCH')
        else:
            if (arguments['target'] != receipt['agent_id']
                    or any(response.get(k) != receipt['agent_id'] for k in ['target', 'task_name']
                           if response is not None and k in response)):
                raise ValueError('NATIVE_RESPONSE_IDENTITY_MISMATCH')
            # Some hosts return no body for followup. Preserve None; do not
            # invent an echoed target/ACK. The later final event can prove work.
            if not response and not receipt.get('response_evidence_ref'):
                raise ValueError('NATIVE_RESPONSE_EVIDENCE_REQUIRED')
        if receipt.get('status') == 'completed':
            event = receipt.get('completion_event')
            evidence_ref = receipt.get('completion_evidence_ref')
            report = receipt.get('report')
            if (not isinstance(event, dict) or event.get('type') != 'FINAL_ANSWER'
                    or event.get('sender') != receipt['agent_id']
                    or not isinstance(report, str) or not report.strip()
                    or event.get('payload') != report
                    or not isinstance(evidence_ref, str) or not evidence_ref.strip()):
                raise ValueError('NATIVE_COMPLETION_EVIDENCE_REQUIRED')
            identity = {key: event[key] for key in ('type', 'sender', 'payload')}
            legacy_digest = _digest(dict(task_id=packet['task_id'], event=identity))
            event_digest = _digest(dict(event=identity, evidence_ref=evidence_ref))
            if event_digest in consumed_events or legacy_digest in consumed_events:
                raise ValueError('NATIVE_COMPLETION_DUPLICATE')
            completion_verified = True
        admitted = (bool(response) or completion_verified) and receipt.get('status') in ['accepted', 'running', 'completed']
    completed = receipt.get('status') == 'completed' and isinstance(receipt.get('report'), str) and bool(receipt['report'].strip())
    started = completed or receipt.get('native_work_started') is True or receipt.get('status') == 'running'
    runtime = receipt.get('runtime_observation', {})
    witnessed = runtime.get('source') == 'host_tool_result' and bool(runtime.get('evidence_ref'))
    if witnessed and native_call is not None:
        if any(runtime.get(k, 'UNKNOWN') not in ['UNKNOWN', expected[field]] for k, field in [('model', 'model'), ('effort', 'reasoning')]):
            raise ValueError('NATIVE_CONFIGURATION_MISMATCH')
    return dict(task_id=packet['task_id'], subtask_id=packet['subtask_id'], native_admitted=admitted,
                agent_id=receipt['agent_id'], native_tool=receipt['native_tool'],
                native_work_started=started, completed=completed,
                completion_verified=completion_verified, completion_event_sha256=event_digest,
                evidence_mode='CALL_BOUND' if native_call is not None else 'LEGACY_UNBOUND',
                observed_model=runtime.get('model', 'UNKNOWN') if witnessed else 'UNKNOWN',
                observed_effort=runtime.get('effort', 'UNKNOWN') if witnessed else 'UNKNOWN',
                report=receipt.get('report', ''), integration_decision='PENDING_PARENT_REVIEW',
                note='Caller-supplied native receipt is correlated, not host authentication or task authorization')


def prepare_task(task_id, objective, deliverable, agent, write_scopes, route, *, inputs=(), root=ROOT):
    inputs = list(inputs)
    reject_credentials({'task_id': task_id, 'objective': objective, 'deliverable': deliverable,
                        'agent': agent, 'write_scopes': write_scopes, 'route': route, 'inputs': inputs})
    root = Path(root).resolve()
    if (not TASK_ID.fullmatch(task_id) or _reserved(task_id)
            or not all(isinstance(s, str) and s.strip() for s in [objective, deliverable, agent])):
        raise ValueError('valid task id, objective, deliverable and responsible agent required')
    if not route.get('execution_allowed'):
        raise ValueError('manual runtime requires direct user choice; no task auto-prepared')
    _check_route_identity(route, task_id)
    published = root / 'CENTRAL/CODEX_INPUT.md'
    if published.exists() and (_header(published).get('task_id') or '').casefold() == task_id.casefold():
        raise FileExistsError('PUBLISHED_INPUT_IMMUTABLE: resume the original task')
    if route.get('recommended_main_profile', 'UNKNOWN') == 'UNKNOWN':
        raise ValueError('MAIN_RECOMMENDATION_REQUIRED')
    scopes = _write_scopes(write_scopes, root)
    folder = root / 'RESULTS' / task_id
    if not folder.resolve().is_relative_to(root):
        raise ValueError('task path escapes checkout')
    skill_links = ', '.join(f'[{s}](../../SKILLS/{s}/SKILL.md)' for s in route['skills'])
    stamp = datetime.now(timezone.utc).isoformat()
    text = (f'# {task_id}\n\n'
            f'recommended_main_work_class: {route.get("recommended_main_work_class", "UNKNOWN")}\n'
            f'mapping_digest: {route.get("mapping_digest", "UNKNOWN")}\n'
            f'recommended_main_profile: {route["recommended_main_profile"]}\n'
            f'recommended_main_model: {route["recommended_main_model"]}\n'
            f'recommended_main_effort: {route["recommended_main_effort"]}\n'
            f'main_recommendation_reason: {route["main_recommendation_reason"]}\n'
            f'- 狀態：待派工；準備完成不代表宿主受理或執行。\n'
            f'- 建立 UTC：{stamp}\n'
            f'- 目的：{objective}\n'
            f'- 完成標準／交付：{deliverable}\n'
            f'- 主要執行者（待宿主受理）：{agent}\n'
            f'- 寫入範圍：{", ".join(scopes)}\n'
            f'- 請求模型／推理：{route["requested_model"]} / {route["requested_reasoning"]}\n'
            f'- 選路原因：{route.get("reason") or "依明示work_class的唯一設定"}\n'
            f'- 實際宿主模型：尚未觀測。\n'
            f'- Skills：{skill_links}\n'
            f'- Jev：{json.dumps(route["jev"], ensure_ascii=False)}\n\n'
            '## 輸入與复用\n\n' + ''.join(f'- {item}\n' for item in inputs) +
            '\n讀取唯讀來源與指定輸入；共用資料／回測只指定一位計算者。\n\n'
            '## 步驟與必要檢查\n\n'
            '- [ ] 主 Agent 核任务範圍、复用證據與必要檢查，再透過宿主 Agent 工具派工。\n'
            '- [ ] 受理後記實際執行者、可觀測 runtime 與並行邊界。\n'
            '- [ ] 執行新差異，保存成果與對應檢查，核交付。\n\n'
            '## 進度與接續\n\n尚未派工；此處更新同一任務，不另建 plan/progress/handoff。\n')
    folder.parent.mkdir(parents=True, exist_ok=True)
    folder.mkdir(exist_ok=False)
    record = folder / 'TASK.md'
    with record.open('x', encoding='utf-8', newline='\n') as output:
        output.write(text)
    return record


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'transaction':
        if __package__:
            from tools.dispatch_legacy_cutover import main as transaction_main
        else:
            from dispatch_legacy_cutover import main as transaction_main
        raise SystemExit(transaction_main(sys.argv[2:]))
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kind')
    parser.add_argument('--work-class')
    parser.add_argument('--main-work-class')
    parser.add_argument('--main-reason')
    parser.add_argument('--fix-priority')
    parser.add_argument('--fix-reason')
    parser.add_argument('--governance-impact')
    parser.add_argument('--deep', action='store_true')
    parser.add_argument('--reason')
    parser.add_argument('--profile')
    parser.add_argument('--jev', action='store_true', help='one optional call with environment credentials')
    parser.add_argument('--material-interface-change', action='store_true')
    parser.add_argument('--uncertain-runtime-choice', action='store_true')
    parser.add_argument('--task-id')
    parser.add_argument('--objective', default='')
    parser.add_argument('--deliverable')
    parser.add_argument('--agent')
    parser.add_argument('--write-scope', action='append', default=[])
    parser.add_argument('--input', action='append', default=[])
    parser.add_argument('--publication-check', metavar='NEXT_TASK_ID')
    parser.add_argument('--expected-input-sha')
    parser.add_argument('--expected-state-sha')
    parser.add_argument('--remote-input-sha')
    parser.add_argument('--remote-state-sha')
    parser.add_argument('--user-says-running', action='store_true')
    parser.add_argument('--subtask-spec', type=Path)
    parser.add_argument('--native-schema', type=Path, help='Actual original-harness tool schema; serialize only, never execute')
    parser.add_argument('--native-receipt', type=Path, help='Correlate the actual result of that exact serialized call')
    parser.add_argument('--consumed-native-event', action='append', default=[],
                        help='Already-integrated completion digest from this same TASK; repeat for each event')
    parser.add_argument('--runtime-plan', type=Path)
    parser.add_argument('--accepted-mapping-digest')
    args = parser.parse_args()
    try:
        if args.publication_check:
            result = check_publication(args.publication_check, expected_input_sha=args.expected_input_sha,
                expected_state_sha=args.expected_state_sha, remote_input_sha=args.remote_input_sha,
                remote_state_sha=args.remote_state_sha, user_says_running=args.user_says_running)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return
        if args.native_schema and not args.subtask_spec or args.native_receipt and not args.native_schema:
            raise ValueError('NATIVE_SCHEMA_AND_SUBTASK_REQUIRED')
        if not args.kind:
            raise ValueError('kind or publication-check required')
        spec = json.loads(args.subtask_spec.read_text(encoding='utf-8')) if args.subtask_spec else None
        plan = json.loads(args.runtime_plan.read_text(encoding='utf-8')) if args.runtime_plan else None
        route = route_task(args.kind, work_class=args.work_class, main_work_class=args.main_work_class,
                           runtime_plan=plan, task_id=args.task_id or (spec['task_id'] if spec else None),
                           accepted_mapping_digest=args.accepted_mapping_digest,
                           main_reason=args.main_reason, fix_priority=args.fix_priority, fix_reason=args.fix_reason,
                           governance_impact=args.governance_impact, deep=args.deep, reason=args.reason, profile=args.profile,
                           objective=args.objective, request_jev=args.jev,
                           material_change=args.material_interface_change,
                           uncertain=args.uncertain_runtime_choice, sensitive_inputs=vars(args))
        if args.subtask_spec:
            if args.task_id:
                raise ValueError('subtask belongs in the existing TASK, not a new TASK')
            route['subtask'] = prepare_subtask(spec, dict(route))
            if args.native_schema:
                schema = json.loads(args.native_schema.read_text(encoding='utf-8'))
                route['native_call'] = prepare_native_call(route['subtask'], schema)
                if args.native_receipt:
                    receipt = json.loads(args.native_receipt.read_text(encoding='utf-8'))
                    route['native_result'] = integrate_subtask(route['subtask'], receipt, native_call=route['native_call'],
                                                              consumed_events=args.consumed_native_event)
        if args.task_id:
            if not args.deliverable or not args.agent:
                raise ValueError('task preparation requires deliverable and agent')
            record = prepare_task(args.task_id, args.objective, args.deliverable, args.agent,
                                  args.write_scope, route, inputs=args.input)
            route['task_record'] = record.relative_to(ROOT).as_posix()
        print(json.dumps(route, ensure_ascii=False, indent=2))
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
