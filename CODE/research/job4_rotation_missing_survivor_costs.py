"""Bounded cost evidence for previously uncovered existing Pareto controls.

This caller reuses the original complete wallet/source/metric driver. It owns
only a checked closed selection and isolated destinations, never an engine copy.
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
from CODE.research import job4_rotation_cost_stress as existing
from CODE.research.job4_rotation_replay import TASK, predeclared_cells

BASE='RESULTS/'+TASK+'/'
PROTOCOL=BASE+'w14-missing-survivor-cost-protocol.json'
REPORT=BASE+'w14-missing-survivor-cost-comparison.json'
DATA_OUT='DATA/derived/job4_capital_rotation_20261002/w14_missing_survivor_costs'
ROBUSTNESS=BASE+'w13-robustness.json'
DECISION=BASE+'w14-decision-package.json'
ISOLATED_GLOBALS=('PROTOCOL','REPORT','DATA_OUT','make_protocol')
ORIGINAL={key:getattr(existing,key) for key in ISOLATED_GLOBALS}


def make_protocol(screen, robustness, decision):
    protocol=ORIGINAL['make_protocol'](screen)  # retain complete33/clock/source guards
    rows=[r for r in robustness['records'] if r['cost_bps']==10.
          and not r['actual_contributor_removal_replay']]
    by_cell={r['cell']:r for r in rows};declared=decision['records']
    decisions={r['source_identity']:r for r in declared}
    if (not rows or len(by_cell)!=len(rows) or len(decisions)!=len(declared)
            or set(decisions)!=set(by_cell)):
        raise ValueError('exact unique normal/decision cohort required')
    def vector(row):
        value=(row['same_chain_cagr'],row['mdd'],-row['actions'],row['strong_market2024_2025_factor'])
        if not all(math.isfinite(x) for x in value):raise ValueError('nonfinite frontier')
        return value
    frontier={r['cell'] for r in rows if not any(
        all(a>=b for a,b in zip(vector(other),vector(r)))
        and any(a>b for a,b in zip(vector(other),vector(r)))
        for other in rows if other['cell']!=r['cell'])}
    published={r['cell'] for r in rows
               if r['source_identity'] in robustness['diagnostic_frontier']['10']}
    if frontier!=published:raise ValueError('published four-axis frontier drift')
    costs={cid:set() for cid in by_cell}
    for row in robustness['records']:
        if not row['actual_contributor_removal_replay'] and row['cell'] in costs:
            if row['full_sessions']!=2194:raise ValueError('incomplete cost evidence')
            costs[row['cell']].add(row['cost_bps'])
    for cid,row in decisions.items():
        if (type(row['all5_10_25bps_observed']) is not bool
                or type(row['normal10bps_floor_met']) is not bool
                or costs[cid] not in ({10.},{5.,10.,25.})
                or row['all5_10_25bps_observed']!=(costs[cid]=={5.,10.,25.})):
            raise ValueError('cost disposition/evidence contradiction')
    selected=sorted(cid for cid in frontier if not decisions[cid]['all5_10_25bps_observed']
                    and decisions[cid]['normal10bps_floor_met'])
    originals={c['identity'] for c in predeclared_cells()}
    if not selected or set(selected)-originals:raise ValueError('no lawful uncovered original survivor')
    for cid in selected:
        if (by_cell[cid]['same_chain_cagr']!=screen['metrics'][cid]['same_chain_cagr']
                or by_cell[cid]['mdd']!=screen['metrics'][cid]['mdd']):
            raise ValueError('original normal-cost metric identity drift')
    protocol.update(selected_cells=selected,pareto_cells=selected,factorial_controls=[],
        pareto_dimensions=['same_chain_cagr','mdd','negative_actions','strong_market2024_2025_factor'],
        original_normal_cohort=len(rows),purpose='Actual5/25bps evidence of every currently uncovered existing normal-cost four-axis Pareto survivor; no10bps replay or definition change.')
    return protocol


@contextmanager
def isolated_driver(protocol, screen):
    if any(getattr(existing,k) is not v and getattr(existing,k)!=v for k,v in ORIGINAL.items()):
        raise ValueError('original driver already modified; nested invocation rejected')
    def bound_protocol(incoming):
        if incoming!=screen:raise ValueError('exact screen binding drift')
        return protocol
    overrides=dict(PROTOCOL=PROTOCOL,REPORT=REPORT,DATA_OUT=DATA_OUT,make_protocol=bound_protocol)
    try:
        for key,value in overrides.items():setattr(existing,key,value)
        yield
    finally:
        for key,value in ORIGINAL.items():setattr(existing,key,value)


def run_extension(repo, *, progress=None):
    repo=Path(repo);saved=json.loads((repo/PROTOCOL).read_text())
    docs={}
    for path in (existing.SCREEN,ROBUSTNESS,DECISION):
        raw=(repo/path).read_bytes().replace(b'\r\n',b'\n')
        expected=saved['source_references'][path]
        if expected.get('hash_mode')!='UTF8_LF' or hashlib.sha256(raw).hexdigest()!=expected.get('sha256'):
            raise ValueError('exact protocol source binding drift: '+path)
        docs[path]=json.loads(raw)
    protocol=make_protocol(docs[existing.SCREEN],docs[ROBUSTNESS],docs[DECISION])
    if protocol!=saved['protocol']:raise ValueError('declared survivor protocol changed')
    with isolated_driver(protocol,docs[existing.SCREEN]):
        existing.run_cost_stress(repo,progress=progress)
    result=json.loads((repo/REPORT).read_text())  # reuse the driver's native scalar serialization
    result.update(unit_id='W14_MISSING_SURVIVOR_COST_COMPARISON',source_identity='W14_EXISTING_SURVIVOR_COST_EXTENSION',
        original_driver_reference='CODE/research/job4_rotation_cost_stress.py',
        selected_existing_cells=protocol['selected_cells'],new_definition_count=0,
        original10bps_reference_only=True,independent_review_finding='Uncovered serious four-axis Pareto survivor',
        state='COMPLETE_MISSING_SURVIVOR_COST_EVIDENCE__REVIEW_RESOLUTION_REMAINS'
              if existing.study_exit_code(result)==0 else 'INCOMPLETE_EXACT_SOURCE_OR_GUARD_BLOCKER')
    (repo/REPORT).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);args=parser.parse_args()
    result=run_extension(args.repo,progress=lambda row:print(json.dumps(row),flush=True))
    print(json.dumps({k:result[k] for k in ['state','compared_cells','completed_cells','failures']}),flush=True)
    raise SystemExit(existing.study_exit_code(result))
