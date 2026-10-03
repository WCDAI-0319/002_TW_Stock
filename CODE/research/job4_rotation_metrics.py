"""Diagnostic accounting and matched comparison of fixed research cells.

Parameters are owned by the canonical Candidate, never selected here. Gross
0050 buy-and-hold is a matched-calendar reference; all strategy observations
remain historical research proxies. Attribution subtraction is not a new replay.
"""
from __future__ import annotations

import argparse
import copy
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.job4_rotation_benchmark import align_benchmark
from CODE.research.job4_rotation_replay import (
    TASK, ReplayChain, predeclared_cells, raw_sha, verified_sources,
)
from CODE.research.job4_rotation_exit_clock import CLOCK, causal_exit_records


DAILY_BENCHMARK='DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_daily_2017_2025.csv'
SUSPENSIONS='DATA/derived/job4_capital_rotation_20261002/benchmark_suspension_references.csv'
DATA_OUT='DATA/derived/job4_capital_rotation_20261002/w13_interactions'
REPORT='RESULTS/'+TASK+'/w13-matched-interaction-comparison.json'


def accounting_attribution(before, after, preceding_close, execution_marks, current_close, actions):
    """Actual quantity price movements less real fees, at four distinct grains.

    Overnight uses the preceding wallet; intraday uses the post-open wallet.
    Promotion retains accepted identity/origin while current pool can change.
    No realized trade outcome, price label or cost-basis reset is used.
    """
    totals={key:defaultdict(float) for key in ['code_pnl','identity_pnl','pool_pnl','origin_pnl']}
    def add(lot, pnl):
        accepted=lot['accepted']; totals['code_pnl'][accepted['code']]+=pnl
        totals['identity_pnl'][accepted['identity']]+=pnl
        totals['pool_pnl'][lot['current_pool']]+=pnl
        totals['origin_pnl'][accepted['origin_pool']]+=pnl
    old={l['lot_id']:l for l in before['lots']}; new={l['lot_id']:l for l in after['lots']}
    for lot in before['lots']:
        code=lot['accepted']['code'];add(lot,lot['quantity']*(execution_marks[code]-preceding_close[code]))
    for lot in after['lots']:
        code=lot['accepted']['code'];add(lot,lot['quantity']*(current_close[code]-execution_marks[code]))
    for action in actions:
        fee=float(action['fees'])
        if fee < 0 or not np.isfinite(fee): raise ValueError('invalid actual fee attribution')
        ids=action.get('lot_ids',[action.get('lot_id')])
        table=new if action.get('direction')=='BUY' else old
        lots=[table[i] for i in ids]
        quantity=sum(l['quantity'] for l in lots)
        if fee and not quantity: raise ValueError('fee lacks explicit funded lot ownership')
        for lot in lots: add(lot,-fee*lot['quantity']/quantity)
    old_nav=before['cash']+sum(l['quantity']*preceding_close[l['accepted']['code']] for l in before['lots'])
    new_nav=after['cash']+sum(l['quantity']*current_close[l['accepted']['code']] for l in after['lots'])
    delta=new_nav-old_nav;tolerance=max(1e-7,abs(old_nav)*1e-9)
    if any(abs(sum(values.values())-delta)>tolerance for values in totals.values()):
        raise ValueError('actual NAV attribution does not reconcile; hidden Cash/fee/quantity drift')
    return {key:dict(values) for key,values in totals.items()}


def _daily(frame):
    f=frame.copy();f['date']=pd.to_datetime(f.date,errors='raise')
    if (f.empty or f.date.duplicated().any() or not f.date.is_monotonic_increasing
            or not f.date.between('2017-01-01','2025-12-31').all()
            or not np.isfinite(f.nav).all() or f.nav.le(0).any()):
        raise ValueError('invalid, duplicated or sealed NAV calendar')
    return f


def performance_summary(daily, code_pnl, *, initial, require_complete=False):
    f=_daily(daily);years=sorted(f.date.dt.year.unique().tolist())
    if require_complete and years!=list(range(2017,2026)):
        raise ValueError('full 2017-2025 protocol required')
    previous=float(initial);annual={}
    for year in years:
        end=float(f.loc[f.date.dt.year.eq(year),'nav'].iloc[-1]);annual[year]=end/previous-1.;previous=end
    terminal=float(f.nav.iloc[-1]);net=terminal-initial
    positive=sorted([(code,pnl) for code,pnl in code_pnl.items() if pnl>0],key=lambda x:(-x[1],x[0]))
    positive_sum=sum(pnl for _,pnl in positive)
    top1=positive[0][1] if positive else 0.;top3=sum(p for _,p in positive[:3])
    strongest=max(annual,key=lambda y:annual[y]);rest=[v for y,v in annual.items() if y!=strongest]
    peaks=np.maximum.accumulate(np.r_[float(initial),f.nav.to_numpy(dtype=float)])[1:]
    return dict(same_chain_cagr=(terminal/initial)**(1./len(years))-1.,terminal_wealth=terminal,
        final_return=terminal/initial-1.,years=len(years),sessions=len(f),annual=annual,
        cagr_convention='Nominal development calendar years; annual boundary NAV carries prior wallet; no reset.',
        mdd=float((f.nav.to_numpy()/peaks-1.).min()),strongest_year=strongest,
        strongest_year_excluded_cagr=float(np.prod([1.+r for r in rest])**(1./len(rest))-1.) if rest else None,
        top1_net_pnl_share=top1/net if net>0 else None,top3_net_pnl_share=top3/net if net>0 else None,
        top1_positive_pnl_share=top1/positive_sum if positive_sum else None,
        top3_positive_pnl_share=top3/positive_sum if positive_sum else None,
        largest_contributor=positive[0][0] if positive else None,
        attribution_subtraction_terminal_wealth=terminal-top1,
        largest_contributor_removal_replay_performed=False,
        strongest_year_exclusion_is_diagnostic=True,
        mean_holdings=float(f.holdings.mean()),max_holdings=int(f.holdings.max()),
        mean_effective_holdings=float(f.effective_holdings.mean()),
        capital_utilization=float(f.stock_fraction.mean()),idle_cash=float(1.-f.stock_fraction.mean()),
        mean_source_G=float(f.G_cap.mean()),structural_G_cash=float((1.-f.G_cap).mean()),
        unused_G_open=float(f.unused_G_open.mean()) if 'unused_G_open' in f else None,
        fees=float(f.fees.sum()),two_sided_turnover_notional=float(f.turnover_notional.sum()),
        two_sided_annual_turnover_on_mean_NAV=float(f.turnover_notional.sum()/f.nav.mean()/len(years)),
        actions=int(f.action_count.sum()),max_daily_actions=int(f.action_count.max()),
        activation_mean_fraction=float(f.activation_fraction.mean()),
        below_stage_30_cagr=(terminal/initial)**(1./len(years))-1.<.3,
        research_only=True,uses_2026_outcomes=False)


def matched_benchmark_summary(daily, benchmark):
    f=_daily(daily);b=benchmark.copy();b['date']=pd.to_datetime(b.date,errors='raise')
    if not f.date.reset_index(drop=True).equals(b.date.reset_index(drop=True)):
        raise ValueError('matched benchmark clock must equal the full strategy daily clock')
    previous=1.;annual={}
    for year in sorted(f.date.dt.year.unique()):
        end=float(b.loc[b.date.dt.year.eq(year),'normalized_nav'].iloc[-1]);annual[int(year)]=end/previous-1.;previous=end
    return dict(annual=annual,terminal_factor=float(b.normalized_nav.iloc[-1]),
        same_chain_cagr=float(b.normalized_nav.iloc[-1])**(1./len(annual))-1.,
        convention='Canonical gross reinvested 0050 total-return index, same2194-session clock; five evidenced suspension marks only. No fund-NAV or tradable-fill claim.')


def _benchmark(repo, calendar):
    receipt=json.loads((repo/'RESULTS'/TASK/'w2-benchmark-calendar.json').read_text())
    if raw_sha(repo/DAILY_BENCHMARK)!=receipt['canonical_daily']['sha256']:
        raise ValueError('canonical 0050 source hash drift')
    refs=pd.read_csv(repo/SUSPENSIONS)
    for row in refs.itertuples(index=False):
        if row.canonical_source!=DAILY_BENCHMARK or raw_sha(repo/row.suspension_evidence)!=row.suspension_evidence_sha256:
            raise ValueError('benchmark suspension source/evidence drift')
    source=pd.read_csv(repo/DAILY_BENCHMARK)
    return align_benchmark(source,calendar,refs)


def run_comparison(repo, *, progress=None):
    """Execute the fixed thirty-three cells, retaining precise partial failures.

    This is matched research comparison, not parameter tuning/adoption or a
    completion assertion. Shared source partitions are consumed once in memory.
    The canonical artifacts are the six different evidence tables and report.
    """
    repo=Path(repo);cells=predeclared_cells();records,events,bindings,frames=verified_sources(repo)
    records=causal_exit_records(records)
    cells=[{**cell,'native_exit_clock':CLOCK} for cell in cells]
    chains=[ReplayChain(c,records,events,bindings,cost_bps=10.) for c in cells]
    failures={};code_totals=[defaultdict(float) for _ in cells];identity_year=[defaultdict(float) for _ in cells]
    attribution=[];calendar=[];previous=None
    for frame in frames():
        date=frame.date.iloc[0];calendar.append(date)
        for i,chain in enumerate(chains):
            if i in failures:continue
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
                    code_totals[i][code]+=value
                    attribution.append(dict(cell=chain.cell['identity'],cost_bps=10.,grain='CODE_DATE',
                        date=date.date().isoformat(),code=code,pnl=value,capital_fraction=weights.get(code,0.)))
                for key,value in pnl['identity_pnl'].items():identity_year[i][(key,int(date.year))]+=value
                for grain,name in [('CURRENT_POOL_DATE','pool_pnl'),('ORIGIN_POOL_DATE','origin_pnl')]:
                    for pool,value in pnl[name].items():attribution.append(dict(cell=chain.cell['identity'],cost_bps=10.,
                        grain=grain,date=date.date().isoformat(),pool=pool,pnl=value))
            except Exception as error:
                failures[i]=dict(cell=chain.cell['identity'],date=date.date().isoformat(),error_type=type(error).__name__,
                    reason=str(error),completed_sessions=len(chain.daily),state='INCOMPLETE_REPLAY__EXACT_GUARD_OR_SOURCE_BLOCKER')
                if progress:progress(dict(event='CELL_BLOCKED',**failures[i]))
        previous=frame
        if progress and (len(calendar)%25==0 or len(failures)==len(chains)):
            progress(dict(event='REPLAY_PROGRESS',sessions=len(calendar),date=date.date().isoformat(),
                          active_cells=len(chains)-len(failures),blocked_cells=len(failures)))
        if len(failures)==len(chains):break
    complete_calendar=(len(calendar)==2194 and {d.year for d in calendar}==set(range(2017,2026)))
    benchmark=_benchmark(repo,calendar) if complete_calendar else None
    daily=[];actions=[];accepted=[];summary=[];annual=[];metrics={}
    for i,chain in enumerate(chains):
        identity=chain.cell['identity']
        for row in chain.daily:daily.append(dict(cell=identity,cost_bps=10.,**row))
        for row in chain.actions:actions.append(dict(cell=identity,cost_bps=10.,**row))
        for row in chain.known.values():accepted.append(dict(cell=identity,cost_bps=10.,**row))
        for (key,year),value in identity_year[i].items():attribution.append(dict(cell=identity,cost_bps=10.,
            grain='ACCEPTED_IDENTITY_YEAR',year=year,accepted_identity=key,pnl=value))
        if i in failures or not complete_calendar:
            summary.append(dict(cell=identity,cost_bps=10.,state='INCOMPLETE',completed_sessions=len(chain.daily)));continue
        m=performance_summary(pd.DataFrame(chain.daily),code_totals[i],initial=chain.initial,require_complete=True)
        m['benchmark']=matched_benchmark_summary(pd.DataFrame(chain.daily),benchmark)
        m['year_boundary_carries']=chain.carries
        m['action_attribution']=dict(pd.Series([a['reason'] for a in chain.actions]).value_counts().items())
        m['source_data_state']='PIT_UNVERIFIED__PIT_PROXY_RESEARCH_ONLY';metrics[identity]=m
        summary.append(dict(cell=identity,cost_bps=10.,state='COMPLETE_RESEARCH_PROTOCOL',
            **{k:m[k] for k in ['same_chain_cagr','terminal_wealth','final_return','mdd','mean_holdings','mean_effective_holdings',
                               'capital_utilization','fees','actions','max_daily_actions','largest_contributor','top1_net_pnl_share']}))
        for year,value in m['annual'].items():annual.append(dict(cell=identity,cost_bps=10.,year=year,
            return_=value,benchmark_return=m['benchmark']['annual'][year],benchmark_deficit=value-m['benchmark']['annual'][year]))
    destination=repo/DATA_OUT;destination.mkdir(parents=True,exist_ok=True)
    tables={'daily.csv.gz':daily,'actions.csv.gz':actions,'attribution.csv.gz':attribution,
            'accepted.csv.gz':accepted,'summary.csv':summary,'annual.csv':annual}
    for name,rows in tables.items():
        path=destination/name
        if path.exists():raise ValueError('canonical comparison output already exists; preserve prior evidence before an authorized changed attempt')
        pd.DataFrame(rows).to_csv(path,index=False)
    report=dict(task_id=TASK,unit_id='W13_MATCHED_INTERACTION_COMPARISON',source_identity='W13_FIXED_MATCHED_INTERACTION_COMPARISON',
        requires_model_version=False,candidate_formation_count=0,baseline_change_count=0,
        state='COMPLETE_10BPS_MATCHED_RESEARCH_SCREEN__SURVIVOR_COST_ROUTING_ROBUSTNESS_REMAIN' if not failures and complete_calendar else 'INCOMPLETE_EXACT_SOURCE_OR_GUARD_BLOCKER',
        compared_cells=len(cells),completed_cells=len(metrics),cost_bps=10.,sessions=len(calendar),
        failures=list(failures.values()),metrics=metrics,artifacts=[dict(path=DATA_OUT+'/'+name,sha256=raw_sha(destination/name),
        hash_mode='RAW_BYTES',rows=len(rows)) for name,rows in tables.items()],
        definition_reference='RESULTS/'+TASK+'/w13-causal-native-exit-correction.json',
        preserved_score_parameter_reference='RESULTS/'+TASK+'/w12-source-bound-replay-definition.json',
        native_exit_clock=CLOCK,
        source_binding_reference='RESULTS/'+TASK+'/w12-source-dependency-bindings.json',
        data_state='PIT_UNVERIFIED',research_qualification='PIT_PROXY_RESEARCH_ONLY',
        manual_checks=['hypothesis_candidate_and_attribution','source_inventory_pit_and_rebuild','candidate_freeze_reverse_completeness'],
        outstanding=['Serious integrated survivor5/25bps','Main routing/Activation/hysteresis/band matched attribution',
            'Actual largest-contributor exclusion replay and neighborhood stability','W14 independent/Jev review, source-formation reverse completeness, exact terminal CI/ACK'],
        job_complete=False,uses_2026_outcomes=False,freeze_authorized=False)
    (repo/REPORT).write_text(json.dumps(report,indent=2,default=lambda value:value.item() if isinstance(value,np.generic) else str(value))+'\n',encoding='utf8')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);args=parser.parse_args()
    result=run_comparison(args.repo,progress=lambda row:print(json.dumps(row),flush=True))
    print(json.dumps({'state':result['state'],'completed_cells':result['completed_cells'],'failures':result['failures']}),flush=True)
