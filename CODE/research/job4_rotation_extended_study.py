"""Fixed declared routing/removal diagnostics over the existing wallet owners."""
from __future__ import annotations
import argparse,copy,json
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from CODE.research.job4_rotation_replay import TASK,ReplayChain,verified_sources,raw_sha
from CODE.research.job4_rotation_exit_clock import CLOCK,causal_exit_records
from CODE.research.job4_rotation_metrics import accounting_attribution,performance_summary,matched_benchmark_summary,_benchmark
from CODE.research.job4_rotation_seed_refill import SeedRefillChain,ADMISSION_POLICY

TABLES=('daily.csv.gz','actions.csv.gz','attribution.csv.gz','accepted.csv.gz','summary.csv','annual.csv','promotions.csv.gz')
STUDIES={
    'routing':dict(unit_id='W13_MAIN_ROUTING_COMPARISON',
        protocol='RESULTS/'+TASK+'/w13-main-routing-definition.json',
        report='RESULTS/'+TASK+'/w13-main-routing-comparison.json',
        output='DATA/derived/job4_capital_rotation_20261002/w13_main_routing'),
    'routing_cost':dict(unit_id='W13_MAIN_ROUTING_SURVIVOR_COST',
        protocol='RESULTS/'+TASK+'/w13-main-routing-survivor-cost-protocol.json',
        report='RESULTS/'+TASK+'/w13-main-routing-survivor-cost.json',
        output='DATA/derived/job4_capital_rotation_20261002/w13_main_routing_cost'),
    'exclusion':dict(unit_id='W13_LARGEST_CONTRIBUTOR_EXCLUSION',
        protocol='RESULTS/'+TASK+'/w13-largest-contributor-exclusion-protocol.json',
        report='RESULTS/'+TASK+'/w13-largest-contributor-exclusion.json',
        output='DATA/derived/job4_capital_rotation_20261002/w13_actual_exclusion')}

def make_chains(cases,records,events,bindings):
    if not cases:raise ValueError('nonempty exact declared cases required')
    keys=[(c['cell']['identity'],c['cost_bps']) for c in cases]
    if len(set(keys))!=len(keys):raise ValueError('duplicate economic case')
    records=causal_exit_records(records);chains=[]
    for case in cases:
        cell=case['cell'];policy=cell.get('admission_policy')
        if cell.get('native_exit_clock')!=CLOCK or policy not in (None,ADMISSION_POLICY):
            raise ValueError('unknown admission or native Exit clock')
        if case['cost_bps'] not in (5.,10.,25.):raise ValueError('undeclared cost family')
        cls=SeedRefillChain if policy else ReplayChain
        chains.append(cls(cell,records,events,bindings,cost_bps=case['cost_bps'],excluded_codes=case.get('excluded_codes',())))
    return chains

def study_exit_code(report):
    return 0 if report['sessions']==2194 and report['completed_cases']==report['compared_cases']>0 and not report['failures'] else 2

def run_study(repo,study,*,progress=None):
    repo=Path(repo)
    if study not in STUDIES:raise ValueError('unknown fixed study')
    spec=STUDIES[study]
    if (repo/spec['report']).exists() or any((repo/(spec['output']+'/'+n)).exists() for n in TABLES):
        raise ValueError('canonical evidence already exists; preserve prior attempt')
    prepared=json.loads((repo/spec['protocol']).read_text())
    protocol=prepared['protocol']
    if prepared.get('state')!='DEFINITION_VALIDATED_FOR_EXECUTION' or protocol['native_exit_clock']!=CLOCK:
        raise ValueError('published validated definition required')
    if protocol['uses_2026_outcomes'] or protocol['qualification']!='PIT_PROXY_RESEARCH_ONLY':
        raise ValueError('sealed proxy research only')
    for ref in prepared['input_references']:
        raw=(repo/ref['path']).read_bytes()
        if ref['hash_mode']=='UTF8_LF':raw=raw.replace(b'\r\n',b'\n')
        if __import__('hashlib').sha256(raw).hexdigest()!=ref['sha256']:
            raise ValueError('declared study input drift: '+ref['path'])
    cases=protocol['cases'];records,events,bindings,frames=verified_sources(repo)
    chains=make_chains(cases,records,events,bindings)
    failures={};totals=[defaultdict(float) for _ in chains];identities=[defaultdict(float) for _ in chains]
    pool_totals=[defaultdict(float) for _ in chains];origin_totals=[defaultdict(float) for _ in chains]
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
                    attribution.append(dict(cell=cid,cost_bps=cost,grain='CODE_DATE',date=date.date().isoformat(),code=code,pnl=value,capital_fraction=weights.get(code,0.)))
                for key,value in pnl['identity_pnl'].items():identities[i][(key,int(date.year))]+=value
                for grain,name,target in [('CURRENT_POOL_DATE','pool_pnl',pool_totals[i]),('ORIGIN_POOL_DATE','origin_pnl',origin_totals[i])]:
                    for pool,value in pnl[name].items():
                        target[pool]+=value
                        attribution.append(dict(cell=cid,cost_bps=cost,grain=grain,date=date.date().isoformat(),pool=pool,pnl=value))
            except Exception as error:
                failures[i]=dict(cell=cid,cost_bps=cost,date=date.date().isoformat(),error_type=type(error).__name__,reason=str(error),completed_sessions=len(chain.daily))
                if progress:progress(dict(event='CELL_BLOCKED',**failures[i]))
        previous=frame
        if progress and (len(calendar)%25==0 or len(failures)==len(chains)):
            progress(dict(event='EXTENDED_STUDY_PROGRESS',study=study,sessions=len(calendar),date=date.date().isoformat(),active_cases=len(chains)-len(failures),blocked_cases=len(failures)))
        if len(failures)==len(chains):break
    complete=len(calendar)==2194 and {d.year for d in calendar}==set(range(2017,2026))
    benchmark=_benchmark(repo,calendar) if complete else None
    daily=[];actions=[];accepted=[];summary=[];annual=[];promotions=[];metrics={}
    for i,chain in enumerate(chains):
        cid=chain.cell['identity'];cost=chain.cost_bps
        for target,rows in [(daily,chain.daily),(actions,chain.actions),(accepted,chain.known.values()),(promotions,chain.promotion_events)]:
            target.extend(dict(cell=cid,cost_bps=cost,**r) for r in rows)
        attribution.extend(dict(cell=cid,cost_bps=cost,grain='ACCEPTED_IDENTITY_YEAR',year=y,accepted_identity=k,pnl=v) for (k,y),v in identities[i].items())
        if i in failures or not complete:
            summary.append(dict(cell=cid,cost_bps=cost,state='INCOMPLETE',completed_sessions=len(chain.daily)));continue
        f=pd.DataFrame(chain.daily);m=performance_summary(f,totals[i],initial=chain.initial,require_complete=True)
        m.update(benchmark=matched_benchmark_summary(f,benchmark),year_boundary_carries=chain.carries,
            action_attribution=dict(pd.Series([a['reason'] for a in chain.actions],dtype=object).value_counts().items()),
            current_pool_pnl=dict(pool_totals[i]),origin_pool_lifetime_pnl=dict(origin_totals[i]),
            main_empty_sessions=int(f.true_main_empty.sum()),activation_close_holding_sessions=int(f.activation_fraction.gt(0).sum()),
            actual_lot_promotion_events=len(chain.promotion_events),final_wallet=chain.wallet,
            exclusion_codes=sorted(chain.excluded),actual_removal_replay=(study=='exclusion'))
        if 'refill_admission_phase' in f:
            m['refill_phase_sessions']=dict(f.refill_admission_phase.value_counts().items())
            m['suppressed_unheld_main_signal_rows']=int(f.suppressed_unheld_main_signals.fillna(0).sum())
        metrics[cid+'::COST_'+str(int(cost))]=m
        summary.append(dict(cell=cid,cost_bps=cost,state='COMPLETE_RESEARCH_PROTOCOL',**{k:m[k] for k in ['same_chain_cagr','terminal_wealth','mdd','fees','actions']}))
        annual.extend(dict(cell=cid,cost_bps=cost,year=y,return_=v,benchmark_return=m['benchmark']['annual'][y],benchmark_deficit=v-m['benchmark']['annual'][y]) for y,v in m['annual'].items())
    destination=repo/spec['output'];destination.mkdir(parents=True,exist_ok=True)
    tables=dict(zip(TABLES,[daily,actions,attribution,accepted,summary,annual,promotions]))
    for name,rows in tables.items():
        columns=['cell','cost_bps','lot_id','execution_date','native_lifecycle_identity','accepted_identity_preserved'] if name=='promotions.csv.gz' else None
        pd.DataFrame(rows,columns=columns).to_csv(destination/name,index=False)
    report=dict(task_id=TASK,unit_id=spec['unit_id'],source_identity='W13_DECLARED_'+study.upper()+'_STUDY',requires_model_version=False,
        candidate_formation_count=0,baseline_change_count=0,compared_cases=len(chains),completed_cases=len(metrics),sessions=len(calendar),
        failures=list(failures.values()),metrics=metrics,definition_reference=spec['protocol'],native_exit_clock=CLOCK,
        data_state='PIT_UNVERIFIED',research_qualification='PIT_PROXY_RESEARCH_ONLY',job_complete=False,uses_2026_outcomes=False,freeze_authorized=False,
        artifacts=[dict(path=spec['output']+'/'+n,hash_mode='RAW_BYTES',sha256=raw_sha(destination/n),rows=len(rows)) for n,rows in tables.items()])
    report['accepted_metadata_role_boundary']='Known metadata includes actual funded accepted identities and native lifecycle links of funded promotions. A native link is not another funded lot or a reconstructed Run1 acceptance; promotions.csv binds the existing exact accepted identity and lot to that link.'
    report['exclusion_scope']='Funding legality only; source Main witnesses are preserved.' if study=='exclusion' else None
    report['state']='COMPLETE_DECLARED_RESEARCH_STUDY__REVIEW_REMAINS' if study_exit_code(report)==0 else 'INCOMPLETE_EXACT_GUARD_OR_SOURCE'
    (repo/spec['report']).write_text(json.dumps(report,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))+'\n',encoding='utf8')
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--study',choices=sorted(STUDIES),required=True)
    args=parser.parse_args();report=run_study(args.repo,args.study,progress=lambda r:print(json.dumps(r),flush=True))
    print(json.dumps({k:report[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True)
    raise SystemExit(study_exit_code(report))
