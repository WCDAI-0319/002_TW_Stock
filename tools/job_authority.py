"""Read the composed canonical Job envelope; never infer permission from a pointer."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re

THIN_FIELDS = {'schema_version','owner','active_job','mainline_job','status','job_status',
               'task_id','current_task','authorization_reference','spec_reference','roadmap_reference',
               'roadmap_section','base_commit','uses_2026_outcomes','prior_terminal_reference',
               'instance_override_reference','terminal_evidence','terminal_manifest',
               'model_lifecycle_evidence','last_terminal_task_id','last_terminal_task_status'}


def markdown_contract(path: Path, language: str) -> dict:
    blocks = re.findall(r'```'+re.escape(language)+r'\s*\n(.*?)\n```',path.read_text(encoding='utf-8'),re.DOTALL)
    if len(blocks)!=1:
        raise ValueError('missing or duplicate canonical '+language+' block')
    contract=json.loads(blocks[0])
    if not isinstance(contract,dict) or contract.get('schema_version')!=1:
        raise ValueError('unsupported canonical '+language+' schema')
    return contract


def preserved_terminal_contract(root: Path, pointer: dict) -> dict:
    reference=pointer.get('prior_terminal_reference')
    if not isinstance(reference,dict) or set(reference)!={'path','sha256'}:
        raise ValueError('legacy terminal evidence requires exact path/hash')
    path=(root/reference['path']).resolve()
    if not path.is_relative_to(root.resolve()) or not reference['path'].startswith('HISTORY/'):
        raise ValueError('legacy terminal evidence must stay under HISTORY')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=reference['sha256']:
        raise ValueError('legacy terminal evidence hash mismatch')
    return json.loads(raw)


def opening_2026_authorized(spec, job, authorization, *, separate=True):
    opening_job = spec.get('2026_open_job', 'JOB6')
    return (job == opening_job
            and job not in spec.get('2026_sealed_jobs', ())
            and authorization.get(job.lower() + '_authorized') is True
            and (not separate or authorization.get(job.lower() + '_open_user_authorized') is True))


def active_holdings_ceiling(spec, job):
    historical = ('JOB4', 'JOB4_5', 'JOB5', 'JOB6')
    if job in spec.get('holdings_limit_jobs', historical):
        return spec['maximum_active_holdings']
    return None


def prospective_research_policy(spec, job):
    policy = spec.get('roadmap_v4_research')
    return policy if policy is not None and job in policy['jobs'] else None


def closed_holding_win_rate_bounds(outcomes):
    if outcomes is None:
        return None, None
    if not isinstance(outcomes, dict):
        raise ValueError('closed holding outcomes must be counts')
    wins, completed, unknown = (outcomes.get(key) for key in ('wins', 'completed', 'unknown'))
    if (any(type(count) is not int or count < 0 for count in (wins, completed, unknown))
            or wins + unknown > completed):
        raise ValueError('invalid closed holding outcome counts')
    if completed == 0:
        return None, None
    return wins / completed, (wins + unknown) / completed


def evaluate_matched_history(spec, annual, closed_holding_outcomes=None):
    """Evaluate performance gates on a previously verified continuous matched pair."""
    policy = spec['roadmap_v4_research']
    years = [str(year) for year in spec['evaluation_years']]
    if not isinstance(annual, dict) or set(annual) != set(years):
        raise ValueError('exact matched annual comparison is required')
    pairs = []
    for year in years:
        pair = annual[year]
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2
                or any(isinstance(v, bool) or not isinstance(v, (int, float))
                       or not math.isfinite(v) or v <= -1 for v in pair)):
            raise ValueError('invalid matched annual return for ' + year)
        pairs.append(pair)
    terminal = math.prod(1 + strategy for strategy, _ in pairs)
    benchmark = math.prod(1 + comparison for _, comparison in pairs)
    if not math.isfinite(terminal) or not math.isfinite(benchmark) or min(terminal, benchmark) <= 0:
        raise ValueError('invalid matched continuous wealth')
    wins = sum(strategy > comparison for strategy, comparison in pairs)
    cagr = terminal ** (1 / len(years)) - 1
    benchmark_cagr = benchmark ** (1 / len(years)) - 1
    aggregate = terminal > benchmark and cagr > benchmark_cagr
    win_rate_lower, win_rate_upper = closed_holding_win_rate_bounds(closed_holding_outcomes)
    # Avoid rounding the annualized value up across the strict CAGR boundary.
    cagr_pass = terminal > (1 + policy['historical_min_cagr_exclusive']) ** len(years)
    win_rate_pass = (win_rate_lower is not None
                     and win_rate_lower >= policy['historical_min_closed_holding_win_rate'])
    performance_pass = cagr_pass and win_rate_pass
    return {
        'strict_wins': wins,
        'annual_differences': {year: strategy - comparison for year, (strategy, comparison) in zip(years, pairs)},
        'terminal_multiple': terminal,
        'benchmark_terminal_multiple': benchmark,
        'same_chain_cagr': cagr,
        'benchmark_cagr': benchmark_cagr,
        'aggregate_beats_benchmark': aggregate,
        'closed_holding_win_rate_lower': win_rate_lower,
        'closed_holding_win_rate_upper': win_rate_upper,
        'performance_target_pass': performance_pass,
        'historical_pass': aggregate and performance_pass
                           and wins == policy['historical_required_strict_wins'],
        'rank_key': (performance_pass, wins, cagr, -1 if win_rate_lower is None else win_rate_lower),
    }


def load_effective_authority(root: Path, *, proposed_owners=None) -> dict:
    root=Path(root)
    if proposed_owners is None:
        pointer=json.loads((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf-8'))
        authorization=json.loads((root/'CENTRAL/MAINLINE_AUTHORIZATION.json').read_text(encoding='utf-8'))
    else:
        pointer, authorization = proposed_owners
    job=pointer.get('mainline_job')
    if not job or authorization.get('mainline_job')!=job:
        raise ValueError('canonical Job authorization/pointer mismatch')
    if pointer.get('schema_version')==3:
        unknown=set(pointer)-THIN_FIELDS
        if unknown:
            raise ValueError('thin pointer duplicates rule ownership: '+','.join(sorted(unknown)))
        required={'spec_reference':'CENTRAL/SPEC.md','roadmap_reference':'CENTRAL/ROADMAP.md',
                  'authorization_reference':'CENTRAL/MAINLINE_AUTHORIZATION.json'}
        if any(pointer.get(k)!=v for k,v in required.items()) or pointer.get('active_job')!=job:
            raise ValueError('thin pointer canonical reference mismatch')
        if pointer.get('instance_override_reference') is not None:
            raise ValueError('instance override requires a separately verified user-authority adapter')
        if pointer.get('owner')!='CENTRAL/ACTIVE_JOB_CONTRACT.json' or pointer.get('job_status') not in {'ACTIVE','COMPLETE','BLOCKED'}:
            raise ValueError('invalid thin pointer runtime owner/status')
        current=pointer.get('current_task')
        if not isinstance(current,dict) or current.get('task_id')!=pointer.get('task_id'):
            raise ValueError('thin pointer/current task identity mismatch')
        for digest in (pointer.get('base_commit'),current.get('dispatch_input_blob')):
            if not isinstance(digest,str) or re.fullmatch(r'[0-9a-f]{40}',digest) is None:
                raise ValueError('thin runtime base/input requires exact Git SHA')
        if pointer.get('status')=='ACTIVE' and authorization.get('active_task_id')!=pointer['task_id']:
            raise ValueError('thin pointer/authorization active task mismatch')
    elif pointer.get('schema_version')!=2:
        raise ValueError('unsupported active Job pointer schema')
    spec=markdown_contract(root/'CENTRAL/SPEC.md','project-governance')
    roadmap=markdown_contract(root/'CENTRAL/ROADMAP.md','job-governance')
    if job not in roadmap.get('jobs',{}):
        raise ValueError('active Job missing from canonical ROADMAP contract')
    if pointer.get('uses_2026_outcomes') is not False or authorization.get('uses_2026_outcomes') is not False:
        separate = spec.get('2026_separate_open_authority_required') is True
        if (not opening_2026_authorized(spec, job, authorization, separate=separate)
                or separate and (pointer.get('uses_2026_outcomes') is not True
                                 or authorization.get('uses_2026_outcomes') is not True)):
            raise ValueError('2026 authorization mismatch or sealed Job')
    key=job.lower()+'_authorized'
    if authorization.get(key) is not True:
        raise ValueError('active Job not explicitly authorized')
    return {'job':job,'spec':spec,'job_rules':roadmap['jobs'][job],
            'roadmap':roadmap,'authorization':authorization,'pointer':pointer,
            'job_active':pointer.get('job_status','ACTIVE')=='ACTIVE',
            'owners':{'project':'CENTRAL/SPEC.md','job':'CENTRAL/ROADMAP.md',
                      'authorization':'CENTRAL/MAINLINE_AUTHORIZATION.json','runtime':'CENTRAL/ACTIVE_JOB_CONTRACT.json'}}


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,required=True)
    args=parser.parse_args()
    try:
        authority=load_effective_authority(args.repo)
        print(json.dumps({'status':'PASS','job':authority['job'],'owners':authority['owners']}))
    except (OSError,ValueError,KeyError,TypeError) as error:
        print(json.dumps({'status':'FAIL','reason':str(error)}));raise SystemExit(2)
