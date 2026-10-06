"""Reverse terminal-to-Module-Version completeness; no Candidate registry.

Typed source coverage is deterministic. Semantic review still owns whether a
diagnostic classification agrees with the research report and exact definition.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path, PureWindowsPath

POLICY = 'CENTRAL/WORKSPACE_POLICY.md'
MARKER = '<!-- MODEL_LIFECYCLE_COMPLETENESS: V1 -->'
TERMINAL = {'COMPLETE', 'BLOCKED', 'FAILED'}
MATERIAL = {'MATERIAL_CANDIDATE', 'BASELINE_CHANGE', 'CANDIDATE_DEFINITION_CHANGED'}
NONMATERIAL = {'DIAGNOSTIC_ONLY', 'REUSED_UNCHANGED', 'NO_MODEL_CHANGE'}
EVENT_TYPES = {'CANDIDATE_FORMED', 'BASELINE_CHANGED', 'CANDIDATE_DEFINITION_CHANGED',
               'CANDIDATE_DISPOSITION_CHANGED', 'RESEARCH_FINALIST', 'RESEARCH_BASELINE', 'RESEARCH_CANDIDATE'}
VERSION_ROW = re.compile(r'^\|\s*([^|]+?)\s*\|\s*`(MODEL/modules/[^`]+/MODULE_VERSION\.json)`\s*\|', re.M)


class Invalid(ValueError):
    pass


REFERENCE_PROVENANCE_MANIFEST = 'DATA/derived/gov_model_reference_ownership_slim_20260930/reference_provenance_manifest.json'


def validate_reference_successor(root, before, after, relative):
    """Import the migration guard only for its tagged successors."""
    try:
        from model_reference_ownership_audit import validate_successor
    except ModuleNotFoundError as error:
        if error.name != 'model_reference_ownership_audit':
            raise
        from tools.model_reference_ownership_audit import validate_successor
    return validate_successor(root, before, after, relative, read_json(root, REFERENCE_PROVENANCE_MANIFEST))


def require(condition, code):
    if not condition:
        raise Invalid(code)


def string(value):
    return isinstance(value, str) and bool(value.strip())


def file_path(root, relative):
    require(string(relative) and not Path(relative).is_absolute()
            and not PureWindowsPath(relative).is_absolute() and '\\' not in relative,
            'LIFECYCLE_INVALID_PATH:' + str(relative))
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()) and path.is_file(),
            'LIFECYCLE_EVIDENCE_MISSING_OR_OUTSIDE_REPO:' + relative)
    return path


def read_json(root, relative):
    payload = json.loads(file_path(root, relative).read_text(encoding='utf-8-sig'))
    require(isinstance(payload, dict), 'LIFECYCLE_INVALID_OBJECT:' + relative)
    return payload


def checked_bytes(root, binding):
    require(isinstance(binding, dict), 'LIFECYCLE_INVALID_EVIDENCE_BINDING')
    relative = binding.get('path')
    raw = file_path(root, relative).read_bytes()
    mode = binding.get('hash_mode')
    require(mode in {'RAW_BYTES', 'UTF8_LF'}, 'LIFECYCLE_INVALID_HASH_MODE:' + relative)
    if mode == 'UTF8_LF':
        raw.decode('utf-8-sig')
        raw = raw.replace(b'\r\n', b'\n')
    require(isinstance(binding.get('sha256'), str)
            and re.fullmatch('[a-f0-9]{64}', binding['sha256'])
            and hashlib.sha256(raw).hexdigest() == binding['sha256'],
            'LIFECYCLE_EVIDENCE_HASH_MISMATCH:' + relative)
    return raw


def source_records(root, binding):
    raw = checked_bytes(root, binding)
    fmt = binding.get('format')
    if fmt == 'csv':
        rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        key = binding.get('identity_column')
    elif fmt == 'json':
        rows = json.loads(raw)
        pointer = binding.get('records_pointer', '')
        require(isinstance(pointer, str) and (not pointer or pointer.startswith('/')),
                'LIFECYCLE_INVALID_RECORDS_POINTER')
        for part in pointer.split('/')[1:]:
            part = part.replace('~1', '/').replace('~0', '~')
            rows = rows[int(part)] if isinstance(rows, list) else rows[part]
        key = binding.get('identity_key')
    else:
        raise Invalid('LIFECYCLE_UNSUPPORTED_SOURCE_FORMAT:' + str(fmt))
    require(string(key) and isinstance(rows, list), 'LIFECYCLE_INVALID_SOURCE_RECORDS')
    require(all(isinstance(row, dict) and string(row.get(key)) for row in rows),
            'LIFECYCLE_SOURCE_IDENTITY_MISSING:' + binding['path'])
    return rows, key


def source_ids(root, binding):
    rows, key = source_records(root, binding)
    fmt = binding.get('format')
    materiality = binding.get('materiality_key')
    if materiality is None:
        return {row[key]: None for row in rows}  # Immutable legacy catalogs retain their schema.
    require(string(materiality), 'LIFECYCLE_SOURCE_MATERIALITY_KEY_MISSING:' + binding['path'])
    identities = {}
    for row in rows:
        value = row.get(materiality)
        if fmt == 'csv':
            require(value in {'true', 'false'}, 'LIFECYCLE_INVALID_SOURCE_MATERIALITY:' + binding['path'])
            value = value == 'true'
        require(type(value) is bool, 'LIFECYCLE_INVALID_SOURCE_MATERIALITY:' + binding['path'])
        identity = row[key]
        require(identity not in identities or identities[identity] == value,
                'LIFECYCLE_CONFLICTING_SOURCE_MATERIALITY:' + identity)
        identities[identity] = value
    # Multiple cost/grid observations may legitimately repeat a Candidate ID.
    return identities


def checked_formation_coverage(root, inventory, expected, classifications, events):
    """Bind classifications of original source pairs, not just synthetic event IDs."""
    coverage_sources = [b for b in inventory if b.get('role') == 'FORMATION_COVERAGE']
    require(coverage_sources, 'LIFECYCLE_FORMATION_COVERAGE_MISSING')
    coverage_paths = {b['path'] for b in coverage_sources}
    by_pair = {(r['source_path'], r['source_identity']): r for r in classifications}
    by_event = {event['event_id']: event for event in events}
    for row in classifications:
        if row['classification'] == 'BASELINE_CHANGE':
            require(by_event[row['event_id']].get('event_type') == 'BASELINE_CHANGED',
                    'LIFECYCLE_BASELINE_CLASSIFICATION_MISMATCH:' + row['event_id'])
        if row['classification'] == 'CANDIDATE_DEFINITION_CHANGED':
            require(by_event[row['event_id']].get('event_type') == 'CANDIDATE_DEFINITION_CHANGED',
                    'LIFECYCLE_DEFINITION_CLASSIFICATION_MISMATCH:' + row['event_id'])
    covered = set()
    covered_events = set()
    for binding in coverage_sources:
        require(string(binding.get('materiality_key')), 'LIFECYCLE_UNTYPED_FORMATION_COVERAGE')
        rows, key = source_records(root, binding)
        for row in rows:
            pair = (row.get('source_path'), row.get('source_identity'))
            require(all(string(p) for p in pair) and pair in expected
                    and pair[0] not in coverage_paths, 'LIFECYCLE_COVERAGE_TARGET_INVALID:' + str(pair))
            require(pair not in covered, 'LIFECYCLE_DUPLICATE_FORMATION_COVERAGE:' + str(pair))
            covered.add(pair)
            require({'expected_classification', 'expected_event_id', 'expected_event_type'}.issubset(row),
                    'LIFECYCLE_COVERAGE_FIELDS_MISSING:' + str(pair))
            classification = row['expected_classification']
            eid = row['expected_event_id']
            event_type = row['expected_event_type']
            require(classification in MATERIAL | NONMATERIAL, 'LIFECYCLE_COVERAGE_CLASSIFICATION_INVALID:' + str(pair))
            require(expected[(binding['path'], row[key])] == (classification in MATERIAL),
                    'LIFECYCLE_COVERAGE_MATERIALITY_CONTRADICTION:' + str(pair))
            for declared_pair in (pair, (binding['path'], row[key])):
                declared = by_pair[declared_pair]
                require(declared.get('classification') == classification and declared.get('event_id') == eid,
                        'LIFECYCLE_SOURCE_EXPECTATION_MISMATCH:' + str(declared_pair))
            if classification in MATERIAL:
                require(string(eid) and eid in by_event and event_type in EVENT_TYPES,
                        'LIFECYCLE_COVERAGE_EVENT_INVALID:' + str(pair))
                require(by_event[eid].get('event_type') == event_type,
                        'LIFECYCLE_EVENT_TYPE_MISMATCH:' + eid)
                require((classification == 'BASELINE_CHANGE') == (event_type == 'BASELINE_CHANGED'),
                        'LIFECYCLE_BASELINE_CLASSIFICATION_MISMATCH:' + eid)
                if classification == 'CANDIDATE_DEFINITION_CHANGED':
                    require(event_type == 'CANDIDATE_DEFINITION_CHANGED', 'LIFECYCLE_DEFINITION_CLASSIFICATION_MISMATCH:' + eid)
                covered_events.add(eid)
            else:
                require(eid is None and event_type is None, 'LIFECYCLE_NONMATERIAL_EXPECTED_EVENT:' + str(pair))
    untyped_pairs = {pair for pair, material in expected.items() if material is None}
    require(untyped_pairs.issubset(covered), 'LIFECYCLE_UNTYPED_SOURCE_COVERAGE_MISSING')
    require(covered_events == set(by_event), 'LIFECYCLE_EXPECTED_EVENT_TYPE_COVERAGE_MISMATCH')


def check_baseline_authorization(root, event, scope, owner, candidate):
    if event['event_type'] != 'BASELINE_CHANGED':
        return
    evidence = event.get('baseline_authorization_evidence')
    require(isinstance(evidence, dict), 'LIFECYCLE_BASELINE_AUTHORIZATION_EVIDENCE_MISSING:' + event['event_id'])
    checked_bytes(root, evidence)
    validation = owner['validation']
    if validation.get('kind') == 'HISTORICAL_LIFECYCLE_RECONCILIATION':
        provenance = candidate.get('historical_provenance')
        historical_event = validation.get('historical_event')
        require(isinstance(provenance, dict) and isinstance(historical_event, dict)
                and all(string(provenance.get(k)) and provenance[k] == historical_event.get(k)
                        for k in ('commit', 'task_id', 'effective_job'))
                and re.fullmatch('[a-f0-9]{40}', provenance['commit']),
                'LIFECYCLE_HISTORICAL_BASELINE_PROVENANCE_MISSING:' + event['event_id'])
        definition = candidate.get('definition', {})
        require(isinstance(definition, dict) and evidence['path'] in definition.get('source_evidence', []),
                'LIFECYCLE_HISTORICAL_BASELINE_DECISION_NOT_BOUND:' + event['event_id'])
    else:
        approvals = scope.get('research_baseline_authorizations', [])
        require(isinstance(approvals, list), 'LIFECYCLE_INVALID_BASELINE_AUTHORIZATIONS')
        matches = [a for a in approvals if isinstance(a, dict) and a.get('event_id') == event['event_id']
                   and a.get('candidate_id') == event['candidate_id']]
        require(len(matches) == 1 and matches[0].get('approved') is True
                and matches[0].get('decision_evidence') == evidence,
                'LIFECYCLE_NEW_BASELINE_NOT_AUTHORIZED:' + event['event_id'])


def snapshot(root, relative):
    require(string(relative) and re.fullmatch(r'MODEL/modules/[^/]+/V[1-9][0-9]*/MODULE_VERSION\.json', relative),
            'LIFECYCLE_INVALID_SNAPSHOT_PATH:' + str(relative))
    obj = read_json(root, relative)
    required = {'schema', 'module', 'version', 'architecture_version', 'lanes',
                'freeze', 'candidates', 'reference_dependencies', 'validation'}
    require(not required.difference(obj), 'LIFECYCLE_INCOMPLETE_SNAPSHOT:' + relative)
    # Legacy roots used identity; normalize the loaded value, never their bytes.
    if relative.split('/')[-2] in {'V1', 'V2'} and isinstance(obj['candidates'], list):
        obj['candidates'] = [{**candidate, 'candidate_id': candidate.get('candidate_id', candidate.get('identity'))}
                             if isinstance(candidate, dict) else candidate for candidate in obj['candidates']]
    require(isinstance(obj['lanes'], dict) and obj['lanes']
            and isinstance(obj['freeze'], dict) and isinstance(obj['candidates'], list)
            and all(isinstance(c, dict) and string(c.get('candidate_id')) for c in obj['candidates'])
            and isinstance(obj['reference_dependencies'], dict)
            and set(obj['reference_dependencies']) == set(obj['lanes'])
            and isinstance(obj['validation'], dict), 'LIFECYCLE_INVALID_SNAPSHOT:' + relative)
    ids = [c['candidate_id'] for c in obj['candidates']]
    require(len(ids) == len(set(ids)), 'LIFECYCLE_DUPLICATE_CANDIDATE:' + relative)
    require(obj['validation'].get('status') == 'PASS'
            and obj['validation'].get('reference_completeness') == 'PASS'
            and string(obj['validation'].get('transaction_id')),
            'LIFECYCLE_UNVALIDATED_SNAPSHOT:' + relative)
    require(obj['version'] == relative.split('/')[-2], 'LIFECYCLE_VERSION_PATH_MISMATCH:' + relative)
    return obj


def historical_nominal_definition_owners(root, manifest, chains, inventory):
    """Prove the twelve approved immutable-definition/disposition-owner pairs.

    This historical transaction changes only disposition/evidence. Every other
    event retains the ordinary single-owner reference predicate.
    """
    task = 'JOB4-CAPITAL-ROTATION-REOPEN-20261002'
    prefix = task+'::W13_NOMINAL_BAND_G_REJECTED::'
    if manifest.get('task_id') != task: return {}
    events = manifest['model_lifecycle']['events']
    selected = [e for e in events if e.get('event_id','').startswith(prefix)]
    if not selected: return {}
    seeds = ('BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1','BOOK_I20_R1_BROAD_HURDLE_ONLY_V1')
    bands = ('FULL_B10_V2','HYBRID_B10_V2','FULL_B25_V2','HYBRID_B25_V2','HYBRID_M65_B25_V2','HYBRID_M70_I_B25_V2')
    suffixes = {s+'::'+b for s in seeds for b in bands}
    expected = {prefix+s for s in suffixes}
    require(len(selected) == 12 and {e['event_id'] for e in selected} == expected,
            'LIFECYCLE_HISTORICAL_DISPOSITION_EVENT_SET_INVALID')
    old_path = 'MODEL/modules/Portfolio_Execution/V32/MODULE_VERSION.json'
    new_path = 'MODEL/modules/Portfolio_Execution/V33/MODULE_VERSION.json'
    chain = chains.get('Portfolio / Execution',{})
    require(old_path in chain and new_path in chain and chain[new_path].get('previous_version') == old_path,
            'LIFECYCLE_HISTORICAL_DEFINITION_LINEAGE_INVALID')
    before,after = chain[old_path],chain[new_path]
    transaction_id = task+'::W13_FEASIBLE_BAND_FORMATION'
    evidence = 'RESULTS/'+task+'/w13-feasible-band-model-transaction.json'
    failure = 'RESULTS/'+task+'/w13-main-routing-comparison.json'
    disposition = 'FAIL_CLOSED_AGGREGATE_G_BAND_CONFLICT__ORIGINAL_DEFINITION_RETAINED__NOT_ADOPTED'
    bindings = [b for b in inventory if b.get('path') == evidence]
    require(len(bindings) == 1, 'LIFECYCLE_HISTORICAL_TRANSACTION_PROOF_MISSING')
    transaction = json.loads(checked_bytes(root,bindings[0]))
    records = transaction.get('records',[])
    record_rows = [r for r in records if isinstance(r,dict) and r.get('event_id','').startswith(prefix)]
    validation = after['validation']
    require(transaction.get('task_id') == task and transaction.get('input_blob') == manifest.get('authorized_input_blob')
            and transaction.get('base_commit') == manifest.get('base_commit')
            and transaction.get('transaction_id') == transaction_id and transaction.get('primary_owner') == new_path
            and transaction.get('requires_model_version') is True
            and type(transaction.get('candidate_disposition_change_count')) is int and transaction['candidate_disposition_change_count'] == 12
            and len(record_rows) == 12 and {r['event_id'] for r in record_rows} == expected
            and validation.get('task_id') == task and validation.get('transaction_id') == transaction_id
            and validation.get('kind') == 'JOB4_DISTINCT_G_FEASIBLE_BAND_AND_ORIGINAL_DISPOSITIONS'
            and validation.get('evidence') == evidence,
            'LIFECYCLE_HISTORICAL_TRANSACTION_PROOF_INVALID')
    old_candidates = {c['candidate_id']:c for c in before['candidates']}
    new_candidates = {c['candidate_id']:c for c in after['candidates']}
    result = {}
    for event in selected:
        eid = event['event_id']; suffix = eid[len(prefix):]; cid = 'JOB4_ROUTING_CELL::'+suffix
        formation = [e for e in events if e.get('event_id') == task+'::W13_ROUTING_CELL_FORMED::'+suffix]
        require(event.get('candidate_id') == cid and event.get('event_type') == 'CANDIDATE_DISPOSITION_CHANGED'
                and event.get('transaction_id') == transaction_id and len(formation) == 1
                and formation[0].get('candidate_id') == cid and formation[0].get('event_type') == 'CANDIDATE_FORMED'
                and formation[0].get('transaction_id') == task+'::W13_MAIN_ROUTING_FORMATION'
                and event.get('snapshots') == transaction.get('snapshots'),
                'LIFECYCLE_HISTORICAL_EVENT_TRANSACTION_INVALID:'+eid)
        original_bindings = [b for b in formation[0].get('snapshots',[]) if b.get('path') == old_path]
        current_bindings = [b for b in event['snapshots'] if b.get('path') == new_path]
        require(len(original_bindings) == len(current_bindings) == 1,
                'LIFECYCLE_HISTORICAL_OWNER_HASH_PROOF_MISSING:'+eid)
        checked_bytes(root,original_bindings[0]);checked_bytes(root,current_bindings[0])
        original = old_candidates.get(cid,{}); current = new_candidates.get(cid,{})
        require(original.get('candidate_id') == current.get('candidate_id') == cid
                and any(original.get(k) for k in ('definition','definition_parameters','reproducible_definition'))
                and not original.get('canonical_candidate_snapshot') and not current.get('canonical_candidate_snapshot')
                and {k:v for k,v in original.items() if k not in {'disposition','evidence'}}
                    == {k:v for k,v in current.items() if k not in {'disposition','evidence'}}
                and original.get('disposition') != current.get('disposition') == disposition
                and current.get('evidence') == failure,
                'LIFECYCLE_HISTORICAL_DEFINITION_CHANGED:'+cid)
        row = next(r for r in record_rows if r['event_id'] == eid)
        require(row.get('candidate_id') == cid and row.get('event_type') == event['event_type']
                and row.get('source_identity') == suffix+'::G_GUARD_REJECTED' and row.get('requires_model_version') is True
                and row.get('disposition') == disposition and row.get('failure_reference') == failure,
                'LIFECYCLE_HISTORICAL_DISPOSITION_PROOF_INVALID:'+eid)
        result[eid] = old_path
    return result


def latest_chains(root):
    latest = file_path(root, 'MODEL/LATEST_MODEL.md').read_text(encoding='utf-8')
    chains = {}
    for module, relative in VERSION_ROW.findall(latest):
        module = module.strip()
        require(module not in chains, 'LIFECYCLE_DUPLICATE_LATEST_MODULE:' + module)
        chain = {}
        while relative:
            require(relative not in chain, 'LIFECYCLE_PREDECESSOR_CYCLE:' + relative)
            obj = snapshot(root, relative)
            require(obj['module'] == module, 'LIFECYCLE_PREDECESSOR_MODULE_MISMATCH:' + relative)
            chain[relative] = obj
            previous = obj.get('previous_version')
            # Immutable pre-guard V1/V2 are valid lineage roots; new snapshots are not.
            require(previous is not None or int(obj['version'][1:]) <= 2,
                    'LIFECYCLE_PREDECESSOR_MISSING:' + relative)
            if previous is not None:
                require(string(previous), 'LIFECYCLE_INVALID_PREDECESSOR:' + relative)
                prior = snapshot(root, previous)
                require(int(prior['version'][1:]) + 1 == int(obj['version'][1:]),
                        'LIFECYCLE_NON_SEQUENTIAL_VERSION:' + relative)
                require(set(prior['lanes']) == set(obj['lanes']),
                        'LIFECYCLE_INCOMPLETE_INHERITED_LANES:' + relative)
            relative = previous
        chains[module] = chain
    require(chains, 'LIFECYCLE_EMPTY_LATEST_COMPOSITION')
    return chains


def _candidate_owner(payload, candidate_id, fragment=None):
    """Resolve one canonical row, never a parent/reference carrying just an ID."""
    if fragment and fragment.startswith('/'):
        for part in fragment.split('/')[1:]:
            part = part.replace('~1','/').replace('~0','~')
            payload = payload[int(part)] if isinstance(payload,list) else payload[part]
        require(isinstance(payload,dict) and payload.get('candidate_id') == candidate_id
                and isinstance(payload.get('definition'),dict), 'RESEARCH_RECORD_OWNER_IDENTITY_MISMATCH')
        return payload
    require(fragment in {None, candidate_id}, 'RESEARCH_RECORD_OWNER_FRAGMENT_MISMATCH')
    matches = []
    def visit(value):
        if isinstance(value,dict):
            if value.get('candidate_id') == candidate_id and isinstance(value.get('definition'),dict):
                matches.append(value)
            for child in value.values(): visit(child)
        elif isinstance(value,list):
            for child in value: visit(child)
    visit(payload)
    require(len(matches) == 1, 'RESEARCH_RECORD_OWNER_IDENTITY_AMBIGUOUS')
    return matches[0]


def audit_research_records(root, records, *, task_id):
    """Lightweight prospective Candidates own definitions, evidence and disposition.

    Promotion/material architecture events still use the full snapshot path.
    This procedure neither registers a current composition nor rewrites history.
    """
    try:
        require(isinstance(records, list), 'RESEARCH_RECORDS_MISSING')
        ids = [r.get('candidate_id') for r in records if isinstance(r, dict)]
        require(len(ids) == len(records) and all(string(i) for i in ids)
                and len(ids) == len(set(ids)), 'RESEARCH_RECORD_IDENTITY_AMBIGUOUS')
        for row in records:
            cid = row['candidate_id']
            require(row.get('task_id') == task_id, 'RESEARCH_RECORD_FOREIGN_TASK:'+cid)
            require(isinstance(row.get('definition'), dict) and row['definition']
                    and isinstance(row.get('parameters'), dict), 'RESEARCH_RECORD_DEFINITION_MISSING:'+cid)
            require(row.get('disposition') in {'REJECTED', 'RETAINED', 'RESEARCH_ONLY', 'SURVIVOR'},
                    'RESEARCH_RECORD_REQUIRES_FULL_SNAPSHOT:'+cid)
            require(not row.get('material_architecture_change') and not row.get('baseline_adoption')
                    and not row.get('promotion') and not row.get('current_composition_owner'),
                    'RESEARCH_RECORD_CANNOT_OWN_CURRENT_COMPOSITION:'+cid)
            for key in ('definition_owner', 'evidence_owner', 'disposition_owner'):
                owner = row.get(key)
                require(string(owner) and len(owner.split('#')) <= 2, 'RESEARCH_RECORD_OWNER_MISSING:'+key)
                relative = owner.split('#')[0]
                require(not Path(relative).is_absolute() and not PureWindowsPath(relative).is_absolute()
                        and '\\' not in relative and '..' not in Path(relative).parts,
                        'RESEARCH_RECORD_OWNER_OUTSIDE_REPO:'+key)
            try: from job_controller import _decision_json
            except ModuleNotFoundError: from tools.job_controller import _decision_json
            for owner_key,fields,hash_key in [
                ('definition_owner',('candidate_id','task_id','definition','parameters'),'definition_sha256'),
                ('disposition_owner',('candidate_id','task_id','disposition'),'disposition_sha256')]:
                relative,separator,fragment = row[owner_key].partition('#')
                require(separator and fragment, 'RESEARCH_RECORD_OWNER_FRAGMENT_MISSING:'+owner_key)
                owner = _candidate_owner(_decision_json(file_path(root,relative).read_bytes()),cid,fragment)
                declared = {k:row[k] for k in fields}
                require(declared == {k:owner.get(k) for k in fields}, 'RESEARCH_RECORD_OWNER_CONTENT_MISMATCH:'+owner_key)
                # A self-owning terminal row uses this finite semantic projection;
                # whole-file input/result and parent evidence retain exact hashes.
                expected_hash = hashlib.sha256(json.dumps(declared,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
                require(row.get(hash_key) == expected_hash, 'RESEARCH_RECORD_OWNER_HASH_MISMATCH:'+owner_key)
            require(row['evidence_owner'] in [b.get('path') for b in row.get('result_bindings', [])],
                    'RESEARCH_RECORD_EVIDENCE_OWNER_MISMATCH:'+cid)
            parents = row.get('parents')
            require(isinstance(parents, list), 'RESEARCH_RECORD_PARENTS_MISSING:'+cid)
            parent_ids = []
            for parent in parents:
                require(isinstance(parent, dict) and string(parent.get('candidate_id')),
                        'RESEARCH_RECORD_PARENT_BINDING_MISSING:'+cid)
                parent_ids.append(parent['candidate_id'])
                raw = checked_bytes(root, {**parent, 'hash_mode':parent.get('hash_mode', 'RAW_BYTES')})
                _candidate_owner(_decision_json(raw),parent['candidate_id'],parent.get('record_pointer'))
            require(cid not in parent_ids and len(parent_ids) == len(set(parent_ids)),
                    'RESEARCH_RECORD_PARENT_CYCLE_OR_DUPLICATE:'+cid)
            for key in ('input_bindings', 'result_bindings'):
                bindings = row.get(key)
                require(isinstance(bindings, list) and bindings, 'RESEARCH_RECORD_BINDINGS_MISSING:'+key)
                require(len({b.get('path') for b in bindings}) == len(bindings), 'RESEARCH_RECORD_BINDINGS_DUPLICATE:'+key)
                for binding in bindings:
                    checked_bytes(root, {**binding, 'hash_mode':binding.get('hash_mode', 'RAW_BYTES')})
        edges = {r['candidate_id']:{p['candidate_id'] for p in r['parents']} & set(ids) for r in records}
        remaining = set(ids)
        while remaining:
            ready = {i for i in remaining if not edges[i] & remaining}
            require(ready, 'RESEARCH_RECORD_PARENT_CYCLE')
            remaining -= ready
        return []
    except (Invalid, OSError, ValueError, KeyError, TypeError) as exc:
        return [str(exc) if isinstance(exc, Invalid) else 'RESEARCH_RECORD_MALFORMED:'+type(exc).__name__]


def audit_terminal_lifecycle(root, manifest, scope):
    """Validate one exact terminal package, returning fail-closed issue strings."""
    try:
        require(isinstance(manifest, dict) and isinstance(scope, dict), 'LIFECYCLE_INVALID_TERMINAL')
        for key in ('task_id', 'mainline_job', 'status', 'terminal_evidence'):
            require(string(scope.get(key)) and manifest.get(key) == scope[key],
                    'LIFECYCLE_TERMINAL_IDENTITY_MISMATCH:' + key)
        require(scope['status'] in TERMINAL, 'LIFECYCLE_NOT_TERMINAL')
        file_path(root, scope['terminal_evidence'])
        block = manifest.get('model_lifecycle')
        require(isinstance(block, dict), 'MISSING_MODEL_LIFECYCLE_DECLARATION')
        require(block.get('schema_version') in {1, 2}, 'LIFECYCLE_INVALID_SCHEMA')
        disposition = block.get('disposition')
        require(disposition in {'MODEL_EVENTS_REGISTERED', 'NO_MODEL_EVENT', 'RESEARCH_RECORDS_REGISTERED'}, 'LIFECYCLE_INVALID_DISPOSITION')
        inventory = block.get('evidence_inventory')
        classifications = block.get('source_dispositions')
        events = block.get('events')
        require(isinstance(inventory, list) and inventory and all(isinstance(x, dict) for x in inventory),
                'LIFECYCLE_EVIDENCE_INVENTORY_MISSING')
        require(isinstance(classifications, list) and all(isinstance(x, dict) for x in classifications)
                and isinstance(events, list) and all(isinstance(x, dict) for x in events),
                'LIFECYCLE_INVALID_DECLARATION_LISTS')
        anchored = scope.get('model_lifecycle_evidence')
        require(isinstance(anchored, list) and anchored and all(string(p) for p in anchored)
                and len(anchored) == len(set(anchored)), 'LIFECYCLE_CONTRACT_EVIDENCE_MISSING')
        paths = [binding.get('path') for binding in inventory]
        require(all(string(p) for p in paths) and len(paths) == len(set(paths))
                and set(paths) == set(anchored), 'LIFECYCLE_EVIDENCE_INVENTORY_MISMATCH')
        expected = {(binding['path'], identity): material for binding in inventory
                    for identity, material in source_ids(root, binding).items()}
        require(any(material is not None for material in expected.values()), 'LIFECYCLE_TYPED_FORMATION_EVIDENCE_MISSING')
        actual = set()
        material_events = set()
        typed_material_events = set()
        for row in classifications:
            pair = (row.get('source_path'), row.get('source_identity'))
            require(all(string(x) for x in pair), 'LIFECYCLE_INVALID_SOURCE_DISPOSITION')
            require(pair not in actual, 'LIFECYCLE_DUPLICATE_SOURCE_DISPOSITION:' + str(pair))
            actual.add(pair)
            kind = row.get('classification')
            require(kind in MATERIAL | NONMATERIAL, 'LIFECYCLE_UNKNOWN_CLASSIFICATION:' + str(kind))
            if pair in expected and expected[pair] is not None:
                require((kind in MATERIAL) == expected[pair], 'LIFECYCLE_FALSE_SOURCE_DISPOSITION:' + str(pair))
            if kind in MATERIAL:
                require(string(row.get('event_id')), 'LIFECYCLE_UNREGISTERED_CANDIDATE:' + str(pair))
                material_events.add(row['event_id'])
                if expected.get(pair) is True:
                    typed_material_events.add(row['event_id'])
            else:
                require(string(row.get('reason')) and not row.get('event_id'), 'LIFECYCLE_UNEVIDENCED_NONCANDIDATE:' + str(pair))
        require(actual == set(expected), 'LIFECYCLE_SOURCE_COVERAGE_MISMATCH')
        ids = [event.get('event_id') for event in events]
        require(all(string(e) for e in ids) and len(ids) == len(set(ids)), 'LIFECYCLE_INVALID_OR_DUPLICATE_EVENT_ID')
        require(set(ids) == material_events, 'LIFECYCLE_UNREGISTERED_CANDIDATE')
        require(set(ids) == typed_material_events, 'LIFECYCLE_TYPED_EVENT_COVERAGE_MISMATCH')
        checked_formation_coverage(root, inventory, expected, classifications, events)
        research = [e for e in events if e.get('record_format') == 'RESEARCH_RECORD_V1']
        require(not research or block['schema_version'] == 2, 'RESEARCH_RECORD_REQUIRES_PROSPECTIVE_SCHEMA')
        require(all(e.get('event_type') == 'RESEARCH_CANDIDATE' and not e.get('snapshots') for e in research),
                'RESEARCH_RECORD_CANNOT_REPLACE_MODEL_EVENT')
        research_errors = audit_research_records(root, research, task_id=manifest['task_id'])
        require(not research_errors, ';'.join(research_errors))
        snapshot_events = [e for e in events if e not in research]
        require(not any(e.get('event_type') == 'RESEARCH_CANDIDATE' for e in snapshot_events),
                'RESEARCH_RECORD_FORMAT_MISSING')
        require(disposition != 'RESEARCH_RECORDS_REGISTERED' or
                (block['schema_version'] == 2 and research and not snapshot_events),
                'RESEARCH_RECORD_DISPOSITION_MISMATCH')
        chains = latest_chains(root)
        historical_definitions = historical_nominal_definition_owners(root,manifest,chains,inventory)
        observed_task_events = set()
        declared_candidate_bindings = {(binding.get('path'), event.get('candidate_id'))
                                       for event in snapshot_events for binding in event.get('snapshots', [])
                                       if isinstance(binding, dict)}
        all_lineage_paths = {path for chain in chains.values() for path in chain}
        for path in sorted((root / 'MODEL/modules').glob('*/V*/MODULE_VERSION.json')):
            obj = read_json(root, path.relative_to(root).as_posix())
            validation = obj.get('validation', {})
            require(isinstance(validation, dict), 'LIFECYCLE_INVALID_SNAPSHOT_VALIDATION')
            if validation.get('task_id') == manifest['task_id']:
                require(path.relative_to(root).as_posix() in all_lineage_paths,
                        'LIFECYCLE_TASK_SNAPSHOT_NOT_IN_LATEST_LINEAGE:' + path.relative_to(root).as_posix())
                observed = validation.get('event_ids')
                require(isinstance(observed, list) and all(string(x) for x in observed), 'LIFECYCLE_INVALID_SNAPSHOT_EVENT_IDS')
                observed_task_events.update(observed)
                relative = path.relative_to(root).as_posix()
                previous = obj.get('previous_version')
                require(string(previous), 'LIFECYCLE_PREDECESSOR_MISSING:' + relative)
                prior_snapshot = snapshot(root, previous)
                current_snapshot = snapshot(root, relative)
                before_candidates = {c['candidate_id']: c for c in prior_snapshot['candidates']}
                after_candidates = {c['candidate_id']: c for c in current_snapshot['candidates']}
                changed_candidates = {cid for cid in before_candidates.keys() | after_candidates.keys()
                                      if before_candidates.get(cid) != after_candidates.get(cid)}
                if validation.get('kind') == 'REFERENCE_OWNERSHIP_SLIM_ONLY':
                    require(not observed, 'LIFECYCLE_REPRESENTATION_HAS_EVENTS:' + relative)
                    require(not validate_reference_successor(root, prior_snapshot, current_snapshot, relative),
                            'LIFECYCLE_REPRESENTATION_PARITY_FAILED:' + relative)
                else:
                    require(all((relative, cid) in declared_candidate_bindings for cid in changed_candidates),
                            'LIFECYCLE_UNDECLARED_SNAPSHOT_CANDIDATE_DELTA:' + relative)
                    if not observed:
                        require(all(current_snapshot[key] == prior_snapshot[key] for key in ('lanes', 'freeze', 'candidates')),
                                'LIFECYCLE_FALSE_NO_EVENT_SNAPSHOT_DELTA:' + relative)
        require(observed_task_events == {e['event_id'] for e in snapshot_events}, 'LIFECYCLE_SNAPSHOT_EVENT_COVERAGE_MISMATCH')
        if disposition == 'NO_MODEL_EVENT':
            assertion = block.get('no_candidate_assertion')
            require(not events and isinstance(assertion, dict) and string(assertion.get('reason'))
                    and all(type(assertion.get(k)) is int and assertion[k] == 0 for k in
                            ('formation_count', 'baseline_change_count', 'candidate_definition_change_count')),
                    'LIFECYCLE_FALSE_NO_CANDIDATE_ASSERTION')
        else:
            require(events and block.get('no_candidate_assertion') is None, 'LIFECYCLE_EMPTY_OR_CONTRADICTORY_EVENTS')
        for event in snapshot_events:
            eid = event['event_id']
            cid = event.get('candidate_id')
            tid = event.get('transaction_id')
            require(string(cid) and string(tid) and event.get('event_type') in EVENT_TYPES,
                    'LIFECYCLE_INVALID_EVENT:' + eid)
            bindings = event.get('snapshots')
            require(isinstance(bindings, list) and bindings and all(isinstance(b, dict) for b in bindings),
                    'LIFECYCLE_EVENT_SNAPSHOTS_MISSING:' + eid)
            bound = {}
            owners = []
            modules = set()
            for binding in bindings:
                relative = binding.get('path')
                module = binding.get('module')
                require(string(module) and module not in modules, 'LIFECYCLE_DUPLICATE_EVENT_MODULE:' + eid)
                modules.add(module)
                checked_bytes(root, binding)
                require(relative in chains.get(module, {}), 'LIFECYCLE_SNAPSHOT_NOT_IN_LATEST_LINEAGE:' + str(relative))
                obj = chains[module][relative]
                validation = obj['validation']
                require(validation.get('transaction_id') == tid and eid in validation.get('event_ids', [])
                        and validation.get('task_id') == manifest['task_id'], 'LIFECYCLE_TRANSACTION_MISMATCH:' + relative)
                candidates = [c for c in obj['candidates'] if c['candidate_id'] == cid]
                require(len(candidates) == 1, 'LIFECYCLE_CANDIDATE_MISSING_FROM_SNAPSHOT:' + relative + ':' + cid)
                candidate = candidates[0]
                bound[relative] = candidate
                if not candidate.get('canonical_candidate_snapshot'):
                    require(any(candidate.get(k) for k in ('definition', 'definition_parameters', 'reproducible_definition')),
                            'LIFECYCLE_CANDIDATE_DEFINITION_MISSING:' + cid)
                    owners.append(relative)
                previous = obj.get('previous_version')
                if previous and obj['freeze'] != snapshot(root, previous)['freeze']:
                    authority = read_json(root, 'CENTRAL/MAINLINE_AUTHORIZATION.json')
                    require(validation.get('kind') == 'FREEZE_PROMOTION' and authority.get('freeze_authorized') is True,
                            'LIFECYCLE_UNAUTHORIZED_FREEZE_DELTA:' + relative)
            require(len(owners) == 1, 'LIFECYCLE_CANDIDATE_OWNER_AMBIGUOUS:' + eid)
            check_baseline_authorization(root, event, scope, snapshot(root, owners[0]), bound[owners[0]])
            for relative, candidate in bound.items():
                if relative != owners[0]:
                    reference = candidate.get('canonical_candidate_snapshot')
                    historical_reference = (eid in historical_definitions and historical_definitions[eid] == reference
                        and owners[0] == 'MODEL/modules/Portfolio_Execution/V33/MODULE_VERSION.json'
                        and candidate.get('ownership') == 'DOWNSTREAM_CANONICAL_REFERENCE'
                        and all(candidate.get(k) == bound[owners[0]].get(k) for k in ('disposition','evidence')))
                    require(reference == owners[0] or historical_reference, 'LIFECYCLE_CANDIDATE_OWNER_REFERENCE_INVALID:' + relative)
                    require(not any(candidate.get(k) for k in ('definition', 'definition_parameters', 'reproducible_definition')),
                            'LIFECYCLE_DUPLICATE_CANDIDATE_TRUTH:' + relative)
            # Catch an affected module being silently omitted from the event binding.
            affected = {path for chain in chains.values() for path, obj in chain.items()
                        if obj['validation'].get('transaction_id') == tid and eid in obj['validation'].get('event_ids', [])}
            require(affected == set(bound), 'LIFECYCLE_EVENT_MODULE_COVERAGE_MISMATCH:' + eid)
        return []
    except (Invalid, OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        return [str(exc) if isinstance(exc, Invalid) else 'LIFECYCLE_MALFORMED_EVIDENCE:' + type(exc).__name__]


def terminal_scope(contract, task_id, *, root=None):
    """Never accidentally use the preserved research terminal for a governance task."""
    require(isinstance(contract, dict), 'LIFECYCLE_INVALID_CONTRACT')
    scopes = [contract]
    if isinstance(contract.get('governance_reopen'), dict):
        scopes.append({**contract['governance_reopen'],
                       'mainline_job': contract['governance_reopen'].get('mainline_job', contract.get('mainline_job'))})
    matches = [scope for scope in scopes if scope.get('task_id') == task_id]
    require(len(matches) == 1, 'LIFECYCLE_TERMINAL_TASK_SCOPE_MISSING_OR_AMBIGUOUS:' + str(task_id))
    scope=matches[0]
    if (root is not None and scope.get('schema_version')==3
            and scope.get('status') in {'BLOCKED','FAILED'}):
        current=scope.get('current_task',{})
        manifest=read_json(root,scope['terminal_manifest'])
        if manifest.get('user_pause_blocked',{}).get('lineage_projection_repair'):
            require(all(current.get(k)==scope.get(k) for k in ('task_id','status','mainline_job'))
                    and current.get('dispatch_base_commit')==scope.get('base_commit'),
                    'LIFECYCLE_PAUSE_PROJECTION_FOREIGN_TASK')
            try:
                from tools.execution_planner import verify_user_pause_blocked
            except ModuleNotFoundError:
                from execution_planner import verify_user_pause_blocked
            proof=verify_user_pause_blocked(root,manifest)
            approval=proof.get('carried_baseline_authorization')
            require(isinstance(approval,dict) and current.get('research_baseline_authorizations')==[approval]
                    and 'research_baseline_authorizations' not in scope,
                    'LIFECYCLE_PAUSE_PROJECTION_AUTHORIZATION_MISMATCH')
            scope={**scope,'research_baseline_authorizations':[approval]}
    return scope


def audit_snapshot_changes(root, base, task_id):
    """New snapshots cannot evade the transaction by forging validation.task_id."""
    available = subprocess.run(['git', 'rev-parse', '--verify', base + '^{commit}'], cwd=root, capture_output=True)
    if available.returncode:
        return  # Isolated non-Git fixtures; an explicit unavailable CI base fails above.
    diff = subprocess.run(['git', '-c', 'core.quotepath=false', 'diff', '--name-only', base, '--', 'MODEL/modules'],
                          cwd=root, capture_output=True, text=True, encoding='utf-8')
    untracked = subprocess.run(['git', '-c', 'core.quotepath=false', 'ls-files', '--others', '--exclude-standard', '--', 'MODEL/modules'],
                               cwd=root, capture_output=True, text=True, encoding='utf-8')
    require(diff.returncode == 0 and untracked.returncode == 0, 'LIFECYCLE_SNAPSHOT_CHANGE_ENUMERATION_FAILED')
    paths = set(diff.stdout.splitlines()) | set(untracked.stdout.splitlines())
    for relative in sorted(paths):
        if not re.fullmatch(r'MODEL/modules/[^/]+/V[1-9][0-9]*/MODULE_VERSION\.json', relative):
            continue
        prior = subprocess.run(['git', 'show', base + ':' + relative], cwd=root, capture_output=True)
        if prior.returncode == 0:
            current = root / relative
            require(current.is_file() and current.read_bytes().replace(b'\r\n', b'\n') == prior.stdout.replace(b'\r\n', b'\n'),
                    'LIFECYCLE_IMMUTABLE_SNAPSHOT_CHANGED:' + relative)
            continue
        obj = snapshot(root, relative)
        validation = obj['validation']
        require(validation.get('task_id') == task_id, 'LIFECYCLE_NEW_SNAPSHOT_TASK_MISMATCH:' + relative)
        if validation.get('kind') == 'REFERENCE_OWNERSHIP_SLIM_ONLY':
            require(validation.get('event_ids') == [], 'LIFECYCLE_REPRESENTATION_EVENTS_INVALID:' + relative)
            before = snapshot(root, obj.get('previous_version'))
            require(not validate_reference_successor(root, before, obj, relative),
                    'LIFECYCLE_REPRESENTATION_PARITY_FAILED:' + relative)
        else:
            require(isinstance(validation.get('event_ids'), list) and validation['event_ids']
                    and all(string(eid) for eid in validation['event_ids']), 'LIFECYCLE_NEW_SNAPSHOT_EVENTS_MISSING:' + relative)


def audit_lifecycle(root, *, task_id=None, status=None, evidence=None, manifest_path=None, base=None):
    try:
        root = root.resolve()
        policy = root / POLICY
        current = policy.read_text(encoding='utf-8') if policy.is_file() else ''
        explicit_base = base is not None
        base = base or 'HEAD'
        prior = subprocess.run(['git', 'show', base + ':' + POLICY], cwd=root, capture_output=True, text=True, encoding='utf-8')
        if explicit_base:
            check = subprocess.run(['git', 'rev-parse', '--verify', base + '^{commit}'], cwd=root, capture_output=True)
            require(check.returncode == 0, 'LIFECYCLE_BASE_REVISION_UNAVAILABLE')
        was_active = prior.returncode == 0 and MARKER in prior.stdout
        active = MARKER in current
        require(not was_active or active, 'LIFECYCLE_POLICY_REMOVED_OR_DOWNGRADED')
        if not active and not task_id and not manifest_path:
            return []
        if not active:
            require(not policy.exists(), 'LIFECYCLE_POLICY_MARKER_MISSING')
            return []  # Legacy/minimal fixtures have no canonical policy.
        contract = read_json(root, 'CENTRAL/ACTIVE_JOB_CONTRACT.json')
        if task_id is None:
            authority = read_json(root, 'CENTRAL/MAINLINE_AUTHORIZATION.json')
            reopen = contract.get('governance_reopen', {})
            active_reopen = reopen.get('task_id') if reopen.get('status') in {'ACTIVE', 'RUNNING'} else None
            task_id = authority.get('active_task_id') or active_reopen or authority.get('last_terminal_task_id') or authority.get('last_completed_task_id')
        scope = terminal_scope(contract, task_id, root=root)
        audit_snapshot_changes(root, base, task_id)
        errors = []
        audited = set()
        if scope.get('status') in TERMINAL or status or manifest_path:
            if status:
                require(scope.get('status') == status, 'LIFECYCLE_TERMINAL_REQUEST_STATUS_MISMATCH')
            if evidence:
                candidate = Path(evidence)
                relative = candidate.resolve().relative_to(root).as_posix() if candidate.is_absolute() else candidate.as_posix()
                require(scope.get('terminal_evidence') == relative, 'LIFECYCLE_TERMINAL_REQUEST_EVIDENCE_MISMATCH')
            relative = scope.get('terminal_manifest')
            require(string(relative), 'LIFECYCLE_TERMINAL_MANIFEST_MISSING')
            if manifest_path:
                require(manifest_path == relative, 'LIFECYCLE_TERMINAL_REQUEST_MANIFEST_MISMATCH')
            errors.extend(audit_terminal_lifecycle(root, read_json(root, relative), scope))
            audited.add(relative)
        # Prospective changed packages cannot hide behind a subsequently changed contract.
        if was_active:
            diff = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=AM', base, '--', '*.json'],
                                  cwd=root, capture_output=True, text=True, encoding='utf-8')
            require(diff.returncode == 0, 'LIFECYCLE_CHANGED_PACKAGE_ENUMERATION_FAILED')
            for relative in diff.stdout.splitlines():
                if relative in audited or not relative.endswith('/terminal_manifest.json'):
                    continue
                manifest = read_json(root, relative)
                if manifest.get('status') not in TERMINAL:
                    continue
                # Archived packages must retain their exact contract evidence anchor.
                archived_scope = manifest.get('model_lifecycle_terminal_scope')
                require(isinstance(archived_scope, dict), 'LIFECYCLE_CHANGED_TERMINAL_SCOPE_MISSING:' + relative)
                errors.extend(audit_terminal_lifecycle(root, manifest, archived_scope))
        return errors
    except (Invalid, OSError, ValueError, KeyError, TypeError) as exc:
        return [str(exc) if isinstance(exc, Invalid) else 'LIFECYCLE_MALFORMED_AUTHORITY:' + type(exc).__name__]
