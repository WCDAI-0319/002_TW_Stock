"""Exogenous cost scenarios of existing formed cells; no alpha or adoption rule."""
from __future__ import annotations

import argparse
import copy
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.job4_rotation_replay import TASK, ReplayChain, predeclared_cells, raw_sha, verified_sources
from CODE.research.job4_rotation_exit_clock import CLOCK, causal_exit_records
from CODE.research.job4_rotation_metrics import accounting_attribution, performance_summary, matched_benchmark_summary, _benchmark

SCREEN='RESULTS/'+TASK+'/w13-matched-interaction-comparison.json'
PROTOCOL='RESULTS/'+TASK+'/w13-survivor-cost-protocol.json'
REPORT='RESULTS/'+TASK+'/w13-survivor-cost-stress.json'
DATA_OUT='DATA/derived/job4_capital_rotation_20261002/w13_survivor_costs'
TABLES=('daily.csv.gz','actions.csv.gz','attribution.csv.gz','accepted.csv.gz','summary.csv','annual.csv')


def make_protocol(screen):
    """Retain the complete factorial controls plus material return/risk tradeoffs.

    The Pareto inventory is a development diagnostic, never baseline adoption or
    an out-of-sample promise. No arbitrary performance threshold removes controls.
    """
    cells=predeclared_cells();ids={c['identity'] for c in cells}
    if (screen.get('completed_cells')!=33 or screen.get('compared_cells')!=33
            or screen.get('sessions')!=2194 or screen.get('cost_bps')!=10.
            or screen.get('failures')!=[] or screen.get('native_exit_clock')!=CLOCK
            or screen.get('research_qualification')!='PIT_PROXY_RESEARCH_ONLY'
            or set(screen.get('metrics',{}))!=ids):
        raise ValueError('complete exact fixed33 source-close research screen required')
    vectors={}
    for cid,m in screen['metrics'].items():
        v=[m['same_chain_cagr'],m['mdd'],m['annual']['2024'],m['annual']['2025']]
        if not np.isfinite(v).all():raise ValueError('nonfinite screen metrics')
        vectors[cid]=v
    pareto={cid for cid,v in vectors.items() if not any(
        all(a>=b for a,b in zip(w,v)) and any(a>b for a,b in zip(w,v))
        for other,w in vectors.items() if other!=cid)}
    controls={c['identity'] for c in cells if c['stage']=='I2_REPEAT_CONCENTRATION'}
    selected=[c['identity'] for c in cells if c['identity'] in controls|pareto]
    return dict(selected_cells=selected,pareto_cells=sorted(pareto),factorial_controls=sorted(controls),
                pareto_dimensions=['same_chain_cagr','mdd','annual_2024','annual_2025'],
                cost_bps=[5.,25.],reference_cost_bps=10.,native_exit_clock=CLOCK,
                candidate_adoption=False,requires_model_version=False,
                purpose='Exogenous modeled cost sensitivity of the same formed definitions; original10bps is reference-only.',
                qualification='PIT_PROXY_RESEARCH_ONLY',uses_2026_outcomes=False)


def make_chains(protocol,records,events,bindings):
    cells={c['identity']:c for c in predeclared_cells()};ids=protocol['selected_cells']
    if (protocol['cost_bps']!=[5.,25.] or protocol['native_exit_clock']!=CLOCK
            or not ids or len(set(ids))!=len(ids) or set(ids)-set(cells)):
        raise ValueError('exact closed cost/cell/clock protocol required; no10bps rerun')
    records=causal_exit_records(records)
    return [ReplayChain({**cells[cid],'native_exit_clock':CLOCK},records,events,bindings,cost_bps=cost)
            for cost in protocol['cost_bps'] for cid in ids]


def study_exit_code(report):
    return 0 if (report['sessions']==2194 and report['completed_cells']==report['compared_cells']
                 and report['compared_cells']>0 and not report['failures']) else 2


def run_cost_stress(repo,*,progress=None):
    """Single source stream, separate real wallets for each declared cost case.

    Candidate rules, quantities, source availability and metric definitions have
    their existing canonical owners. This driver composes those implementations.
    An incomplete diagnostic export fails the guarded scientific command.
    """
    repo=Path(repo)
    if any((repo/(DATA_OUT+'/'+n)).exists() for n in TABLES) or (repo/REPORT).exists():
        raise ValueError('canonical stress evidence already exists; preserve it before any changed attempt')
    screen_raw=(repo/SCREEN).read_bytes();screen=json.loads(screen_raw)
    saved=json.loads((repo/PROTOCOL).read_text());protocol=make_protocol(screen)
    screen_hash=__import__('hashlib').sha256(screen_raw.replace(b'\r\n',b'\n')).hexdigest()
    if protocol!=saved['protocol'] or screen_hash!=saved['screen_reference']['sha256']:
        raise ValueError('prepared exact screen/protocol binding drift')
    records,events,bindings,frames=verified_sources(repo)
    chains=make_chains(protocol,records,events,bindings)
    failures={};totals=[defaultdict(float) for _ in chains];identities=[defaultdict(float) for _ in chains]
    attribution=[];calendar=[];previous=None
    for frame in frames():
        date=frame.date.iloc[0];calendar.append(date)
        for i,chain in enumerate(chains):
            if i in failures:continue
            cid=chain.cell['identity'];cost=chain.cost_bps
            try:
                if previous is None:chain.start(frame);continue
                before=copy.deepcopy(chain.wallet);marks=chain.marks.copy();start=len(chain.actions)
                quotes=frame.loc[pd.to_numeric(frame.open,errors='coerce').gt(0),['code','open']]
                open_marks={**marks,**dict(zip(quotes.code.astype(str),quotes.open.astype(float)))}
                chain.step(previous,frame)
                pnl=accounting_attribution(before,chain.wallet,marks,open_marks,chain.marks,chain.actions[start:])
                weights=defaultdict(float)
                for lot in chain.wallet['lots']:
                    weights[lot['accepted']['code']]+=lot['quantity']*chain.marks[lot['accepted']['code']]/chain.daily[-1]['nav']
                for code,value in pnl['code_pnl'].items():
                    totals[i][code]+=value
                    attribution.append(dict(cell=cid,cost_bps=cost,grain='CODE_DATE',date=date.date().isoformat(),
                                            code=code,pnl=value,capital_fraction=weights.get(code,0.)))
                for key,value in pnl['identity_pnl'].items():identities[i][(key,int(date.year))]+=value
                for grain,name in [('CURRENT_POOL_DATE','pool_pnl'),('ORIGIN_POOL_DATE','origin_pnl')]:
                    for pool,value in pnl[name].items():
                        attribution.append(dict(cell=cid,cost_bps=cost,grain=grain,date=date.date().isoformat(),pool=pool,pnl=value))
            except Exception as error:
                failures[i]=dict(cell=cid,cost_bps=cost,date=date.date().isoformat(),error_type=type(error).__name__,
                                reason=str(error),completed_sessions=len(chain.daily),state='INCOMPLETE_EXACT_GUARD_OR_SOURCE')
                if progress:progress(dict(event='CELL_BLOCKED',**failures[i]))
        previous=frame
        if progress and (len(calendar)%25==0 or len(failures)==len(chains)):
            progress(dict(event='COST_STRESS_PROGRESS',sessions=len(calendar),date=date.date().isoformat(),
                          active_cells=len(chains)-len(failures),blocked_cells=len(failures)))
        if len(failures)==len(chains):break
    complete=len(calendar)==2194 and {d.year for d in calendar}==set(range(2017,2026))
    benchmark=_benchmark(repo,calendar) if complete else None
    daily=[];actions=[];accepted=[];summary=[];annual=[];metrics={}
    for i,chain in enumerate(chains):
        cid=chain.cell['identity'];cost=chain.cost_bps
        daily.extend(dict(cell=cid,cost_bps=cost,**r) for r in chain.daily)
        actions.extend(dict(cell=cid,cost_bps=cost,**r) for r in chain.actions)
        accepted.extend(dict(cell=cid,cost_bps=cost,**r) for r in chain.known.values())
        attribution.extend(dict(cell=cid,cost_bps=cost,grain='ACCEPTED_IDENTITY_YEAR',year=year,
                                accepted_identity=key,pnl=value) for (key,year),value in identities[i].items())
        if i in failures or not complete:
            summary.append(dict(cell=cid,cost_bps=cost,state='INCOMPLETE',completed_sessions=len(chain.daily)));continue
        m=performance_summary(pd.DataFrame(chain.daily),totals[i],initial=chain.initial,require_complete=True)
        m['benchmark']=matched_benchmark_summary(pd.DataFrame(chain.daily),benchmark)
        m['year_boundary_carries']=chain.carries
        m['action_attribution']=dict(pd.Series([a['reason'] for a in chain.actions]).value_counts().items())
        metrics[cid+'::COST_'+str(int(cost))]=m
        summary.append(dict(cell=cid,cost_bps=cost,state='COMPLETE_RESEARCH_PROTOCOL',
                            **{k:m[k] for k in ['same_chain_cagr','terminal_wealth','mdd','fees','actions']}))
        annual.extend(dict(cell=cid,cost_bps=cost,year=year,return_=value,
                           benchmark_return=m['benchmark']['annual'][year],
                           benchmark_deficit=value-m['benchmark']['annual'][year]) for year,value in m['annual'].items())
    destination=repo/DATA_OUT;destination.mkdir(parents=True,exist_ok=True)
    tables=dict(zip(TABLES,[daily,actions,attribution,accepted,summary,annual]))
    for name,rows in tables.items():pd.DataFrame(rows).to_csv(destination/name,index=False)
    result=dict(task_id=TASK,unit_id='W13_SURVIVOR_COST_STRESS',source_identity='W13_DECLARED_SURVIVOR_COST_STRESS',
                requires_model_version=False,candidate_formation_count=0,baseline_change_count=0,
                compared_cells=len(chains),completed_cells=len(metrics),sessions=len(calendar),failures=list(failures.values()),
                metrics=metrics,protocol_reference=PROTOCOL,original10bps_reference=SCREEN,
                native_exit_clock=CLOCK,research_qualification='PIT_PROXY_RESEARCH_ONLY',data_state='PIT_UNVERIFIED',
                job_complete=False,uses_2026_outcomes=False,freeze_authorized=False,
                artifacts=[dict(path=DATA_OUT+'/'+n,hash_mode='RAW_BYTES',sha256=raw_sha(destination/n),rows=len(rows))
                           for n,rows in tables.items()])
    result['state']='COMPLETE_COST_RESEARCH_PROTOCOL__ROUTING_ROBUSTNESS_REVIEW_REMAIN' if study_exit_code(result)==0 else 'INCOMPLETE_EXACT_SOURCE_OR_GUARD_BLOCKER'
    (repo/REPORT).write_text(json.dumps(result,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))+'\n',encoding='utf8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);args=parser.parse_args()
    result=run_cost_stress(args.repo,progress=lambda r:print(json.dumps(r),flush=True))
    print(json.dumps({k:result[k] for k in ['state','compared_cells','completed_cells','failures']}),flush=True)
    raise SystemExit(study_exit_code(result))
