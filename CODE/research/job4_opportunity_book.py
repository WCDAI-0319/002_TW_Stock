"""Shared observed-universe data and state view for Job4 research.

This representation preserves source limitations. It does not form a Candidate,
certify an instrument universe, infer unavailable information, or adopt a policy.
Prices/features are known at date close; execution is earliest next source session.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import uuid

import numpy as np
import pandas as pd

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


PRICE_FIELDS={'date','code','name','open','high','low','close','volume'}
SIGNAL_FIELDS={'signal_date','code','lane','tier_identity','ret20_percentile','m_score'}
REVENUE_FIELDS={'company_code','available_at','revenue_month','revenue_yoy_pct',
                'prior_revenue_yoy_pct','market','company_class'}
TIER_PRIORS={'MONSTER50_RADAR':.4402614228844489,'MONSTER50_CORE':1.2844166878772247,
             'RAPID20_RADAR':1.125889572830708,'RAPID20_CORE':1.0557994408916025,
             'RAPID20_HIGH_PRECISION':1.093632875516016}


def _dates(values):
    return pd.to_datetime(values,errors='raise').astype('datetime64[ns]')


def _bounded(values, label):
    if not values.between('2017-01-01','2025-12-31').all():
        raise ValueError(f'{label}: outside 2017-2025 / sealed dates')


def build_book(prices, revenue, signals, g, events, *, sessions=None):
    """Compute a source-close inventory, without Candidate/portfolio outcomes.

    `Main` entry flags refer only to existing native signals and Select075.
    Wider Activation admission remains unformed. Current holdings/identity/lot
    eligibility belongs to portfolio_view and the future candidate's own rules.
    """
    if set(prices)-PRICE_FIELDS or not {'date','code','open','high','low','close','volume'}<=set(prices):
        raise ValueError('prices require the OHLCV allowlist; future/extra fields forbidden')
    if set(signals)-SIGNAL_FIELDS or not SIGNAL_FIELDS<=set(signals):
        raise ValueError('signals require the decision-time allowlist; future/extra fields forbidden')
    p=prices.copy()
    p['date']=_dates(p.date); _bounded(p.date,'prices')
    p['code']=p.code.astype(str).str.zfill(4)
    if p.duplicated(['date','code']).any(): raise ValueError('duplicate date/code source')
    p=p.loc[p.code.str.fullmatch(r'[1-9]\d{3}')].sort_values(['code','date']).reset_index(drop=True)
    for c in ('open','high','low','close','volume'): p[c]=pd.to_numeric(p[c],errors='coerce')
    safe_close=p.close.where(p.close.gt(0))
    safe_volume=p.volume.where(p.volume.ge(0))
    bars=safe_close.groupby(p.code,sort=False)
    # These observations span calendar years; no annual warm-up/reset is applied.
    p['ret10']=bars.pct_change(10,fill_method=None)
    p['ret20']=bars.pct_change(20,fill_method=None)
    p['trend_ma20']=bars.transform(lambda x:x.rolling(20,min_periods=20).mean())
    volumes=safe_volume.groupby(p.code,sort=False)
    p['volume_mean20']=volumes.transform(lambda x:x.rolling(20,min_periods=20).mean())
    vol5=volumes.transform(lambda x:x.rolling(5,min_periods=5).mean())
    p['volume_ratio_5_20']=vol5/p.volume_mean20.where(p.volume_mean20.gt(0))
    p['liquidity_notional20']=p.close*p.volume_mean20
    # Resolve a missing event-day quote to its first later observation. No
    # earlier feature may see a future event. Prior events outside this carried
    # 61-observation block cannot contaminate the emitted current-year rows.
    resolved=[]
    e=events[['event_date','code']].copy(); e['event_date']=_dates(e.event_date)
    _bounded(e.event_date,'CA events'); e['code']=e.code.astype(str).str.zfill(4)
    event_dates=e.groupby('code').event_date.agg(list).to_dict()
    for code,block in p.groupby('code',sort=False):
        dates=pd.DatetimeIndex(block.date)
        for event in event_dates.get(code,[]):
            if event<dates[0] or event>dates[-1]: continue
            resolved.append({'code':code,'event_date':dates[dates.searchsorted(event)]})
    p=apply_post_event_quarantine(p,pd.DataFrame(resolved,columns=['event_date','code']),sessions=60)
    eligible_rank=~p.ca_quarantine60 & np.isfinite(p.ret20) & p.close.gt(0) & p.volume.gt(0)
    rank_input=p.ret20.where(eligible_rank)
    p['ret20_percentile']=rank_input.groupby(p.date).rank(pct=True,method='average')
    p['relative_strength20']=p.ret20-rank_input.groupby(p.date).transform('median')
    p['trend_valid']=p.close.ge(p.trend_ma20)
    p['observed_tradability_proxy']=p[['open','high','low','close']].gt(0).all(axis=1)&p.volume.gt(0)
    p['research_feature_eligible']=(p.observed_tradability_proxy & ~p.ca_quarantine60
        & np.isfinite(p[['ret10','ret20','trend_ma20','volume_ratio_5_20']]).all(axis=1))
    r=revenue.loc[:,sorted(REVENUE_FIELDS)].copy()
    r['company_code']=r.company_code.astype(str).str.zfill(4)
    r['available_at']=_dates(r.available_at)
    conservative=(pd.PeriodIndex(r.revenue_month,freq='M')+1).to_timestamp()+pd.Timedelta(days=10)
    if (r.available_at<conservative).any(): raise ValueError('revenue available before M+1/11')
    # A pre-2026 record may have a later publication. It cannot enter this window.
    r=r.loc[r.available_at.le(pd.Timestamp('2025-12-31'))]
    if r.groupby(['company_code','available_at']).revenue_yoy_pct.nunique().gt(1).any():
        raise ValueError('conflicting issuer/availability revenue rows')
    r=r.drop_duplicates(['company_code','available_at']).rename(columns={
        'company_code':'code','available_at':'revenue_available_at','market':'revenue_market'})
    p=pd.merge_asof(p.sort_values(['date','code']),r.sort_values(['revenue_available_at','code']),
        left_on='date',right_on='revenue_available_at',by='code',direction='backward')
    p['i_revenue_available']=p.revenue_available_at.notna()
    p['positive_yoy']=pd.to_numeric(p.revenue_yoy_pct,errors='coerce').gt(0)
    p['accelerating_yoy']=pd.to_numeric(p.revenue_yoy_pct,errors='coerce').gt(
        pd.to_numeric(p.prior_revenue_yoy_pct,errors='coerce'))
    p['i_revenue_confirmed']=p.i_revenue_available & p.positive_yoy & p.accelerating_yoy
    p['I_revenue_layer1']=np.select([p.i_revenue_confirmed,p.i_revenue_available],[1.4**1.3,.5**1.3],default=1.)
    p['I_revenue_layer2']=np.select([p.i_revenue_confirmed,p.i_revenue_available],[1.25,.75],default=1.)
    p['I_fundamental']=p.I_revenue_layer1*p.I_revenue_layer2
    p['I_event_news']=1.; p['I_total']=p.I_fundamental
    p['EPS']=np.nan; p['financial_quality']=np.nan; p['event_news_available_at']=pd.NaT
    p['M_ret20']=(.5+p.ret20_percentile)**1.3
    s=signals.copy(); s['signal_date']=_dates(s.signal_date); _bounded(s.signal_date,'signals')
    s['code']=s.code.astype(str).str.zfill(4)
    if not s.empty:
        if not s.tier_identity.isin(TIER_PRIORS).all(): raise ValueError('unknown native signal tier')
        if not pd.to_numeric(s.ret20_percentile).between(0,1).all(): raise ValueError('invalid native rank')
        if not pd.to_numeric(s.m_score).gt(0).all(): raise ValueError('invalid native signal score')
    s['native_signal_score']=pd.to_numeric(s.m_score)
    s['native_ret20_percentile']=pd.to_numeric(s.ret20_percentile)
    s['native_select075']=s.native_ret20_percentile.ge(.75)
    s['strategy_prior']=s.tier_identity.map(TIER_PRIORS)
    s=s.sort_values(['signal_date','code','native_signal_score','lane'],ascending=[True,True,False,True],kind='stable')
    # Preserve all native lanes in metadata; scores do not multiply overlapping names.
    lanes=s.groupby(['signal_date','code']).lane.agg(lambda x:'|'.join(sorted(set(x.astype(str)))))
    s=s.drop_duplicates(['signal_date','code']).set_index(['signal_date','code'])
    s['source_lanes']=lanes
    kept=['tier_identity','native_signal_score','native_ret20_percentile','native_select075','strategy_prior','source_lanes']
    s=s[kept].reset_index().rename(columns={'signal_date':'date'})
    p=p.merge(s,on=['date','code'],how='left',validate='one_to_one')
    p['main_signal_present']=p.native_signal_score.notna()
    p['main_entry_eligible']=p.main_signal_present & p.native_select075.fillna(False).astype(bool) & p.research_feature_eligible
    p['main_entry_reason']=np.select([~p.research_feature_eligible,~p.main_signal_present,p.main_entry_eligible],
        ['SOURCE_OR_FEATURE_FAIL_CLOSED','NO_NATIVE_MAIN_SIGNAL','NATIVE_SELECT075_RESEARCH'],default='NATIVE_SELECT075_REJECT')
    p['activation_entry_eligible']=False
    p['activation_entry_reason']='W7_QUALITY_POLICY_NOT_FORMED'
    budget=g[['decision_date','g_state','current_cap']].copy()
    budget['decision_date']=_dates(budget.decision_date); _bounded(budget.decision_date,'G')
    if budget.decision_date.duplicated().any(): raise ValueError('duplicate G ledger date')
    if not budget.current_cap.dropna().between(0,1).all(): raise ValueError('invalid G cap')
    if budget.loc[budget.g_state.eq('RED'),'current_cap'].fillna(0).gt(0).any(): raise ValueError('RED cap violates guard')
    budget=budget.rename(columns={'decision_date':'date','g_state':'G_state','current_cap':'G_source_cap'})
    p=p.merge(budget,on='date',how='left',validate='many_to_one')
    p['G_missing_fail_closed']=p.G_source_cap.isna()
    p['G_deployable_cap']=p.G_source_cap.fillna(0.)
    green=p.G_state.eq('GREEN')
    percentile=p.ret20_percentile
    tilt=((1+1.5*(percentile-.5))/(.5+percentile))**1.2
    p['M_green_interaction']=np.where(green,tilt,1.)
    p['M_total']=p.M_ret20*p.M_green_interaction
    p['strategy_prior']=p.strategy_prior.fillna(1.)
    p['base_I_M_score']=p.I_total*p.M_total
    p['analysis_reference_score']=p.base_I_M_score*p.strategy_prior
    p['full_observed_rank']=p.groupby('date').analysis_reference_score.rank(method='min',ascending=False)
    p['repeat_interaction']='CANDIDATE_PORTFOLIO_STATE_REQUIRED'
    calendar=pd.DatetimeIndex(sorted(set(_dates(pd.Series(sessions)) if sessions is not None else p.date)))
    _bounded(pd.Series(calendar),'sessions')
    next_date=dict(zip(calendar[:-1],calendar[1:]))
    p['earliest_executable_date']=p.date.map(next_date)
    p['source_cutoff']='DATE_CLOSE'
    return p.sort_values(['date','code']).reset_index(drop=True)


def portfolio_view(day, state, *, candidate_scores=None, score_definition=None):
    """Join the Candidate's actual state in memory, retaining lot identity.

    Never infer an accepted Run1 lot. State-only missing-quote holdings require
    an explicitly dated last-known quote; they stay locked and untradable.
    """
    out=day.copy(deep=True)
    if out.date.nunique()!=1 or out.code.duplicated().any(): raise ValueError('state view requires one unique day/code book')
    weights=[float(p.get('weight',0)) for p in state.values()]
    if any(not np.isfinite(w) or not 0<=w<=1 for w in weights) or sum(weights)>1+1e-10:
        raise ValueError('invalid long-only unlevered portfolio state')
    if sum(w>0 for w in weights)>15: raise ValueError('simultaneous holding limit exceeded')
    lot_ids=[]
    for position in state.values():
        lots=position.get('lots',[])
        if any(not np.isfinite(float(l['quantity'])) or float(l['quantity'])<0 for l in lots):
            raise ValueError('invalid long-only lot quantity')
        lot_ids.extend(str(l['lot_id']) for l in lots)
        if float(position.get('weight',0))>0 and (position.get('pool') not in {'MAIN','ACTIVATION'} or not lots):
            raise ValueError('holding requires actual pool and lot identity')
    if len(lot_ids)!=len(set(lot_ids)): raise ValueError('duplicate actual lot identity')
    for code,position in state.items():
        if code not in set(out.code):
            if not {'last_known_close','last_quote_date'}<=set(position):
                raise ValueError('held identity lacks a dated quote; unavailable source cannot be inferred')
            last=pd.Timestamp(position['last_quote_date'])
            if last>=out.date.iloc[0] or float(position['last_known_close'])<=0:
                raise ValueError('invalid last-known quote')
            extra={c:np.nan for c in out}; extra.update(date=out.date.iloc[0],code=code,
                close=float(position['last_known_close']),research_feature_eligible=False,
                observed_tradability_proxy=False,main_entry_eligible=False,activation_entry_eligible=False)
            out=pd.concat([out,pd.DataFrame([extra])],ignore_index=True)
    def value(code,key,default): return state.get(code,{}).get(key,default)
    out['current_weight']=[value(c,'weight',0.) for c in out.code]
    out['current_pool']=[value(c,'pool','CASH_OR_UNHELD') for c in out.code]
    out['holding_state']=[value(c,'holding_state','UNHELD') for c in out.code]
    out['current_lot_ids']=['|'.join(str(l['lot_id']) for l in value(c,'lots',[])) for c in out.code]
    out['current_lot_quantity']=[sum(float(l['quantity']) for l in value(c,'lots',[])) for c in out.code]
    out['actual_repeat_count']=[value(c,'repeat_count',0) for c in out.code]
    out['pending_lifecycle']=[value(c,'pending_action','NONE') for c in out.code]
    out['main_holding_eligible']=out.current_pool.eq('MAIN') & out.current_weight.gt(0)
    out['main_competition_eligible']=out.main_holding_eligible | out.main_entry_eligible.fillna(False).astype(bool)
    out['execution_locked']=~out.observed_tradability_proxy.fillna(False).astype(bool)
    if candidate_scores is not None:
        if not score_definition or set(candidate_scores)-set(out.code):
            raise ValueError('Candidate score requires its exact definition and known identities')
        if any(not np.isfinite(float(s)) or float(s)<0 for s in candidate_scores.values()):
            raise ValueError('invalid Candidate scores')
    out['final_score']=out.code.map(candidate_scores or {})
    out['final_rank']=out.final_score.rank(method='min',ascending=False)
    out['score_definition']=score_definition or 'CANDIDATE_MODEL_NOT_BOUND'
    out['true_main_empty']=not out.main_holding_eligible.any() and not out.main_entry_eligible.fillna(False).any()
    return out.sort_values('code').reset_index(drop=True)


def _sha(path):
    result=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''): result.update(block)
    return result.hexdigest()


def _write_gzip_csv(frame, path):
    # A temporary filename and wall-clock time never alter the artifact bytes.
    with Path(path).open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=9) as compressed:
            with io.TextIOWrapper(compressed,encoding='utf8',newline='') as writer:
                frame.to_csv(writer,index=False,date_format='%Y-%m-%d')


def generate(repo, market_source, output, *, on_part=None):
    """Create the sole shared book by year-sized chunks, preserving warm-up.

    Existing source artifacts are references. Repeated runtime chunks are
    transient DataFrames, not persisted Candidate-specific dependency bundles.
    """
    rpath=repo/'DATA/derived/job3_third_revision/i_revenue_inventory_20260922/i_mops_revenue_issuer_panel_2017_2025.csv.gz'
    revenue=pd.read_csv(rpath,usecols=sorted(REVENUE_FIELDS),dtype={'company_code':str})
    spath=repo/'DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz'
    signals=pd.read_csv(spath,usecols=sorted(SIGNAL_FIELDS),dtype={'code':str},low_memory=False)
    signals['signal_date']=_dates(signals.signal_date)
    gpath=repo/'DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv'
    g=pd.read_csv(gpath,usecols=['decision_date','g_state','current_cap'])
    event_paths=sorted((repo/'DATA/raw/monster50_pit/TWSE/ex_right').glob('*/*_ex_right_events.csv'))
    if len(event_paths)!=9: raise ValueError('exact nine-year CA event source coverage required')
    events=pd.concat([pd.read_csv(p,usecols=['event_date','code'],dtype={'code':str}) for p in event_paths],ignore_index=True)
    # Inventory every source calendar before publishing a dataset. This reads
    # date columns only and does not materialize another market dependency copy.
    calendars=[]
    for year in range(2017,2026):
        name='01_Raw_Market_2017_2021.zip' if year<=2021 else '02_Raw_Market_2022_2025.zip'
        frame=load_nested_yearly_market_csv(market_source/name,year)
        dates=_dates(frame.date); _bounded(dates,'annual market')
        if not dates.dt.year.eq(year).all(): raise ValueError('annual member period mismatch')
        calendars.extend(dates.unique())
    calendar=pd.DatetimeIndex(sorted(set(calendars)))
    if output.exists(): raise ValueError('canonical book exists; verify/reuse its definition fingerprint instead of overwriting')
    repo=repo.resolve(); output=output.resolve()
    expected=repo/'DATA/derived/job4_capital_rotation_20261002/opportunity_book.csv.gz'
    if output!=expected or not output.is_relative_to(repo): raise ValueError('book target outside exact canonical scope')
    output.parent.mkdir(parents=True,exist_ok=True)
    quarantine=repo/'tools/.runtime/codex/JOB4-CAPITAL-ROTATION-REOPEN-20261002/quarantine'
    if not quarantine.resolve().is_relative_to(repo): raise ValueError('temporary quarantine escaped checkout')
    quarantine.mkdir(parents=True,exist_ok=True)
    partial=quarantine/('book-'+uuid.uuid4().hex[:8]+'.partial.csv.gz')
    carry=pd.DataFrame(); count=0; by_year=[]
    source_files=[rpath,spath,gpath,*event_paths,market_source/'01_Raw_Market_2017_2021.zip',market_source/'02_Raw_Market_2022_2025.zip']
    recipe={'schema':'JOB4_SHARED_BOOK_V1','pandas_version':pd.__version__,'numpy_version':np.__version__,
        'code_UTF8_LF_sha256':hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
        'inputs':{p.as_posix():_sha(p) for p in source_files},'storage':'DISJOINT_ANNUAL_PARTS_ONE_REFERENCE_INDEX','annual_strategy_reset':False}
    fingerprint=hashlib.sha256(json.dumps(recipe,sort_keys=True).encode()).hexdigest()
    progress_path=quarantine.parent/'book-generation-progress.json'
    progress={'definition_input_fingerprint':fingerprint,'parts':{}}
    if progress_path.exists():
        progress=json.loads(progress_path.read_text(encoding='utf8'))
        if progress['definition_input_fingerprint']!=fingerprint: raise ValueError('shared book source/definition drift; preserve earlier parts and replan affected derivation')
    for year in range(2017,2026):
            name='01_Raw_Market_2017_2021.zip' if year<=2021 else '02_Raw_Market_2022_2025.zip'
            annual=load_nested_yearly_market_csv(market_source/name,year)
            annual['date']=_dates(annual.date)
            joined=pd.concat([carry,annual],ignore_index=True) if not carry.empty else annual
            part=output.parent/f'book_{year}.csv.gz'
            if not part.resolve().is_relative_to(output.parent.resolve()): raise ValueError('partition path escaped canonical dataset')
            prior=progress['parts'].get(str(year))
            if part.exists():
                if not prior or _sha(part)!=prior['sha256']: raise ValueError('unverified existing shared partition; no overwrite')
                row=prior
            else:
                relevant=signals.loc[signals.signal_date.isin(joined.date.unique())]
                book=build_book(joined,revenue,relevant,g,events,sessions=calendar)
                book=book.loc[book.date.dt.year.eq(year)]
                part_tmp=quarantine/(f'book_{year}-'+uuid.uuid4().hex[:8]+'.partial.csv.gz')
                _write_gzip_csv(book,part_tmp)
                if part.exists(): raise ValueError('partition appeared during generation; preserve partial')
                part_tmp.replace(part)
                row={'year':year,'rows':len(book),'main_entries':int(book.main_entry_eligible.sum()),
                    'feature_eligible':int(book.research_feature_eligible.sum()),'CA_quarantine':int(book.ca_quarantine60.sum()),
                    'I_available':int(book.i_revenue_available.sum()),'G_fail_closed':int(book.G_missing_fail_closed.sum()),
                    'path':part.relative_to(repo).as_posix(),'sha256':_sha(part),'size':part.stat().st_size,
                    'definition_input_fingerprint':fingerprint}
                progress['parts'][str(year)]=row
                progress_path.write_text(json.dumps(progress,indent=2)+'\n',encoding='utf8')
                del book
            count+=row['rows']; by_year.append(row)
            if on_part: on_part(row)
            print(json.dumps(by_year[-1]),flush=True)
            # 61 code observations preserve the known post-event quarantine and
            # all 20-observation features across an annual processing boundary.
            carry=joined.sort_values(['code','date']).groupby('code',sort=False).tail(61).copy()
            del annual,joined
    _write_gzip_csv(pd.DataFrame(by_year),partial)
    if output.exists(): raise ValueError('canonical book appeared during generation; preserve ignored partial for review')
    partial.replace(output)
    return {'rows':count,'by_year':by_year,'path':output.relative_to(repo).as_posix(),
        'sha256':_sha(output),'size':output.stat().st_size,'recipe':recipe,'definition_input_fingerprint':fingerprint}


def load_book(repo, year):
    """Read the unique referenced partition; there are no per-Candidate copies."""
    if not 2017<=year<=2025: raise ValueError('book year outside sealed development boundary')
    index=pd.read_csv(repo/'DATA/derived/job4_capital_rotation_20261002/opportunity_book.csv.gz')
    rows=index.loc[index.year.eq(year)]
    if len(rows)!=1: raise ValueError('book partition identity is not unique')
    row=rows.iloc[0]; path=(repo/row.path).resolve()
    expected=(repo/f'DATA/derived/job4_capital_rotation_20261002/book_{year}.csv.gz').resolve()
    if path!=expected or _sha(path)!=row.sha256: raise ValueError('shared book partition path/hash drift')
    frame=pd.read_csv(path,dtype={'code':str},parse_dates=['date','revenue_available_at','earliest_executable_date'])
    if len(frame)!=int(row.rows) or not frame.date.dt.year.eq(year).all() or frame.duplicated(['date','code']).any():
        raise ValueError('shared book coverage/identity drift')
    return frame


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repo',type=Path,required=True)
    parser.add_argument('--market-source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(generate(args.repo,args.market_source,args.output)),flush=True)
