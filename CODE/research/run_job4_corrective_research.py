"""Corrective research on the unchanged full-cohort engine; never action optimization."""
from __future__ import annotations
import argparse
import hashlib
import json
import time
import marshal
from functools import lru_cache
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job3_loser_dilution_three_stage as job3
from CODE.research.build_job4_target_weight_evidence import label_leaders
from CODE.research.build_job4_target_weight_evidence import _active_code_days
from CODE.research.run_job4_target_weight_portfolio import replay_year_target_weight
from CODE.research.job4_corrective_policies import MarketIndex, delay_entry, profit_retirement, fixed_lifecycle, conditioned_back
from tools.jev_checkpoints import evaluate_checkpoint

ROOT=Path('DATA/derived/job4_corrective_gcond_jev_20260927')
FMB=Path('DATA/derived/job3_loser_dilution_three_stage_20260927/candidate_states/front_middle_back_input_state.csv.gz')

def restore_fmb(base,saved):
    """Restore only saved engine inputs after an exact ordered identity match."""
    saved=saved.copy();base=base.copy()
    for col in ('signal_date','entry_date','exit_date'):
        saved[col]=pd.to_datetime(saved[col],errors='raise')
    keys=[c for c in ('signal_date','entry_date','code','lane','tier','tier_identity','selector_id') if c in base]
    if len(base)!=len(saved) or not base[keys].reset_index(drop=True).equals(saved[keys].reset_index(drop=True)):
        raise ValueError('FMB_SAVED_IDENTITY_MISMATCH')
    for col in ('exit_date','exit_price','m_score'):
        if col in saved: base[col]=saved[col].to_numpy()
    if (base.exit_date<base.entry_date).any(): raise ValueError('INVALID_RESTORED_EXIT')
    return base

def require_g_lock(root=ROOT):
    lock=json.loads((root/'g_baseline_lock.json').read_text())
    if lock.get('status')!='JOB4_G_BASELINE_LOCKED_RESEARCH_ONLY': raise ValueError('G_NOT_LOCKED')
    for row in lock['lineage']:
        raw=Path(row['path']).read_bytes()
        if row.get('hash_mode')=='UTF8_LF':raw=raw.replace(b'\r\n',b'\n')
        if hashlib.sha256(raw).hexdigest()!=row['sha256']: raise ValueError('G_LOCK_LINEAGE_DRIFT')
    return lock

def frame_hash(frame):
    return hashlib.sha256(pd.util.hash_pandas_object(frame,index=True).values.tobytes()+
                          '\n'.join(frame.columns).encode()).hexdigest()


@lru_cache(maxsize=1)
def immutable_source_hashes():
    paths=[gxm.DEFAULT_TRADES,gxm.DEFAULT_G,gxm.BENCHMARK,FMB,
           gxm.DEFAULT_SOURCE/'01_Raw_Market_2017_2021.zip',gxm.DEFAULT_SOURCE/'02_Raw_Market_2022_2025.zip']
    return {p.as_posix():gxm.sha256(p) for p in paths}

def replay(name,rows,g,markets,original,labels,*,cost=0,ceiling=None,ceiling_states=None,diagnostics=False):
    identity={'scored_frame_sha256':frame_hash(rows),'g_frame_sha256':frame_hash(g),
        'fingerprint_schema':2,'source_hashes':immutable_source_hashes(),
        'original_g_frame_sha256':frame_hash(original),
        'corrective_runner_sha256':gxm.sha256(Path(__file__)),
        'loaded_replay_logic_sha256':hashlib.sha256(marshal.dumps(replay.__code__)).hexdigest(),
        'engine_sha256':gxm.sha256(Path('CODE/research/run_job4_target_weight_portfolio.py')),
        'runner_sha256':gxm.sha256(Path(gxm.__file__)),'labels_sha256':frame_hash(labels),
        'benchmark_sha256':gxm.sha256(gxm.BENCHMARK),'transaction_cost_bps':cost,
        'policy_sha256':gxm.sha256(Path('CODE/research/job4_corrective_policies.py')),
        'ceiling':ceiling,'ceiling_states':sorted(ceiling_states) if ceiling_states else None}
    dest=ROOT/'replays'/name;dest.mkdir(parents=True,exist_ok=True)
    pin=dest/'corrective_input_fingerprint.json'
    if pin.exists() and json.loads(pin.read_text())!=identity:
        raise ValueError('CANDIDATE_CACHE_IDENTITY_CHANGED '+name)
    pin.write_text(json.dumps(identity,indent=2)+'\n')
    if diagnostics and (dest/'leader_routing_detail.csv').exists() and (dest/'portfolio_nav_result.json').exists():
        print('REUSE_EXACT_CORRECTIVE '+name,flush=True)
        return pd.read_csv(dest/'yearly_metrics.csv')
    detail=[]
    def monitored(trades,market,caps,sessions,**kwargs):
        year=int(sessions[0].year)
        if ceiling is not None:
            state=gxm._state_map(g,sessions).set_index('date').g_state_for_open
            kwargs['per_code_ceiling_by_date']={date:ceiling if ceiling_states is None or state[date] in ceiling_states else 1. for date in sessions}
        nav,events,exposure,stats=replay_year_target_weight(trades,market,caps,sessions,**kwargs)
        (dest/'nav').mkdir(exist_ok=True);nav.to_csv(dest/'nav'/f'{year}.csv',index=False)
        selected=labels.loc[labels.signal_date.dt.year.eq(year)&labels.leader_decile]
        active=_active_code_days(selected,sessions)
        pairs=pd.MultiIndex.from_frame(active[['date','code']])
        if exposure.empty:
            detail.append({'candidate_id':name,'year':year,'leader_capital_days':0.,'nonleader_capital_days':0.})
            return nav,events,exposure,stats
        isleader=pd.MultiIndex.from_frame(exposure[['date','code']]).isin(pairs)
        leaders=exposure.loc[isleader]
        e=events.copy();e['leader']=pd.MultiIndex.from_frame(e[['date','code']]).isin(pairs)
        buys=e.loc[e.event_type.eq('TARGET_INCREASE')];sells=e.loc[e.event_type.eq('TARGET_DECREASE')]
        totalbuy=buys.groupby('date').notional.sum();leadbuy=buys.loc[buys.leader].groupby('date').notional.sum().reindex(totalbuy.index,fill_value=0)
        sold=sells.groupby('date').notional.sum().reindex(totalbuy.index,fill_value=0)
        transfer=np.minimum(sold,totalbuy)*leadbuy/totalbuy.where(totalbuy.gt(0))
        close=market[['date','code','close']]
        held=leaders.merge(close,on=['date','code'],how='left',validate='one_to_one')
        if not held.empty:
            give=held.groupby('code').agg(peak=('close','max'),last=('close','last'),capital_days=('notional','sum'))
            giveback=float(((1-give['last']/give.peak)*give.capital_days).sum()/give.capital_days.sum())
        else:giveback=np.nan
        detail.append({'candidate_id':name,'year':year,'leader_codes_captured':int(leaders.code.nunique()),
            'leader_codes_signaled':int(selected.code.nunique()),'leader_capital_days':float(leaders.notional.sum()),
            'nonleader_capital_days':float(exposure.loc[~isleader].notional.sum()),
            'leader_mean_portfolio_weight':float(leaders.portfolio_weight.mean()),'leader_median_portfolio_weight':float(leaders.portfolio_weight.median()),
            'leader_funded_notional_share':float(leadbuy.sum()/totalbuy.sum()) if totalbuy.sum() else np.nan,
            'leader_valid_code_day_hold_coverage':len(leaders)/len(active) if len(active) else np.nan,
            'actual_same_session_sell_funded_leader_buys_prorata_ntd':float(transfer.sum()),
            'transfer_attribution':'PRO_RATA_FUNGIBLE_CASH_NOT_TRACED_DOLLARS',
            'leader_peak_to_last_held_close_giveback':giveback,
            'giveback_basis':'CAPITAL_DAY_WEIGHTED_CODE_PEAK_TO_LAST_HELD_CLOSE_AUDIT_ONLY_NOT_PNL',
            'p95_code_portfolio_weight':float(exposure.portfolio_weight.quantile(.95)),
            'max_code_portfolio_weight':float(exposure.portfolio_weight.max()),
            'actual_event_frame_sha256':frame_hash(events)})
        print('YEAR_DONE '+name+' '+str(year),flush=True)
        return nav,events,exposure,stats
    start=time.monotonic();print('REPLAY_START '+name,flush=True)
    result=gxm.replay_candidate(candidate_id=name,scored_trades=rows,g=g,g_profile=name,
        markets=markets,source=gxm.DEFAULT_SOURCE,original_g=original,output_root=ROOT,
        diagnostic_labels=labels,transaction_cost_bps=cost,replay_function=monitored if diagnostics or ceiling is not None else None)
    if detail:pd.DataFrame(detail).to_csv(dest/'leader_routing_detail.csv',index=False)
    print('REPLAY_DONE '+name+' seconds='+str(round(time.monotonic()-start,1)),flush=True)
    return result[0]

def checkpoint(name,choices,facts):
    path=ROOT/('jev_'+name.lower()+'.json')
    record=evaluate_checkpoint(checkpoint=name,input_scope={'choices':choices},
        evidence_hashes={'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json':gxm.sha256(Path('CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'))},
        deterministic_facts=facts)
    record['recorded_at_utc']=datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(record,indent=2)+'\n')
    return record

def load_inputs():
    require_g_lock()
    base=job3.normalized_trades(gxm.DEFAULT_TRADES)
    fmb=restore_fmb(base,pd.read_csv(FMB,dtype={'code':str},low_memory=False))
    original=pd.read_csv(gxm.DEFAULT_G);original['decision_date']=pd.to_datetime(original.decision_date)
    g=pd.read_csv(ROOT/'g_closure/CURRENT_REBUILT/daily_g_ledger.csv')
    g['decision_date']=pd.to_datetime(g.decision_date);g['current_cap']=g.current_cap.fillna(0.)
    labels=label_leaders(base)
    print('LOADING_2017_2025_MARKETS',flush=True)
    markets=gxm.load_markets(gxm.DEFAULT_SOURCE)
    return base,fmb,original,g,labels,markets

def run_modules(group):
    base,fmb,original,g,labels,markets=load_inputs()
    for name,rows,policy in module_candidates(group,base,fmb,g,markets):
        replay(name,rows,g,markets,original,labels,diagnostics=True,**policy)


def module_candidates(group,base,fmb,g,markets):
    states=g.set_index('decision_date').g_state
    signal_state=base.signal_date.map(states)
    index=MarketIndex(markets) if group in {'ALPHA','LIFECYCLE'} else None
    allmask=pd.Series(True,index=base.index)
    if group=='ALPHA':
        for scope,mask in [('GLOBAL',allmask),('YELLOW',signal_state.eq('YELLOW'))]:
            yield 'SELECT075__'+scope,fmb.loc[~mask | base.ret20_percentile.ge(.75)].copy(),{}
            yield 'ENTRY_DELAY1__'+scope,delay_entry(fmb,index,mask),{}
        for scope,st in [('GLOBAL',None),('YELLOW_ORANGE',{'YELLOW','ORANGE'})]:
            yield 'PROFIT030__'+scope,profit_retirement(fmb,index,states,states=st),{}
    elif group=='ROUTING':
        unconcentrated=job3.make_scores(fmb,front_factor=.5,middle_power=1.,candidate_id='NO_MIDDLE')
        conditional=fmb.copy();conditional.loc[~signal_state.eq('GREEN'),'m_score']=unconcentrated.loc[~signal_state.eq('GREEN'),'m_score']
        yield 'MIDDLE120__GREEN',conditional,{}
        del conditional,unconcentrated
        for scope,st in [('GLOBAL',None),('YELLOW_ORANGE',{'YELLOW','ORANGE'})]:
            yield 'SIZING001__'+scope,fmb,{'ceiling':.01,'ceiling_states':st}
        percentile=pd.to_numeric(base.ret20_percentile)
        ret_ratio=(1+1.5*(percentile-.5))/(1+1.*(percentile-.5))
        for scope,mask in [('GLOBAL',allmask),('GREEN',signal_state.eq('GREEN'))]:
            rows=fmb.copy();rows.loc[mask,'m_score']*=ret_ratio.loc[mask]**1.2
            yield 'RET20_TILT150__'+scope,rows,{}
        factors={'RET20':1+percentile-.5,'ALLOCATION034':base.tier_identity.map(gxm.im.ALLOCATION_034_WEIGHTS),
            'REVENUE':pd.Series(np.where(base.i_revenue_confirmed,1.4,np.where(base.i_revenue_available,.5,1.)),index=base.index)}
        for component,factor in factors.items():
            rows=fmb.copy();rows['m_score']/=factor**1.2
            yield 'ABLATE_'+component,rows,{}
    elif group=='LIFECYCLE':
        yield 'BACK__YELLOW_ORANGE_ENTRYCLOSE',conditioned_back(base,fmb,states),{}
        for scope,mask in [('GLOBAL',allmask),('GREEN',signal_state.eq('GREEN'))]:
            yield 'FIXED10__'+scope,fixed_lifecycle(base,fmb,index,mask,10),{}
        yield 'ABLATE_DYNAMIC',fixed_lifecycle(base,fmb,index,allmask,0),{}

def run_g():
    base=job3.normalized_trades(gxm.DEFAULT_TRADES)
    saved=pd.read_csv(FMB,dtype={'code':str},low_memory=False)
    fmb=restore_fmb(base,saved);labels=label_leaders(base)
    original=pd.read_csv(gxm.DEFAULT_G);original['decision_date']=pd.to_datetime(original.decision_date)
    print('LOADING_2017_2025_MARKETS',flush=True)
    markets=gxm.load_markets(gxm.DEFAULT_SOURCE)
    annual=[]
    for name in ('CURRENT_REBUILT','FALSE_BRAKE_YELLOW75','EARLY_RISK_ORANGE90'):
        g=pd.read_csv(ROOT/'g_closure'/name/'daily_g_ledger.csv')
        g['decision_date']=pd.to_datetime(g.decision_date);g['current_cap']=g.current_cap.fillna(0.)
        a=replay('G_CLOSURE__'+name,fmb,g,markets,original,labels)
        if name=='CURRENT_REBUILT':
            previous=pd.read_csv(job3.OUTPUT_ROOT/'matched_seven_cell_annual_metrics.csv')
            previous=previous[previous.candidate_id.eq('FRONT_MIDDLE_BACK')].sort_values('year')
            for field in ('yearly_return','mdd','mean_effective_holdings','turnover_notional'):
                np.testing.assert_allclose(a.sort_values('year')[field],previous[field],atol=1e-8,rtol=1e-9,equal_nan=True)
        annual.append(a)
        pd.concat(annual).to_csv(ROOT/'g_closure_portfolio_annual.csv',index=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['G','ALPHA','ROUTING','LIFECYCLE'],required=True)
    args=parser.parse_args()
    if args.stage=='G': run_g()
    else:run_modules(args.stage)
