"""Source-bound, continuous one-wallet Capital Rotation research caller.

The book is an observed-universe research proxy. This new score definition is
not V4 parity and the native source-row namespace is not Run1 accepted identity.
Only prior-close features enter decisions; next-open quotes enter accounting.
Native Exit dates are a separately released inherited lifecycle event stream.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.job4_capital_routing import route_targets
from CODE.research.job4_capital_auction import ADD_FACTS
from CODE.research.job4_concentration import POLICY_FAMILY
from CODE.research.job4_opportunity_book import load_book
from CODE.research.job4_rotation_execution import (
    close_lots, derive_add_facts, new_wallet, rebalance_wallet, wallet_value,
)
from CODE.research.run_job4_im_addreduce_lifecycle import ALLOCATION_034_WEIGHTS


TASK = 'JOB4-CAPITAL-ROTATION-REOPEN-20261002'
SCORE_DEFINITION = 'JOB4_FULL_OBSERVED_BOOK_I1_NATIVE_PRIOR_ACTUAL_REPEAT_V1'
CHANNELS = {'none', 'full_score', 'ranking_only', 'target_only', 'hurdle_only',
            'rank_target', 'all'}
NATIVE_PATH = 'DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz'
G_PATH = 'DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv'
BINDING_PATH = 'RESULTS/'+TASK+'/w12-source-dependency-bindings.json'
FEATURE_FIELDS = ['date','code','open','close','ret20_percentile','M_ret20',
    'M_green_interaction','i_revenue_available','i_revenue_confirmed',
    'I_revenue_layer1','I_revenue_layer2','research_feature_eligible','trend_valid',
    'observed_tradability_proxy','main_entry_eligible','tier_identity',
    'G_deployable_cap','G_state','revenue_available_at']


def _date(value):
    out = pd.Timestamp(value)
    if pd.isna(out) or not pd.Timestamp('2017-01-01') <= out <= pd.Timestamp('2025-12-31'):
        raise ValueError('source or decision outside sealed 2017-2025 development clock')
    return out


def raw_sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''): h.update(block)
    return h.hexdigest()


def predeclared_cells():
    cells = []
    def append(stage, i2, repeat, concentration, channel):
        identity = f'BOOK_I2{int(i2)}_R{int(repeat)}_{concentration.upper()}_{channel.upper()}_V1'
        cells.append(dict(identity=identity, stage=stage, i2=i2, repeat=repeat,
            concentration=concentration, channel=channel, main='fullmarket',
            activation='off', hurdle=0., band=0.))
    for i2, repeat, concentration in itertools.product((False,True),(False,True),POLICY_FAMILY):
        append('I2_REPEAT_CONCENTRATION', i2, repeat, concentration, 'full_score' if repeat else 'none')
    # Matched I2-off repeat controls already occur in the twenty base cells.
    for concentration, channel in itertools.product(('broad','medium','concentrated'),
                                                     ('ranking_only','target_only','hurdle_only')):
        append('IGNITION_CHANNEL_ABLATION', False, True, concentration, channel)
    for concentration, channel in itertools.product(('adaptive_gap','adaptive_hhi'),('rank_target','all')):
        append('SELECTED_CHANNEL_COMBINATIONS', False, True, concentration, channel)
    return cells


def _prior(tier):
    if pd.isna(tier) or tier == 'UNAVAILABLE_FULL_UNIVERSE_NATIVE_TIER': return 1.
    if tier not in ALLOCATION_034_WEIGHTS: raise ValueError('unknown native prior cannot be invented')
    radar = str(tier).endswith('_RADAR')
    native = 1.25 if tier == 'RAPID20_HIGH_PRECISION' else .75 if radar else 1.
    return ALLOCATION_034_WEIGHTS[tier]**1.3 * (.5 if radar else 1.) * native


def score_observations(frame, *, i2):
    """I1 retained; optional I2; pure ret20/GREEN; exact neutral missing prior.

    Native signal score, historical repeat labels, future outcomes and the book
    analysis score are deliberately absent from this explicit feature contract.
    Invalid/unobservable research features receive zero, never imputed quality.
    """
    required = {'date','revenue_available_at','i_revenue_available','i_revenue_confirmed',
                'M_ret20','M_green_interaction','tier_identity','research_feature_eligible'}
    if not required <= set(frame): raise ValueError('source-bound scoring feature contract missing')
    dates = pd.to_datetime(frame.date, errors='raise')
    if not dates.between('2017-01-01','2025-12-31').all(): raise ValueError('sealed score clock')
    revenue_clock = pd.to_datetime(frame.revenue_available_at, errors='raise')
    if (revenue_clock.notna() & revenue_clock.gt(dates)).any(): raise ValueError('future revenue publication')
    for key in ['i_revenue_available','i_revenue_confirmed','research_feature_eligible']:
        if not pd.api.types.is_bool_dtype(frame[key]) and not frame[key].map(lambda x:isinstance(x,(bool,np.bool_))).all():
            raise ValueError('source feature flags must be literal booleans')
    available, confirmed = frame.i_revenue_available, frame.i_revenue_confirmed
    if (confirmed & ~available).any(): raise ValueError('unavailable revenue cannot be confirmed')
    first = np.where(confirmed,1.4,np.where(available,.5,1.))**1.3
    second = np.where(confirmed,1.25,np.where(available,.75,1.)) if i2 else 1.
    momentum = pd.to_numeric(frame.M_ret20,errors='raise')*pd.to_numeric(frame.M_green_interaction,errors='raise')
    tiers = frame.tier_identity
    if (tiers.notna() & ~tiers.isin([*ALLOCATION_034_WEIGHTS,'UNAVAILABLE_FULL_UNIVERSE_NATIVE_TIER'])).any():
        raise ValueError('unknown native prior cannot be invented')
    prior = tiers.map({key:_prior(key) for key in ALLOCATION_034_WEIGHTS}).fillna(1.)
    result = pd.Series(first*second*momentum*prior, index=frame.index)
    valid = frame.research_feature_eligible & np.isfinite(result) & result.ge(0)
    return result.where(valid,0.).astype(float)


def repeat_multiplier(history, key, decision, confirmed):
    """Count prior actually funded admissions in the last ten calendar days.

    This new causal namespace is distinct from Run1 or native precomputed repeat
    labels. The first observed repeat gets 1.5, later repeats 1.25. Missing
    confirmation is neutral. Current/future funded records are never counted.
    """
    decision = _date(decision)
    if any(_date(date) > decision for _,date,_ in history): raise ValueError('future funded repeat history')
    count = len({identity for k,date,identity in history
                 if k == key and decision-pd.Timedelta(days=10) <= _date(date) <= decision})
    return 1. if not confirmed or not count else 1.5 if count == 1 else 1.25


def integrated_targets(frame, *, cap, concentration, channel, main='fullmarket',
                       activation='off', hurdle=0.):
    """Separate score, selection, target and incumbent-hurdle channels.

    All hypotheses scan the complete supplied Universe first. Compact numerical
    input is the union of actual holdings, raw-quality top fifteen, priority top
    fifteen and an explicit global Main-entry witness. Ranking-only changes that
    selection while retaining raw within-selection weights/quality. Target-only
    retains the raw selection and applies repeat excess weights once. Its
    operational budget is rescaled to the exact raw-quality deployment under the
    unchanged source G. Hurdle-only adds up to .1 incumbent priority, without
    increasing original score quality. Legal displaced holdings are Replacement.
    """
    if channel not in CHANNELS: raise ValueError('unknown integrated channel')
    if not np.isfinite(cap) or not 0 <= cap <= 1: raise ValueError('invalid source G')
    f = frame.copy(deep=True).reset_index(drop=True)
    if f.empty: raise ValueError('explicit observed Universe required')
    raw = f.final_score.astype(float)
    boost = f.repeat_multiplier.astype(float)
    if not np.isfinite(boost).all() or not boost.between(1.,1.5).all(): raise ValueError('invalid observed repeat boost')
    held = f.current_weight.gt(0); locked = held & ~f.tradable
    empty = not (held & f.current_pool.eq('MAIN')).any() and not f.main_entry_eligible.any()
    if empty:
        eligible = f.research_feature_eligible & f.trend_valid
        if activation == 'off': eligible &= False
        elif activation == 'm65': eligible &= f.ret20_percentile.ge(.65)
        elif activation == 'm70_i': eligible &= f.ret20_percentile.ge(.70) & f.i_revenue_confirmed
        else: raise ValueError('unknown Activation')
    else:
        eligible = (held & f.current_pool.eq('MAIN'))
        if main != 'refill': eligible |= f.main_entry_eligible
    eligible &= f.legal & f.tradable
    base_h = .2 if main == 'hybrid' and hurdle == 0. else hurdle
    if channel in {'hurdle_only','all'} and held.any():
        base_h = min(.5, base_h+.2*float((boost.loc[held]-1.).max()))
    rank_boost = channel in {'full_score','ranking_only','rank_target','all'}
    target_boost = channel in {'full_score','target_only','rank_target','all'}
    selected_score = raw*(boost if rank_boost else 1.)*np.where(held,1.+base_h,1.)
    slots = 15-int(locked.sum())
    def top(score):
        rows = f.loc[eligible & score.gt(1.),['code']].copy(); rows['score'] = score.loc[rows.index]
        return rows.sort_values(['score','code'],ascending=[False,True],kind='mergesort').head(slots).index
    raw_top, selected = top(raw*np.where(held,1.+base_h,1.)), top(selected_score)
    admission = selected if rank_boost else raw_top
    indices = set(admission)|set(raw_top)|set(f.index[held])
    if f.main_entry_eligible.any(): indices.add(int(f.index[f.main_entry_eligible][0]))
    if not indices: indices.add(0)
    short = f.loc[sorted(indices)].copy().reset_index(drop=True)
    allowed = set(f.loc[admission,'code'])
    original_legal = short.legal.copy(); original_raw = short.final_score.copy()
    short['legal'] &= short.code.isin(allowed) | (short.current_weight.gt(0) & ~short.tradable)
    if target_boost: short['final_score'] *= short.repeat_multiplier
    operational_cap = cap
    raw_quality = float(np.clip(float(raw.loc[eligible].max())-1.,0.,1.)) if eligible.any() else 0.
    if channel in {'target_only','rank_target','all'}:
        selected_raw = f.code.isin(allowed) & eligible
        raw_quality = float(np.clip(float(raw.loc[selected_raw].max())-1.,0.,1.)) if selected_raw.any() else 0.
        boosted_best = float((raw*boost).loc[selected_raw].max()) if selected_raw.any() else 1.
        boosted_quality = float(np.clip(boosted_best-1.,0.,1.))
        locked_weight = float(f.loc[locked,'current_weight'].sum())
        operational_cap = locked_weight+(cap-locked_weight)*(raw_quality/boosted_quality if boosted_quality else 0.)
    result = route_targets(short,cap=operational_cap,score_definition=SCORE_DEFINITION+'::'+channel,
        main_policy=main,activation_policy=activation,concentration_policy=concentration,
        incumbent_hurdle=base_h)
    t = result['targets']
    displaced = original_legal & ~short.legal & t.current_weight.gt(0) & t.tradable
    t.loc[displaced,'reason'] = 'G_REDUCTION' if cap < float(f.current_weight.sum())-1e-10 else 'REPLACEMENT'
    t['original_quality_score'] = original_raw
    if channel in {'target_only','rank_target','all'}:
        result['quality_deployment_fraction'] = raw_quality
    result.update(G_cap=float(cap), channel=channel, source_G_cap=float(cap),
                  operational_quality_budget_cap=float(operational_cap), full_universe_rows=len(f))
    return result


def native_records(rows, source_path, source_sha256):
    """Separate admission metadata from the inherited lifecycle release clock."""
    records = {}; events = {}
    columns = ['signal_date','entry_date','exit_date','code','lane','tier_identity','entry_tier','policy_id']
    if not set(columns) <= set(rows): raise ValueError('native lifecycle source fields missing')
    for ordinal, row in enumerate(rows[columns].itertuples(index=False)):
        signal, entry, release = map(_date,[row.signal_date,row.entry_date,row.exit_date])
        if not signal < entry <= release: raise ValueError('native lifecycle source clock drift')
        _prior(row.tier_identity)
        identity = 'NATIVE_CURRENT_SOURCE_ROW::'+source_sha256+'::'+str(ordinal)
        meta = dict(identity=identity,code=str(row.code),signal_date=signal.date().isoformat(),
            accepted_entry_date=entry.date().isoformat(),
            entry_tier='UNAVAILABLE_CURRENT_NATIVE_TIER' if pd.isna(row.entry_tier) else str(row.entry_tier),
            repeat_key=str(row.code)+'::'+str(row.lane)+'::'+str(row.tier_identity),origin_pool='MAIN',
            source_path=source_path,source_sha256=source_sha256,
            lifecycle_rule=str(row.policy_id)+'::C_DYNAMIC_TREND20_NATIVE_CURRENT',native_tier=str(row.tier_identity))
        records[identity] = {'metadata':meta,'release_date':release}
        # Tie-breaking is original ordinal only; no Exit/PnL chooses an admission.
        events.setdefault((signal,str(row.code),str(row.tier_identity)),identity)
    return records,events


class ReplayChain:
    def __init__(self, cell, records, events, book_bindings, *, cost_bps, initial_capital=1_000_000., excluded_codes=()):
        self.cell=copy.deepcopy(cell); self.records=records; self.events=events
        self.book_bindings=book_bindings; self.cost_bps=cost_bps; self.initial=initial_capital
        self.wallet=new_wallet(initial_capital); self.history=[]; self.known={}; self.promotions={}
        self.daily=[]; self.actions=[]; self.carries=[]; self.marks={}; self.mark_dates={}
        self.previous_facts=None; self.previous_cap=None; self.excluded=set(excluded_codes)
        self.last_wallet_hash=None; self.promotion_events=[]

    def _wallet_hash(self):
        return hashlib.sha256(json.dumps(self.wallet,sort_keys=True).encode()).hexdigest()

    def _close_marks(self, frame):
        date=_date(frame.date.iloc[0])
        valid=frame.loc[pd.to_numeric(frame.close,errors='coerce').gt(0),['code','close']]
        self.marks.update(dict(zip(valid.code.astype(str),valid.close.astype(float))))
        self.mark_dates.update({str(code):date.date().isoformat() for code in valid.code})

    def start(self, frame):
        self._close_marks(frame); date=_date(frame.date.iloc[0])
        self.daily.append(dict(date=date.date().isoformat(),nav=self.initial,holdings=0,stocks=0.,cash=self.initial,
            stock_fraction=0.,effective_holdings=0.,fees=0.,turnover_notional=0.,action_count=0,
            cash_injections=0.,G_cap=float(frame.G_deployable_cap.iloc[0]),true_main_empty=True,
            routing_phase='INITIAL_CASH',activation_fraction=0.,pending_lots=0))
        self.last_wallet_hash=self._wallet_hash()

    def step(self, decision_frame, execution_frame):
        decision=_date(decision_frame.date.iloc[0]); execution=_date(execution_frame.date.iloc[0])
        if not decision < execution: raise ValueError('decision/open clock ordering')
        if decision.year != execution.year:
            actual=self._wallet_hash()
            if actual != self.last_wallet_hash: raise AssertionError('wallet drift before year-boundary repricing')
            self.carries.append(dict(from_date=decision.date().isoformat(),to_date=execution.date().isoformat(),
                wallet_sha256=actual,exact_wallet_state_preserved=True,cash_injections=0.,
                open_lots=len(self.wallet['lots']),holdings=len({l['accepted']['code'] for l in self.wallet['lots']})))
        quotes=execution_frame.loc[pd.to_numeric(execution_frame.open,errors='coerce').gt(0),['code','open']]
        executable=dict(zip(quotes.code.astype(str),quotes.open.astype(float)))
        prices={**self.marks,**executable}
        # Release events are consumed only now, at their inherited execution clock.
        exit_ids=[]
        for lot in self.wallet['lots']:
            identity=self.promotions.get(lot['lot_id'],lot['accepted']['identity'])
            if identity in self.records and self.records[identity]['release_date'] <= execution:
                exit_ids.append(lot['lot_id'])
        closed=close_lots(self.wallet,exit_ids,executable,cost_bps=self.cost_bps)
        self.wallet=closed['wallet']; actual=wallet_value(self.wallet,prices)
        f=decision_frame[FEATURE_FIELDS].copy().reset_index(drop=True); f['code']=f.code.astype(str)
        if f.code.duplicated().any() or not pd.to_datetime(f.date).eq(decision).all(): raise ValueError('book date/code drift')
        caps=f.G_deployable_cap.unique()
        if len(caps)!=1 or not np.isfinite(caps[0]): raise ValueError('inconsistent fixed G source cap')
        cap=float(caps[0])
        # The canonical book already sets missing G=0; RED remains hard zero.
        if f.G_state.eq('RED').any() and cap!=0.: raise ValueError('source RED breach')
        quantities=actual['quantities']; held_rows={}
        for lot in self.wallet['lots']:
            code=lot['accepted']['code']; held_rows.setdefault(code,[]).append(lot)
        missing=set(quantities)-set(f.code)
        for code in sorted(missing):
            placeholder={key:np.nan for key in FEATURE_FIELDS}; placeholder.update(date=decision,code=code,
                close=self.marks[code],open=np.nan,i_revenue_available=False,i_revenue_confirmed=False,
                research_feature_eligible=False,trend_valid=False,observed_tradability_proxy=False,
                main_entry_eligible=False,G_deployable_cap=cap,G_state='MISSING_OBSERVATION')
            f=pd.concat([f,pd.DataFrame([placeholder])],ignore_index=True)
        f['current_weight']=f.code.map(quantities).fillna(0.)*f.code.map(prices).fillna(0.)/actual['nav']
        pools={code:'MAIN' if any(l['current_pool']=='MAIN' for l in lots) else 'ACTIVATION' for code,lots in held_rows.items()}
        f['current_pool']=f.code.map(pools).fillna('CASH_OR_UNHELD')
        f['legal']=f.research_feature_eligible & f.trend_valid & ~f.code.isin(self.excluded)
        # Native lifecycle owns exact lot Exit. Falling observable quality changes
        # Capital Rotation targets; it does not invent another frozen alpha Exit.
        f.loc[f.current_pool.eq('MAIN') & ~f.code.isin(self.excluded),'legal']=True
        # The execution open itself is an observed quote proxy, never daily volume/high/low.
        f['tradable']=f.code.isin(executable)
        accepted={}; boosts={}; native_choices={}
        # Only Main admission witnesses and actual holdings need accepted state.
        # Full-Universe Activation metadata is constructed after target selection.
        source_tiers=f.tier_identity.copy(); f['tier_identity']=pd.Series(np.nan,index=f.index,dtype=object)
        candidate_indices=f.index[f.main_entry_eligible | f.current_weight.gt(0)]
        for index in candidate_indices:
            row=f.loc[index]
            code=row.code; choices=[]
            if row.main_entry_eligible:
                key=(decision,code,str(source_tiers.loc[index])); identity=self.events.get(key)
                if identity is None: raise ValueError('book Main flag lacks exact native date/code/tier row')
                meta=copy.deepcopy(self.records[identity]['metadata'])
                if self.records[identity]['release_date'] <= execution:
                    f.at[index,'main_entry_eligible']=False
                elif _date(meta['accepted_entry_date']) <= execution:
                    if identity in self.known: meta=copy.deepcopy(self.known[identity])
                    else:
                        count=len({hid for k,date,hid in self.history if k==meta['repeat_key'] and decision-pd.Timedelta(days=10)<=date<=decision})
                        meta['repeat_ordinal']=count
                        # Actual admission is the current source-backed open, without changing signal age.
                        meta['accepted_entry_date']=execution.date().isoformat()
                    choices.append(meta); native_choices[code]=meta
                else: f.at[index,'main_entry_eligible']=False
            for lot in held_rows.get(code,[]):
                linked=self.promotions.get(lot['lot_id'])
                choices.append(copy.deepcopy(self.known[linked] if linked else lot['accepted']))
            if choices:
                meta=max(choices,key=lambda m:(_prior(m.get('native_tier',np.nan)),m['identity']))
                accepted[code]=meta; f.at[index,'tier_identity']=meta.get('native_tier',np.nan)
                ordinal=meta.get('repeat_ordinal',0)
                boosts[code]=1.5 if ordinal==1 and row.i_revenue_confirmed else 1.25 if ordinal>1 and row.i_revenue_confirmed else 1.
        f['final_score']=score_observations(f,i2=self.cell['i2'])
        f['repeat_multiplier']=f.code.map(boosts).fillna(1.).astype(float) if self.cell['repeat'] else 1.
        f['final_rank']=f.final_score.rank(method='min',ascending=False)
        target=integrated_targets(f,cap=cap,concentration=self.cell['concentration'],channel=self.cell['channel'],
            main=self.cell.get('main','fullmarket'),activation=self.cell.get('activation','off'),hurdle=self.cell.get('hurdle',0.))
        targets=derive_add_facts(target['targets'],self.previous_facts,cap=cap,previous_cap=self.previous_cap,
            released_capital=sum(e['notional'] for e in closed['events']))
        for index,row in targets.loc[targets.delta.gt(1e-10)].iterrows():
            labels=[label for key,label in ADD_FACTS.items() if bool(row[key])]
            targets.at[index,'causal_facts']='|'.join(labels) if labels else 'TARGET_DELTA_ADD__NO_NEW_OBSERVED_FACT'
        for row in targets.loc[targets.target_weight.gt(0)].itertuples(index=False):
            if row.code not in accepted:
                path,sha=self.book_bindings[decision.year]
                identity='ACTIVATION_BOOK_ROW::'+sha+'::'+decision.date().isoformat()+'::'+row.code
                accepted[row.code]=dict(identity=identity,code=row.code,signal_date=decision.date().isoformat(),
                    accepted_entry_date=execution.date().isoformat(),entry_tier='UNAVAILABLE_FULL_UNIVERSE_NATIVE_TIER',
                    repeat_key=row.code+'::ACTIVATION',origin_pool='ACTIVATION',source_path=path,source_sha256=sha,
                    lifecycle_rule='DAILY_ACTIVATION_QUALITY_AND_MAIN_RETURN',repeat_ordinal=0)
        result=rebalance_wallet(self.wallet,targets,prices,cap=cap,decision_date=decision,
            execution_date=execution,next_session=execution,accepted_identities=accepted,cost_bps=self.cost_bps,
            no_trade_band_bps=self.cell.get('band',0.))
        self.wallet=result['wallet']
        # Promotion has a separate current lifecycle link; immutable accepted metadata stays exact.
        for code in target['promotion_codes']:
            meta=native_choices.get(code)
            if meta is None: raise ValueError('Main promotion lacks source-backed native acceptance')
            self.known.setdefault(meta['identity'],copy.deepcopy(meta))
            for lot in self.wallet['lots']:
                if lot['accepted']['code']==code and lot['accepted']['origin_pool']=='ACTIVATION' and lot['lot_id'] not in self.promotions:
                    self.promotions[lot['lot_id']]=meta['identity']
                    self.promotion_events.append(dict(lot_id=lot['lot_id'],execution_date=execution.date().isoformat(),
                        native_lifecycle_identity=meta['identity'],accepted_identity_preserved=lot['accepted']['identity']))
        funded={lot['accepted']['identity']:lot['accepted'] for lot in self.wallet['lots']}
        for identity,meta in funded.items():
            if identity not in self.known: self.known[identity]=copy.deepcopy(meta)
            elif self.known[identity]!=meta: raise AssertionError('accepted metadata drift')
            if not any(hid==identity for _,_,hid in self.history):
                self.history.append((meta['repeat_key'],execution,identity))
        for promotion in self.promotion_events:
            identity=promotion['native_lifecycle_identity']
            if not any(hid==identity for _,_,hid in self.history):
                self.history.append((self.known[identity]['repeat_key'],execution,identity))
        for action in closed['events']+result['actions']:
            action=copy.deepcopy(action); action.update(decision_date=decision.date().isoformat(),execution_date=execution.date().isoformat())
            self.actions.append(action)
        self._close_marks(execution_frame); close=wallet_value(self.wallet,self.marks)
        stock_weights={code:qty*self.marks[code]/close['nav'] for code,qty in close['quantities'].items()}
        stock=float(sum(stock_weights.values()))
        activation=sum(q['quantity']*self.marks[q['accepted']['code']] for q in self.wallet['lots'] if q['current_pool']=='ACTIVATION')/close['nav']
        fees=closed['fees']+result['fees']; turnover=sum(a['notional'] for a in closed['events']+result['actions'])
        self.daily.append(dict(date=execution.date().isoformat(),nav=close['nav'],holdings=close['holdings'],
            stocks=close['stocks'],cash=self.wallet['cash'],stock_fraction=stock,
            effective_holdings=stock**2/sum(w*w for w in stock_weights.values()) if stock else 0.,
            fees=fees,turnover_notional=turnover,action_count=result['action_count']+len({e['code'] for e in closed['events']}),
            cash_injections=0.,G_cap=cap,open_stock_fraction=result['stock_after']/result['nav_after'],
            true_main_empty=target['true_main_empty'],routing_phase=target['routing_phase'],
            activation_fraction=activation,pending_lots=len(closed['pending_lot_ids']),
            unused_G_open=max(0.,cap-result['stock_after']/result['nav_after']),
            target_K=target['K'],target_effective_holdings=target['effective_holdings'],
            max_holdings_during_execution=result['maximum_actual_holdings_during_execution'],
            held_marks={code:self.mark_dates[code] for code in quantities}))
        self.previous_facts=f[['code','M_ret20','i_revenue_confirmed','final_rank','main_entry_eligible']].copy()
        self.previous_cap=cap; self.last_wallet_hash=self._wallet_hash()

    def output(self):
        return dict(cell=self.cell,cost_bps=self.cost_bps,initial_capital=self.initial,daily=self.daily,actions=self.actions,
            year_boundary_carries=self.carries,accepted_metadata=list(self.known.values()),
            promotion_events=self.promotion_events,final_wallet=copy.deepcopy(self.wallet),
            source_status='PIT_PROXY_RESEARCH_ONLY',score_definition=SCORE_DEFINITION,
            exact_Run1_D72_transfer=False,uses_2026_outcomes=False)


def replay_frames(frames, native, cell, *, cost_bps, source_path, source_sha256,
                  book_bindings, initial_capital=1_000_000., excluded_codes=()):
    records,events=native_records(native,source_path,source_sha256)
    chain=ReplayChain(cell,records,events,book_bindings,cost_bps=cost_bps,
                      initial_capital=initial_capital,excluded_codes=excluded_codes)
    previous=None
    for frame in frames:
        if previous is None: chain.start(frame)
        else: chain.step(previous,frame)
        previous=frame
    if previous is None: raise ValueError('empty replay clock')
    return chain.output()


def verified_sources(repo):
    repo=Path(repo); binding=json.loads((repo/BINDING_PATH).read_text(encoding='utf8'))
    for row in binding['source_bindings']:
        if raw_sha(repo/row['path'])!=row['sha256']: raise ValueError('canonical source hash drift: '+row['path'])
    source_sha=next(r['sha256'] for r in binding['source_bindings'] if r['path']==NATIVE_PATH)
    native=pd.read_csv(repo/NATIVE_PATH,dtype={'code':str},usecols=['signal_date','entry_date','exit_date','code','lane','tier_identity','entry_tier','policy_id'])
    records,events=native_records(native,NATIVE_PATH,source_sha)
    book_bindings={int(r['year']):(r['path'],r['sha256']) for r in binding['book_partitions']}
    g=pd.read_csv(repo/G_PATH,usecols=['decision_date','g_state','current_cap'],parse_dates=['decision_date'])
    if g.decision_date.duplicated().any(): raise ValueError('duplicate source G date')
    g=g.set_index('decision_date')
    def frames():
        last=None
        for year in range(2017,2026):
            book=load_book(repo,year)[FEATURE_FIELDS]
            for date,frame in book.groupby('date',sort=True):
                if last is not None and not last < date: raise ValueError('source calendar order drift')
                last=date; frame=frame.reset_index(drop=True)
                if date not in g.index: raise ValueError('canonical book G date absent from fixed source')
                source=g.loc[date]; cap=0. if pd.isna(source.current_cap) else float(source.current_cap)
                if not frame.G_deployable_cap.eq(cap).all(): raise ValueError('book/source fixed G cap mismatch')
                if not frame.G_state.fillna('MISSING').eq('MISSING' if pd.isna(source.g_state) else source.g_state).all():
                    raise ValueError('book/source G state mismatch')
                yield frame
    return records,events,book_bindings,frames


def replay_many(repo, cells, *, cost_bps, excluded_codes=(), progress=None):
    """Read each canonical annual partition once; share in-memory observations.

    Each cell has its own real continuous wallet. Shared source frames are never
    mutated, duplicated on disk or regenerated as a Candidate dependency.
    """
    records,events,bindings,frames=verified_sources(repo)
    chains=[ReplayChain(c,records,events,bindings,cost_bps=cost_bps,excluded_codes=excluded_codes) for c in cells]
    previous=None; count=0
    for frame in frames():
        for chain in chains:
            if previous is None: chain.start(frame)
            else: chain.step(previous,frame)
        previous=frame; count+=1
        if progress and count%50==0: progress(count,str(frame.date.iloc[0].date()))
    return [c.output() for c in chains]
