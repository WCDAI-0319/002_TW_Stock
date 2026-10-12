"""Codex orchestration compiler. Libraries own legality; this module owns the plan.

Pure compilation never acquires a lock or grants authority. The CLI reads the
exact RUNNING control pair, verifies native ownership and publishes through the
existing activity/CAS seam. Terminal verification is read-only, not replanning.
"""
from __future__ import annotations

import argparse
import copy
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import skill_router, work_unit_router, runtime_levels, jev_checkpoints

INTENT_SCHEMA = 'EXECUTION_INTENT_V1'
MIGRATION_TASK = 'GOV-CODEX-EXECUTION-PLANNER-20261002'
PLANNER_SKILL = 'SKILLS/execution-planner/SKILL.md'
COMPILE_STAGES = (
    'LOAD_INTENT_AND_PIN_BASE', 'VERIFY_AUTHORITY_AND_RESERVED_BOUNDARIES',
    'INVENTORY_MINIMUM_CONTEXT', 'CLASSIFY_READ_VALIDATE_MUTATE_RESERVED',
    'RESOLVE_OWNER_CLASSES', 'DIVIDE_WORK_UNITS_AND_DEPENDENCIES',
    'RESOLVE_REQUIRED_SKILLS', 'RESOLVE_ROLLBACK_BACKUP_REQUIREMENT',
    'RESOLVE_RUNTIME_AND_AGENT_REUSE', 'BUILD_ARTIFACT_AND_DATA_UNIQUENESS_MAP',
    'BUILD_CHECK_VALIDATION_INVALIDATION_GRAPH', 'BUILD_TERMINAL_PLAN',
    'JEV_OPTIMIZE', 'DETERMINISTIC_VERIFY_OPTIMIZED_PLAN', 'FREEZE_PIN_PLAN_VERSION',
)
EXECUTION_STAGES = ('EXECUTE_UNITS', 'DELTA_REPLAN', 'TERMINAL_VERIFY', 'CI_ACK')
DERIVED_FIELDS = ('scope_paths', 'task_actions', 'use_skills', 'required_skills',
                  'additional_skills', 'skill_route_override')
RESERVED_ACTIONS = {'FREEZE', 'PRODUCTION', 'HISTORY_REWRITE', 'UNIQUE_EVIDENCE_DELETE'}
REPLAN_KINDS = {'LOCAL_RETRY', 'OUTPUT_EQUIVALENT', 'SELECTIVE_INVALIDATION',
                'CHECKER_OR_POLICY_INVALIDATION', 'PLAN_BREAK', 'UNKNOWN_SIDE_EFFECT',
                'RESERVED_OR_AUTHORITY_CHANGE', 'EXTERNAL_BASE_DRIFT'}
PHASE_WORK_KINDS = {'SOURCE_BUILD', 'FIXED_REPLAY', 'REGISTRATION',
                    'DETERMINISTIC_COVERAGE', 'SEMANTIC_DECISION', 'INDEPENDENT_REVIEW',
                    'TERMINAL', 'PHASE_BATCH'}
CAPABILITY_KINDS = {'MECHANICAL_METADATA': 'mechanical', 'FIXED_REPLAY': 'fixed_replay',
                    'DETERMINISTIC_METRICS': 'fixed_replay', 'BOUNDED_RESEARCH': 'ordinary_research',
                    'BOUNDED_IMPLEMENTATION': 'implementation'}
SEMANTIC_RISKS = {'PIT_SOURCE_SEMANTICS', 'CAUSAL_IDENTIFICATION', 'ARCHITECTURE',
                  'CROSS_MODULE', 'TERMINAL_INTEGRATION', 'GOVERNANCE_MEANING'}


class PlanError(ValueError):
    """An unsafe or unprovable plan must remain non-executable."""


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def path_guard(path, *, pattern=False):
    if (not isinstance(path, str) or not path or path.startswith(('/', '\\'))
            or ':' in path or '\\' in path or '..' in Path(path).parts
            or (not pattern and any(c in path for c in '*?['))):
        raise PlanError('invalid exact repo path: ' + str(path))
    if Path(path).as_posix() != path or path.startswith('./'):
        raise PlanError('noncanonical repo path: ' + path)
    return path


def inside(path, envelope):
    path_guard(path)
    return any(fnmatch.fnmatchcase(path, path_guard(p, pattern=True)) for p in envelope)


def extract_intent(text):
    blocks = re.findall(r'```execution-intent\s*\n(.*?)\n```', text, re.S)
    if len(blocks) != 1:
        raise PlanError('exactly one execution-intent block required')
    return json.loads(blocks[0])


def validate_intent(metadata, intent):
    required = ('goal', 'priorities', 'hard_boundaries', 'acceptance',
                'reserved_decisions', 'authority_envelope', 'dynamic_branches')
    if not isinstance(intent, dict) or set(intent) != set(required):
        raise PlanError('intent fields missing or unknown')
    if not isinstance(intent['goal'], str) or not intent['goal'].strip():
        raise PlanError('intent goal required')
    for field in ('priorities', 'hard_boundaries', 'acceptance', 'reserved_decisions'):
        values = intent[field]
        if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
            raise PlanError('invalid intent ' + field)
        if len(values) != len(set(values)):
            raise PlanError('duplicate intent ' + field)
    if not intent['acceptance'] or not intent['hard_boundaries']:
        raise PlanError('acceptance and hard boundaries required')
    for field in ('task_id', 'task_class', 'dispatch_base_commit', 'input_blob',
                  'mainline_job', 'authority_mode', 'executor_thread_id',
                  'target_repo', 'execution_checkout'):
        if not metadata.get(field): raise PlanError('missing task identity: ' + field)
    for field in ('dispatch_base_commit', 'input_blob'):
        if not re.fullmatch('[0-9a-f]{40}', metadata[field]): raise PlanError('invalid exact binding: ' + field)
    if metadata.get('uses_2026_outcomes') not in ('false', False):
        raise PlanError('2026 authority remains reserved')
    if metadata.get('intent_schema') != INTENT_SCHEMA:
        raise PlanError('unsupported intent schema')
    if any(metadata.get(k) for k in DERIVED_FIELDS):
        raise PlanError('mechanical execution fields are derived by Planner')
    envelope = intent['authority_envelope']
    if not isinstance(envelope, dict) or set(envelope) != {'paths', 'actions'}:
        raise PlanError('authority envelope must bind paths and actions')
    if not all(isinstance(envelope[k], list) for k in ('paths', 'actions')):
        raise PlanError('invalid authority envelope')
    for p in envelope['paths']: path_guard(p, pattern=True)
    if len(envelope['paths']) != len(set(envelope['paths'])) or len(envelope['actions']) != len(set(envelope['actions'])):
        raise PlanError('duplicate envelope')
    if not isinstance(intent['dynamic_branches'], dict): raise PlanError('invalid dynamic classes')
    for name, branch in intent['dynamic_branches'].items():
        if not name or not isinstance(branch, dict) or set(branch) != {'paths', 'actions', 'task_type'}:
            raise PlanError('invalid dynamic class')
        for p in branch['paths']: path_guard(p, pattern=True)
        if set(branch['actions']) - set(envelope['actions']): raise PlanError('dynamic class widens actions')
    return copy.deepcopy(intent)


def _policy(root):
    return skill_router.load_policy(Path(root)/'CENTRAL/SKILL_ROUTING_POLICY.json')


def _owner(path, policy):
    return next((r['owner'] for r in policy['action_owner_routing']['owners']
                 if any(fnmatch.fnmatchcase(path, p) for p in r['patterns'])), 'IMPLEMENTATION')


def _unit_skills(row, policy):
    if 'batch_members' in row:
        return list(dict.fromkeys(s for m in row['batch_members'] for s in _unit_skills(m, policy)))
    metadata = {'task_class': row['task_type'], 'scope_paths': ', '.join(row['mutates']),
                'task_actions': ', '.join(row['actions'])}
    return skill_router.required_project_skills(metadata, policy)


def _validate_unit(row, authority, policy):
    if not isinstance(row, dict) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', row.get('unit_id', '')):
        raise PlanError('invalid unit identity')
    allowed = {'unit_id', 'goal', 'task_type', 'reads', 'validates', 'mutates', 'reserved',
               'actions', 'inputs', 'outputs', 'side_effects', 'argv', 'output_path', 'runtime_kind',
               'semantic_risks', 'phase', 'work_kind', 'material_review', 'branch_effect', 'batch_members'}
    if set(row) - allowed: raise PlanError('undeclared unit fields')
    if row.get('runtime_kind') and row['runtime_kind'] not in CAPABILITY_KINDS:
        raise PlanError('unknown capability kind')
    risks = row.get('semantic_risks', [])
    if (not isinstance(risks, list) or any(not isinstance(r, str) for r in risks)
            or len(risks) != len(set(risks)) or set(risks)-SEMANTIC_RISKS):
        raise PlanError('unknown or duplicate semantic risk')
    if 'phase' in row or 'work_kind' in row:
        if (not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', row.get('phase', ''))
                or row.get('work_kind') not in PHASE_WORK_KINDS):
            raise PlanError('invalid phase/work classification')
    proof_fields = ['branch_effect'] if 'branch_effect' in row else []
    if row.get('work_kind') == 'INDEPENDENT_REVIEW':
        proof_fields.append('material_review')
    elif 'material_review' in row:
        raise PlanError('material review evidence belongs to a review unit')
    for proof_field in proof_fields:
        proof = row.get(proof_field)
        if (not isinstance(proof, dict) or set(proof) != {'decision_effect', 'evidence_hashes'}
                or not isinstance(proof['decision_effect'], str) or not proof['decision_effect'].strip()
                or not isinstance(proof['evidence_hashes'], dict) or not proof['evidence_hashes']
                or any(not isinstance(k, str) or not k or not isinstance(v, str)
                       or not re.fullmatch('[0-9a-f]{64}', v)
                       for k, v in proof['evidence_hashes'].items())):
            label = 'material review' if proof_field == 'material_review' else 'branch'
            raise PlanError(label + ' requires decision effect and exact evidence')
    if 'batch_members' in row:
        members = row['batch_members']
        if (not isinstance(members, list) or not members
                or any(not isinstance(m, dict) or 'batch_members' in m for m in members)):
            raise PlanError('invalid/nested phase batch')
        for member in members: _validate_unit(member, authority, policy)
    elif row.get('work_kind') == 'PHASE_BATCH':
        raise PlanError('phase batch lacks its exact discovered members')
    for field in ('reads', 'validates', 'mutates', 'reserved', 'actions', 'outputs', 'side_effects'):
        if not isinstance(row.get(field), list) or len(row[field]) != len(set(row[field])):
            raise PlanError('invalid unit classification: ' + field)
    if not row.get('goal') or row.get('task_type') not in policy['task_classes']:
        raise PlanError('invalid unit purpose')
    if row['reserved']: raise PlanError('reserved operation cannot enter executable unit')
    for path in row['reads'] + row['validates']: path_guard(path)
    if any(not inside(p, authority['paths']) for p in row['mutates']):
        raise PlanError('mutation exceeds authority envelope')
    if set(row['side_effects']) != set(row['mutates']):
        raise PlanError('unknown or unclassified material side effect')
    if set(row['actions']) - set(authority['actions']): raise PlanError('action exceeds authority envelope')
    if set(row['actions']) & RESERVED_ACTIONS: raise PlanError('reserved action requires existing exact user gate')
    if any(a not in policy['action_owner_routing']['actions'] for a in row['actions']):
        raise PlanError('unknown action')
    if not isinstance(row.get('inputs'), dict): raise PlanError('declared input projections required')
    for item in row['inputs'].values():
        if not isinstance(item, dict) or set(item) != {'unit', 'projection'} or not isinstance(item['projection'], list):
            raise PlanError('hidden or invalid dependency projection')
        if any(not isinstance(p, str) or not p for p in item['projection']): raise PlanError('invalid projection')
    if 'argv' in row and (not isinstance(row['argv'], list) or not row['argv'] or
                          any(not isinstance(x, str) or not x for x in row['argv'])):
        raise PlanError('command must be explicit shell-free argv')
    if row.get('argv'):
        argv = row['argv']; program = Path(argv[0]).name.lower().removesuffix('.exe')
        flags = {x.lower() for x in argv[1:]}
        if program in {'cmd', 'powershell', 'pwsh', 'sh', 'bash', 'python', 'python3'} and flags & {'/c', '-c', '-command', '--command', '-encodedcommand'}:
            raise PlanError('unknown side effect: inline shell/code is not a compiled source')
        if program == 'git' and (flags & {'push', 'reset', 'clean', 'update-ref', '--force', '--force-with-lease', '--hard'}
                or ('branch' in flags and flags & {'-d', '-D'.lower()})):
            raise PlanError('reserved/external Git operation belongs to the existing lifecycle guard')
    if 'output_path' in row and row['output_path'] not in row['mutates']:
        raise PlanError('output path must be a declared mutation')


def _batch_projection(root, binding, members, remap):
    """Keep original phase contracts without adding an executor or scheduler."""
    profiles = runtime_levels.routing_settings(root)['profiles']
    worst = max(members, key=lambda r: profiles.index(
        work_unit_router.minimum_floor(_runtime_unit(binding, r, root), root)[0]))
    row = copy.deepcopy(worst)
    row.pop('argv', None); row.pop('output_path', None)
    if len(members) > 1:
        row['unit_id'] = 'B_' + members[0]['phase'] + '_' + members[0]['unit_id']
        row['goal'] = 'Complete the exact discovered members of phase ' + members[0]['phase']
        if members[0]['work_kind'] != 'INDEPENDENT_REVIEW': row['work_kind'] = 'PHASE_BATCH'
    row['batch_members'] = copy.deepcopy(members)
    for field in ('reads', 'validates', 'mutates', 'reserved', 'actions', 'side_effects'):
        row[field] = list(dict.fromkeys(p for m in members for p in m[field]))
    row['semantic_risks'] = list(dict.fromkeys(p for m in members for p in m.get('semantic_risks', [])))
    row['outputs'] = [remap[m['unit_id']]['outputs'][p] for m in members for p in m['outputs']]
    if len(row['outputs']) != len(set(row['outputs'])): raise PlanError('phase batch output namespace collision')
    ids = {m['unit_id'] for m in members}; row['inputs'] = {}
    for member in members:
        for key, item in member['inputs'].items():
            if item['unit'] in ids: continue
            upstream = remap[item['unit']]
            projection = item['projection'] or list(upstream['outputs'])
            row['inputs'][member['unit_id']+'__'+key] = {'unit': upstream['unit'],
                'projection': [upstream['outputs'][p] for p in projection]}
    if row.get('work_kind') == 'INDEPENDENT_REVIEW':
        row['material_review'] = {
            'decision_effect': '; '.join(m['material_review']['decision_effect'] for m in members),
            'evidence_hashes': {m['unit_id']+'__'+k: v for m in members
                               for k, v in m['material_review']['evidence_hashes'].items()}}
    if len(members) == 1:
        for field in ('argv', 'output_path'):
            if field in members[0]: row[field] = copy.deepcopy(members[0][field])
    return row


def _phase_batches(root, binding, rows, facts):
    if not any(r.get('phase') for r in rows): return rows, facts
    order = _topological(rows); by_id = {r['unit_id']: r for r in rows}; groups = {}
    for name in order:
        row = by_id[name]
        phase = row.get('phase'); role = row.get('work_kind')
        # Exact command and terminal retry owners retain their original boundary.
        key = (phase, 'REVIEW' if role == 'INDEPENDENT_REVIEW' else 'WORK',
               digest(facts.get(name, {}))) if phase and role != 'TERMINAL' and not row.get('argv') and not row.get('output_path') else (name,)
        groups.setdefault(key, []).append(row)
    remap = {}; normalized_facts = {}
    for members in groups.values():
        name = ('B_'+members[0]['phase']+'_'+members[0]['unit_id']) if len(members)>1 else members[0]['unit_id']
        for member in members:
            remap[member['unit_id']] = {'unit': name, 'outputs': {
                p: (member['unit_id']+'__'+p if len(members)>1 else p) for p in member['outputs']}}
        if members[0]['unit_id'] in facts: normalized_facts[name] = copy.deepcopy(facts[members[0]['unit_id']])
    result = [_batch_projection(root, binding, members, remap) for members in groups.values()]
    _topological(result)
    return result, normalized_facts


def _verify_phase_batches(root, binding, rows, facts):
    if not any('batch_members' in r for r in rows): return
    remap = {}; seen = set(); groups = set()
    for row in rows:
        members = row.get('batch_members', [row])
        for member in members:
            if member['unit_id'] in seen: raise PlanError('duplicate atomic phase contract')
            seen.add(member['unit_id'])
            remap[member['unit_id']] = {'unit': row['unit_id'], 'outputs': {
                p: member['unit_id']+'__'+p if len(members)>1 else p for p in member['outputs']}}
        if 'batch_members' not in row: continue
        if len(members)>1 and (any(m.get('argv') or m.get('output_path') or m.get('work_kind')=='TERMINAL'
                                      for m in members)
                or len({m.get('phase') for m in members})!=1
                or len({m.get('work_kind')=='INDEPENDENT_REVIEW' for m in members})!=1):
            raise PlanError('phase batch crosses an exact command/review boundary')
        if row.get('phase') and not row.get('argv') and not row.get('output_path') and row.get('work_kind')!='TERMINAL':
            key=(row['phase'], row.get('work_kind')=='INDEPENDENT_REVIEW', digest(facts.get(row['unit_id'],{})))
            if key in groups: raise PlanError('phase work split outside a material boundary')
            groups.add(key)
        internal=[{**m, 'inputs': {k:v for k,v in m['inputs'].items()
                   if v['unit'] in {n['unit_id'] for n in members}}} for m in members]
        _topological(internal)
    # New branches may consume an existing compiled batch directly. Its aliases
    # are stable external contracts; never expand or regroup historical DONE work.
    for row in rows:
        remap.setdefault(row['unit_id'], {'unit':row['unit_id'], 'outputs':{p:p for p in row['outputs']}})
    for row in rows:
        if 'batch_members' not in row: continue
        expected=_batch_projection(root,binding,row['batch_members'],remap)
        actual={k:v for k,v in row.items() if k not in {'skills','runtime'}}
        if actual!=expected: raise PlanError('phase batch changed discovered contracts/dependencies')


def _topological(rows, *, reverse=False):
    by_id = {r['unit_id']: r for r in rows}
    if len(by_id) != len(rows): raise PlanError('duplicate unit identity')
    pending = {name: {i['unit'] for i in r['inputs'].values()} for name, r in by_id.items()}
    for name, deps in pending.items():
        if deps - set(by_id): raise PlanError('undeclared dependency')
        for item in by_id[name]['inputs'].values():
            if set(item['projection']) - set(by_id[item['unit']]['outputs']): raise PlanError('undeclared output projection')
    order = []
    while pending:
        ready = sorted((n for n, d in pending.items() if not d), reverse=reverse)
        if not ready: raise PlanError('dependency cycle')
        for name in ready:
            order.append(name); del pending[name]
        for deps in pending.values(): deps.difference_update(ready)
    return order


def optimize_choices(alternatives, evidence_hashes, *, adviser=None, cache=None):
    if not alternatives: raise PlanError('no lawful plan alternative')
    return jev_checkpoints.evaluate_checkpoint(
        checkpoint='MULTI_PATH_NEXT_ACTION',
        input_scope={'question': 'Which already legal task ordering minimizes repeated context and checks?',
                     'choices': {k: 'Legal order ' + ','.join(v) for k, v in alternatives.items()}},
        evidence_hashes=evidence_hashes,
        deterministic_facts={'legal_alternative_hashes': {k: digest(v) for k, v in alternatives.items()},
                             'authority_change_permitted': False}, adviser=adviser, cache=cache,
        skip_reason='deterministic_unique_answer' if len(alternatives) == 1 else None)


def _sealed_payload(plan):
    return {k: v for k, v in plan.items() if k not in ('ledger', 'plan_sha256')}


def _seal(plan):
    plan['plan_sha256'] = digest(_sealed_payload(plan))
    return plan


def compile_plan(root, metadata, intent, inventory, *, units=None, adviser=None, cache=None):
    """The only compiler entry; callers cannot supply a stage list or skip a stage.

    Inventory/work-unit facts are executor discoveries, never user authorization.
    This pure product API cannot certify a native lock; the publication seam does.
    """
    root = Path(root); source = validate_intent(metadata, intent)
    if metadata['task_id'] == MIGRATION_TASK:
        raise PlanError('self-host migration must use pre-task governance')
    policy = _policy(root)
    trace = []
    trace.append(COMPILE_STAGES[0])
    binding = {'task_id': metadata['task_id'], 'task_class': metadata['task_class'],
               'authority_mode': metadata['authority_mode'], 'base_commit': metadata['dispatch_base_commit'],
               'input_blob': metadata['input_blob'], 'intent_sha256': digest(source),
               'compiler_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'policy_sha256': digest(policy), 'mainline_job': metadata['mainline_job'],
               'executor_thread_id': metadata['executor_thread_id'],
               'target_repo': metadata['target_repo'], 'execution_checkout': metadata['execution_checkout'],
               'configured_profile': runtime_levels.resolve_level(metadata['recommended_level'], root)['profile']
                                     if metadata.get('recommended_level') else None}
    trace.append(COMPILE_STAGES[1])
    authority = source['authority_envelope']
    if any(a not in policy['action_owner_routing']['actions'] for a in authority['actions']):
        raise PlanError('unknown authority action')
    trace.append(COMPILE_STAGES[2])
    if set(inventory) - {'reads', 'mutations', 'validations', 'artifacts', 'protected_rollback', 'routing_facts'}:
        raise PlanError('undeclared inventory class')
    for p in inventory['reads'] + inventory['validations']: path_guard(p)
    trace.append(COMPILE_STAGES[3])
    mutations = sorted(set(inventory['mutations']))
    if any(not inside(p, authority['paths']) for p in mutations): raise PlanError('scope exceeds user envelope')
    trace.append(COMPILE_STAGES[4])
    owners = {p: _owner(p, policy) for p in mutations}
    trace.append(COMPILE_STAGES[5])
    if units is None:
        groups = {}
        for p, owner in owners.items(): groups.setdefault(owner, []).append(p)
        if not groups: groups['READ_ONLY'] = []
        units = [{'unit_id': 'U' + str(n), 'goal': source['goal'] + ' / ' + owner,
                  'task_type': metadata['task_class'], 'reads': list(inventory['reads']),
                  'validates': list(inventory['validations']), 'mutates': paths,
                  'reserved': [], 'actions': list(authority['actions']), 'inputs': {},
                  'outputs': ['result'], 'side_effects': list(paths)}
                 for n, (owner, paths) in enumerate(sorted(groups.items()), 1)]
    rows = copy.deepcopy(units)
    for row in rows: _validate_unit(row, authority, policy)
    rows, discovered_routing = _phase_batches(root, binding, rows, inventory.get('routing_facts', {}))
    forbidden = set(source['hard_boundaries']) | set(source['reserved_decisions'])
    if any(set(row['actions']) & forbidden for row in rows):
        raise PlanError('action conflicts with original hard boundary/reserved decision')
    if set(mutations) != {p for r in rows for p in r['mutates']}: raise PlanError('inventory/unit scope mismatch')
    if sum(len(r['mutates']) for r in rows) != len(mutations): raise PlanError('shared mutation requires sequential owning unit')
    order = _topological(rows)
    trace.append(COMPILE_STAGES[6])
    for row in rows: row['skills'] = _unit_skills(row, policy)
    skills = list(dict.fromkeys([PLANNER_SKILL] + [s for r in rows for s in r['skills']]))
    trace.append(COMPILE_STAGES[7])
    protected = bool(inventory.get('protected_rollback'))
    if protected and 'SKILLS/backup/SKILL.md' not in skills:
        raise PlanError('protected rollback must declare the exact protected action')
    rollback = {'mode': 'PROTECTED_SKILL' if protected else 'PINNED_GIT',
                'base_commit': binding['base_commit'], 'physical_copy_required': protected}
    trace.append(COMPILE_STAGES[8])
    cache = {} if cache is None else cache
    routing = _routing_inventory(root, binding, rows, discovered_routing)
    for row in rows:
        row['runtime'] = _route_unit(root, binding, row, cache=cache, routing_facts=routing.get(row['unit_id']))
    trace.append(COMPILE_STAGES[9])
    artifact_map = {}
    for artifact in inventory['artifacts']:
        if set(artifact) != {'identity', 'path', 'fingerprint'} or not artifact['identity']:
            raise PlanError('invalid artifact identity')
        path_guard(artifact['path'])
        if artifact['identity'] in artifact_map or any(a['path'] == artifact['path'] for a in artifact_map.values()):
            raise PlanError('duplicate canonical artifact')
        if not inside(artifact['path'], authority['paths']): raise PlanError('artifact outside authority')
        artifact_map[artifact['identity']] = copy.deepcopy(artifact)
    trace.append(COMPILE_STAGES[10])
    checks = _compile_checks(root, metadata, rows, policy)
    trace.append(COMPILE_STAGES[11])
    terminal_plan = {'mode': 'VERIFY_ONLY', 'acceptance': source['acceptance'],
                     'required_predicates': [c['key'] for c in checks],
                     'fresh_or_reuse': 'Only exact PASS fingerprint; changed or unknown input requires fresh',
                     'ci_ack': 'existing exact-SHA governance.yml / matching control-plane ACK'}
    trace.append(COMPILE_STAGES[12])
    reverse = _topological(rows, reverse=True)
    alternatives = {'CANONICAL': order}
    if reverse != order: alternatives['REVERSE_INDEPENDENT'] = reverse
    advice = optimize_choices(alternatives, {'plan_inputs': digest([binding, rows])}, adviser=adviser, cache=cache)
    choice = (advice.get('result') or {}).get('choice')
    chosen = alternatives.get(choice, order)
    trace.append(COMPILE_STAGES[13])
    positions = {n: i for i, n in enumerate(chosen)}
    if any(positions[i['unit']] >= positions[r['unit_id']] for r in rows for i in r['inputs'].values()):
        raise PlanError('optimized plan violates deterministic dependency order')
    trace.append(COMPILE_STAGES[14])
    plan = {'schema_version': 1, 'binding': binding, 'goal': source['goal'], 'priorities': source['priorities'],
            'hard_boundaries': source['hard_boundaries'], 'authority_envelope': authority,
            'reserved_decisions': source['reserved_decisions'], 'dynamic_branches': source['dynamic_branches'],
            'compiler_trace': trace, 'execution_pipeline': list(EXECUTION_STAGES), 'version': 1,
            'amendments': [], 'units': rows, 'units_by_id': {r['unit_id']: r for r in rows},
            'order': chosen, 'scope_paths': mutations, 'owner_classes': owners, 'skills': skills,
            'rollback': rollback, 'artifact_map': artifact_map, 'checks': checks,
            'terminal_plan': terminal_plan, 'jev': advice,
            'ledger': {'units': {}, 'executions': [], 'reads': {}, 'artifacts': {},
                       'derivations': {}, 'checks': {}, 'retry_binding': None}}
    plan['routing_facts'] = routing
    plan['execution_waves'] = _execution_waves(plan)
    _seal(plan); verify_plan(plan)
    return plan


def _runtime_unit(binding, row, root=None):
    """Project classes select Skills; capability classes select runtime floors."""
    if row.get('runtime_kind') == 'MECHANICAL_METADATA':
        if (row['mutates'] or row['validates'] or row.get('semantic_risks')
                or row['actions'] or row.get('argv') or row['side_effects'] or row.get('output_path')):
            raise PlanError('mechanical metadata cannot hide semantic or material work')
        return work_unit_router.WorkUnit(row['unit_id'], binding['task_id'], row['goal'], 'mechanical',
            dependencies=tuple(i['unit'] for i in row['inputs'].values()),
            lineage=binding['task_id'], domain=row['task_type'], scope_paths=())
    capability = {
        'documentation': 'mechanical', 'research': 'ordinary_research',
        'optimize': 'hard_causal', 'validation': 'pit_semantics',
        'freeze_validation': 'pit_semantics', 'data': 'pit_semantics',
        'research_data': 'pit_semantics', 'performance': 'fixed_replay',
        'profit_sum': 'fixed_replay', 'release': 'terminal_integration',
        'bug': 'bug_fix', 'code_workflow': 'implementation',
        'large_feature': 'architecture', 'architecture_decision': 'architecture',
        'architecture_review': 'architecture', 'governance_audit': 'governance_repair',
        'governance_repair': 'governance_repair', 'repository_cleanup': 'governance_repair',
        'architecture_cleanup': 'governance_repair',
    }.get(row['task_type'])
    if capability is None: raise PlanError('unknown project-to-runtime classification')
    if row.get('runtime_kind'):
        capability = CAPABILITY_KINDS.get(row['runtime_kind'])
        if capability is None: raise PlanError('unknown capability kind')
        owner_policy = _policy(root or Path(__file__).resolve().parents[1])
        protected_owners = {'MODEL_AUTHORITY', 'DATA_AUTHORITY', 'RESEARCH_AUTHORITY',
                            'GOVERNANCE_POLICY_ENFORCEMENT', 'LIFECYCLE_STATE'}
        if any(_owner(p, owner_policy) in protected_owners for p in row['mutates']):
            capability = 'pit_semantics'
    if set(row['actions']) & {'MODEL_VALIDATE', 'MODEL_SEMANTIC_CHANGE', 'DATA_SEMANTIC_CHANGE', 'DATA_CERTIFY'}:
        capability = 'pit_semantics'
    risks = set(row.get('semantic_risks', []))
    if risks: capability = 'pit_semantics'
    return work_unit_router.WorkUnit(row['unit_id'], binding['task_id'], row['goal'], capability,
                                     governance_risk=bool('GOVERNANCE_SEMANTICS' in row['actions'] or 'GOVERNANCE_MEANING' in risks),
                                     dependencies=tuple(i['unit'] for i in row['inputs'].values()),
                                     lineage=binding['task_id'], domain=row['task_type'],
                                     scope_paths=tuple(row['mutates']))


def _routing_inventory(root, binding, rows, facts, *, completed_units=()):
    """Host discoveries are task-local inputs, never scope or activation authority."""
    if not isinstance(facts, dict) or set(facts)-{r['unit_id'] for r in rows}:
        raise PlanError('routing facts name undeclared units')
    result=copy.deepcopy(facts); groups={}; known={}; completed=set(completed_units)
    profiles=runtime_levels.routing_settings(root)['profiles']
    for name,f in result.items():
        if (not isinstance(f,dict) or set(f)-{'mode','lineage','domain','handles','new_agent_reason','baton_pointer','shared_state','activated_thread_id'}
                or f.get('mode') not in {'CHILD','COORDINATOR'}
                or f.get('lineage')!=binding['task_id'] or not isinstance(f.get('domain'),str) or not f['domain']
                or not isinstance(f.get('handles'),list)
                or not isinstance(f.get('shared_state'),list)
                or any(not isinstance(x,str) or not x for x in f['shared_state'])):
            raise PlanError('invalid task-local routing facts')
        if 'activated_thread_id' in f and (f['mode']!='CHILD'
                or not isinstance(f['activated_thread_id'],str) or not f['activated_thread_id']
                or f['activated_thread_id']==binding['executor_thread_id']):
            raise PlanError('invalid host-returned activation thread binding')
        local_known={}
        for h in f['handles']:
            if (not isinstance(h,dict) or set(h)!={'handle','lineage','domain','available','trustworthy','profile'}
                    or any(not isinstance(h.get(k),str) or not h[k] for k in ('handle','lineage','domain'))
                    or type(h['available']) is not bool or type(h['trustworthy']) is not bool
                    or h['profile'] not in profiles): raise PlanError('invalid reusable native capability facts')
            if h['handle']==binding['executor_thread_id']:
                raise PlanError('canonical writer cannot masquerade as reusable child')
            current=local_known if name in completed else known
            if h['handle'] in current and current[h['handle']]!=h:
                raise PlanError('conflicting host facts for one handle')
            current[h['handle']]=h
        if f['mode']=='CHILD' and name not in completed: groups.setdefault((f['lineage'],f['domain']),[]).append(f)
        elif f['mode']=='COORDINATOR' and (f['handles'] or f.get('new_agent_reason') or f.get('baton_pointer')):
            raise PlanError('canonical writer cannot consume child/replacement facts')
    for group, entries in groups.items():
        handles={h['handle']:h for h in known.values() if (h['lineage'],h['domain'])==group}
        # Preserve foreign facts too: they explain rejection without claiming reuse.
        for f in entries:
            f['handles']=sorted({h['handle']:h for h in f['handles']+list(handles.values())}.values(),key=lambda h:h['handle'])
        batons={f.get('baton_pointer') for f in entries if f.get('baton_pointer')}
        if len(batons)>1 and not any(h['available'] and h['trustworthy'] for h in handles.values()):
            raise PlanError('same lineage/domain cannot fan out replacement batons by stage or substep')
    return result


def _execution_waves(plan):
    return work_unit_router.routing_manifest(plan['binding']['task_id'],[r['runtime'] for r in plan['units']],
        completed_units=[n for n,r in plan['ledger']['units'].items() if r['state']=='DONE'])['execution_waves']


def _route_unit(root, binding, row, *, cache, routing_facts=None):
    unit = _runtime_unit(binding, row, root)
    floor, _ = work_unit_router.minimum_floor(unit, root)
    profiles = runtime_levels.routing_settings(root)['profiles']
    configured = binding.get('configured_profile')
    f=_routing_inventory(root,binding,[row],{row['unit_id']:routing_facts})[row['unit_id']] if routing_facts is not None else None
    # Parent configuration bounds the continuing writer. Read-only children
    # retain their own floor and require the existing native activation proof.
    if (not f or f['mode'] != 'CHILD') and configured and profiles.index(configured) < profiles.index(floor):
        raise PlanError('acquired executor below child capability floor; resolve exact-unit capability before execution')
    kwargs={'continuing_owner_handle':binding['executor_thread_id']}
    if f:
        unit=replace(unit,lineage=f['lineage'],domain=f['domain'],
                     read_paths=tuple(row['reads']+row['validates']),shared_state=tuple(f['shared_state']))
        if f['mode']=='CHILD':
            if row['mutates'] or row['side_effects']: raise PlanError('child cannot replace canonical writer')
            handles=[work_unit_router.ReuseHandle(h['handle'],h['lineage'],h['domain'],
                     h['available'] and h['profile']==floor,h['trustworthy']) for h in f['handles']]
            kwargs=dict(handles=handles,new_agent_reason=f.get('new_agent_reason'),baton_pointer=f.get('baton_pointer'))
    else:
        unit=replace(unit,read_paths=tuple(row['reads']+row['validates']))
    if (kwargs.get('continuing_owner_handle') and configured and row['mutates']
            and (row.get('runtime_kind') or 'batch_members' in row)):
        kwargs['continuing_owner_profile'] = configured
    decision=work_unit_router.route_work_unit(unit, root=root, **kwargs, cache=cache,
            evidence_hashes={'unit': digest(row)}, planner_deterministic_floor=True)
    if f:
        decision['routing_mode']=f['mode']
        if 'activated_thread_id' in f: decision['activated_thread_id']=f['activated_thread_id']
    return decision


def verify_routed_activation(decision, native, executor):
    """Explicit routing is enforced against native evidence; labels prove no switch."""
    if not decision.get('routing_mode'): return  # exact-base legacy receipt
    selected=decision['reuse_handle_or_baton_pointer']
    if decision['continuing_owner']:
        if native.get('thread_id')!=executor: raise PlanError('selected canonical writer differs from actual native thread')
    elif decision['reused_agent_or_thread']:
        if native.get('thread_id')!=selected: raise PlanError('actual native activation differs from selected child')
    elif (not decision.get('activated_thread_id') or native.get('thread_id')==executor
            or native.get('thread_id')!=decision['activated_thread_id']
            or not decision.get('new_agent_reason_if_any')):
        raise PlanError('new selected child lacks exact host-returned native activation binding')


def _compile_checks(root, metadata, rows, policy, *, source_predecessors=None):
    checks = {}
    for row in [m for r in rows for m in r.get('batch_members', [r])]:
        md = {'task_class': row['task_type'], 'task_id': metadata['task_id'],
              'dispatch_base_commit': metadata['dispatch_base_commit'],
              'scope_paths': ', '.join(sorted(row['mutates'])),
              'task_actions': ', '.join(row['actions']),
              'use_skills': ', '.join(_unit_skills(row, policy)), 'required_skills': ', '.join(_unit_skills(row, policy))}
        for c in skill_router.selected_check_commands(root, md, policy):
            check = {'key': c['skill'] + ':' + c['id'], 'skill': c['skill'], 'id': c['id'],
             'sources': c.get('sources', []), 'inputs': c.get('inputs', []), 'argv': c['argv'],
             'fingerprint': digest({'definition': c,
                 'source_hashes': {p: source_predecessors[p] if source_predecessors and p in source_predecessors
                                  else skill_router._digest(Path(root)/p) for p in c.get('sources', [])},
                 'skill_semantics': skill_router.skill_semantics_hash(root, c['skill'])}),
             'unknown_inputs_fresh_required': 'inputs' not in c}
            if check['key'] in checks and checks[check['key']] != check:
                raise PlanError('child predicates share identity with unequal definitions')
            checks[check['key']] = check
    return list(checks.values())


def verify_plan(plan):
    if plan.get('schema_version') != 1: raise PlanError('unknown plan schema')
    if plan.get('compiler_trace') != list(COMPILE_STAGES): raise PlanError('compiler order changed or bypassed')
    if plan.get('execution_pipeline') != list(EXECUTION_STAGES): raise PlanError('execution pipeline changed')
    if plan.get('version') != len(plan.get('amendments', [])) + 1:
        raise PlanError('invalid plan version chain')
    for n, event in enumerate(plan['amendments'], 2):
        if event.get('version') != n or not event.get('reason') or not re.fullmatch('[0-9a-f]{64}', event.get('parent_plan_sha256', '')):
            raise PlanError('invalid amendment version/parent binding')
    if digest(_sealed_payload(plan)) != plan.get('plan_sha256'): raise PlanError('sealed plan content changed')
    _topological(plan['units'])
    if plan['units_by_id'] != {u['unit_id']: u for u in plan['units']}: raise PlanError('unit registry mismatch')
    if set(plan['order']) != set(plan['units_by_id']): raise PlanError('undeclared unit order')
    if set(plan['scope_paths']) != {p for r in plan['units'] for p in r['mutates']}:
        raise PlanError('compiled scope mismatch')
    for p in plan['scope_paths']:
        if not inside(p, plan['authority_envelope']['paths']): raise PlanError('authority widened')
    positions = {name: n for n, name in enumerate(plan['order'])}
    if len(positions) != len(plan['units']): raise PlanError('duplicate execution order')
    for row in plan['units']:
        if any(positions[i['unit']] >= positions[row['unit_id']] for i in row['inputs'].values()):
            raise PlanError('execution order violates dependencies')
    return {'status': 'PASS', 'plan_sha256': plan['plan_sha256'], 'version': plan['version']}


def verify_derived_plan(root, plan, *, source_predecessors=None):
    """Re-derive legality; a caller-computed content hash is not a signature."""
    verify_plan(plan); policy = _policy(root)
    _verify_phase_batches(root, plan['binding'], plan['units'], plan.get('routing_facts', {}))
    routing=_routing_inventory(root,plan['binding'],plan['units'],plan.get('routing_facts',{}),
        completed_units=[n for n,r in plan['ledger']['units'].items() if r['state']=='DONE'])
    if routing!=plan.get('routing_facts',{}): raise PlanError('routing facts hide available same-domain handles')
    for row in plan['units']:
        if row['runtime'].get('routing_mode') and row['unit_id'] not in routing:
            raise PlanError('explicit actor lacks task-local routing facts')
        discovered = {k: v for k, v in row.items() if k not in ('skills', 'runtime')}
        _validate_unit(discovered, plan['authority_envelope'], policy)
        if row['skills'] != _unit_skills(discovered, policy): raise PlanError('illegal derived Skill selection')
        model_unit = _runtime_unit(plan['binding'], row, root)
        if row['runtime'].get('task_type') != model_unit.task_type:
            raise PlanError('illegal derived runtime classification')
        floor, _ = work_unit_router.minimum_floor(model_unit, root)
        profiles = runtime_levels.routing_settings(root)['profiles']
        effective = row['runtime'].get('effective_profile')
        if effective not in profiles or profiles.index(effective) < profiles.index(floor):
            raise PlanError('illegal derived runtime floor/manual activation')
        if row['unit_id'] in routing:
            derived=_route_unit(root,plan['binding'],discovered,cache={},routing_facts=routing[row['unit_id']])
            for key in ('routing_mode','reused_agent_or_thread','reuse_handle_or_baton_pointer','continuing_owner',
                        'new_agent_reason_if_any','read_paths','shared_state','lineage','domain','effective_profile','activated_thread_id'):
                if row['runtime'].get(key)!=derived.get(key): raise PlanError('illegal derived actor/runtime routing')
    if 'execution_waves' in plan and plan['execution_waves']!=_execution_waves(plan):
        raise PlanError('illegal derived execution waves')
    expected = list(dict.fromkeys([PLANNER_SKILL] + [s for r in plan['units'] for s in r['skills']]))
    if plan['skills'] != expected: raise PlanError('undeclared task Skill')
    if plan['owner_classes'] != {p: _owner(p, policy) for p in plan['scope_paths']}:
        raise PlanError('illegal derived owner classes')
    md = {'task_id': plan['binding']['task_id'], 'task_class': plan['binding']['task_class'],
          'dispatch_base_commit': plan['binding']['base_commit']}
    if plan['checks'] != _compile_checks(root, md, plan['units'], policy,source_predecessors=source_predecessors):
        raise PlanError('required check definition/source changed or omitted; exact check amendment required')
    if plan['terminal_plan']['required_predicates'] != [c['key'] for c in plan['checks']]:
        raise PlanError('required terminal predicates omitted')
    return {'status': 'PASS'}


def child_contract(plan, unit_id, skill):
    verify_plan(plan)
    if unit_id not in plan['units_by_id']: raise PlanError('undeclared unit')
    row = plan['units_by_id'][unit_id]
    if skill not in row['skills']: raise PlanError('undeclared child Skill')
    contract = {'mode': 'ORCHESTRATED', 'task_id': plan['binding']['task_id'], 'plan_sha256': plan['plan_sha256'],
            'plan_version': plan['version'], 'unit_id': unit_id, 'skill': skill, 'goal': row['goal'],
            'allowed_reads': list(dict.fromkeys(row['reads']+[skill])), 'allowed_mutations': row['mutates'],
            'dependencies': row['inputs'], 'outputs': row['outputs'],
            'reusable_receipts': plan['ledger']['checks'], 'acceptance': plan['terminal_plan']['acceptance']}
    if 'batch_members' in row: contract['execution_steps'] = copy.deepcopy(row['batch_members'])
    return contract


def validate_child_result(contract, result):
    if contract.get('mode') != 'ORCHESTRATED': raise PlanError('invalid child contract')
    if any(k in result for k in ('invoke_skill', 'dispatch_skill', 'sibling', 'new_authority', 'new_scope')):
        raise PlanError('orchestrated child cannot dispatch sibling or alter authority')
    if result.get('status') not in {'DONE', 'LOCAL_REPAIR', 'NEED_CAPABILITY', 'REPLAN_REQUIRED'}:
        raise PlanError('invalid child outcome')
    return copy.deepcopy(result)


def _project(output, projection):
    if not projection: return output
    try: return {key: output[key] for key in projection}
    except (KeyError, TypeError): raise PlanError('declared input projection unavailable') from None


class ExecutionLedger:
    """One plan artifact contains the task ledger. No alternate controller/registry."""
    def __init__(self, plan, *, root=None):
        verify_plan(plan); self.plan = plan; self.root = Path(root) if root else None
        self._read_cache = {}

    def read_once(self, path, slice_bounds, *, reader=None):
        path = Path(path)
        if self.root:
            try: relative = path.resolve().relative_to(self.root.resolve()).as_posix()
            except ValueError: raise PlanError('semantic read outside checkout') from None
            if relative not in {p for u in self.plan['units'] for p in u['reads'] + u['validates']}:
                raise PlanError('semantic read outside compiled scope')
        raw_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        start, end = slice_bounds
        if start < 1 or end < start: raise PlanError('invalid read slice')
        key = digest([str(path.resolve()), raw_hash, start, end])
        if key in self._read_cache: return self._read_cache[key]
        if key in self.plan['ledger']['reads']:
            raise PlanError('semantic read receipt exists; recover the exact semantic baton instead of rereading')
        text = (reader or (lambda p: p.read_text(encoding='utf8')))(path)
        result = '\n'.join(text.splitlines()[start-1:end])
        self._read_cache[key] = result
        self.plan['ledger']['reads'][key] = {'path': str(path), 'content_sha256': raw_hash,
                                           'slice': [start, end], 'semantic_reads': 1}
        return result

    def artifact(self, identity, path, fingerprint):
        path_guard(path); records = self.plan['ledger']['artifacts']
        if not inside(path, self.plan['authority_envelope']['paths']): raise PlanError('artifact outside authority')
        if self.root:
            registered = self.plan['artifact_map'].get(identity)
            if registered != {'identity': identity, 'path': path, 'fingerprint': fingerprint}:
                raise PlanError('artifact identity must be compiled before generation')
        previous = records.get(identity)
        if previous:
            if previous != {'path': path, 'fingerprint': fingerprint}: raise PlanError('canonical artifact conflict')
            return 'REUSED'
        if any(r['path'] == path for r in records.values()): raise PlanError('one canonical path cannot own two identities')
        records[identity] = {'path': path, 'fingerprint': fingerprint}
        return 'CREATED'

    def derive_once(self, identity, definition, inputs, path, generator):
        key = digest([identity, definition, inputs]); records = self.plan['ledger']['derivations']
        if key in records:
            if records[key]['path'] != path: raise PlanError('duplicate data derivation canonical copy')
            return {'execution': 'REUSED', **records[key]}
        self.artifact(identity, path, key)
        result = generator(); records[key] = {'path': path, 'output_fingerprint': digest(result)}
        return {'execution': 'GENERATED', **records[key]}

    def check_once(self, predicate, fingerprint, runner, *, sources=()):
        key = digest([predicate, fingerprint]); records = self.plan['ledger']['checks']
        if key in records and records[key]['state'] == 'PASS':
            return {**records[key], 'execution': 'REUSE_PRIOR_PASS'}
        if key in records: raise PlanError('failed check requires guarded local repair, not silent rerun')
        result = runner()
        records[key] = {**result, 'predicate': predicate, 'fingerprint': fingerprint,
                        'sources': list(sources), 'state': 'PASS' if result.get('exit_code') == 0 else 'FAILED',
                        'execution': 'EXECUTED'}
        if records[key]['state'] != 'PASS': raise PlanError('failed check cannot be reused')
        return records[key]

    def _consumed(self, row):
        records = self.plan['ledger']['units']; result = {}
        for name, item in row['inputs'].items():
            upstream = records.get(item['unit'])
            if not upstream or upstream['state'] != 'DONE': raise PlanError('dependency not complete')
            result[name] = digest(_project(upstream['outputs'], item['projection']))
            for path, fingerprint in upstream.get('material_effects', {}).items():
                if path in row['reads'] + row['validates']:
                    result[name + ':file:' + path] = fingerprint
        return result

    def record_unit(self, unit_id, outputs, *, runtime_profile, mutations=None, skill=None, native_thread_id=None):
        if unit_id not in self.plan['units_by_id']: raise PlanError('undeclared unit')
        row = self.plan['units_by_id'][unit_id]; records = self.plan['ledger']['units']
        if set(outputs) != set(row['outputs']): raise PlanError('undeclared or missing output')
        mutations = row['mutates'] if mutations is None else list(mutations)
        if set(mutations) != set(row['mutates']): raise PlanError('undeclared or omitted material unit mutation')
        if skill is not None and skill not in row['skills']: raise PlanError('undeclared unit Skill')
        if runtime_profile != row['runtime']['effective_profile']: raise PlanError('illegal runtime invocation')
        native = None
        if self.root and (self.root/'.git').exists():
            thread = native_thread_id or self.plan['binding']['executor_thread_id']
            native = runtime_levels.native_runtime(thread, self.root)
            if thread != self.plan['binding']['executor_thread_id']:
                if row['mutates'] or row['side_effects']:
                    raise PlanError('child native runtime cannot replace canonical writer')
                with Path(native['journal']).open('rb') as stream:
                    header = json.loads(stream.readline())['payload']
                spawn = header.get('source', {}).get('subagent', {}).get('thread_spawn', {})
                if (header.get('parent_thread_id') != self.plan['binding']['executor_thread_id']
                        or spawn.get('parent_thread_id') != self.plan['binding']['executor_thread_id']
                        or spawn.get('depth') != 1 or not spawn.get('agent_path')):
                    raise PlanError('child native runtime lacks exact parent provenance')
                native = {**native, 'parent_thread_id':header['parent_thread_id'],
                          'agent_path':spawn['agent_path'], 'unit_id':unit_id,
                          'unit_scope_sha256':digest({k:v for k,v in row.items() if k not in {'runtime','skills'}})}
            expected = runtime_levels.routing_settings(self.root)['details'][runtime_profile]
            if (native['model'], native['reasoning']) != expected:
                raise PlanError('actual native unit runtime differs from invoked profile')
            verify_routed_activation(row['runtime'],native,self.plan['binding']['executor_thread_id'])
        consumed = self._consumed(row); prior = records.get(unit_id)
        amendment = self.plan['amendments'][-1] if self.plan['amendments'] else {}
        if prior and prior['state'] == 'DONE' and not (amendment.get('subject_unit_id') == unit_id
                and amendment.get('kind') == 'LOCAL_RETRY' and prior['plan_version'] < self.plan['version']):
            raise PlanError('unexplained extra execution requires replan')
        record = {'state': 'DONE', 'outputs': copy.deepcopy(outputs), 'output_fingerprint': digest(outputs),
                  'consumed_inputs': consumed, 'runtime_profile': runtime_profile,
                  'mutations': list(mutations), 'skill': skill, 'plan_version': self.plan['version'],
                  'material_effects': self._material_effects(row),
                  'material_text_identities': self._material_text_identities(row), 'native_runtime': native}
        if row['runtime'].get('deterministic_override') == 'CONTINUING_WRITER_CONFIGURED_PROFILE':
            record['escalation_reason'] = 'CONTINUING_WRITER_CONFIGURED_PROFILE'
        records[unit_id] = record
        self.plan['ledger']['executions'].append({'unit_id': unit_id, 'plan_version': self.plan['version'],
                    'output_fingerprint': record['output_fingerprint'], 'consumed_inputs': consumed})
        self._invalidate_changed_consumers(unit_id)
        self._reconcile_waiting()
        return record

    def _invalidate_changed_consumers(self, unit_id):
        records = self.plan['ledger']['units']; affected = []
        for consumer in self.plan['units']:
            name = consumer['unit_id']; current = records.get(name)
            if not current or not any(i['unit'] == unit_id for i in consumer['inputs'].values()): continue
            try: changed = self._consumed(consumer) != current['consumed_inputs']
            except PlanError: continue  # Still waiting on a different incomplete dependency.
            if changed:
                current['state'] = 'INVALIDATED'; affected.append(name)
                for descendant in self._descendants(name):
                    if records.get(descendant, {}).get('state') == 'DONE': records[descendant]['state'] = 'WAIT_INPUT'
        return affected

    def _material_effects(self, row):
        if not self.root: return {}
        result = {}
        for relative in row['side_effects']:
            path = self.root/path_guard(relative)
            if path.is_symlink(): raise PlanError('write-through canonical reference requires explicit replacement')
            result[relative] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else 'ABSENT'
        return result

    @staticmethod
    def _canonical_text(path, raw):
        # Known code/document/tabular text only. NUL or invalid UTF-8 remains
        # raw even with a text suffix; binary suffixes never get this mode.
        if (path.name!='.gitattributes' and path.suffix.lower() not in {'.py', '.ps1', '.md', '.txt', '.json', '.csv', '.yaml', '.yml', '.html', '.css', '.js', '.ts'}) or b'\x00' in raw:
            return None
        try:
            raw.decode('utf8')
        except UnicodeDecodeError:
            return None
        return raw.replace(b'\r\n', b'\n')

    def _material_text_identities(self, row):
        if not self.root: return {}
        result = {}
        for relative in row['side_effects']:
            path = self.root/path_guard(relative)
            if path.is_symlink(): raise PlanError('write-through canonical reference requires explicit replacement')
            if not path.is_file(): continue
            if relative == 'RESULTS/'+self.plan['binding']['task_id']+'.json':
                identity = self._task_manifest_identity(relative, path.read_bytes())
                if identity is None: raise PlanError('canonical task manifest identity missing')
                result[relative] = identity
                continue
            if relative == 'CENTRAL/ACTIVE_JOB_CONTRACT.json':
                identity = self._task_pointer_identity(relative, path.read_bytes())
                if identity is not None:
                    result[relative] = identity
                    continue
            text = self._canonical_text(path, path.read_bytes())
            if text is not None:
                result[relative] = {'hash_mode': 'UTF8_LF', 'sha256': hashlib.sha256(text).hexdigest()}
        return result

    @staticmethod
    def _task_manifest_identity(relative, raw):
        """Hash task substance once; separately verified receipts own packaging.

        This exact root path projection breaks manifest -> plan -> manifest
        self-reference. It does not apply to research evidence or other JSON.
        """
        from tools.job_controller import _decision_json
        match = re.fullmatch(r'RESULTS/([A-Za-z0-9][A-Za-z0-9_.-]*)\.json', relative)
        if not match: return None
        try: package = _decision_json(raw)
        except (ValueError, UnicodeDecodeError): return None
        task_id = match[1]
        if (not isinstance(package, dict) or package.get('task_id') != task_id
                or package.get('terminal_evidence') != 'RESULTS/'+task_id+'.md'
                or package.get('status') not in {'COMPLETE','BLOCKED','FAILED'}
                or any(not re.fullmatch('[a-f0-9]{40}', package.get(k, '')) for k in
                       ('authorized_input_blob','base_commit','original_lock_commit'))):
            return None
        receipt_fields = {'execution_plan','execution_plan_role','current_execution_plan_reference',
                          'skill_completion','plan_acceptance','terminal_repair_proof','terminal_repair_review'}
        substance = {k:v for k,v in package.items() if k not in receipt_fields}
        return {'hash_mode':'TASK_MANIFEST_V1','task_id':task_id,'sha256':digest(substance)}

    @staticmethod
    def _task_pointer_identity(relative, raw):
        """Separate only exact plan transport pins from terminal pointer substance.

        Package/checkpoint verification independently verifies both pins against
        the published Git objects. Job, input, base, scope and every other field
        remain material; active and unrelated JSON retain exact text identities.
        """
        if relative != 'CENTRAL/ACTIVE_JOB_CONTRACT.json': return None
        from tools.job_controller import _decision_json
        try: pointer = _decision_json(raw)
        except (ValueError, UnicodeDecodeError): return None
        if not isinstance(pointer, dict): return None
        current = pointer.get('current_task', {})
        if (pointer.get('schema_version') != 3 or pointer.get('owner') != relative
                or pointer.get('status') not in {'COMPLETE','BLOCKED','FAILED'}
                or not isinstance(current, dict) or not pointer.get('task_id')
                or current.get('task_id') != pointer['task_id'] or current.get('status') != pointer['status']
                or current.get('dispatch_base_commit') != pointer.get('base_commit')
                or any(not isinstance(current.get(k), str) or not re.fullmatch('[a-f0-9]{40}',current[k])
                       for k in ('input_blob','dispatch_base_commit','execution_plan_blob','execution_plan_dispatch_commit'))):
            return None
        substance = copy.deepcopy(pointer)
        for key in ('execution_plan_blob','execution_plan_dispatch_commit'):
            substance['current_task'].pop(key)
        return {'hash_mode':'TASK_POINTER_V1','task_id':pointer['task_id'],'sha256':digest(substance)}

    def _material_effects_match(self, row, record, *, legacy_text_bindings=None):
        actual = self._material_effects(row)
        expected = record.get('material_effects', {})
        text_identities = record.get('material_text_identities', {})
        if set(actual) != set(expected) or not isinstance(text_identities, dict) or set(text_identities) - set(actual):
            return False
        for relative, original_hash in expected.items():
            path = self.root/path_guard(relative)
            raw = path.read_bytes() if path.is_file() else None
            if not self._effect_bytes_match(relative,original_hash,text_identities.get(relative),raw,
                    (legacy_text_bindings or {}).get(relative,{})):
                return False
        return True

    @staticmethod
    def _effect_bytes_match(relative, original_hash, identity, raw, bridge):
        """The same receipt identity rule for Git preparation and physical checks."""
        if isinstance(identity, dict) and identity.get('hash_mode') == 'TASK_MANIFEST_V1':
            return raw is not None and identity == ExecutionLedger._task_manifest_identity(relative, raw)
        if isinstance(identity, dict) and identity.get('hash_mode') == 'TASK_POINTER_V1':
            return raw is not None and identity == ExecutionLedger._task_pointer_identity(relative, raw)
        text = ExecutionLedger._canonical_text(Path(relative),raw) if raw is not None else None
        if identity is not None:
            return (text is not None and isinstance(identity,dict) and set(identity)=={'hash_mode','sha256'}
                and identity['hash_mode']=='UTF8_LF' and identity['sha256']==hashlib.sha256(text).hexdigest())
        actual = hashlib.sha256(raw).hexdigest() if raw is not None else 'ABSENT'
        if actual==original_hash:return True
        if text is None:return False
        # Preserve immutable raw receipts and the existing exact LF/CRLF bridge.
        if any(hashlib.sha256(value).hexdigest()==original_hash for value in (text,text.replace(b'\n',b'\r\n'))):return True
        return (bridge.get('original_raw_sha256')==original_hash and bridge.get('hash_mode')=='UTF8_LF'
            and bridge.get('canonical_sha256')==hashlib.sha256(text).hexdigest())

    def guarded_execute(self, unit_id, store, cause, path, *, outputs_reader, retry_plan=None, runner=None):
        from tools.job_controller import execute_guarded_attempt
        row = self.plan['units_by_id'].get(unit_id)
        if not row: raise PlanError('unit command not compiled')
        if not row.get('argv') and store is None: raise PlanError('unit command not compiled')
        if any(store.binding.get(k) != v for k, v in [('task_id', self.plan['binding']['task_id']),
                ('input_blob', self.plan['binding']['input_blob']), ('base', self.plan['binding']['base_commit'])]):
            raise PlanError('retry store belongs to another task/input/base')
        from tools.retry_guard import effective_plan
        existing = store.read(); closed = effective_plan(existing) if existing else retry_plan
        try: approved = closed[unit_id]['paths'][path]['argv']
        except (TypeError, KeyError): raise PlanError('command absent from immutable retry authority') from None
        if row.get('argv'):
            if approved != row['argv']: raise PlanError('retry command differs from compiled command')
        else:
            if not existing or not self.root: raise PlanError('unit command not compiled')
            verify_retry_bound_command(self.root, self.plan, unit_id, existing, approved)
        if set(closed[unit_id]['scope_paths']) != set(row['mutates']):
            raise PlanError('retry command scope differs from compiled scope')
        self._consumed(row)
        result = execute_guarded_attempt(store, unit_id, cause, path, plan=retry_plan, runner=runner)
        if result['exit_code'] == 0:
            self.record_unit(unit_id, outputs_reader(), runtime_profile=row['runtime']['effective_profile'],
                             mutations=row['mutates'])
        self.plan['ledger']['retry_binding'] = {'store': 'existing RUNNING retry_accounting_b64',
                                               'fingerprint': digest(store.read())}
        return result

    def _descendants(self, unit_id):
        found = set(); frontier = {unit_id}
        while frontier:
            next_set = {u['unit_id'] for u in self.plan['units']
                        if any(i['unit'] in frontier for i in u['inputs'].values())} - found
            found.update(next_set); frontier = next_set
        return found

    def _reconcile_waiting(self):
        records = self.plan['ledger']['units']
        for name in self.plan['order']:
            record = records.get(name)
            if not record or record['state'] != 'WAIT_INPUT': continue
            try: consumed = self._consumed(self.plan['units_by_id'][name])
            except PlanError: continue
            record['state'] = 'DONE' if consumed == record['consumed_inputs'] else 'INVALIDATED'

    def _amend(self, reason, kind, *, subject_unit_id=None, invalidated=(), invalidated_checks=(), added=()):
        if not reason: raise PlanError('amendment requires exact evidence reason')
        parent = self.plan['plan_sha256']; self.plan['version'] += 1
        event = {'version': self.plan['version'], 'parent_plan_sha256': parent, 'kind': kind,
                 'reason': reason, 'invalidated': sorted(invalidated),
                 'invalidated_checks': sorted(invalidated_checks), 'added': list(added), 'subject_unit_id': subject_unit_id}
        self.plan['amendments'].append(event); _seal(self.plan)
        return event

    def replan(self, unit_id, kind, *, reason, outputs=None, sources=()):
        if not reason: raise PlanError('replan requires exact evidence reason')
        if kind not in REPLAN_KINDS or unit_id not in self.plan['units_by_id']:
            raise PlanError('unknown abnormal classification/unit')
        records = self.plan['ledger']['units']; invalidated = []
        if kind in {'PLAN_BREAK', 'UNKNOWN_SIDE_EFFECT'}:
            if unit_id in records: records[unit_id]['state'] = 'QUARANTINED'
            self._amend(reason, kind, subject_unit_id=unit_id, invalidated=[unit_id] + list(self._descendants(unit_id)))
            raise PlanError(kind + ': quarantine; prove the smallest connected boundary before broader replan')
        if kind == 'RESERVED_OR_AUTHORITY_CHANGE': raise PlanError('authority change requires existing reserved user gate')
        if kind == 'EXTERNAL_BASE_DRIFT': raise PlanError('external/base drift: exact affected input boundary not proved')
        if kind == 'CHECKER_OR_POLICY_INVALIDATION':
            affected = []
            for name, record in self.plan['ledger']['checks'].items():
                if set(sources) & set(record.get('sources', [])):
                    record['state'] = 'INVALIDATED'; affected.append(name)
            return self._amend(reason, kind, subject_unit_id=unit_id, invalidated_checks=affected)
        if kind == 'LOCAL_RETRY': return self._amend(reason, kind, subject_unit_id=unit_id)
        old = records.get(unit_id)
        row = self.plan['units_by_id'][unit_id]
        if not old or set(outputs or {}) != set(row['outputs']): raise PlanError('verified material outputs required')
        effects = self._material_effects(row)
        if kind == 'OUTPUT_EQUIVALENT':
            for consumer in self.plan['units']:
                for item in consumer['inputs'].values():
                    if item['unit'] == unit_id and digest(_project(outputs, item['projection'])) != digest(_project(old['outputs'], item['projection'])):
                        raise PlanError('output-equivalence claim false for consumed projection')
                if any(effects.get(p) != old.get('material_effects', {}).get(p)
                       for p in consumer['reads'] + consumer['validates'] if p in effects):
                    raise PlanError('output-equivalence hides changed consumed side effect')
        old.update(outputs=copy.deepcopy(outputs), output_fingerprint=digest(outputs), material_effects=effects,
                   material_text_identities=self._material_text_identities(row))
        invalidated = self._invalidate_changed_consumers(unit_id)
        amendment = self._amend(reason, kind, subject_unit_id=unit_id, invalidated=invalidated)
        old['plan_version'] = self.plan['version']
        self.plan['ledger']['executions'].append({'unit_id': unit_id, 'plan_version': self.plan['version'],
                         'output_fingerprint': old['output_fingerprint'], 'consumed_inputs': old['consumed_inputs']})
        return amendment

    def refresh_checks(self, *, sources, reason):
        """Replace only changed source-bound predicates; retain unrelated receipts."""
        root = self.root or Path(__file__).resolve().parents[1]
        metadata = {'task_id': self.plan['binding']['task_id'],
                    'task_class': self.plan['binding']['task_class'],
                    'dispatch_base_commit': self.plan['binding']['base_commit']}
        current = {c['key']: c for c in _compile_checks(root, metadata, self.plan['units'], _policy(root))}
        if not reason: raise PlanError('check amendment requires exact evidence reason')
        affected = []; replacements = []
        for check in self.plan['checks']:
            new = current.get(check['key'])
            if not new: raise PlanError('required check removed; plan break needs exact capability repair')
            if check['fingerprint'] == new['fingerprint']: continue
            if not (set(sources) & (set(check['sources']) | {check['skill']})):
                raise PlanError('changed check semantics outside proved invalidation boundary')
            replacements.append((check, new)); affected.append(check['key'])
        for check, new in replacements: check.update(new)
        for record in self.plan['ledger']['checks'].values():
            if record.get('predicate') in affected: record['state'] = 'INVALIDATED'
        return self._amend(reason, 'CHECKER_OR_POLICY_INVALIDATION', invalidated_checks=affected)

    def refresh_routing(self, facts, *, reason):
        """Refine pending host facts on the same lock; DONE receipts are immutable."""
        if not reason: raise PlanError('routing amendment requires exact host evidence reason')
        completed={n for n,r in self.plan['ledger']['units'].items() if r['state']=='DONE'}
        if set(facts)&completed: raise PlanError('completed routing cannot be amended')
        root=self.root or Path(__file__).resolve().parents[1]
        merged=copy.deepcopy({**self.plan.get('routing_facts',{}),**facts})
        # A fresh availability observation supersedes the same pending handle fact.
        observed={}
        for f in facts.values():
            for h in f.get('handles',[]):
                if h['handle'] in observed and observed[h['handle']]!=h: raise PlanError('conflicting fresh host facts')
                observed[h['handle']]=h
        for name,f in merged.items():
            if name not in completed: f['handles']=[copy.deepcopy(observed.get(h['handle'],h)) for h in f['handles']]
        routing=_routing_inventory(root,self.plan['binding'],self.plan['units'],merged,completed_units=completed)
        proposed={r['unit_id']:_route_unit(root,self.plan['binding'],
                  {k:v for k,v in r.items() if k not in {'runtime','skills'}},cache={},routing_facts=routing.get(r['unit_id']))
                  for r in self.plan['units'] if r['unit_id'] in routing and r['unit_id'] not in completed}
        for name in completed:
            if routing.get(name)!=self.plan.get('routing_facts',{}).get(name):
                raise PlanError('routing amendment changes completed actor facts')
        affected={n for n,f in routing.items() if f!=self.plan.get('routing_facts',{}).get(n)}
        affected.update(n for n,r in proposed.items() if r!=self.plan['units_by_id'][n]['runtime'])
        self.plan['routing_facts']=routing
        for name,value in proposed.items():
            if name not in completed:
                self.plan['units_by_id'][name]['runtime']=value
                next(r for r in self.plan['units'] if r['unit_id']==name)['runtime']=value
        self.plan['execution_waves']=_execution_waves(self.plan)
        return self._amend(reason,'ROUTING_FACTS',added=sorted(set(facts)|affected))

    def instantiate(self, branch_class, unit, *, reason, routing_facts=None):
        if not reason: raise PlanError('dynamic amendment requires exact evidence reason')
        branch = self.plan['dynamic_branches'].get(branch_class)
        if not branch: raise PlanError('dynamic class is not authorized')
        if unit['task_type'] != branch['task_type']: raise PlanError('dynamic task type widened')
        if any(not inside(p, branch['paths']) for p in unit['mutates']): raise PlanError('dynamic path widened')
        policy = _policy(self.root or Path(__file__).resolve().parents[1])
        _validate_unit(unit, {'paths': branch['paths'], 'actions': branch['actions']}, policy)
        _validate_unit(unit, self.plan['authority_envelope'], policy)
        if unit.get('phase') and not unit.get('branch_effect'):
            raise PlanError('new phased branch requires decision effect and exact evidence')
        if set(unit['actions']) & (set(self.plan['hard_boundaries']) | set(self.plan['reserved_decisions'])):
            raise PlanError('dynamic unit violates original boundary')
        if unit['unit_id'] in self.plan['units_by_id']: raise PlanError('duplicate dynamic unit')
        if set(unit['mutates']) & set(self.plan['scope_paths']): raise PlanError('dynamic unit duplicates canonical writer')
        root = self.root or Path(__file__).resolve().parents[1]
        row = copy.deepcopy(unit)
        if unit.get('phase'):
            if any(r.get('phase')==unit['phase'] for r in self.plan['units']):
                raise PlanError('new phase branch cannot regroup existing contracts; absorb into the milestone')
            remap={r['unit_id']:{'unit':r['unit_id'],'outputs':{p:p for p in r['outputs']}}
                   for r in self.plan['units']+[unit]}
            _topological(self.plan['units']+[unit])
            row=_batch_projection(root,self.plan['binding'],[unit],remap)
        row['skills'] = _unit_skills(row, policy)
        completed={n for n,r in self.plan['ledger']['units'].items() if r['state']=='DONE'}
        supplied=copy.deepcopy(self.plan.get('routing_facts',{}))
        if routing_facts is not None: supplied[row['unit_id']]=copy.deepcopy(routing_facts)
        routing=_routing_inventory(root,self.plan['binding'],self.plan['units']+[row],supplied,completed_units=completed)
        proposed={r['unit_id']:_route_unit(root,self.plan['binding'],
            {k:v for k,v in r.items() if k not in {'runtime','skills'}},cache={},routing_facts=routing[r['unit_id']])
            for r in self.plan['units'] if r['unit_id'] in routing and r['unit_id'] not in completed
            and routing[r['unit_id']]!=self.plan.get('routing_facts',{}).get(r['unit_id'])}
        affected={n for n,f in routing.items() if n!=row['unit_id'] and f!=self.plan.get('routing_facts',{}).get(n)}
        affected.update(n for n,r in proposed.items() if r!=self.plan['units_by_id'][n]['runtime'])
        row['runtime'] = _route_unit(root, self.plan['binding'], row, cache={},routing_facts=routing.get(row['unit_id']))
        _topological(self.plan['units'] + [row])
        if row.get('output_path') and any(a['path'] == row['output_path'] for a in self.plan['artifact_map'].values()):
            raise PlanError('dynamic output duplicates canonical artifact')
        self.plan['units'].append(row); self.plan['units_by_id'][row['unit_id']] = row
        self.plan['order'] = _topological(self.plan['units'])
        self.plan['scope_paths'] = sorted(self.plan['scope_paths'] + row['mutates'])
        self.plan['owner_classes'].update({p: _owner(p, policy) for p in row['mutates']})
        if row.get('output_path'):
            identity = 'OUTPUT:' + row['unit_id']
            self.plan['artifact_map'][identity] = {'identity': identity, 'path': row['output_path'],
                                                  'fingerprint': digest([row['inputs'], row['outputs']])}
        self.plan['skills'] = list(dict.fromkeys(self.plan['skills'] + row['skills']))
        metadata = {'task_id': self.plan['binding']['task_id'], 'task_class': row['task_type'],
                    'dispatch_base_commit': self.plan['binding']['base_commit']}
        # Rebuild only new predicates; equal existing definitions retain their records.
        existing = {c['key']: c for c in self.plan['checks']}
        for c in _compile_checks(root, metadata, [row], policy):
            if c['key'] not in existing: self.plan['checks'].append(c)
        self.plan['terminal_plan']['required_predicates'] = [c['key'] for c in self.plan['checks']]
        self.plan['routing_facts']=routing
        for name,value in proposed.items():
            self.plan['units_by_id'][name]['runtime']=value
            next(r for r in self.plan['units'] if r['unit_id']==name)['runtime']=value
        self.plan['execution_waves']=_execution_waves(self.plan)
        if affected: self._amend(reason,'ROUTING_FACTS',added=sorted(affected))
        return self._amend(reason, 'DYNAMIC_BRANCH', added=[row['unit_id']])


def verify_terminal(plan, facts):
    """Verify the ledger and exact delta without running, redesigning or replanning."""
    verify_plan(plan)
    if facts.get('extra_units') or facts.get('extra_skills'): raise PlanError('undeclared unit or Skill')
    if set(facts.get('changed_paths', [])) - set(plan['scope_paths']) - set(facts.get('implicit_lifecycle_paths', [])):
        raise PlanError('undeclared actual mutation')
    records = plan['ledger']['units']
    if set(records) != set(plan['units_by_id']) or any(r['state'] != 'DONE' for r in records.values()):
        raise PlanError('work ledger/dependency incomplete')
    seen = set()
    for event in plan['ledger']['executions']:
        key = (event['unit_id'], event['plan_version'], digest(event['consumed_inputs']))
        if key in seen: raise PlanError('unexplained extra execution')
        if event['unit_id'] not in plan['units_by_id'] or not 1 <= event['plan_version'] <= plan['version']:
            raise PlanError('undeclared unit execution')
        seen.add(key)
    if set(records) != {e['unit_id'] for e in plan['ledger']['executions']}:
        raise PlanError('DONE without execution evidence')
    ledger = ExecutionLedger(plan)
    for name, record in records.items():
        row = plan['units_by_id'][name]
        if digest(record['outputs']) != record['output_fingerprint']:
            raise PlanError('unit output fingerprint differs from recorded output')
        if ledger._consumed(row) != record['consumed_inputs']: raise PlanError('stale dependency receipt')
        if record['runtime_profile'] != row['runtime']['effective_profile']: raise PlanError('illegal runtime receipt')
        if record.get('skill') is not None and record['skill'] not in row['skills']: raise PlanError('illegal Skill receipt')
        if set(record['mutations']) - set(row['mutates']): raise PlanError('unit mutation not declared')
        last = next(e for e in reversed(plan['ledger']['executions']) if e['unit_id'] == name)
        if last['output_fingerprint'] != record['output_fingerprint'] or last['consumed_inputs'] != record['consumed_inputs']:
            raise PlanError('terminal unit output differs from execution ledger')
    if any(facts.get('acceptance', {}).get(a) is not True for a in plan['terminal_plan']['acceptance']):
        raise PlanError('required acceptance missing/failed')
    receipts = facts.get('check_receipts', {})
    for check in plan['checks']:
        receipt = receipts.get(check['key'], {})
        if receipt.get('state') != 'PASS' or receipt.get('fingerprint') != check['fingerprint']:
            raise PlanError('required check/receipt missing or invalidated')
    paths = [r['path'] for r in plan['ledger']['artifacts'].values()]
    if len(paths) != len(set(paths)): raise PlanError('canonical artifact duplicated')
    for identity, planned in plan['artifact_map'].items():
        if plan['ledger']['artifacts'].get(identity) != {k: planned[k] for k in ('path', 'fingerprint')}:
            raise PlanError('compiled canonical artifact not generated/reused with exact identity')
    declared_checks = {c['key'] for c in plan['checks']}
    if any(r.get('predicate') not in declared_checks for r in plan['ledger']['checks'].values()):
        raise PlanError('unexplained extra check execution')
    return {'status': 'PASS', 'plan_sha256': plan['plan_sha256'], 'plan_version': plan['version'],
            'work_units': len(records), 'fresh_execution': False}


def _git(root, *args):
    result = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True, encoding='utf8')
    if result.returncode: raise PlanError('native Git failed: ' + ' '.join(args))
    return result.stdout.strip()


def base_planner_policy(root, base):
    policy = json.loads(_git(root, 'show', base + ':CENTRAL/SKILL_ROUTING_POLICY.json'))
    configured = policy.get('workflow_projection', {}).get('contract', {}).get('execution_planner')
    if not configured: return None
    # Configuration may land while its self-hosting migration is still pending.
    # Only a terminal product PASS at this exact base can arm future activation.
    result = subprocess.run(['git', 'show', base + ':RESULTS/' + MIGRATION_TASK + '.json'],
                            cwd=root, capture_output=True)
    if result.returncode: return None
    manifest = json.loads(result.stdout)
    if manifest.get('task_id') != MIGRATION_TASK or manifest.get('status') != 'COMPLETE' or manifest.get('planner_product_pass') is not True:
        raise PlanError('Planner activation product evidence invalid')
    return configured


def bootstrap(root, metadata, text, *, base=None):
    """Pre-lock guard only: bind intent. Never compile, mutate or acquire RUNNING."""
    base = base or metadata['dispatch_base_commit']
    enabled = base_planner_policy(root, base)
    required = bool(enabled and metadata.get('execution_scope') == 'ROADMAP_JOB')
    if required and metadata.get('intent_schema') != INTENT_SCHEMA:
        raise PlanError('mandatory Planner requires thin execution intent')
    if metadata.get('intent_schema') == INTENT_SCHEMA:
        validate_intent({**metadata, 'input_blob': metadata.get('input_blob', '0'*40)}, extract_intent(text))
        if not enabled: raise PlanError('Planner not active at exact task base')
        # The migration never executes using its own new product.
        if metadata['task_id'] == MIGRATION_TASK: raise PlanError('self-host authorization forbidden')
        ack = _git(root, 'log', 'origin/gpt-dispatch', '--format=%H', '--fixed-strings',
                   '--grep=ack dispatch ' + MIGRATION_TASK + ' COMPLETE').splitlines()
        if not ack: raise PlanError('Planner activation requires migration COMPLETE / exact CI / ACK')
        state = skill_router._parse_metadata(_git(root, 'show', ack[0] + ':CENTRAL/CODEX_JOB_STATE.md'))
        if state.get('task_id') != MIGRATION_TASK or state.get('status') != 'COMPLETE':
            raise PlanError('migration ACK identity invalid')
        return {'status': 'PASS', 'mode': INTENT_SCHEMA, 'selected_skills': [PLANNER_SKILL],
                'canonical_mutations_allowed': False, 'next_entry': 'execution_planner compile'}
    return {'status': 'PASS', 'mode': 'EXACT_BASE_LEGACY', 'selected_skills': None}


def compiled_metadata(metadata, plan, *, root=None):
    verify_plan(plan)
    for field, key in [('task_id', 'task_id'), ('task_class', 'task_class'), ('authority_mode','authority_mode'),
                       ('dispatch_base_commit', 'base_commit'),
                       ('input_blob', 'input_blob'), ('executor_thread_id', 'executor_thread_id'),
                       ('mainline_job', 'mainline_job'), ('target_repo', 'target_repo'),
                       ('execution_checkout', 'execution_checkout')]:
        if metadata.get(field) != plan['binding'][key]: raise PlanError('plan/intent identity mismatch')
    configured = runtime_levels.resolve_level(metadata['recommended_level'], root or Path(__file__).resolve().parents[1])['profile'] if metadata.get('recommended_level') else None
    if configured != plan['binding'].get('configured_profile'):
        raise PlanError('plan/runtime configuration differs from original intent')
    return {**metadata, 'scope_paths': ', '.join(plan['scope_paths']),
            'task_actions': ', '.join(dict.fromkeys(a for u in plan['units'] for a in u['actions'])),
            'use_skills': ', '.join(plan['skills']), 'required_skills': ', '.join(plan['skills']),
            'planner_compiled': 'true'}


RETRY_APPEND_PATHS = {'tools/retry_guard.py', 'tests/test_bounded_retry_routing.py',
                      'tools/execution_planner.py', 'tests/test_execution_planner.py'}


def _exact_object(root, commit, path):
    if not re.fullmatch('[0-9a-f]{40}', commit or ''):
        raise PlanError('retry append exact publication missing')
    if subprocess.run(['git', 'cat-file', '-e', commit + '^{commit}'], cwd=root,
                      capture_output=True).returncode:
        subprocess.run(['git', 'fetch', '--no-tags', '--depth=1', 'origin', commit],
                       cwd=root, check=True, capture_output=True)
    path_guard(path)
    return _git(root, 'show', commit + ':' + path)


def _retry_append_authority(root, binding, publication):
    from tools.job_controller import _decision_json
    state = skill_router._parse_metadata(_exact_object(root, publication, 'CENTRAL/CODEX_JOB_STATE.md'))
    path = state.get('retry_journal_append_grant', '')
    if not path.startswith('DATA/Download/' + binding['task_id'] + '/') or not path.endswith('.json'):
        raise PlanError('retry append grant owner mismatch')
    grant = _decision_json(_exact_object(root, publication, path))
    blob = _git(root, 'rev-parse', publication + ':' + path)
    permit = grant.get('one_time_bounded_repair', {})
    if (grant.get('schema_version') != 1 or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR'
            or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
            or not grant['user_authority'].get('original_user_message')
            or grant.get('preserve_status') != 'RUNNING' or grant.get('preserve_research_intent') is not True
            or grant.get('no_new_top_level_task') is not True or grant.get('no_second_preflight') is not True
            or grant.get('no_retry_budget_reset') is not True or permit.get('authorized') is not True
            or type(permit.get('max_consumptions')) is not int or permit['max_consumptions'] != 1
            or len(permit.get('allowed_main_paths', [])) != 4
            or set(permit['allowed_main_paths']) != RETRY_APPEND_PATHS
            or set(permit.get('allowed_control_plane_paths', [])) != {'CENTRAL/CODEX_JOB_STATE.md', path}):
        raise PlanError('retry append exact four-file one-use authority missing')
    for field, key in [('task_id','task_id'), ('current_input_blob','input_blob'),
                       ('running_main_base','base_commit'), ('executor_thread_id','executor_thread_id'),
                       ('execution_checkout','execution_checkout'), ('target_repo','target_repo'),
                       ('preserve_job','mainline_job')]:
        if grant.get(field) != binding[key]: raise PlanError('retry append foreign identity: ' + field)
    if (state.get('status') != 'RUNNING' or state.get('retry_journal_append_grant_consumed') != 'false'
            or state.get('retry_journal_append_grant_blob') != blob
            or not grant.get('authorization_id')
            or state.get('retry_journal_append_authorization_id') != grant['authorization_id']
            or any(state.get(k) != binding[v] for k,v in [('task_id','task_id'),
                ('running_input_blob','input_blob'), ('running_main_base','base_commit'),
                ('executor_thread_id','executor_thread_id')])
            or _git(root,'rev-parse',publication + ':CENTRAL/CODEX_INPUT.md') != binding['input_blob']):
        raise PlanError('retry append coordinator publication mismatch')
    parents = re.findall(r'^parent ([0-9a-f]{40})$', _git(root,'cat-file','-p',publication), re.M)
    if parents != [grant.get('expected_dispatch_head')]:
        raise PlanError('retry append publication parent mismatch')
    original = _decision_json(_exact_object(root, publication, state['execution_plan_path']))
    pin = grant.get('preserve_execution_plan', {})
    if (pin != {'path':state['execution_plan_path'], 'blob':state['execution_plan_blob'],
                'version':original['version'], 'sha256':original['plan_sha256']}
            or original['binding'] != binding
            or _git(root,'rev-parse',publication + ':' + pin['path']) != pin['blob']):
        raise PlanError('retry append original plan pin mismatch')
    lock = skill_router._parse_metadata(_exact_object(root,grant.get('original_lock_commit'), 'CENTRAL/CODEX_JOB_STATE.md'))
    lock_binding = {'task_id':binding['task_id'],
        'running_input_blob':state.get('planner_repair_prior_input_blob', binding['input_blob']),
        'running_main_base':state.get('planner_repair_prior_base', binding['base_commit'])}
    if (lock.get('status') != 'RUNNING' or any(lock.get(k) != v for k,v in lock_binding.items())
            or (state.get('planner_repair_original_lock_commit') is not None
                and state['planner_repair_original_lock_commit'] != grant['original_lock_commit'])):
        raise PlanError('retry append original lock mismatch')
    return grant, blob, state, original


def _compiled_retry_definition(root, plan, unit_id, argv, *, grant=None):
    import sys
    root = Path(root)
    row = plan['units_by_id'].get(unit_id)
    if not row or plan['ledger']['units'].get(unit_id,{}).get('state') == 'DONE':
        raise PlanError('retry registration requires an unexecuted compiled unit')
    discovered = {k:v for k,v in row.items() if k not in ('skills','runtime')}
    _validate_unit({**discovered,'argv':argv}, plan['authority_envelope'], _policy(root))
    if set(row['actions']) & (set(plan['hard_boundaries']) | set(plan['reserved_decisions'])):
        raise PlanError('retry registration violates original boundaries')
    if row.get('argv'):
        if argv != row['argv']: raise PlanError('retry registration compiled command mismatch')
    elif grant and 'command_bindings' in grant:
        bindings=grant['command_bindings']
        if (not isinstance(bindings,list) or len(bindings)!=2
                or {c.get('unit_id') for c in bindings}!={'R5_HELD_COST','R5_HELD_REMOVAL'}
                or any(set(c)!={'unit_id','module','protocol','report','output'} for c in bindings)):
            raise PlanError('fixed replay requires exact two-unit batch authority')
        command=next((c for c in bindings if c['unit_id']==unit_id),None)
        if not command: raise PlanError('unit absent from fixed replay batch authority')
        # Registration checks the owner's native Python separately; CI verifies its durable argv.
        if not re.fullmatch(r'(?:[A-Za-z]:[\\/]|/).*[\\/]python(?:[0-9]+(?:\.[0-9]+)*)?(?:\.exe)?',argv[0],re.I):
            raise PlanError('fixed replay requires an absolute Python interpreter')
        expected=[argv[0],'-X','utf8','-m',command['module'],'--repo',plan['binding']['execution_checkout'],
            '--protocol',command['protocol'],'--report',command['report'],'--output',command['output'],'--unit-id',unit_id]
        if argv!=expected: raise PlanError('fixed replay ordered command differs from authority')
        source=command['module'].replace('.','/')+'.py'
        if (not re.fullmatch(r'CODE\.research\.[A-Za-z_][A-Za-z_0-9]*',command['module'])
                or source not in row['reads'] or command['protocol'] not in row['reads']
                or command['report']!=row.get('output_path') or command['report'] not in row['mutates']):
            raise PlanError('fixed replay source/protocol/report outside compiled unit')
        data=[p for p in row['mutates'] if p.startswith('DATA/')]
        if not data or {str(Path(p).parent).replace('\\','/') for p in data}!={command['output']}:
            raise PlanError('fixed replay DATA output is not its unique compiled parent')
        for p in (source,command['protocol']):
            target=root/path_guard(p)
            if (not target.is_file() or any(q.is_symlink() for q in (target,*target.parents)
                    if q==root or q.is_relative_to(root))):
                raise PlanError('fixed replay declared input absent or redirected')
        path_guard(command['report']);path_guard(command['output'])
    else:
        if (len(argv) != 7 or argv[0].replace('\\','/').rsplit('/',1)[-1].lower() not in ('python','python3','python.exe')
                or argv[1:4] != ['-X','utf8','-m'] or argv[5] != '--repo'
                or argv[6].replace('\\','/').rstrip('/').casefold() != plan['binding']['execution_checkout'].replace('\\','/').rstrip('/').casefold()
                or not re.fullmatch(r'CODE\.research\.[A-Za-z_][A-Za-z_0-9]*',argv[4])):
            raise PlanError('retry registration command is not an exact source module')
        source = argv[4].replace('.','/') + '.py'
        if source not in row['reads'] or not (root/source).is_file() or (root/source).is_symlink():
            raise PlanError('retry registration undeclared/redirected command source')
    return {'goal':row['goal'], 'scope_paths':row['mutates'],
        'roots':{'SOURCE_BOUND_RESEARCH_PROTOCOL':{'cause':row['goal']}},
        'paths':{'CANONICAL_SOURCE_BOUND_ENGINE':{'mechanism':'Exact compiled unit source command',
            'assumption':'Published intent, dependency projections and source guards remain binding',
            'disposition':'AUTHORIZED_ACTIONABLE', 'unblock':'Lawful scoped causal repair under unchanged retry limits',
            'argv':list(argv)}}}


def checked_retry_registration(root, ledger, unit_id, publication, grant_publication, argv):
    """Bind a new journal definition to the sole published compiled unit.

    Commands missing from older manual-child rows are admitted only as a direct
    Python module already in that row's exact research source reads. No shell,
    parameter override, new source or broadened output is admitted here.
    """
    import sys
    from tools.retry_guard import decode
    root = Path(root)
    state = skill_router._parse_metadata(_exact_object(root,publication,'CENTRAL/CODEX_JOB_STATE.md'))
    plan = json.loads(_exact_object(root,publication,state['execution_plan_path']))
    verify_derived_plan(root,plan)
    grant, blob, grant_state, original = _retry_append_authority(root,plan['binding'],grant_publication)
    live = skill_router._parse_metadata(_git(root,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))
    if (live.get('status') != 'RUNNING' or live.get('executor_status') != 'ACTIVE'
            or any(live.get(k) != state.get(k) for k in ('task_id','running_input_blob','running_main_base',
                 'executor_thread_id','execution_checkout','execution_plan_blob','execution_plan_version','execution_plan_sha256'))
            or decode(live.get('retry_accounting_b64')) != ledger):
        raise PlanError('retry registration requires fresh owned journal/current plan')
    if _git(root,'rev-parse',publication + ':' + state['execution_plan_path']) != state['execution_plan_blob']:
        raise PlanError('retry registration plan publication mismatch')
    journal_binding={'task_id':plan['binding']['task_id'], 'input_blob':plan['binding']['input_blob'],
            'base':plan['binding']['base_commit'], 'ingress_blob':_git(root,'rev-parse',publication + ':' + state['ingress'])}
    if ((ledger is None and 'command_bindings' not in grant)
            or (ledger is not None and ledger['binding']!=journal_binding)):
        raise PlanError('retry registration immutable journal binding mismatch')
    text = _git(root,'cat-file','blob',plan['binding']['input_blob'])
    md = {**skill_router._parse_metadata(text), 'input_blob':plan['binding']['input_blob']}
    compiled_metadata(md,plan,root=root)
    intent = validate_intent(md,extract_intent(text))
    if (plan['binding']['intent_sha256'] != digest(intent)
            or any(plan[k] != intent[k] for k in ('goal','priorities','authority_envelope','hard_boundaries',
                                                 'reserved_decisions','dynamic_branches'))
            or plan['terminal_plan']['acceptance'] != intent['acceptance']):
        raise PlanError('retry registration changes original intent')
    definition = _compiled_retry_definition(root,plan,unit_id,argv,grant=grant)
    row = plan['units_by_id'][unit_id]
    if not row.get('argv') and Path(argv[0]).resolve() != Path(sys.executable).resolve():
        raise PlanError('retry registration requires the current native Python command')
    ExecutionLedger(plan,root=root)._consumed(row)
    if live.get('retry_journal_append_grant') != grant_state['retry_journal_append_grant']:
        raise PlanError('retry registration authority owner changed')
    receipt = json.loads(_git(root,'show','origin/gpt-dispatch:' + live['retry_journal_append_grant']))
    if {k:v for k,v in receipt.items() if k != 'consumption'} != grant:
        raise PlanError('retry registration original grant changed')
    if live.get('retry_journal_append_grant_consumed') == 'false':
        if receipt != grant or live.get('retry_journal_append_grant_blob') != blob:
            raise PlanError('retry registration unconsumed authority drift')
    elif live.get('retry_journal_append_grant_consumed') == 'true':
        pointer = json.loads((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))['current_task']
        if (pointer.get('retry_journal_append_grant_publication_commit') != grant_publication
                or pointer.get('retry_journal_append_grant_blob') != live.get('retry_journal_append_grant_blob')):
            raise PlanError('retry registration exact consumed capability proof missing')
        terminal_replacements, terminal_base, _ = _terminal_reference_repair(root,plan,pointer)
        _retry_append_repair(root,plan,pointer,
            successor_replacements=terminal_replacements, successor_base=terminal_base)
    else:
        raise PlanError('retry registration capability consumption state missing')
    result={'definition':definition, 'plan_blob':state['execution_plan_blob'],
            'plan_sha256':plan['plan_sha256'], 'unit_sha256':digest(row),
            'original_lock_commit':grant['original_lock_commit'], 'authorization_blob':blob}
    if 'command_bindings' in grant:
        if (state['execution_plan_blob']!=grant['preserve_execution_plan']['blob']
                or live.get('retry_journal_append_grant_consumed')!='false'
                or decode(grant_state.get('retry_accounting_b64'))!=ledger):
            raise PlanError('fixed replay binding requires original unconsumed plan/grant')
        result['binding']=journal_binding
    return result


def verify_retry_bound_command(root, plan, unit_id, journal, argv):
    """Missing argv uses only the exact batch proved by consumed Git authority."""
    from tools.retry_guard import effective_plan,decode
    import sys
    if plan['ledger']['units'].get(unit_id,{}).get('state')=='DONE':
        raise PlanError('checked command requires a pending compiled unit')
    if Path(argv[0]).resolve()!=Path(sys.executable).resolve():
        raise PlanError('checked execution requires the bound native Python command')
    matches=[e for e in journal['events'] if e.get('kind')=='REGISTER_WORK_UNITS'
             and unit_id in {b.get('unit') for b in e.get('bindings',[])}]
    if len(matches)!=1: raise PlanError('missing or ambiguous durable checked command binding')
    event=matches[0];grant,blob,state,original=_retry_append_authority(root,plan['binding'],event['grant_publication_commit'])
    live=skill_router._parse_metadata(_git(root,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md'))
    if (live.get('status')!='RUNNING' or live.get('executor_status')!='ACTIVE'
            or live.get('retry_journal_append_grant_consumed')!='true'
            or decode(live.get('retry_accounting_b64'))!=journal
            or any(live.get(k)!=plan['binding'][v] for k,v in [('task_id','task_id'),
                ('running_input_blob','input_blob'),('running_main_base','base_commit'),('executor_thread_id','executor_thread_id')])):
        raise PlanError('checked command requires exact owned consumed ACTIVE lock')
    pointer=json.loads((Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
    proof=pointer.get('current_task',{})
    if any(proof.get(k)!=plan['binding'][v] for k,v in [('task_id','task_id'),('input_blob','input_blob'),
            ('dispatch_base_commit','base_commit'),('executor_thread_id','executor_thread_id')]):
        raise PlanError('checked command current task pointer mismatch')
    if (live.get('retry_journal_append_grant')!=state['retry_journal_append_grant']
            or live.get('retry_journal_append_grant_publication_commit')!=event['grant_publication_commit']
            or live.get('retry_journal_append_authorization_id')!=grant['authorization_id']
            or live.get('retry_journal_append_grant_blob')!=proof.get('retry_journal_append_grant_blob')
            or _git(root,'rev-parse','origin/gpt-dispatch:'+state['retry_journal_append_grant'])
                !=proof.get('retry_journal_append_grant_blob')):
        raise PlanError('checked command live consumed receipt mismatch')
    _retry_append_repair(root,plan,proof)
    if proof.get('retry_journal_append_grant_publication_commit')!=event['grant_publication_commit']:
        raise PlanError('checked command lacks matching consumed capability proof')
    entry=next(b for b in event['bindings'] if b['unit']==unit_id)
    expected_binding={'task_id':plan['binding']['task_id'],'input_blob':plan['binding']['input_blob'],
        'base':plan['binding']['base_commit'],'ingress_blob':_git(root,'rev-parse',event['publication_commit']+':'+state['ingress'])}
    if (journal['binding']!=expected_binding or entry['unit_sha256']!=digest(plan['units_by_id'][unit_id])
            or entry['plan_sha256']!=grant['preserve_execution_plan']['sha256']
            or entry['plan_blob']!=grant['preserve_execution_plan']['blob']
            or entry['authorization_blob']!=blob or entry['argv']!=argv
            or entry['definition']!=_compiled_retry_definition(root,original,unit_id,argv,grant=grant)
            or effective_plan(journal)[unit_id]!=entry['definition']):
        raise PlanError('durable checked command task/plan/unit/grant/scope mismatch')
    return True


def _retry_lineage_ancestor(root, tip, publication, lock):
    """Raw immutable parents retain exact reachability through shallow boundaries."""
    visited=set()
    while tip!=publication:
        if tip in visited or tip==lock:raise PlanError('retry batch lineage publication is not an ancestor')
        visited.add(tip);_exact_object(root,tip,'CENTRAL/CODEX_JOB_STATE.md')
        parents=re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',tip),re.M)
        if len(parents)!=1:raise PlanError('retry batch lineage publication is not an ancestor')
        tip=parents[0]


def _retry_batch_lineage(root, plan, grant, grant_blob, publication, pointer, checkpoint):
    """Only the published V2 two-owner checkpoint may precede this batch repair."""
    from tools.job_controller import _decision_json
    from tools.job_authority import load_effective_authority
    import tempfile
    root=Path(root);b=plan['binding'];base=b['base_commit']
    path='DATA/Download/'+b['task_id']+'/command-binding-checkpoint-lineage-v2-authorization.json'
    def at(c,p):return _decision_json(_exact_object(root,c,p))
    def parents(c,object_path='CENTRAL/ACTIVE_JOB_CONTRACT.json'):
        _exact_object(root,c,object_path)
        return re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',c),re.M)
    def paths(a,c,object_path='CENTRAL/ACTIVE_JOB_CONTRACT.json'):
        for commit in (a,c):_exact_object(root,commit,object_path)
        return set(_git(root,'diff','--name-only',a,c).splitlines())
    g=at(publication,path);blob=_git(root,'rev-parse',publication+':'+path)
    permit=g.get('one_time_bounded_repair',{});pin=g.get('current_plan',{})
    if (g.get('schema_version')!=1 or g.get('kind')!='USER_EXPLICIT_SAME_LOCK_SUCCESSOR_REPAIR_AUTHORIZATION'
            or not g.get('authorization_id') or g.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
            or not g['user_authority'].get('original_user_message') or permit.get('authorized') is not True
            or type(permit.get('max_consumptions')) is not int or permit['max_consumptions']!=1
            or g.get('consumption')!={'count':0}
            or any(g.get(k) is not True for k in ('no_new_top_level_task','no_second_preflight','no_retry_budget_reset'))):
        raise PlanError('retry lineage exact unconsumed V2 authority missing')
    for k,key in [('task_id','task_id'),('input_blob','input_blob'),('base_commit','base_commit'),
                  ('executor_thread_id','executor_thread_id'),('execution_checkout','execution_checkout'),('target_repo','target_repo')]:
        if g.get(k)!=b[key]:raise PlanError('retry lineage foreign identity: '+k)
    if g.get('original_lock_commit')!=grant['original_lock_commit'] or g.get('observed_main_head')!=base:
        raise PlanError('retry lineage original base/lock mismatch')
    if (set(pin)!={'path','publication_commit','version','blob','sha256'} or pin.get('version')!=1
            or {k:pin[k] for k in ('path','version','blob','sha256')}!=grant['preserve_execution_plan']
            or at(pin['publication_commit'],pin['path'])!=plan
            or _git(root,'rev-parse',pin['publication_commit']+':'+pin['path'])!=pin['blob']):
        raise PlanError('retry lineage frozen plan mismatch')
    command=g.get('predecessor_command_grant',{});old=g.get('predecessor_lineage_grant',{})
    for predecessor in (command,old):at(predecessor.get('publication_commit'),predecessor.get('path'))
    state=skill_router._parse_metadata(_exact_object(root,publication,'CENTRAL/CODEX_JOB_STATE.md'))
    pending=g.get('pending_dispatch_head');prior=skill_router._parse_metadata(_exact_object(root,pending,'CENTRAL/CODEX_JOB_STATE.md'))
    if (parents(publication,'CENTRAL/CODEX_JOB_STATE.md')!=[pending]
            or paths(pending,publication,'CENTRAL/CODEX_JOB_STATE.md')!={path}
            or state!=prior or state.get('status')!='RUNNING' or state.get('executor_status')!='PENDING'
            or _git(root,'rev-parse',publication+':CENTRAL/CODEX_INPUT.md')!=b['input_blob']
            or state.get('execution_plan_blob')!=pin['blob'] or state.get('running_main_base')!=base
            or state.get('task_id')!=b['task_id'] or state.get('executor_thread_id')!=b['executor_thread_id']
            or command.get('must_remain_unconsumed') is not True or old.get('must_remain_unconsumed') is not True
            or command.get('authorization_id')!=grant['authorization_id'] or command.get('blob')!=grant_blob
            or state.get('retry_journal_append_grant')!=command.get('path')
            or state.get('retry_journal_append_grant_consumed')!='false'
            or _git(root,'rev-parse',command.get('publication_commit','')+':'+command.get('path',''))!=grant_blob
            or _git(root,'rev-parse',publication+':'+command['path'])!=grant_blob
            or state.get('command_binding_lineage_grant')!=old.get('path')
            or state.get('command_binding_lineage_grant_consumed')!='false'
            or _git(root,'rev-parse',old.get('publication_commit','')+':'+old.get('path',''))!=old.get('blob')
            or _git(root,'rev-parse',publication+':'+old['path'])!=old['blob']):
        raise PlanError('retry lineage publication or predecessor mismatch')
    pc=permit.get('pointer_checkpoint',{});rc=permit.get('repair_checkpoint',{})
    owners={'CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json'}
    if (pc.get('required_parent')!=base or len(pc.get('allowed_main_paths',[]))!=2 or set(pc['allowed_main_paths'])!=owners
            or pc.get('require_running_checkpoint_verifier_pass') is not True
            or pc.get('require_effective_authority_verifier_pass') is not True or pc.get('require_lifecycle_tests_pass')!=15
            or rc.get('required_parent')!='VERIFIED_TWO_FILE_POINTER_CHECKPOINT'
            or len(rc.get('allowed_main_paths',[]))!=4 or set(rc['allowed_main_paths'])!=RETRY_APPEND_PATHS
            or rc.get('preserve_before_source_from')!=base
            or parents(pointer)!=[base] or paths(base,pointer)!=owners
            or parents(checkpoint)!=[pointer] or paths(pointer,checkpoint)!=RETRY_APPEND_PATHS):
        raise PlanError('retry lineage exact two-file/four-file checkpoint mismatch')
    before=at(base,'CENTRAL/MAINLINE_AUTHORIZATION.json');after=at(pointer,'CENTRAL/MAINLINE_AUTHORIZATION.json')
    expected_delta={'active_task_id':{'before':None,'after':b['task_id']},
                    'active_task_status':{'before':'BLOCKED','after':'RUNNING'},'all_other_fields':'BYTE_SEMANTICALLY_UNCHANGED'}
    if (pc.get('mainline_authorization_exact_delta')!=expected_delta
            or any(before.get(k)!=v['before'] or after.get(k)!=v['after'] for k,v in expected_delta.items() if k!='all_other_fields')
            or {k:v for k,v in before.items() if k not in ('active_task_id','active_task_status')}
                !={k:v for k,v in after.items() if k not in ('active_task_id','active_task_status')}):
        raise PlanError('retry lineage authorization changed outside exact two fields')
    old_pointer=at(base,'CENTRAL/ACTIVE_JOB_CONTRACT.json');p=at(pointer,'CENTRAL/ACTIVE_JOB_CONTRACT.json');m=p.get('current_task',{})
    if ({k:v for k,v in old_pointer.items() if k not in ('status','task_id','current_task','base_commit')}
            !={k:v for k,v in p.items() if k not in ('status','task_id','current_task','base_commit')}
            or p.get('status')!='ACTIVE' or p.get('task_id')!=b['task_id'] or p.get('base_commit')!=base
            or m.get('status')!='RUNNING' or m.get('task_id')!=b['task_id'] or m.get('input_blob')!=b['input_blob']
            or m.get('dispatch_lock_commit')!=grant['original_lock_commit'] or m.get('executor_thread_id')!=b['executor_thread_id']
            or m.get('execution_plan_blob')!=pin['blob'] or m.get('execution_plan_sha256')!=pin['sha256']):
        raise PlanError('retry lineage canonical task pointer mismatch')
    if skill_router.verify_running_checkpoint(root,p).get('status')!='PASS':raise PlanError('retry lineage running verifier failed')
    with tempfile.TemporaryDirectory(prefix='tw-stock-exact-authority-') as temporary:
        owner_root=Path(temporary);(owner_root/'CENTRAL').mkdir()
        for relative in ('CENTRAL/SPEC.md','CENTRAL/ROADMAP.md',*sorted(owners)):
            (owner_root/relative).write_text(_exact_object(root,pointer,relative),encoding='utf8')
        try:load_effective_authority(owner_root)
        except ValueError as error:raise PlanError('retry lineage effective authority: '+str(error)) from error
    for relative in RETRY_APPEND_PATHS:
        if _git(root,'rev-parse',base+':'+relative)!=_git(root,'rev-parse',pointer+':'+relative):
            raise PlanError('retry lineage pointer altered repair source')
    return {'publication_commit':publication,'grant_path':path,'original_authorization_blob':blob,
            'pointer_checkpoint':pointer,'authorization_id':g['authorization_id']}


def _retry_append_repair(root, plan, proof, *, successor_replacements=None, successor_base=None):
    """Verify the fourth repair stage, retaining all earlier protected grants."""
    from tools.retry_guard import decode, digest as retry_digest
    publication = proof.get('retry_journal_append_grant_publication_commit')
    if not publication: return {}, None, set()
    grant, blob, state, original_plan = _retry_append_authority(root,plan['binding'],publication)
    if (proof.get('retry_journal_append_original_authorization_blob') != blob
            or proof.get('retry_journal_append_authorization_id') != grant['authorization_id']
            or proof.get('dispatch_lock_commit') != grant['original_lock_commit']):
        raise PlanError('retry append exact proof mismatch')
    commit = proof.get('retry_journal_append_consumption_commit')
    path = state['retry_journal_append_grant']
    receipt = json.loads(_exact_object(root,commit,path));record = receipt.get('consumption',{})
    consumed_state = skill_router._parse_metadata(_exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md'))
    if ({k:v for k,v in receipt.items() if k != 'consumption'} != grant
            or type(record.get('count')) is not int or record['count'] != 1
            or record.get('original_authorization_blob') != blob
            or _git(root,'rev-parse',commit + ':' + path) != proof.get('retry_journal_append_grant_blob')
            or consumed_state.get('retry_journal_append_grant_consumed') != 'true'
            or consumed_state.get('retry_journal_append_grant_blob') != proof['retry_journal_append_grant_blob']
            or _git(root,'rev-parse',commit + ':CENTRAL/CODEX_INPUT.md') != plan['binding']['input_blob']):
        raise PlanError('retry append durable consumption mismatch')
    for key,value in state.items():
        if ('grant' in key and not key.startswith('retry_journal_append_')) or key in (
                'task_id','running_input_blob','running_main_base','executor_thread_id','execution_checkout'):
            if consumed_state.get(key) != value: raise PlanError('retry append prior authority rewritten')
        if key.endswith('_grant') and key != 'retry_journal_append_grant':
            if _git(root,'rev-parse',publication + ':' + value) != _git(root,'rev-parse',commit + ':' + value):
                raise PlanError('retry append prior consumed grant rewritten')
    before = decode(state.get('retry_accounting_b64'));after = decode(consumed_state.get('retry_accounting_b64'))
    batch = 'command_bindings' in grant
    if batch:
        verify_plan(plan)
        if plan['plan_sha256']!=original_plan['plan_sha256']:
            raise PlanError('retry batch actual frozen plan changed')
        head=_git(root,'rev-parse','origin/gpt-dispatch');seen=set()
        while head!=commit:
            if head==grant['original_lock_commit'] or head in seen:
                raise PlanError('retry batch consumption is not durable')
            seen.add(head);_exact_object(root,head,'CENTRAL/CODEX_JOB_STATE.md')
            parents=re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',head),re.M)
            if len(parents)!=1:raise PlanError('retry batch consumption is not durable')
            head=parents[0]
        if not after or not after['events']: raise PlanError('retry batch consumption journal missing')
        event=after['events'][-1]
        entries=event.get('bindings',[])
        if (event.get('kind')!='REGISTER_WORK_UNITS' or len(entries)!=2
                or {e.get('unit') for e in entries}!={'R5_HELD_COST','R5_HELD_REMOVAL'}
                or event.get('mode')!=('APPEND' if before else 'INITIALIZE')
                or event.get('grant_publication_commit')!=publication
                or (before and (after['binding']!=before['binding'] or after['plan']!=before['plan']
                    or after['automatic_retries']!=before['automatic_retries'] or after['events'][:-1]!=before['events']))
                or (not before and len(after['events'])!=1)
                or record.get('retry_journal_before_sha256')!=retry_digest(before)
                or record.get('retry_journal_registered_sha256')!=retry_digest(after)
                or record.get('registered_units')!=[e['unit'] for e in entries]
                or record.get('command_bindings')!=[{'unit_id':e['unit'],'argv':e['argv']} for e in entries]
                or record.get('execution_plan_blob')!=grant['preserve_execution_plan']['blob']
                or record.get('execution_plan_sha256')!=original_plan['plan_sha256']):
            raise PlanError('retry batch original journal/counters or plan changed')
        parent=record.get('expected_dispatch_head')
        parent_state=skill_router._parse_metadata(_exact_object(root,parent,'CENTRAL/CODEX_JOB_STATE.md'))
        allowed={'retry_accounting_b64','retry_journal_append_grant_blob','retry_journal_append_grant_consumed',
                 'retry_journal_append_grant_publication_commit'}
        control_paths={'CENTRAL/CODEX_JOB_STATE.md',path}
        lineage=record.get('checkpoint_lineage')
        if lineage:
            expected=_retry_batch_lineage(root,original_plan,grant,blob,lineage.get('publication_commit'),
                lineage.get('pointer_checkpoint'),record.get('main_checkpoint'))
            pointer_ci=lineage.get('exact_pointer_ci',{})
            if (lineage!={**expected,'exact_pointer_ci':pointer_ci} or pointer_ci.get('status')!='PASS'
                    or pointer_ci.get('sha')!=expected['pointer_checkpoint'] or type(pointer_ci.get('run_id')) is not int):
                raise PlanError('retry batch pointer exact-main CI receipt missing')
            lineage_path=expected['grant_path'];lineage_receipt=json.loads(_exact_object(root,commit,lineage_path))
            lineage_original=json.loads(_exact_object(root,expected['publication_commit'],lineage_path))
            predecessor=lineage_original['predecessor_lineage_grant']
            lineage_blob=_git(root,'rev-parse',commit+':'+lineage_path)
            updates={'command_binding_lineage_v2_grant':lineage_path,'command_binding_lineage_v2_grant_blob':lineage_blob,
                'command_binding_lineage_v2_grant_consumed':'true',
                'command_binding_lineage_v2_grant_publication_commit':expected['publication_commit'],
                'command_binding_lineage_v2_authorization_id':expected['authorization_id']}
            if ({k:v for k,v in lineage_receipt.items() if k!='consumption'}
                    !={k:v for k,v in lineage_original.items() if k!='consumption'}
                    or lineage_receipt.get('consumption')!={'count':1,**lineage,'main_checkpoint':record['main_checkpoint'],
                        'expected_dispatch_head':parent,'exact_main_ci':record.get('exact_main_ci')}
                    or any(consumed_state.get(k)!=v for k,v in updates.items())
                    or parent_state.get('command_binding_lineage_grant')!=predecessor['path']
                    or parent_state.get('command_binding_lineage_grant_consumed')!='false'
                    or parent_state.get('command_binding_lineage_grant_blob')!=predecessor['blob']
                    or _git(root,'rev-parse',parent+':'+predecessor['path'])!=predecessor['blob']
                    or _git(root,'rev-parse',parent+':'+lineage_path)!=expected['original_authorization_blob']):
                raise PlanError('retry batch atomic lineage consumption mismatch')
            allowed.update(updates);control_paths.add(lineage_path)
            _retry_lineage_ancestor(root,parent,expected['publication_commit'],grant['original_lock_commit'])
        if (re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M)!=[parent]
                or decode(parent_state.get('retry_accounting_b64'))!=before
                or parent_state.get('retry_journal_append_grant_consumed')!='false'
                or {k:v for k,v in parent_state.items() if k not in allowed}!={k:v for k,v in consumed_state.items() if k not in allowed}
                or set(_git(root,'diff','--name-only',parent,commit).splitlines())!=control_paths
                or _git(root,'rev-parse',parent+':'+path)!=blob):
            raise PlanError('retry batch consumption parent/control scope changed')
        for entry in entries:
            if (entry.get('publication_commit') is not None): raise PlanError('unexpected nested batch publication')
        registered_state=skill_router._parse_metadata(_exact_object(root,event['publication_commit'],'CENTRAL/CODEX_JOB_STATE.md'))
        registered_plan=json.loads(_exact_object(root,event['publication_commit'],registered_state['execution_plan_path']))
        if (registered_plan!=original_plan or registered_state['execution_plan_blob']!=grant['preserve_execution_plan']['blob']):
            raise PlanError('retry batch frozen registration plan changed')
        binding={'task_id':plan['binding']['task_id'],'input_blob':plan['binding']['input_blob'],
                 'base':plan['binding']['base_commit'],'ingress_blob':_git(root,'rev-parse',event['publication_commit']+':'+state['ingress'])}
        if after['binding']!=binding or after['automatic_retries']!=runtime_levels.routing_settings(root)['contract']['retry_accounting']['automatic_retries']:
            raise PlanError('retry batch immutable binding or ceiling changed')
        definitions={}
        for entry in entries:
            uid=entry['unit'];definition=_compiled_retry_definition(root,registered_plan,uid,entry['argv'],grant=grant)
            expected={'unit':uid,'argv':entry['argv'],'definition':definition,'binding':binding,
                'plan_blob':registered_state['execution_plan_blob'],'plan_sha256':registered_plan['plan_sha256'],
                'unit_sha256':digest(registered_plan['units_by_id'][uid]),'authorization_blob':blob,
                'original_lock_commit':grant['original_lock_commit']}
            if entry!=expected: raise PlanError('retry batch exact checked definition mismatch')
            definitions[uid]=definition
        if not before and after['plan']!=definitions: raise PlanError('retry batch initial plan has foreign units')
        if before:
            from tools.retry_guard import effective_plan,initialize
            previous=effective_plan(before)
            if set(previous)&set(definitions): raise PlanError('retry batch duplicate unit budget')
            initialize(binding,{**previous,**definitions},after['automatic_retries'])
    elif (not before or not after or after['binding'] != before['binding'] or after['plan'] != before['plan']
            or after['automatic_retries'] != before['automatic_retries']
            or after['events'][:-1] != before['events'] or len(after['events']) != len(before['events']) + 1
            or after['events'][-1].get('kind') != 'REGISTER_WORK_UNIT'
            or record.get('retry_journal_before_sha256') != retry_digest(before)
            or record.get('retry_journal_registered_sha256') != retry_digest(after)
            or record.get('registered_unit') != after['events'][-1]['unit']):
        raise PlanError('retry append original journal/counters changed')
    if not batch:
        event = after['events'][-1]
        registered_state = skill_router._parse_metadata(_exact_object(root,event.get('publication_commit'),'CENTRAL/CODEX_JOB_STATE.md'))
        registered_plan = json.loads(_exact_object(root,event['publication_commit'],registered_state['execution_plan_path']))
        verify_plan(registered_plan)
    if not batch and (registered_plan['binding'] != plan['binding']
            or any(registered_plan[k] != original_plan[k] for k in ('goal','priorities','authority_envelope',
                'hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan'))
            or event.get('grant_publication_commit') != publication
            or event.get('definition') != _compiled_retry_definition(root,registered_plan,event['unit'],event.get('argv'))
            or event.get('plan_blob') != _git(root,'rev-parse',event['publication_commit'] + ':' + registered_state['execution_plan_path'])
            or event.get('plan_sha256') != registered_plan['plan_sha256']
            or event.get('unit_sha256') != digest(registered_plan['units_by_id'][event['unit']])
            or event.get('authorization_blob') != blob or event.get('original_lock_commit') != grant['original_lock_commit']):
        raise PlanError('retry append registered compiled definition mismatch')
    if (plan['ledger']['executions'][:len(original_plan['ledger']['executions'])] != original_plan['ledger']['executions']
            or any(plan['ledger']['units'].get(k) != v for k,v in original_plan['ledger']['units'].items() if v.get('state') == 'DONE')):
        raise PlanError('retry append original execution receipts changed')
    checkpoint = record.get('main_checkpoint');observed = grant['observed_main_head']
    if batch and record.get('checkpoint_lineage'):observed=record['checkpoint_lineage']['pointer_checkpoint']
    _exact_object(root,checkpoint,'tools/retry_guard.py')
    parents = re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',checkpoint),re.M)
    if parents != [observed]: raise PlanError('retry append main checkpoint parent mismatch')
    changed = set(_git(root,'diff','--name-only',observed,checkpoint).splitlines())
    if changed != RETRY_APPEND_PATHS or changed != set(record.get('changed_main_paths',[])):
        raise PlanError('retry append exact four-file delta mismatch')
    replacements = {}
    for relative in RETRY_APPEND_PATHS:
        replacements[relative] = _git(root,'rev-parse',checkpoint + ':' + relative)
        expected = replacements[relative]
        if relative in (successor_replacements or {}):
            if _git(root,'rev-parse',successor_base + ':' + relative) != expected:
                raise PlanError('terminal reference successor before-source drift: ' + relative)
            expected = successor_replacements[relative]
        if _git(root,'hash-object','--path=' + relative,relative) != expected:
            raise PlanError('retry append protected bytes drift: ' + relative)
    if batch:
        ci=record.get('exact_main_ci',{})
        if (ci.get('status')!='PASS' or ci.get('sha')!=checkpoint or type(ci.get('run_id')) is not int):
            raise PlanError('retry batch exact-main CI receipt missing')
    return replacements, grant['observed_main_head'] if batch else observed, RETRY_APPEND_PATHS


TERMINAL_REFERENCE_PATHS = {'tools/execution_planner.py', 'tools/skill_router.py',
    'tests/test_execution_planner.py', 'tests/test_workflow_skill_integration_v2.py'}


def _registry_reference_recovery_repair(root, plan, proof):
    """Admit only the exact one-use four-file recovery successor, preserving history."""
    prefix = 'w14_research_registry_reference_recovery'; publication = proof.get(prefix+'_grant_publication_commit')
    if not publication:
        if any(k.startswith(prefix+'_') for k in proof): raise PlanError('registry recovery original publication missing')
        return {}, None, set()
    from tools.job_controller import _decision_json
    binding = plan['binding']; paths = TERMINAL_REFERENCE_PATHS; state_path = 'CENTRAL/CODEX_JOB_STATE.md'
    path = 'DATA/Download/'+binding['task_id']+'/w14-research-registry-reference-recovery-authorization.json'
    activity = {'executor_status','executor_note','executor_checkpoint'}
    fields = {prefix+s for s in ('_grant','_authorization_id','_grant_consumed','_observed_main_head','_pending_dispatch_head')}
    def at(commit, relative): return _decision_json(_exact_object(root,commit,relative))
    def state(commit): return skill_router._parse_metadata(_exact_object(root,commit,state_path))
    def blob(commit, relative):
        _exact_object(root,commit,relative)
        return _git(root,'rev-parse',commit+':'+relative)
    def parents(commit): return re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M)
    def same(left,right,omitted=()):return {k:v for k,v in left.items() if k not in omitted}=={k:v for k,v in right.items() if k not in omitted}
    try:
        grant=at(publication,path);auth=blob(publication,path);permit=grant.get('one_time_bounded_repair',{})
        allowed=permit.get('allowed_main_paths',[]);pins=permit.get('expected_current_blobs',{})
        if (proof.get(prefix+'_grant')!=path or proof.get(prefix+'_original_authorization_blob')!=auth
                or type(grant.get('schema_version')) is not int or grant['schema_version']!=1
                or grant.get('kind')!='USER_EXPLICIT_SAME_LOCK_BOUNDED_REGISTRY_REFERENCE_RECOVERY'
                or not grant.get('authorization_id') or grant['authorization_id']!=proof.get(prefix+'_authorization_id')
                or grant.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('original_user_message') or not grant['user_authority'].get('approved_context')
                or grant.get('consumption')!={'count':0} or type(grant['consumption']['count']) is not int
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions']!=1 or len(allowed)!=4 or set(allowed)!=paths or set(pins)!=paths
                or permit.get('canonical_inventory_owner')!='RESULTS/'+binding['task_id']+'.json#w14_research_registry_reference_recovery_blocker'
                or any(grant.get('continuation',{}).get(k) is not True for k in
                    ('same_task','same_lock','same_writer','same_reviewer','no_second_preflight','no_retry_reset'))):
            raise PlanError('registry recovery exact four-file authority mismatch')
        for key in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout'):
            if grant.get(key)!=binding[key]:raise PlanError('registry recovery foreign binding: '+key)
        if grant.get('original_lock_commit')!=proof.get('dispatch_lock_commit'):raise PlanError('registry recovery original lock mismatch')
        pending=grant.get('pending_dispatch_head');published=state(publication);prior=state(pending)
        activation=proof.get(prefix+'_activation_commit');activated=state(activation)
        if (parents(publication)!=[pending] or prior.get('executor_status')!='PENDING' or not same(published,prior)
                or set(_git(root,'diff','--name-only',pending,publication).splitlines())!={path}
                or parents(activation)!=[publication] or activated.get('executor_status')!='ACTIVE'
                or set(_git(root,'diff','--name-only',publication,activation).splitlines())!={state_path}
                or not same(activated,published,activity|fields)):
            raise PlanError('registry recovery publication/activation scope mismatch')
        expected={'status':'RUNNING','task_id':binding['task_id'],'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
            'execution_checkout':binding['execution_checkout']}
        if any(prior.get(k)!=v for k,v in expected.items()):raise PlanError('registry recovery pending original binding mismatch')
        for suffix,value in (('_grant',path),('_authorization_id',grant['authorization_id']),('_grant_consumed','false'),
                ('_observed_main_head',grant['observed_main_head']),('_pending_dispatch_head',pending)):
            if activated.get(prefix+suffix)!=value:raise PlanError('registry recovery activation grant mismatch')
        pin=grant.get('current_plan',{});original=at(pin.get('publication_commit'),pin.get('path'));verify_plan(original)
        if (set(pin)!={'path','version','blob','sha256','publication_commit'} or type(pin.get('version')) is not int
                or pin['path']!='TEMPORARY/'+binding['task_id']+'/execution-plan.json'
                or original['binding']!=binding or original['version']!=pin['version'] or original['plan_sha256']!=pin['sha256']
                or blob(pin['publication_commit'],pin['path'])!=pin['blob']):raise PlanError('registry recovery frozen plan mismatch')
        for commit in (pending,publication,activation):
            st=state(commit)
            if (blob(commit,'CENTRAL/CODEX_INPUT.md')!=binding['input_blob'] or blob(commit,pin['path'])!=pin['blob']
                    or any(st.get(k)!=v for k,v in {'execution_plan_path':pin['path'],'execution_plan_blob':pin['blob'],
                        'execution_plan_version':str(pin['version']),'execution_plan_sha256':pin['sha256']}.items())):
                raise PlanError('registry recovery original input/plan changed')
        for key in ('goal','priorities','authority_envelope','hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan','units'):
            if plan[key]!=original[key]:raise PlanError('registry recovery original authority/units changed')
        if (plan['ledger']['executions']!=original['ledger']['executions']
                or plan['ledger']['units']!=original['ledger']['units']
                or any(plan['ledger'].get(k)!=original['ledger'].get(k) for k in ('artifacts','retry_binding'))):
            raise PlanError('registry recovery original DONE/artifact/retry receipts changed')
        commit=proof.get(prefix+'_consumption_commit');receipt=at(commit,path);record=receipt.get('consumption',{})
        consumed=state(commit);parent=record.get('expected_dispatch_head');parent_state=state(parent)
        updates={prefix+s for s in ('_grant_blob','_grant_consumed','_original_authorization_blob','_grant_publication_commit','_checkpoint')}
        if (parents(commit)!=[parent] or parent_state.get('executor_status')!='ACTIVE' or consumed.get('executor_status')!='ACTIVE'
                or not same(parent_state,activated,activity) or not same(consumed,parent_state,updates)
                or set(_git(root,'diff','--name-only',activation,parent).splitlines())-{state_path}
                or set(_git(root,'diff','--name-only',parent,commit).splitlines())!={state_path,path}
                or not same(receipt,grant,{'consumption'}) or type(record.get('count')) is not int or record['count']!=1
                or record.get('original_authorization_blob')!=auth or blob(commit,path)!=proof.get(prefix+'_grant_blob')
                or consumed.get(prefix+'_grant_blob')!=proof[prefix+'_grant_blob'] or consumed.get(prefix+'_grant_consumed')!='true'
                or consumed.get(prefix+'_original_authorization_blob')!=auth
                or consumed.get(prefix+'_grant_publication_commit')!=publication
                or blob(commit,'CENTRAL/CODEX_INPUT.md')!=binding['input_blob'] or blob(commit,pin['path'])!=pin['blob']):
            raise PlanError('registry recovery one-use consumption/prior control mismatch')
        for key,value in prior.items():
            if key.endswith('_grant') and blob(pending,value)!=blob(commit,value):raise PlanError('registry recovery prior consumed grant rewritten')
        observed=grant.get('observed_main_head');checkpoint=record.get('main_checkpoint')
        _exact_object(root,observed,'tools/execution_planner.py')
        _exact_object(root,checkpoint,'tools/execution_planner.py')
        before=record.get('source_before_git_blobs',{});after=record.get('source_after_git_blobs',{})
        changed=record.get('changed_main_paths',[])
        if (parents(checkpoint)!=[observed] or len(changed)!=4 or set(changed)!=paths
                or set(_git(root,'diff','--name-only',observed,checkpoint).splitlines())!=paths
                or consumed.get(prefix+'_checkpoint')!=checkpoint or set(before)!=paths or set(after)!=paths):
            raise PlanError('registry recovery exact checkpoint/four-file delta mismatch')
        for relative in paths:
            if (blob(observed,relative)!=pins[relative] or before[relative]!=pins[relative]
                    or blob(checkpoint,relative)!=after[relative] or (Path(root)/relative).is_symlink()
                    or _git(root,'hash-object','--path='+relative,relative)!=after[relative]):
                raise PlanError('registry recovery protected source drift: '+relative)
        return after,observed,paths
    except (subprocess.CalledProcessError,ValueError,KeyError,TypeError) as error:
        if isinstance(error,PlanError):raise
        raise PlanError('registry recovery exact proof unavailable/invalid: '+str(error)) from error


def _terminal_ci_sparse_recovery_repair(root, plan, proof):
    """Admit only the exact one-use four-file recovery successor, preserving history."""
    successors,successor_base,_ = _registry_reference_recovery_repair(root,plan,proof)
    prefix = 'w14_terminal_ci_sparse_recovery'; publication = proof.get(prefix+'_grant_publication_commit')
    if not publication:
        if any(k.startswith(prefix+'_') for k in proof): raise PlanError('sparse recovery original publication missing')
        if successors:raise PlanError('registry recovery requires the original sparse recovery proof')
        return {}, None, set()
    from tools.job_controller import _decision_json
    binding = plan['binding']; paths = TERMINAL_REFERENCE_PATHS; state_path = 'CENTRAL/CODEX_JOB_STATE.md'
    path = 'DATA/Download/'+binding['task_id']+'/w14-terminal-ci-sparse-recovery-order-authorization.json'
    activity = {'executor_status','executor_note','executor_checkpoint'}
    fields = {prefix+s for s in ('_grant','_authorization_id','_grant_consumed','_observed_main_head','_pending_dispatch_head')}
    def at(commit, relative): return _decision_json(_exact_object(root,commit,relative))
    def state(commit): return skill_router._parse_metadata(_exact_object(root,commit,state_path))
    def blob(commit, relative):
        _exact_object(root,commit,relative)
        return _git(root,'rev-parse',commit+':'+relative)
    def parents(commit): return re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M)
    def same(left,right,omitted=()):return {k:v for k,v in left.items() if k not in omitted}=={k:v for k,v in right.items() if k not in omitted}
    try:
        grant=at(publication,path);auth=blob(publication,path);permit=grant.get('one_time_bounded_repair',{})
        allowed=permit.get('allowed_main_paths',[]);pins=permit.get('expected_current_blobs',{})
        if (proof.get(prefix+'_grant')!=path or proof.get(prefix+'_original_authorization_blob')!=auth
                or type(grant.get('schema_version')) is not int or grant['schema_version']!=1
                or grant.get('kind')!='USER_EXPLICIT_SAME_LOCK_BOUNDED_TERMINAL_CI_RECOVERY_REPAIR'
                or not grant.get('authorization_id') or grant['authorization_id']!=proof.get(prefix+'_authorization_id')
                or grant.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('original_user_message') or not grant['user_authority'].get('approved_context')
                or grant.get('consumption')!={'count':0} or type(grant['consumption']['count']) is not int
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions']!=1 or len(allowed)!=4 or set(allowed)!=paths or set(pins)!=paths
                or any(grant.get('continuation',{}).get(k) is not True for k in
                    ('same_task','same_lock','same_writer','same_reviewer','no_second_preflight','no_retry_reset'))):
            raise PlanError('sparse recovery exact four-file authority mismatch')
        for key in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout'):
            if grant.get(key)!=binding[key]:raise PlanError('sparse recovery foreign binding: '+key)
        if grant.get('original_lock_commit')!=proof.get('dispatch_lock_commit'):raise PlanError('sparse recovery original lock mismatch')
        pending=grant.get('pending_dispatch_head');published=state(publication);prior=state(pending)
        activation=proof.get(prefix+'_activation_commit');activated=state(activation)
        if (parents(publication)!=[pending] or prior.get('executor_status')!='PENDING' or not same(published,prior)
                or set(_git(root,'diff','--name-only',pending,publication).splitlines())!={path}
                or parents(activation)!=[publication] or activated.get('executor_status')!='ACTIVE'
                or set(_git(root,'diff','--name-only',publication,activation).splitlines())!={state_path}
                or not same(activated,published,activity|fields)):
            raise PlanError('sparse recovery publication/activation scope mismatch')
        expected={'status':'RUNNING','task_id':binding['task_id'],'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
            'execution_checkout':binding['execution_checkout']}
        if any(prior.get(k)!=v for k,v in expected.items()):raise PlanError('sparse recovery pending original binding mismatch')
        for suffix,value in (('_grant',path),('_authorization_id',grant['authorization_id']),('_grant_consumed','false'),
                ('_observed_main_head',grant['observed_main_head']),('_pending_dispatch_head',pending)):
            if activated.get(prefix+suffix)!=value:raise PlanError('sparse recovery activation grant mismatch')
        pin=grant.get('current_plan',{});original=at(pin.get('publication_commit'),pin.get('path'));verify_plan(original)
        if (set(pin)!={'path','version','blob','sha256','publication_commit'} or type(pin.get('version')) is not int
                or pin['path']!='TEMPORARY/'+binding['task_id']+'/execution-plan.json'
                or original['binding']!=binding or original['version']!=pin['version'] or original['plan_sha256']!=pin['sha256']
                or blob(pin['publication_commit'],pin['path'])!=pin['blob']):raise PlanError('sparse recovery frozen plan mismatch')
        for commit in (pending,publication,activation):
            st=state(commit)
            if (blob(commit,'CENTRAL/CODEX_INPUT.md')!=binding['input_blob'] or blob(commit,pin['path'])!=pin['blob']
                    or any(st.get(k)!=v for k,v in {'execution_plan_path':pin['path'],'execution_plan_blob':pin['blob'],
                        'execution_plan_version':str(pin['version']),'execution_plan_sha256':pin['sha256']}.items())):
                raise PlanError('sparse recovery original input/plan changed')
        for key in ('goal','priorities','authority_envelope','hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan','units'):
            if plan[key]!=original[key]:raise PlanError('sparse recovery original authority/units changed')
        if (plan['ledger']['executions']!=original['ledger']['executions']
                or plan['ledger']['units']!=original['ledger']['units']
                or any(plan['ledger'].get(k)!=original['ledger'].get(k) for k in ('artifacts','retry_binding'))):
            raise PlanError('sparse recovery original DONE/artifact/retry receipts changed')
        commit=proof.get(prefix+'_consumption_commit');receipt=at(commit,path);record=receipt.get('consumption',{})
        consumed=state(commit);parent=record.get('expected_dispatch_head');parent_state=state(parent)
        updates={prefix+s for s in ('_grant_blob','_grant_consumed','_original_authorization_blob','_grant_publication_commit','_checkpoint')}
        if (parents(commit)!=[parent] or parent_state.get('executor_status')!='ACTIVE' or consumed.get('executor_status')!='ACTIVE'
                or not same(parent_state,activated,activity) or not same(consumed,parent_state,updates)
                or set(_git(root,'diff','--name-only',activation,parent).splitlines())-{state_path}
                or set(_git(root,'diff','--name-only',parent,commit).splitlines())!={state_path,path}
                or not same(receipt,grant,{'consumption'}) or type(record.get('count')) is not int or record['count']!=1
                or record.get('original_authorization_blob')!=auth or blob(commit,path)!=proof.get(prefix+'_grant_blob')
                or consumed.get(prefix+'_grant_blob')!=proof[prefix+'_grant_blob'] or consumed.get(prefix+'_grant_consumed')!='true'
                or consumed.get(prefix+'_original_authorization_blob')!=auth
                or consumed.get(prefix+'_grant_publication_commit')!=publication
                or blob(commit,'CENTRAL/CODEX_INPUT.md')!=binding['input_blob'] or blob(commit,pin['path'])!=pin['blob']):
            raise PlanError('sparse recovery one-use consumption/prior control mismatch')
        for key,value in prior.items():
            if key.endswith('_grant') and blob(pending,value)!=blob(commit,value):raise PlanError('sparse recovery prior consumed grant rewritten')
        observed=grant.get('observed_main_head');checkpoint=record.get('main_checkpoint')
        _exact_object(root,observed,'tools/execution_planner.py')
        _exact_object(root,checkpoint,'tools/execution_planner.py')
        before=record.get('source_before_git_blobs',{});after=record.get('source_after_git_blobs',{})
        changed=record.get('changed_main_paths',[])
        if (parents(checkpoint)!=[observed] or len(changed)!=4 or set(changed)!=paths
                or set(_git(root,'diff','--name-only',observed,checkpoint).splitlines())!=paths
                or consumed.get(prefix+'_checkpoint')!=checkpoint or set(before)!=paths or set(after)!=paths):
            raise PlanError('sparse recovery exact checkpoint/four-file delta mismatch')
        for relative in paths:
            if (blob(observed,relative)!=pins[relative] or before[relative]!=pins[relative]
                    or blob(checkpoint,relative)!=after[relative] or (Path(root)/relative).is_symlink()
                    or _git(root,'hash-object','--path='+relative,relative)!=_successor_source_blob(
                        root,relative,after[relative],successors,successor_base)):
                raise PlanError('sparse recovery protected source drift: '+relative)
        return {**after,**successors},observed,paths
    except (subprocess.CalledProcessError,ValueError,KeyError,TypeError) as error:
        if isinstance(error,PlanError):raise
        raise PlanError('sparse recovery exact proof unavailable/invalid: '+str(error)) from error


def _historical_owner_scope_handoff(root, plan, proof):
    """Carry two separate exact grants through the existing protected source chain."""
    hp = 'w14_historical_owner_planner_handoff'; sp = 'w14_historical_owner_semantics'
    publication = proof.get(hp+'_grant_publication_commit')
    if not publication:
        if any(k.startswith(hp+'_') for k in proof):
            raise PlanError('historical owner handoff publication missing')
        return {}, None, set()
    from tools.job_controller import _decision_json
    binding = plan['binding']; folder = 'DATA/Download/'+binding['task_id']+'/'
    handoff_paths = {'tools/execution_planner.py','tests/test_execution_planner.py'}
    semantic_paths = {'tools/model_lifecycle_audit.py','tests/test_model_version_audit.py'}
    activity = {'executor_status','executor_note','executor_checkpoint'}
    state_path = 'CENTRAL/CODEX_JOB_STATE.md'

    def at(commit, path): return _decision_json(_exact_object(root,commit,path))
    def state(commit): return skill_router._parse_metadata(_exact_object(root,commit,state_path))
    def blob(commit, path):
        _exact_object(root,commit,path)
        return _git(root,'rev-parse',commit+':'+path)
    def parents(commit): return re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M)
    def unchanged(left, right, omitted=()):
        return {k:v for k,v in left.items() if k not in omitted} == {k:v for k,v in right.items() if k not in omitted}
    def authority(prefix, commit, filename, kind, paths):
        path = folder+filename
        grant = at(commit,path); original_blob = blob(commit,path); published = state(commit)
        permit = grant.get('one_time_bounded_repair',{}); allowed = permit.get('allowed_main_paths',[])
        if (proof.get(prefix+'_grant') != path or original_blob != proof.get(prefix+'_original_authorization_blob')
                or type(grant.get('schema_version')) is not int or grant['schema_version'] != 1
                or grant.get('kind') != kind or not grant.get('authorization_id')
                or grant['authorization_id'] != proof.get(prefix+'_authorization_id')
                or grant.get('user_authority',{}).get('source') != 'DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('approved_context')
                or grant.get('consumption') != {'count':0} or type(grant['consumption']['count']) is not int
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions'] != 1 or len(allowed) != 2 or set(allowed) != paths
                or any(grant.get('continuation',{}).get(k) is not True for k in
                    ('same_task','same_lock','same_writer','same_reviewer','no_second_preflight','no_retry_reset'))):
            raise PlanError('historical owner exact two-file authority mismatch')
        for key in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout'):
            if grant.get(key) != binding[key]: raise PlanError('historical owner foreign binding: '+key)
        if grant.get('original_lock_commit') != proof.get('dispatch_lock_commit'):
            raise PlanError('historical owner original lock mismatch')
        expected = {'status':'RUNNING','task_id':binding['task_id'],'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
            'execution_checkout':binding['execution_checkout']}
        if (any(published.get(k) != v for k,v in expected.items())
                or blob(commit,'CENTRAL/CODEX_INPUT.md') != binding['input_blob']):
            raise PlanError('historical owner publication task/input mismatch')
        pin = grant.get('current_plan',{}); original = at(pin.get('publication_commit'),pin.get('path'))
        verify_plan(original)
        if (set(pin) != {'path','version','blob','sha256','publication_commit'}
                or type(pin.get('version')) is not int or pin['path'] != 'TEMPORARY/'+binding['task_id']+'/execution-plan.json'
                or pin['path'] != published.get('execution_plan_path')
                or blob(commit,pin['path']) != pin['blob'] or blob(pin['publication_commit'],pin['path']) != pin['blob']
                or pin['blob'] != published.get('execution_plan_blob') or str(pin['version']) != published.get('execution_plan_version')
                or pin['sha256'] != published.get('execution_plan_sha256')
                or original['plan_sha256'] != pin['sha256'] or original['version'] != pin['version'] or original['binding'] != binding):
            raise PlanError('historical owner sealed plan mismatch')
        for key in ('goal','priorities','authority_envelope','hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan','units'):
            if plan[key] != original[key]: raise PlanError('historical owner original authority/units changed')
        if (plan['ledger']['executions'][:len(original['ledger']['executions'])] != original['ledger']['executions']
                or any(plan['ledger']['units'].get(k) != v for k,v in original['ledger']['units'].items() if v.get('state') == 'DONE')
                or any(plan['ledger'].get(k) != original['ledger'].get(k) for k in ('artifacts','retry_binding'))):
            raise PlanError('historical owner original DONE/artifact/retry evidence changed')
        return grant, original_blob, published, path

    def consumption(prefix, commit, grant, original_blob, published, path, paths, expected_source_parent):
        receipt = at(commit,path); record = receipt.get('consumption',{}); consumed = state(commit)
        parent = record.get('expected_dispatch_head'); parent_state = state(parent)
        fields = {prefix+s for s in ('_grant_blob','_grant_consumed','_original_authorization_blob','_grant_publication_commit','_checkpoint')}
        if (parents(commit) != [parent] or parent_state.get('executor_status') != 'ACTIVE'
                or consumed.get('executor_status') != 'ACTIVE'
                or not unchanged(parent_state,published,activity)
                or set(_git(root,'diff','--name-only',parent,commit).splitlines()) != {state_path,path}
                or not unchanged(consumed,parent_state,fields)
                or not unchanged(receipt,grant,{'consumption'})
                or type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != original_blob
                or blob(commit,path) != proof.get(prefix+'_grant_blob')
                or consumed.get(prefix+'_grant_blob') != proof[prefix+'_grant_blob']
                or consumed.get(prefix+'_grant_consumed') != 'true'
                or consumed.get(prefix+'_original_authorization_blob') != original_blob
                or consumed.get(prefix+'_grant_publication_commit') != proof[prefix+'_grant_publication_commit']):
            raise PlanError('historical owner exact one-use/prior state mismatch')
        for key,value in parent_state.items():
            if key.endswith('_grant') and key != prefix+'_grant' and blob(parent,value) != blob(commit,value):
                raise PlanError('historical owner prior grant rewritten')
        if (blob(commit,'CENTRAL/CODEX_INPUT.md') != binding['input_blob']
                or blob(commit,grant['current_plan']['path']) != grant['current_plan']['blob']):
            raise PlanError('historical owner original input/plan changed at consumption')
        checkpoint = record.get('main_checkpoint'); _exact_object(root,checkpoint,'tools/execution_planner.py')
        before = record.get('source_before_git_blobs',{}); after = record.get('source_after_git_blobs',{})
        changed = record.get('changed_main_paths',[])
        if (parents(checkpoint) != [expected_source_parent] or len(changed) != 2 or set(changed) != paths
                or set(_git(root,'diff','--name-only',expected_source_parent,checkpoint).splitlines()) != paths
                or consumed.get(prefix+'_checkpoint') != checkpoint or set(before) != paths or set(after) != paths):
            raise PlanError('historical owner exact checkpoint/source scope mismatch')
        for relative in paths:
            if (blob(expected_source_parent,relative) != before[relative]
                    or blob(checkpoint,relative) != after[relative] or (Path(root)/relative).is_symlink()):
                raise PlanError('historical owner checkpoint source identity mismatch: '+relative)
        return after, checkpoint, consumed, parent

    try:
        hg,hblob,hstate,hpath = authority(hp,publication,'w14-historical-owner-planner-scope-handoff-authorization.json',
            'USER_EXPLICIT_SAME_LOCK_BOUNDED_PLANNER_SCOPE_HANDOFF',handoff_paths)
        prerequisite = hg.get('prerequisite_authority',{}); semantic_publication = proof.get(sp+'_grant_publication_commit')
        sg,sblob,sstate,spath = authority(sp,semantic_publication,'w14-historical-owner-semantics-repair-authorization.json',
            'USER_EXPLICIT_SAME_LOCK_BOUNDED_LIFECYCLE_SEMANTICS_REPAIR',semantic_paths)
        reference = prerequisite.get('blob','')
        if (prerequisite.get('path') != spath or prerequisite.get('authorization_id') != sg['authorization_id']
                or prerequisite.get('publication_commit') != semantic_publication
                or type(prerequisite.get('required_consumption_before_handoff')) is not int
                or prerequisite['required_consumption_before_handoff'] != 0
                or not re.fullmatch(r'[0-9a-f]{8,40}',reference)
                or _git(root,'rev-parse','--verify',reference+'^{blob}') != sblob
                or blob(publication,spath) != sblob or sg['current_plan'] != hg['current_plan']):
            raise PlanError('historical owner exact unconsumed prerequisite mismatch')
        for relative in semantic_paths:
            if blob(sg['observed_main_head'],relative) != blob(hg['observed_main_head'],relative):
                raise PlanError('historical owner prerequisite source drift: '+relative)
        semantic_fields = {sp+s for s in ('_grant','_authorization_id','_grant_consumed','_observed_main_head','_pending_dispatch_head')}
        semantic_pending = sg['pending_dispatch_head']; pending_state = state(semantic_pending)
        semantic_parents = parents(semantic_publication)
        if len(semantic_parents) != 1:
            raise PlanError('historical owner semantics activation parent missing')
        semantic_grant_publication = semantic_parents[0]
        if (parents(semantic_grant_publication) != [semantic_pending]
                or set(_git(root,'diff','--name-only',semantic_pending,semantic_grant_publication).splitlines()) != {spath}
                or blob(semantic_grant_publication,spath) != sblob
                or not unchanged(state(semantic_grant_publication),pending_state)
                or pending_state.get('executor_status') != 'PENDING'
                or sstate.get('executor_status') != 'ACTIVE'
                or set(_git(root,'diff','--name-only',semantic_grant_publication,semantic_publication).splitlines()) != {state_path}
                or not unchanged(sstate,pending_state,semantic_fields|activity)):
            raise PlanError('historical owner semantics publication parent/scope mismatch')
        for suffix,value in (('_grant',spath),('_authorization_id',sg['authorization_id']),('_grant_consumed','false'),
                ('_observed_main_head',sg['observed_main_head']),('_pending_dispatch_head',semantic_pending)):
            if sstate.get(sp+suffix) != value or hstate.get(sp+suffix) != value:
                raise PlanError('historical owner original semantics state mismatch')
        pending = hg['pending_dispatch_head']; activation = proof.get(hp+'_activation_commit'); activated = state(activation)
        if (parents(publication) != [pending] or set(_git(root,'diff','--name-only',pending,publication).splitlines()) != {hpath}
                or not unchanged(hstate,state(pending)) or state(pending).get('executor_status') != 'PENDING'
                or set(_git(root,'diff','--name-only',semantic_publication,pending).splitlines()) - {state_path}
                or not unchanged(hstate,sstate,activity)
                or parents(activation) != [publication]
                or set(_git(root,'diff','--name-only',publication,activation).splitlines()) != {state_path}
                or activated.get('executor_status') != 'ACTIVE'
                or not unchanged(activated,hstate,activity|{hp+s for s in ('_grant','_authorization_id','_grant_consumed','_observed_main_head','_pending_dispatch_head')})):
            raise PlanError('historical owner coordinator activation/pending mismatch')
        for suffix,value in (('_grant',hpath),('_authorization_id',hg['authorization_id']),('_grant_consumed','false'),
                ('_observed_main_head',hg['observed_main_head']),('_pending_dispatch_head',pending)):
            if activated.get(hp+suffix) != value: raise PlanError('historical owner activation binding mismatch')
        hc = proof.get(hp+'_consumption_commit')
        successors,replacement_base,_ = _terminal_ci_sparse_recovery_repair(root,plan,proof)
        replacements,checkpoint,consumed,parent = consumption(hp,hc,hg,hblob,activated,hpath,handoff_paths,hg['observed_main_head'])
        if (set(_git(root,'diff','--name-only',activation,parent).splitlines()) - {state_path}
                or blob(hc,spath) != sblob):
            raise PlanError('historical owner handoff consumed the prerequisite')
        pins = hg['one_time_bounded_repair'].get('expected_current_blobs',{})
        if set(pins) != handoff_paths or any(blob(hg['observed_main_head'],p) != pins[p] for p in handoff_paths):
            raise PlanError('historical owner handoff before-source pins mismatch')
        sc = proof.get(sp+'_consumption_commit')
        if sc:
            semantic_after,_,_,semantic_parent = consumption(sp,sc,sg,sblob,consumed,spath,semantic_paths,checkpoint)
            if (set(_git(root,'diff','--name-only',hc,semantic_parent).splitlines()) - {state_path}
                    or blob(semantic_parent,spath) != sblob):
                raise PlanError('historical owner semantics one-use parent mismatch')
            replacements.update(semantic_after)
        else:
            if (any(k in proof for k in (sp+'_checkpoint',sp+'_grant_blob'))
                    or proof.get(sp+'_grant_consumed') not in (None,'false')
                    or consumed.get(sp+'_grant_consumed') != 'false'):
                raise PlanError('historical owner semantics consumption proof missing')
            replacements.update({p:blob(sg['observed_main_head'],p) for p in semantic_paths})
        for relative,expected in list(replacements.items()):
            expected = _successor_source_blob(root,relative,expected,successors,replacement_base)
            if (Path(root)/relative).is_symlink() or _git(root,'hash-object','--path='+relative,relative) != expected:
                raise PlanError('historical owner protected source drift: '+relative)
            replacements[relative] = expected
        replacements.update({p:b for p,b in successors.items() if p not in replacements})
        return replacements,hg['observed_main_head'],handoff_paths|semantic_paths|set(successors)
    except (subprocess.CalledProcessError,ValueError,KeyError,TypeError) as error:
        if isinstance(error,PlanError): raise
        raise PlanError('historical owner scope proof unavailable/invalid: '+str(error)) from error


def _terminal_unit_projection_repair(root, plan, proof, *, replacements=None, replacement_base=None):
    """Verify the exact F3 successor before admitting any of its source bytes."""
    prefix = 'w14_f3_terminal_unit_projection'
    publication = proof.get(prefix + '_grant_publication_commit')
    if not publication:
        if any(k.startswith(prefix + '_') for k in proof):
            raise PlanError('terminal unit projection publication missing')
        return {}, None, set()
    from tools.job_controller import _decision_json
    binding = plan['binding']; paths = TERMINAL_REFERENCE_PATHS
    path = 'DATA/Download/' + binding['task_id'] + '/w14-f3-terminal-unit-projection-authorization.json'
    if proof.get(prefix + '_grant') != path:
        raise PlanError('terminal unit projection ingress owner mismatch')
    try:
        grant = _decision_json(_exact_object(root, publication, path))
        state = skill_router._parse_metadata(_exact_object(root, publication, 'CENTRAL/CODEX_JOB_STATE.md'))
        blob = _git(root, 'rev-parse', publication + ':' + path)
        permit = grant.get('one_time_bounded_repair', {}); allowed = permit.get('allowed_main_paths', [])
        user = grant.get('user_authority', {})
        if (type(grant.get('schema_version')) is not int or grant['schema_version'] != 1
                or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR'
                or user.get('source') != 'DIRECT_USER_MESSAGE' or not user.get('original_user_message')
                or not user.get('approved_context') or len(user.get('approved_paths', [])) != 4
                or set(user['approved_paths']) != paths or permit.get('authorized') is not True
                or type(permit.get('max_consumptions')) is not int or permit['max_consumptions'] != 1
                or len(allowed) != 4 or set(allowed) != paths
                or permit.get('allowed_control_plane_paths') != ['CENTRAL/CODEX_JOB_STATE.md', path]
                or blob != proof.get(prefix + '_original_authorization_blob')
                or not grant.get('authorization_id') or grant['authorization_id'] != proof.get(prefix + '_authorization_id')
                or any(grant.get('continuation', {}).get(k) is not True for k in
                    ('same_task','same_lock','same_writer','same_reviewer','no_second_preflight','no_retry_reset','preserve_original_intent_and_history'))):
            raise PlanError('terminal unit projection exact four-file capability mismatch')
        for key in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout','target_repo'):
            if grant.get(key) != binding[key]: raise PlanError('terminal unit projection foreign binding: ' + key)
        if (grant.get('current_input_blob') != binding['input_blob']
                or grant.get('running_main_base') != binding['base_commit']
                or grant.get('original_lock_commit') != proof.get('dispatch_lock_commit')):
            raise PlanError('terminal unit projection original lock/input/base mismatch')
        expected = {'status':'RUNNING','task_id':binding['task_id'],'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
            prefix+'_grant':path,prefix+'_grant_blob':blob,prefix+'_original_authorization_blob':blob,
            prefix+'_authorization_id':grant['authorization_id'],prefix+'_grant_consumed':'false'}
        if any(state.get(k) != v for k,v in expected.items()):
            raise PlanError('terminal unit projection original publication mismatch')
        parents = re.findall(r'^parent ([0-9a-f]{40})$', _git(root,'cat-file','-p',publication), re.M)
        if (parents != [grant.get('expected_dispatch_head')]
                or set(_git(root,'diff','--name-only',parents[0],publication).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md',path}):
            raise PlanError('terminal unit projection publication parent/scope mismatch')
        pin = grant.get('current_plan', {})
        original = _decision_json(_exact_object(root,pin.get('publication_commit'),pin.get('path')))
        verify_plan(original)
        if (pin.get('path') != 'TEMPORARY/' + binding['task_id'] + '/execution-plan.json'
                or pin['path'] != state.get('execution_plan_path')
                or _git(root,'rev-parse',publication+':'+pin['path']) != pin.get('blob')
                or _git(root,'rev-parse',pin['publication_commit']+':'+pin['path']) != pin.get('blob')
                or pin['blob'] != state.get('execution_plan_blob') or str(pin.get('version')) != state.get('execution_plan_version')
                or pin.get('sha256') != state.get('execution_plan_sha256') or original['plan_sha256'] != pin['sha256']
                or original['version'] != pin['version'] or original['binding'] != binding
                or _git(root,'rev-parse',publication+':CENTRAL/CODEX_INPUT.md') != binding['input_blob']):
            raise PlanError('terminal unit projection sealed original plan mismatch')
        for key in ('goal','priorities','authority_envelope','hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan','units'):
            if plan[key] != original[key]: raise PlanError('terminal unit projection original authority changed')
        if (plan['ledger']['executions'][:len(original['ledger']['executions'])] != original['ledger']['executions']
                or any(plan['ledger']['units'].get(k) != v for k,v in original['ledger']['units'].items() if v.get('state') == 'DONE')):
            raise PlanError('terminal unit projection old DONE/execution evidence changed')
        commit = proof.get(prefix + '_consumption_commit')
        receipt = _decision_json(_exact_object(root,commit,path)); record = receipt.get('consumption', {})
        consumed = skill_router._parse_metadata(_exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md'))
        parent = record.get('expected_dispatch_head')
        parent_state = skill_router._parse_metadata(_exact_object(root,parent,'CENTRAL/CODEX_JOB_STATE.md'))
        if (re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M) != [parent]
                or set(_git(root,'diff','--name-only',publication,parent).splitlines()) - {'CENTRAL/CODEX_JOB_STATE.md'}
                or set(_git(root,'diff','--name-only',parent,commit).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md',path}
                or {k:v for k,v in parent_state.items() if k not in {'executor_status','executor_note','executor_checkpoint'}}
                    != {k:v for k,v in state.items() if k not in {'executor_status','executor_note','executor_checkpoint'}}
                or parent_state.get('executor_status') != 'ACTIVE' or consumed.get('executor_status') != 'ACTIVE'):
            raise PlanError('terminal unit projection consumption parent/activity mismatch')
        fields = {prefix+s for s in ('_grant_blob','_grant_consumed','_original_authorization_blob','_grant_publication_commit','_checkpoint')}
        if ({k:v for k,v in receipt.items() if k != 'consumption'} != grant
                or type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != blob
                or _git(root,'rev-parse',commit+':'+path) != proof.get(prefix+'_grant_blob')
                or consumed.get(prefix+'_grant_consumed') != 'true' or consumed.get(prefix+'_grant_blob') != proof[prefix+'_grant_blob']
                or consumed.get(prefix+'_original_authorization_blob') != blob
                or consumed.get(prefix+'_grant_publication_commit') != publication
                or {k:v for k,v in consumed.items() if k not in fields} != {k:v for k,v in parent_state.items() if k not in fields}
                or _git(root,'rev-parse',commit+':CENTRAL/CODEX_INPUT.md') != binding['input_blob']
                or _git(root,'rev-parse',commit+':'+pin['path']) != pin['blob']):
            raise PlanError('terminal unit projection durable one-use/prior state mismatch')
        for key,value in state.items():
            if key.endswith('_grant') and not key.startswith(prefix+'_'):
                if _git(root,'rev-parse',publication+':'+value) != _git(root,'rev-parse',commit+':'+value):
                    raise PlanError('terminal unit projection prior grant rewritten')
        observed = grant.get('observed_main_head'); checkpoint = record.get('main_checkpoint')
        _exact_object(root,observed,'tools/execution_planner.py');_exact_object(root,checkpoint,'tools/execution_planner.py')
        if (re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',checkpoint),re.M) != [observed]
                or set(_git(root,'diff','--name-only',observed,checkpoint).splitlines()) != paths
                or len(record.get('changed_main_paths', [])) != 4 or set(record['changed_main_paths']) != paths
                or consumed.get(prefix+'_checkpoint') != checkpoint):
            raise PlanError('terminal unit projection exact checkpoint/four-file delta mismatch')
        before = record.get('source_before_git_blobs', {}); after = record.get('source_after_git_blobs', {})
        pins = grant.get('expected_path_identities', {})
        if set(before) != paths or set(after) != paths or set(pins) != paths:
            raise PlanError('terminal unit projection source pins incomplete')
        for relative in paths:
            original_blob = _git(root,'rev-parse',observed+':'+relative)
            raw = subprocess.check_output(['git','cat-file','blob',original_blob],cwd=root)
            if (before[relative] != original_blob or pins[relative].get('git_blob') != original_blob
                    or pins[relative].get('sha256_git_bytes') != hashlib.sha256(raw).hexdigest()
                    or _git(root,'rev-parse',checkpoint+':'+relative) != after[relative]
                    or _git(root,'hash-object','--path='+relative,relative) != _successor_source_blob(root,relative,after[relative],replacements or {},replacement_base)
                    or (Path(root)/relative).is_symlink()):
                raise PlanError('terminal unit projection protected source drift: '+relative)
        return {p:_successor_source_blob(root,p,b,replacements or {},replacement_base) for p,b in after.items()}, observed, paths
    except (subprocess.CalledProcessError,ValueError,KeyError,TypeError) as error:
        if isinstance(error,PlanError): raise
        raise PlanError('terminal unit projection proof unavailable/invalid: '+str(error)) from error


def _successor_source_blob(root, relative, expected, replacements, base):
    if relative not in replacements or expected == replacements[relative]: return expected
    if _git(root,'rev-parse',base+':'+relative) != expected:
        raise PlanError('terminal unit projection successor before-source drift: '+relative)
    return replacements[relative]


def _retry_registration_successor_repair(root, plan, proof, *, replacements=None, replacement_base=None):
    """Verify one exact two-file successor without changing any old receipt."""
    prefix='w14_retry_registration_successor'
    publication=proof.get(prefix+'_grant_publication_commit')
    if not publication:
        if any(k.startswith(prefix+'_') for k in proof):
            raise PlanError('retry registration successor publication missing')
        return {},None,set()
    from tools.job_controller import _decision_json
    paths={'tools/execution_planner.py','tests/test_execution_planner.py'}
    binding=plan['binding'];path=proof.get(prefix+'_grant')
    if path!='DATA/Download/'+binding['task_id']+'/w14-retry-registration-successor-repair-authorization.json':
        raise PlanError('retry registration successor ingress owner mismatch')
    try:
        verify_plan(plan)
        grant=_decision_json(_exact_object(root,publication,path))
        state=skill_router._parse_metadata(_exact_object(root,publication,'CENTRAL/CODEX_JOB_STATE.md'))
        original_blob=_git(root,'rev-parse',publication+':'+path)
        permit=grant.get('one_time_bounded_repair',{});allowed=permit.get('allowed_main_paths',[])
        if (type(grant.get('schema_version')) is not int or grant['schema_version']!=1
                or grant.get('kind')!='USER_EXPLICIT_SAME_LOCK_SUCCESSOR_REPAIR_AUTHORIZATION'
                or grant.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('original_user_message')
                or not grant['user_authority'].get('approved_context')
                or grant.get('consumption')!={'count':0} or type(grant['consumption'].get('count')) is not int
                or original_blob!=proof.get(prefix+'_original_authorization_blob')
                or grant.get('authorization_id')!=proof.get(prefix+'_authorization_id')
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions']!=1 or len(allowed)!=2 or set(allowed)!=paths
                or any(grant.get(k) is not True for k in ('no_new_top_level_task','no_second_preflight','no_retry_budget_reset'))):
            raise PlanError('retry registration successor exact capability mismatch')
        for key in ('task_id','input_blob','base_commit','executor_thread_id','execution_checkout','target_repo'):
            if grant.get(key)!=binding[key]:raise PlanError('retry registration successor foreign grant: '+key)
        if grant.get('original_lock_commit')!=proof.get('dispatch_lock_commit'):
            raise PlanError('retry registration successor original lock mismatch')
        expected={'status':'RUNNING','task_id':binding['task_id'],'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
            'execution_checkout':binding['execution_checkout'],prefix+'_grant':path,
            prefix+'_authorization_id':grant['authorization_id'],prefix+'_grant_consumed':'false',
            prefix+'_observed_main_head':grant.get('observed_main_head'),
            prefix+'_pending_dispatch_head':grant.get('pending_dispatch_head')}
        if (any(state.get(k)!=v for k,v in expected.items())
                or state.get('executor_status') not in {'ACTIVE','INTERRUPTED','PENDING'}):
            raise PlanError('retry registration successor coordinator binding mismatch')
        preserved=grant.get('current_plan',{})
        original_plan=_decision_json(_exact_object(root,preserved.get('publication_commit'),preserved.get('path')))
        if (set(preserved)!={'path','blob','version','sha256','publication_commit'}
                or type(preserved.get('version')) is not int
                or preserved.get('path')!='TEMPORARY/'+binding['task_id']+'/execution-plan.json'
                or preserved['path']!=state.get('execution_plan_path')
                or _git(root,'rev-parse',publication+':'+preserved['path'])!=preserved['blob']
                or _git(root,'rev-parse',preserved['publication_commit']+':'+preserved['path'])!=preserved['blob']
                or preserved['blob']!=state.get('execution_plan_blob')
                or str(preserved['version'])!=state.get('execution_plan_version')
                or preserved['sha256']!=state.get('execution_plan_sha256') or original_plan['binding']!=binding
                or original_plan['version']!=preserved['version'] or original_plan['plan_sha256']!=preserved['sha256']):
            raise PlanError('retry registration successor current canonical plan mismatch')
        verify_plan(original_plan)
        for key in ('goal','priorities','authority_envelope','hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan'):
            if plan[key]!=original_plan[key]:raise PlanError('retry registration successor original authority changed')
        if (plan['ledger']['executions'][:len(original_plan['ledger']['executions'])]!=original_plan['ledger']['executions']
                or any(plan['ledger']['units'].get(k)!=v for k,v in original_plan['ledger']['units'].items() if v.get('state')=='DONE')):
            raise PlanError('retry registration successor original completed receipts changed')
        pending=grant['pending_dispatch_head']
        pending_state=skill_router._parse_metadata(_exact_object(root,pending,'CENTRAL/CODEX_JOB_STATE.md'))
        activity={'executor_status','executor_note','executor_checkpoint'}
        if (set(_git(root,'diff','--name-only',pending,publication).splitlines())-{'CENTRAL/CODEX_JOB_STATE.md',path}
                or {k:v for k,v in pending_state.items() if k not in activity and not k.startswith(prefix+'_')}
                    !={k:v for k,v in state.items() if k not in activity and not k.startswith(prefix+'_')}
                or _git(root,'rev-parse',pending+':'+preserved['path'])!=preserved['blob']):
            raise PlanError('retry registration successor pending authority changed')
        commit=proof.get(prefix+'_consumption_commit')
        receipt=_decision_json(_exact_object(root,commit,path));record=receipt.get('consumption',{})
        consumed=skill_router._parse_metadata(_exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md'))
        parent=record.get('expected_dispatch_head')
        if not isinstance(parent,str) or not re.fullmatch('[0-9a-f]{40}',parent):
            raise PlanError('retry registration successor exact consumption parent missing')
        parent_state=skill_router._parse_metadata(_exact_object(root,parent,'CENTRAL/CODEX_JOB_STATE.md'))
        if (re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M)!=[parent]
                or set(_git(root,'diff','--name-only',publication,parent).splitlines())-{'CENTRAL/CODEX_JOB_STATE.md'}
                or set(_git(root,'diff','--name-only',parent,commit).splitlines())!={'CENTRAL/CODEX_JOB_STATE.md',path}
                or {k:v for k,v in parent_state.items() if k not in activity}!={k:v for k,v in state.items() if k not in activity}
                or parent_state.get('executor_status')!='ACTIVE' or consumed.get('executor_status')!='ACTIVE'):
            raise PlanError('retry registration successor consumption parent/activity mismatch')
        fields={prefix+s for s in ('_grant_blob','_grant_consumed','_original_authorization_blob','_grant_publication_commit','_checkpoint')}
        if ({k:v for k,v in receipt.items() if k!='consumption'}!={k:v for k,v in grant.items() if k!='consumption'}
                or type(record.get('count')) is not int or record['count']!=1
                or record.get('original_authorization_blob')!=original_blob
                or _git(root,'rev-parse',commit+':'+path)!=proof.get(prefix+'_grant_blob')
                or consumed.get(prefix+'_grant_consumed')!='true'
                or consumed.get(prefix+'_grant_blob')!=proof.get(prefix+'_grant_blob')
                or consumed.get(prefix+'_original_authorization_blob')!=original_blob
                or consumed.get(prefix+'_grant_publication_commit')!=publication
                or {k:v for k,v in consumed.items() if k not in fields}!={k:v for k,v in parent_state.items() if k not in fields}
                or _git(root,'rev-parse',commit+':CENTRAL/CODEX_INPUT.md')!=binding['input_blob']
                or _git(root,'rev-parse',commit+':'+preserved['path'])!=preserved['blob']):
            raise PlanError('retry registration successor one-use or prior state changed')
        for key,value in state.items():
            if key.endswith('_grant') and not key.startswith(prefix+'_'):
                if _git(root,'rev-parse',publication+':'+value)!=_git(root,'rev-parse',commit+':'+value):
                    raise PlanError('retry registration successor prior consumed grant rewritten')
        checkpoint=record.get('main_checkpoint');observed=grant.get('observed_main_head')
        _exact_object(root,checkpoint,'tools/execution_planner.py');_exact_object(root,observed,'tools/execution_planner.py')
        if (re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',checkpoint),re.M)!=[observed]
                or set(_git(root,'diff','--name-only',observed,checkpoint).splitlines())!=paths
                or set(record.get('changed_main_paths',[]))!=paths or len(record.get('changed_main_paths',[]))!=2
                or consumed.get(prefix+'_checkpoint')!=checkpoint):
            raise PlanError('retry registration successor exact two-file source delta mismatch')
        before=record.get('source_before_git_blobs',{});after=record.get('source_after_git_blobs',{})
        if set(before)!=paths or set(after)!=paths:raise PlanError('retry registration successor exact source pins missing')
        for relative in paths:
            if (_git(root,'rev-parse',observed+':'+relative)!=before[relative]
                    or _git(root,'rev-parse',checkpoint+':'+relative)!=after[relative]
                    or _git(root,'hash-object','--path='+relative,relative)!=_successor_source_blob(root,relative,after[relative],replacements or {},replacement_base)
                    or (Path(root)/relative).is_symlink()):
                raise PlanError('retry registration successor protected source drift: '+relative)
        return {p:_successor_source_blob(root,p,b,replacements or {},replacement_base) for p,b in after.items()},observed,paths
    except (subprocess.CalledProcessError,ValueError,KeyError,TypeError) as error:
        if isinstance(error,PlanError):raise
        raise PlanError('retry registration successor proof unavailable/invalid: '+str(error)) from error


def _terminal_reference_repair(root, plan, proof):
    """Verify the exact one-use successor; preserve all earlier repair owners."""
    prefix = 'w14_review_terminal_reference'; publication = proof.get(prefix + '_grant_publication_commit')
    if not publication:
        if any(k.startswith(('w14_retry_registration_successor_','w14_f3_terminal_unit_projection_')) for k in proof):
            raise PlanError('retry registration successor prior terminal proof missing')
        return {}, None, set()
    from tools.job_controller import _decision_json
    binding = plan['binding']; path = proof.get(prefix + '_grant')
    if path != 'DATA/Download/' + binding['task_id'] + '/w14-independent-review-terminal-reference-authorization.json':
        raise PlanError('terminal reference grant ingress owner mismatch')
    try:
        grant = _decision_json(_exact_object(root, publication, path))
        state = skill_router._parse_metadata(_exact_object(root, publication, 'CENTRAL/CODEX_JOB_STATE.md'))
        original_blob = _git(root, 'rev-parse', publication + ':' + path)
        if (type(grant.get('schema_version')) is not int or grant['schema_version'] != 1
                or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BOUNDED_REVIEW_AND_REPAIR'
                or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('original_user_message')
                or not grant['user_authority'].get('approved_context')
                or grant.get('preserve_status') != 'RUNNING'
                or grant.get('preserve_research_intent') is not True
                or grant.get('consumption') != {'count': 0}
                or type(grant['consumption'].get('count')) is not int
                or original_blob != proof.get(prefix + '_original_authorization_blob')
                or grant.get('authorization_id') != proof.get(prefix + '_authorization_id')):
            raise PlanError('terminal reference original authorization mismatch')
        for field, key in [('task_id','task_id'), ('current_input_blob','input_blob'),
                ('running_main_base','base_commit'), ('executor_thread_id','executor_thread_id'),
                ('execution_checkout','execution_checkout'), ('target_repo','target_repo'), ('preserve_job','mainline_job')]:
            if grant.get(field) != binding[key]: raise PlanError('terminal reference foreign grant: ' + field)
        if grant.get('original_lock_commit') != proof.get('dispatch_lock_commit'):
            raise PlanError('terminal reference original lock mismatch')
        permit = grant.get('one_time_bounded_repair', {}); allowed = permit.get('allowed_main_paths', [])
        if (permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions'] != 1 or len(allowed) != 4 or set(allowed) != TERMINAL_REFERENCE_PATHS
                or permit.get('allowed_control_plane_paths') != ['CENTRAL/CODEX_JOB_STATE.md', path]):
            raise PlanError('terminal reference exact four-file capability mismatch')
        review = grant.get('independent_review_authorization', {})
        if (review.get('authorized') is not True or type(review.get('max_reviewers')) is not int
                or review['max_reviewers'] != 1 or review.get('mode') != 'READ_ONLY'
                or review.get('canonical_write_permission') is not False):
            raise PlanError('terminal reference independent reviewer boundary mismatch')
        expected_state = {'status':'RUNNING','executor_status':'ACTIVE', 'task_id':binding['task_id'],
            'running_input_blob':binding['input_blob'], 'running_main_base':binding['base_commit'],
            'executor_thread_id':binding['executor_thread_id'], prefix+'_grant':path,
            prefix+'_authorization_id':grant['authorization_id'], prefix+'_grant_consumed':'false',
            prefix+'_observed_main_head':grant.get('observed_main_head')}
        if any(state.get(k) != v for k,v in expected_state.items()):
            raise PlanError('terminal reference coordinator publication mismatch')
        preserved = grant.get('preserve_execution_plan', {})
        original_plan = _decision_json(_exact_object(root,preserved.get('publication_commit'),preserved.get('path')))
        if (preserved.get('path') != state.get('execution_plan_path')
                or _git(root,'rev-parse',publication+':'+preserved['path']) != preserved.get('blob')
                or _git(root,'rev-parse',preserved['publication_commit']+':'+preserved['path']) != preserved.get('blob')
                or preserved['blob'] != state.get('execution_plan_blob')
                or str(preserved.get('version')) != state.get('execution_plan_version')
                or preserved.get('sha256') != state.get('execution_plan_sha256')
                or original_plan['binding'] != binding):
            raise PlanError('terminal reference original canonical plan mismatch')
        verify_plan(original_plan)
        for key in ('goal','priorities','authority_envelope','hard_boundaries','reserved_decisions','dynamic_branches','terminal_plan'):
            if plan[key] != original_plan[key]: raise PlanError('terminal reference original authority changed')
        if (plan['ledger']['executions'][:len(original_plan['ledger']['executions'])] != original_plan['ledger']['executions']
                or any(plan['ledger']['units'].get(k) != v for k,v in original_plan['ledger']['units'].items() if v.get('state') == 'DONE')):
            raise PlanError('terminal reference original execution receipts changed')
        commit = proof.get(prefix + '_consumption_commit')
        receipt = _decision_json(_exact_object(root, commit, path)); record = receipt.get('consumption', {})
        consumed_state = skill_router._parse_metadata(_exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md'))
        receipt_parents = re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',commit),re.M)
        parent = record.get('expected_dispatch_head')
        if not isinstance(parent,str) or not re.fullmatch(r'[0-9a-f]{40}',parent):
            raise PlanError('terminal reference exact consumption parent missing')
        parent_state = skill_router._parse_metadata(_exact_object(root,parent,'CENTRAL/CODEX_JOB_STATE.md'))
        if (receipt_parents != [parent]
                or set(_git(root,'diff','--name-only',publication,parent).splitlines()) - {'CENTRAL/CODEX_JOB_STATE.md'}
                or set(_git(root,'diff','--name-only',parent,commit).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md',path}
                or set(_git(root,'diff','--name-only',publication,commit).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md',path}):
            raise PlanError('terminal reference exact control-plane consumption delta mismatch')
        activity_fields = {'executor_status','executor_note','executor_checkpoint'}
        consumption_fields = {prefix+suffix for suffix in ('_grant_blob','_grant_consumed',
            '_original_authorization_blob','_grant_publication_commit','_checkpoint')}
        if (parent_state.get('executor_status') != 'ACTIVE'
                or consumed_state.get('executor_status') != 'ACTIVE'
                or {k:v for k,v in parent_state.items() if k not in activity_fields}
                    != {k:v for k,v in state.items() if k not in activity_fields}
                or {k:v for k,v in consumed_state.items() if k not in consumption_fields}
                    != {k:v for k,v in parent_state.items() if k not in consumption_fields}):
            raise PlanError('terminal reference same-lock activity or prior state changed')
        if ({k:v for k,v in receipt.items() if k != 'consumption'} != {k:v for k,v in grant.items() if k != 'consumption'}
                or type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != original_blob
                or _git(root,'rev-parse',commit+':'+path) != proof.get(prefix+'_grant_blob')
                or consumed_state.get(prefix+'_grant_consumed') != 'true'
                or consumed_state.get(prefix+'_grant_blob') != proof[prefix+'_grant_blob']
                or consumed_state.get(prefix+'_original_authorization_blob') != original_blob
                or consumed_state.get(prefix+'_grant_publication_commit') != publication):
            raise PlanError('terminal reference durable one-use consumption mismatch')
        for key,value in state.items():
            if not key.startswith(prefix+'_') and key not in activity_fields and consumed_state.get(key) != value:
                raise PlanError('terminal reference prior control state changed: ' + key)
            if key.endswith('_grant') and not key.startswith(prefix+'_'):
                if _git(root,'rev-parse',publication+':'+value) != _git(root,'rev-parse',commit+':'+value):
                    raise PlanError('terminal reference prior consumed grant changed')
        if (_git(root,'rev-parse',commit+':CENTRAL/CODEX_INPUT.md') != binding['input_blob']
                or _git(root,'rev-parse',commit+':'+preserved['path']) != preserved['blob']):
            raise PlanError('terminal reference original input/canonical plan changed at consumption')
        checkpoint = record.get('main_checkpoint'); observed = grant.get('observed_main_head')
        _exact_object(root,checkpoint,'tools/execution_planner.py');_exact_object(root,observed,'tools/execution_planner.py')
        parents = re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',checkpoint),re.M)
        if parents != [observed]: raise PlanError('terminal reference main checkpoint parent mismatch')
        if (set(_git(root,'diff','--name-only',observed,checkpoint).splitlines()) != TERMINAL_REFERENCE_PATHS
                or set(record.get('changed_main_paths',[])) != TERMINAL_REFERENCE_PATHS
                or consumed_state.get(prefix+'_checkpoint') != checkpoint):
            raise PlanError('terminal reference exact main delta mismatch')
        replacements = {}; before = record.get('source_before_git_blobs', {}); after = record.get('source_after_git_blobs', {})
        if set(before) != TERMINAL_REFERENCE_PATHS or set(after) != TERMINAL_REFERENCE_PATHS:
            raise PlanError('terminal reference exact source pins incomplete')
        historical,historical_base,historical_paths=_historical_owner_scope_handoff(root,plan,proof)
        f3,f3_base,_=_terminal_unit_projection_repair(root,plan,proof,replacements=historical,replacement_base=historical_base)
        successor,successor_base,_=_retry_registration_successor_repair(root,plan,proof,replacements=f3,replacement_base=f3_base)
        for relative in TERMINAL_REFERENCE_PATHS:
            expected=after[relative]
            if relative in successor:
                if _git(root,'rev-parse',successor_base+':'+relative)!=expected:
                    raise PlanError('retry registration successor before-source drift: '+relative)
                expected=successor[relative]
            expected=_successor_source_blob(root,relative,expected,f3,f3_base)
            if (_git(root,'rev-parse',observed+':'+relative) != before[relative]
                    or _git(root,'rev-parse',checkpoint+':'+relative) != after[relative]
                    or _git(root,'hash-object','--path='+relative,relative) != expected
                    or (Path(root)/relative).is_symlink()):
                raise PlanError('terminal reference protected source drift: ' + relative)
            replacements[relative] = expected
        replacements.update({p:b for p,b in historical.items() if p not in replacements})
        return replacements, observed, TERMINAL_REFERENCE_PATHS | historical_paths
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError) as error:
        if isinstance(error, PlanError): raise
        raise PlanError('terminal reference receipt unavailable/invalid: ' + str(error)) from error


def _first_bounded_repair_bootstrap(root, plan, proof):
    """Verify the exact post-plan, two-source bootstrap and its one-use receipt."""
    prefix = 'first_bounded_repair_bootstrap'
    nested = proof.get('bounded_repair_first_bootstrap')
    if nested is not None:
        if (not isinstance(nested,dict) or not nested or any(not k.startswith(prefix+'_') for k in nested)
                or any(k.startswith(prefix+'_') for k in proof)):
            raise PlanError('first repair bootstrap ambiguous/foreign proof projection')
        proof = {**proof,**nested}
    publication = proof.get(prefix + '_grant_publication_commit')
    if not publication:
        if any(k.startswith(prefix + '_') for k in proof):
            raise PlanError('first repair bootstrap original publication missing')
        return {}
    from tools.job_controller import _decision_json
    root = Path(root); binding = plan['binding']
    paths = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
    state_path = 'CENTRAL/CODEX_JOB_STATE.md'
    path = 'DATA/Download/' + binding['task_id'] + '/first-bounded-repair-bootstrap-authorization.json'
    def at(commit, relative): return _decision_json(_exact_object(root, commit, relative))
    def blob(commit, relative):
        _exact_object(root, commit, relative)
        return _git(root, 'rev-parse', commit + ':' + relative)
    def state(commit): return skill_router._parse_metadata(_exact_object(root, commit, state_path))
    def parents(commit):
        if not re.fullmatch('[0-9a-f]{40}', commit or ''):
            raise PlanError('first repair bootstrap exact commit missing')
        if subprocess.run(['git','cat-file','-e',commit+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=1','origin',commit],cwd=root,check=True,capture_output=True)
        return re.findall(r'^parent ([0-9a-f]{40})$', _git(root, 'cat-file', '-p', commit), re.M)
    def chain(head, stop):
        seen = set()
        while head != stop:
            if head in seen: raise PlanError('first repair bootstrap cyclic control ancestry')
            seen.add(head); previous = parents(head)
            if len(previous) != 1: raise PlanError('first repair bootstrap disconnected control ancestry')
            yield head; head = previous[0]
        parents(stop)
    def equal(left, right, omitted=()):
        return {k:v for k,v in left.items() if k not in omitted} == {k:v for k,v in right.items() if k not in omitted}
    try:
        grant = at(publication, path); auth = blob(publication, path)
        permit = grant.get('one_time_post_plan_bootstrap_repair', {})
        continuation = grant.get('continuation', {}); protocol = grant.get('consumption_protocol', {})
        if (type(grant.get('schema_version')) is not int or grant['schema_version'] != 1
                or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_FIRST_BOUNDED_REPAIR_BOOTSTRAP'
                or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('original_user_message') or not grant['user_authority'].get('approved_context')
                or set(grant['user_authority'].get('approved_paths', [])) != paths
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions'] != 1 or len(permit.get('allowed_main_paths', [])) != 2
                or set(permit['allowed_main_paths']) != paths
                or set(permit.get('allowed_control_plane_paths', [])) != {state_path, path}
                or not permit.get('required_repairs')
                or any(continuation.get(k) is not True for k in ('same_task','same_lock','same_writer',
                    'no_second_preflight','no_retry_reset','preserve_original_intent_and_history',
                    'terminalization_only','science_execution_forbidden'))
                or continuation.get('preserve_terminal_status_target') != 'BLOCKED'
                or proof.get(prefix + '_grant') != path or proof.get(prefix + '_original_authorization_blob') != auth
                or proof.get(prefix + '_authorization_id') != grant.get('authorization_id')
                or not grant.get('authorization_id') or proof.get(prefix + '_grant_consumed') != 'true'):
            raise PlanError('first repair bootstrap exact authority mismatch')
        if (any(grant.get(k) != binding[k] for k in ('task_id','input_blob','base_commit','executor_thread_id',
                'execution_checkout','target_repo','mainline_job'))
                or grant.get('original_lock_commit') != proof.get('dispatch_lock_commit')):
            raise PlanError('first repair bootstrap foreign identity')
        lock = grant['original_lock_commit']; pending = grant.get('expected_dispatch_head')
        original = state(publication); before_publication = state(pending)
        expected = {'status':'RUNNING','task_id':binding['task_id'],'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
            'execution_checkout':binding['execution_checkout'],'target_repo':binding['target_repo'],'mainline_job':binding['mainline_job']}
        plan_pin = grant.get('current_plan', {})
        plan_path = 'TEMPORARY/' + binding['task_id'] + '/execution-plan.json'
        plan_fields = {'execution_plan_path':plan_path,'execution_plan_blob':plan_pin.get('blob'),
            'execution_plan_version':str(plan['version']),'execution_plan_sha256':plan['plan_sha256']}
        initial = {prefix+'_grant':path,prefix+'_authorization_id':grant['authorization_id'],
            prefix+'_grant_blob':auth,prefix+'_original_authorization_blob':auth,prefix+'_grant_consumed':'false',
            prefix+'_observed_main_head':grant.get('observed_main_head'),prefix+'_pending_dispatch_head':pending}
        if (plan_pin.get('path') != plan_path or plan_pin.get('version') != plan['version']
                or plan_pin.get('sha256') != plan['plan_sha256']
                or at(plan_pin.get('publication_commit'), plan_path) != plan
                or blob(plan_pin['publication_commit'], plan_path) != plan_pin.get('blob')
                or any(state(plan_pin['publication_commit']).get(k) != v for k,v in {**expected,**plan_fields}.items())
                or parents(publication) != [pending]
                or set(_git(root,'diff','--name-only',pending,publication).splitlines()) != {state_path,path}
                or not equal(original,before_publication,{k for k in original if k.startswith(prefix+'_')})
                or any(state(c).get(k) != v for c in (lock,pending,publication) for k,v in expected.items())
                or any(original.get(k) != v for k,v in {**plan_fields,**initial}.items())):
            raise PlanError('first repair bootstrap original plan/publication/lock mismatch')
        list(chain(pending,lock))
        prerequisite = grant.get('prerequisite_unconsumed_repair', {})
        repair_path = prerequisite.get('path'); path_guard(repair_path)
        if not repair_path.startswith('DATA/Download/'+binding['task_id']+'/'):
            raise PlanError('first repair bootstrap foreign prerequisite')
        if (prerequisite.get('must_remain_unconsumed_until_bootstrap_complete') is not True
                or original.get('bounded_repair_grant') != repair_path
                or original.get('bounded_repair_authorization_id') != prerequisite.get('authorization_id')
                or original.get('bounded_repair_grant_consumed') != 'false'
                or original.get('bounded_repair_grant_blob') != prerequisite.get('original_authorization_blob')
                or blob(publication,repair_path) != prerequisite.get('original_authorization_blob')
                or 'prior_consumed_repair' in at(publication,repair_path)):
            raise PlanError('first repair bootstrap prerequisite is not a first unconsumed repair')
        commit = proof.get(prefix+'_consumption_commit'); receipt = at(commit,path); record = receipt.get('consumption', {})
        parent = record.get('expected_dispatch_head'); before = state(parent); after = state(commit)
        activity = {'executor_status','executor_note','executor_checkpoint'}
        for c in chain(parent,publication):
            ps = parents(c)
            if (set(_git(root,'diff','--name-only',ps[0],c).splitlines()) != {state_path}
                    or not equal(state(c),original,activity)
                    or blob(c,repair_path) != prerequisite['original_authorization_blob']):
                raise PlanError('first repair bootstrap intervening authority/plan changed')
        updates = {prefix+s for s in ('_grant_blob','_grant_consumed','_grant_publication_commit','_checkpoint','_consumption_parent')}
        if (parents(commit) != [parent] or not equal(receipt,grant,{'consumption'})
                or type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != auth
                or set(_git(root,'diff','--name-only',parent,commit).splitlines()) != {state_path,path}
                or before.get('executor_status') != 'ACTIVE' or after.get('executor_status') != 'ACTIVE'
                or before.get(prefix+'_grant_consumed') != 'false' or before.get(prefix+'_grant_blob') != auth
                or not equal(before,after,updates) or after.get(prefix+'_grant_consumed') != 'true'
                or after.get(prefix+'_grant_publication_commit') != publication
                or after.get(prefix+'_consumption_parent') != parent
                or after.get(prefix+'_grant_blob') != blob(commit,path)
                or proof.get(prefix+'_grant_blob') != blob(commit,path)
                or any(after.get(k) != v for k,v in {**expected,**plan_fields}.items())
                or blob(commit,repair_path) != prerequisite['original_authorization_blob']
                or after.get('bounded_repair_grant_consumed') != 'false'):
            raise PlanError('first repair bootstrap one-use consumption/control mismatch')
        for c in (lock,pending,publication,parent,commit):
            if blob(c,'CENTRAL/CODEX_INPUT.md') != binding['input_blob']:
                raise PlanError('first repair bootstrap original input changed')
        checkpoint = record.get('main_checkpoint'); observed = grant.get('observed_main_head')
        if (protocol.get('source_checkpoint_parent') != observed or protocol.get('control_state_prefix') != prefix+'_'
                or set(protocol.get('source_checkpoint_changed_paths_exact',[])) != paths
                or parents(checkpoint) != [observed]
                or set(_git(root,'diff','--name-only',observed,checkpoint).splitlines()) != paths
                or record.get('changed_main_paths') != sorted(paths)
                or proof.get(prefix+'_checkpoint') != checkpoint or after.get(prefix+'_checkpoint') != checkpoint
                or set(grant.get('expected_path_identities',{})) != paths
                or set(record.get('source_before_git_blobs',{})) != paths
                or set(record.get('source_after_git_blobs',{})) != paths):
            raise PlanError('first repair bootstrap exact two-file checkpoint mismatch')
        for relative,pin in grant['expected_path_identities'].items():
            source = blob(observed,relative); raw = subprocess.check_output(['git','cat-file','blob',source],cwd=root)
            if (source != pin.get('git_blob') or hashlib.sha256(raw).hexdigest() != pin.get('sha256_git_bytes')
                    or record['source_before_git_blobs'][relative] != source
                    or record['source_after_git_blobs'][relative] != blob(checkpoint,relative)):
                raise PlanError('first repair bootstrap source pin/receipt drift')
        if commit != _git(root,'rev-parse','origin/gpt-dispatch') and commit not in set(chain(_git(root,'rev-parse','origin/gpt-dispatch'),lock)):
            raise PlanError('FIRST_REPAIR_BOOTSTRAP_CONSUMPTION_NOT_DURABLE')
        return {'paths':paths,'checkpoint':checkpoint,'observed':observed,'receipt_commit':commit,
                'grant_path':path,'grant_blob':blob(commit,path),'sources':record['source_after_git_blobs']}
    except (subprocess.CalledProcessError, KeyError, TypeError, OSError) as error:
        raise PlanError('first repair bootstrap proof unavailable/invalid: '+str(error)) from error


class _VerifiedRepairSuccessor:
    """Internal physical projection built only after exact consumed lineage checks."""
    def __init__(self, before, after, recovery_entries=None):
        self.before, self.after = before, after
        self.recovery_entries=recovery_entries

    def source(self, relative, historical):
        if relative not in self.after: return historical
        if self.before.get(relative) != historical:
            raise PlanError('terminal recovery historical/source boundary mismatch')
        return self.after[relative]

    def missing(self, root, relative):
        target=Path(root)/relative
        if self.recovery_entries is None or target.exists() or target.is_symlink():return False
        expected=self.after.get(relative);entry=self.recovery_entries.get(relative)
        if (not expected or entry not in {('100644',expected),('100755',expected)}
                or _git(root,'rev-parse','HEAD:'+relative)!=expected
                or _git(root,'rev-parse',':'+relative)!=expected
                or any(p.is_symlink() for p in target.parents if p==Path(root) or p.is_relative_to(Path(root)))):
            raise PlanError('terminal recovery missing source is not HEAD/index identical')
        return True


def _terminal_recovery_umbrella_scope(root, plan, proof, *, recovery_entries=None):
    """One consumed terminal-only window; no science, policy or new lock authority."""
    from tools.job_controller import _decision_json
    root=Path(root); b=plan['binding']; sp='CENTRAL/CODEX_JOB_STATE.md'; ip='CENTRAL/CODEX_INPUT.md'
    def commit(c):
        if not re.fullmatch('[a-f0-9]{40}',c or ''):raise PlanError('terminal recovery exact commit missing')
        if subprocess.run(['git','cat-file','-e',c+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=2','origin',c],cwd=root,check=True,capture_output=True)
        return c
    def parents(c):return re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',commit(c)).split('\n\n',1)[0],re.M)
    def obj(c,p):return _decision_json(_git(root,'show',commit(c)+':'+p))
    def blob(c,p):return _git(root,'rev-parse',commit(c)+':'+p)
    def state(c):return skill_router._parse_metadata(_git(root,'show',commit(c)+':'+sp))
    def delta(a,c):return set(_git(root,'diff','--name-only',commit(a),commit(c)).splitlines())
    def chain(tip,anchor):
        seen=set()
        while tip!=anchor:
            if tip in seen or tip==proof.get('dispatch_lock_commit'):raise PlanError('terminal recovery publication not durable/ancestral')
            seen.add(tip);ps=parents(tip)
            if len(ps)!=1:raise PlanError('terminal recovery non-single-parent lineage')
            yield tip,ps[0];tip=ps[0]
    def owned(c, *, active=False):
        s=state(c)
        expected={'task_id':b['task_id'],'running_input_blob':b['input_blob'],'running_main_base':b['base_commit'],
            'executor_thread_id':b['executor_thread_id'],'execution_checkout':b['execution_checkout'],
            'target_repo':b['target_repo'],'mainline_job':b['mainline_job'],'status':'RUNNING'}
        if any(s.get(k)!=v for k,v in expected.items()) or blob(c,ip)!=b['input_blob']:
            raise PlanError('terminal recovery control identity mismatch')
        if active and s.get('executor_status')!='ACTIVE':raise PlanError('terminal recovery consumption not ACTIVE')
        path='TEMPORARY/'+b['task_id']+'/execution-plan.json'
        if (s.get('execution_plan_path')!=path or s.get('execution_plan_version')!=str(plan['version'])
                or s.get('execution_plan_sha256')!=plan['plan_sha256'] or blob(c,path)!=s.get('execution_plan_blob')
                or obj(c,path)!=plan):raise PlanError('terminal recovery frozen plan/ledger mismatch')
        return s
    publication=commit(proof.get('bounded_repair_grant_publication_commit'))
    path=proof.get('bounded_repair_grant');path_guard(path)
    if not path.startswith('DATA/Download/'+b['task_id']+'/') or not path.endswith('.json'):
        raise PlanError('terminal recovery grant owner mismatch')
    grant=obj(publication,path);auth=blob(publication,path);window=grant.get('terminal_recovery_umbrella',{})
    initial_paths={'tools/execution_planner.py','tests/test_execution_planner.py'}
    source_ceiling=initial_paths|{'tools/skill_router.py','tests/test_workflow_skill_integration_v2.py',
        'tools/job_controller.py','tools/finalize_dispatch.ps1','tools/ack_dispatch.ps1','tools/execution_readiness.py',
        'tools/retry_guard.py','tests/test_terminal_workflow_reliability.py','tests/test_remote_governance_verification.py',
        'tests/test_dispatch_running_lock.py','tests/test_gpt_dispatch_write_scope.py','tests/test_dispatch_content_compliance.py'}
    packaging={'RESULTS/'+b['task_id']+s for s in ('.json','.md')}|{'CENTRAL/CURRENT_STATUS.md','CENTRAL/ARCHITECTURE_REVIEW_STATE.json'}
    continuation=grant.get('continuation',{})
    if (grant.get('schema_version')!=1 or grant.get('kind')!='USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR'
            or grant.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
            or not grant['user_authority'].get('original_user_message')
            or grant.get('preserve_status')!='RUNNING' or grant.get('preserve_task_id') is not True
            or grant.get('preserve_research_intent') is not True
            or grant.get('original_lock_commit')!=proof.get('dispatch_lock_commit')
            or grant.get('authorization_id')!=proof.get('bounded_repair_authorization_id')
            or auth!=proof.get('bounded_repair_original_authorization_blob')
            or grant.get('one_time_bounded_repair',{}).get('authorized') is not True
            or type(grant['one_time_bounded_repair'].get('max_consumptions')) is not int
            or grant['one_time_bounded_repair']['max_consumptions']!=1
            or grant['one_time_bounded_repair'].get('allowed_main_paths')!=sorted(initial_paths)
            or set(grant['user_authority'].get('approved_paths',[]))!=initial_paths
            or any(continuation.get(k) is not True for k in ('same_task','same_lock','same_writer','no_second_preflight',
                'no_retry_reset','preserve_original_intent_and_history','terminalization_only','science_execution_forbidden',
                'no_additional_user_go_for_umbrella_repairs'))):raise PlanError('terminal recovery original authorization mismatch')
    for field,key in [('task_id','task_id'),('current_input_blob','input_blob'),('running_main_base','base_commit'),
            ('executor_thread_id','executor_thread_id'),('execution_checkout','execution_checkout'),
            ('target_repo','target_repo'),('preserve_job','mainline_job')]:
        if grant.get(field)!=b[key]:raise PlanError('terminal recovery foreign '+field)
    sources=window.get('allowed_main_paths',[]);package_paths=window.get('allowed_packaging_paths',[])
    if (window.get('schema')!='TERMINAL_RECOVERY_UMBRELLA_V1' or window.get('active_after_initial_consumption') is not True
            or window.get('terminal_status_target')!='BLOCKED' or type(window.get('max_distinct_repairs')) is not int
            or not 1<=window['max_distinct_repairs']<=8 or type(window.get('max_attempts_per_root_cause')) is not int
            or not 1<=window['max_attempts_per_root_cause']<=2 or len(sources)!=len(set(sources))
            or not initial_paths<=set(sources)<=source_ceiling or len(package_paths)!=len(set(package_paths))
            or set(package_paths)!=packaging
            or set(window.get('forbidden_classes',[]))!={'SCIENCE','RESEARCH_AUTHORITY','JOB_TRANSITION','MODEL_OR_BASELINE',
                'DATA_SEMANTICS','2026','FREEZE','PRODUCTION','POLICY_OR_WORKFLOW_CHANGE'}
            or window.get('continue_until')!=['EXACT_MAIN_CI_PASS','MATCHING_BLOCKED_ACK','TRANSPORT_RETIRED']
            or window.get('stop_if')!=['PATH_OUTSIDE_ENVELOPE','RESERVED_DECISION','ROOT_CAUSE_RETRY_EXHAUSTED','INTEGRITY_CONFLICT']):
        raise PlanError('terminal recovery bounded window invalid')
    pending=commit(grant.get('expected_dispatch_head'));published=owned(publication)
    if (parents(publication)!=[pending] or delta(pending,publication)!={sp,path}
            or published.get('bounded_repair_grant')!=path or published.get('bounded_repair_grant_blob')!=auth
            or published.get('bounded_repair_original_authorization_blob')!=auth
            or published.get('bounded_repair_grant_consumed')!='false'
            or published.get('bounded_repair_authorization_id')!=grant['authorization_id']):
        raise PlanError('terminal recovery coordinator publication mismatch')
    owned(pending);observed=commit(grant.get('observed_main_head'))
    expected=grant.get('expected_path_identities',{})
    if set(expected)!=initial_paths:raise PlanError('terminal recovery original source pins missing')
    for p,pin in expected.items():
        raw=subprocess.check_output(['git','cat-file','blob',blob(observed,p)],cwd=root)
        if pin!={'git_blob':blob(observed,p),'sha256_git_bytes':hashlib.sha256(raw).hexdigest()}:
            raise PlanError('terminal recovery original source pins drift')
    initial=commit(proof.get('bounded_repair_consumption_commit'));initial_receipt=obj(initial,path)
    record=initial_receipt.get('consumption',{});parent=commit(record.get('expected_dispatch_head'))
    if ({k:v for k,v in initial_receipt.items() if k!='consumption'}!=grant or type(record.get('count')) is not int
            or record['count']!=1 or record.get('original_authorization_blob')!=auth
            or parents(initial)!=[parent] or delta(parent,initial)!={sp,path}
            or record.get('terminal_recovery_repairs')!=[]):raise PlanError('terminal recovery one-use consumption mismatch')
    before=owned(parent,active=True);after=owned(initial,active=True)
    activity={'executor_status','executor_note','executor_checkpoint'}
    for c,p in chain(parent,publication):
        if delta(p,c)!={sp} or {k:v for k,v in owned(c).items() if k not in activity}!={k:v for k,v in published.items() if k not in activity}:
            raise PlanError('terminal recovery intervening control authority')
        if blob(c,path)!=auth:raise PlanError('terminal recovery original grant rewritten')
    prior=grant.get('prior_consumed_repair',{});old_proof=proof.get('bounded_repair_previous_proof')
    if not isinstance(old_proof,dict) or 'bounded_repair_previous_proof' in old_proof:
        raise PlanError('terminal recovery exact previous proof missing')
    def bootstrap_projection(value):
        flat={k:v for k,v in value.items() if k.startswith('first_bounded_repair_bootstrap_')}
        nested=value.get('bounded_repair_first_bootstrap')
        if nested is not None and (flat or not isinstance(nested,dict)):
            raise PlanError('terminal recovery ambiguous bootstrap projection')
        return nested if nested is not None else flat
    if (bootstrap_projection(proof)!=bootstrap_projection(old_proof)
            or proof.get('bounded_repair_grant_consumed')!='true'):
        raise PlanError('terminal recovery bootstrap/consumed projection differs from verified prior proof')
    previous_path=prior.get('grant_path');path_guard(previous_path)
    if (prior.get('count')!=1 or prior.get('preserve_original_authorization_and_consumption_unchanged') is not True
            or prior.get('main_checkpoint')!=observed or old_proof.get('bounded_repair_grant')!=previous_path
            or old_proof.get('bounded_repair_grant_blob')!=prior.get('consumed_grant_blob')
            or old_proof.get('bounded_repair_original_authorization_blob')!=prior.get('original_authorization_blob')
            or old_proof.get('bounded_repair_grant_publication_commit')!=proof.get('bounded_repair_prior_authorization_commit')
            or blob(publication,previous_path)!=prior.get('consumed_grant_blob')
            or blob(initial,previous_path)!=prior.get('consumed_grant_blob')):
        raise PlanError('terminal recovery immutable prior receipt mismatch')
    updates={'bounded_repair_grant_blob','bounded_repair_grant_consumed','bounded_repair_grant_publication_commit',
        'previous_bounded_repair_grant_blob','previous_bounded_repair_grant_consumed'}
    if ({k:v for k,v in before.items() if k not in updates}!={k:v for k,v in after.items() if k not in updates}
            or before.get('bounded_repair_grant_consumed')!='false' or blob(parent,path)!=auth
            or after.get('bounded_repair_grant_consumed')!='true' or after.get('bounded_repair_grant_blob')!=blob(initial,path)
            or after.get('bounded_repair_grant_publication_commit')!=publication
            or after.get('previous_bounded_repair_grant_blob')!=prior['consumed_grant_blob']
            or after.get('previous_bounded_repair_grant_consumed')!='true'):
        raise PlanError('terminal recovery exact consumption state mismatch')
    latest=commit(proof.get('bounded_repair_terminal_recovery_commit',initial));receipt=obj(latest,path)
    if blob(latest,path)!=proof.get('bounded_repair_grant_blob') or {k:v for k,v in receipt.items() if k!='consumption'}!=grant:
        raise PlanError('terminal recovery current receipt reference mismatch')
    current=receipt.get('consumption',{});repairs=current.get('terminal_recovery_repairs')
    # The original initial source checkpoint/count may never be reset.
    if not isinstance(repairs,list) or {k:v for k,v in current.items() if k!='terminal_recovery_repairs'}!={k:v for k,v in record.items() if k!='terminal_recovery_repairs'}:
        raise PlanError('terminal recovery initial consumption rewritten')
    source_after={};source_before={p:blob(observed,p) for p in initial_paths};causes={}
    def source_record(row, prior_checkpoint, *, first=False):
        cause=row.get('root_cause');attempt=row.get('attempt')
        if (not re.fullmatch('[A-Z][A-Z0-9_]{0,119}',cause or '') or type(attempt) is not int
                or attempt!=causes.get(cause,0)+1 or attempt>window['max_attempts_per_root_cause']):
            raise PlanError('terminal recovery root cause retry exhausted/invalid')
        causes[cause]=attempt
        if len(causes)>window['max_distinct_repairs']:raise PlanError('terminal recovery distinct repair budget exhausted')
        cp=commit(row.get('main_checkpoint'));ps=parents(cp)
        if len(ps)!=1:raise PlanError('terminal recovery source checkpoint has merged/root parent')
        start=ps[0];changes=row.get('changed_main_paths',[])
        if not isinstance(changes,list) or len(changes)!=len(set(changes)) or set(changes)!=delta(start,cp):
            raise PlanError('terminal recovery source delta receipt mismatch')
        protected=set(changes)-packaging
        if (not protected or protected-set(sources) or set(changes)-set(sources)-packaging
                or (first and (start!=observed or set(changes)!=initial_paths))):
            raise PlanError('terminal recovery path outside envelope')
        for c,p in chain(start,prior_checkpoint):
            if delta(p,c)-packaging:raise PlanError('terminal recovery intervening unreceipted source')
        old=row.get('source_before_git_blobs',{});new=row.get('source_after_git_blobs',{})
        if set(old)!=protected or set(new)!=protected:raise PlanError('terminal recovery source proof incomplete')
        for p in protected:
            if old[p]!=blob(start,p) or new[p]!=blob(cp,p) or (p in source_after and old[p]!=source_after[p]):
                raise PlanError('terminal recovery source chain discontinuity')
            source_after[p]=new[p]
        return cp
    checkpoint=source_record(record,observed,first=True)
    seen_records=[]
    for c,p in reversed(list(chain(latest,initial))):
        prev=obj(p,path);now=obj(c,path);cs=owned(c);ps=owned(p)
        if delta(p,c)=={sp}:
            if cs.get('executor_status') not in ('ACTIVE','INTERRUPTED'):
                raise PlanError('terminal recovery activity status invalid')
            if now!=prev or {k:v for k,v in cs.items() if k not in activity}!={k:v for k,v in ps.items() if k not in activity}:
                raise PlanError('terminal recovery activity rewrote receipt/authority')
            continue
        if cs.get('executor_status')!='ACTIVE':raise PlanError('terminal recovery consumption not ACTIVE')
        prev_rows=prev.get('consumption',{}).get('terminal_recovery_repairs',[]);rows=now.get('consumption',{}).get('terminal_recovery_repairs',[])
        if (delta(p,c)!={sp,path} or {k:v for k,v in now.items() if k!='consumption'}!=grant
                or {k:v for k,v in now.get('consumption',{}).items() if k!='terminal_recovery_repairs'}!={k:v for k,v in record.items() if k!='terminal_recovery_repairs'}
                or len(rows)!=len(prev_rows)+1 or rows[:-1]!=prev_rows or prev_rows!=seen_records
                or {k:v for k,v in cs.items() if k!='bounded_repair_grant_blob'}!={k:v for k,v in ps.items() if k!='bounded_repair_grant_blob'}
                or cs.get('bounded_repair_grant_blob')!=blob(c,path) or rows[-1].get('expected_dispatch_head')!=p
                or blob(c,previous_path)!=prior['consumed_grant_blob']):raise PlanError('terminal recovery additive control ledger mismatch')
        checkpoint=source_record(rows[-1],checkpoint);seen_records=rows
    if repairs!=seen_records:raise PlanError('terminal recovery omitted durable repair records')
    # Verify old first-repair rules with only the fully-proved source successor.
    successor=_VerifiedRepairSuccessor(source_before,source_after,recovery_entries)
    # The prior bootstrap checks live durability too. A single-branch CI clone
    # has no dispatch ref, and fetching a bare branch name need not create it.
    if subprocess.run(['git','rev-parse','--verify','origin/gpt-dispatch'],cwd=root,capture_output=True).returncode:
        subprocess.run(['git','fetch','--no-tags','--depth=2','origin',
            'refs/heads/gpt-dispatch:refs/remotes/origin/gpt-dispatch'],cwd=root,check=True,capture_output=True)
    prior_paths=_bounded_repair_scope(root,plan,old_proof,_verified_successor=successor)
    for p,expected_blob in source_after.items():
        target=root/path_guard(p)
        if successor.missing(root,p):continue
        if (not target.is_file() or any(q.is_symlink() for q in (target,*target.parents) if q==root or q.is_relative_to(root))
                or _git(root,'hash-object','--path='+p,p)!=expected_blob
                or _git(root,'rev-parse',':'+p)!=expected_blob):raise PlanError('terminal recovery physical/index source drift')
        raw=subprocess.check_output(['git','cat-file','blob',expected_blob],cwd=root)
        if target.read_bytes().replace(b'\r\n',b'\n')!=raw.replace(b'\r\n',b'\n'):
            raise PlanError('terminal recovery transformed physical source drift')
    list(chain(_git(root,'rev-parse','origin/gpt-dispatch'),latest))
    return prior_paths|set(source_after)


TERMINAL_OVERLAY_PLANNER_PATHS = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
TERMINAL_OVERLAY_FALLBACK_PATHS = {'tools/jev_checkpoints.py', 'tests/test_jev_checkpoints.py'}
TERMINAL_OVERLAY_FAILURES = {'CREDENTIALS_UNAVAILABLE', 'SERVICE_UNAVAILABLE',
    'HTTP_401', 'HTTP_403', 'HTTP_429', 'HTTP_500', 'HTTP_502', 'HTTP_503', 'HTTP_504'}
TERMINAL_OVERLAY_PROOF = 'bounded_repair_terminal_review_overlay'
TERMINAL_CLOSURE_PROOF = 'bounded_repair_terminal_closure_compatibility'
TERMINAL_CLOSURE_PATHS = TERMINAL_OVERLAY_PLANNER_PATHS | TERMINAL_OVERLAY_FALLBACK_PATHS | {
    'tools/validate_terminal_current_status.ps1','tests/test_terminal_workflow_reliability.py'}
HISTORICAL_CONTROL_PROOF = 'bounded_repair_ci_historical_control_binding'
ADMINISTRATIVE_CLOSURE_PROOF = 'bounded_repair_administrative_closure'
ADMINISTRATIVE_CLOSURE_PUBLICATION = '2cd5933abf5aa5c9e0494728161f10cbf9d21d49'


def verify_administrative_closure_authority(root, plan, proof, *, require_consumed=True):
    """Verify the actual direct-user, single-lock limited disposition successor.

    COMPLETE describes this procedure. It never certifies the three missing
    historical publication proofs, or converts the old failed CI to success.
    """
    root=Path(root); b=plan['binding']; prefix=ADMINISTRATIVE_CLOSURE_PROOF
    fields={'_grant','_grant_publication_commit','_original_authorization_blob','_authorization_id','_consumption_commit','_grant_blob','_technical_repair_checkpoint','_technical_retry_checkpoint'}
    if {k for k in proof if k.startswith(prefix+'_')}-{prefix+k for k in fields}:
        raise PlanError('administrative bridge extra caller authority')
    def at(c,p): return json.loads(_exact_object(root,c,p))
    def blob(c,p): _exact_object(root,c,p); return _git(root,'rev-parse',c+':'+p)
    def parents(c):
        if not isinstance(c,str) or not re.fullmatch('[a-f0-9]{40}',c):raise PlanError('administrative bridge exact commit missing')
        if subprocess.run(['git','cat-file','-e',c+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=1','origin',c],cwd=root,check=True,capture_output=True)
        return re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',c),re.M)
    sp='CENTRAL/CODEX_JOB_STATE.md'
    def state(c):return skill_router._parse_metadata(_exact_object(root,c,sp))
    def identity(s,terminal=False):
        expected={'status':'COMPLETE' if terminal else 'RUNNING','task_id':b['task_id'],
            'dispatch_base_commit':b['base_commit'],'executor_thread_id':b['executor_thread_id'],
            'execution_checkout':b['execution_checkout'],'target_repo':b['target_repo']}
        if not terminal:expected.update(running_input_blob=b['input_blob'],running_main_base=b['base_commit'])
        if any(s.get(k)!=v for k,v in expected.items()):raise PlanError('administrative bridge original owner changed')
    try:
        t='JOB4_5-V62-HELD-ROBUSTNESS-COMPLETION-20261008'; ns='DATA/Download/'+t+'/'
        path=ns+'administrative-closure-bridge-authorization-20261011.json'
        pub=proof.get(prefix+'_grant_publication_commit')
        if pub!=ADMINISTRATIVE_CLOSURE_PUBLICATION:raise PlanError('administrative bridge foreign publication')
        g=at(pub,path); original=blob(pub,path); prev=g['expected_dispatch_head']; parents(prev)
        scope=g['scope']; pin=g['execution_plan']; evidence=at(pub,g['user_evidence_path'])
        prior=g['predecessor']; prior_g=at(prior['publication'],prior['path']); decision=g['prior_user_decision']
        expected_projection={'RESULTS/'+t+'.json','RESULTS/'+t+'.md','CENTRAL/CURRENT_STATUS.md',
            'CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json'}
        if (g.get('schema_version')!=1 or type(g['schema_version']) is not int
                or g.get('kind')!='DIRECT_USER_SAME_LOCK_ADMINISTRATIVE_CLOSURE_BRIDGE'
                or g.get('authorization_id')!='JOB45_V62_ADMINISTRATIVE_CLOSURE_BRIDGE_20261011'
                or g.get('publication_authority')!='DIRECT_USER_CURRENT_THREAD_PUBLICATION'
                or g.get('consumption')!={'count':0} or type(g['consumption']['count']) is not int
                or g.get('max_consumptions')!=1 or type(g['max_consumptions']) is not int
                or g.get('binding')!=b or b['task_id']!=t or g['original_lock_commit']!=proof.get('dispatch_lock_commit')
                or g['original_lock_commit']!='d1cdd02c3bf97f7a4624a0a461c9232104aca7f7'
                or g['observed_main_head']!='1d5371f666706cbf2d6c293909c18abc77d65abe'
                or parents(pub)!=[prev] or set(_git(root,'diff','--name-only',prev,pub).splitlines())!={path,g['user_evidence_path']}
                or set(scope['source_paths'])!=TERMINAL_OVERLAY_PLANNER_PATHS or len(scope['source_paths'])!=2
                or scope['conditional_regression_paths']!=['tests/test_terminal_workflow_reliability.py']
                or set(scope['projection_paths'])!=expected_projection or len(scope['projection_paths'])!=5
                or set(scope['source_before_git_blobs'])!=TERMINAL_OVERLAY_PLANNER_PATHS
                or g['historical_bindings']!=prior_g['verified_historical_dependency_scope']['bindings']
                or prior['blob']!='c80c7f2d8088218fd997a135e06c47b957093f24'
                or blob(prior['publication'],prior['path'])!=prior['blob'] or blob(pub,prior['path'])!=prior['blob']
                or blob(decision['publication'],decision['path'])!=decision['blob'] or decision['blob']!='38e9c7b6deaf3abe0dc9cfa902a8f5878f58bede'
                or evidence!=g['user_evidence'] or evidence['thread_id']!=b['executor_thread_id']
                or evidence['turn_id']!='01a12780-e17d-7283-a28b-fdd7d24b7090'
                or evidence['message_id']!='01a12780-e1be-78b0-9e1f-496f5a345f9e'
                or evidence['message_utf8_sha256']!='1ba692fe9c573072b44c3bea76248fdb87881a93915e5147e427228c9cea2200'
                or hashlib.sha256(evidence['message_text'].encode('utf8')).hexdigest()!=evidence['message_utf8_sha256']
                or evidence['kind']!='DIRECT_USER_CURRENT_THREAD_PUBLICATION'
                or any(v is not True for v in g['preservation'].values())
                or g['limited_unverified_binding_count']!=3 or g['limited_unverified_occurrence_count']!=4
                or g['disposition']['historical_provenance_status']!='UNVERIFIED'
                or g['disposition']['historical_reproducibility_certified'] is not False
                or g['disposition']['science_accepted_count']!=42
                or g['disposition']['prior_failed_ci']!={'sha':g['observed_main_head'],'run_id':38062957850,'conclusion':'failure'}
                or any(proof.get(prefix+k)!=v for k,v in [('_grant',path),('_original_authorization_blob',original),('_authorization_id',g['authorization_id'])])):
            raise PlanError('administrative bridge exact user/publication/scope mismatch')
        identity(state(prev));identity(state(pub));identity(state(g['original_lock_commit']))
        if (blob(pub,'CENTRAL/CODEX_INPUT.md')!=b['input_blob'] or pin['path']!='TEMPORARY/'+t+'/execution-plan.json'
                or pin['blob']!='ded4069d19334949f873cfd6d1dd9028aacf9f9c' or blob(pub,pin['path'])!=pin['blob']
                or at(pub,pin['path'])!=plan or pin['sha256']!=plan['plan_sha256'] or pin['version']!=plan['version']
                or len(plan['ledger']['units'])!=4 or any(u['state']!='DONE' for u in plan['ledger']['units'].values())):
            raise PlanError('administrative bridge frozen science/plan identity changed')
        import base64
        def retry(s):return hashlib.sha256(base64.b64decode(s['retry_accounting_b64'],validate=True)).hexdigest()
        if retry(state(pub))!=g['retry_accounting_sha256']:raise PlanError('administrative bridge retry identity changed')
        for p,v in scope['source_before_git_blobs'].items():
            if blob(g['observed_main_head'],p)!=v:raise PlanError('administrative bridge source parent changed')
        advertised=_git(root,'ls-remote','origin','refs/heads/gpt-dispatch').splitlines()
        if len(advertised)!=1 or not re.fullmatch('[a-f0-9]{40}\trefs/heads/gpt-dispatch',advertised[0]):
            raise PlanError('administrative bridge advertised control head missing or malformed')
        head=advertised[0].split()[0]; parents(head); live=state(head)
        _retry_lineage_ancestor(root,head,pub,g['original_lock_commit'])
        aliases={prefix+'_grant':path,prefix+'_grant_publication_commit':pub,prefix+'_authorization_id':g['authorization_id'],
            prefix+'_grant_blob':original,prefix+'_grant_consumed':'false'}
        def unconsumed_lineage(tip):
            seen=set()
            while True:
                if tip in seen:raise PlanError('administrative bridge cyclic consumption lineage')
                seen.add(tip);s=state(tip)
                if blob(tip,path)!=original or any(s.get(k)!=v for k,v in aliases.items() if k in s):
                    raise PlanError('administrative bridge previously consumed/restored authority')
                if tip==pub:break
                ps=parents(tip)
                if len(ps)!=1 or tip==g['original_lock_commit']:raise PlanError('administrative bridge unconsumed lineage detached')
                tip=ps[0]
        result=dict(grant=g,replacements={},source_before=scope['source_before_git_blobs'],repair_paths=set(scope['source_paths']),observed_main=g['observed_main_head'])
        if not require_consumed:
            identity(live)
            unconsumed_lineage(head)
            if (live.get('executor_status')!='ACTIVE' or blob(head,path)!=original or retry(live)!=g['retry_accounting_sha256']
                    or blob(head,pin['path'])!=pin['blob'] or at(head,pin['path'])!=plan
                    or _git(root,'rev-parse','origin/main')!=g['observed_main_head']):
                raise PlanError('administrative bridge inactive or consumed authority')
            return result
        commit=proof.get(prefix+'_consumption_commit'); receipt=at(commit,path); row=receipt['consumption']
        parent=row['expected_dispatch_head']; parents(parent); old=state(parent); new=state(commit); checkpoint=row['main_checkpoint']
        unconsumed_lineage(parent)
        parents(g['observed_main_head']); parents(checkpoint)
        changed=set(_git(root,'diff','--name-only',g['observed_main_head'],checkpoint).splitlines())
        if ({k:v for k,v in receipt.items() if k!='consumption'}!={k:v for k,v in g.items() if k!='consumption'}
                or type(row['count']) is not int or row['count']!=1 or row['original_authorization_blob']!=original
                or parents(commit)!=[parent] or blob(parent,path)!=original
                or parents(checkpoint)!=[g['observed_main_head']] or changed!=TERMINAL_OVERLAY_PLANNER_PATHS
                or set(_git(root,'diff','--name-only',parent,commit).splitlines())!={path,sp}
                or row['source_before_git_blobs']!=scope['source_before_git_blobs'] or set(row['source_after_git_blobs'])!=changed
                or row['execution_plan_blob']!=pin['blob'] or row['focused_validation']['status']!='PASS'
                or row['focused_validation']['exit_code']!=0 or blob(commit,pin['path'])!=pin['blob']
                or proof.get(prefix+'_grant_blob')!=blob(commit,path)):
            raise PlanError('administrative bridge exact consumption/checkpoint mismatch')
        identity(old);identity(new)
        for s in (old,new):
            if s.get('executor_status')!='ACTIVE' or retry(s)!=g['retry_accounting_sha256']:raise PlanError('administrative bridge consumption retry/owner changed')
        control={prefix+'_grant',prefix+'_grant_publication_commit',prefix+'_authorization_id',prefix+'_grant_blob',prefix+'_grant_consumed'}
        if ({k:v for k,v in old.items() if k not in control}!={k:v for k,v in new.items() if k not in control}
                or new.get(prefix+'_grant_consumed')!='true' or new.get(prefix+'_grant_blob')!=blob(commit,path)
                or any(new.get(prefix+k)!=proof.get(prefix+k) for k in ('_grant','_grant_publication_commit','_authorization_id'))):
            raise PlanError('administrative bridge changed predecessor control state')
        for p in _git(root,'ls-tree','-r','--name-only',pub,ns).splitlines():
            if p!=path and blob(commit,p)!=blob(pub,p):raise PlanError('administrative bridge rewrote predecessor or user evidence')
        _retry_lineage_ancestor(root,head,commit,g['original_lock_commit'])
        tip=head; visited=set()
        consumed_aliases={**aliases,prefix+'_grant_blob':proof[prefix+'_grant_blob'],prefix+'_grant_consumed':'true'}
        while True:
            if tip in visited:raise PlanError('administrative bridge cyclic terminal lineage')
            visited.add(tip);s=state(tip)
            present_at_tip=subprocess.run(['git','cat-file','-e',tip+':'+path],cwd=root,capture_output=True).returncode==0
            identity(s,terminal=s.get('status')=='COMPLETE')
            if retry(s)!=g['retry_accounting_sha256']:raise PlanError('administrative bridge retry reset in terminal lineage')
            if present_at_tip:
                if blob(tip,path)!=proof[prefix+'_grant_blob'] or any(s.get(k)!=v for k,v in consumed_aliases.items()):
                    raise PlanError('administrative bridge consumed authority restored/changed in lineage')
            elif s.get('status')!='COMPLETE' or not s.get('execution_plan_terminal_reference'):
                raise PlanError('administrative bridge premature retirement in lineage')
            if s.get('status')=='RUNNING' and blob(tip,pin['path'])!=pin['blob']:
                raise PlanError('administrative bridge plan changed in terminal lineage')
            if tip==commit:break
            ps=parents(tip)
            if len(ps)!=1:raise PlanError('administrative bridge detached terminal lineage')
            tip=ps[0]
        current_pins=dict(row['source_after_git_blobs'])
        technical=proof.get(prefix+'_technical_repair_checkpoint')
        if prefix+'_technical_repair_checkpoint' in proof and (not isinstance(technical,str) or not re.fullmatch('[a-f0-9]{40}',technical)):
            raise PlanError('administrative bridge technical successor exact checkpoint missing')
        if technical:
            # One ordinary same-lock source repair after the actual shallow-CI
            # failure. Original authority/consumption/checkpoint are immutable;
            # only a separately proved exact successor can own current bytes.
            failed='ae8b2e8dad94387c609bb8b875f6026e0558054a'
            parents(failed)
            if (parents(failed)!=[checkpoint] or parents(technical)!=[failed]
                    or set(_git(root,'diff','--name-only',failed,technical).splitlines())!=TERMINAL_OVERLAY_PLANNER_PATHS
                    or any(blob(failed,p)!=v or blob(checkpoint,p)!=v for p,v in current_pins.items())):
                raise PlanError('administrative bridge technical successor parent/scope/before pins changed')
            current_pins={p:blob(technical,p) for p in current_pins}
            result['technical_checkpoint']=technical
        technical_retry=proof.get(prefix+'_technical_retry_checkpoint')
        if prefix+'_technical_retry_checkpoint' in proof:
            if not technical or not isinstance(technical_retry,str) or not re.fullmatch('[a-f0-9]{40}',technical_retry):
                raise PlanError('administrative bridge technical retry exact predecessor/checkpoint missing')
            failed_retry='07b5fbceb4b3ba31be89a31bdb81df72977454f3'
            if (parents(failed_retry)!=[technical] or parents(technical_retry)!=[failed_retry]
                    or set(_git(root,'diff','--name-only',failed_retry,technical_retry).splitlines())!=TERMINAL_OVERLAY_PLANNER_PATHS
                    or any(blob(failed_retry,p)!=v for p,v in current_pins.items())):
                raise PlanError('administrative bridge technical retry parent/scope/before pins changed')
            current_pins={p:blob(technical_retry,p) for p in current_pins}
            result['technical_retry_checkpoint']=technical_retry
        if technical:
            current_checkpoint=technical_retry or technical
            literal=_git(root,'rev-parse','HEAD')
            cursor=literal;seen=set()
            while cursor!=current_checkpoint:
                if cursor in seen or cursor==failed:
                    raise PlanError('administrative bridge technical successor is outside current main lineage')
                seen.add(cursor);ps=parents(cursor)
                if len(ps)!=1:raise PlanError('administrative bridge technical successor main lineage detached or merged')
                cursor=ps[0]
            for p,v in current_pins.items():
                indexed=_git(root,'ls-files','--stage','--',p).split()
                if blob(literal,p)!=v or len(indexed)!=4 or indexed[1:3]!=[v,'0']:
                    raise PlanError('administrative bridge technical successor HEAD/index pins changed')
        for p,v in row['source_after_git_blobs'].items():
            if blob(checkpoint,p)!=v:raise PlanError('administrative bridge original consumed source proof changed: '+p)
        for p,v in current_pins.items():
            if _git(root,'hash-object','--path='+p,p)!=v:raise PlanError('administrative bridge physical source drift: '+p)
            result['replacements'][p]=v
        present=subprocess.run(['git','cat-file','-e',head+':'+path],cwd=root,capture_output=True).returncode==0
        if present and (blob(head,path)!=proof[prefix+'_grant_blob']
                or any(live.get(k)!=v for k,v in {**aliases,prefix+'_grant_blob':proof[prefix+'_grant_blob'],prefix+'_grant_consumed':'true'}.items())):
            raise PlanError('administrative bridge consumed receipt/control changed')
        if live.get('status')=='RUNNING':
            identity(live)
            if not present or retry(live)!=g['retry_accounting_sha256'] or blob(head,pin['path'])!=pin['blob']:
                raise PlanError('administrative bridge live lock/plan/retry changed')
        else:
            identity(live,terminal=True)
            ref=live.get('execution_plan_terminal_reference',''); match=re.fullmatch('([a-f0-9]{40}):RESULTS/'+re.escape(t)+r'\.json#execution_plan',ref)
            if not present:
                if not match:raise PlanError('administrative bridge retired canonical reference missing')
                final=at(match[1],'RESULTS/'+t+'.json')
                if (final.get('execution_plan')!=plan or final.get('status')!='COMPLETE'
                        or final.get('administrative_closure',{}).get('historical_provenance_status')!='UNVERIFIED'
                        or final.get('terminal_review_overlay_proof',{}).get(prefix+'_consumption_commit')!=commit):
                    raise PlanError('administrative bridge retired procedure proof changed')
        # Later unchanged package readers require the genuine remote-tracking
        # cache. Create only a missing ref, after every authority/source guard;
        # never replace a conflicting cache or use it as remote authority.
        cache='refs/remotes/origin/gpt-dispatch'
        symbolic=subprocess.run(['git','symbolic-ref','--quiet',cache],cwd=root,capture_output=True)
        if symbolic.returncode!=1:raise PlanError('administrative bridge symbolic or unreadable control cache')
        cached=subprocess.run(['git','show-ref','--verify','--quiet',cache],cwd=root,capture_output=True)
        if cached.returncode not in (0,1):raise PlanError('administrative bridge cached control read failed')
        if cached.returncode==0 and _git(root,'rev-parse','--verify',cache)!=head:
            raise PlanError('administrative bridge cached control head conflicts')
        def unchanged_remote():
            if _git(root,'ls-remote','origin','refs/heads/gpt-dispatch').splitlines()!=[head+'\trefs/heads/gpt-dispatch']:
                raise PlanError('administrative bridge control head moved or malformed')
        unchanged_remote()
        if cached.returncode==1:
            fetched=subprocess.run(['git','fetch','--no-tags','--depth=1','origin',head],cwd=root,capture_output=True)
            if fetched.returncode:raise PlanError('administrative bridge exact control cache fetch failed')
            unchanged_remote()
            created=subprocess.run(['git','update-ref','--no-deref',cache,head,'0'*40],cwd=root,capture_output=True)
            if created.returncode:raise PlanError('administrative bridge missing control cache creation raced or failed')
            if _git(root,'rev-parse','--verify',cache)!=head:raise PlanError('administrative bridge created control cache changed')
            unchanged_remote()
        result.update(checkpoint=checkpoint)
        return result
    except PlanError:
        raise
    except (KeyError,TypeError,ValueError,subprocess.CalledProcessError) as error:
        raise PlanError('administrative bridge missing or malformed exact proof') from error


class _AdministrativeHistoricalBindings:
    """Exact declaration-level disposition; never a whole-path hash waiver."""
    def __init__(self,root,rows,entries):
        self.root=Path(root);self.rows={};self.owners={};self.unverified=set();self.verified=set()
        if len(rows)!=7:raise PlanError('administrative historical scope count changed')
        for index,row in enumerate(rows):
            owner=row['declared_by'][0]
            if len(row['declared_by'])!=1 or entries.get(owner,(None,None))[1]!=row['declaring_owner_blob']:
                raise PlanError('administrative historical declaring owner blob changed')
            raw=subprocess.check_output(['git','cat-file','blob',row['declaring_owner_blob']],cwd=root)
            self.owners[owner]=json.loads(raw)
            for pointer in row['exact_sha256_json_pointers']:
                parts=tuple(p.replace('~1','/').replace('~0','~') for p in pointer.split('/')[1:])
                key=(owner,parts[:-1])
                if parts[-1]!='sha256' or key in self.rows:raise PlanError('administrative historical duplicate/unsafe pointer')
                declaration=self.declaration(owner,parts[:-1])
                if declaration.get('sha256')!=row['expected_sha256']:raise PlanError('administrative historical original declaration changed')
                self.rows[key]=(index,row,declaration)
            if index<3:
                if row['historical_proof']['status']!='UNPROVEN_STOP' or row['content_owner']!=row['path'] or entries.get(row['path'],(None,None))[1]!=row['git_blob']:
                    raise PlanError('administrative historical unverified target changed')
                raw=subprocess.check_output(['git','cat-file','blob',row['git_blob']],cwd=root)
                content=raw.replace(b'\r\n',b'\n') if row['hash_mode']=='UTF8_LF' else raw
                if hashlib.sha256(content).hexdigest()!=row['actual_git_sha256']:
                    raise PlanError('administrative historical current target hash changed')
        if len(self.rows)!=8:raise PlanError('administrative historical occurrence count changed')
    def declaration(self,owner,pointer):
        value=self.owners[owner]
        for p in pointer:value=value[int(p)] if isinstance(value,list) else value[p]
        return copy.deepcopy(value)
    def match(self,owner,pointer,value):
        key=(owner,tuple(str(p) for p in pointer)); item=self.rows.get(key)
        if item is None:return None
        index,row,original=item
        if value!=original or key in self.unverified or key in self.verified:
            raise PlanError('administrative historical altered or duplicate exact occurrence')
        if index<3:
            self.unverified.add(key)
            return dict(status='UNVERIFIED',path=row['path'],expected_sha256=row['expected_sha256'],hash_mode=row['hash_mode'])
        proof=row['historical_proof']; commit=proof['git_commit']; blob=proof['git_blob']
        _exact_object(self.root,commit,row['path'])
        if _git(self.root,'cat-file','-t',commit)!='commit' or _git(self.root,'rev-parse',commit+':'+row['path'])!=blob:
            raise PlanError('administrative historical authentic Git publication mismatch')
        raw=subprocess.check_output(['git','cat-file','blob',blob],cwd=self.root)
        content=raw.replace(b'\r\n',b'\n') if row['hash_mode']=='UTF8_LF' else raw
        if proof['sha256']!=row['expected_sha256'] or proof['hash_mode']!=row['hash_mode'] or hashlib.sha256(content).hexdigest()!=row['expected_sha256']:
            raise PlanError('administrative historical authentic source hash mismatch')
        self.verified.add(key)
        return dict(status='VERIFIED_GIT_OBJECT',path=row['path'],sha256=row['expected_sha256'],hash_mode=row['hash_mode'],git_commit=commit,git_blob=blob)
    def finish(self,*,require_verified_historical=True):
        if len(self.unverified)!=4 or require_verified_historical and len(self.verified)!=4:
            raise PlanError('administrative historical exact dependency closure incomplete')


def verify_ci_historical_control_binding_authority(root, plan, proof, *, require_consumed=True):
    """Prove the exact one-use historical-reader source successor, not a replan."""
    root=Path(root); b=plan['binding']; prefix=HISTORICAL_CONTROL_PROOF
    fields={'_grant','_grant_publication_commit','_original_authorization_blob','_authorization_id','_consumption_commit','_grant_blob'}
    if {k for k in proof if k.startswith(prefix+'_')}-{prefix+k for k in fields}:
        raise PlanError('historical control successor extra caller authority')
    sp='CENTRAL/CODEX_JOB_STATE.md'; control='ci_historical_control_binding'
    def obj(c,p): return json.loads(_exact_object(root,c,p))
    def blob(c,p): _exact_object(root,c,p); return _git(root,'rev-parse',c+':'+p)
    def parents(c):
        if not isinstance(c,str) or not re.fullmatch('[a-f0-9]{40}',c):raise PlanError('historical control exact commit missing')
        if subprocess.run(['git','cat-file','-e',c+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=1','origin',c],cwd=root,check=True,capture_output=True)
        return re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',c),re.M)
    def state(c):return skill_router._parse_metadata(_exact_object(root,c,sp))
    def identity(s):
        expected={'status':'RUNNING','task_id':b['task_id'],'running_input_blob':b['input_blob'],
            'running_main_base':b['base_commit'],'dispatch_base_commit':b['base_commit'],
            'executor_thread_id':b['executor_thread_id'],'execution_checkout':b['execution_checkout'],'target_repo':b['target_repo']}
        if any(s.get(k)!=v for k,v in expected.items()):raise PlanError('historical control same-lock identity mismatch')
    try:
        path='DATA/Download/'+b['task_id']+'/ci-historical-control-binding-compatibility-authorization.json'
        pub=proof.get(prefix+'_grant_publication_commit'); g=obj(pub,path); original=blob(pub,path)
        permit=g.get('one_time_bounded_repair',{}); pin=g.get('preserve_execution_plan',{}); previous=g.get('expected_dispatch_head')
        state(previous)  # Recover both exact publication diff endpoints in shallow CI.
        expected_scope=dict(owner='RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/job4-closure.json',
            owner_blob='53bb46e1445d4dbad07afe9273c239fd9f8a7ab6',
            json_pointer='records[1].independent_reviews.A_CLOSURE_CONTROL_PAIR.git_source_bindings',
            exact_legacy_binding_count=4,legacy_key='commit',current_expected_key='git_commit',
            required_fields_preserved=['path','git_blob','sha256','hash_mode'],
            all_original_git_commit_values=['78057f3e8ae7a71cd3ce53d6df741503dcac9b69']*2+['8a5743d8bf2873f7b9d18b64aa5084300be26a29']*2,
            no_historical_byte_mutation=True)
        if (g.get('kind')!='USER_EXPLICIT_SAME_LOCK_TERMINAL_CI_HISTORICAL_BINDING_SUCCESSOR'
                or type(g.get('schema_version')) is not int or g['schema_version']!=1
                or g.get('authorization_id')!='JOB45_V62_HISTORICAL_CONTROL_BINDING_CI_20261010'
                or g.get('consumption')!={'count':0} or type(g['consumption']['count']) is not int
                or g.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
                or not g['user_authority'].get('original_user_message') or not g['user_authority'].get('approved_context')
                or g.get('original_task_status')!='RUNNING' or g.get('original_executor_status')!='PENDING'
                or g.get('preserve_research_intent') is not True
                or any(g.get(k) is not True for k in ('no_new_top_level_task','no_second_preflight','no_retry_budget_reset'))
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int or permit['max_consumptions']!=1
                or len(permit.get('source_change_paths',[]))!=2 or set(permit['source_change_paths'])!=TERMINAL_OVERLAY_PLANNER_PATHS
                or permit.get('conditional_related_regression_test_paths')!=['tests/test_terminal_workflow_reliability.py']
                or permit.get('conditional_final_package_only_paths')!=['RESULTS/'+b['task_id']+'.json','RESULTS/'+b['task_id']+'.md']
                or permit.get('allowed_terminal_pointer_projection_only')!=['CENTRAL/CURRENT_STATUS.md','CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json']
                or g.get('verified_historical_scope')!=expected_scope
                or any(proof.get(prefix+k)!=v for k,v in [('_grant',path),('_original_authorization_blob',original),('_authorization_id',g['authorization_id'])])
                or parents(pub)!=[previous] or set(_git(root,'diff','--name-only',previous,pub).splitlines())!={path}):
            raise PlanError('historical control exact one-use publication/scope mismatch')
        for k,v in [('task_id','task_id'),('current_input_blob','input_blob'),('running_main_base','base_commit'),
                ('executor_thread_id','executor_thread_id'),('execution_checkout','execution_checkout'),('target_repo','target_repo'),('preserve_job','mainline_job')]:
            if g.get(k)!=b[v]:raise PlanError('historical control foreign identity: '+k)
        if g.get('original_lock_commit')!=proof.get('dispatch_lock_commit'):raise PlanError('historical control original lock mismatch')
        identity(state(previous)); identity(state(pub)); identity(state(g['original_lock_commit']))
        predecessor=g.get('predecessor',{}); prior_path='DATA/Download/'+b['task_id']+'/terminal-closure-compatibility-authorization.json'
        prior=obj(pub,prior_path)
        if (state(previous).get('executor_status')!='PENDING' or blob(pub,'CENTRAL/CODEX_INPUT.md')!=b['input_blob']
                or blob(g['original_lock_commit'],'CENTRAL/CODEX_INPUT.md')!=b['input_blob']
                or set(pin)!={'path','blob','version','sha256'} or pin['path']!='TEMPORARY/'+b['task_id']+'/execution-plan.json'
                or pin['version']!=plan.get('version') or pin['sha256']!=plan.get('plan_sha256')
                or blob(pub,pin['path'])!=pin['blob'] or obj(pub,pin['path'])!=plan
                or len(plan.get('ledger',{}).get('units',{}))!=4 or any(u.get('state')!='DONE' for u in plan['ledger']['units'].values())
                or len(plan['ledger'].get('checks',{}))!=7 or any(c.get('state')!='PASS' for c in plan['ledger']['checks'].values())
                or predecessor.get('grant_path')!=prior_path or predecessor.get('authorization_id')!=prior.get('authorization_id')
                or predecessor.get('consumed_once') is not True or predecessor.get('do_not_reopen') is not True
                or predecessor.get('final_main_commit')!=g.get('observed_main_head')
                or prior.get('consumption',{}).get('count')!=1
                or predecessor.get('original_authorization_blob')!=prior['consumption'].get('original_authorization_blob')):
            raise PlanError('historical control frozen plan/predecessor changed')
        advertised=_git(root,'ls-remote','origin','refs/heads/gpt-dispatch').splitlines()
        if len(advertised)!=1 or not re.fullmatch('[a-f0-9]{40}\\trefs/heads/gpt-dispatch',advertised[0]):
            raise PlanError('historical control durable head unavailable')
        head=advertised[0].split()[0]; live=state(head)
        _retry_lineage_ancestor(root,head,pub,g['original_lock_commit'])
        aliases={control+'_grant':path,control+'_grant_publication_commit':pub,control+'_authorization_id':g['authorization_id']}
        result=dict(grant=g,allowed_paths=TERMINAL_OVERLAY_PLANNER_PATHS,replacements={},source_before={})
        if not require_consumed:
            identity(live)
            if (live.get('executor_status')!='ACTIVE' or blob(head,path)!=original or live.get(control+'_grant_consumed')!='false'
                    or live.get(control+'_grant_blob')!=original or any(live.get(k)!=v for k,v in aliases.items())
                    or blob(head,pin['path'])!=pin['blob'] or _git(root,'rev-parse','origin/main')!=g['observed_main_head']):
                raise PlanError('historical control unconsumed authority stale')
            return result
        commit=proof.get(prefix+'_consumption_commit'); receipt=obj(commit,path); row=receipt.get('consumption',{})
        parent=row.get('expected_dispatch_head'); old=state(parent); new=state(commit); checkpoint=row.get('main_checkpoint')
        observed=g['observed_main_head']; parents(observed); parents(checkpoint)
        changed=set(_git(root,'diff','--name-only',observed,checkpoint).splitlines())
        if ({k:v for k,v in receipt.items() if k!='consumption'}!={k:v for k,v in g.items() if k!='consumption'}
                or type(row.get('count')) is not int or row['count']!=1 or row.get('original_authorization_blob')!=original
                or parents(commit)!=[parent] or blob(parent,path)!=original or parents(checkpoint)!=[observed]
                or changed!=TERMINAL_OVERLAY_PLANNER_PATHS or set(row.get('changed_main_paths',[]))!=changed
                or set(_git(root,'diff','--name-only',parent,commit).splitlines())!={path,sp}
                or any(s.get('executor_status')!='ACTIVE' for s in (old,new))
                or old.get(control+'_grant_consumed')!='false' or new.get(control+'_grant_consumed')!='true'
                or old.get(control+'_grant_blob')!=original or new.get(control+'_grant_blob')!=blob(commit,path)
                or any(s.get(k)!=v for s in (old,new) for k,v in aliases.items())
                or proof.get(prefix+'_grant_blob')!=blob(commit,path)
                or {k:v for k,v in old.items() if k not in {control+'_grant_blob',control+'_grant_consumed'}}!={k:v for k,v in new.items() if k not in {control+'_grant_blob',control+'_grant_consumed'}}
                or blob(parent,pin['path'])!=pin['blob'] or blob(commit,pin['path'])!=pin['blob']
                or blob(parent,prior_path)!=blob(commit,prior_path) or blob(pub,prior_path)!=blob(commit,prior_path)
                or row.get('execution_plan_blob')!=pin['blob'] or row.get('focused_validation',{}).get('status')!='PASS'
                or row.get('focused_validation',{}).get('exit_code')!=0):
            raise PlanError('historical control durable consumption/checkpoint mismatch')
        identity(old); identity(new); _retry_lineage_ancestor(root,head,commit,g['original_lock_commit'])
        if set(row.get('source_before_git_blobs',{}))!=changed or set(row.get('source_after_git_blobs',{}))!=changed:
            raise PlanError('historical control extra source pins')
        for p in changed:
            before=blob(observed,p); after=blob(checkpoint,p)
            if row['source_before_git_blobs'][p]!=before or row['source_after_git_blobs'][p]!=after or _git(root,'hash-object','--path='+p,p)!=after:
                raise PlanError('historical control exact successor source drift: '+p)
            result['source_before'][p]=before;result['replacements'][p]=after
        present=subprocess.run(['git','cat-file','-e',head+':'+path],cwd=root,capture_output=True).returncode==0
        if present and (blob(head,path)!=proof[prefix+'_grant_blob'] or any(live.get(k)!=v for k,v in aliases.items())
                or live.get(control+'_grant_blob')!=proof[prefix+'_grant_blob'] or live.get(control+'_grant_consumed')!='true'):
            raise PlanError('historical control durable receipt/control alias changed')
        if live.get('status')=='RUNNING':
            identity(live)
            if not present or blob(head,pin['path'])!=pin['blob']:raise PlanError('historical control live owner changed')
        elif live.get('status')!='COMPLETE' or any(live.get(k)!=b[v] for k,v in [('task_id','task_id'),('executor_thread_id','executor_thread_id'),('dispatch_base_commit','base_commit')]):
            raise PlanError('historical control terminal owner changed')
        if not present:
            ref=live.get('execution_plan_terminal_reference','');match=re.fullmatch('([a-f0-9]{40}):RESULTS/'+re.escape(b['task_id'])+r'\.json#execution_plan',ref)
            if not match:raise PlanError('historical control retired canonical reference missing')
            terminal=obj(match[1],'RESULTS/'+b['task_id']+'.json')
            if terminal.get('execution_plan')!=plan or terminal.get('status')!='COMPLETE' or terminal.get('original_lock_commit')!=g['original_lock_commit']:
                raise PlanError('historical control retired terminal changed')
        result.update(checkpoint=checkpoint)
        return result
    except (KeyError,TypeError,json.JSONDecodeError,subprocess.CalledProcessError) as error:
        raise PlanError('historical control exact proof missing or malformed') from error


def verify_terminal_closure_compatibility_authority(root, plan, proof, *, require_consumed=True):
    """Exact one-use successor for the two authorized V62 terminal seams only."""
    root=Path(root); b=plan['binding']; prefix=TERMINAL_CLOSURE_PROOF
    successor=(verify_administrative_closure_authority(root,plan,proof) if any(k.startswith(ADMINISTRATIVE_CLOSURE_PROOF+'_') for k in proof)
        else verify_ci_historical_control_binding_authority(root,plan,proof) if any(k.startswith(HISTORICAL_CONTROL_PROOF+'_') for k in proof) else None)
    fields={'_grant','_grant_publication_commit','_original_authorization_blob','_authorization_id','_consumption_commit','_grant_blob'}
    if {k for k in proof if k.startswith(prefix+'_')} - {prefix+k for k in fields}:
        raise PlanError('terminal compatibility extra caller authority')
    def obj(c,p): return json.loads(_exact_object(root,c,p))
    def blob(c,p): _exact_object(root,c,p); return _git(root,'rev-parse',c+':'+p)
    def parents(c):
        if not re.fullmatch('[a-f0-9]{40}',c or ''): raise PlanError('terminal compatibility exact commit missing')
        if subprocess.run(['git','cat-file','-e',c+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=1','origin',c],cwd=root,check=True,capture_output=True)
        return re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',c),re.M)
    def state(c): return skill_router._parse_metadata(_exact_object(root,c,'CENTRAL/CODEX_JOB_STATE.md'))
    def identity(s):
        expected={'status':'RUNNING','task_id':b['task_id'],'running_input_blob':b['input_blob'],
            'running_main_base':b['base_commit'],'dispatch_base_commit':b['base_commit'],
            'executor_thread_id':b['executor_thread_id'],'execution_checkout':b['execution_checkout'],'target_repo':b['target_repo']}
        if any(s.get(k)!=v for k,v in expected.items()): raise PlanError('terminal compatibility control identity mismatch')
    try:
        path='DATA/Download/'+b['task_id']+'/terminal-closure-compatibility-authorization.json'
        pub=proof.get(prefix+'_grant_publication_commit'); original=blob(pub,path); g=obj(pub,path)
        permit=g.get('one_time_bounded_repair',{}); pin=g.get('preserve_execution_plan',{}); parent=g.get('expected_dispatch_head')
        state(parent)  # Exact diff endpoints may be absent in a single-branch CI clone.
        if (g.get('kind')!='USER_EXPLICIT_SAME_LOCK_TERMINAL_ONLY_COMPATIBILITY_REPAIR'
                or type(g.get('schema_version')) is not int or g['schema_version']!=1
                or g.get('authorization_id')!='JOB45_V62_TERMINAL_CLOSURE_COMPATIBILITY_20261010'
                or g.get('consumption')!={'count':0} or type(g['consumption']['count']) is not int
                or g.get('user_authority',{}).get('source')!='DIRECT_USER_MESSAGE'
                or not g['user_authority'].get('original_user_message') or not g['user_authority'].get('approved_context')
                or g.get('preserve_status')!='RUNNING' or g.get('preserve_research_intent') is not True
                or any(g.get(k) is not True for k in ('no_new_top_level_task','no_second_preflight','no_retry_budget_reset'))
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int or permit['max_consumptions']!=1
                or len(permit.get('allowed_main_paths',[]))!=6 or set(permit['allowed_main_paths'])!=TERMINAL_CLOSURE_PATHS
                or set(permit.get('primary_change_paths',[]))!={'tools/validate_terminal_current_status.ps1','tools/jev_checkpoints.py'}
                or set(permit.get('conditional_paths_only_if_required_for_existing_grant_provenance',[]))!=TERMINAL_OVERLAY_PLANNER_PATHS
                or any(proof.get(prefix+k)!=v for k,v in [('_grant',path),('_original_authorization_blob',original),('_authorization_id',g['authorization_id'])])
                or parents(pub)!=[parent] or set(_git(root,'diff','--name-only',parent,pub).splitlines())!={path}):
            raise PlanError('terminal compatibility exact one-use publication/scope mismatch')
        for k,v in [('task_id','task_id'),('current_input_blob','input_blob'),('running_main_base','base_commit'),
                ('executor_thread_id','executor_thread_id'),('execution_checkout','execution_checkout'),('target_repo','target_repo'),('preserve_job','mainline_job')]:
            if g.get(k)!=b[v]: raise PlanError('terminal compatibility foreign identity: '+k)
        if g.get('original_lock_commit')!=proof.get('dispatch_lock_commit'):
            raise PlanError('terminal compatibility original lock mismatch')
        identity(state(parent)); identity(state(pub)); identity(state(g['original_lock_commit']))
        if (state(parent).get('executor_status')!='PENDING' or blob(pub,'CENTRAL/CODEX_INPUT.md')!=b['input_blob']
                or blob(g['original_lock_commit'],'CENTRAL/CODEX_INPUT.md')!=b['input_blob']
                or set(pin)!={'path','blob','version','sha256'} or pin['path']!='TEMPORARY/'+b['task_id']+'/execution-plan.json'
                or pin['version']!=plan.get('version') or pin['sha256']!=plan.get('plan_sha256')
                or blob(pub,pin['path'])!=pin['blob'] or obj(pub,pin['path'])!=plan
                or len(plan.get('ledger',{}).get('units',{}))!=4 or any(u.get('state')!='DONE' for u in plan['ledger']['units'].values())
                or len(plan['ledger'].get('checks',{}))!=7 or any(c.get('state')!='PASS' for c in plan['ledger']['checks'].values())):
            raise PlanError('terminal compatibility frozen accepted plan/lock changed')
        _retry_lineage_ancestor(root,pub,parent,g['original_lock_commit'])
        advertised=_git(root,'ls-remote','origin','refs/heads/gpt-dispatch').splitlines()
        if len(advertised)!=1 or not re.fullmatch('[a-f0-9]{40}\\trefs/heads/gpt-dispatch',advertised[0]):
            raise PlanError('terminal compatibility durable head unavailable')
        head=advertised[0].split()[0]; live=state(head); control='terminal_closure_compatibility'
        _retry_lineage_ancestor(root,head,pub,g['original_lock_commit'])
        result=dict(grant=g,allowed_paths=TERMINAL_CLOSURE_PATHS,repair_paths=set(),replacements={},observed_main=g['observed_main_head'])
        if not require_consumed:
            identity(live)
            if (live.get('executor_status')!='ACTIVE' or blob(head,path)!=original or live.get(control+'_grant_consumed')!='false'
                    or live.get(control+'_grant_blob')!=original or live.get(control+'_grant_publication_commit')!=pub
                    or live.get(control+'_authorization_id')!=g['authorization_id'] or live.get(control+'_grant')!=path
                    or blob(head,pin['path'])!=pin['blob'] or _git(root,'rev-parse','origin/main')!=g['observed_main_head']):
                raise PlanError('terminal compatibility unconsumed authority stale')
            return result
        commit=proof.get(prefix+'_consumption_commit'); receipt=obj(commit,path); row=receipt.get('consumption',{})
        previous=row.get('expected_dispatch_head'); old=state(previous); new=state(commit); checkpoint=row.get('main_checkpoint')
        parents(g['observed_main_head']); parents(checkpoint)
        changed=set(_git(root,'diff','--name-only',g['observed_main_head'],checkpoint).splitlines()); ci=row.get('exact_main_ci',{})
        required=TERMINAL_CLOSURE_PATHS-TERMINAL_OVERLAY_PLANNER_PATHS
        aliases={control+'_grant':path,control+'_grant_publication_commit':pub,control+'_authorization_id':g['authorization_id']}
        if ({k:v for k,v in receipt.items() if k!='consumption'}!={k:v for k,v in g.items() if k!='consumption'}
                or type(row.get('count')) is not int or row['count']!=1 or row.get('original_authorization_blob')!=original
                or parents(commit)!=[previous] or blob(previous,path)!=original or parents(checkpoint)!=[g['observed_main_head']]
                or not required<=changed<=TERMINAL_CLOSURE_PATHS or set(row.get('changed_main_paths',[]))!=changed
                or set(_git(root,'diff','--name-only',previous,commit).splitlines())!={path,'CENTRAL/CODEX_JOB_STATE.md'}
                or old.get('executor_status')!='ACTIVE' or new.get('executor_status')!='ACTIVE'
                or old.get(control+'_grant_consumed')!='false' or new.get(control+'_grant_consumed')!='true'
                or old.get(control+'_grant_blob')!=original or new.get(control+'_grant_blob')!=blob(commit,path)
                or any(s.get(k)!=v for s in (old,new) for k,v in aliases.items())
                or proof.get(prefix+'_grant_blob')!=blob(commit,path)
                or {k:v for k,v in old.items() if k not in {control+'_grant_blob',control+'_grant_consumed'}}!={k:v for k,v in new.items() if k not in {control+'_grant_blob',control+'_grant_consumed'}}
                or blob(previous,pin['path'])!=pin['blob'] or blob(commit,pin['path'])!=pin['blob']
                or row.get('execution_plan_blob')!=pin['blob'] or ci.get('status')!='PASS' or ci.get('sha')!=checkpoint or type(ci.get('run_id')) is not int):
            raise PlanError('terminal compatibility durable consumption/checkpoint mismatch')
        identity(old); identity(new); _retry_lineage_ancestor(root,head,commit,g['original_lock_commit'])
        for p in changed:
            before=blob(g['observed_main_head'],p); after=blob(checkpoint,p)
            expected=successor['replacements'].get(p,after) if successor else after
            if (row.get('source_before_git_blobs',{}).get(p)!=before or row.get('source_after_git_blobs',{}).get(p)!=after
                    or successor and p in successor['replacements'] and successor['source_before'][p]!=after
                    or _git(root,'hash-object','--path='+p,p)!=expected):
                raise PlanError('terminal compatibility exact successor source drift: '+p)
            result['replacements'][p]=expected
        if set(row.get('source_before_git_blobs',{}))!=changed or set(row.get('source_after_git_blobs',{}))!=changed:
            raise PlanError('terminal compatibility extra source pins')
        present=subprocess.run(['git','cat-file','-e',head+':'+path],cwd=root,capture_output=True).returncode==0
        if present and (blob(head,path)!=proof[prefix+'_grant_blob'] or any(live.get(k)!=v for k,v in aliases.items())
                or live.get(control+'_grant_blob')!=proof[prefix+'_grant_blob'] or live.get(control+'_grant_consumed')!='true'):
            raise PlanError('terminal compatibility durable receipt/control alias changed')
        if live.get('status')=='RUNNING':
            identity(live)
            if not present or blob(head,pin['path'])!=pin['blob'] or live.get(control+'_grant_consumed')!='true':
                raise PlanError('terminal compatibility live owner changed')
        elif live.get('status')!='COMPLETE' or any(live.get(k)!=b[v] for k,v in [('task_id','task_id'),('executor_thread_id','executor_thread_id'),('dispatch_base_commit','base_commit')]):
            raise PlanError('terminal compatibility terminal owner changed')
        if not present:
            ref=live.get('execution_plan_terminal_reference',''); match=re.fullmatch('([a-f0-9]{40}):RESULTS/'+re.escape(b['task_id'])+r'\.json#execution_plan',ref)
            if not match: raise PlanError('terminal compatibility retirement canonical reference missing')
            terminal=obj(match[1],'RESULTS/'+b['task_id']+'.json')
            if terminal.get('execution_plan')!=plan or terminal.get('status')!='COMPLETE' or terminal.get('original_lock_commit')!=g['original_lock_commit']:
                raise PlanError('terminal compatibility retired terminal changed')
        result.update(repair_paths=changed,checkpoint=checkpoint)
        return result
    except (KeyError,TypeError,json.JSONDecodeError,subprocess.CalledProcessError) as error:
        raise PlanError('terminal compatibility exact proof missing or malformed') from error


def verify_terminal_review_overlay_authority(root, plan, proof, *, require_consumed=True):
    """Verify this published terminal-only pair, including immutable consumption.

    The bounded_repair prefix transports canonical proof through the existing
    router. Its values are checked against the terminal_review_overlay control
    fields; neither a caller prefix nor an advisory grants authority.
    """
    root = Path(root); b = plan['binding']; prefix = TERMINAL_OVERLAY_PROOF
    compatibility = verify_terminal_closure_compatibility_authority(root,plan,proof) if any(k.startswith(TERMINAL_CLOSURE_PROOF+'_') for k in proof) else None
    state_path = 'CENTRAL/CODEX_JOB_STATE.md'
    allowed_proof={prefix+suffix+field for suffix in ('','_planner') for field in
        ('_grant','_grant_publication_commit','_original_authorization_blob','_authorization_id',
         '_consumption_commit','_grant_blob')} | {prefix+'_jev_failure_class'}
    if {k for k in proof if k.startswith(prefix+'_')} - allowed_proof:
        raise PlanError('terminal overlay unsupported caller scope/effect')
    def at(c,p): return json.loads(_exact_object(root,c,p))
    def blob(c,p):
        _exact_object(root,c,p); return _git(root,'rev-parse',c+':'+p)
    def state(c): return skill_router._parse_metadata(_exact_object(root,c,state_path))
    def parents(c):
        if not re.fullmatch('[0-9a-f]{40}',c or ''): raise PlanError('terminal overlay exact commit missing')
        if subprocess.run(['git','cat-file','-e',c+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=1','origin',c],cwd=root,check=True,capture_output=True)
        return re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',c),re.M)
    def identity(g):
        if (type(g.get('schema_version')) is not int or g['schema_version'] != 1
                or g.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR'
                or g.get('preserve_status') != 'RUNNING' or g.get('preserve_research_intent') is not True
                or g.get('user_authority',{}).get('source') != 'DIRECT_USER_MESSAGE'
                or not g['user_authority'].get('original_user_message')
                or not g['user_authority'].get('approved_context')
                or g.get('consumption') != {'count':0} or type(g['consumption']['count']) is not int
                or any(g.get(k) is not True for k in ('no_new_top_level_task','no_second_preflight','no_retry_budget_reset'))):
            raise PlanError('terminal overlay original one-use authority missing')
        for field,key in [('task_id','task_id'),('current_input_blob','input_blob'),
                ('running_main_base','base_commit'),('executor_thread_id','executor_thread_id'),
                ('execution_checkout','execution_checkout'),('target_repo','target_repo'),('preserve_job','mainline_job')]:
            if g.get(field) != b[key]: raise PlanError('terminal overlay foreign identity: '+field)
        if g.get('original_lock_commit') != proof.get('dispatch_lock_commit'):
            raise PlanError('terminal overlay original lock mismatch')
    def same_state(s):
        if (s.get('status') != 'RUNNING' or any(s.get(k) != b[v] for k,v in
                [('task_id','task_id'),('running_input_blob','input_blob'),('running_main_base','base_commit'),
                 ('executor_thread_id','executor_thread_id')])):
            raise PlanError('terminal overlay control identity mismatch')
    def published(suffix,name,authorization):
        p='DATA/Download/'+b['task_id']+'/'+name
        pub=proof.get(prefix+suffix+'_grant_publication_commit'); g=at(pub,p); auth=blob(pub,p)
        identity(g)
        same_state(state(g.get('expected_dispatch_head')))
        if (proof.get(prefix+suffix+'_grant') != p
                or proof.get(prefix+suffix+'_original_authorization_blob') != auth
                or proof.get(prefix+suffix+'_authorization_id') != authorization
                or g.get('authorization_id') != authorization
                or parents(pub) != [g.get('expected_dispatch_head')]
                or set(_git(root,'diff','--name-only',g['expected_dispatch_head'],pub).splitlines()) != {p}):
            raise PlanError('terminal overlay exact publication mismatch')
        same_state(state(pub))
        if blob(pub,'CENTRAL/CODEX_INPUT.md') != b['input_blob']:
            raise PlanError('terminal overlay original input changed')
        return g,auth,p,pub
    try:
        overlay,auth,path,pub=published('','terminal-review-overlay-authorization.json',
            'JOB45_V62_TERMINAL_REVIEW_OVERLAY_20261008')
        same_state(state(overlay['original_lock_commit']))
        if blob(overlay['original_lock_commit'],'CENTRAL/CODEX_INPUT.md') != b['input_blob']:
            raise PlanError('terminal overlay original lock input mismatch')
        integration,iauth,ipath,ipub=published('_planner','terminal-review-overlay-planner-integration-authorization.json',
            'JOB45_V62_TERMINAL_REVIEW_OVERLAY_PLANNER_INTEGRATION_20261008')
        pin=overlay.get('preserve_execution_plan',{}); frozen=at(pub,pin.get('path'))
        if (set(pin) != {'path','blob','version','sha256'} or pin.get('version') != plan.get('version')
                or pin.get('sha256') != plan.get('plan_sha256') or blob(pub,pin['path']) != pin.get('blob')
                or frozen != plan or at(ipub,pin['path']) != plan or blob(ipub,pin['path']) != pin['blob']
                or len(plan.get('ledger',{}).get('units',{})) != 4
                or any(r.get('state') != 'DONE' for r in plan['ledger']['units'].values())
                or len(plan['ledger'].get('checks',{})) != 7
                or any(r.get('state') != 'PASS' for r in plan['ledger']['checks'].values())):
            raise PlanError('terminal overlay frozen plan or accepted ledger changed')
        expected_prerequisite=dict(path=path,blob=auth,publication_commit=pub,
            authorization_id=overlay['authorization_id'],must_remain_unconsumed_before_integration=True)
        permit=integration.get('one_time_bounded_repair',{})
        if (integration.get('preserve_task_id') is not True
                or integration.get('prerequisite_overlay') != expected_prerequisite
                or blob(ipub,path) != auth or state(ipub).get('terminal_review_overlay_grant_consumed') != 'false'
                or integration.get('observed_main_head') != overlay.get('observed_main_head')
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions'] != 1
                or len(permit.get('allowed_main_paths',[])) != 2
                or set(permit['allowed_main_paths']) != TERMINAL_OVERLAY_PLANNER_PATHS):
            raise PlanError('terminal overlay Planner prerequisite/scope mismatch')
        scope=overlay.get('terminal_review_scope',{}); fallback=overlay.get('fallback_only_if_jev_unavailable',{})
        if (scope.get('preserve_all_existing_review_bindings') is not True
                or len(scope.get('add_exact_missing_bindings',[])) != 5
                or set(scope['add_exact_missing_bindings']) != RETRY_APPEND_PATHS | {'RESULTS/'+b['task_id']+'.md'}
                or scope.get('terminal_manifest') != 'RESULTS/'+b['task_id']+'.json'
                or any(scope.get(k) is not True for k in ('plan_all_units_done_required','review_only'))
                or scope.get('aggregate_done_required') != '42/42'
                or fallback.get('authorized') is not True
                or len(fallback.get('trigger',[])) != len(TERMINAL_OVERLAY_FAILURES)
                or set(fallback['trigger']) != TERMINAL_OVERLAY_FAILURES
                or len(fallback.get('allowed_main_paths',[])) != 2
                or set(fallback['allowed_main_paths']) != TERMINAL_OVERLAY_FALLBACK_PATHS
                or proof.get(prefix+'_jev_failure_class') not in TERMINAL_OVERLAY_FAILURES):
            raise PlanError('terminal overlay exact review/fallback scope or Jev failure mismatch')
        observed=overlay.get('observed_main_head'); _exact_object(root,observed,'tools/execution_planner.py')
        result=dict(overlay=overlay,integration=integration,original_overlay_blob=auth,
            original_integration_blob=iauth,fallback_paths=TERMINAL_OVERLAY_FALLBACK_PATHS,
            observed_main=observed,replacements={},repair_paths=set())
        if not require_consumed:
            head=_git(root,'rev-parse','origin/gpt-dispatch'); live=state(head); same_state(live)
            for control,p,a,publication in [('terminal_review_overlay',path,auth,pub),
                    ('terminal_review_overlay_planner',ipath,iauth,ipub)]:
                if (blob(head,p) != a or live.get(control+'_grant_consumed') != 'false'
                        or live.get(control+'_grant_publication_commit') != publication
                        or live.get(control+'_grant_blob') != a or live.get(control+'_grant') != p):
                    raise PlanError('terminal overlay stale or already consumed authority')
            if (blob(head,pin['path']) != pin['blob'] or live.get('execution_plan_blob') != pin['blob']
                    or _git(root,'rev-parse','origin/main') != observed):
                raise PlanError('terminal overlay current plan/main moved')
            return result
        def consumed(suffix,g,a,p,publication,allowed,checkpoint_parent):
            commit=proof.get(prefix+suffix+'_consumption_commit'); receipt=at(commit,p)
            r=receipt.get('consumption',{}); parent=r.get('expected_dispatch_head'); before=state(parent); after=state(commit)
            control='terminal_review_overlay'+('_planner' if suffix else '')
            updates={control+'_grant_blob',control+'_grant_consumed',control+'_grant_publication_commit'}
            checkpoint=r.get('main_checkpoint'); ci=r.get('exact_main_ci',{})
            if ({k:v for k,v in receipt.items() if k != 'consumption'} != {k:v for k,v in g.items() if k != 'consumption'}
                    or type(r.get('count')) is not int or r['count'] != 1
                    or r.get('original_authorization_blob') != a
                    or parents(commit) != [parent] or blob(parent,p) != a
                    or set(_git(root,'diff','--name-only',parent,commit).splitlines()) != {state_path,p}
                    or before.get('executor_status') != 'ACTIVE' or after.get('executor_status') != 'ACTIVE'
                    or before.get(control+'_grant_consumed') != 'false' or after.get(control+'_grant_consumed') != 'true'
                    or before.get(control+'_grant') != p or before.get(control+'_grant_blob') != a
                    or before.get(control+'_grant_publication_commit') != publication
                    or before.get(control+'_authorization_id') != g['authorization_id']
                    or after.get(control+'_grant_publication_commit') != publication
                    or after.get(control+'_grant_blob') != blob(commit,p)
                    or proof.get(prefix+suffix+'_grant_blob') != blob(commit,p)
                    or {k:v for k,v in before.items() if k not in updates} != {k:v for k,v in after.items() if k not in updates}
                    or blob(parent,pin['path']) != pin['blob'] or blob(commit,pin['path']) != pin['blob']
                    or blob(commit,'CENTRAL/CODEX_INPUT.md') != b['input_blob']
                    or r.get('execution_plan_blob') != pin['blob']
                    or ci.get('status') != 'PASS' or ci.get('sha') != checkpoint or type(ci.get('run_id')) is not int
                    or parents(checkpoint) != [checkpoint_parent]
                    or set(_git(root,'diff','--name-only',checkpoint_parent,checkpoint).splitlines()) != allowed
                    or set(r.get('changed_main_paths',[])) != allowed):
                raise PlanError('terminal overlay exact durable consumption/checkpoint mismatch')
            same_state(before); same_state(after)
            _retry_lineage_ancestor(root,commit,publication,g['original_lock_commit'])
            for relative in allowed:
                old=blob(checkpoint_parent,relative); new=blob(checkpoint,relative)
                if (r.get('source_before_git_blobs',{}).get(relative) != old
                        or r.get('source_after_git_blobs',{}).get(relative) != new
                        or _git(root,'hash-object','--path='+relative,relative) != (compatibility['replacements'].get(relative,new) if compatibility else new)):
                    raise PlanError('terminal overlay source checkpoint bytes drift: '+relative)
                result['replacements'][relative]=new
            if set(r.get('source_before_git_blobs',{})) != allowed or set(r.get('source_after_git_blobs',{})) != allowed:
                raise PlanError('terminal overlay extra source pins')
            result['repair_paths'] |= allowed
            return checkpoint
        first=consumed('_planner',integration,iauth,ipath,ipub,TERMINAL_OVERLAY_PLANNER_PATHS,observed)
        integration_receipt=at(proof[prefix+'_planner_consumption_commit'],ipath)
        if blob(proof[prefix+'_planner_consumption_commit'],path) != auth:
            raise PlanError('terminal overlay consumed before Planner integration')
        second=consumed('',overlay,auth,path,pub,TERMINAL_OVERLAY_FALLBACK_PATHS,first)
        _retry_lineage_ancestor(root,proof[prefix+'_consumption_commit'],proof[prefix+'_planner_consumption_commit'],overlay['original_lock_commit'])
        advertised=_git(root,'ls-remote','origin','refs/heads/gpt-dispatch').splitlines()
        if len(advertised) != 1 or not re.fullmatch('[0-9a-f]{40}\\trefs/heads/gpt-dispatch',advertised[0]):
            raise PlanError('terminal overlay durable control head missing')
        head=advertised[0].split()[0]
        _retry_lineage_ancestor(root,head,proof[prefix+'_consumption_commit'],overlay['original_lock_commit'])
        live_paths=[]
        for suffix,p in [('_planner',ipath),('',path)]:
            # Retirement deletes live ingress, not the durable control lineage.
            present=subprocess.run(['git','cat-file','-e',head+':'+p],cwd=root,capture_output=True).returncode == 0
            live_paths.append(present)
            if present and blob(head,p) != proof[prefix+suffix+'_grant_blob']:
                raise PlanError('terminal overlay durable grant receipt changed/reused')
        live=state(head)
        if live.get('status') == 'RUNNING':
            same_state(live)
            if not all(live_paths) or blob(head,pin['path']) != pin['blob']:
                raise PlanError('terminal overlay durable frozen plan changed')
            for suffix,control in [('_planner','terminal_review_overlay_planner'),('','terminal_review_overlay')]:
                if (live.get(control+'_grant_consumed') != 'true'
                        or live.get(control+'_grant_blob') != proof[prefix+suffix+'_grant_blob']):
                    raise PlanError('terminal overlay durable consumption state changed')
        elif live.get('status') != 'COMPLETE' or any(live.get(k) != b[v] for k,v in
                [('task_id','task_id'),('executor_thread_id','executor_thread_id'),('dispatch_base_commit','base_commit')]):
            raise PlanError('terminal overlay retirement terminal identity mismatch')
        if any(live_paths) != all(live_paths):
            raise PlanError('terminal overlay partial grant retirement')
        if not any(live_paths):
            reference=live.get('execution_plan_terminal_reference','')
            match=re.fullmatch('([0-9a-f]{40}):'+re.escape(scope['terminal_manifest'])+'#execution_plan',reference)
            if not match: raise PlanError('terminal overlay retired canonical plan reference missing')
            terminal=at(match[1],scope['terminal_manifest'])
            if (terminal.get('status') != 'COMPLETE' or terminal.get('task_id') != b['task_id']
                    or terminal.get('authorized_input_blob') != b['input_blob'] or terminal.get('base_commit') != b['base_commit']
                    or terminal.get('execution_plan') != plan or terminal.get('frozen_v62',{}).get('accepted_done') != 42):
                raise PlanError('terminal overlay retired canonical terminal mismatch')
        if compatibility:
            if compatibility['observed_main']!=second: raise PlanError('terminal compatibility successor parent differs from sealed overlay checkpoint')
            result['replacements'].update(compatibility['replacements']); result['repair_paths'] |= compatibility['repair_paths']
            result['compatibility_review_paths']=compatibility['repair_paths']-TERMINAL_OVERLAY_PLANNER_PATHS-TERMINAL_OVERLAY_FALLBACK_PATHS
        result.update(planner_checkpoint=first,fallback_checkpoint=second,integration_receipt=integration_receipt)
        return result
    except (KeyError,TypeError,json.JSONDecodeError,subprocess.CalledProcessError) as error:
        raise PlanError('terminal overlay exact proof missing or malformed') from error


def _bounded_repair_scope(root, plan, proof, *, text_bindings=None, _verified_successor=None, _recovery_entries=None):
    """Consume existing exact authorization/consumption refs, never widen intent.

    These repair bytes belong to their pinned one-use checkpoints. Ordinary
    units, dynamic branches, terminal predicates and policy scopes stay intact.
    """
    publication=proof.get('bounded_repair_grant_publication_commit')
    if publication and re.fullmatch('[a-f0-9]{40}',publication):
        path=proof.get('bounded_repair_grant')
        if path:
            path_guard(path)
            try:
                grant=json.loads(_git(root,'show',publication+':'+path))
            except subprocess.CalledProcessError:
                subprocess.run(['git','fetch','--no-tags','--depth=2','origin',publication],cwd=root,check=True,capture_output=True)
                grant=json.loads(_git(root,'show',publication+':'+path))
            if 'terminal_recovery_umbrella' in grant:
                if _verified_successor is not None:raise PlanError('terminal recovery nested successor window')
                return _terminal_recovery_umbrella_scope(root,plan,proof,recovery_entries=_recovery_entries)
    bootstrap = _first_bounded_repair_bootstrap(root, plan, proof)
    publication = proof.get('bounded_repair_grant_publication_commit')
    if not publication:
        if any(k.startswith(TERMINAL_OVERLAY_PROOF+'_') for k in proof):
            overlay=verify_terminal_review_overlay_authority(root,plan,proof)
            _,_,retry_paths=_retry_append_repair(root,plan,proof,
                successor_replacements=overlay['replacements'],successor_base=overlay['observed_main'])
            return bootstrap.get('paths',set()) | retry_paths | overlay['repair_paths']
        if proof.get('retry_journal_append_grant_publication_commit'):
            _,_,retry_paths=_retry_append_repair(root,plan,proof)
            return bootstrap.get('paths',set()) | retry_paths
        if any(k.startswith('w14_f3_terminal_unit_projection_') for k in proof):
            raise PlanError('terminal unit projection prior bounded repair proof missing')
        for relative,blob in bootstrap.get('sources', {}).items():
            target = Path(root)/relative
            if target.is_symlink() or not target.is_file() or _git(root,'hash-object','--path='+relative,relative) != blob:
                raise PlanError('first repair bootstrap protected source bytes drift')
        return bootstrap.get('paths',set())
    from tools.job_controller import _decision_json
    root = Path(root)
    binding = plan['binding']
    terminal_replacements, terminal_base, terminal_paths = _terminal_reference_repair(root, plan, proof)
    retry_replacements, retry_base, retry_paths = _retry_append_repair(root, plan, proof,
        successor_replacements=terminal_replacements, successor_base=terminal_base)

    def exact_commit(commit):
        if not re.fullmatch('[0-9a-f]{40}', commit or ''):
            raise PlanError('bounded repair exact commit missing')
        present = subprocess.run(['git', 'cat-file', '-e', commit + '^{commit}'],
                                 cwd=root, capture_output=True)
        if present.returncode:
            # Sparse CI may lack the referenced control objects. Fetch only
            # the immutable commit, without moving any execution/control ref.
            subprocess.run(['git', 'fetch', '--no-tags', '--depth=1', 'origin', commit],
                           cwd=root, check=True, capture_output=True)
        return commit

    def ingress(path):
        path_guard(path)
        if not path.startswith('DATA/Download/' + binding['task_id'] + '/') or not path.endswith('.json'):
            raise PlanError('bounded repair ingress owner mismatch')
        return path

    def at(commit, path):
        return _decision_json(_git(root, 'show', exact_commit(commit) + ':' + path))

    def bound(grant, *, explicit_task_preservation=True):
        if (grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BOUNDED_REPAIR'
                or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
                or grant.get('preserve_status') != 'RUNNING'
                or (explicit_task_preservation and grant.get('preserve_task_id') is not True)
                or grant.get('preserve_research_intent') is not True):
            raise PlanError('bounded repair authorization missing')
        for field, key in [('task_id', 'task_id'), ('current_input_blob', 'input_blob'),
                           ('running_main_base', 'base_commit'), ('executor_thread_id', 'executor_thread_id'),
                           ('execution_checkout', 'execution_checkout'), ('target_repo', 'target_repo'),
                           ('preserve_job', 'mainline_job')]:
            if grant.get(field) != binding[key]:
                raise PlanError('bounded repair foreign identity: ' + field)
        if grant.get('original_lock_commit') != proof.get('dispatch_lock_commit'):
            raise PlanError('bounded repair original lock mismatch')
        permit = grant.get('one_time_bounded_repair', {})
        if permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int or permit['max_consumptions'] != 1:
            raise PlanError('bounded repair one-use authority missing')
        paths = permit.get('allowed_main_paths', [])
        if not paths or len(paths) != len(set(paths)):
            raise PlanError('bounded repair duplicate/empty scope')
        for path in paths: path_guard(path)
        return set(paths)

    path = ingress(proof.get('bounded_repair_grant'))
    original = at(publication, path)
    original_blob = _git(root, 'rev-parse', publication + ':' + path)
    if (original_blob != proof.get('bounded_repair_original_authorization_blob')
            or original.get('authorization_id') != proof.get('bounded_repair_authorization_id')
            or not original.get('authorization_id')):
        raise PlanError('bounded repair original authorization identity mismatch')
    authorized = bound(original)
    if set(original['user_authority'].get('approved_paths', [])) != authorized:
        raise PlanError('bounded repair user path binding mismatch')
    state_text = _git(root, 'show', publication + ':CENTRAL/CODEX_JOB_STATE.md')
    state = skill_router._parse_metadata('\n'.join(x for x in state_text.splitlines() if re.match(r'^[a-z_0-9]+:', x)))
    if (state.get('status') != 'RUNNING' or state.get('task_id') != binding['task_id']
            or state.get('running_main_base') != binding['base_commit']
            or state.get('running_input_blob') != binding['input_blob']
            or state.get('executor_thread_id') != binding['executor_thread_id']
            or state.get('bounded_repair_grant_blob') != original_blob
            or state.get('bounded_repair_authorization_id') != original['authorization_id']
            or _git(root, 'rev-parse', publication + ':CENTRAL/CODEX_INPUT.md') != binding['input_blob']):
        raise PlanError('bounded repair coordinator publication mismatch')
    expected = original.get('expected_path_identities', {})
    if set(expected) != authorized:
        raise PlanError('bounded repair source pins incomplete')
    observed = exact_commit(original.get('observed_main_head'))
    for relative, pin in expected.items():
        blob = _git(root, 'rev-parse', observed + ':' + relative)
        raw = subprocess.check_output(['git', 'cat-file', 'blob', blob], cwd=root)
        if blob != pin.get('git_blob') or hashlib.sha256(raw).hexdigest() != pin.get('sha256_git_bytes'):
            raise PlanError('bounded repair original source pin mismatch')
    rule = _policy(root)['action_owner_routing']
    implicit = set(rule['implicit_lifecycle_paths']) | {'RESULTS/' + binding['task_id'] + s for s in rule['generated_task_suffixes']}

    def consumed(grant, receipt, allowed, authorization_blob, *, replacements=None, replacement_base=None, checkpoint_parent=None):
        if {k: v for k, v in receipt.items() if k != 'consumption'} != grant:
            raise PlanError('bounded repair immutable authorization changed')
        record = receipt.get('consumption', {})
        if (type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != authorization_blob):
            raise PlanError('bounded repair consumed authorization missing/mismatched')
        checkpoint = exact_commit(record.get('main_checkpoint'))
        # Read immutable parent headers: shallow boundaries can hide ancestry
        # from revision syntax even when both exact tree objects are fetched.
        parents = re.findall(r'^parent ([0-9a-f]{40})$', _git(root, 'cat-file', '-p', checkpoint), re.MULTILINE)
        if parents != [checkpoint_parent or grant.get('observed_main_head')]:
            raise PlanError('bounded repair main checkpoint parent mismatch')
        parent = exact_commit(parents[0])
        changed = set(_git(root, 'diff', '--name-only', parent, checkpoint).splitlines())
        if changed != set(record.get('changed_main_paths', [])) or changed - allowed - implicit:
            raise PlanError('bounded repair checkpoint has extra paths')
        protected = changed - implicit
        for relative in protected:
            target = root / relative
            missing=bool(_verified_successor and _verified_successor.missing(root,relative))
            if target.is_symlink() or not target.is_file() and not missing:
                raise PlanError('bounded repair protected path missing/redirected')
            expected_blob = _git(root, 'rev-parse', checkpoint + ':' + relative)
            if _verified_successor is not None:
                if not isinstance(_verified_successor,_VerifiedRepairSuccessor):raise PlanError('unverified repair source successor')
                expected_blob=_verified_successor.source(relative,expected_blob)
            if relative in (replacements or {}):
                if _git(root, 'rev-parse', replacement_base + ':' + relative) != expected_blob:
                    raise PlanError('bounded repair replacement before-source drift: ' + relative)
                expected_blob = replacements[relative]
            if relative in retry_replacements:
                if _git(root, 'rev-parse', retry_base + ':' + relative) != expected_blob:
                    raise PlanError('retry append replacement before-source drift: ' + relative)
                expected_blob = retry_replacements[relative]
            if relative in terminal_replacements:
                if _git(root,'rev-parse',terminal_base+':'+relative) != expected_blob:
                    raise PlanError('terminal reference replacement before-source drift: ' + relative)
                expected_blob = terminal_replacements[relative]
            if not missing and _git(root, 'hash-object', '--path=' + relative, relative) != expected_blob:
                raise PlanError('bounded repair protected bytes drift: ' + relative)
        return protected

    replacements = {}; replacement_base = None; text_paths = set()
    text_publication = proof.get('terminal_text_identity_grant_publication_commit')
    if text_publication:
        text_path = ingress(proof.get('terminal_text_identity_grant'))
        text_grant = at(text_publication, text_path)
        text_blob = _git(root, 'rev-parse', text_publication + ':' + text_path)
        text_paths = bound(text_grant, explicit_task_preservation=False)
        if (text_paths != {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
                or text_blob != proof.get('terminal_text_identity_original_authorization_blob')
                or text_grant.get('authorization_id') != proof.get('terminal_text_identity_authorization_id')):
            raise PlanError('terminal text identity exact authorization mismatch')
        text_state = skill_router._parse_metadata(_git(root, 'show', text_publication + ':CENTRAL/CODEX_JOB_STATE.md'))
        if (text_state.get('status') != 'RUNNING'
                or text_state.get('terminal_text_identity_grant_blob') != text_blob
                or text_state.get('terminal_text_identity_grant_consumed') != 'false'
                or text_state.get('terminal_text_identity_authorization_id') != text_grant['authorization_id']
                or any(text_state.get(k) != binding[v] for k, v in [('task_id', 'task_id'),
                    ('running_input_blob', 'input_blob'), ('running_main_base', 'base_commit'),
                    ('executor_thread_id', 'executor_thread_id')])
                or _git(root, 'rev-parse', text_publication + ':CENTRAL/CODEX_INPUT.md') != binding['input_blob']):
            raise PlanError('terminal text identity coordinator publication mismatch')
        text_commit = exact_commit(proof.get('terminal_text_identity_consumption_commit'))
        text_receipt = at(text_commit, text_path)
        if _git(root, 'rev-parse', text_commit + ':' + text_path) != proof.get('terminal_text_identity_grant_blob'):
            raise PlanError('terminal text identity consumption reference mismatch')
        text_consumed_state = skill_router._parse_metadata(_git(root, 'show', text_commit + ':CENTRAL/CODEX_JOB_STATE.md'))
        if (text_consumed_state.get('status') != 'RUNNING'
                or text_consumed_state.get('terminal_text_identity_grant_blob') != proof['terminal_text_identity_grant_blob']
                or text_consumed_state.get('terminal_text_identity_grant_consumed') != 'true'
                or text_consumed_state.get('terminal_text_identity_authorization_id') != text_grant['authorization_id']
                or _git(root, 'rev-parse', text_commit + ':CENTRAL/CODEX_INPUT.md') != binding['input_blob']
                or any(text_consumed_state.get(k) != binding[v] for k, v in [('task_id', 'task_id'),
                    ('running_input_blob', 'input_blob'), ('running_main_base', 'base_commit'),
                    ('executor_thread_id', 'executor_thread_id')])):
            raise PlanError('terminal text identity durable consumption mismatch')
        if consumed(text_grant, text_receipt, text_paths, text_blob) != text_paths:
            raise PlanError('terminal text identity exact repair delta incomplete')
        replacement_base = exact_commit(text_grant['observed_main_head'])
        replacement_checkpoint = text_receipt['consumption']['main_checkpoint']
        replacements = {p: _git(root, 'rev-parse', replacement_checkpoint + ':' + p) for p in text_paths}
        original_plan = at(text_publication, text_state['execution_plan_path'])
        if (_git(root, 'rev-parse', text_publication + ':' + text_state['execution_plan_path']) != text_state['execution_plan_blob']
                or original_plan['binding'] != binding
                or plan['ledger']['executions'][:len(original_plan['ledger']['executions'])] != original_plan['ledger']['executions']):
            raise PlanError('terminal text identity original plan/history mismatch')
        findings = at(replacement_base, 'RESULTS/' + binding['task_id'] + '.json')['terminal_guard_blocker']['findings']
        required = {(f['unit_id'], f['path']): f['recorded_raw_sha256'] for f in findings}
        bridges = text_receipt['consumption'].get('legacy_text_bindings', [])
        if len(required) != len(findings) or len(bridges) != len(required):
            raise PlanError('terminal text identity legacy coverage mismatch')
        covered = set(); verified_bindings = {}
        for bridge in bridges:
            unit_id, relative = bridge.get('unit_id'), bridge.get('path')
            key = (unit_id, relative)
            if key in covered or key not in required: raise PlanError('terminal text identity extra/duplicate legacy effect')
            covered.add(key); path_guard(relative)
            old_record = original_plan['ledger']['units'][unit_id]
            if (old_record.get('state') != 'DONE' or plan['ledger']['units'].get(unit_id) != old_record
                    or relative not in original_plan['units_by_id'][unit_id]['side_effects']
                    or old_record['material_effects'].get(relative) != required[key]
                    or bridge.get('original_raw_sha256') != required[key]
                    or bridge.get('hash_mode') != 'UTF8_LF'):
                raise PlanError('terminal text identity original receipt rewritten/mismatched')
            blob = _git(root, 'rev-parse', replacement_base + ':' + relative)
            raw = subprocess.check_output(['git', 'cat-file', 'blob', blob], cwd=root)
            canonical = ExecutionLedger._canonical_text(Path(relative), raw)
            if (canonical is None or bridge.get('canonical_git_blob') != blob
                    or bridge.get('canonical_sha256') != hashlib.sha256(canonical).hexdigest()):
                raise PlanError('terminal text identity canonical source mismatch')
            verified_bindings.setdefault(unit_id, {})[relative] = bridge
        if text_bindings is not None: text_bindings.update(verified_bindings)

    if 'prior_consumed_repair' not in original:
        if (any(k.startswith('previous_bounded_repair_') for k in proof)
                or 'bounded_repair_prior_authorization_commit' in proof
                or any(k.startswith('previous_bounded_repair_') for k in state)
                or state.get('bounded_repair_grant_consumed') != 'false'
                or text_publication or retry_paths or terminal_paths):
            raise PlanError('first bounded repair fabricated prior authority')
        receipt_commit = exact_commit(proof.get('bounded_repair_consumption_commit'))
        receipt = at(receipt_commit,path); receipt_state = skill_router._parse_metadata(_git(root,'show',receipt_commit+':CENTRAL/CODEX_JOB_STATE.md'))
        record = receipt.get('consumption',{}); parent = record.get('expected_dispatch_head')
        before = skill_router._parse_metadata(_git(root,'show',exact_commit(parent)+':CENTRAL/CODEX_JOB_STATE.md'))
        expected_parent = bootstrap.get('checkpoint',observed)
        updates = {'bounded_repair_grant_blob','bounded_repair_grant_consumed','bounded_repair_grant_publication_commit'}
        if (any(k.startswith('previous_bounded_repair_') for k in receipt_state)
                or any(k.startswith('previous_bounded_repair_') for k in before)
                or receipt_state.get('status') != 'RUNNING' or before.get('status') != 'RUNNING'
                or receipt_state.get('executor_status') != 'ACTIVE' or before.get('executor_status') != 'ACTIVE'
                or {k:v for k,v in before.items() if k not in updates} != {k:v for k,v in receipt_state.items() if k not in updates}
                or _git(root,'rev-parse',receipt_commit+':'+path) != proof.get('bounded_repair_grant_blob')
                or receipt_state.get('bounded_repair_grant_blob') != proof['bounded_repair_grant_blob']
                or receipt_state.get('bounded_repair_grant_consumed') != 'true'
                or receipt_state.get('bounded_repair_original_authorization_blob') != original_blob
                or receipt_state.get('bounded_repair_authorization_id') != original['authorization_id']
                or any(receipt_state.get(k) != binding[v] for k,v in [('task_id','task_id'),('running_input_blob','input_blob'),
                    ('running_main_base','base_commit'),('executor_thread_id','executor_thread_id')])
                or _git(root,'rev-parse',receipt_commit+':CENTRAL/CODEX_INPUT.md') != binding['input_blob']
                or re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',receipt_commit),re.M) != [parent]
                or set(_git(root,'diff','--name-only',parent,receipt_commit).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md',path}
                or before.get('bounded_repair_grant_consumed') != 'false'
                or _git(root,'rev-parse',parent+':'+path) != original_blob
                or (any(k.startswith('first_bounded_repair_bootstrap_') for k in before) and not bootstrap)
                or (bootstrap and (bootstrap['observed'] != observed
                    or _git(root,'rev-parse',receipt_commit+':'+bootstrap['grant_path']) != bootstrap['grant_blob']))
                or set(record.get('source_before_git_blobs',{})) != authorized
                or set(record.get('source_after_git_blobs',{})) != authorized):
            raise PlanError('first bounded repair exact consumption/control mismatch')
        anchor = bootstrap.get('receipt_commit',publication)
        anchor_state = skill_router._parse_metadata(_git(root,'show',anchor+':CENTRAL/CODEX_JOB_STATE.md'))
        activity = {'executor_status','executor_note','executor_checkpoint'}
        head = parent; seen = set()
        while head != anchor:
            if head in seen: raise PlanError('first bounded repair cyclic control ancestry')
            seen.add(head); exact_commit(head)
            parents = re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',head),re.M)
            current = skill_router._parse_metadata(_git(root,'show',head+':CENTRAL/CODEX_JOB_STATE.md'))
            if (len(parents) != 1 or set(_git(root,'diff','--name-only',exact_commit(parents[0]),head).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md'}
                    or {k:v for k,v in current.items() if k not in activity} != {k:v for k,v in anchor_state.items() if k not in activity}
                    or _git(root,'rev-parse',head+':'+path) != original_blob):
                raise PlanError('first bounded repair foreign/intervening control authority')
            head = parents[0]
        for relative in authorized:
            expected_blob=record['source_after_git_blobs'][relative]
            if _verified_successor is not None:expected_blob=_verified_successor.source(relative,expected_blob)
            if (record['source_before_git_blobs'][relative] != _git(root,'rev-parse',expected_parent+':'+relative)
                    or record['source_after_git_blobs'][relative] != _git(root,'rev-parse',record['main_checkpoint']+':'+relative)
                    or (Path(root)/relative).is_symlink()
                    or not (_verified_successor and _verified_successor.missing(root,relative)) and
                        (not (Path(root)/relative).is_file() or _git(root,'hash-object','--path='+relative,relative) != expected_blob)):
                raise PlanError('first bounded repair before/after source drift')
        result = consumed(original,receipt,authorized,original_blob,checkpoint_parent=expected_parent) | bootstrap.get('paths',set())
        head = _git(root,'rev-parse','origin/gpt-dispatch'); seen = set()
        while head != receipt_commit:
            if head == proof['dispatch_lock_commit'] or head in seen:
                raise PlanError('FIRST_BOUNDED_REPAIR_CONSUMPTION_NOT_DURABLE')
            seen.add(head);exact_commit(head)
            parents = re.findall(r'^parent ([0-9a-f]{40})$',_git(root,'cat-file','-p',head),re.M)
            if len(parents) != 1: raise PlanError('FIRST_BOUNDED_REPAIR_CONSUMPTION_NOT_DURABLE')
            head = parents[0]
        return result
    previous = original['prior_consumed_repair']
    if not isinstance(previous,dict):
        raise PlanError('bounded repair malformed prior consumption')
    previous_path = ingress(previous.get('grant_path'))
    previous_receipt = at(publication, previous_path)
    if (_git(root, 'rev-parse', publication + ':' + previous_path) != previous.get('consumed_grant_blob')
            or previous.get('count') != 1 or previous.get('preserve_original_authorization_and_consumption_unchanged') is not True):
        raise PlanError('bounded repair prior consumption mismatch')
    prior_publication = exact_commit(proof.get('bounded_repair_prior_authorization_commit'))
    prior_original = at(prior_publication, previous_path)
    prior_blob = _git(root, 'rev-parse', prior_publication + ':' + previous_path)
    if prior_blob != previous.get('original_authorization_blob'):
        raise PlanError('bounded repair prior authorization mismatch')
    prior_paths = consumed(prior_original, previous_receipt, bound(prior_original), prior_blob,
        replacements=replacements, replacement_base=replacement_base)
    if previous_receipt['consumption']['main_checkpoint'] != previous.get('main_checkpoint'):
        raise PlanError('bounded repair prior checkpoint mismatch')
    receipt_commit = exact_commit(proof.get('bounded_repair_consumption_commit'))
    receipt = at(receipt_commit, path)
    if (_git(root, 'rev-parse', receipt_commit + ':' + path) != proof.get('bounded_repair_grant_blob')
            or _git(root, 'rev-parse', receipt_commit + ':' + previous_path) != previous['consumed_grant_blob']
            or _git(root, 'rev-parse', receipt_commit + ':CENTRAL/CODEX_INPUT.md') != binding['input_blob']):
        raise PlanError('bounded repair consumption reference mismatch')
    receipt_state_text = _git(root, 'show', receipt_commit + ':CENTRAL/CODEX_JOB_STATE.md')
    receipt_state = skill_router._parse_metadata('\n'.join(x for x in receipt_state_text.splitlines() if re.match(r'^[a-z_0-9]+:', x)))
    if (receipt_state.get('status') != 'RUNNING'
            or receipt_state.get('bounded_repair_grant_consumed') != 'true'
            or receipt_state.get('bounded_repair_grant_blob') != proof['bounded_repair_grant_blob']
            or receipt_state.get('bounded_repair_original_authorization_blob') != original_blob
            or receipt_state.get('bounded_repair_authorization_id') != original['authorization_id']
            or receipt_state.get('previous_bounded_repair_grant_blob') != previous['consumed_grant_blob']
            or receipt_state.get('previous_bounded_repair_grant_consumed') != 'true'
            or any(receipt_state.get(k) != binding[v] for k, v in [('task_id', 'task_id'),
                  ('running_input_blob', 'input_blob'), ('running_main_base', 'base_commit'),
                  ('executor_thread_id', 'executor_thread_id')])):
        raise PlanError('bounded repair durable consumption state mismatch')
    if text_publication:
        if (_git(root, 'rev-parse', text_commit + ':' + path) != proof['bounded_repair_grant_blob']
                or _git(root, 'rev-parse', text_commit + ':' + previous_path) != previous['consumed_grant_blob']):
            raise PlanError('terminal text identity prior consumed grants rewritten')
    return prior_paths | consumed(original, receipt, authorized, original_blob,
        replacements=replacements, replacement_base=replacement_base) | text_paths | retry_paths | terminal_paths


def _planner_bootstrap_source_delta(root, base, checkpoint):
    """One portable raw-diff representation, independent of local presentation."""
    flags = ['--binary', '--full-index', '--no-color', '--no-ext-diff', '--no-textconv',
             '--no-renames', '--diff-algorithm=myers', '--no-indent-heuristic', '--unified=3',
             '--src-prefix=a/', '--dst-prefix=b/', '--line-prefix=', '--no-relative', '--inter-hunk-context=0']
    paths = ['tests/test_execution_planner.py', 'tools/execution_planner.py']
    return b''.join(subprocess.check_output(['git', '-c', 'diff.suppressBlankEmpty=false',
                                           'diff', *flags, base, checkpoint, '--', path],
                                          cwd=root) for path in paths)


def _planner_bootstrap_repair_scope(root, binding, proof, *, pause_successor=None, abort_successor=None, authority_head=None):
    """Prove a consumed pre-plan source repair without expanding research authority."""
    prefix = 'planner_transition_bootstrap_repair'
    publication = proof.get(prefix + '_grant_publication_commit')
    if not publication:
        if any(k.startswith(prefix + '_') for k in proof):
            raise PlanError('Planner bootstrap original publication missing')
        return set()
    from tools.job_controller import _decision_json
    root = Path(root).resolve()
    paths = {'tools/execution_planner.py', 'tests/test_execution_planner.py'}
    state_path = 'CENTRAL/CODEX_JOB_STATE.md'
    path = 'DATA/Download/' + binding['task_id'] + '/planner-transition-bootstrap-repair-authorization.json'
    def at(commit, relative): return _decision_json(_exact_object(root, commit, relative))
    def state(commit): return skill_router._parse_metadata(_exact_object(root, commit, state_path))
    def blob(commit, relative):
        _exact_object(root, commit, relative)
        return _git(root, 'rev-parse', commit + ':' + relative)
    parent_cache = {}
    def parents(commit):
        if not re.fullmatch('[0-9a-f]{40}', commit or ''):
            raise PlanError('Planner bootstrap exact commit missing')
        if commit in parent_cache:
            return parent_cache[commit]
        if subprocess.run(['git', 'cat-file', '-e', commit + '^{commit}'], cwd=root,
                          capture_output=True).returncode:
            subprocess.run(['git', 'fetch', '--no-tags', '--depth=1', 'origin', commit],
                           cwd=root, check=True, capture_output=True)
        headers = _git(root, 'cat-file', '-p', commit).split('\n\n', 1)[0]
        parent_cache[commit] = re.findall(r'^parent ([0-9a-f]{40})$', headers, re.M)
        return parent_cache[commit]
    def control_chain(head, stop):
        # Exact parent headers survive shallow boundaries. Fetch only each
        # missing pinned parent, and stop at this task's original lock.
        result = []; seen = set()
        while head != stop:
            if head in seen:
                raise PlanError('Planner bootstrap cyclic control ancestry')
            seen.add(head); previous = parents(head)
            if len(previous) != 1:
                raise PlanError('Planner bootstrap disconnected/merged control ancestry')
            result.append(head); head = previous[0]
        parents(stop)
        return result
    def same(left, right, omitted=()):
        return {k:v for k,v in left.items() if k not in omitted} == {k:v for k,v in right.items() if k not in omitted}
    try:
        grant = at(publication, path); auth = blob(publication, path)
        permit = grant.get('one_time_pre_plan_repair', {})
        allowed = permit.get('allowed_main_paths', [])
        if (type(grant.get('schema_version')) is not int or grant['schema_version'] != 1
                or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_PLANNER_BLOCKER_REPAIR'
                or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
                or not grant['user_authority'].get('original_user_message')
                or grant.get('preserve_status') != 'RUNNING'
                or any(grant.get(k) is not True for k in ('preserve_task_id', 'preserve_research_intent',
                    'no_new_top_level_task', 'no_second_preflight', 'no_retry_budget_reset'))
                or grant.get('planner_plan_published') is not False
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions'] != 1 or len(allowed) != 2 or set(allowed) != paths
                or not permit.get('required_repairs')
                or not re.fullmatch('[0-9a-f]{64}', grant.get('proposed_patch_sha256', ''))
                or proof.get(prefix + '_grant') != path
                or proof.get(prefix + '_authorization_id') != grant.get('authorization_id')
                or not grant.get('authorization_id')
                or proof.get(prefix + '_grant_consumed') != 'true'
                or proof.get(prefix + '_original_authorization_blob') != auth):
            raise PlanError('Planner bootstrap exact consumed authority missing')
        for field, key in [('task_id', 'task_id'), ('current_input_blob', 'input_blob'),
                ('running_main_base', 'base_commit'), ('executor_thread_id', 'executor_thread_id'),
                ('execution_checkout', 'execution_checkout'), ('target_repo', 'target_repo'),
                ('preserve_job', 'mainline_job')]:
            if grant.get(field) != binding[key]:
                raise PlanError('Planner bootstrap foreign binding: ' + field)
        lock = grant.get('original_lock_commit')
        if (proof.get(prefix + '_original_lock_commit') != lock
                or proof.get('dispatch_lock_commit', lock) != lock
                or proof.get(prefix + '_prior_base') != binding['base_commit']
                or proof.get(prefix + '_prior_input_blob') != binding['input_blob']
                or proof.get(prefix + '_proposed_patch_sha256') != grant['proposed_patch_sha256']):
            raise PlanError('Planner bootstrap original lock/base/proposal mismatch')
        expected = {'status':'RUNNING', 'task_id':binding['task_id'], 'running_input_blob':binding['input_blob'],
            'running_main_base':binding['base_commit'], 'executor_thread_id':binding['executor_thread_id'],
            'execution_checkout':binding['execution_checkout'], 'target_repo':binding['target_repo'],
            'mainline_job':binding['mainline_job']}
        pending = grant.get('expected_dispatch_head'); prior = state(pending); published = state(publication)
        activity = {'executor_status', 'executor_note', 'executor_checkpoint'}
        control_chain(pending, lock)
        if (parents(publication) != [pending] or not same(prior, published)
                or not same(prior, state(lock), activity)
                or prior.get('executor_status') != 'PENDING'
                or set(_git(root, 'diff', '--name-only', pending, publication).splitlines()) != {path}
                or any(state(lock).get(k) != v or prior.get(k) != v for k,v in expected.items())):
            raise PlanError('Planner bootstrap coordinator publication/lock mismatch')
        authoritative_chain = None
        commit = proof.get(prefix + '_consumption_commit')
        if not commit:
            authoritative_chain = control_chain(authority_head or _git(root, 'rev-parse', 'origin/gpt-dispatch'), lock)
            matches = [c for c in authoritative_chain if parents(c) == [proof.get(prefix + '_consumption_parent')]]
            if len(matches) != 1:
                raise PlanError('Planner bootstrap exact consumption publication missing')
            commit = matches[0]
        receipt = at(commit, path); record = receipt.get('consumption', {})
        parent = record.get('expected_dispatch_head'); parent_state = state(parent); consumed = state(commit)
        chain = list(reversed(control_chain(parent, publication)))
        if not chain or parents(chain[0]) != [publication]:
            raise PlanError('Planner bootstrap activation publication ancestry mismatch')
        activated = state(chain[0])
        updates = {prefix + s for s in ('_grant_blob', '_grant_consumed', '_original_authorization_blob', '_checkpoint', '_consumption_parent')}
        activation_fields = {prefix + s for s in ('_grant', '_grant_blob', '_authorization_id',
            '_grant_consumed', '_original_lock_commit', '_prior_base', '_prior_input_blob',
            '_proposed_patch_sha256', '_grant_publication_commit')} | activity
        for previous, following in zip(chain, chain[1:]):
            if (parents(following) != [previous] or not same(state(previous), state(following), activity)
                    or set(_git(root, 'diff', '--name-only', previous, following).splitlines()) != {state_path}):
                raise PlanError('Planner bootstrap intervening activity changed authority')
        if (parents(commit) != [parent] or parent_state.get('executor_status') != 'ACTIVE'
                or consumed.get('executor_status') != 'ACTIVE'
                or parent_state.get(prefix + '_grant_consumed') != 'false'
                or parent_state.get(prefix + '_grant_blob') != auth
                or parent_state.get(prefix + '_grant_publication_commit') != publication
                or not same(activated, published, activation_fields)
                or not same(parent_state, activated, activity)
                or not same(consumed, parent_state, updates)
                or any(k.startswith('execution_plan_') for k in parent_state)
                or set(_git(root, 'diff', '--name-only', publication, parent).splitlines()) != {state_path}
                or set(_git(root, 'diff', '--name-only', parent, commit).splitlines()) != {state_path, path}
                or not same(receipt, grant, {'consumption'})
                or type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != auth
                or record.get('original_lock_commit') != lock
                or record.get('reported_proposed_patch_sha256') != grant['proposed_patch_sha256']
                or blob(commit, path) != proof.get(prefix + '_grant_blob')
                or consumed.get(prefix + '_grant_blob') != proof[prefix + '_grant_blob']
                or consumed.get(prefix + '_grant_consumed') != 'true'
                or consumed.get(prefix + '_original_authorization_blob') != auth
                or consumed.get(prefix + '_consumption_parent') != parent
                or any(consumed.get(k) != v for k,v in expected.items())):
            raise PlanError('Planner bootstrap one-use consumption/control mismatch')
        for control in (lock, pending, publication, parent, commit):
            if blob(control, 'CENTRAL/CODEX_INPUT.md') != binding['input_blob']:
                raise PlanError('Planner bootstrap original input changed')
        checkpoint = record.get('main_checkpoint'); before = record.get('source_before_git_blobs', {})
        after = record.get('source_after_git_blobs', {}); changed = record.get('changed_main_paths', [])
        parents(binding['base_commit'])
        if (parents(checkpoint) != [binding['base_commit']] or len(changed) != 2 or set(changed) != paths
                or set(_git(root, 'diff', '--name-only', binding['base_commit'], checkpoint).splitlines()) != paths
                or set(before) != paths or set(after) != paths
                or proof.get(prefix + '_checkpoint') != checkpoint
                or consumed.get(prefix + '_checkpoint') != checkpoint
                or record.get('source_delta_hash_mode') != 'GIT_DIFF_BINARY_RAW_V1'):
            raise PlanError('Planner bootstrap exact two-file checkpoint mismatch')
        delta = _planner_bootstrap_source_delta(root, binding['base_commit'], checkpoint)
        if hashlib.sha256(delta).hexdigest() != record.get('source_delta_sha256'):
            raise PlanError('Planner bootstrap source delta hash mismatch')
        for relative in paths:
            if blob(binding['base_commit'], relative) != before[relative] or blob(checkpoint, relative) != after[relative]:
                raise PlanError('Planner bootstrap before/after blob mismatch')
            full = root / relative
            if (not full.is_file() or not full.resolve().is_relative_to(root)
                    or any(p.is_symlink() for p in (full, *full.parents) if p == root or p.is_relative_to(root))):
                raise PlanError('Planner bootstrap physical/index source drift')
            attributes = _git(root, 'check-attr', 'filter', 'working-tree-encoding', '--', relative).splitlines()
            if len(attributes) != 2 or any(row.rsplit(': ', 1)[-1] not in {'unspecified', 'unset'} for row in attributes):
                raise PlanError('Planner bootstrap custom source transformation')
            if abort_successor:
                if pause_successor or blob(abort_successor['seed_checkpoint'],relative)!=after[relative]:
                    raise PlanError('Planner bootstrap abort successor predecessor mismatch')
                after[relative]=abort_successor['source_after_git_blobs'][relative]
            if pause_successor and relative in pause_successor['source_after_git_blobs']:
                if blob(pause_successor['pause_main'], relative) != after[relative]:
                    raise PlanError('Planner bootstrap pause successor predecessor mismatch')
                after[relative] = pause_successor['source_after_git_blobs'][relative]
            physical = full.read_bytes()
            approved = subprocess.check_output(['git', 'cat-file', 'blob', after[relative]], cwd=root)
            physical.decode('utf8'); approved.decode('utf8')
            if (physical.replace(b'\r\n', b'\n') != approved.replace(b'\r\n', b'\n')
                    or _git(root, 'rev-parse', ':' + relative) != after[relative]):
                raise PlanError('Planner bootstrap physical/index source drift')
        if authoritative_chain is None:
            authoritative_chain = control_chain(authority_head or _git(root, 'rev-parse', 'origin/gpt-dispatch'), lock)
        if commit not in authoritative_chain:
            raise PlanError('PLANNER_BOOTSTRAP_CONSUMPTION_NOT_DURABLE')
        return paths
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError, OSError) as error:
        if isinstance(error, PlanError): raise
        raise PlanError('Planner bootstrap proof unavailable/invalid: ' + str(error)) from error


def _bootstrap_repair_binding(metadata):
    return {key:metadata[field] for field,key in [('task_id','task_id'), ('input_blob','input_blob'),
        ('dispatch_base_commit','base_commit'), ('executor_thread_id','executor_thread_id'),
        ('execution_checkout','execution_checkout'), ('target_repo','target_repo'), ('mainline_job','mainline_job')]}


def _publication_repair_proof(root, metadata, state, pointer):
    """Prior terminal repairs remain evidence, never authority for a new lock."""
    prior = pointer.get('current_task', {})
    if not isinstance(prior, dict):
        raise PlanError('invalid nested task authority pointer')
    if pointer.get('task_id') == metadata['task_id']:
        if (prior.get('task_id') != metadata['task_id']
                or prior.get('input_blob') != metadata['input_blob']
                or prior.get('dispatch_base_commit') != metadata['dispatch_base_commit']):
            raise PlanError('same-task repair proof binding mismatch')
        return prior
    fields = {'GOVERNANCE_REOPEN': ('reopen_from_job', 'reopen_job', True),
              'GOVERNANCE_TRANSITION': ('transition_from_job', 'transition_to_job', False)}
    relation = fields.get(metadata.get('authority_mode'))
    if relation is None:
        raise PlanError('foreign nonterminal or noninitial authority pointer')
    source_field, target_field, legacy_defaults = relation
    target = metadata.get(target_field, metadata['mainline_job'] if legacy_defaults else None)
    source = metadata.get(source_field, target if legacy_defaults else None)
    expected = {'status':'RUNNING', 'executor_status':'ACTIVE', 'task_id':metadata['task_id'],
        'running_input_blob':metadata['input_blob'], 'running_main_base':metadata['dispatch_base_commit'],
        'executor_thread_id':metadata['executor_thread_id']}
    if (any(k.startswith('execution_plan_') for k in state)
            or any(state.get(k) != v for k,v in expected.items())
            or pointer.get('status') not in {'COMPLETE', 'BLOCKED', 'FAILED'}
            or (prior and (prior.get('status') != pointer.get('status')
                or prior.get('task_id') != pointer.get('task_id')))
            or not isinstance(source, str) or not source or target != metadata['mainline_job']
            or (not legacy_defaults and source == target)
            or pointer.get('mainline_job') != source):
        raise PlanError('foreign nonterminal or noninitial authority pointer')
    original = json.loads(_git(root, 'show', metadata['dispatch_base_commit'] + ':CENTRAL/ACTIVE_JOB_CONTRACT.json'))
    if pointer != original:
        raise PlanError('prior terminal authority differs from immutable task base')
    return {}


def validate_publication(root, plan, state, input_text):
    """Same-lock plan update guard called by the existing activity publisher."""
    verify_derived_plan(root, plan); metadata = skill_router._parse_metadata(input_text)
    metadata['input_blob'] = state.get('running_input_blob')
    compiled_metadata(metadata, plan, root=root)
    changed = _git(root, 'diff', '--name-only', plan['binding']['base_commit'], '--').splitlines()
    changed += _git(root, 'ls-files', '--others', '--exclude-standard').splitlines()
    bootstrap_paths = _planner_bootstrap_repair_scope(root, plan['binding'], state)
    if not state.get('execution_plan_path') and set(changed) - bootstrap_paths:
        raise PlanError('canonical mutation occurred before first plan publication')
    policy = _policy(root); rule = policy['action_owner_routing']
    implicit = set(rule['implicit_lifecycle_paths']) | {'RESULTS/' + metadata['task_id'] + s for s in rule['generated_task_suffixes']}
    pointer = json.loads((Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
    repair_paths = _bounded_repair_scope(root, plan, _publication_repair_proof(root, metadata, state, pointer)) | bootstrap_paths
    if set(changed) - set(plan['scope_paths']) - implicit - repair_paths: raise PlanError('actual mutation outside compiled plan')
    if state.get('status') != 'RUNNING' or state.get('executor_status') != 'ACTIVE':
        raise PlanError('plan publication requires owned ACTIVE lock')
    intent = validate_intent(metadata, extract_intent(input_text))
    if plan['binding']['intent_sha256'] != digest(intent): raise PlanError('plan intent fingerprint mismatch')
    if any(plan[field] != intent[field] for field in ('goal', 'priorities', 'authority_envelope', 'hard_boundaries', 'reserved_decisions')):
        raise PlanError('plan cannot change original authority or intent')
    if plan['dynamic_branches'] != intent['dynamic_branches'] or plan['terminal_plan']['acceptance'] != intent['acceptance']:
        raise PlanError('plan cannot amend user acceptance/dynamic authority')
    for field, key in [('task_id', 'task_id'), ('running_main_base', 'base_commit'),
                       ('executor_thread_id', 'executor_thread_id')]:
        if state.get(field) != plan['binding'][key]: raise PlanError('plan lock binding mismatch')
    from tools.execution_readiness import assess_identity
    assess_identity(root, metadata['execution_checkout'], metadata['target_repo'])
    runtime = runtime_levels.check_runtime(metadata['recommended_level'],
                    runtime_levels.native_runtime(metadata['executor_thread_id'], root), root)
    if runtime['status'] != 'PASS': raise PlanError('MISS_MODEL')
    return {'status': 'PASS', 'plan_version': plan['version'], 'plan_sha256': plan['plan_sha256']}


def validate_plan_transition(previous, candidate):
    """A plan amendment cannot erase completed evidence or reset another owner."""
    verify_plan(candidate)
    if previous is None:
        if candidate['version'] != 1 or candidate['ledger']['executions']:
            raise PlanError('initial plan must precede all canonical execution')
        return {'status': 'PASS'}
    verify_plan(previous)
    for field in ('binding', 'authority_envelope', 'reserved_decisions', 'hard_boundaries', 'dynamic_branches'):
        if candidate[field] != previous[field]: raise PlanError('plan amendment widens authority/binding')
    if candidate['terminal_plan']['acceptance'] != previous['terminal_plan']['acceptance']:
        raise PlanError('plan amendment changes acceptance')
    if candidate['version'] < previous['version'] or candidate['amendments'][:len(previous['amendments'])] != previous['amendments']:
        raise PlanError('plan version history reset')
    added = candidate['amendments'][len(previous['amendments']):]
    if added and added[0]['parent_plan_sha256'] != previous['plan_sha256']:
        raise PlanError('plan amendment parent changed')
    if not added and _sealed_payload(previous) != _sealed_payload(candidate):
        raise PlanError('plan changed without amendment')
    if set(previous['units_by_id']) - set(candidate['units_by_id']): raise PlanError('prior units erased')
    routing_units={name for event in added if event.get('kind')=='ROUTING_FACTS' for name in event.get('added',[])}
    old_facts=previous.get('routing_facts',{});new_facts=candidate.get('routing_facts',{})
    if set(old_facts)-set(new_facts): raise PlanError('existing routing facts erased')
    new_units=set(candidate['units_by_id'])-set(previous['units_by_id'])
    changed_facts={n for n in new_facts if new_facts[n]!=old_facts.get(n)}
    completed={n for n,r in previous['ledger']['units'].items() if r['state']=='DONE'}
    if (routing_units|changed_facts)&completed:
        raise PlanError('completed routing facts or subjects cannot be amended')
    if changed_facts-routing_units-new_units: raise PlanError('routing facts changed without pending amendment')
    for unit_id, row in previous['units_by_id'].items():
        new=candidate['units_by_id'][unit_id]
        if new!=row:
            if (unit_id not in routing_units or previous['ledger']['units'].get(unit_id,{}).get('state')=='DONE'
                    or {k:v for k,v in new.items() if k!='runtime'}!={k:v for k,v in row.items() if k!='runtime'}):
                raise PlanError('existing unit authority changed')
    if routing_units:
        for name,record in previous['ledger']['units'].items():
            if candidate['ledger']['units'].get(name)!=record: raise PlanError('routing amendment rewrote completed receipt')
        if candidate['ledger']['retry_binding']!=previous['ledger']['retry_binding']:
            raise PlanError('routing amendment changed retry counters')
    for field in ('reads', 'artifacts', 'derivations', 'checks', 'units'):
        if set(previous['ledger'][field]) - set(candidate['ledger'][field]): raise PlanError('prior ledger evidence erased')
    for field in ('reads', 'artifacts', 'derivations'):
        if any(candidate['ledger'][field][k] != v for k, v in previous['ledger'][field].items()):
            raise PlanError('uniqueness evidence rewritten')
    events = previous['ledger']['executions']
    if candidate['ledger']['executions'][:len(events)] != events: raise PlanError('execution/retry history reset')
    old_retry = previous['ledger']['retry_binding']; new_retry = candidate['ledger']['retry_binding']
    if old_retry and (not new_retry or old_retry['store'] != new_retry['store']): raise PlanError('retry binding reset')
    return {'status': 'PASS'}


def load_task_manifest(path):
    """Keep duplicate transport fields visible to the existing strict decoder."""
    from tools.job_controller import _decision_json
    try:
        return _decision_json(Path(path).read_text(encoding='utf8'))
    except ValueError as error:
        raise PlanError(str(error)) from error


def resolve_task_plan(root, manifest, metadata):
    """Resolve the exact published owner; historical payloads never own transport."""
    from tools.job_controller import _decision_json
    reference = manifest.get('current_execution_plan_reference')
    if reference is None:
        if manifest.get('execution_plan_role', {}).get('active_authority') is False:
            raise PlanError('mandatory current canonical plan reference missing')
        plan = manifest.get('execution_plan')
        if not isinstance(plan, dict): raise PlanError('mandatory task execution plan missing')
        return plan
    keys = {'execution_plan_path', 'execution_plan_blob', 'execution_plan_version',
            'execution_plan_sha256', 'execution_plan_dispatch_commit'}
    if not isinstance(reference, dict) or set(reference) != keys:
        raise PlanError('canonical plan reference fields missing/extra')
    if any(reference[k] != metadata.get(k) for k in keys):
        raise PlanError('canonical plan reference differs from current task pointer')
    task = metadata.get('task_id')
    input_fields = [manifest[k] for k in ('input_blob','authorized_input_blob') if k in manifest]
    if (manifest.get('task_id') != task or not input_fields
            or any(value != metadata.get('input_blob') for value in input_fields)
            or not re.fullmatch('[0-9a-f]{40}', metadata.get('dispatch_lock_commit') or '')
            or manifest.get('original_lock_commit') != metadata['dispatch_lock_commit']):
        raise PlanError('canonical plan reference root identity/lock mismatch')
    path = reference['execution_plan_path']
    if path != 'TEMPORARY/' + task + '/execution-plan.json':
        raise PlanError('canonical plan reference owner path mismatch')
    commit = reference['execution_plan_dispatch_commit']; blob = reference['execution_plan_blob']
    if not re.fullmatch('[0-9a-f]{40}', blob or ''):
        raise PlanError('canonical plan reference blob missing')
    try:
        state = skill_router._parse_metadata(_exact_object(root, commit, 'CENTRAL/CODEX_JOB_STATE.md'))
        if (_git(root, 'rev-parse', commit + ':' + path) != blob
                or _git(root, 'rev-parse', commit + ':CENTRAL/CODEX_INPUT.md') != metadata['input_blob']):
            raise PlanError('canonical plan reference not exact published object')
        plan = _decision_json(_git(root, 'cat-file', 'blob', blob))
    except (subprocess.CalledProcessError, ValueError) as error:
        raise PlanError('canonical plan publication unavailable/invalid: ' + str(error)) from error
    expected = {'status':'RUNNING', 'task_id':task, 'running_input_blob':metadata['input_blob'],
        'running_main_base':metadata['dispatch_base_commit'], 'executor_thread_id':metadata['executor_thread_id'],
        'execution_checkout':metadata['execution_checkout'], 'target_repo':metadata['target_repo']}
    expected.update({k:reference[k] for k in keys if k != 'execution_plan_dispatch_commit'})
    if any(state.get(k) != v for k, v in expected.items()):
        raise PlanError('canonical plan publication authority mismatch')
    if (str(plan.get('version')) != reference['execution_plan_version']
            or plan.get('plan_sha256') != reference['execution_plan_sha256']):
        raise PlanError('canonical plan reference version/hash mismatch')
    compiled_metadata(metadata, plan, root=root)
    if 'execution_plan' in manifest:
        role = manifest.get('execution_plan_role', {})
        if (role.get('role') != 'IMMUTABLE_HISTORICAL_CHECKPOINT_SNAPSHOT'
                or role.get('active_authority') is not False):
            raise PlanError('embedded historical plan cannot own current authority')
        try:
            prior = _decision_json(_exact_object(root, role.get('main_checkpoint'), 'RESULTS/' + task + '.json'))
        except (subprocess.CalledProcessError, ValueError) as error:
            raise PlanError('historical plan checkpoint unavailable/invalid') from error
        if (prior.get('execution_plan') != manifest['execution_plan']
                or manifest['execution_plan'].get('version') != role.get('version')):
            raise PlanError('historical plan checkpoint changed')
    return plan


def _verify_pause_sparse_repair(root, manifest, receipt, expected, plan, tail):
    """Verify the additive, once-consumed sparse repair on the same paused lock."""
    from tools.job_controller import _decision_json
    task = expected['task_id']; proof = receipt['sparse_recovery_repair']
    path = 'DATA/Download/'+task+'/blocked-terminal-sparse-recovery-repair-authorization.json'
    paths = {'tools/execution_planner.py','tools/skill_router.py',
             'tests/test_execution_planner.py','tests/test_workflow_skill_integration_v2.py'}
    def at(commit, relative): return _decision_json(_exact_object(root,commit,relative))
    def blob(commit, relative):
        _exact_object(root,commit,relative); return _git(root,'rev-parse',commit+':'+relative)
    def state(commit):
        return skill_router._parse_metadata('\n'.join(x for x in _exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md').splitlines()
                                                      if re.match(r'^[a-z_0-9]+:',x)))
    def parent(commit):
        _exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md')
        return re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',commit).split('\n\n',1)[0],re.M)
    pub=proof['grant_publication_commit'];claim=proof['grant_consumption_commit'];seal=proof['completion_commit']
    grant=at(pub,path);claimed=at(claim,path);sealed=at(seal,path)
    record=claimed.get('consumption',{});completion=sealed.get('completion',{})
    activation=record.get('expected_dispatch_head');prior=grant.get('expected_dispatch_head')
    permit=grant.get('one_time_bounded_repair',{});before=record.get('source_before_git_blobs',{})
    checkpoint=proof['source_repair_checkpoint'];base=grant.get('exact_final_main')
    if (proof.get('grant_path')!=path or grant.get('schema_version')!=1 or grant.get('revision')!=2
            or grant.get('kind')!='USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_SPARSE_RECOVERY_REPAIR'
            or not grant.get('authorization_id') or grant.get('terminal_status')!=manifest['status']
            or grant.get('consumption')!={'count':0}
            or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
            or permit['max_consumptions']!=1 or set(permit.get('allowed_main_paths',[]))!=paths
            or len(permit['allowed_main_paths'])!=len(paths)
            or any(grant.get(k)!=v for k,v in {'task_id':task,'current_input_blob':expected['input_blob'],
                'original_lock_commit':expected['original_lock_commit'],'executor_thread_id':expected['executor_thread_id'],
                'pause_plan_version':plan['version'],'pause_plan_blob':expected['plan_blob'],
                'pause_plan_sha256':plan['plan_sha256']}.items())
            or any(grant.get('continuation',{}).get(k) is not True for k in
                ('same_task','same_lock','same_writer','no_second_preflight','no_retry_reset','terminalize_blocked_only'))
            or blob(pub,path)!=proof['original_authorization_blob']
            or grant.get('supersedes_unconsumed_blob')!=blob(prior,path)
            or at(prior,path).get('consumption')!={'count':0}
            or parent(pub)!=[prior] or state(pub)!=state(prior)
            or set(_git(root,'diff','--name-only',prior,pub).splitlines())!={path}
            or state(pub).get('executor_status')!='PENDING'
            or parent(activation)!=[pub] or state(activation).get('executor_status')!='ACTIVE'
            or set(_git(root,'diff','--name-only',pub,activation).splitlines())!={'CENTRAL/CODEX_JOB_STATE.md'}):
        raise PlanError('user pause sparse recovery exact revised authority mismatch')
    prefix='blocked_terminal_sparse_recovery_'
    activation_keys={'executor_status','executor_note','executor_checkpoint'}
    if ({k:v for k,v in state(pub).items() if k not in activation_keys and not k.startswith(prefix)}
            != {k:v for k,v in state(activation).items() if k not in activation_keys and not k.startswith(prefix)}
            or state(activation).get(prefix+'repair_grant_consumed')!='false'
            or state(activation).get(prefix+'repair_grant_blob')!=proof['original_authorization_blob']
            or parent(claim)!=[activation] or parent(seal)!=[claim] or claim not in tail or seal not in tail
            or any(set(_git(root,'diff','--name-only',a,b).splitlines())!={path,'CENTRAL/CODEX_JOB_STATE.md'}
                   for a,b in ((activation,claim),(claim,seal)))
            or {k:v for k,v in claimed.items() if k!='consumption'}!={k:v for k,v in grant.items() if k!='consumption'}
            or {k:v for k,v in sealed.items() if k!='completion'}!=claimed
            or type(record.get('count')) is not int or record['count']!=1
            or record.get('original_authorization_blob')!=proof['original_authorization_blob']
            or record.get('prior_main')!=base or proof.get('prior_main')!=base
            or blob(claim,path)!=proof['consumed_grant_blob'] or blob(seal,path)!=proof['sealed_grant_blob']):
        raise PlanError('user pause sparse recovery exact consumption mismatch')
    claim_keys={prefix+'repair_grant_consumed',prefix+'repair_grant_blob',
                prefix+'repair_original_authorization_blob',prefix+'repair_consumption_parent'}
    seal_keys={prefix+'repair_grant_blob',prefix+'repair_checkpoint'}
    if ({k:v for k,v in state(claim).items() if k not in claim_keys}!=
            {k:v for k,v in state(activation).items() if k not in claim_keys}
            or {k:v for k,v in state(seal).items() if k not in seal_keys}!=
               {k:v for k,v in state(claim).items() if k not in seal_keys}
            or any(state(claim).get(k)!=v for k,v in {
                prefix+'repair_grant_consumed':'true',prefix+'repair_grant_blob':proof['consumed_grant_blob'],
                prefix+'repair_original_authorization_blob':proof['original_authorization_blob'],
                prefix+'repair_consumption_parent':activation}.items())
            or state(seal).get(prefix+'repair_grant_blob')!=proof['sealed_grant_blob']
            or state(seal).get(prefix+'repair_checkpoint')!=checkpoint):
        raise PlanError('user pause sparse recovery claim/seal state mismatch')
    pins={k:v for k,v in state(seal).items() if k.startswith(prefix) and k!=prefix+'repair_grant'}
    claim_seen=seal_seen=False
    for head in reversed(tail):
        current=state(head)
        if current.get('task_id')!=task: continue
        claim_seen=claim_seen or head==claim;seal_seen=seal_seen or head==seal
        if (current.get(prefix+'repair_grant_consumed')=='true' and not claim_seen
                or claim_seen and current.get(prefix+'repair_grant_consumed')!='true'):
            raise PlanError('user pause sparse recovery consumed state reset')
        if _git(root,'ls-tree','--name-only',head,'--',path):
            count=at(head,path).get('consumption',{}).get('count')
            if type(count) is not int or count!=(1 if claim_seen else 0):
                raise PlanError('user pause sparse recovery earlier consumption/reset')
            if seal_seen and blob(head,path)!=proof['sealed_grant_blob']:
                raise PlanError('user pause sparse recovery sealed grant changed')
        elif claim_seen:
            reference=current.get(prefix+'repair_terminal_reference','')
            match=re.fullmatch(r'([a-f0-9]{40}):RESULTS/'+re.escape(task)+r'\.json#user_pause_blocked\.sparse_recovery_repair',reference)
            input_md=skill_router._parse_metadata(_exact_object(root,head,'CENTRAL/CODEX_INPUT.md'))
            if (not seal_seen or current.get('status')!=manifest['status'] or input_md.get('status')!=manifest['status']
                    or not match or at(match[1],'RESULTS/'+task+'.json')!=manifest):
                raise PlanError('user pause sparse recovery transport disappeared before terminal')
        if seal_seen and any(current.get(k)!=v for k,v in pins.items()):
            raise PlanError('user pause sparse recovery sealed facts changed')
    previous_manifest=at(base,'RESULTS/'+task+'.json')
    _exact_object(root,checkpoint,'tools/execution_planner.py')
    main_parent=re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',checkpoint).split('\n\n',1)[0],re.M)
    after=completion.get('source_after_git_blobs',{})
    if (previous_manifest.get('status')!=manifest['status'] or previous_manifest.get('execution_plan')!=plan
            or previous_manifest.get('user_pause_blocked',{}).get('thin_caller_repair')!=receipt.get('thin_caller_repair')
            or main_parent!=[base] or completion.get('main_checkpoint')!=checkpoint
            or set(completion.get('changed_main_paths',[]))!=paths or len(completion['changed_main_paths'])!=len(paths)
            or set(_git(root,'diff','--name-only',base,checkpoint).splitlines())!=paths
            or set(before)!=paths or set(after)!=paths
            or any(blob(base,p)!=before[p] or blob(checkpoint,p)!=after[p] for p in paths)
            or type(completion.get('focused_tests_exit_code')) is not int or completion['focused_tests_exit_code']!=0):
        raise PlanError('user pause sparse recovery exact source checkpoint mismatch')
    return paths,checkpoint,after,before,grant


def _verify_pause_closure_umbrella(root, manifest, receipt, expected, plan, tail, transport):
    """Keep one exact consumed terminal-only repair window open through ACK."""
    from functools import lru_cache
    from tools.job_controller import _decision_json
    proof=receipt['closure_umbrella'];task=expected['task_id']
    path='DATA/Download/'+task+'/blocked-terminal-closure-umbrella-authorization.json'
    @lru_cache(None)
    def at(commit,relative):return _decision_json(_exact_object(root,commit,relative))
    @lru_cache(None)
    def state(commit):
        return skill_router._parse_metadata('\n'.join(x for x in _exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md').splitlines()
            if re.match(r'^[a-z_0-9]+:',x)))
    def parent(commit, *, source=False):
        _exact_object(root,commit,'tools/execution_planner.py' if source else 'CENTRAL/CODEX_JOB_STATE.md')
        return re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',commit).split('\n\n',1)[0],re.M)
    def blob(commit,relative):
        _exact_object(root,commit,relative);return _git(root,'rev-parse',commit+':'+relative)
    pub=proof['grant_publication_commit'];claim=proof['grant_consumption_commit']
    grant=at(pub,path);claimed=at(claim,path);record=claimed.get('consumption',{})
    prior=grant.get('expected_dispatch_head');activation=record.get('expected_dispatch_head');base=grant.get('prior_main')
    allowed=set(grant.get('allowed_main_paths',[]))
    source_allow={'.github/workflows/governance.yml'}|{'tools/'+name for name in (
        'execution_planner.py','skill_router.py','model_version_audit.py','model_lifecycle_audit.py',
        'model_reference_audit.py','model_reference_ownership_audit.py','module_dependency_audit.py',
        'execution_readiness.py','finalize_dispatch.ps1','job_controller.py','jev_checkpoints.py')}|{'tests/'+name for name in (
        'test_execution_planner.py','test_workflow_skill_integration_v2.py','test_model_version_audit.py',
        'test_model_reference_audit.py','test_model_reference_ownership_audit.py','test_execution_recovery_guards.py',
        'test_terminal_workflow_reliability.py','test_skill_router_architecture_review.py','test_skill_routing_minimality.py','test_jev_checkpoints.py')}
    if (proof.get('grant_path')!=path or grant.get('schema_version')!=1
            or grant.get('kind')!='USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_CLOSURE_UMBRELLA'
            or not grant.get('authorization_id') or manifest.get('status')!='BLOCKED'
            or grant.get('consumption')!={'count':0} or not allowed or allowed-source_allow
            or len(allowed)!=len(grant['allowed_main_paths'])
            or grant.get('repair_window')!={'consume_once':True,'valid_until':'BLOCKED_ACK_AND_TRANSPORT_RETIREMENT',
                'no_new_grant_for_terminal_only_blockers':True,'same_root_cause_max_retries':2}
            or any(grant.get(k)!=v for k,v in {'task_id':task,'input_blob':expected['input_blob'],
                'original_lock_commit':expected['original_lock_commit'],'checkpoint':'USER_PAUSE_PLAN_V62'}.items())
            or grant.get('plan')!={'version':plan['version'],'blob':expected['plan_blob'],'sha256':plan['plan_sha256']}
            or base!=receipt['sparse_recovery_repair']['source_repair_checkpoint'] or proof.get('prior_main')!=base
            or blob(pub,path)!=proof['original_authorization_blob'] or parent(pub)!=[prior]
            or state(pub)!=state(prior) or set(_git(root,'diff','--name-only',prior,pub).splitlines())!={path}
            or state(pub).get('executor_status')!='PENDING' or state(pub).get('executor_checkpoint')!='USER_PAUSE_PLAN_V62'
            or parent(activation)!=[pub] or parent(claim)!=[activation] or claim not in tail
            or state(activation).get('executor_status')!='ACTIVE'
            or set(_git(root,'diff','--name-only',pub,activation).splitlines())!={'CENTRAL/CODEX_JOB_STATE.md'}
            or set(_git(root,'diff','--name-only',activation,claim).splitlines())!={path,'CENTRAL/CODEX_JOB_STATE.md'}
            or {k:v for k,v in claimed.items() if k!='consumption'}!={k:v for k,v in grant.items() if k!='consumption'}
            or type(record.get('count')) is not int or record['count']!=1
            or record.get('original_authorization_blob')!=proof['original_authorization_blob']
            or record.get('prior_main')!=base or blob(claim,path)!=proof['consumed_grant_blob']):
        raise PlanError('user pause closure umbrella exact one-use authority mismatch')
    prefix='blocked_terminal_closure_umbrella_'
    activation_keys={'executor_status','executor_note','executor_checkpoint','blocked_terminal_review_carrier_mirror_recovery_superseded_by'}
    if ({k:v for k,v in state(pub).items() if k not in activation_keys and not k.startswith(prefix)}
            !={k:v for k,v in state(activation).items() if k not in activation_keys and not k.startswith(prefix)}
            or state(activation).get(prefix+'grant_consumed')!='false'
            or state(activation).get(prefix+'grant_blob')!=proof['original_authorization_blob']):
        raise PlanError('user pause closure umbrella activation altered authority')
    claim_keys={prefix+'grant_blob',prefix+'grant_consumed',prefix+'original_authorization_blob',prefix+'consumption_parent'}
    if ({k:v for k,v in state(claim).items() if k not in claim_keys}
            !={k:v for k,v in state(activation).items() if k not in claim_keys}
            or any(state(claim).get(k)!=v for k,v in {prefix+'grant_consumed':'true',
                prefix+'grant_blob':proof['consumed_grant_blob'],prefix+'original_authorization_blob':proof['original_authorization_blob'],
                prefix+'consumption_parent':activation}.items())):
        raise PlanError('user pause closure umbrella claim state mismatch')
    superseded=grant.get('supersedes_unconsumed')
    if superseded:
        if superseded!='DATA/Download/'+task+'/blocked-terminal-review-carrier-mirror-recovery-authorization.json' or at(pub,superseded).get('consumption')!={'count':0}:
            raise PlanError('user pause closure umbrella cannot supersede consumed authority')
    consumed=False
    for head in reversed(tail):
        current=state(head)
        if current.get('task_id')!=task:continue
        consumed=consumed or head==claim
        if (current.get(prefix+'grant_consumed')=='true' and not consumed
                or consumed and any(current.get(k)!=state(claim).get(k) for k in claim_keys)):
            raise PlanError('user pause closure umbrella consumed facts reset')
        exists=bool(_git(root,'ls-tree','--name-only',head,'--',path))
        if exists:
            if at(head,path).get('consumption',{}).get('count')!=(1 if consumed else 0) or consumed and blob(head,path)!=proof['consumed_grant_blob']:
                raise PlanError('user pause closure umbrella consumed grant changed')
        elif consumed:
            reference=current.get(prefix+'terminal_reference','')
            match=re.fullmatch(r'([a-f0-9]{40}):RESULTS/'+re.escape(task)+r'\.json#user_pause_blocked\.closure_umbrella',reference)
            input_md=skill_router._parse_metadata(_exact_object(root,head,'CENTRAL/CODEX_INPUT.md'))
            if not match or current.get('status')!='BLOCKED' or input_md.get('status')!='BLOCKED' or at(match[1],'RESULTS/'+task+'.json')!=manifest:
                raise PlanError('user pause closure umbrella disappeared before terminal')
        if consumed and superseded and _git(root,'ls-tree','--name-only',head,'--',superseded) and blob(head,superseded)!=blob(pub,superseded):
            raise PlanError('user pause closure umbrella superseded authority changed')
    checkpoint=proof['source_repair_checkpoint'];after={};before={}
    current=checkpoint;visited=set()
    while current!=base:
        if current in visited:raise PlanError('user pause closure umbrella source lineage cycle')
        visited.add(current);parents=parent(current,source=True)
        if len(parents)!=1 or set(_git(root,'diff','--name-only',parents[0],current).splitlines())-allowed-transport:
            raise PlanError('user pause closure umbrella source scope exceeded')
        current=parents[0]
    for p in allowed:
        row=_git(root,'ls-tree',checkpoint,'--',p)
        if not row:continue
        if not row.startswith(('100644 blob ','100755 blob ')):raise PlanError('user pause closure umbrella source mode drift')
        after[p]=blob(checkpoint,p)
        if _git(root,'ls-tree','--name-only',base,'--',p):before[p]=blob(base,p)
    return allowed,base,checkpoint,after,before,grant


def verify_user_pause_blocked(root, manifest, metadata=None, plan=None):
    """Consume an exact user pause and one-use source repair, never scientific acceptance."""
    from tools.job_controller import _decision_json
    root = Path(root).resolve()
    try:
        if metadata is None:
            metadata = load_task_manifest(root/'CENTRAL/ACTIVE_JOB_CONTRACT.json')['current_task']
        plan = plan if plan is not None else resolve_task_plan(root, manifest, metadata)
        receipt = manifest.get('user_pause_blocked', {})
        task = manifest.get('task_id'); binding = plan['binding']
        if (manifest.get('status') not in {'BLOCKED', 'FAILED'}
                or receipt.get('schema_version') != 1 or receipt.get('kind') != 'USER_PAUSE_BLOCKED'
                or manifest.get('job45_complete') is True or manifest.get('job_complete') is True):
            raise PlanError('user pause is only an unfinished BLOCKED/FAILED terminal')
        expected = {'task_id': task, 'input_blob': manifest['authorized_input_blob'],
            'base_commit': manifest['base_commit'], 'original_lock_commit': manifest['original_lock_commit'],
            'executor_thread_id': manifest['executor_thread_id'], 'plan_version': plan['version'],
            'plan_blob': metadata.get('execution_plan_blob'), 'plan_sha256': plan['plan_sha256']}
        if (any(receipt.get(k) != v for k,v in expected.items())
                or task != binding['task_id'] or expected['input_blob'] != binding['input_blob']
                or expected['base_commit'] != binding['base_commit']
                or expected['executor_thread_id'] != binding['executor_thread_id']
                or expected['original_lock_commit'] != metadata.get('dispatch_lock_commit')):
            raise PlanError('user pause exact task/input/base/lock/plan binding mismatch')
        path = 'DATA/Download/'+task+'/blocked-terminalization-repair-authorization.json'
        if receipt.get('grant_path') != path: raise PlanError('user pause grant owner path mismatch')
        def at(commit, relative): return _decision_json(_exact_object(root, commit, relative))
        def state(commit):
            text = _exact_object(root, commit, 'CENTRAL/CODEX_JOB_STATE.md')
            return skill_router._parse_metadata('\n'.join(line for line in text.splitlines()
                if re.match(r'^[a-z_0-9]+:', line)))
        def blob(commit, relative):
            _exact_object(root, commit, relative)
            return _git(root, 'rev-parse', commit+':'+relative)
        def parents(commit):
            _exact_object(root, commit, 'CENTRAL/CODEX_JOB_STATE.md')
            headers = _git(root, 'cat-file', '-p', commit).split('\n\n', 1)[0]
            return re.findall(r'^parent ([a-f0-9]{40})$', headers, re.M)
        publication = receipt.get('grant_publication_commit'); grant = at(publication, path)
        auth_blob = blob(publication, path); permit = grant.get('one_time_repair', {})
        paths = {'tools/execution_planner.py', 'tools/jev_checkpoints.py',
                 'tests/test_execution_planner.py', 'tests/test_jev_checkpoints.py'}
        if (grant.get('schema_version') != 1
                or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINALIZATION_REPAIR'
                or grant.get('user_authority', {}).get('source') != 'DIRECT_USER_MESSAGE'
                or not grant.get('user_authority', {}).get('original_user_messages')
                or not grant.get('authorization_id') or grant.get('requested_terminal_status') != manifest['status']
                or grant.get('blocker_class') != 'USER_PAUSED_FOR_GOVERNANCE_EFFICIENCY_REPAIR'
                or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                or permit['max_consumptions'] != 1 or set(permit.get('allowed_main_paths', [])) != paths
                or len(permit['allowed_main_paths']) != len(paths)
                or any(grant.get(k) is not True for k in
                    ('no_new_top_level_task', 'no_second_preflight', 'no_retry_budget_reset'))
                or auth_blob != receipt.get('original_authorization_blob') or 'consumption' in grant):
            raise PlanError('user pause exact one-use user authority missing')
        mapping = {'task_id':'task_id', 'current_input_blob':'input_blob',
            'original_lock_commit':'original_lock_commit', 'executor_thread_id':'executor_thread_id',
            'pause_plan_version':'plan_version', 'pause_plan_blob':'plan_blob',
            'pause_plan_sha256':'plan_sha256', 'pause_checkpoint_main':'pause_main'}
        if any(grant.get(k) != receipt.get(v) for k,v in mapping.items()):
            raise PlanError('user pause stale or foreign grant binding')
        control_expected = {'status':'RUNNING', 'task_id':task, 'running_input_blob':expected['input_blob'],
            'running_main_base':expected['base_commit'], 'executor_thread_id':expected['executor_thread_id']}
        published = state(publication); prior = state(grant.get('expected_dispatch_head'))
        if (parents(publication) != [grant['expected_dispatch_head']]
                or set(_git(root,'diff','--name-only',grant['expected_dispatch_head'],publication).splitlines()) != {path}
                or published != prior or prior.get('executor_status') != 'PENDING'
                or prior.get('executor_checkpoint') != 'USER_PAUSE_PLAN_V62'
                or any(prior.get(k) != v for k,v in control_expected.items())
                or any(state(expected['original_lock_commit']).get(k) != v for k,v in control_expected.items())
                or blob(publication,'CENTRAL/CODEX_INPUT.md') != expected['input_blob']):
            raise PlanError('user pause publication/original lock mismatch')
        plan_path = 'TEMPORARY/'+task+'/execution-plan.json'
        sealed = at(publication, plan_path)
        if (blob(publication, plan_path) != expected['plan_blob'] or sealed != plan
                or prior.get('execution_plan_blob') != expected['plan_blob']
                or prior.get('execution_plan_version') != str(plan['version'])
                or prior.get('execution_plan_sha256') != plan['plan_sha256']):
            raise PlanError('user pause plan changed or post-pause execution occurred')
        incomplete = sorted(u['unit_id'] for u in plan['units']
                            if plan['ledger']['units'].get(u['unit_id'], {}).get('state') != 'DONE')
        if receipt.get('incomplete_units') != incomplete:
            raise PlanError('user pause exact incomplete-unit set mismatch')
        verify_plan(plan)
        consumption = receipt.get('grant_consumption_commit'); consumed = at(consumption, path)
        record = consumed.get('consumption', {}); parent = record.get('expected_dispatch_head')
        parent_state = state(parent); consumed_state = state(consumption)
        updates = {'blocked_terminalization_repair_grant_blob', 'blocked_terminalization_repair_grant_consumed',
                   'blocked_terminalization_repair_checkpoint', 'blocked_terminalization_repair_original_authorization_blob',
                   'blocked_terminalization_repair_consumption_parent'}
        activation_fields = {'executor_status','executor_note','executor_checkpoint'}
        if (parents(parent) != [publication]
                or set(_git(root,'diff','--name-only',publication,parent).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md'}
                or {k:v for k,v in parent_state.items() if k not in activation_fields and not k.startswith('blocked_terminalization_')}
                   != {k:v for k,v in published.items() if k not in activation_fields and not k.startswith('blocked_terminalization_')}
                or parent_state.get('blocked_terminalization_repair_grant_blob') != auth_blob
                or parent_state.get('blocked_terminalization_repair_grant_consumed') != 'false'):
            raise PlanError('user pause exact activation chain mismatch')
        if ({k:v for k,v in consumed.items() if k != 'consumption'} != grant
                or type(record.get('count')) is not int or record['count'] != 1
                or record.get('original_authorization_blob') != auth_blob
                or parents(consumption) != [parent]
                or set(_git(root,'diff','--name-only',parent,consumption).splitlines()) != {path,'CENTRAL/CODEX_JOB_STATE.md'}
                or parent_state.get('executor_status') != 'ACTIVE'
                or any(parent_state.get(k) != v or consumed_state.get(k) != v for k,v in control_expected.items())
                or {k:v for k,v in consumed_state.items() if k not in updates}
                   != {k:v for k,v in parent_state.items() if k not in updates}
                or consumed_state.get('blocked_terminalization_repair_grant_consumed') != 'true'
                or blob(consumption,path) != receipt.get('consumed_grant_blob')
                or consumed_state.get('blocked_terminalization_repair_grant_blob') != receipt['consumed_grant_blob']
                or blob(consumption,'CENTRAL/CODEX_INPUT.md') != expected['input_blob']
                or blob(consumption,plan_path) != expected['plan_blob']
                or any(type(record.get(k)) is not int or record[k] != 0
                       for k in ('focused_tests_exit_code','terminal_regressions_exit_code'))):
            raise PlanError('user pause exact grant consumption mismatch')
        remote = subprocess.run(['git','rev-parse','--verify','origin/gpt-dispatch'],cwd=root,capture_output=True,text=True)
        if remote.returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=1','origin','gpt-dispatch'],cwd=root,check=True,capture_output=True)
            remote_head = _git(root,'rev-parse','origin/gpt-dispatch')
        else: remote_head = remote.stdout.strip()
        tail = []; seen = set()
        while remote_head != consumption:
            if remote_head in {parent, publication, expected['original_lock_commit']}:
                raise PlanError('user pause consumption is not durable')
            if remote_head in seen: raise PlanError('user pause cyclic control ancestry')
            seen.add(remote_head); tail.append(remote_head); previous = parents(remote_head)
            if len(previous) != 1: raise PlanError('user pause consumption is not durable')
            remote_head = previous[0]
        original_input = skill_router._parse_metadata(_exact_object(root,publication,'CENTRAL/CODEX_INPUT.md'))
        terminal_seen = False
        for successor in reversed(tail):
            current = state(successor)
            if current.get('task_id') != task:
                if terminal_seen: continue  # A later task cannot change this sealed terminal.
                raise PlanError('user pause control ownership changed before terminal')
            if any(current.get(k) != consumed_state.get(k) for k in updates):
                raise PlanError('user pause post-consumption original consumption facts changed')
            if (any(current.get(k) != v for k,v in control_expected.items() if k != 'status' and not k.startswith('running_'))
                    or current.get('status') not in {'RUNNING',manifest['status']}
                    or (terminal_seen and current.get('status') == 'RUNNING')
                    or current.get('execution_plan_blob') != expected['plan_blob']
                    or current.get('execution_plan_version') != str(plan['version'])
                    or current.get('execution_plan_sha256') != plan['plan_sha256']):
                raise PlanError('user pause post-consumption authority/plan execution changed')
            actual_input = skill_router._parse_metadata(_exact_object(root,successor,'CENTRAL/CODEX_INPUT.md'))
            if {k:v for k,v in actual_input.items() if k != 'status'} != {k:v for k,v in original_input.items() if k != 'status'}:
                raise PlanError('user pause post-consumption intent changed')
            if current.get('execution_plan_path'):
                if current['execution_plan_path'] != plan_path or blob(successor,plan_path) != expected['plan_blob']:
                    raise PlanError('user pause post-consumption execution occurred')
            elif current.get('status') != manifest['status'] or not current.get('execution_plan_terminal_reference'):
                raise PlanError('user pause plan transport disappeared before terminal')
            terminal_seen = terminal_seen or current.get('status') == manifest['status']
        ancestor = publication; seen = set()
        while ancestor != expected['original_lock_commit']:
            if ancestor in seen: raise PlanError('user pause cyclic original-lock ancestry')
            seen.add(ancestor)
            if (any(state(ancestor).get(k) != v for k,v in control_expected.items())
                    or blob(ancestor,'CENTRAL/CODEX_INPUT.md') != expected['input_blob']):
                raise PlanError('user pause original-lock authority changed')
            previous = parents(ancestor)
            if len(previous) != 1: raise PlanError('user pause disconnected original lock')
            ancestor = previous[0]
        pause = receipt['pause_main']; checkpoint = receipt.get('source_repair_checkpoint')
        # Main checkpoint parent is checked from raw headers, also in shallow CI.
        _exact_object(root, checkpoint, 'tools/execution_planner.py')
        checkpoint_headers = _git(root,'cat-file','-p',checkpoint).split('\n\n',1)[0]
        checkpoint_parents = re.findall(r'^parent ([a-f0-9]{40})$', checkpoint_headers,re.M)
        if (checkpoint_parents != [pause] or record.get('main_checkpoint') != checkpoint
                or consumed_state.get('blocked_terminalization_repair_checkpoint') != checkpoint
                or set(record.get('changed_main_paths', [])) != paths
                or set(_git(root,'diff','--name-only',pause,checkpoint).splitlines()) != paths):
            raise PlanError('user pause source repair checkpoint scope mismatch')
        transport = {'CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json',
            'CENTRAL/CURRENT_STATUS.md','CENTRAL/ARCHITECTURE_REVIEW_STATE.json',
            'RESULTS/'+task+'.json', 'RESULTS/'+task+'.md'}
        original = at(pause,'RESULTS/'+task+'.json')
        extra_paths=set(); successor={}; lineage_checkpoint=None; carried_baseline=None; check_predecessors={}
        lineage=receipt.get('lineage_projection_repair')
        if lineage is not None:
            extra_paths={'tools/model_lifecycle_audit.py','tests/test_model_version_audit.py',
                         'tools/execution_planner.py','tests/test_execution_planner.py'}
            extra_path='DATA/Download/'+task+'/blocked-terminal-lineage-projection-repair-authorization.json'
            pub=lineage['grant_publication_commit']; claim=lineage['grant_consumption_commit']; seal=lineage['completion_commit']
            authorization=at(pub,extra_path); claimed=at(claim,extra_path); sealed_grant=at(seal,extra_path)
            permit=authorization.get('one_time_bounded_repair',{}); consumed_record=claimed.get('consumption',{})
            completion=sealed_grant.get('completion',{}); activation=consumed_record.get('expected_dispatch_head')
            carried_baseline=authorization.get('exact_existing_baseline_authorization')
            if (lineage.get('grant_path') != extra_path or lineage.get('prior_main') != checkpoint
                    or authorization.get('schema_version') != 1
                    or authorization.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_LINEAGE_PROJECTION_REPAIR'
                    or not authorization.get('authorization_id') or authorization.get('blocked_status_required') is not True
                    or authorization.get('consumption') != {'count':0}
                    or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                    or permit['max_consumptions'] != 1 or set(permit.get('allowed_main_paths',[])) != extra_paths
                    or len(permit['allowed_main_paths']) != 4
                    or any(authorization.get(k) != v for k,v in {
                        'task_id':task,'current_input_blob':expected['input_blob'],'original_lock_commit':expected['original_lock_commit'],
                        'executor_thread_id':expected['executor_thread_id'],'current_main_head':checkpoint,
                        'prior_terminalization_repair_checkpoint':checkpoint,'pause_main':pause,
                        'pause_plan_version':plan['version'],'pause_plan_blob':expected['plan_blob'],
                        'pause_plan_sha256':expected['plan_sha256']}.items())
                    or any(authorization.get('continuation',{}).get(k) is not True for k in
                        ('same_task','same_lock','same_writer','no_second_preflight','no_retry_reset','terminalize_blocked_only'))
                    or blob(pub,extra_path) != lineage['original_authorization_blob']
                    or parents(pub) != [authorization['expected_dispatch_head']]
                    or set(_git(root,'diff','--name-only',authorization['expected_dispatch_head'],pub).splitlines()) != {extra_path}
                    or state(pub) != state(authorization['expected_dispatch_head'])
                    or state(pub).get('executor_status') != 'PENDING'
                    or state(pub).get('executor_checkpoint') != 'USER_PAUSE_PLAN_V62'
                    or parents(activation) != [pub]
                    or set(_git(root,'diff','--name-only',pub,activation).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md'}
                    or state(activation).get('executor_status') != 'ACTIVE'
                    or state(activation).get('blocked_terminal_lineage_repair_grant_blob') != lineage['original_authorization_blob']
                    or state(activation).get('blocked_terminal_lineage_repair_grant_consumed') != 'false'):
                raise PlanError('user pause additive lineage authority mismatch')
            activation_updates={'executor_status','executor_note','executor_checkpoint',
                'blocked_terminal_lineage_repair_grant','blocked_terminal_lineage_repair_grant_blob',
                'blocked_terminal_lineage_repair_authorization_id','blocked_terminal_lineage_repair_grant_consumed',
                'blocked_terminal_lineage_repair_prior_main','blocked_terminal_lineage_repair_grant_publication_commit'}
            if {k:v for k,v in state(activation).items() if k not in activation_updates} != {k:v for k,v in state(pub).items() if k not in activation_updates}:
                raise PlanError('user pause additive activation rewrote unrelated authority')
            initial_updates={'blocked_terminal_lineage_repair_grant_consumed','blocked_terminal_lineage_repair_grant_blob',
                'blocked_terminal_lineage_repair_original_authorization_blob','blocked_terminal_lineage_repair_consumption_parent'}
            seal_updates={'blocked_terminal_lineage_repair_grant_blob','blocked_terminal_lineage_repair_checkpoint'}
            if (parents(claim) != [activation] or parents(seal) != [claim] or claim not in tail or seal not in tail
                    or set(_git(root,'diff','--name-only',activation,claim).splitlines()) != {extra_path,'CENTRAL/CODEX_JOB_STATE.md'}
                    or set(_git(root,'diff','--name-only',claim,seal).splitlines()) != {extra_path,'CENTRAL/CODEX_JOB_STATE.md'}
                    or {k:v for k,v in claimed.items() if k!='consumption'} != {k:v for k,v in authorization.items() if k!='consumption'}
                    or {k:v for k,v in sealed_grant.items() if k!='completion'} != claimed
                    or type(consumed_record.get('count')) is not int or consumed_record['count'] != 1
                    or consumed_record.get('original_authorization_blob') != lineage['original_authorization_blob']
                    or consumed_record.get('prior_main') != checkpoint
                    or blob(claim,extra_path) != lineage['consumed_grant_blob']
                    or blob(seal,extra_path) != lineage['sealed_grant_blob']
                    or state(claim).get('blocked_terminal_lineage_repair_grant_consumed') != 'true'
                    or state(claim).get('blocked_terminal_lineage_repair_grant_blob') != lineage['consumed_grant_blob']
                    or state(seal).get('blocked_terminal_lineage_repair_grant_blob') != lineage['sealed_grant_blob']
                    or {k:v for k,v in state(claim).items() if k not in initial_updates} != {k:v for k,v in state(activation).items() if k not in initial_updates}
                    or {k:v for k,v in state(seal).items() if k not in seal_updates} != {k:v for k,v in state(claim).items() if k not in seal_updates}):
                raise PlanError('user pause additive one-use consumption mismatch')
            lineage_checkpoint=lineage['source_repair_checkpoint']; successor=completion.get('source_after_git_blobs',{})
            _exact_object(root,lineage_checkpoint,'tools/execution_planner.py')
            headers=_git(root,'cat-file','-p',lineage_checkpoint).split('\n\n',1)[0]
            before=consumed_record.get('source_before_git_blobs',{})
            if (re.findall(r'^parent ([a-f0-9]{40})$',headers,re.M) != [checkpoint]
                    or completion.get('main_checkpoint') != lineage_checkpoint
                    or state(seal).get('blocked_terminal_lineage_repair_checkpoint') != lineage_checkpoint
                    or set(completion.get('changed_main_paths',[])) != extra_paths
                    or len(completion['changed_main_paths']) != 4
                    or set(_git(root,'diff','--name-only',checkpoint,lineage_checkpoint).splitlines()) != extra_paths
                    or set(before) != extra_paths or set(successor) != extra_paths
                    or any(blob(checkpoint,p) != before[p] or blob(lineage_checkpoint,p) != successor[p] for p in extra_paths)
                    or type(completion.get('focused_tests_exit_code')) is not int or completion['focused_tests_exit_code'] != 0):
                raise PlanError('user pause additive source checkpoint mismatch')
            check_predecessors={p:hashlib.sha256(subprocess.check_output(['git','cat-file','blob',before[p]],cwd=root)
                                               .replace(b'\r\n',b'\n')).hexdigest() for p in extra_paths}
            events=original.get('model_lifecycle',{}).get('events',[])
            matching=[e for e in events if e.get('event_id')==task+'::JOB4_EXACT_W14_BASELINE_ADOPTED'
                      and e.get('event_type')=='BASELINE_CHANGED']
            if (not isinstance(carried_baseline,dict) or carried_baseline.get('approved') is not True
                    or original.get('model_lifecycle_terminal_scope',{}).get('research_baseline_authorizations') != [carried_baseline]
                    or metadata.get('research_baseline_authorizations') != [carried_baseline]
                    or len(matching)!=1 or matching[0].get('candidate_id') != carried_baseline.get('candidate_id')
                    or matching[0].get('baseline_authorization_evidence') != carried_baseline.get('decision_evidence')):
                raise PlanError('user pause existing baseline authorization was missing/changed')
        caller_paths=set(); caller_checkpoint=None
        caller=receipt.get('thin_caller_repair')
        if caller:
            if not lineage: raise PlanError('user pause caller repair needs sealed predecessor')
            caller_path='DATA/Download/'+task+'/blocked-terminal-thin-caller-repair-authorization.json'
            caller_paths={'tools/model_version_audit.py','tools/skill_router.py','tools/execution_planner.py',
                'tests/test_model_version_audit.py','tests/test_workflow_skill_integration_v2.py','tests/test_execution_planner.py'}
            if caller.get('grant_path') != caller_path: raise PlanError('user pause caller grant path mismatch')
            pub=caller['grant_publication_commit']; claim=caller['grant_consumption_commit']; seal=caller['completion_commit']
            authorization=at(pub,caller_path);claimed=at(claim,caller_path);sealed=at(seal,caller_path)
            consumed_record=claimed.get('consumption',{});completion=sealed.get('completion',{})
            activation=consumed_record.get('expected_dispatch_head');prior=authorization.get('expected_dispatch_head')
            permit=authorization.get('one_time_bounded_repair',{})
            predecessor=at(prior,caller_path)
            if (authorization.get('schema_version') != 1 or authorization.get('revision') != 2
                    or authorization.get('kind') != 'USER_EXPLICIT_SAME_LOCK_BLOCKED_TERMINAL_THIN_CALLER_REPAIR'
                    or not authorization.get('authorization_id') or authorization.get('blocked_status_required') is not True
                    or authorization.get('consumption') != {'count':0}
                    or permit.get('authorized') is not True or type(permit.get('max_consumptions')) is not int
                    or permit['max_consumptions'] != 1 or set(permit.get('allowed_main_paths',[])) != caller_paths
                    or len(permit['allowed_main_paths']) != len(caller_paths)
                    or authorization.get('supersedes_unconsumed_blob') != blob(prior,caller_path)
                    or predecessor.get('consumption') != {'count':0}
                    or {k:v for k,v in predecessor.items() if k not in {'expected_dispatch_head','one_time_bounded_repair'}}
                       != {k:v for k,v in authorization.items() if k not in {'expected_dispatch_head','one_time_bounded_repair','revision','supersedes_unconsumed_blob'}}
                    or {k:v for k,v in predecessor.get('one_time_bounded_repair',{}).items() if k!='allowed_main_paths'}
                       != {k:v for k,v in permit.items() if k!='allowed_main_paths'}
                    or set(predecessor.get('one_time_bounded_repair',{}).get('allowed_main_paths',[]))
                       != caller_paths-{'tools/execution_planner.py','tests/test_execution_planner.py'}
                    or any(authorization.get(k) != v for k,v in {
                        'task_id':task,'current_input_blob':expected['input_blob'],'original_lock_commit':expected['original_lock_commit'],
                        'executor_thread_id':expected['executor_thread_id'],'prior_main':lineage_checkpoint,
                        'pause_plan_version':plan['version'],'pause_plan_blob':expected['plan_blob'],
                        'pause_plan_sha256':expected['plan_sha256'],'exact_existing_baseline_authorization':carried_baseline,
                        'predecessor_repairs':{'terminalization_checkpoint':checkpoint,'lineage_projection_checkpoint':lineage_checkpoint}}.items())
                    or any(authorization.get('continuation',{}).get(k) is not True for k in
                        ('same_task','same_lock','same_writer','no_second_preflight','no_retry_reset','terminalize_blocked_only'))
                    or caller.get('prior_main') != lineage_checkpoint
                    or blob(pub,caller_path) != caller['original_authorization_blob']
                    or parents(pub) != [prior] or state(pub) != state(prior)
                    or set(_git(root,'diff','--name-only',prior,pub).splitlines()) != {caller_path}
                    or state(pub).get('executor_status') != 'PENDING'
                    or state(pub).get('executor_checkpoint') != 'USER_PAUSE_PLAN_V62'
                    or parents(activation) != [pub]
                    or set(_git(root,'diff','--name-only',pub,activation).splitlines()) != {'CENTRAL/CODEX_JOB_STATE.md'}
                    or state(activation).get('executor_status') != 'ACTIVE'
                    or state(activation).get('blocked_terminal_thin_caller_repair_grant_consumed') != 'false'
                    or state(activation).get('blocked_terminal_thin_caller_repair_grant_blob') != caller['original_authorization_blob']):
                raise PlanError('user pause caller exact revised authority mismatch')
            activation_updates={'executor_status','executor_note','executor_checkpoint',
                'blocked_terminal_thin_caller_repair_grant_blob','blocked_terminal_thin_caller_repair_grant_publication_commit',
                'blocked_terminal_thin_caller_repair_superseded_unconsumed_blob'}
            initial_updates={'blocked_terminal_thin_caller_repair_grant_blob','blocked_terminal_thin_caller_repair_grant_consumed',
                'blocked_terminal_thin_caller_repair_original_authorization_blob','blocked_terminal_thin_caller_repair_consumption_parent'}
            seal_updates={'blocked_terminal_thin_caller_repair_grant_blob','blocked_terminal_thin_caller_repair_checkpoint'}
            if ({k:v for k,v in state(activation).items() if k not in activation_updates}
                    != {k:v for k,v in state(pub).items() if k not in activation_updates}
                    or parents(claim) != [activation] or parents(seal) != [claim] or claim not in tail or seal not in tail
                    or set(_git(root,'diff','--name-only',activation,claim).splitlines()) != {caller_path,'CENTRAL/CODEX_JOB_STATE.md'}
                    or set(_git(root,'diff','--name-only',claim,seal).splitlines()) != {caller_path,'CENTRAL/CODEX_JOB_STATE.md'}
                    or {k:v for k,v in claimed.items() if k!='consumption'} != {k:v for k,v in authorization.items() if k!='consumption'}
                    or {k:v for k,v in sealed.items() if k!='completion'} != claimed
                    or type(consumed_record.get('count')) is not int or consumed_record['count'] != 1
                    or consumed_record.get('original_authorization_blob') != caller['original_authorization_blob']
                    or consumed_record.get('prior_main') != lineage_checkpoint
                    or blob(claim,caller_path) != caller['consumed_grant_blob'] or blob(seal,caller_path) != caller['sealed_grant_blob']
                    or state(claim).get('blocked_terminal_thin_caller_repair_grant_consumed') != 'true'
                    or state(claim).get('blocked_terminal_thin_caller_repair_grant_blob') != caller['consumed_grant_blob']
                    or state(claim).get('blocked_terminal_thin_caller_repair_original_authorization_blob') != caller['original_authorization_blob']
                    or state(claim).get('blocked_terminal_thin_caller_repair_consumption_parent') != activation
                    or state(seal).get('blocked_terminal_thin_caller_repair_grant_blob') != caller['sealed_grant_blob']
                    or {k:v for k,v in state(claim).items() if k not in initial_updates} != {k:v for k,v in state(activation).items() if k not in initial_updates}
                    or {k:v for k,v in state(seal).items() if k not in seal_updates} != {k:v for k,v in state(claim).items() if k not in seal_updates}):
                raise PlanError('user pause caller exact one-use consumption mismatch')
            # Revision 2 supersedes an unused grant, never a consumed grant that
            # was restored to count=0. Check every same-task historical snapshot.
            claim_seen=False; seal_seen=False
            for head in reversed(tail):
                claim_seen=claim_seen or head==claim;seal_seen=seal_seen or head==seal
                current=state(head)
                if current.get('task_id')!=task: continue
                if (not claim_seen and current.get('blocked_terminal_thin_caller_repair_grant_consumed')=='true'
                        or claim_seen and current.get('blocked_terminal_thin_caller_repair_grant_consumed')!='true'):
                    raise PlanError('user pause caller earlier consumed state or reset')
                exists=bool(_git(root,'ls-tree','--name-only',head,'--',caller_path))
                if exists:
                    count=at(head,caller_path).get('consumption',{}).get('count')
                    if type(count) is not int or count!=(1 if claim_seen else 0):
                        raise PlanError('user pause caller earlier consumption or reset')
                    if seal_seen and blob(head,caller_path)!=caller['sealed_grant_blob']:
                        raise PlanError('user pause caller sealed consumption changed')
                elif claim_seen:
                    reference=current.get('blocked_terminal_thin_caller_repair_terminal_reference','')
                    match=re.fullmatch(r'([a-f0-9]{40}):RESULTS/'+re.escape(task)+r'\.json#user_pause_blocked\.thin_caller_repair',reference)
                    terminal_input=skill_router._parse_metadata(_exact_object(root,head,'CENTRAL/CODEX_INPUT.md'))
                    if (current.get('status')!=manifest['status'] or terminal_input.get('status')!=manifest['status']
                            or not seal_seen or not match or at(match[1],'RESULTS/'+task+'.json')!=manifest):
                        raise PlanError('user pause caller consumed transport disappeared before terminal')
            # A later caller grant may never reset the already sealed lineage grant.
            for sealed_head,prefix in ((lineage['completion_commit'],'blocked_terminal_lineage_repair_'),
                                       (seal,'blocked_terminal_thin_caller_repair_')):
                pins={k:v for k,v in state(sealed_head).items() if k.startswith(prefix) and k!='%sgrant'%prefix}
                after_seal=False
                for head in reversed(tail):
                    after_seal=after_seal or head==sealed_head
                    current=state(head)
                    if after_seal and current.get('task_id')==task and any(current.get(k)!=v for k,v in pins.items()):
                        raise PlanError('user pause caller reset sealed predecessor consumption')
            caller_checkpoint=caller['source_repair_checkpoint'];before=consumed_record.get('source_before_git_blobs',{})
            after_caller=completion.get('source_after_git_blobs',{})
            _exact_object(root,caller_checkpoint,'tools/execution_planner.py')
            headers=_git(root,'cat-file','-p',caller_checkpoint).split('\n\n',1)[0]
            if (re.findall(r'^parent ([a-f0-9]{40})$',headers,re.M) != [lineage_checkpoint]
                    or completion.get('main_checkpoint') != caller_checkpoint
                    or state(seal).get('blocked_terminal_thin_caller_repair_checkpoint') != caller_checkpoint
                    or set(completion.get('changed_main_paths',[])) != caller_paths
                    or len(completion['changed_main_paths']) != len(caller_paths)
                    or set(_git(root,'diff','--name-only',lineage_checkpoint,caller_checkpoint).splitlines()) != caller_paths
                    or set(before)!=caller_paths or set(after_caller)!=caller_paths
                    or any(blob(lineage_checkpoint,p)!=before[p] or blob(caller_checkpoint,p)!=after_caller[p] for p in caller_paths)
                    or type(completion.get('focused_tests_exit_code')) is not int or completion['focused_tests_exit_code']!=0):
                raise PlanError('user pause caller exact source checkpoint mismatch')
            successor.update(after_caller)
            for p in caller_paths:
                check_predecessors.setdefault(p,hashlib.sha256(subprocess.check_output(['git','cat-file','blob',before[p]],cwd=root)
                    .replace(b'\r\n',b'\n')).hexdigest())
        sparse_paths=set(); sparse_checkpoint=None; sparse_authorization=None
        if receipt.get('sparse_recovery_repair'):
            if not caller: raise PlanError('user pause sparse recovery needs sealed caller predecessor')
            sparse_paths,sparse_checkpoint,sparse_after,sparse_before,sparse_authorization = _verify_pause_sparse_repair(
                root,manifest,receipt,expected,plan,tail)
            successor.update(sparse_after)
            for p in sparse_paths:
                check_predecessors.setdefault(p,hashlib.sha256(subprocess.check_output(['git','cat-file','blob',sparse_before[p]],cwd=root)
                    .replace(b'\r\n',b'\n')).hexdigest())
        umbrella_paths=set();umbrella_base=None;umbrella_authorization=None
        if receipt.get('closure_umbrella'):
            if not sparse_checkpoint:raise PlanError('user pause closure umbrella needs exact sparse predecessor')
            umbrella_paths,umbrella_base,umbrella_checkpoint,umbrella_after,umbrella_before,umbrella_authorization = _verify_pause_closure_umbrella(
                root,manifest,receipt,expected,plan,tail,transport)
            successor.update(umbrella_after)
            for p,before_blob in umbrella_before.items():
                check_predecessors.setdefault(p,hashlib.sha256(subprocess.check_output(['git','cat-file','blob',before_blob],cwd=root)
                    .replace(b'\r\n',b'\n')).hexdigest())
        main = _git(root,'rev-parse','HEAD'); seen = set();umbrella_window=bool(umbrella_paths)
        while main != checkpoint:
            if main in seen: raise PlanError('user pause cyclic main ancestry')
            seen.add(main); _exact_object(root,main,'tools/execution_planner.py')
            headers = _git(root,'cat-file','-p',main).split('\n\n',1)[0]
            previous = re.findall(r'^parent ([a-f0-9]{40})$',headers,re.M)
            if len(previous) != 1: raise PlanError('user pause repair is not on current main lineage')
            if main==umbrella_base:umbrella_window=False
            allowed = sparse_paths if main == sparse_checkpoint else caller_paths if main == caller_checkpoint else extra_paths if main == lineage_checkpoint else transport|umbrella_paths if umbrella_window else transport
            if set(_git(root,'diff','--name-only',previous[0],main).splitlines())-allowed:
                raise PlanError('user pause post-checkpoint canonical mutation')
            main = previous[0]
        before = record.get('source_before_git_blobs', {}); after = record.get('source_after_git_blobs', {})
        if (set(before) != paths or set(after) != paths
                or any(blob(pause,p) != before[p] or blob(checkpoint,p) != after[p] for p in paths)):
            raise PlanError('user pause source repair before/after mismatch')
        changed = set(_git(root,'diff','--name-only',pause,'--').splitlines())
        changed.update(_git(root,'ls-files','--others','--exclude-standard').splitlines())
        if changed-paths-extra_paths-caller_paths-sparse_paths-umbrella_paths-transport: raise PlanError('user pause extra post-pause canonical mutation')
        packaging = {'status','phase','current_execution_plan_reference'}
        additions = {'schema_version','executor_thread_id','authorized_input_blob','base_commit',
            'original_lock_commit','execution_plan','execution_plan_role',
            'final_execution_plan_publication','user_pause_blocked','terminal_path_review','skill_completion',
            'terminal_package_verification','terminal_verification_gate','terminal_status_sync_token',
            'task_changed_paths','unfinished_plan_units'}
        if (any(manifest.get(k) != v for k,v in original.items() if k not in packaging)
                or set(manifest)-set(original)-additions):
            raise PlanError('user pause scientific manifest substance changed')
        inventory = receipt.get('source_effect_inventory', {})
        required = set(_git(root,'diff','--name-only',expected['base_commit'],'--').splitlines())-transport
        if not inventory or required-set(inventory): raise PlanError('user pause source/effect inventory incomplete')
        for relative, pin in inventory.items():
            source = root/path_guard(relative)
            if any(p.is_symlink() for p in (source,*source.parents) if p == root or p.is_relative_to(root)):
                raise PlanError('user pause source/effect symlink drift')
            if source.is_file(): raw = source.read_bytes()
            elif _git(root,'ls-files','-v','--',relative).startswith('S '):
                raw = subprocess.check_output(['git','cat-file','blob','HEAD:'+relative],cwd=root)
            else: raise PlanError('user pause source/effect missing: '+relative)
            source_raw = raw
            if pin.get('hash_mode') == 'UTF8_LF': raw = raw.replace(b'\r\n',b'\n')
            elif pin.get('hash_mode') != 'RAW_BYTES': raise PlanError('user pause inventory hash mode missing')
            if hashlib.sha256(raw).hexdigest() != pin.get('sha256'):
                raise PlanError('user pause source/effect inventory stale: '+relative)
            approved_blobs={**after,**successor}
            if relative in paths|extra_paths|caller_paths|sparse_paths|umbrella_paths and _git(root,'rev-parse',':'+relative) != approved_blobs[relative]:
                raise PlanError('user pause repair source index differs from checkpoint')
            if relative in paths|extra_paths|caller_paths|sparse_paths|umbrella_paths:
                approved = subprocess.check_output(['git','cat-file','blob',approved_blobs[relative]],cwd=root)
                attributes = _git(root,'check-attr','filter','working-tree-encoding','--',relative).splitlines()
                if len(attributes) != 2 or any(x.rsplit(': ',1)[-1] not in {'unspecified','unset'} for x in attributes):
                    raise PlanError('user pause custom repair source transformation')
                if source_raw.replace(b'\r\n',b'\n') != approved.replace(b'\r\n',b'\n'):
                    raise PlanError('user pause physical repair source differs from checkpoint')
        return {'repair_paths': sorted(paths|extra_paths|caller_paths|sparse_paths|umbrella_paths), 'pause_main': pause, 'source_after_git_blobs': {**after,**successor},
                'sparse_recovery_authorization': sparse_authorization,
                'closure_umbrella_authorization': umbrella_authorization,
                'carried_baseline_authorization': carried_baseline,
                'check_source_predecessors': check_predecessors,
                'incomplete_units': incomplete, 'scientific_acceptance': False}
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError, OSError) as error:
        if isinstance(error, PlanError): raise
        raise PlanError('user pause proof unavailable/invalid: '+str(error)) from error


def _terminal_repair_metadata(root, manifest, metadata, plan, *, recovery_entries=None):
    """Merge two additive terminal receipts after their immutable Git proof passes."""
    fields={'terminal_repair_proof','terminal_repair_review'}
    if not fields.intersection(manifest):return metadata
    if not fields<=set(manifest) or manifest.get('status')!='BLOCKED':
        raise PlanError('terminal repair requires both BLOCKED receipts')
    from tools.job_controller import _decision_json
    root=Path(root);b=plan['binding'];receipt=manifest['terminal_repair_proof'];review=manifest['terminal_repair_review']
    def exact(c):
        if not re.fullmatch('[a-f0-9]{40}',c or ''):raise PlanError('terminal repair exact receipt commit missing')
        if subprocess.run(['git','cat-file','-e',c+'^{commit}'],cwd=root,capture_output=True).returncode:
            subprocess.run(['git','fetch','--no-tags','--depth=2','origin',c],cwd=root,check=True,capture_output=True)
        return c
    def at(c,p):
        exact(c)
        return _decision_json(_git(root,'show',c+':'+p))
    identity={'task_id':b['task_id'],'input_blob':b['input_blob'],'base_commit':b['base_commit'],
              'original_lock_commit':manifest.get('original_lock_commit')}
    if (not isinstance(receipt,dict) or set(receipt)!={'schema',*identity,'original_manifest_checkpoint','proof'}
            or receipt.get('schema')!='TERMINAL_REPAIR_PROOF_V1' or any(receipt.get(k)!=v for k,v in identity.items())
            or not re.fullmatch('[a-f0-9]{40}',identity['original_lock_commit'] or '')):
        raise PlanError('terminal repair receipt identity/schema mismatch')
    bootstrap={'first_bounded_repair_bootstrap_'+k for k in ('grant','authorization_id','grant_blob',
        'original_authorization_blob','grant_consumed','observed_main_head','pending_dispatch_head',
        'grant_publication_commit','checkpoint','consumption_parent','consumption_commit')}
    keys={'dispatch_lock_commit'}
    keys|={'bounded_repair_'+k for k in ('grant','authorization_id','grant_blob','original_authorization_blob',
        'grant_consumed','grant_publication_commit','consumption_commit','prior_authorization_commit',
        'previous_proof','terminal_recovery_commit','first_bootstrap')}
    def valid_proof(value, *, previous=False):
        if not isinstance(value,dict) or set(value)-keys-bootstrap:
            raise PlanError('terminal repair unknown proof key')
        if value.get('dispatch_lock_commit')!=identity['original_lock_commit']:
            raise PlanError('terminal repair foreign original lock')
        nested=value.get('bounded_repair_first_bootstrap')
        if nested is not None and (not isinstance(nested,dict) or set(nested)-bootstrap):
            raise PlanError('terminal repair unknown bootstrap key')
        old=value.get('bounded_repair_previous_proof')
        if old is not None:
            if previous:raise PlanError('terminal repair nested previous proof')
            valid_proof(old,previous=True)
    proof=receipt['proof'];valid_proof(proof)
    if any(k in metadata and metadata[k]!=v for k,v in proof.items()):
        raise PlanError('terminal repair conflicting metadata proof')
    publication=proof.get('bounded_repair_grant_publication_commit');path=path_guard(proof.get('bounded_repair_grant'))
    grant=at(publication,path);checkpoint=receipt['original_manifest_checkpoint']
    if (checkpoint!=grant.get('observed_main_head') or 'terminal_recovery_umbrella' not in grant
            or any(grant.get(k)!=v for k,v in {'task_id':b['task_id'],'current_input_blob':b['input_blob'],
                'running_main_base':b['base_commit'],'original_lock_commit':identity['original_lock_commit']}.items())):
        raise PlanError('terminal repair original checkpoint/grant mismatch')
    packaging_path='DATA/Download/'+b['task_id']+'/terminal-repair-lineage-review-packaging-authorization.json'
    packaging=at(grant['expected_dispatch_head'],packaging_path)
    original_path='RESULTS/'+b['task_id']+'.json'
    original=at(checkpoint,original_path)
    if (packaging.get('observed_main_head')!=checkpoint
            or any(packaging.get(k)!=grant.get(k) for k in ('task_id','current_input_blob','running_main_base',
                'original_lock_commit','executor_thread_id','execution_checkout','target_repo','preserve_job'))
            or packaging.get('terminal_packaging_after_repair')!={'allowed_existing_plan_scope_paths':[original_path],
                'allowed_receipt_fields':['terminal_repair_proof','terminal_repair_review'],
                'original_terminal_path_review_must_remain_unchanged':True,
                'execution_plan_and_done_ledger_must_remain_unchanged':True,
                'active_job_contract_rewrite_for_transport_forbidden':True}
            or {k:v for k,v in manifest.items() if k not in fields}!=original
            or original.get('execution_plan')!=plan):
        raise PlanError('terminal repair changed sealed manifest/ledger or packaging authority')
    # Lifecycle truth and the report are the original closure package, never proof transport.
    originals={}
    for p in ('CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json',
              'CENTRAL/CURRENT_STATUS.md','CENTRAL/ARCHITECTURE_REVIEW_STATE.json',original['terminal_evidence']):
        raw=subprocess.check_output(['git','show',checkpoint+':'+p],cwd=root);originals[p]=raw.replace(b'\r\n',b'\n')
        physical=root/path_guard(p)
        if not physical.is_file() or physical.is_symlink() or physical.read_bytes().replace(b'\r\n',b'\n')!=raw.replace(b'\r\n',b'\n'):
            raise PlanError('terminal repair original lifecycle/report drift: '+p)
    tip=_git(root,'rev-parse','HEAD');seen=set()
    while tip!=checkpoint:
        if tip in seen:raise PlanError('terminal repair original main checkpoint not ancestor')
        seen.add(tip);exact(tip)
        value=at(tip,original_path)
        if ({k:v for k,v in value.items() if k not in fields}!=original
                or any(subprocess.check_output(['git','show',tip+':'+p],cwd=root).replace(b'\r\n',b'\n')!=raw for p,raw in originals.items())):
            raise PlanError('terminal repair historical lifecycle/manifest substance drift')
        parents=re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',tip).split('\n\n',1)[0],re.M)
        if len(parents)!=1:raise PlanError('terminal repair original main lineage merged/root')
        tip=parents[0]
    merged={**metadata,**proof};scope=_bounded_repair_scope(root,plan,merged,_recovery_entries=recovery_entries)
    old=proof['bounded_repair_previous_proof'];old_receipt=at(old['bounded_repair_consumption_commit'],old['bounded_repair_grant'])
    lineage=packaging.get('required_repair_lineage',{})
    boot=proof.get('bounded_repair_first_bootstrap',proof)
    if (lineage.get('first_bootstrap')!={'grant_publication_commit':boot['first_bounded_repair_bootstrap_grant_publication_commit'],
            'consumption_commit':boot['first_bounded_repair_bootstrap_consumption_commit'],
            'main_checkpoint':boot['first_bounded_repair_bootstrap_checkpoint'],
            'consumed_grant_blob':boot['first_bounded_repair_bootstrap_grant_blob']}
            or lineage.get('historical_certificate')!={'grant_publication_commit':old['bounded_repair_grant_publication_commit'],
                'consumption_commit':old['bounded_repair_consumption_commit'],
                'main_checkpoint':old_receipt['consumption']['main_checkpoint'],'consumed_grant_blob':old['bounded_repair_grant_blob']}):
        raise PlanError('terminal repair historical lineage differs from packaging authority')
    sealed=plan['ledger']['units'].get('BLOCKER_TERMINAL_PATH_REVIEW',{})
    expected_review={'schema','task_id','input_blob','base_commit','original_lock_commit','sealed_review_unit_id',
        'sealed_review_output_fingerprint','plan_sha256','proof_sha256','reviewed_main_sha','native_runtime',
        'read_only','result','unresolved_findings','source_bindings'}
    if (not isinstance(review,dict) or set(review)!=expected_review or review.get('schema')!='TERMINAL_REPAIR_REVIEW_V1'
            or any(review.get(k)!=v for k,v in identity.items())
            or review.get('sealed_review_unit_id')!='BLOCKER_TERMINAL_PATH_REVIEW' or sealed.get('state')!='DONE'
            or sealed.get('output_fingerprint')!=digest(sealed.get('outputs'))
            or review.get('sealed_review_output_fingerprint')!=sealed.get('output_fingerprint')
            or review.get('plan_sha256')!=plan['plan_sha256'] or review.get('proof_sha256')!=digest(proof)
            or review.get('read_only') is not True or review.get('result')!='PASS'
            or type(review.get('unresolved_findings')) is not int or review['unresolved_findings']!=0):
        raise PlanError('terminal repair additive review identity/result mismatch')
    native=review['native_runtime']
    if (not isinstance(native,dict) or native.get('source')!='NATIVE_TURN_CONTEXT'
            or (native.get('model'),native.get('reasoning'))!=('gpt-6.1-sol','xhigh')
            or not native.get('turn_id') or not native.get('thread_id') or native['thread_id']==b['executor_thread_id']
            or native.get('parent_thread_id')!=b['executor_thread_id'] or not native.get('agent_path')):
        raise PlanError('terminal repair independent native review missing')
    reviewed=review['reviewed_main_sha']
    if not re.fullmatch('[a-f0-9]{40}',reviewed or ''):raise PlanError('terminal repair reviewed SHA missing')
    tip=_git(root,'rev-parse','HEAD');seen=set()
    while tip!=reviewed:
        if tip in seen:raise PlanError('terminal repair reviewed SHA not ancestor')
        seen.add(tip);exact(tip)
        parents=re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',tip).split('\n\n',1)[0],re.M)
        if len(parents)!=1 or set(_git(root,'diff','--name-only',exact(parents[0]),tip).splitlines())-{original_path,'CENTRAL/ARCHITECTURE_REVIEW_STATE.json'}:
            raise PlanError('terminal repair stale review/source mutation')
        tip=parents[0]
    bindings=review['source_bindings']
    if not isinstance(bindings,dict) or set(bindings)!=scope:raise PlanError('terminal repair review source coverage mismatch')
    for p,pin in bindings.items():
        raw=subprocess.check_output(['git','show',reviewed+':'+path_guard(p)],cwd=root)
        if pin!={'hash_mode':'UTF8_LF','sha256':hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()}:
            raise PlanError('terminal repair stale/forged source review')
        source=root/p
        if not source.exists() and recovery_entries is not None:
            expected=_git(root,'rev-parse',reviewed+':'+p)
            if recovery_entries.get(p) not in {('100644',expected),('100755',expected)} or _git(root,'rev-parse','HEAD:'+p)!=expected:
                raise PlanError('terminal repair recovery review is not HEAD/index identical')
            continue
        if source.read_bytes().replace(b'\r\n',b'\n')!=raw.replace(b'\r\n',b'\n'):
            raise PlanError('terminal repair reviewed physical source drift')
    return merged


def _verify_package_structure(root, manifest, metadata, *, recovery_entries=None):
    """Shared authority/source/scope checks; no material or terminal PASS verdict."""
    metadata = {**metadata, 'input_blob': metadata.get('input_blob') or manifest['authorized_input_blob']}
    plan = resolve_task_plan(root, manifest, metadata)
    receipt_package=manifest
    if manifest.get('status')!='BLOCKED' and metadata.get('terminal_status',metadata.get('status'))=='BLOCKED':
        pointer=load_task_manifest(Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json')
        receipt_package=load_task_manifest(Path(root)/pointer['terminal_manifest'])
    metadata=_terminal_repair_metadata(root,receipt_package,metadata,plan,recovery_entries=recovery_entries)
    compiled = compiled_metadata(metadata, plan, root=root)
    plan_blob = metadata.get('execution_plan_blob')
    if not re.fullmatch('[0-9a-f]{40}', plan_blob or ''):
        raise PlanError('terminal plan must bind its exact published control-plane blob')
    if 'current_execution_plan_reference' not in manifest and json.loads(_git(root, 'cat-file', 'blob', plan_blob)) != plan:
        raise PlanError('terminal plan differs from durable control-plane ledger')
    legacy_text_bindings = {}
    pause_package = manifest
    # Router selection projects a reference-only RUNNING view of the same frozen
    # ledger. It may consume the verified terminal owner, never invent a pause.
    terminal_status = metadata.get('terminal_status', metadata.get('status'))
    if 'user_pause_blocked' not in manifest and terminal_status in {'BLOCKED','FAILED'}:
        pointer = load_task_manifest(Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json')
        candidate = load_task_manifest(Path(root)/pointer['terminal_manifest'])
        if (pointer.get('status') != terminal_status or candidate.get('status') != pointer['status']
                or candidate.get('task_id') != manifest.get('task_id')
                or candidate.get('authorized_input_blob') != manifest.get('authorized_input_blob')):
            raise PlanError('user pause terminal projection owner mismatch')
        pause_package = candidate
    pause = verify_user_pause_blocked(root, pause_package, metadata, plan) if 'user_pause_blocked' in pause_package else None
    # A verified one-use checker successor keeps the frozen plan's exact prior
    # source fingerprints; selected checks still execute with current sources.
    verify_derived_plan(root,plan,source_predecessors=pause.get('check_source_predecessors') if pause else None)
    repair_paths = (_bounded_repair_scope(root, plan, metadata, text_bindings=legacy_text_bindings,_recovery_entries=recovery_entries)
                    | _planner_bootstrap_repair_scope(root, plan['binding'], metadata, pause_successor=pause)
                    | (set(pause['repair_paths']) if pause else set()))
    compiled['scope_paths'] = ', '.join(sorted(set(plan['scope_paths']) | repair_paths))
    if manifest.get('status') == 'COMPLETE':
        for unit_id, record in plan['ledger']['units'].items():
            actual = record.get('native_runtime')
            profile = plan['units_by_id'][unit_id]['runtime']['effective_profile']
            expected = runtime_levels.routing_settings(root)['details'][profile]
            if (not isinstance(actual, dict) or actual.get('source') != 'NATIVE_TURN_CONTEXT'
                    or not actual.get('thread_id') or not actual.get('turn_id')
                    or (actual.get('model'), actual.get('reasoning')) != expected):
                raise PlanError('actual native unit runtime receipt missing/mismatched')
            verify_routed_activation(plan['units_by_id'][unit_id]['runtime'],actual,plan['binding']['executor_thread_id'])
            if actual['thread_id'] != plan['binding']['executor_thread_id']:
                row = plan['units_by_id'][unit_id]
                if (row['mutates'] or row['side_effects'] or not actual.get('agent_path')
                        or actual.get('parent_thread_id') != plan['binding']['executor_thread_id']
                        or actual.get('unit_id') != unit_id
                        or actual.get('unit_scope_sha256') != digest({k:v for k,v in row.items() if k not in {'runtime','skills'}})):
                    raise PlanError('actual native unit runtime child scope/parent mismatch')
        work_unit_router.audit_runtime_execution([r['runtime'] for r in plan['units']], plan['ledger']['units'], root)
    text = _git(root, 'cat-file', 'blob', metadata['input_blob']) + '\n'
    original = skill_router._parse_metadata(text)
    if original.get('intent_schema') != INTENT_SCHEMA: raise PlanError('thin intent not original input authority')
    intent = validate_intent({**original, 'input_blob': metadata['input_blob']}, extract_intent(text))
    if plan['binding']['intent_sha256'] != digest(intent): raise PlanError('plan intent hash mismatch')
    for field in ('goal', 'priorities', 'authority_envelope', 'reserved_decisions', 'hard_boundaries', 'dynamic_branches'):
        if plan[field] != intent[field]: raise PlanError('plan authority differs from original intent')
    if plan['terminal_plan']['acceptance'] != intent['acceptance']: raise PlanError('plan acceptance differs from intent')
    policy = _policy(root); action_owner = policy['action_owner_routing']
    implicit = list(action_owner['implicit_lifecycle_paths'])
    implicit += ['RESULTS/' + metadata['task_id'] + s for s in action_owner['generated_task_suffixes']]
    changed = _git(root, 'diff', '--name-only', plan['binding']['base_commit'], '--').splitlines()
    changed += _git(root, 'ls-files', '--others', '--exclude-standard').splitlines()
    if set(changed) - set(plan['scope_paths']) - set(implicit) - repair_paths: raise PlanError('undeclared actual mutation')
    return metadata,plan,compiled,legacy_text_bindings,repair_paths,changed,implicit


def committed_task_effect_paths(root, manifest, metadata, entries):
    """Prepare only receipted, HEAD-identical effects; full verification follows."""
    _,plan,compiled,bindings,repair_paths,_,_ = _verify_package_structure(root,manifest,metadata,recovery_entries=entries)
    if manifest.get('status')!='COMPLETE':
        if not manifest.get('terminal_repair_proof'):return compiled,[]
        for p in repair_paths:
            expected=_git(root,'rev-parse','HEAD:'+p)
            if entries.get(p) not in {('100644',expected),('100755',expected)}:
                raise PlanError('terminal repair recovery index differs from HEAD')
        return compiled,sorted(repair_paths)
    head={}
    for row in subprocess.check_output(['git','ls-tree','-r','-z','HEAD'],cwd=root).split(b'\0'):
        if not row:continue
        info,path=row.split(b'\t',1);mode,kind,blob=info.decode('ascii').split()
        head[path.decode('utf8')]=(mode,blob) if kind=='blob' else None
    files=set()
    for unit_id,record in plan['ledger']['units'].items():
        row=plan['units_by_id'][unit_id];effects=record.get('material_effects',{});identities=record.get('material_text_identities',{})
        if (set(effects)!=set(row['side_effects']) or not isinstance(identities,dict) or set(identities)-set(effects)
                or (effects and record.get('state')!='DONE')):
            raise PlanError('unreceipted/extra task recovery effects')
        for relative,expected in effects.items():
            path=Path(root)/path_guard(relative)
            if relative not in row['mutates'] or relative not in plan['scope_paths']:
                raise PlanError('task recovery effect outside exact unit scope')
            entry=entries.get(relative);bridge=bindings.get(unit_id,{}).get(relative,{})
            if expected=='ABSENT':
                if entry is not None or relative in head or path.exists() or path.is_symlink():
                    raise PlanError('absent task recovery effect has committed/physical drift')
                continue
            if (not re.fullmatch('[0-9a-f]{64}',expected or '') or entry is None or entry[0] not in {'100644','100755'}
                    or entry!=head.get(relative) or path.is_symlink()):
                raise PlanError('task recovery effect missing or index differs from committed HEAD')
            raw=subprocess.check_output(['git','cat-file','blob',entry[1]],cwd=root)
            if not ExecutionLedger._effect_bytes_match(relative,expected,identities.get(relative),raw,bridge):
                raise PlanError('committed task recovery material output/side effect drift')
            if path.exists() and (not path.is_file() or not ExecutionLedger._effect_bytes_match(
                    relative,expected,identities.get(relative),path.read_bytes(),bridge)):
                raise PlanError('physical task recovery material output/side effect drift')
            files.add(relative)
    return compiled,sorted(files)


def _blocked_superseded_component_pins(plan, manifest):
    """Retain an exact failed R4 observation while checking its accepted repair."""
    component=manifest.get('r4_source_model_component_verification')
    if component is None:return {}
    task=plan['binding']['task_id'];uid='A_R4_SOURCE_ARCHITECTURE_REVIEW'
    try:
        evidence=component['evidence'];acceptance=manifest['r4_independent_source_acceptance']
        old=acceptance['original_review'];current=acceptance['actual_native_report']
        ledger=plan['ledger']['units'];producer=ledger['R4_BUILD_PORTFOLIO_BATCH'];reviewer=ledger[uid]
        paths={'CODE/research/job45_portfolio_batch.py','tests/test_job45_portfolio_batch.py',
               'RESULTS/'+task+'/r4-portfolio-batch-definition.json'}
        declared={u['unit_id']:u for u in plan['units']}
        if (component['status']!='SOURCE_FULL_ARCHITECTURE_COMPONENT_PASS_INDEPENDENT_REVIEW_REMAINS'
                or len(evidence)!=7 or len({p['path'] for p in evidence})!=7
                or manifest['r4_adapter_repair']['status']!='FIXED_INDEPENDENTLY_ACCEPTED'
                or manifest['r4_adapter_repair']['finding']!='R4_ADAPTER_STRING_REPO_FAILURE'
                or any(r.get('task_id')!=task or r.get('unit_id')!=uid or r.get('state')!='DONE' for r in (old,current))
                or old['result']['status']!='LOCAL_REPAIR'
                or not any(r.get('id')=='R4_ADAPTER_STRING_REPO_FAILURE' for r in old['result']['findings'])
                or current['result']['status']!='PASS' or current['result']['unresolved_findings']!=0
                or any(r.get('state')!='DONE' or digest(r['outputs'])!=r.get('output_fingerprint') for r in (producer,reviewer))
                or current['result']!=reviewer['outputs']['result']
                or uid not in declared or not paths<=set(declared['R4_BUILD_PORTFOLIO_BATCH']['mutates'])):
            raise PlanError('blocked sparse recovery superseded component identity mismatch')
        superseded={}
        for i,pin in enumerate(evidence):
            path=path_guard(pin['path']);before={k:v for k,v in pin.items() if k!='path'}
            after=current['result']['source_bindings'][path]
            raw_effect=producer['material_effects'].get(path)
            if (set(before)!={'hash_mode','sha256'} or before['hash_mode']!='UTF8_LF'
                    or not isinstance(before['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',before['sha256'])
                    or old['result']['source_bindings'].get(path)!=before
                    or after!=producer['material_text_identities'].get(path)
                    or set(after)!={'hash_mode','sha256'} or after['hash_mode']!='UTF8_LF'
                    or not isinstance(after['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',after['sha256'])
                    or not isinstance(raw_effect,str) or not re.fullmatch('[a-f0-9]{64}',raw_effect)):
                raise PlanError('blocked sparse recovery superseded component binding mismatch')
            if before!=after:superseded[('r4_source_model_component_verification','evidence',i)]=(pin,after,raw_effect)
        if {pin['path'] for pin,_,_ in superseded.values()}!=paths:
            raise PlanError('blocked sparse recovery superseded component scope mismatch')
        return superseded
    except (KeyError,TypeError,AttributeError) as error:
        raise PlanError('blocked sparse recovery malformed superseded component') from error


def _blocked_sparse_declarations(root, plan, metadata, manifest):
    """Project only grant-bound future effects and two sealed historical reads."""
    if manifest.get('status') not in {'BLOCKED','FAILED'} or manifest.get('task_id')!=plan['binding']['task_id']:
        raise PlanError('blocked sparse recovery exact terminal owner required')
    proof=verify_user_pause_blocked(root,manifest,metadata,plan)
    grant=proof.get('sparse_recovery_authorization')
    if not isinstance(grant,dict): raise PlanError('blocked sparse recovery sealed grant missing')
    units={u['unit_id']:u for u in plan['units']};ledger=plan['ledger']['units']
    unfinished=sorted(uid for uid in units if ledger.get(uid,{}).get('state')!='DONE')
    rows=grant.get('exact_unfinished_units',[])
    if (manifest.get('unfinished_plan_units')!=unfinished or len(rows)!=len(unfinished)
            or sorted(r['unit_id'] for r in rows)!=unfinished):
        raise PlanError('blocked sparse recovery unfinished unit set mismatch')
    future={}
    for row in rows:
        uid=row['unit_id'];u=units[uid];paths=set(u['mutates']+u['side_effects'])
        if u.get('output_path'):paths.add(u['output_path'])
        if set(row['declared_missing_paths'])!=paths or len(row['declared_missing_paths'])!=len(paths):
            raise PlanError('blocked sparse recovery undeclared unfinished effect')
        for path in paths:future.setdefault(path_guard(path),set()).add(uid)
    historical={};control_bindings=[];live=[]
    for kind,row in grant.get('exact_done_read_recovery',{}).items():
        uid=row['unit_id'];record=ledger.get(uid,{})
        if uid not in units or record.get('state')!='DONE' or row.get('ledger_state')!='DONE':
            raise PlanError('blocked sparse recovery historical unit is not DONE')
        output=record.get('outputs',{});result=output.get('result',{})
        if digest(output)!=record.get('output_fingerprint'):
            raise PlanError('blocked sparse recovery DONE output fingerprint mismatch')
        pins=[row['plan_execution_record']] if kind=='control_plane' else row['plan_execution_records']
        actual=[{'plan_version':r['plan_version'],'output_fingerprint':r['output_fingerprint']}
                for r in plan['ledger']['executions'] if r['unit_id']==uid]
        if actual!=pins or not pins or pins[-1]['output_fingerprint']!=record['output_fingerprint']:
            raise PlanError('blocked sparse recovery historical execution identity mismatch')
        if kind=='control_plane':
            if (set(row['allowed_paths'])!={'CENTRAL/CODEX_INPUT.md','CENTRAL/CODEX_JOB_STATE.md'}
                    or len(row['allowed_paths'])!=2 or result.get('git_source_bindings')!=row['git_source_bindings']
                    or len(row['git_source_bindings'])!=4):
                raise PlanError('blocked sparse recovery historical control bindings mismatch')
            for pin in row['git_source_bindings']:
                if pin['path'] not in row['allowed_paths'] or pin['hash_mode']!='UTF8_LF':
                    raise PlanError('blocked sparse recovery invalid control binding')
                _exact_object(root,pin['commit'],pin['path'])
                raw=subprocess.check_output(['git','cat-file','blob',pin['git_blob']],cwd=root)
                if (_git(root,'rev-parse',pin['commit']+':'+pin['path'])!=pin['git_blob']
                        or hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()!=pin['sha256']):
                    raise PlanError('blocked sparse recovery historical control Git drift')
            control_bindings=row['git_source_bindings'];paths=row['allowed_paths']
        elif kind=='historical_runtime':
            pins=row['allowed_historical_runtime_bindings'];live=row['required_live_counterparts']
            bindings=result.get('source_bindings',{})
            if (not row.get('binding_basis') or not result.get('binding_basis')
                    or len(pins)!=10 or len({r['path'] for r in pins})!=10 or len(live)!=7
                    or any(not r['path'].startswith('tools/.runtime/codex/'+plan['binding']['task_id']+'/') for r in pins)
                    or any(bindings.get(r['path'])!={k:v for k,v in r.items() if k!='path'} for r in pins+live)):
                raise PlanError('blocked sparse recovery historical runtime declarations mismatch')
            paths=[r['path'] for r in pins]
        else:raise PlanError('blocked sparse recovery unknown historical scope')
        for path in paths:
            path_guard(path)
            if path not in units[uid]['reads']+units[uid]['validates'] or path in historical:
                raise PlanError('blocked sparse recovery historical read declaration mismatch')
            historical[path]=uid
    review_regions=set();superseded={}
    umbrella=proof.get('closure_umbrella_authorization')
    if umbrella:
        rule=umbrella.get('exact_historical_review_rule',{});uid=rule.get('unit_id')
        row=grant.get('exact_done_read_recovery',{}).get('historical_runtime',{})
        pins=row.get('allowed_historical_runtime_bindings',[])
        if (uid!=row.get('unit_id') or rule.get('pin_count')!=10 or len(pins)!=10
                or set(rule.get('allowed_regions',[]))!={'execution_plan ledger output',
                    'actual_independent_reviews','actual_independent_review_history'}):
            raise PlanError('blocked umbrella historical review scope mismatch')
        current=manifest.get('actual_independent_reviews',{}).get(uid)
        history=manifest.get('actual_independent_review_history',{}).get(uid)
        if not isinstance(current,dict) or not isinstance(history,list) or not history:
            raise PlanError('blocked umbrella both sealed review sites required')
        regions=[(('actual_independent_reviews',uid,'actual_native_report','result'),current)]
        regions.extend((('actual_independent_review_history',uid,i,'actual_native_report','result'),r)
                       for i,r in enumerate(history))
        for pointer,carrier in regions:
            native=carrier.get('actual_native_report',{}) if isinstance(carrier,dict) else {}
            result=native.get('result',{});bindings=result.get('source_bindings',{})
            if (native.get('task_id')!=plan['binding']['task_id'] or native.get('unit_id')!=uid
                    or native.get('state')!='DONE' or not isinstance(bindings,dict)
                    or any(bindings.get(r['path'])!={k:v for k,v in r.items() if k!='path'} for r in pins)
                    or pointer[0]=='actual_independent_reviews' and result!=ledger[uid]['outputs']['result']):
                raise PlanError('blocked umbrella sealed native review binding mismatch')
            review_regions.add(pointer)
        superseded=_blocked_superseded_component_pins(plan,manifest)
    return future,historical,control_bindings,live,review_regions,superseded


def _historical_v62_control_rows(root, plan, owner, pointer, value, entries):
    """Read the four sealed control observations, without rewriting their owner."""
    expected_owner='RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/job4-closure.json'
    expected_pointer=('records',1,'independent_reviews','A_CLOSURE_CONTROL_PAIR','git_source_bindings')
    if owner!=expected_owner or pointer!=expected_pointer:
        return None
    binding=plan.get('binding',{})
    base='11d747697a2e78650f2ba59e278ecc99ae4d583c'
    pinned='53bb46e1445d4dbad07afe9273c239fd9f8a7ab6'
    if (binding.get('task_id')!='JOB4_5-V62-HELD-ROBUSTNESS-COMPLETION-20261008'
            or binding.get('input_blob')!='d3c229b021caa31f7a224ce2b999ed7ce785d110'
            or binding.get('base_commit')!=base or entries.get(owner)!=('100644',pinned)):
        raise PlanError('V62 historical control owner/task binding mismatch')
    raw=_exact_object(root,base,owner)
    if (_git(root,'rev-parse',base+':'+owner)!=pinned
            or _git(root,'rev-parse','HEAD:'+owner)!=pinned):
        raise PlanError('V62 historical control immutable owner changed')
    original=json.loads(raw)['records'][1]['independent_reviews']['A_CLOSURE_CONTROL_PAIR']['git_source_bindings']
    commits=['78057f3e8ae7a71cd3ce53d6df741503dcac9b69']*2+['8a5743d8bf2873f7b9d18b64aa5084300be26a29']*2
    paths=['CENTRAL/CODEX_INPUT.md','CENTRAL/CODEX_JOB_STATE.md']*2
    if (not isinstance(value,list) or len(value)!=4 or value!=original
            or any(not isinstance(row,dict) or set(row)!={'commit','path','git_blob','sha256','hash_mode'}
                or row['commit']!=commit or row['path']!=path or row['hash_mode']!='UTF8_LF'
                or not re.fullmatch('[a-f0-9]{40}',row['git_blob'])
                or not re.fullmatch('[a-f0-9]{64}',row['sha256'])
                for row,commit,path in zip(value,commits,paths))):
        raise PlanError('V62 historical control exact four declarations changed')
    # The ordinary historical verifier below still proves every commit, path,
    # blob, hash and mode. Only this exact immutable container has a legacy key.
    return [{**{k:v for k,v in row.items() if k!='commit'},'git_commit':row['commit']} for row in value]


def committed_dependency_paths(root, plan, metadata, entries, selected, *, terminal_manifest=None):
    """Compute read-only terminal closure from exact Git owners before validation.

    Recovery is not a mutation grant. Missing references, index substitution and
    changed hash-bound evidence fail; material effects keep their separate receipts.
    """
    from tools.job_controller import _decision_json
    verify_plan(plan)
    if metadata.get('task_id') != plan['binding']['task_id'] or set(selected) != set(plan['skills']):
        raise PlanError('dependency recovery task/Skill identity mismatch')
    root = Path(root).resolve(); pending = set(selected); seen = set(); bindings = {}; binding_owners={}
    administrative=None
    if any(k.startswith(ADMINISTRATIVE_CLOSURE_PROOF+'_') for k in metadata):
        authority=verify_administrative_closure_authority(root,plan,metadata)
        package_path='RESULTS/'+plan['binding']['task_id']+'.json'
        current_head=_git(root,'rev-parse','HEAD')
        if entries.get(package_path,(None,None))[1]!=_git(root,'rev-parse',current_head+':'+package_path):
            raise PlanError('administrative dependency canonical owner index changed')
        package=json.loads(_exact_object(root,current_head,package_path))
        disposition=package.get('administrative_closure',{})
        previous=json.loads(_exact_object(root,authority['grant']['observed_main_head'],package_path))
        if (package.get('status')!='COMPLETE' or package.get('task_id')!=plan['binding']['task_id']
                or package.get('execution_plan')!=plan or package.get('frozen_v62')!=previous['frozen_v62']
                or disposition.get('historical_limits')!=authority['grant']['historical_bindings'][:3]
                or any(disposition.get(k)!=v for k,v in authority['grant']['disposition'].items())
                or any(package.get('terminal_review_overlay_proof',{}).get(k)!=v for k,v in metadata.items() if k.startswith(ADMINISTRATIVE_CLOSURE_PROOF+'_'))):
            raise PlanError('administrative dependency closure canonical limited disposition changed')
        administrative=_AdministrativeHistoricalBindings(root,authority['grant']['historical_bindings'],entries)
    future={};sealed_reads={};control_bindings=[];live=[];origins={};review_regions=set();superseded={}
    if terminal_manifest is not None:
        future,sealed_reads,control_bindings,live,review_regions,superseded=_blocked_sparse_declarations(root,plan,metadata,terminal_manifest)
    terminal_owner='RESULTS/'+plan['binding']['task_id']+'.json'
    pending.update(p for p in entries if p=='.gitattributes' or p.endswith('/.gitattributes'))
    verified_git_bindings=set(); verified_commits=set(); foreign_archives={}; certified_archives=set();symbolic_owners={}
    provenance_manifest=provenance_task=None
    if 'SKILLS/validation/SKILL.md' in selected:
        from tools.model_reference_ownership_audit import MANIFEST,TASK_ID
        provenance_manifest,provenance_task=MANIFEST,TASK_ID
    for row in plan['units']:
        for path in row['reads']+row['validates']:
            pending.add(path);origins.setdefault(path,set()).add(('UNIT',row['unit_id']))
    model_reference_inputs = None
    for check in plan['checks']:
        pending.update(check['sources'])
        for path in check['sources']:origins.setdefault(path,set()).add(('CHECK',check['id']))
        for pattern in check.get('inputs', []):
            if pattern == '@model_reference_paths':
                if 'SKILLS/validation/SKILL.md' not in selected:
                    raise PlanError('model reference preparation requires selected Validation ownership')
                if model_reference_inputs is None:
                    from tools.model_reference_ownership_audit import sparse_paths
                    model_reference_inputs = (sparse_paths(root) if (root/'MODEL/LATEST_MODEL.md').is_file() else [])
                pending.update(p.lstrip('/') for p in model_reference_inputs)
                for p in model_reference_inputs:origins.setdefault(p.lstrip('/'),set()).add(('CHECK',check['id']))
                continue
            if pattern.startswith('@'): continue  # Other named projections remain Skill-owned.
            path_guard(pattern, pattern=True)
            pending.update(p for p in entries if skill_router.input_path_matches(p, pattern))
            if pattern in future or pattern in sealed_reads:
                pending.add(pattern);origins.setdefault(pattern,set()).add(('CHECK',check['id']))
    def prove_commit(commit):
        if commit not in verified_commits:
            available=subprocess.run(['git','cat-file','-e',commit+'^{commit}'],
                cwd=root,capture_output=True).returncode==0
            if not available and _git(root,'rev-parse','--is-shallow-repository')=='true':
                _git(root,'fetch','--no-tags','--depth=1','origin',commit)
            if _git(root,'cat-file','-t',commit)!='commit':
                raise PlanError('dependency recovery historical object is not a commit')
            verified_commits.add(commit)
    def checkout_bytes(relative,raw,expected):
        canonical=ExecutionLedger._canonical_text(Path(relative),raw)
        if canonical is None:return None
        fields=['filter','working-tree-encoding','text','eol','ident']
        cached=subprocess.check_output(['git','check-attr','--cached','-z',*fields,'--',relative],cwd=root).split(b'\0')
        actual=subprocess.check_output(['git','check-attr','-z',*fields,'--',relative],cwd=root).split(b'\0')
        if (cached!=actual or len(cached)!=16 or cached[-1]!=b''
                or not all(cached[i*3]==relative.encode('utf8') and cached[i*3+1]==field.encode() for i,field in enumerate(fields))
                or not all(cached[i] in {b'unspecified',b'unset'} for i in (2,5,14))):return None
        for autocrlf in ('false','true'):
            checkout=subprocess.check_output(['git','-c','core.autocrlf='+autocrlf,'-c','core.eol=lf',
                'cat-file','--filters','HEAD:'+relative],cwd=root,stderr=subprocess.PIPE)
            if (ExecutionLedger._canonical_text(Path(relative),checkout)==canonical
                    and hashlib.sha256(checkout).hexdigest()==expected):return checkout
        return None
    def preserved_owner(relative):
        base=plan['binding']['base_commit']
        if not isinstance(base,str) or not re.fullmatch('[a-f0-9]{40}',base):
            raise PlanError('dependency recovery malformed preservation base')
        prove_commit(base)
        entry=entries.get(relative)
        if (entry is None or entry[0] not in {'100644','100755'}
                or _git(root,'rev-parse','HEAD:'+relative)!=entry[1]
                or _git(root,'rev-parse',plan['binding']['base_commit']+':'+relative)!=entry[1]):
            raise PlanError('dependency recovery historical receipt owner not preserved from task base')
        raw=subprocess.check_output(['git','cat-file','blob',entry[1]],cwd=root)
        full=root/relative
        if full.exists() and (full.is_symlink() or not full.is_file()
                or (full.read_bytes()!=raw and (ExecutionLedger._canonical_text(Path(relative),raw) is None
                    or ExecutionLedger._canonical_text(Path(relative),full.read_bytes())!=ExecutionLedger._canonical_text(Path(relative),raw)))):
            raise PlanError('dependency recovery historical receipt physical drift')
        pending.add(relative)
        return raw
    def certified_declarations(owner,value,raw):
        if not isinstance(value,dict):return False
        task=value.get('task_id');unit_id=value.get('unit_id')
        if (not isinstance(task,str) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',task)
                or task==plan['binding']['task_id'] or not owner.startswith('RESULTS/'+task+'/')
                or not isinstance(unit_id,str) or not {'input_blob','base_commit'}<=set(value)
                or 'sources' not in value and not review_regions
                or 'sources' in value and not isinstance(value['sources'],list)):return False
        root_owner='RESULTS/'+task+'.json'
        if root_owner not in entries:return False
        if task not in foreign_archives:
            archive=_decision_json(preserved_owner(root_owner));old=archive.get('execution_plan')
            if (archive.get('task_id')!=task or archive.get('status')!='COMPLETE' or not isinstance(old,dict)):
                raise PlanError('dependency recovery malformed historical terminal owner')
            verify_plan(old)
            if (old['binding']['task_id']!=task or archive.get('input_blob')!=old['binding']['input_blob']
                    or archive.get('base_commit')!=old['binding']['base_commit']):
                raise PlanError('dependency recovery historical terminal identity mismatch')
            foreign_archives[task]=old
        old=foreign_archives[task];row=old['units_by_id'].get(unit_id);record=old['ledger']['units'].get(unit_id,{})
        if (row is None or record.get('state')!='DONE' or row.get('output_path')!=owner or owner not in row['side_effects']
                or owner not in row['mutates'] or value.get('input_blob')!=old['binding']['input_blob']
                or value.get('base_commit')!=old['binding']['base_commit']):
            raise PlanError('dependency recovery historical subreceipt identity mismatch')
        preserved_owner(owner)
        expected=record.get('material_effects',{}).get(owner)
        if not isinstance(expected,str) or not re.fullmatch('[a-f0-9]{64}',expected):
            raise PlanError('dependency recovery historical subreceipt material receipt missing')
        outputs=record.get('outputs',{})
        pins=[v for v in outputs.values() if isinstance(v,dict) and v.get('path')==owner] if isinstance(outputs,dict) else []
        if not isinstance(record.get('material_text_identities',{}),dict):
            raise PlanError('dependency recovery malformed historical text identities')
        identity=record.get('material_text_identities',{}).get(owner)
        mode=pins[0].get('hash_mode','RAW_BYTES') if len(pins)==1 else None
        pin_sha=pins[0].get('sha256') if len(pins)==1 else None
        lf_pin=(bool(review_regions) and mode=='UTF8_LF'
                and identity=={'hash_mode':'UTF8_LF','sha256':pin_sha})
        if (len(pins)!=1 or not isinstance(pin_sha,str) or not re.fullmatch('[a-f0-9]{64}',pin_sha)
                or pin_sha!=expected and not lf_pin
                or review_regions and mode not in {'RAW_BYTES','UTF8_LF'}):
            raise PlanError('dependency recovery historical subreceipt output binding mismatch')
        matched=ExecutionLedger._effect_bytes_match(owner,expected,identity,raw,{})
        if not matched and identity is None:
            checkout=checkout_bytes(owner,raw,expected)
            matched=checkout is not None and hashlib.sha256(checkout).hexdigest()==expected
        if not matched:raise PlanError('dependency recovery historical subreceipt hash mismatch')
        if 'sources' not in value:
            certified_archives.add(task)
            return True  # Exact preserved DONE effect; its fields describe that old execution.
        sources=value['sources']
        if (not isinstance(sources,list) or any(not isinstance(s,dict) or not {'path','sha256'}<=set(s) for s in sources)):
            raise PlanError('dependency recovery malformed historical source declarations: '+owner)
        paths=[]
        for source in sources:
            relative=source['path'];path_guard(relative);paths.append(relative)
            if (not isinstance(source['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',source['sha256'])
                    or not isinstance(source.get('hash_mode','RAW_BYTES'),str)
                    or source.get('hash_mode','RAW_BYTES') not in {'RAW_BYTES','UTF8_LF'}
                    or set(source)-{'path','sha256','hash_mode'}):
                raise PlanError('dependency recovery malformed historical source declaration: '+owner)
        if len(paths)!=len(set(paths)) or set(paths)!=set(row['reads']):
            raise PlanError('dependency recovery historical source declaration scope mismatch: '+owner)
        certified_archives.add(task)
        return True  # Preserves declarations only; no old source availability or current PASS.
    def certified_archive(owner,value):
        if not isinstance(value,dict):return False
        task=value.get('task_id')
        root_owner=re.fullmatch(r'RESULTS/([A-Za-z0-9][A-Za-z0-9_.-]*)\.json',owner)
        if (root_owner and value.get('status') in ('BLOCKED','FAILED')
                and isinstance(value.get('execution_plan'),dict) and root_owner[1]!=task):
            raise PlanError('dependency recovery historical unfinished owner identity mismatch')
        if (not isinstance(task,str) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',task)
                or task==plan['binding']['task_id'] or owner!='RESULTS/'+task+'.json'
                or value.get('status') not in ('COMPLETE','BLOCKED','FAILED')
                or not isinstance(value.get('execution_plan'),dict)):return False
        preserved_owner(owner)
        if value['status'] in {'BLOCKED','FAILED'}:
            # The preserved owner seals its own historical terminal certificate.
            # A later acquired base may already point to an intervening task.
            old=value['execution_plan'];verify_plan(old);binding=old['binding']
            unfinished=sorted(u['unit_id'] for u in old['units']
                if old['ledger']['units'].get(u['unit_id'],{}).get('state')!='DONE')
            role=value.get('execution_plan_role',{})
            path='TEMPORARY/'+task+'/execution-plan.json'
            if not isinstance(role,dict):
                raise PlanError('dependency recovery malformed historical unfinished terminal role')
            publications=[role[k] for k in ('publication_commit','source_publication') if k in role]
            commit=publications[0] if len(publications)==1 else None;blob=role.get('source_blob')
            legacy={'execution_plan_path':path,'execution_plan_blob':blob,'execution_plan_version':str(old['version']),
                'execution_plan_sha256':old['plan_sha256'],'execution_plan_dispatch_commit':commit}
            modern={'commit':commit,'blob':blob,'version':old['version'],'sha256':old['plan_sha256']}
            if (binding['task_id']!=task
                    or value.get('authorized_input_blob')!=binding['input_blob']
                    or value.get('base_commit')!=binding['base_commit']
                    or value.get('executor_thread_id')!=binding['executor_thread_id']
                    or not isinstance(value.get('original_lock_commit'),str)
                    or not re.fullmatch('[a-f0-9]{40}',value['original_lock_commit'])
                    or value.get('unfinished_plan_units')!=unfinished
                    or role.get('role')!='TERMINAL_CANONICAL_LEDGER' or role.get('active_authority') is not True
                    or value.get('final_execution_plan_publication') not in (legacy,modern)
                    or not isinstance(commit,str) or not re.fullmatch('[a-f0-9]{40}',commit)
                    or not isinstance(blob,str) or not re.fullmatch('[a-f0-9]{40}',blob)):
                raise PlanError('dependency recovery historical unfinished terminal certificate mismatch')
            published=_decision_json(_exact_object(root,commit,path))
            state=skill_router._parse_metadata(_exact_object(root,commit,'CENTRAL/CODEX_JOB_STATE.md'))
            lock=value['original_lock_commit']
            locked=skill_router._parse_metadata(_exact_object(root,lock,'CENTRAL/CODEX_JOB_STATE.md'))
            lock_parents=re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',lock),re.M)
            ready=skill_router._parse_metadata(_exact_object(root,lock_parents[0],'CENTRAL/CODEX_JOB_STATE.md')) if len(lock_parents)==1 else {}
            locked_authority={'status':'RUNNING','task_id':task,'running_input_blob':binding['input_blob'],
                'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id']}
            authority={'status':'RUNNING','task_id':task,'running_input_blob':binding['input_blob'],
                'running_main_base':binding['base_commit'],'executor_thread_id':binding['executor_thread_id'],
                'execution_plan_path':path,'execution_plan_blob':blob,
                'execution_plan_version':str(old['version']),'execution_plan_sha256':old['plan_sha256']}
            if (published!=old or _git(root,'rev-parse',commit+':'+path)!=blob
                    or _git(root,'rev-parse',commit+':CENTRAL/CODEX_INPUT.md')!=binding['input_blob']
                    or _git(root,'rev-parse',lock+':CENTRAL/CODEX_INPUT.md')!=binding['input_blob']
                    or ready.get('status')!='READY' or ready.get('task_id')!=task
                    or _git(root,'rev-parse',lock_parents[0]+':CENTRAL/CODEX_INPUT.md')!=binding['input_blob']
                    or any(locked.get(k)!=v for k,v in locked_authority.items())
                    or any(state.get(k)!=v for k,v in authority.items())):
                raise PlanError('dependency recovery historical unfinished plan publication mismatch')
            cursor=commit;visited=set()
            while cursor!=lock:
                if cursor in visited:
                    raise PlanError('dependency recovery historical original lock ancestry mismatch')
                visited.add(cursor);prove_commit(cursor)
                parents=re.findall(r'^parent ([a-f0-9]{40})$',_git(root,'cat-file','-p',cursor),re.M)
                if len(parents)!=1:
                    raise PlanError('dependency recovery historical original lock ancestry mismatch')
                cursor=parents[0]
                if subprocess.run(['git','cat-file','-e',cursor+'^{commit}'],cwd=root,capture_output=True).returncode:
                    # Recover a bounded control-history segment, not one network
                    # request per ledger publication in a shallow CI checkout.
                    _git(root,'fetch','--no-tags','--depth=64','origin',cursor)
            return True  # No old raw-source availability, current PASS or future-effect grant.
        if task in certified_archives:return True
        old=value['execution_plan'];verify_plan(old)
        for row in old['units']:
            receipt=row.get('output_path')
            if (not isinstance(receipt,str) or not receipt.startswith('RESULTS/'+task+'/')
                    or not receipt.endswith('.json') or receipt not in entries
                    or old['ledger']['units'].get(row['unit_id'],{}).get('state')!='DONE'):continue
            entry=entries[receipt]
            if entry[0] not in {'100644','100755'}:continue
            raw=subprocess.check_output(['git','cat-file','blob',entry[1]],cwd=root)
            observed=_decision_json(raw)
            if (isinstance(observed,dict) and observed.get('task_id')==task
                    and {'input_blob','base_commit','unit_id'}<=set(observed)
                    and (isinstance(observed.get('sources'),list) or review_regions and 'sources' not in observed)
                    and certified_declarations(receipt,observed,raw)):return True
        return False
    def certified_legacy_sources(owner,value,raw):
        if (not review_regions or not owner.startswith('DATA/derived/')
                or not owner.endswith('/research_execution_manifest.json') or not isinstance(value,dict)):
            return False
        task=value.get('task_id')
        if (not isinstance(task,str) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',task)
                or task==plan['binding']['task_id']):return False
        report='RESULTS/'+task+'.md'
        registry=_decision_json(preserved_owner('CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'))
        matches=[r for r in registry.get('questions',[]) if isinstance(r,dict)
            and task in r.get('established_by_tasks',[]) and owner in r.get('evidence_pointers',[])
            and report in r.get('evidence_pointers',[]) and r.get('hash_mode')=='UTF8_LF']
        if not matches:return False
        preserved_owner(owner);text=preserved_owner(report)
        if (not re.search(r'^task_id:\s*`'+re.escape(task)+r'`\s*$',text.decode('utf8'),re.M)
                or not re.search(r'^status:\s*`COMPLETE`\s*$',text.decode('utf8'),re.M)
                or not any(all(r.get('evidence_hashes',{}).get(p)==hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()
                    for p,b in ((owner,raw),(report,text))) for r in matches)):
            raise PlanError('dependency recovery legacy archive certificate mismatch')
        sources=value.get('source_files')
        if not isinstance(sources,dict) or not sources:raise PlanError('dependency recovery malformed legacy source declarations')
        for pin in sources.values():
            if (not isinstance(pin,dict) or set(pin) not in ({'path','sha256'},{'path','sha256','hash_mode'})
                    or not isinstance(pin.get('sha256'),str) or not re.fullmatch('[a-f0-9]{64}',pin['sha256'])
                    or pin.get('hash_mode','RAW_BYTES') not in {'RAW_BYTES','UTF8_LF'}):
                raise PlanError('dependency recovery malformed legacy source binding')
            path_guard(pin['path'])
        return True  # Registry/report certify the archive, never its old raw-source availability.
    def certified_checker_review(owner,value,raw):
        directory='DATA/derived/gov_model_lifecycle_reconcile_20260930/'
        task='GOV-MODEL-LIFECYCLE-RECONCILE-JOB3-JOB4-JOB45-20260930'
        if ('SKILLS/validation/SKILL.md' not in selected or owner!=directory+'independent_review.json'
                or not isinstance(value,dict) or value.get('task_id')!=task
                or task==plan['binding']['task_id'] or value.get('status')!='ACCEPTED_METADATA_RECONCILIATION'):return False
        preserved_owner(owner)
        terminal=_decision_json(preserved_owner(directory+'terminal_manifest.json'))
        if (not isinstance(terminal,dict) or not isinstance(terminal.get('verification'),dict)
                or not isinstance(terminal.get('semantic_review'),dict)):
            raise PlanError('dependency recovery malformed historical checker review owner')
        pin=terminal['verification'].get('independent_review');semantic=terminal['semantic_review']
        canonical=ExecutionLedger._canonical_text(Path(owner),raw)
        if (type(terminal.get('schema_version')) is not int or terminal['schema_version']!=1 or terminal.get('task_id')!=task or terminal.get('status')!='COMPLETE'
                or not isinstance(pin,dict) or set(pin)!={'path','sha256','hash_mode'} or pin.get('path')!=owner
                or pin.get('hash_mode')!='UTF8_LF' or canonical is None
                or pin.get('sha256')!=hashlib.sha256(canonical).hexdigest()
                or semantic.get('review_record_path')!=owner or semantic.get('review_record_sha256')!=pin['sha256']
                or semantic.get('hash_mode')!='UTF8_LF'):
            raise PlanError('dependency recovery historical checker review owner mismatch')
        pins=value.get('guard_source_pins')
        if not isinstance(pins,list) or not pins:raise PlanError('dependency recovery malformed historical checker declarations')
        paths=[]
        for pin in pins:
            if (not isinstance(pin,dict) or set(pin)!={'path','sha256','hash_mode'}
                    or not isinstance(pin['path'],str) or not pin['path'].startswith('tools/')
                    or Path(pin['path']).suffix not in {'.py','.ps1'}
                    or not isinstance(pin['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',pin['sha256'])
                    or not isinstance(pin['hash_mode'],str) or pin['hash_mode'] not in {'UTF8_LF','RAW_BYTES'}):
                raise PlanError('dependency recovery malformed historical checker declaration')
            path_guard(pin['path']);paths.append(pin['path'])
        if len(paths)!=len(set(paths)):raise PlanError('dependency recovery duplicate historical checker declarations')
        return True
    def local_carrier_inventory(relative,expected,mode):
        if relative in entries or not relative.startswith('DATA/derived/'):
            return False
        import csv,io
        matches=[]
        for parent in Path(relative).parents:
            if parent.as_posix() in {'DATA/derived','DATA','.'}:break
            inventory=(parent/'runtime_artifact_manifest.csv').as_posix()
            if inventory not in entries:continue
            entry=entries[inventory]
            if entry[0] not in {'100644','100755'} or _git(root,'rev-parse','HEAD:'+inventory)!=entry[1]:
                raise PlanError('dependency recovery local carrier inventory index mismatch')
            raw=subprocess.check_output(['git','cat-file','blob',entry[1]],cwd=root)
            reader=csv.DictReader(io.StringIO(raw.decode('utf8')))
            if reader.fieldnames!=['relative_path','sha256','size','status']:
                raise PlanError('dependency recovery malformed local carrier inventory')
            rows=[row for row in reader if row['relative_path']==relative]
            if len(rows)>1:raise PlanError('dependency recovery duplicate local carrier binding')
            if rows:matches.append((inventory,rows[0]))
        if not matches:return False
        if len(matches)!=1:raise PlanError('dependency recovery ambiguous local carrier inventory')
        inventory,row=matches[0]
        if (mode!='RAW_BYTES' or row['sha256']!=expected or
                row['status'] not in {'LOCAL_RUNTIME_CARRIER_PRESERVED_NOT_TRACKED','LOCAL_RUNTIME_DETAIL_PRESERVED_NOT_TRACKED'}
                or not isinstance(row['size'],str) or not re.fullmatch('[1-9][0-9]*',row['size']) or None in row):
            raise PlanError('dependency recovery local carrier inventory binding mismatch')
        full=root/relative
        if any(p.is_symlink() for p in (full,*full.parents) if p==root or p.is_relative_to(root)):
            raise PlanError('dependency recovery local carrier symbolic path')
        if full.exists():
            if not full.is_file() or full.stat().st_size!=int(row['size']) or hashlib.sha256(full.read_bytes()).hexdigest()!=expected:
                raise PlanError('dependency recovery local carrier physical drift')
        pending.add(inventory)
        return True  # Proves the committed local-only inventory, never raw availability.
    def add_binding(relative, expected, mode='RAW_BYTES', *, owner):
        if not isinstance(relative, str):
            raise PlanError('dependency recovery malformed evidence path')
        # Historical file inventories use owner-relative paths; canonical repo
        # roots remain literal and cannot fall back to a nested substitute.
        canonical_roots = ('CENTRAL/', 'MODEL/', 'DATA/', 'RESULTS/', 'HISTORY/',
                           'SKILLS/', 'TEMPORARY/', 'tools/', 'tests/', 'CODE/',
                           'docs/', '.codex/', '.superpowers/', '.github/')
        if '\\' in relative:
            normalized=relative.replace('\\','/');path_guard(normalized)
            candidate=(Path(owner).parent/normalized).as_posix();path_guard(candidate)
            if normalized.startswith(canonical_roots) or candidate not in entries:
                raise PlanError('dependency recovery invalid Windows owner-relative inventory')
            relative=normalized
        path_guard(relative)
        if not relative.startswith(canonical_roots):
            candidate = (Path(owner).parent/relative).as_posix()
            path_guard(candidate)
            if candidate != relative and candidate in entries:
                if relative in entries:
                    raise PlanError('dependency recovery ambiguous evidence owner')
                relative = candidate
        if (not isinstance(mode, str) or mode not in {'RAW_BYTES', 'UTF8_LF'}
                or not isinstance(expected, str) or not re.fullmatch('[a-f0-9]{64}', expected)):
            raise PlanError('dependency recovery malformed evidence binding')
        if local_carrier_inventory(relative,expected,mode):return
        bindings.setdefault(relative, set()).add((expected, mode)); pending.add(relative)
        origins.setdefault(relative,set()).add(('OWNER',owner))
        binding_owners.setdefault((relative,expected,mode),set()).add(owner)
    def references(value, *, owner, model=False, slot=None, record_task=None, slot_item=False,
                   candidate_commit=None, historical_source=False, provenance_owner=False, pointer=(), declarations=False, checker_review=False,legacy_sources=False):
        limited=administrative.match(owner,pointer,value) if administrative else None
        if limited:
            pending.add(limited['path']);origins.setdefault(limited['path'],set()).add(('OWNER',owner))
            if limited['status']=='UNVERIFIED':
                # Local reader projection only. Keep walking the declaration and
                # materializing owners/targets; do not add a verified hash proof.
                value={k:v for k,v in value.items() if k!='sha256'}
            else:
                value={k:v for k,v in limited.items() if k!='status'}
                historical_source=True
        legacy_controls=_historical_v62_control_rows(root,plan,owner,pointer,value,entries)
        if legacy_controls is not None:
            value=legacy_controls
            historical_source=True
        if owner==terminal_owner and pointer in superseded:
            before,current,raw_effect=superseded[pointer]
            if value!=before:raise PlanError('blocked sparse recovery superseded observation changed')
            add_binding(before['path'],current['sha256'],current['hash_mode'],owner=owner)
            add_binding(before['path'],raw_effect,'RAW_BYTES',owner=owner)
            return  # Historical observation only; current DONE bytes still must match.
        if (review_regions and owner=='RESULTS/'+plan['binding']['task_id']+'/job4-closure.json'
                and pointer==('post_change_acceptance','reviewed_before_integration')):
            receipt=plan['ledger']['units'].get('G_CLOSURE',{});pin=receipt.get('outputs',{}).get('result',{}).get('closure_evidence')
            pause=terminal_manifest.get('user_pause_blocked',{}).get('pause_main')
            if (receipt.get('state')!='DONE' or digest(receipt.get('outputs'))!=receipt.get('output_fingerprint')
                    or not isinstance(pin,dict) or pin.get('path')!=owner or pin.get('hash_mode')!='UTF8_LF'
                    or receipt.get('material_text_identities',{}).get(owner)!={k:v for k,v in pin.items() if k!='path'}
                    or not isinstance(pause,str) or not re.fullmatch('[a-f0-9]{40}',pause)):
                raise PlanError('blocked sparse recovery closure integration identity mismatch')
            original=_decision_json(_exact_object(root,pause,owner))
            if (_git(root,'rev-parse',pause+':'+owner)!=entries[owner][1]
                    or value!=original.get('post_change_acceptance',{}).get('reviewed_before_integration')
                    or not isinstance(value,dict) or set(value)!={'path','sha256','hash_mode'}
                    or value['path']!=owner or value['hash_mode']!='UTF8_LF'
                    or not isinstance(value['sha256'],str) or not re.fullmatch('[a-f0-9]{64}',value['sha256'])):
                raise PlanError('blocked sparse recovery closure pre-integration observation changed')
            add_binding(owner,pin['sha256'],'UTF8_LF',owner=owner)
            return  # Before-integration self observation; current integrated bytes remain checked.
        if (control_bindings and owner==terminal_owner and len(pointer)==7
                and pointer[:3]==('execution_plan','ledger','units')
                and pointer[3]==sealed_reads.get('CENTRAL/CODEX_INPUT.md')
                and pointer[4:]==('outputs','result','git_source_bindings')):
            if value!=control_bindings:raise PlanError('blocked sparse recovery control declarations changed')
            return  # All four immutable Git bindings were verified above.
        if (control_bindings and review_regions and
                owner=='RESULTS/'+plan['binding']['task_id']+'/job4-closure.json'
                and len(pointer)==5 and pointer[0]=='records' and isinstance(pointer[1],int)
                and pointer[2:]==('independent_reviews',sealed_reads.get('CENTRAL/CODEX_INPUT.md'),'git_source_bindings')):
            pause=terminal_manifest.get('user_pause_blocked',{}).get('pause_main')
            if (value!=control_bindings or not isinstance(pause,str)
                    or not re.fullmatch('[a-f0-9]{40}',pause)):
                raise PlanError('blocked sparse recovery sealed control carrier mismatch')
            _exact_object(root,pause,owner)
            if _git(root,'rev-parse',pause+':'+owner)!=entries[owner][1]:
                raise PlanError('blocked sparse recovery sealed control carrier changed')
            return  # Exact pause blob and the same four already verified bindings.
        if slot in {'matching_historical_sources','fresh_receipt_hashes'} or historical_source:
            required=({'path','sha256','git_commit','git_blob'}
                      if slot=='matching_historical_sources' or historical_source else {'path','sha256'})
            if ((slot_item and (not isinstance(value,dict) or not required<=set(value)))
                    or (not slot_item and (not isinstance(value,list)
                        or any(not isinstance(row,dict) or not required<=set(row) for row in value)))):
                raise PlanError('dependency recovery malformed historical reference container')
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                # Existing foreign transaction receipts explicitly retain an
                # ignored stdout observation; their canonical JSON is evidence,
                # while an untracked former runtime log cannot be recovered.
                if (slot=='fresh_receipt_hashes' and isinstance(record_task,str)
                        and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',record_task)
                        and record_task!=plan['binding']['task_id']
                        and owner.startswith('RESULTS/'+record_task+'/')
                        and isinstance(value['path'],str)
                        and value['path'].startswith('tools/.runtime/codex/'+record_task+'/')
                        and set(value)=={'path','sha256','hash_mode','historical_observation'}):
                    path_guard(value['path'])
                    if (value['hash_mode']!='RAW_BYTES' or not isinstance(value['sha256'],str)
                            or not re.fullmatch('[a-f0-9]{64}',value['sha256'])
                            or not isinstance(value['historical_observation'],str)
                            or not value['historical_observation'].strip()):
                        raise PlanError('dependency recovery malformed historical runtime observation')
                    return
                historical = slot == 'matching_historical_sources' or historical_source
                if historical or 'git_commit' in value or 'git_blob' in value:
                    relative=value['path']; commit=value.get('git_commit'); blob=value.get('git_blob')
                    expected=value['sha256']; mode=value.get('hash_mode','RAW_BYTES')
                    path_guard(relative)
                    if (not isinstance(commit,str) or not re.fullmatch('[a-f0-9]{40}',commit)
                            or not isinstance(blob,str) or not re.fullmatch('[a-f0-9]{40}',blob)
                            or not isinstance(expected,str) or not re.fullmatch('[a-f0-9]{64}',expected)
                            or not isinstance(mode,str) or mode not in {'RAW_BYTES','UTF8_LF'}):
                        raise PlanError('dependency recovery malformed historical Git binding')
                    identity=(relative,commit,blob,expected,mode)
                    if identity not in verified_git_bindings:
                        prove_commit(commit)
                        try:
                            actual=_git(root,'rev-parse',commit+':'+relative)
                            raw=subprocess.check_output(['git','cat-file','blob',blob],cwd=root,stderr=subprocess.PIPE)
                        except subprocess.CalledProcessError as error:
                            raise PlanError('dependency recovery missing historical Git object') from error
                        if actual!=blob:
                            raise PlanError('dependency recovery historical Git blob mismatch')
                        content=raw.replace(b'\r\n',b'\n') if mode=='UTF8_LF' else raw
                        if hashlib.sha256(content).hexdigest()!=expected:
                            raise PlanError('dependency recovery historical evidence hash mismatch')
                        verified_git_bindings.add(identity)
                if not historical:
                    add_binding(value['path'], value['sha256'], value.get('hash_mode', 'RAW_BYTES'), owner=owner)
            hashes = value.get('evidence_hashes')
            if isinstance(hashes, dict):
                for relative, expected in hashes.items():
                    mode = value.get('hash_mode', value.get('evidence_hash_mode', 'UTF8_LF'))
                    if isinstance(expected, dict):
                        if 'sha256' not in expected or set(expected) - {'sha256', 'hash_mode'}:
                            raise PlanError('dependency recovery malformed typed evidence binding')
                        mode = expected.get('hash_mode', mode)
                        expected = expected['sha256']
                    add_binding(relative, expected, mode, owner=owner)
            sources=value.get('source_bindings')
            if isinstance(sources,dict):
                for relative,pin in sources.items():
                    if relative not in future and relative not in sealed_reads:continue
                    sealed_runtime=(relative in sealed_reads and relative not in entries
                        and owner==terminal_owner and (pointer==('execution_plan','ledger','units',
                            sealed_reads[relative],'outputs','result') or pointer in review_regions))
                    if not sealed_runtime:
                        if not isinstance(pin,dict) or 'sha256' not in pin:
                            raise PlanError('blocked sparse recovery malformed current source binding')
                        add_binding(relative,pin['sha256'],pin.get('hash_mode','RAW_BYTES'),owner=owner)
            provenance=value.get('historical_provenance')
            if (model and len(pointer)==2 and pointer[0]=='candidates' and isinstance(pointer[1],int)
                    and re.fullmatch(r'MODEL/modules/[^/]+/V[1-9][0-9]*/MODULE_VERSION\.json',owner)
                    and value.get('research_role')=='HISTORICAL_RESEARCH_CANDIDATE'
                    and isinstance(provenance,dict) and isinstance(provenance.get('commit'),str)
                    and re.fullmatch('[a-f0-9]{40}',provenance['commit'])
                    and isinstance(provenance.get('task_id'),str)
                    and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',provenance['task_id'])
                    and provenance['task_id']!=plan['binding']['task_id']):
                prove_commit(provenance['commit']); candidate_commit=provenance['commit']
            fragment=(provenance_owner and len(pointer)==6 and pointer[0]=='snapshots'
                and pointer[2]=='candidate_entries' and pointer[4]=='removed'
                and all(isinstance(pointer[i],int) for i in (1,3,5))
                and set(value)=={'pointer','classification','value'}
                and value['classification']=='CODE_POINTER' and isinstance(value['pointer'],str)
                and re.fullmatch(r'/candidates/[0-9]+/definition/source_implementation',value['pointer']))
            for key,child in value.items():
                if declarations and not pointer and key=='sources':continue
                if checker_review and not pointer and key=='guard_source_pins':continue
                if legacy_sources and not pointer and key=='source_files':continue
                definition_slot=(len(pointer)==3 and pointer[0]=='candidates'
                    and isinstance(pointer[1],int) and pointer[2]=='definition')
                history=(definition_slot and key in {'source_implementation','sources'}
                    and candidate_commit is not None) or (key=='value' and fragment)
                references(child, owner=owner, model=model, slot=key, record_task=record_task,
                    candidate_commit=candidate_commit if key=='definition' or history else None,
                    historical_source=history,provenance_owner=provenance_owner,pointer=pointer+(key,),declarations=declarations,checker_review=checker_review,legacy_sources=legacy_sources)
        elif isinstance(value, list):
            for index,child in enumerate(value):
                references(child, owner=owner, model=model, slot=slot, record_task=record_task, slot_item=True,
                    candidate_commit=candidate_commit,historical_source=historical_source,
                    provenance_owner=provenance_owner,pointer=pointer+(index,),declarations=declarations,checker_review=checker_review,legacy_sources=legacy_sources)
        elif model and isinstance(value, str):
            relative = value.split('#', 1)[0]
            if (relative in entries and relative.startswith(('MODEL/','DATA/','RESULTS/','HISTORY/'))
                    or relative in future or relative in sealed_reads):
                pending.add(relative)
                origins.setdefault(relative,set()).add(('OWNER',owner))
    for pin in live:add_binding(pin['path'],pin['sha256'],pin['hash_mode'],owner=terminal_owner)
    while pending:
        relative = pending.pop(); path_guard(relative)
        if relative in seen: continue
        entry = entries.get(relative)
        if entry is None and terminal_manifest is not None:
            readers=origins.get(relative,set())
            if (relative in future and readers and all(kind=='UNIT' and
                    plan['ledger']['units'].get(uid,{}).get('state')!='DONE' for kind,uid in readers)):
                continue  # Exact future effect; no materialization or acceptance.
            if relative in sealed_reads and readers=={('UNIT',sealed_reads[relative])}:
                continue  # Exact sealed DONE declaration, never current source availability.
        if entry is None or entry[0] not in {'100644', '100755', '120000'}:
            raise PlanError('dependency recovery missing exact tracked owner: '+relative)
        if _git(root, 'rev-parse', 'HEAD:'+relative) != entry[1]:
            raise PlanError('dependency recovery index differs from HEAD: '+relative)
        raw = subprocess.check_output(['git', 'cat-file', 'blob', entry[1]], cwd=root)
        if entry[0] == '120000':
            import posixpath
            target = raw.decode('utf8')
            if '\n' in target or '\r' in target or target.startswith(('/', '\\')) or ':' in target:
                raise PlanError('dependency recovery unsafe symbolic reference')
            physical=root/relative
            if (physical.is_symlink() and physical.readlink().as_posix()!=target
                    or not physical.is_symlink() and physical.exists()
                       and (not physical.is_file() or physical.read_bytes()!=raw)):
                raise PlanError('dependency recovery physical symbolic reference drift')
            owner = posixpath.normpath(posixpath.join(posixpath.dirname(relative), target))
            path_guard(owner); pending.add(owner)
            symbolic_owners[relative]=owner
            origins.setdefault(owner,set()).add(('OWNER',relative))
        else:
            full = root/relative
            if full.exists():
                if full.is_symlink() or not full.is_file():
                    raise PlanError('dependency recovery physical drift: '+relative)
                physical = full.read_bytes()
                canonical = ExecutionLedger._canonical_text(Path(relative), raw)
                if (physical != raw and (canonical is None or
                        ExecutionLedger._canonical_text(Path(relative), physical) != canonical)):
                    raise PlanError('dependency recovery physical drift: '+relative)
            if relative.endswith('.json'):
                value = _decision_json(raw)
                if certified_archive(relative,value):
                    seen.add(relative);continue  # Frozen foreign history is not today's live plan or PASS.
                declarations=certified_declarations(relative,value,raw)
                if declarations and review_regions:
                    seen.add(relative);continue  # Preserve the sealed old effect, not current source declarations.
                provenance_owner=(relative==provenance_manifest and isinstance(value,dict)
                    and value.get('schema_version')==1 and value.get('task_id')==provenance_task)
                references(value, owner=relative,
                    model=relative.startswith('MODEL/') and 'SKILLS/validation/SKILL.md' in selected,
                    record_task=value.get('task_id') if isinstance(value,dict) else None,provenance_owner=provenance_owner,
                    declarations=declarations,checker_review=certified_checker_review(relative,value,raw),
                    legacy_sources=certified_legacy_sources(relative,value,raw))
        seen.add(relative)
    def binding_owner(relative):
        trail=set()
        while relative in symbolic_owners:
            if relative in trail:raise PlanError('dependency recovery symbolic reference cycle')
            trail.add(relative);relative=symbolic_owners[relative]
        if relative not in seen or entries[relative][0] not in {'100644','100755'}:
            raise PlanError('dependency recovery symbolic reference has no tracked content owner')
        return relative
    for relative in symbolic_owners:binding_owner(relative)
    verified_content_bindings=set()
    for relative, expected_rows in bindings.items():
        content_owner=binding_owner(relative)
        raw = subprocess.check_output(['git', 'cat-file', 'blob', entries[content_owner][1]], cwd=root)
        for expected, mode in expected_rows:
            identity=(content_owner,expected,mode)
            if identity in verified_content_bindings:continue
            value = raw.replace(b'\r\n', b'\n') if mode == 'UTF8_LF' else raw
            if hashlib.sha256(value).hexdigest() != expected:
                canonical=ExecutionLedger._canonical_text(Path(content_owner),raw)
                checkout=None
                if mode=='RAW_BYTES' and canonical is not None:
                    checkout=checkout_bytes(content_owner,raw,expected)
                if (checkout is None or ExecutionLedger._canonical_text(Path(content_owner),checkout)!=canonical
                        or hashlib.sha256(checkout).hexdigest()!=expected):
                    raise PlanError('dependency recovery committed evidence hash mismatch: '+relative+
                        '; declared by '+', '.join(sorted(binding_owners[(relative,expected,mode)])))
            verified_content_bindings.add(identity)
    if administrative:administrative.finish()
    return sorted(seen)


def committed_registry_reference_paths(root, plan, proof, entries, selected):
    """Read-only dependency preparation under the exact sealed Registry grant.

    Historical inputs never become Task effects or completion receipts. The
    unchanged Research auditor still owns evidence and conclusion validation.
    """
    if 'SKILLS/research/SKILL.md' not in selected:return []
    _,observed,_=_registry_reference_recovery_repair(root,plan,proof)
    if observed is None:return []
    from tools.job_controller import _decision_json
    root=Path(root).resolve();binding=plan['binding'];registry_path='CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
    owner='RESULTS/'+binding['task_id']+'.json'
    inventory=_decision_json(_exact_object(root,observed,owner))['w14_research_registry_reference_recovery_blocker']
    for key,value in {'original_task':binding['task_id'],'original_input':binding['input_blob'],
            'base_commit':binding['base_commit'],'original_writer':binding['executor_thread_id'],
            'original_lock':proof.get('dispatch_lock_commit'),'expected_registry_owner':registry_path}.items():
        if inventory.get(key)!=value:raise PlanError('registry recovery inventory foreign binding: '+key)
    def safe(relative):
        path_guard(relative)
        if any(c in relative for c in '\x00\r\n!]'):
            raise PlanError('registry recovery sparse pattern injection')
        full=root/relative
        if any(p.is_symlink() for p in (full,*full.parents) if p==root or p.is_relative_to(root)):
            raise PlanError('registry recovery symlink path')
        if not full.resolve().is_relative_to(root):raise PlanError('registry recovery path outside repo')
        return full
    def committed(relative,expected):
        full=safe(relative);entry=entries.get(relative)
        if (entry is None or entry[0] not in {'100644','100755'} or entry[1]!=expected
                or _git(root,'rev-parse','HEAD:'+relative)!=expected):
            raise PlanError('registry recovery missing or foreign committed/index blob: '+relative)
        return full,subprocess.check_output(['git','cat-file','blob',expected],cwd=root)
    registry_blob=inventory.get('registry_git_blob')
    if (not re.fullmatch('[a-f0-9]{40}',registry_blob or '')
            or _git(root,'rev-parse',observed+':'+registry_path)!=registry_blob):
        raise PlanError('registry recovery pinned Registry blob mismatch')
    full,raw=committed(registry_path,registry_blob)
    if full.exists() and (not full.is_file() or full.read_bytes().replace(b'\r\n',b'\n')!=raw.replace(b'\r\n',b'\n')):
        raise PlanError('registry recovery physical Registry drift')
    registry=_decision_json(raw.decode('utf8'));questions=registry.get('questions')
    if type(registry.get('schema_version')) is not int or registry['schema_version']!=1 or not isinstance(questions,list):
        raise PlanError('registry recovery invalid Registry binding')
    declared={};question_ids=set()
    for question in questions:
        qid=question.get('question_id');pointers=question.get('evidence_pointers');hashes=question.get('evidence_hashes');mode=question.get('hash_mode','RAW_BYTES')
        if (not isinstance(qid,str) or not qid or qid in question_ids or not isinstance(pointers,list) or not pointers
                or any(not isinstance(p,str) for p in pointers) or len(set(pointers))!=len(pointers)
                or not isinstance(hashes,dict) or set(hashes)!=set(pointers) or mode not in {'UTF8_LF','RAW_BYTES'}):
            raise PlanError('registry recovery duplicate/missing Registry hash binding')
        question_ids.add(qid)
        for relative in pointers:
            safe(relative)
            if not re.fullmatch('[a-f0-9]{64}',hashes[relative] or ''):raise PlanError('registry recovery missing evidence hash')
            if relative.startswith('DATA/derived/'):
                if relative in declared:raise PlanError('registry recovery duplicate dependency binding')
                declared[relative]=(qid,mode,hashes[relative])
    rows=inventory.get('needed_exact_reference_rows');count=inventory.get('needed_exact_reference_unique_paths')
    if (not isinstance(rows,list) or type(count) is not int or count!=len(rows) or count!=len(declared)):
        raise PlanError('registry recovery exact inventory closure mismatch')
    seen=set()
    for row in rows:
        relative=row.get('path');safe(relative)
        if (relative in seen or relative not in declared or row.get('committed_hash_matches_registry') is not True
                or (row.get('question_id'),row.get('registry_hash_mode'),row.get('registry_sha256'))!=declared[relative]):
            raise PlanError('registry recovery extra/altered inventory reference')
        seen.add(relative);expected=row.get('committed_git_blob')
        if (not re.fullmatch('[a-f0-9]{40}',expected or '') or _git(root,'rev-parse',observed+':'+relative)!=expected):
            raise PlanError('registry recovery inventory blob substitution')
        full,raw=committed(relative,expected);_,mode,sha=declared[relative]
        def matches(content):
            if mode=='UTF8_LF':content=content.replace(b'\r\n',b'\n')
            return hashlib.sha256(content).hexdigest()==sha
        if not matches(raw):raise PlanError('registry recovery committed evidence hash mismatch')
        if full.exists():
            if not full.is_file():raise PlanError('registry recovery physical evidence drift')
            physical=full.read_bytes();text=ExecutionLedger._canonical_text(full,raw)
            identity=(physical==raw or (text is not None and ExecutionLedger._canonical_text(full,physical)==text))
            if not identity or not matches(physical):raise PlanError('registry recovery physical evidence drift')
    if seen!=set(declared):raise PlanError('registry recovery unregistered/missing dependency')
    return sorted(seen)


PRE_PLAN_ABORT_SOURCES = frozenset({
    'tools/execution_planner.py', 'tools/skill_router.py', 'tools/jev_checkpoints.py',
    '.github/workflows/governance.yml', 'tools/finalize_dispatch.ps1',
    'tools/validate_terminal_current_status.ps1', 'tests/test_pre_plan_abort.py',
    'tests/test_execution_planner.py', 'tools/set_executor_status.ps1', 'CENTRAL/WORKSPACE_POLICY.md'})


def _abort_object(root, commit, path, *, json_value=False):
    """Exact local objects only; CI preparation owns explicit object recovery."""
    if not re.fullmatch('[a-f0-9]{40}', commit or ''):
        raise PlanError('pre-plan abort exact commit missing')
    path_guard(path)
    _git(root, 'cat-file', '-e', commit + '^{commit}')
    raw = subprocess.check_output(['git', 'show', commit + ':' + path], cwd=root)
    return json.loads(raw) if json_value else raw


def _abort_parents(root, commit):
    return re.findall(r'^parent ([a-f0-9]{40})$', _git(root, 'cat-file', '-p', commit), re.M)


def _abort_chain(root, head, ancestor):
    chain = []
    while head != ancestor:
        if len(chain) >= 128 or head in chain:
            raise PlanError('pre-plan abort control ancestry invalid/unbounded')
        chain.append(head)
        parents = _abort_parents(root, head)
        if len(parents) != 1:
            raise PlanError('pre-plan abort control must retain the original single-parent lock')
        head = parents[0]
    return chain


def _abort_delta(root, base, checkpoint):
    flags = ['--binary', '--full-index', '--no-color', '--no-ext-diff', '--no-textconv',
             '--no-renames', '--diff-algorithm=myers', '--no-indent-heuristic', '--unified=3',
             '--src-prefix=a/', '--dst-prefix=b/', '--line-prefix=', '--no-relative', '--inter-hunk-context=0']
    return b''.join(subprocess.check_output(['git', '-c', 'diff.suppressBlankEmpty=false',
        'diff', *flags, base, checkpoint, '--', p], cwd=root) for p in sorted(PRE_PLAN_ABORT_SOURCES))


def _abort_user_decision(root, publication, grant, binding, review):
    """Verify factual native user records and the coordinator's exact decision binding."""
    task=binding['task_id']; ref=grant.get('user_evidence',{})
    if (ref.get('source')!='DIRECT_USER_MESSAGE'
            or ref.get('path')!='DATA/Download/'+task+'/pre-plan-abort-user-evidence.json'
            or _git(root,'rev-parse',publication+':'+ref['path'])!=ref.get('git_blob')):
        raise PlanError('pre-plan abort original user object binding missing')
    evidence=_abort_object(root,publication,ref['path'],json_value=True)
    events=evidence.get('events',[])
    if (evidence.get('kind')!='FACTUAL_NATIVE_USER_EVIDENCE_NOT_GRANT'
            or evidence.get('authority_granted') is not False or evidence.get('author_approving_grant') is not False
            or evidence.get('task_id')!=task or evidence.get('executor_thread_id')!=binding['executor_thread_id']
            or len(events)!=2):
        raise PlanError('pre-plan abort factual original-thread user records missing')
    previous=0
    for event in events:
        record=event.get('raw_source_record',{});payload=record.get('payload',{})
        content=payload.get('content',[])
        if (event.get('source')!='NATIVE_USER_RESPONSE_ITEM'
                or event.get('source_record_hash_mode')!='NATIVE_JSONL_RAW_LINE_V1'
                or event.get('thread_id')!=binding['executor_thread_id']
                or type(event.get('source_record_line')) is not int or event['source_record_line']<=previous
                or not re.fullmatch('[a-f0-9]{64}',event.get('source_record_sha256',''))
                or record.get('type')!='response_item' or payload.get('type')!='message'
                or payload.get('role')!='user' or not content
                or any(c.get('type')!='input_text' or not isinstance(c.get('text'),str) for c in content)
                or event.get('timestamp')!=record.get('timestamp')):
            raise PlanError('pre-plan abort malformed original native user record')
        text='\n'.join(c['text'] for c in content)
        if (text!=event.get('user_text') or hashlib.sha256(text.encode('utf8')).hexdigest()!=event.get('user_text_sha256')):
            raise PlanError('pre-plan abort native user text hash mismatch')
        previous=event['source_record_line']
    # These cues are only scope rejection guards. Authority also requires the
    # coordinator's immutable attestation and the independent native L4 review.
    if (task not in events[0]['user_text'] or 'BLOCKED' not in events[0]['user_text']
            or task not in events[1]['user_text'] or 'Pre-plan Abort' not in events[1]['user_text']
            or 'GO' not in events[1]['user_text'] or 'canonical Writer' not in events[1]['user_text']):
        raise PlanError('pre-plan abort unrelated/generic user continuation is not an abort decision')
    raw_hashes=[e['source_record_sha256'] for e in events]
    text_hashes=[e['user_text_sha256'] for e in events]
    context={'schema':'BOUND_SAME_LOCK_ABORT_REPAIR_DECISION_V1','binding':binding,
        'requested_disposition':'USER_AUTHORIZED_PRE_PLAN_ABORT','source_event_raw_line_sha256':raw_hashes,
        'patch_sha256':grant.get('proposal',{}).get('sha256'),'allowed_source_paths':sorted(PRE_PLAN_ABORT_SOURCES),
        'no_new_lock':True,'no_writer_transfer':True,'preserve_runtime_floors':True,
        'preserve_retry_accounting':True,'routing_activation_after_original_terminal':True}
    if grant.get('decision_context')!=context:
        raise PlanError('pre-plan abort exact user decision context changed')
    context_sha=hashlib.sha256(json.dumps(context,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf8')).hexdigest()
    verification=grant.get('coordinator_verification',{})
    if (verification.get('path')!='DATA/Download/'+task+'/pre-plan-abort-native-user-verification.json'
            or _git(root,'rev-parse',publication+':'+verification['path'])!=verification.get('git_blob')):
        raise PlanError('pre-plan abort native coordinator verification object missing')
    attestation=_abort_object(root,publication,verification['path'],json_value=True)
    expected={'kind':'COORDINATOR_NATIVE_USER_DECISION_VERIFICATION_V1',
        'source':'ORIGINAL_THREAD_NATIVE_USER_RESPONSE_ITEMS','verification':'PASS',
        'authority_owner':'GPT_DISPATCH_COORDINATOR','binding':binding,'user_evidence_git_blob':ref['git_blob'],
        'source_event_raw_line_sha256':raw_hashes,'user_text_sha256':text_hashes,
        'decision_context_sha256':context_sha,'expected_dispatch_head':grant.get('expected_dispatch_head'),
        'no_generated_or_delegated_user_message':True}
    if attestation!=expected:
        raise PlanError('pre-plan abort coordinator native decision attestation mismatch')
    validated={'source_event_raw_line_sha256':raw_hashes,'user_text_sha256':text_hashes,
        'decision_context_sha256':context_sha,'semantic_scope_validation':'PASS'}
    if review.get('user_authority_validation')!=validated:
        raise PlanError('pre-plan abort L4 review does not bind original user decision scope')
    if (Path.home()/'.codex/state_5.sqlite').is_file():
        actual=runtime_levels.native_runtime(binding['executor_thread_id'],root)
        wanted={e['source_record_line']:e for e in events};found=set()
        with Path(actual['journal']).open('rb') as stream:
            first=stream.readline();header=json.loads(first).get('payload',{})
            if actual.get('thread_id')!=binding['executor_thread_id'] or header.get('id')!=binding['executor_thread_id']:
                raise PlanError('pre-plan abort actual original user journal identity mismatch')
            for number,line in enumerate(stream,2):
                if number in wanted:
                    event=wanted[number]
                    if hashlib.sha256(line).hexdigest()!=event['source_record_sha256'] or json.loads(line)!=event['raw_source_record']:
                        raise PlanError('pre-plan abort actual native user event is forged/missing')
                    found.add(number)
                if number>=max(wanted):break
        if found!=set(wanted):raise PlanError('pre-plan abort actual native user event missing')
    return {'evidence':ref,'coordinator_verification':verification,'validated_context':validated}


def _abort_proposed_sources(root, base, patch, pins):
    """Apply approved bytes only in an isolated ignored copy, never the caller's index."""
    import tempfile
    if set(pins)!=PRE_PLAN_ABORT_SOURCES:raise PlanError('pre-plan abort proposed source inventory differs')
    runtime=Path(root)/'tools/.runtime/codex';runtime.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='abort-admission-',dir=runtime) as directory:
        isolated=Path(directory)
        def git(*args,data=None):
            return subprocess.check_output(['git',*args],cwd=isolated,input=data,stderr=subprocess.PIPE)
        git('init','-b','proposal');git('config','user.name','Admission copy')
        git('config','user.email','admission@example.invalid');git('config','core.autocrlf','false')
        git('config','core.longpaths','true')
        for p in sorted(PRE_PLAN_ABORT_SOURCES):
            rows=_git(root,'ls-tree',base,'--',p)
            if rows:
                if not re.fullmatch(r'100644 blob [a-f0-9]{40}\t'+re.escape(p),rows):
                    raise PlanError('pre-plan abort non-regular proposed base source')
                full=isolated/p;full.parent.mkdir(parents=True,exist_ok=True)
                full.write_bytes(_abort_object(root,base,p))
        git('add','--all');git('commit','-m','Exact original source copy');before=git('rev-parse','HEAD').decode().strip()
        git('apply','--index','--whitespace=error-all','-',data=patch)
        if set(git('diff','--cached','--name-only').decode().splitlines())-PRE_PLAN_ABORT_SOURCES:
            raise PlanError('pre-plan abort proposed patch contains undeclared paths')
        git('commit','-m','Exact proposed source copy');after=git('rev-parse','HEAD').decode().strip()
        if _abort_delta(isolated,before,after)!=patch:
            raise PlanError('pre-plan abort proposed delta is not canonical exact bytes')
        for p,pin in pins.items():
            raw=_abort_object(isolated,after,p);raw.decode('utf8')
            if (pin.get('hash_mode')!='UTF8_LF' or pin.get('git_blob')!=_git(isolated,'rev-parse',after+':'+p)
                    or pin.get('sha256')!=hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()):
                raise PlanError('pre-plan abort proposed after-source pins mismatch')


def _pre_plan_abort_authority(root, manifest, metadata, *, admission_head=None, install_checkpoint=None):
    """Coordinator-owned one-use source exception, never executable product authority."""
    root = Path(root); proof = manifest.get('pre_plan_abort', {})
    if (manifest.get('schema_version') != 3 or manifest.get('status') != 'BLOCKED'
            or metadata.get('intent_schema') != INTENT_SCHEMA
            or proof.get('kind') != 'PRE_PLAN_ABORT_V1'
            or metadata.get('task_class') != 'governance_repair'):
        raise PlanError('pre-plan abort exact BLOCKED thin-governance mode missing')
    binding = {k: metadata.get(k) for k in ('task_id', 'input_blob', 'dispatch_base_commit',
        'dispatch_lock_commit', 'executor_thread_id', 'execution_checkout', 'target_repo', 'mainline_job')}
    if any(not v for v in binding.values()) or any(not re.fullmatch('[a-f0-9]{40}', binding[k])
            for k in ('input_blob', 'dispatch_base_commit', 'dispatch_lock_commit')):
        raise PlanError('pre-plan abort original identity missing')
    if (manifest.get('task_id') != binding['task_id']
            or manifest.get('authorized_input_blob') != binding['input_blob']
            or manifest.get('base_commit') != binding['dispatch_base_commit']
            or manifest.get('original_lock_commit') != binding['dispatch_lock_commit']
            or manifest.get('executor_thread_id') != binding['executor_thread_id']):
        raise PlanError('pre-plan abort terminal identity mismatch')
    forbidden = {'execution_plan', 'execution_plan_role', 'current_execution_plan_reference', 'plan_acceptance'}
    if forbidden & set(manifest) or any(k.startswith('execution_plan_') for k in metadata):
        raise PlanError('pre-plan abort cannot coexist with any execution plan')
    task = binding['task_id']; path = 'DATA/Download/' + task + '/pre-plan-abort-authorization.json'
    if proof.get('grant_path') != path:
        raise PlanError('pre-plan abort grant path mismatch')
    pub = proof.get('grant_publication_commit'); consumed = proof.get('consumption_commit')
    grant = _abort_object(root, pub, path, json_value=True)
    blob = _git(root, 'rev-parse', pub + ':' + path)
    if (blob != proof.get('original_authorization_blob')
            or grant.get('schema_version') != 1
            or grant.get('kind') != 'USER_EXPLICIT_SAME_LOCK_PRE_PLAN_ABORT_REPAIR'
            or grant.get('binding') != binding or not grant.get('authorization_id')
            or grant.get('requested_terminal_status') != 'BLOCKED'
            or grant.get('abort_disposition') != 'USER_AUTHORIZED_PRE_PLAN_ABORT'
            or grant.get('consume_once') is not True
            or 'consumption' in grant
            or type(grant.get('consumption_count')) is not int or grant['consumption_count'] != 0
            or set(grant.get('allowed_source_paths', [])) != PRE_PLAN_ABORT_SOURCES
            or len(grant['allowed_source_paths']) != len(PRE_PLAN_ABORT_SOURCES)
            or any(grant.get(k) is not True for k in ('no_new_lock', 'no_writer_transfer',
                'no_product_execution', 'preserve_runtime_floors', 'preserve_retry_accounting'))):
        raise PlanError('pre-plan abort exact coordinator authority missing')
    user = grant.get('user_evidence', {})
    import base64
    review_ref = grant.get('review', {}); proposal = grant.get('proposal', {})
    packet_root='TEMPORARY/'+task+'/pre-plan-abort-routing-proposal-v1/'
    attachment=proposal.get('attachment_commit'); transport=proposal.get('transport_bindings',{})
    packet=_abort_object(root,attachment,packet_root+'proposal.json',json_value=True)
    files=packet.get('files',{})
    if (not isinstance(files,dict) or not {'source-pins.json','repair.patch.b64'}.issubset(files)
            or len(files)>64 or any(not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',p) or '..' in p for p in files)):
        raise PlanError('pre-plan abort packet exact file inventory invalid')
    packet_paths={packet_root+p for p in files}|{packet_root+'proposal.json'}
    if set(transport)!=packet_paths or proposal.get('path')!=packet_root+'proposal.json':
        raise PlanError('pre-plan abort exact proposal packet missing')
    for p,pin in transport.items():
        raw=_abort_object(root,attachment,p)
        if (_git(root,'rev-parse',attachment+':'+p)!=pin.get('git_blob')
                or hashlib.sha256(raw).hexdigest()!=pin.get('sha256')
                or _git(root,'rev-parse',pub+':'+p)!=pin.get('git_blob')
                or (p!=proposal['path'] and files[p.removeprefix(packet_root)]!=pin.get('sha256'))):
            raise PlanError('pre-plan abort proposal transport drift')
    if (packet.get('record_kind')!='PROPOSAL_ONLY' or packet.get('authority_granted') is not False
            or packet.get('kind')!='EXECUTOR_PATCH_PROPOSAL_NOT_AUTHORITY' or packet.get('authorization_granted') is not False):
        raise PlanError('pre-plan abort attachment must remain proposal only')
    try: patch=base64.b64decode(_abort_object(root,attachment,packet_root+'repair.patch.b64').strip(),validate=True)
    except ValueError as error: raise PlanError('pre-plan abort malformed base64 patch') from error
    if (hashlib.sha256(patch).hexdigest()!=proposal.get('sha256')
            or packet.get('patch_hash_mode')!='GIT_DIFF_BINARY_RAW_V1'
            or packet.get('patch_sha256')!=proposal['sha256']):
        raise PlanError('pre-plan abort proposed patch fingerprint mismatch')
    if (review_ref.get('path')!='TEMPORARY/'+task+'/pre-plan-abort-review.json'
            or _git(root,'rev-parse',pub+':'+review_ref['path'])!=review_ref.get('git_blob')):
        raise PlanError('pre-plan abort published review object mismatch')
    review = _abort_object(root, pub, review_ref['path'], json_value=True)
    native = review.get('native_runtime', {})
    if (review != manifest.get('terminal_path_review') or review.get('kind') != 'INDEPENDENT_PRE_PLAN_ABORT'
            or review.get('result') != 'PASS' or type(review.get('unresolved_findings')) is not int
            or review['unresolved_findings'] != 0 or review.get('binding') != binding
            or review.get('patch_sha256') != proposal['sha256'] or review.get('read_only') is not True
            or review.get('material_effect') is not False or native.get('source') != 'NATIVE_TURN_CONTEXT'
            or not native.get('thread_id') or native['thread_id'] == binding['executor_thread_id']
            or native.get('parent_thread_id') != binding['executor_thread_id']
            or not native.get('turn_id') or not native.get('agent_path')
            or (native.get('model'), native.get('reasoning')) != ('gpt-6.1-sol', 'xhigh')
            or grant.get('native_review_verified') != review_ref['git_blob']):
        raise PlanError('pre-plan abort independent L4 native review mismatch')
    user_proof=_abort_user_decision(root,pub,grant,binding,review)
    # On an executor host with the native index, labels are rechecked against actual evidence.
    if (Path.home()/'.codex/state_5.sqlite').is_file():
        actual = runtime_levels.native_runtime(native['thread_id'], root)
        with Path(actual['journal']).open('rb') as stream:
            header = json.loads(stream.readline())['payload']
        spawn = header.get('source', {}).get('subagent', {}).get('thread_spawn', {})
        if (any(actual.get(k) != native.get(k) for k in ('thread_id', 'turn_id', 'model', 'reasoning', 'source'))
                or header.get('parent_thread_id') != binding['executor_thread_id']
                or spawn.get('parent_thread_id') != binding['executor_thread_id']
                or spawn.get('depth') != 1 or spawn.get('agent_path') != native['agent_path']):
            raise PlanError('pre-plan abort actual native provenance mismatch')
    admission=admission_head is not None
    if admission:
        if any(k in proof for k in ('consumption_commit','consumed_grant_blob','source_checkpoint')):
            raise PlanError('pre-plan abort admission cannot claim future consumption/checkpoint')
        consumed=admission_head;record={}
        advertised=_git(root,'ls-remote','origin','refs/heads/gpt-dispatch')
        if (advertised!=consumed+'\trefs/heads/gpt-dispatch'
                or _git(root,'rev-parse','origin/gpt-dispatch')!=consumed):
            raise PlanError('pre-plan abort admission current advertised control differs')
    else:
        receipt = _abort_object(root, consumed, path, json_value=True)
        record = receipt.get('consumption', {})
    if not admission and ({k:v for k,v in receipt.items() if k != 'consumption'} != grant
            or type(record.get('count')) is not int or record['count'] != 1
            or record.get('original_authorization_blob') != blob
            or record.get('source_checkpoint') != proof.get('source_checkpoint')
            or record.get('reported_patch_sha256') != proposal['sha256']
            or _git(root, 'rev-parse', consumed+':'+path) != proof.get('consumed_grant_blob')):
        raise PlanError('pre-plan abort one-use consumption mismatch')
    state_path = 'CENTRAL/CODEX_JOB_STATE.md'
    state = lambda c: skill_router._parse_metadata('\n'.join(line for line in _abort_object(root,c,state_path).decode('utf8').splitlines() if re.match(r'^[a-z_0-9]+:',line)))
    locked = state(binding['dispatch_lock_commit'])
    expected_state = {'status':'RUNNING', 'task_id':task, 'running_input_blob':binding['input_blob'],
        'running_main_base':binding['dispatch_base_commit'], 'executor_thread_id':binding['executor_thread_id'],
        'execution_checkout':binding['execution_checkout'], 'target_repo':binding['target_repo']}
    if any(locked.get(k) != v for k,v in expected_state.items()) or any(k.startswith('execution_plan_') for k in locked):
        raise PlanError('pre-plan abort original lock mismatch/plan already existed')
    original = skill_router._parse_metadata(subprocess.check_output(['git','cat-file','blob',binding['input_blob']],cwd=root).decode('utf8'))
    if any(metadata.get(k) != v for k,v in original.items() if k != 'status'):
        raise PlanError('pre-plan abort immutable input/runtime changed')
    chain = list(reversed(_abort_chain(root, consumed, binding['dispatch_lock_commit'])))
    if pub not in chain or _abort_parents(root,pub) != [grant.get('expected_dispatch_head')]:
        raise PlanError('pre-plan abort publication ancestry mismatch')
    if state(grant['expected_dispatch_head']).get('executor_status') != 'PENDING':
        raise PlanError('pre-plan abort coordinator grant did not follow genuine PENDING')
    if attachment not in chain or state(_abort_parents(root,attachment)[0]).get('executor_status')!='PENDING':
        raise PlanError('pre-plan abort exact proposal attachment must follow PENDING')
    seed=proof.get('seed',{}); seed_prefix='planner_transition_bootstrap_repair'
    if not seed.get(seed_prefix+'_grant_publication_commit'):
        raise PlanError('pre-plan abort supported two-file seed receipt missing')
    seed_path='DATA/Download/'+task+'/planner-transition-bootstrap-repair-authorization.json'
    seed_pub=seed[seed_prefix+'_grant_publication_commit']; seed_consumed=seed.get(seed_prefix+'_consumption_commit')
    if 'consumption' in _abort_object(root,seed_pub,seed_path,json_value=True):
        raise PlanError('pre-plan abort seed publication already contained consumption')
    seed_fields={k for k in state(seed_consumed) if k.startswith(seed_prefix+'_')}
    if any(seed.get(k)!=state(seed_consumed).get(k) for k in seed_fields):
        raise PlanError('pre-plan abort seed metadata differs from consumed native receipt')
    abort_fields={'pre_plan_abort_grant','pre_plan_abort_grant_blob','pre_plan_abort_grant_publication_commit',
        'pre_plan_abort_original_authorization_blob','pre_plan_abort_source_checkpoint',
        'pre_plan_abort_consumption_parent','pre_plan_abort_grant_consumed'}
    allowed_state = seed_fields | {'executor_status','executor_note','executor_checkpoint'} | abort_fields
    previous = binding['dispatch_lock_commit']; seed_sealed=False
    for commit in chain:
        current = state(commit)
        if (_git(root,'rev-parse',commit+':CENTRAL/CODEX_INPUT.md') != binding['input_blob']
                or any(k.startswith('execution_plan_') for k in current)
                or {k:v for k,v in current.items() if k not in allowed_state} != {k:v for k,v in locked.items() if k not in allowed_state}):
            raise PlanError('pre-plan abort control identity/retry drift')
        if seed_sealed and any(current.get(k)!=seed.get(k) for k in seed_fields):
            raise PlanError('pre-plan abort consumed seed fields changed')
        if commit!=consumed and any(k in current for k in abort_fields):
            raise PlanError('pre-plan abort consumption fields appeared before native consumption')
        if commit==seed_consumed: seed_sealed=True
        changes = set(_git(root,'diff','--name-only',previous,commit).splitlines())
        permitted = {state_path}
        if commit==attachment: permitted |= packet_paths
        if commit==pub: permitted |= {path,user['path'],review_ref['path'],user_proof['coordinator_verification']['path']}
        if commit==consumed and not admission: permitted.add(path)
        if commit in (seed_pub,seed_consumed): permitted.add(seed_path)
        if commit==attachment and current!=state(previous):
            raise PlanError('pre-plan abort attachment altered control state')
        if changes - permitted:
            raise PlanError('pre-plan abort intervening control mutation')
        previous = commit
    if not admission and (_abort_parents(root,consumed) != [record.get('expected_dispatch_head')] or state(consumed).get('executor_status') != 'ACTIVE'):
        raise PlanError('pre-plan abort consumption CAS/activation mismatch')
    if admission:
        seed_checkpoint=seed.get(seed_prefix+'_checkpoint');base=binding['dispatch_base_commit']
        if (_git(root,'rev-parse','HEAD')!=(install_checkpoint or seed_checkpoint)
                or _git(root,'status','--porcelain','--untracked-files=all')):
            raise PlanError('pre-plan abort admission requires clean exact installed two-file seed')
        if (_git(root,'rev-parse',consumed+':'+path)!=blob or any(k in state(consumed) for k in abort_fields)):
            raise PlanError('pre-plan abort published successor is already consumed/changed')
        pins=review.get('source_bindings',{})
        successor=None
        if install_checkpoint:
            if (_abort_parents(root,install_checkpoint)!=[seed_checkpoint]
                    or _abort_delta(root,base,install_checkpoint)!=patch
                    or set(_git(root,'diff','--name-only',seed_checkpoint,install_checkpoint).splitlines())-PRE_PLAN_ABORT_SOURCES):
                raise PlanError('pre-plan abort installed successor direct source delta differs')
            for p,pin in pins.items():
                full=root/p
                if (not full.is_file() or full.is_symlink() or not full.resolve().is_relative_to(root.resolve())
                        or _git(root,'rev-parse',install_checkpoint+':'+p)!=pin.get('git_blob')
                        or _git(root,'rev-parse',':'+p)!=pin.get('git_blob')
                        or hashlib.sha256(full.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=pin.get('sha256')):
                    raise PlanError('pre-plan abort installed successor source/index drift')
            successor={'seed_checkpoint':seed_checkpoint,'source_after_git_blobs':{
                p:pins[p]['git_blob'] for p in ('tools/execution_planner.py','tests/test_execution_planner.py')}}
        legal_seed=_planner_bootstrap_repair_scope(root,{**binding,'base_commit':base},seed,
            authority_head=consumed,abort_successor=successor)
        if legal_seed!={'tools/execution_planner.py','tests/test_execution_planner.py'}:
            raise PlanError('pre-plan abort admission supported consumed seed missing')
        _abort_proposed_sources(root,base,patch,pins)
        return {'binding':binding,'proof':proof,'grant':grant,'review':review,
            'expected_dispatch_head':consumed,'original_authorization_blob':blob,
            'direct_source_parent':seed_checkpoint,'source_paths':set(PRE_PLAN_ABORT_SOURCES)}
    expected_abort={'pre_plan_abort_grant':path,'pre_plan_abort_grant_blob':proof['consumed_grant_blob'],
        'pre_plan_abort_grant_publication_commit':pub,'pre_plan_abort_original_authorization_blob':blob,
        'pre_plan_abort_source_checkpoint':proof['source_checkpoint'],
        'pre_plan_abort_consumption_parent':record['expected_dispatch_head'],'pre_plan_abort_grant_consumed':'true'}
    if any(state(consumed).get(k)!=v for k,v in expected_abort.items()):
        raise PlanError('pre-plan abort native consumed state receipt fields mismatch')
    checkpoint = proof['source_checkpoint']; base = binding['dispatch_base_commit']
    _git(root, 'merge-base', '--is-ancestor', base, checkpoint)
    changed_source=set(_git(root,'diff','--name-only',base,checkpoint).splitlines())
    if not changed_source or changed_source-PRE_PLAN_ABORT_SOURCES:
        raise PlanError('pre-plan abort source checkpoint contains undeclared work')
    if _abort_delta(root,base,checkpoint) != patch:
        raise PlanError('pre-plan abort applied patch differs from approved bytes')
    seed_checkpoint=seed.get(seed_prefix+'_checkpoint')
    if _abort_parents(root,checkpoint)!=[seed_checkpoint]:
        raise PlanError('pre-plan abort successor must directly follow the proved two-file seed')
    stage_delta=_abort_delta(root,seed_checkpoint,checkpoint)
    if (record.get('source_delta_hash_mode')!='GIT_DIFF_BINARY_RAW_V1'
            or record.get('direct_source_parent')!=seed_checkpoint
            or record.get('source_delta_sha256')!=hashlib.sha256(stage_delta).hexdigest()
            or record.get('changed_source_paths')!=sorted(_git(root,'diff','--name-only',seed_checkpoint,checkpoint).splitlines())):
        raise PlanError('pre-plan abort direct checkpoint source delta mismatch')
    pins = review.get('source_bindings', {})
    if set(pins) != PRE_PLAN_ABORT_SOURCES:
        raise PlanError('pre-plan abort review scope missing/extra')
    for p in PRE_PLAN_ABORT_SOURCES:
        raw = _abort_object(root,checkpoint,p)
        pin = pins[p]
        if (pin.get('hash_mode') != 'UTF8_LF' or pin.get('git_blob') != _git(root,'rev-parse',checkpoint+':'+p)
                or pin.get('sha256') != hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()):
            raise PlanError('pre-plan abort approved source hash mismatch')
    seed_grant=_abort_object(root,seed_pub,seed_path,json_value=True)
    seed_delta=_planner_bootstrap_source_delta(root,base,seed_checkpoint)
    if hashlib.sha256(seed_delta).hexdigest()!=seed_grant.get('proposed_patch_sha256'):
        raise PlanError('pre-plan abort installed seed differs from proposed seed bytes')
    legal_seed=_planner_bootstrap_repair_scope(root,{**binding,'base_commit':base},seed,abort_successor={
        'seed_checkpoint':seed_checkpoint,'source_after_git_blobs':{p:pins[p]['git_blob'] for p in ('tools/execution_planner.py','tests/test_execution_planner.py')}},authority_head=consumed)
    if legal_seed!={'tools/execution_planner.py','tests/test_execution_planner.py'}:
        raise PlanError('pre-plan abort supported exact two-file seed not consumed')
    retire={seed_path:seed[seed_prefix+'_grant_blob'],path:proof['consumed_grant_blob'],
        review_ref['path']:review_ref['git_blob'],user['path']:user['git_blob'],
        user_proof['coordinator_verification']['path']:user_proof['coordinator_verification']['git_blob'],
        **{p:pin['git_blob'] for p,pin in transport.items()}}
    if len(retire)!=5+len(transport):
        raise PlanError('pre-plan abort consumed transport aliases collide')
    return {'binding':binding,'proof':proof,'grant':grant,'review':review,
        'source_paths':set(PRE_PLAN_ABORT_SOURCES),'retire_bindings':retire}


def admit_pre_plan_abort(root, request):
    """Installed-seed read-only admission before successor source mutation."""
    root=Path(root);metadata=request['metadata'];manifest=request['manifest']
    facts=_pre_plan_abort_authority(root,manifest,metadata,admission_head=request['expected_dispatch_head'])
    return {'status':'PASS','mode':'PRE_PLAN_ABORT_SOURCE_ADMISSION','acquire_lock':False,
        'consume_grant':False,'canonical_product_execution_allowed':False,
        'binding':facts['binding'],'expected_dispatch_head':facts['expected_dispatch_head'],
        'grant_publication_commit':facts['proof']['grant_publication_commit'],
        'original_authorization_blob':facts['original_authorization_blob'],
        'direct_source_parent':facts['direct_source_parent'],
        'patch_sha256':facts['grant']['proposal']['sha256'],
        'allowed_source_paths':sorted(facts['source_paths']),
        'after_source_bindings':facts['review']['source_bindings']}


def prepare_pre_plan_abort_consumption(root, request, checkpoint):
    """Prepare an exact native-consumption payload; never publish or approve it."""
    root=Path(root)
    caller=_abort_native_caller(root,request['metadata'])
    facts=_pre_plan_abort_authority(root,request['manifest'],request['metadata'],
        admission_head=request['expected_dispatch_head'],install_checkpoint=checkpoint)
    b=facts['binding'];g=facts['grant'];head=facts['expected_dispatch_head'];path=facts['proof']['grant_path']
    record={'count':1,'original_authorization_blob':facts['original_authorization_blob'],
        'source_checkpoint':checkpoint,'reported_patch_sha256':g['proposal']['sha256'],
        'expected_dispatch_head':head,'source_delta_hash_mode':'GIT_DIFF_BINARY_RAW_V1',
        'direct_source_parent':facts['direct_source_parent'],
        'source_delta_sha256':hashlib.sha256(_abort_delta(root,facts['direct_source_parent'],checkpoint)).hexdigest(),
        'changed_source_paths':sorted(_git(root,'diff','--name-only',facts['direct_source_parent'],checkpoint).splitlines())}
    receipt={**g,'consumption':record};raw=(json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode('utf8')
    receipt_blob=subprocess.check_output(['git','hash-object','--stdin'],cwd=root,input=raw).decode().strip()
    before=_abort_object(root,head,'CENTRAL/CODEX_JOB_STATE.md').decode('utf8')
    state=skill_router._parse_metadata('\n'.join(line for line in before.splitlines() if re.match(r'^[a-z_0-9]+:',line)))
    if state.get('executor_status') not in {'PENDING','ACTIVE','INTERRUPTED'}:
        raise PlanError('pre-plan abort native consumption activity is invalid')
    values={'executor_status':'ACTIVE','executor_note':'exact one-use pre-plan abort repair consumed; no product authority',
        'pre_plan_abort_grant':path,'pre_plan_abort_grant_blob':receipt_blob,
        'pre_plan_abort_grant_publication_commit':facts['proof']['grant_publication_commit'],
        'pre_plan_abort_original_authorization_blob':facts['original_authorization_blob'],
        'pre_plan_abort_source_checkpoint':checkpoint,'pre_plan_abort_consumption_parent':head,
        'pre_plan_abort_grant_consumed':'true'}
    lines=[line for line in before.splitlines() if line.split(':',1)[0] not in values]
    lines.extend(k+': '+v for k,v in values.items())
    return {'status':'PASS','mode':'PRE_PLAN_ABORT_CONSUMPTION_PAYLOAD_NOT_PUBLICATION',
        'binding':b,'expected_dispatch_head':head,'grant_path':path,'consumed_grant_blob':receipt_blob,
        'grant_utf8':raw.decode('utf8'),'state_utf8':'\n'.join(lines)+'\n','native_caller':caller}


def _abort_native_caller(root, binding):
    """Corroborate the host's caller locator, never a supplied writer UUID."""
    import os
    thread=os.environ.get('CODEX_THREAD_ID')
    if not thread or thread!=binding['executor_thread_id']:
        raise PlanError('pre-plan abort missing/foreign native calling thread locator')
    original=skill_router._parse_metadata(subprocess.check_output(['git','cat-file','blob',binding['input_blob']],cwd=root).decode('utf8'))
    actual=runtime_levels.native_runtime(thread,root)
    with Path(actual['journal']).open('rb') as stream:header=json.loads(stream.readline()).get('payload',{})
    header_source=header.get('source')
    if (header.get('id')!=thread or header.get('parent_thread_id')
            or (isinstance(header_source,dict) and header_source.get('subagent'))
            or not isinstance(header_source,(dict,str)) or actual.get('source')!='NATIVE_TURN_CONTEXT'
            or not actual.get('turn_id') or actual.get('thread_id')!=thread
            or not original.get('runtime_model') or not original.get('runtime_reasoning_effort')
            or actual.get('model')!=original['runtime_model']
            or actual.get('reasoning')!=original['runtime_reasoning_effort']):
        raise PlanError('pre-plan abort actual native caller configuration/parentage mismatch')
    return {**actual,'caller_locator_source':'CODEX_THREAD_ID','actual_caller_validated':True}


def validate_bootstrap_consumption(root, request):
    """Typed coordinator candidate gate for the existing exact two-file seed kind."""
    root=Path(root);b=request['binding'];proof=request['proof'];candidate=request['candidate_commit'];head=request['expected_dispatch_head']
    if (_abort_parents(root,candidate)!=[head]
            or _git(root,'ls-remote','origin','refs/heads/gpt-dispatch')!=head+'\trefs/heads/gpt-dispatch'
            or _git(root,'rev-parse','HEAD')!=proof.get('planner_transition_bootstrap_repair_checkpoint')
            or _git(root,'status','--porcelain','--untracked-files=all')):
        raise PlanError('Planner seed candidate source/current native control differs')
    prefix='planner_transition_bootstrap_repair';path=proof[prefix+'_grant'];pub=proof[prefix+'_grant_publication_commit']
    grant=_abort_object(root,pub,path,json_value=True)
    if 'consumption' in grant:
        raise PlanError('Planner seed publication already contains consumption')
    delta=_planner_bootstrap_source_delta(root,b['base_commit'],proof[prefix+'_checkpoint'])
    if (hashlib.sha256(delta).hexdigest()!=grant.get('proposed_patch_sha256')
            or proof.get(prefix+'_consumption_commit')!=candidate
            or _planner_bootstrap_repair_scope(root,b,proof,authority_head=candidate)!={'tools/execution_planner.py','tests/test_execution_planner.py'}):
        raise PlanError('Planner seed exact typed candidate consumption mismatch')
    return {'status':'PASS','mode':'PLANNER_SEED_CANDIDATE_VALIDATION_NOT_DURABLE',
        'expected_dispatch_head':head,'candidate_commit':candidate,'binding':b,
        'requires_coordinator_publication':True,'publish_via':'existing gpt_dispatch_write_scope and Invoke-ExactGitPush',
        'acquire_lock':False,'canonical_product_execution_allowed':False}



def _abort_native_ack_effects(root, binding, previous, acknowledged, original_input):
    """Mirror only native ACK's declared ingress deletion and exact CSV supersession."""
    import csv,io
    effects=set();input_owner=skill_router._parse_metadata(original_input.decode('utf8'))
    def entry(commit,path):
        row=_git(root,'ls-tree',commit,'--',path)
        if not row:return None
        match=re.fullmatch(r'(100644|100755) blob ([a-f0-9]{40})\t'+re.escape(path),row)
        if not match:raise PlanError('pre-plan abort native ACK nonregular transport owner')
        return match[1],match[2]
    ingress=input_owner.get('ingress','')
    if ingress:
        if ingress!='DATA/Download/'+binding['task_id']+'.md':
            raise PlanError('pre-plan abort native ACK foreign ingress declaration')
        locked=entry(binding['dispatch_lock_commit'],ingress)
        if (locked is None or entry(previous,ingress)!=locked or entry(acknowledged,ingress) is not None):
            raise PlanError('pre-plan abort native ACK exact ingress deletion/blob mismatch')
        effects.add(ingress)
    path='TEMPORARY/MANIFEST.csv';locked=entry(binding['dispatch_lock_commit'],path)
    prior=entry(previous,path);after=entry(acknowledged,path)
    if locked is None:
        if prior is not None or after is not None:
            raise PlanError('pre-plan abort native ACK unbound manifest appeared')
        return effects
    if prior!=locked or after is None or after[0]!=locked[0]:
        raise PlanError('pre-plan abort native ACK manifest original blob/retention mismatch')
    before_raw=_abort_object(root,previous,path);after_raw=_abort_object(root,acknowledged,path)
    try:
        before=list(csv.reader(io.StringIO(before_raw.decode('utf-8-sig'),newline=''),strict=True))
        observed=list(csv.reader(io.StringIO(after_raw.decode('utf-8-sig'),newline=''),strict=True))
    except (UnicodeError,csv.Error) as error:
        raise PlanError('pre-plan abort native ACK malformed manifest CSV') from error
    if not before or len(before)==1:
        # Native Import-Csv produces no objects; ConvertTo-Csv then emits no header.
        expected=[]
    else:
        headers=before[0];names=[name.casefold() for name in headers]
        if len(set(names))!=len(names) or not {'task_id','status'}.issubset(names):
            raise PlanError('pre-plan abort native ACK manifest schema mismatch')
        task_index=names.index('task_id');status_index=names.index('status')
        expected=[headers]
        for row in before[1:]:
            if len(row)!=len(headers):
                raise PlanError('pre-plan abort native ACK malformed manifest row')
            replacement=list(row)
            if row[task_index].casefold()==binding['task_id'].casefold() and row[status_index].casefold()=='temporary':
                replacement[status_index]='SUPERSEDED'
            expected.append(replacement)
    if observed!=expected:
        raise PlanError('pre-plan abort native ACK changed foreign manifest data')
    if after[1]!=prior[1]:effects.add(path)
    return effects


def _verify_abort_live_control(root, facts):
    """Only activity, exact native ACK, and exact post-ACK retirement may follow consumption."""
    b=facts['binding']; proof=facts['proof']; state_path='CENTRAL/CODEX_JOB_STATE.md'
    input_path='CENTRAL/CODEX_INPUT.md'; consumed=proof['consumption_commit']
    live=_git(root,'rev-parse','origin/gpt-dispatch')
    chain=list(reversed(_abort_chain(root,live,consumed)))
    def state(c):
        raw=_abort_object(root,c,state_path).decode('utf8')
        return skill_router._parse_metadata('\n'.join(line for line in raw.splitlines() if re.match(r'^[a-z_0-9]+:',line)))
    original=subprocess.check_output(['git','cat-file','blob',b['input_blob']],cwd=root).replace(b'\r\n',b'\n')
    terminal_input=re.sub(br'^status:\s*READY$',b'status: BLOCKED',original,flags=re.M)
    previous=consumed; prior=state(previous); ack=False; retired=False
    for commit in chain:
        current=state(commit)
        changed=set(_git(root,'diff','--name-only',previous,commit).splitlines())
        if not ack and current.get('status')=='RUNNING':
            activity={'executor_status','executor_note','executor_checkpoint'}
            if (current.get('executor_status') not in {'ACTIVE','PENDING','INTERRUPTED'}
                    or changed!={state_path} or _git(root,'rev-parse',commit+':'+input_path)!=b['input_blob']
                    or {k:v for k,v in current.items() if k not in activity}!={k:v for k,v in prior.items() if k not in activity}):
                raise PlanError('pre-plan abort post-consumption activity changed authority')
        elif not ack:
            removed={'executor_status','executor_note','executor_checkpoint','running_input_blob','running_main_base'}
            expected={k:v for k,v in prior.items() if k not in removed};expected['status']='BLOCKED'
            side_effects=_abort_native_ack_effects(root,b,previous,commit,original)
            if (changed!={state_path,input_path}|side_effects or current!=expected
                    or _abort_object(root,commit,input_path).replace(b'\r\n',b'\n')!=terminal_input):
                raise PlanError('pre-plan abort exact native ACK identity/input changed')
            ack=True
        elif not retired:
            expected={k:v for k,v in prior.items() if k not in {'pre_plan_abort_grant','planner_transition_bootstrap_repair_grant'}}
            reference=current.get('pre_plan_abort_terminal_reference','')
            pattern=r'([a-f0-9]{40}):RESULTS/'+re.escape(b['task_id'])+r'\.json#pre_plan_abort'
            match=re.fullmatch(pattern,reference)
            if not match: raise PlanError('pre-plan abort retirement terminal reference missing')
            owner='RESULTS/'+b['task_id']+'.json'
            if _git(root,'rev-parse',match[1]+':'+owner)!=_git(root,'rev-parse','HEAD:'+owner):
                raise PlanError('pre-plan abort retirement canonical terminal blob changed')
            expected['pre_plan_abort_terminal_reference']=reference
            pins=facts['retire_bindings']
            if changed!=set(pins)|{state_path} or current!=expected:
                raise PlanError('pre-plan abort exact retirement state/scope changed')
            for path,blob in pins.items():
                if (_git(root,'rev-parse',previous+':'+path)!=blob
                        or _git(root,'ls-tree','--name-only',commit,'--',path)):
                    raise PlanError('pre-plan abort retirement pinned transport missing/changed')
            retired=True
        else:
            raise PlanError('pre-plan abort current authority has a later control transition')
        previous=commit;prior=current
    return {'ack_observed':ack,'retirement_observed':retired}


def verify_pre_plan_abort(root, manifest, metadata=None):
    """Terminal-only verified abort; no plan, model execution or Job promotion."""
    root=Path(root)
    pointer=load_task_manifest(root/'CENTRAL/ACTIVE_JOB_CONTRACT.json')
    metadata=metadata if metadata is not None else pointer['current_task']
    facts=_pre_plan_abort_authority(root,manifest,metadata); b=facts['binding']; proof=facts['proof']
    control=_verify_abort_live_control(root,facts)
    _git(root,'merge-base','--is-ancestor',proof['source_checkpoint'],'HEAD')
    for field in ('canonical_product_execution_count','scientific_execution_count'):
        if type(manifest.get(field)) is not int or manifest[field] != 0:
            raise PlanError('pre-plan abort requires zero canonical product/science execution')
    if (manifest.get('research_execution_occurred') is not False or manifest.get('job_complete') is not False
            or manifest.get('uses_2026_outcomes') is not False or manifest.get('product_executions') != []):
        raise PlanError('pre-plan abort cannot certify product/research/Job completion')
    report=root/('RESULTS/'+b['task_id']+'.md')
    from tools.job_controller import validate_blocker_evidence_text
    if (manifest.get('terminal_evidence') != report.relative_to(root).as_posix()
            or not validate_blocker_evidence_text(report.read_text(encoding='utf8'))):
        raise PlanError('pre-plan abort complete blocker matrix missing')
    prior_pointer=json.loads(_abort_object(root,b['dispatch_base_commit'],'CENTRAL/ACTIVE_JOB_CONTRACT.json'))
    prior_auth=json.loads(_abort_object(root,b['dispatch_base_commit'],'CENTRAL/MAINLINE_AUTHORIZATION.json'))
    prior_path=prior_pointer['terminal_manifest']; prior_blob=_git(root,'rev-parse',b['dispatch_base_commit']+':'+prior_path)
    prior=json.loads(_abort_object(root,b['dispatch_base_commit'],prior_path))
    preserve={'base_pointer_blob':_git(root,'rev-parse',b['dispatch_base_commit']+':CENTRAL/ACTIVE_JOB_CONTRACT.json'),
        'prior_terminal_path':prior_path,'prior_terminal_git_blob':prior_blob,
        'prior_frozen_v62_preservation':prior.get('frozen_v62_preservation')}
    if (manifest.get('prior_job_preservation') != preserve or prior_pointer.get('job_status') != 'COMPLETE'
            or prior_pointer.get('status') != 'COMPLETE' or prior.get('status') != 'COMPLETE'
            or prior.get('job45_research_previously_complete') is not True
            or prior.get('frozen_v62_preservation',{}).get('accepted_science') != 42):
        raise PlanError('pre-plan abort immutable completed Job inheritance missing')
    authority=load_task_manifest(root/'CENTRAL/MAINLINE_AUTHORIZATION.json')
    ignored={'active_task_id','last_terminal_task_id','last_terminal_task_status'}
    if ({k:v for k,v in authority.items() if k not in ignored} != {k:v for k,v in prior_auth.items() if k not in ignored}
            or authority.get('active_task_id') is not None or authority.get('last_terminal_task_id') != b['task_id']
            or authority.get('last_terminal_task_status') != 'BLOCKED'):
        raise PlanError('pre-plan abort Job authorization/gates changed')
    if any(pointer['current_task'].get(k)!=metadata.get(k) for k in b):
        raise PlanError('pre-plan abort pointer owner immutable identity mismatch')
    mutable={'task_id','status','base_commit','current_task','terminal_manifest','terminal_evidence',
             'last_terminal_task_id','last_terminal_task_status'}
    if ({k:v for k,v in pointer.items() if k not in mutable} != {k:v for k,v in prior_pointer.items() if k not in mutable}
            or pointer.get('task_id') != b['task_id'] or pointer.get('status') != 'BLOCKED'
            or pointer.get('base_commit') != b['dispatch_base_commit'] or pointer.get('job_status') != 'COMPLETE'
            or pointer.get('terminal_manifest') != 'RESULTS/'+b['task_id']+'.json'
            or pointer.get('terminal_evidence') != manifest['terminal_evidence']):
        raise PlanError('pre-plan abort thin pointer/Job inheritance mismatch')
    lifecycle={'CENTRAL/CURRENT_STATUS.md','CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json','CENTRAL/ARCHITECTURE_REVIEW_STATE.json'}
    prior_accounting=json.loads(_abort_object(root,b['dispatch_base_commit'],'CENTRAL/ARCHITECTURE_REVIEW_STATE.json'))
    current_accounting=load_task_manifest(root/'CENTRAL/ARCHITECTURE_REVIEW_STATE.json')
    policy=skill_router.load_policy(root/'CENTRAL/SKILL_ROUTING_POLICY.json')
    from datetime import datetime,timezone
    now=skill_router._parse_time(current_accounting.get('architecture_review_due_at')) or datetime.now(timezone.utc)
    locked_text=_abort_object(root,b['dispatch_lock_commit'],'CENTRAL/CODEX_JOB_STATE.md').decode('utf8')
    locked=skill_router._parse_metadata('\n'.join(line for line in locked_text.splitlines() if re.match(r'^[a-z_0-9]+:',line)))
    due=skill_router._entries(locked.get('architecture_review_triggers'))
    expected=skill_router.apply_terminal_transition(copy.deepcopy(prior_accounting),metadata,'BLOCKED',b['mainline_job'],now,policy,due)
    if current_accounting not in (prior_accounting,expected):
        raise PlanError('pre-plan abort ordinary architecture/retry accounting changed')
    results={'RESULTS/'+b['task_id']+s for s in ('.json','.md')}
    changed=set(_git(root,'diff','--name-only',b['dispatch_base_commit'],'--').splitlines())
    changed.update(_git(root,'ls-files','--others','--exclude-standard').splitlines())
    if changed-facts['source_paths']-lifecycle-results:
        raise PlanError('pre-plan abort product/ungranted canonical mutation')
    for p,pin in facts['review']['source_bindings'].items():
        full=root/p
        if (full.is_symlink() or not full.is_file()
                or hashlib.sha256(full.read_bytes().replace(b'\r\n',b'\n')).hexdigest() != pin['sha256']
                or _git(root,'rev-parse',':'+p) != pin['git_blob']):
            raise PlanError('pre-plan abort physical/index source drift')
    return {'status':'PASS','mode':'PRE_PLAN_ABORT','fresh_execution':False,
            'task_id':b['task_id'],'job_complete':False,'source_paths':sorted(facts['source_paths']),**control}


def verify_package(root, manifest, *, metadata=None, verify_checks=True, return_compiled_metadata=False):
    """Bind the frozen plan, all physical effects and selected receipts, without execution."""
    if metadata is None:
        pointer=load_task_manifest(Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json');metadata=pointer['current_task']
    if 'pre_plan_abort' in manifest:
        result=verify_pre_plan_abort(root,manifest,metadata)
        compiled=skill_router._pre_plan_abort_metadata(root,metadata,manifest,result)
        return (result,compiled) if return_compiled_metadata else result
    if metadata.get('intent_schema')!=INTENT_SCHEMA:
        return {'status':'PASS','mode':'EXACT_BASE_LEGACY','fresh_execution':False}
    metadata,plan,compiled,legacy_text_bindings,repair_paths,changed,implicit = _verify_package_structure(root,manifest,metadata)
    if manifest.get('status')=='COMPLETE':
        for unit_id,record in plan['ledger']['units'].items():
            if not ExecutionLedger(plan,root=root)._material_effects_match(plan['units_by_id'][unit_id],record,
                    legacy_text_bindings=legacy_text_bindings.get(unit_id)):
                raise PlanError('unexplained material output/side effect drift')
    if not verify_checks or manifest.get('status') != 'COMPLETE':
        result = {**verify_plan(plan), 'mode': 'STRUCTURAL_VERIFY_ONLY', 'fresh_execution': False}
        return (result, compiled) if return_compiled_metadata else result
    receipts = {}
    by_check = {r['skill'] + ':' + c['id']: c for r in manifest.get('skill_completion', {}).get('receipts', []) for c in r['checks']}
    for check in plan['checks']:
        record = by_check.get(check['key'], {})
        if record.get('exit_code') == 0 and record.get('argv') == check['argv']:
            receipts[check['key']] = {'state': 'PASS', 'fingerprint': check['fingerprint']}
    facts = {'changed_paths': [p for p in changed if p not in repair_paths], 'implicit_lifecycle_paths': implicit,
             'acceptance': manifest.get('plan_acceptance', {}), 'check_receipts': receipts}
    result = verify_terminal(plan, facts)
    return (result, compiled) if return_compiled_metadata else result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['bootstrap', 'compile', 'verify-plan', 'verify-terminal', 'verify-package', 'validate-publication','verify-closure-compatibility','admit-pre-plan-abort','prepare-abort-consumption','validate-bootstrap-consumption'])
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--input', type=Path); parser.add_argument('--state', type=Path)
    parser.add_argument('--base'); parser.add_argument('--plan', type=Path)
    parser.add_argument('--inventory', type=Path); parser.add_argument('--units', type=Path)
    parser.add_argument('--facts', type=Path); parser.add_argument('--output', type=Path)
    parser.add_argument('--previous-plan', type=Path); parser.add_argument('--manifest', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'validate-bootstrap-consumption':
            result=validate_bootstrap_consumption(args.repo,json.loads(args.facts.read_text(encoding='utf8')))
        elif args.command == 'prepare-abort-consumption':
            result=prepare_pre_plan_abort_consumption(args.repo,json.loads(args.facts.read_text(encoding='utf8')),args.base)
        elif args.command == 'admit-pre-plan-abort':
            result=admit_pre_plan_abort(args.repo,json.loads(args.facts.read_text(encoding='utf8')))
        elif args.command == 'bootstrap':
            text = args.input.read_text(encoding='utf8'); metadata = skill_router._parse_metadata(text)
            result = bootstrap(args.repo, metadata, text, base=args.base)
        elif args.command == 'compile':
            _git(args.repo, 'fetch', 'origin', 'gpt-dispatch')
            head = _git(args.repo, 'rev-parse', 'origin/gpt-dispatch')
            text = _git(args.repo, 'show', head + ':CENTRAL/CODEX_INPUT.md') + '\n'
            state = skill_router._parse_metadata(_git(args.repo, 'show', head + ':CENTRAL/CODEX_JOB_STATE.md'))
            metadata = skill_router._parse_metadata(text); metadata['input_blob'] = _git(args.repo, 'rev-parse', head + ':CENTRAL/CODEX_INPUT.md')
            bootstrap(args.repo, metadata, text)
            if state.get('execution_plan_path'):
                relative = 'TEMPORARY/' + metadata['task_id'] + '/execution-plan.json'
                if state['execution_plan_path'] != relative: raise PlanError('noncanonical active plan pointer')
                raw_plan = _git(args.repo, 'show', head + ':' + relative)
                if _git(args.repo, 'rev-parse', head + ':' + relative) != state.get('execution_plan_blob'):
                    raise PlanError('active plan blob mismatch')
                plan = json.loads(raw_plan)
                if args.inventory:
                    inventory = json.loads(args.inventory.read_text(encoding='utf8'))
                    if set(inventory['mutations']) != set(plan['scope_paths']): raise PlanError('changed inventory requires delta replan, not whole-task recompile')
            else:
                changed = _git(args.repo, 'diff', '--name-only', metadata['dispatch_base_commit'], '--').splitlines()
                changed += _git(args.repo, 'ls-files', '--others', '--exclude-standard').splitlines()
                if changed and set(changed) - _planner_bootstrap_repair_scope(args.repo, _bootstrap_repair_binding(metadata), state):
                    raise PlanError('canonical mutation occurred before exact plan publication')
                inventory = json.loads(args.inventory.read_text(encoding='utf8'))
                units = json.loads(args.units.read_text(encoding='utf8')) if args.units else None
                plan = compile_plan(args.repo, metadata, extract_intent(text), inventory, units=units)
            validate_publication(args.repo, plan, state, text)
            if not args.output or not args.output.resolve().is_relative_to((args.repo/'tools/.runtime/codex').resolve()):
                raise PlanError('compile output must remain an ignored runtime publication payload')
            args.output.write_text(json.dumps(plan, indent=2) + '\n', encoding='utf8')
            result = {'status': 'PASS', 'plan_sha256': plan['plan_sha256'], 'publish_required': True,
                      'canonical_mutations_allowed': False, 'expected_dispatch_head': head,
                      'publish_via': 'set_executor_status.ps1 -Action PLAN_ACCOUNTING -PlanPayloadPath <payload>'}
        elif args.command == 'verify-closure-compatibility':
            m=load_task_manifest(args.manifest); cp=json.loads((args.repo/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
            p=resolve_task_plan(args.repo,m,cp['current_task']); proof=m.get('terminal_review_overlay_proof',{})
            if (m.get('status')!='COMPLETE' or m.get('task_id')!=p['binding']['task_id']
                    or not proof.get(TERMINAL_CLOSURE_PROOF+'_consumption_commit')
                    or m.get('authorized_input_blob')!=p['binding']['input_blob'] or m.get('base_commit')!=p['binding']['base_commit']
                    or m.get('original_lock_commit')!=proof.get('dispatch_lock_commit')
                    or m.get('frozen_v62',{}).get('accepted_done')!=42 or m.get('scientific_execution_count')!=4
                    or m.get('executor_thread_id')!=p['binding']['executor_thread_id']
                    or any(cp['current_task'].get(k)!=p['binding'][v] for k,v in [('task_id','task_id'),('input_blob','input_blob'),
                        ('dispatch_base_commit','base_commit'),('executor_thread_id','executor_thread_id'),('execution_checkout','execution_checkout'),('target_repo','target_repo')])
                    or any(cp['current_task'].get(k)!=v for k,v in proof.items())):
                raise PlanError('terminal compatibility canonical terminal identity mismatch')
            verify_terminal_review_overlay_authority(args.repo,p,proof)
            result={'status':'PASS','scope':'exact authorized V62 terminal compatibility','plan_unchanged':True}
        elif args.command == 'verify-package':
            result = verify_package(args.repo, load_task_manifest(args.manifest))
        else:
            plan = json.loads(args.plan.read_text(encoding='utf8'))
            if args.command == 'verify-plan': result = verify_plan(plan)
            elif args.command == 'validate-publication':
                result = validate_publication(args.repo, plan, skill_router.read_metadata(args.state), args.input.read_text(encoding='utf8'))
                previous = json.loads(args.previous_plan.read_text(encoding='utf8')) if args.previous_plan else None
                validate_plan_transition(previous, plan)
            else: result = verify_terminal(plan, json.loads(args.facts.read_text(encoding='utf8')))
        print(json.dumps(result)); return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(json.dumps({'status': 'STOP', 'reason': str(exc), 'canonical_mutations_allowed': False})); return 2


if __name__ == '__main__': raise SystemExit(main())
