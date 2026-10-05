"""Fresh Job45 outputs through the unchanged nine-year table/metric pipeline."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import pandas as pd
import numpy as np

from CODE.research import job4_rotation_extended_study as common
from CODE.research.job4_rotation_exit_clock import CLOCK, causal_exit_records
from CODE.research.job4_rotation_replay import raw_sha
from CODE.research.job45_execution_compression import CompressionChain

TASK = 'JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005'


def read_summary_attempts(repo, result):
    summaries = [a for a in result['artifacts'] if a['path'].endswith('/summary.csv')]
    if len(summaries) != 1 or summaries[0]['hash_mode'] != 'RAW_BYTES':
        raise ValueError('one exact RAW_BYTES summary artifact required')
    artifact = summaries[0]
    raw = (Path(repo) / artifact['path']).read_bytes()
    if hashlib.sha256(raw).hexdigest() != artifact['sha256']:
        raise ValueError('retained summary artifact hash mismatch')
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    if len(rows) != artifact['rows']: raise ValueError('retained summary row count mismatch')
    return rows


def measurement_records(cases, result, *, report_path, summary_rows):
    """Bind each real completed metric or retained incomplete attempt exactly."""
    expected = {(c['cell']['identity'], c['cost_bps']) for c in cases}
    if len(expected) != len(cases): raise ValueError('duplicate declared measurement case')
    keys = {cell + '::COST_' + str(int(cost)) for cell, cost in expected}
    metrics = result['metrics']
    if set(metrics) - keys or result['completed_cases'] != len(metrics) or result['compared_cases'] != len(cases):
        raise ValueError('completed metrics do not match the exact declared case set')
    failures = {}
    for index, failure in enumerate(result['failures']):
        required = {'cell','cost_bps','date','error_type','reason','completed_sessions'}
        if not required <= set(failure): raise ValueError('incomplete failure binding')
        pair = (failure['cell'], failure['cost_bps'])
        if pair not in expected or pair in failures: raise ValueError('foreign or duplicate case failure')
        failures[pair] = index
    summaries = [a for a in result['artifacts'] if a['path'].endswith('/summary.csv')]
    if len(summaries) != 1 or summaries[0]['rows'] != len(cases) or len(summary_rows) != len(cases):
        raise ValueError('exact per-case summary evidence required')
    attempts = {}
    for summary in summary_rows:
        pair = (summary['cell'], float(summary['cost_bps']))
        if pair not in expected or pair in attempts: raise ValueError('foreign or duplicate summary case')
        attempts[pair] = summary
    if set(attempts) != expected: raise ValueError('missing exact summary case')
    records = []
    for case in cases:
        cid = case['cell']['identity']; cost = case['cost_bps']; pair = (cid, cost)
        key = cid + '::COST_' + str(int(cost))
        row = dict(source_identity='R3_CASE_RESULT::' + key, candidate_id=cid,
                   requires_registration=True, requires_model_version=False, disposition='RESEARCH_ONLY')
        attempt = attempts[pair]
        if key in metrics:
            if pair in failures: raise ValueError('completed metric also has a blocked failure')
            if attempt['state'] != 'COMPLETE_RESEARCH_PROTOCOL': raise ValueError('metric/summary outcome contradiction')
            row.update(outcome='COMPLETED', metric_reference=key)
        else:
            if attempt['state'] != 'INCOMPLETE': raise ValueError('missing metric has no retained incomplete summary outcome')
            count = float(attempt['completed_sessions'])
            if not math.isfinite(count) or count != int(count) or not 0 <= count <= result['sessions']:
                raise ValueError('invalid retained completed-session count')
            if pair in failures:
                index = failures[pair]
                failure = result['failures'][index]
                if failure['completed_sessions'] != int(count): raise ValueError('failure/summary completed-session contradiction')
                row.update(outcome='BLOCKED_EXACT_GUARD_OR_SOURCE',
                           failure_reference=dict(path=report_path, records_pointer='/failures/'+str(index)),
                           exact_failure=dict(failure))
            else:
                row.update(outcome='INCOMPLETE_RETAINED_CASE_ATTEMPT',
                           attempt_reference=dict(artifact=summaries[0], selector=dict(cell=cid,cost_bps=cost,state='INCOMPLETE')),
                           completed_sessions=int(count), study_session_count=result['sessions'],
                           global_study_state=result['state'])
        records.append(row)
    return records


def run_compression_study(repo, *, protocol, report, output, unit_id, progress=None):
    repo = Path(repo)
    prepared = json.loads((repo / protocol).read_text(encoding='utf8'))
    if prepared['task_id'] != TASK: raise ValueError('wrong output Task owner')
    key = 'job45_direct_compression'
    if key in common.STUDIES: raise ValueError('study key already in use')
    chains = []
    original_factory = common.make_chains
    original_task = common.TASK
    def factory(cases, records, events, bindings):
        if not cases or len({(c['cell']['identity'], c['cost_bps']) for c in cases}) != len(cases):
            raise ValueError('nonempty unique declared cases required')
        definitions = {r['candidate_id']: r for r in prepared['records']}
        for case in cases:
            cell = case['cell']; record = definitions.get(cell['identity'])
            if record is None or record['parameters'] != cell['compression_policy']:
                raise ValueError('case does not match its preregistered Candidate')
            if cell['native_exit_clock'] != CLOCK or case['cost_bps'] not in (5., 10., 25.):
                raise ValueError('native clock or cost family changed')
            if cell['parent_cell'] != prepared['protocol']['frozen_parent_cell']:
                raise ValueError('frozen parent cell changed')
            chains.append(CompressionChain(cell, causal_exit_records(records), events, bindings,
                                          cost_bps=case['cost_bps'], excluded_codes=case.get('excluded_codes', ())))
        return chains
    common.make_chains = factory
    common.TASK = TASK
    common.STUDIES[key] = dict(unit_id=unit_id, protocol=protocol, report=report, output=output)
    try:
        result = common.run_study(repo, key, progress=progress)
    finally:
        common.make_chains = original_factory
        common.TASK = original_task
        del common.STUDIES[key]
    diagnostics = []
    for chain in chains:
        diagnostics.extend(dict(cell=chain.cell['identity'], cost_bps=chain.cost_bps, **row) for row in chain.diagnostics)
        metric = result['metrics'].get(chain.cell['identity'] + '::COST_' + str(int(chain.cost_bps)))
        if metric is not None:
            if chain.policy.session != result['sessions'] - 1:
                raise ValueError('successful-step policy clock does not match full continuous replay')
            metric['compression_diagnostics'] = dict(
                successful_policy_commits=chain.policy.session,
                exact_unchanged_target_sessions=sum(bool(r['target_signature_unchanged']) for r in chain.diagnostics),
                target_rows_suppressed=sum(r['routine_target_rows_suppressed'] for r in chain.diagnostics),
                fallback_sessions=sum(r['compression_bypass'] == 'NATIVE_ZERO_BAND_FALLBACK' for r in chain.diagnostics),
                feasibility_bypass_sessions=sum(r['compression_bypass'] == 'G_OR_HOLDING_FEASIBILITY' for r in chain.diagnostics))
    destination = repo / output / 'pre_seam_diagnostics.csv.gz'
    if destination.exists(): raise ValueError('prior diagnostics must be preserved')
    pd.DataFrame(diagnostics).to_csv(destination, index=False)
    result['artifacts'].append(dict(path=output + '/pre_seam_diagnostics.csv.gz', hash_mode='RAW_BYTES',
                                    sha256=raw_sha(destination), rows=len(diagnostics)))
    result.update(source_identity='JOB45_DIRECT_NEW_FROZEN_V5_EXECUTION_STUDY',
                  requires_model_version=False, candidate_formation_count=len(prepared['records']),
                  inherited_sealed_baseline_replayed=False, same_session_routine_netting='NO_ELIGIBLE_CONFLICT_OBSERVED')
    result['records'] = measurement_records(prepared['protocol']['cases'], result, report_path=report,
                                            summary_rows=read_summary_attempts(repo, result))
    (repo / report).write_text(json.dumps(result, indent=2,
                                        default=lambda v: v.item() if isinstance(v, np.generic) else str(v)) + '\n', encoding='utf8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--protocol', required=True)
    parser.add_argument('--report', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--unit-id', required=True)
    args = parser.parse_args()
    result = run_compression_study(args.repo, protocol=args.protocol, report=args.report,
                                   output=args.output, unit_id=args.unit_id,
                                   progress=lambda r: print(json.dumps(r), flush=True))
    print(json.dumps({k:result[k] for k in ('state','compared_cases','completed_cases','sessions','failures')}),flush=True)
    raise SystemExit(common.study_exit_code(result))
