"""Continuous fractional research accounting with explicit accepted lots.

This is a quantity/cost/clock component, not exchange lot or fill certification.
The caller owns lifecycle predicates and source-bound accepted identities.
"""
from __future__ import annotations

import copy
import math
import re

import numpy as np
import pandas as pd


EPS=1e-9
IDENTITY_FIELDS={'identity','code','signal_date','accepted_entry_date','entry_tier',
                 'repeat_key','origin_pool','source_path','source_sha256','lifecycle_rule'}


def _date(value):
    date=pd.Timestamp(value)
    if pd.isna(date) or date>pd.Timestamp('2025-12-31'):
        raise ValueError('invalid or sealed development clock')
    return date


def _cost(cost_bps):
    if not math.isfinite(cost_bps) or not 0<=cost_bps<5000:
        raise ValueError('invalid transaction cost for bounded accounting')
    return cost_bps/10000


def _identity(meta, code, decision, execution):
    if (not isinstance(meta,dict) or not IDENTITY_FIELDS<=set(meta)
            or any(not isinstance(meta[k],str) or not meta[k].strip() for k in IDENTITY_FIELDS)
            or meta['code']!=code or meta['origin_pool'] not in {'MAIN','ACTIVATION'}
            or not re.fullmatch('[0-9a-f]{64}',meta['source_sha256'])):
        raise ValueError('funded quantity requires exact explicit accepted metadata')
    signal=_date(meta['signal_date']);entry=_date(meta['accepted_entry_date'])
    if not signal<=decision or not signal<entry<=execution:
        raise ValueError('accepted identity violates decision/funded-entry clock')


def new_wallet(initial_capital):
    if not math.isfinite(initial_capital) or initial_capital<=0:
        raise ValueError('initial capital must be positive and finite')
    return {'cash':float(initial_capital),'lots':[],'fill_sequence':0}


def _inventory(wallet):
    if (not math.isfinite(wallet['cash']) or wallet['cash']<-EPS
            or type(wallet['fill_sequence']) is not int or wallet['fill_sequence']<0):
        raise ValueError('invalid actual Cash or fill sequence')
    quantities={};lot_ids=set();accepted={}
    for lot in wallet['lots']:
        code=lot['accepted']['code']
        entry=_date(lot['accepted']['accepted_entry_date'])
        _identity(lot['accepted'],code,entry,entry)
        identity=lot['accepted']['identity']
        if identity in accepted and accepted[identity]!=lot['accepted']:
            raise ValueError('one accepted identity cannot have conflicting metadata')
        accepted[identity]=lot['accepted']
        if (lot['lot_id'] in lot_ids or not math.isfinite(lot['quantity']) or lot['quantity']<=0
                or not math.isfinite(lot['cost_basis']) or lot['cost_basis']<=0
                or lot['current_pool'] not in {'MAIN','ACTIVATION'}
                or lot.get('lifecycle_state')!='OPEN' or _date(lot['fill_date'])<entry):
            raise ValueError('invalid or duplicated funded lot')
        lot_ids.add(lot['lot_id']);quantities[code]=quantities.get(code,0.)+lot['quantity']
    if len(quantities)>15:raise ValueError('actual simultaneous holdings exceed fifteen')
    return quantities


def wallet_value(wallet, prices):
    quantities=_inventory(wallet);stocks=0.
    for code,quantity in quantities.items():
        price=prices.get(code,np.nan)
        if not math.isfinite(price) or price<=0:
            raise ValueError('held quantity requires an explicit positive dated mark')
        stocks+=quantity*price
    return {'nav':float(wallet['cash']+stocks),'stocks':float(stocks),
            'quantities':quantities,'holdings':len(quantities)}


def close_lots(wallet, lot_ids, executable_prices, *, cost_bps=0.):
    """Close exact funded lot IDs; absent current quotes retain pending lots.

    Closing a code or guessing an accepted identity is prohibited. This
    function consumes an explicit Exit request; it does not infer D72 rules.
    """
    rate=_cost(cost_bps);_inventory(wallet)
    known={lot['lot_id'] for lot in wallet['lots']}
    if len(lot_ids)!=len(set(lot_ids)) or set(lot_ids)-known:
        raise ValueError('Exit requires distinct exact existing funded lot IDs')
    out=copy.deepcopy(wallet);events=[];pending=[];retained=[]
    for lot in out['lots']:
        if lot['lot_id'] not in lot_ids:retained.append(lot);continue
        code=lot['accepted']['code'];price=executable_prices.get(code,np.nan)
        if not math.isfinite(price) or price<=0:
            pending.append(lot['lot_id']);retained.append(lot);continue
        notional=lot['quantity']*price;fee=notional*rate
        out['cash']+=notional-fee
        events.append({'lot_id':lot['lot_id'],'accepted_identity':lot['accepted']['identity'],
            'code':code,'reason':'EXIT','quantity':lot['quantity'],'price':price,
            'notional':notional,'fees':fee,'realized_pnl':lot['quantity']*(price-lot['cost_basis'])-fee})
    out['lots']=retained
    return {'wallet':out,'events':events,'pending_lot_ids':pending,
            'fees':sum(e['fees'] for e in events)}


def derive_add_facts(current, previous, *, cap, previous_cap, released_capital=0.):
    """Observed state changes only; missing prior facts never imply a change."""
    required={'code','M_ret20','i_revenue_confirmed','final_rank','main_entry_eligible'}
    if not required<=set(current) or (previous is not None and not required<=set(previous)):
        raise ValueError('Add causes require explicit current/prior observations')
    if not math.isfinite(released_capital) or released_capital<0 or not 0<=cap<=1:
        raise ValueError('invalid observed capital state')
    out=current.copy(deep=True).reset_index(drop=True)
    if out.code.duplicated().any() or (previous is not None and previous.code.duplicated().any()):
        raise ValueError('one observation per code required')
    for frame in [out]+([] if previous is None else [previous]):
        for key in ['i_revenue_confirmed','main_entry_eligible']:
            if not frame[key].map(lambda x:isinstance(x,(bool,np.bool_))).all():
                raise ValueError('cause observations must be boolean')
    prior=previous.set_index('code') if previous is not None else pd.DataFrame(columns=list(required)).set_index('code')
    exists=out.code.isin(prior.index)
    old_i=out.code.map(prior.i_revenue_confirmed).fillna(False).astype(bool)
    out['new_signal']=out.main_entry_eligible
    out['i_confirmation_changed']=exists & out.i_revenue_confirmed & ~old_i
    out['momentum_strength_changed']=exists & pd.to_numeric(out.M_ret20).gt(out.code.map(prior.M_ret20))
    out['rank_promoted']=exists & pd.to_numeric(out.final_rank).lt(out.code.map(prior.final_rank))
    if previous_cap is not None and (not math.isfinite(previous_cap) or not 0<=previous_cap<=1):
        raise ValueError('invalid observed previous G cap')
    out['g_recovered']=previous_cap is not None and cap>previous_cap
    out['capital_released']=released_capital>0
    return out


def rebalance_wallet(wallet, targets, prices, *, cap, decision_date, execution_date,
                     next_session, accepted_identities, cost_bps=0., no_trade_band_bps=0.):
    """Execute revalidated full targets with sales before uncapped purchases.

    Fee accounting solves post-cost NAV by bisection. Locked notionals remain
    exact; movable targets scale by post-cost available G budget. Thus G is
    respected after costs without changing its source risk rule. The routine
    band never hides mandatory Exit/G reduction; unsafe filtered vectors fail.
    Every buy creates a new execution lot with immutable accepted metadata and
    its own fill cost basis. Reductions prorate quantity, preserving identity.
    """
    decision,execution,next_day=map(_date,[decision_date,execution_date,next_session])
    if not decision<execution or execution!=next_day:
        raise ValueError('target must be revalidated for the exact next session')
    rate=_cost(cost_bps)
    if not math.isfinite(cap) or not 0<=cap<=1 or not math.isfinite(no_trade_band_bps) or not 0<=no_trade_band_bps<10000:
        raise ValueError('invalid G or routine execution band')
    required={'code','target_weight','tradable','target_pool','reason','causal_facts','routing_cause'}
    if not required<=set(targets):raise ValueError('complete revalidated target/reason vector required')
    frame=targets.copy(deep=True).reset_index(drop=True)
    if frame.code.isna().any() or frame.code.astype(str).duplicated().any():
        raise ValueError('unique stock target identities required')
    frame['code']=frame.code.astype(str)
    if frame.code.str.strip().eq('').any() or frame.code.eq('CASH').any():raise ValueError('invalid stock code')
    if not frame.tradable.map(lambda x:isinstance(x,(bool,np.bool_))).all():raise ValueError('tradable must be boolean')
    weights=pd.to_numeric(frame.target_weight,errors='raise').astype(float)
    if not np.isfinite(weights).all() or weights.lt(0).any() or weights.sum()>cap+EPS or weights.gt(0).sum()>15:
        raise ValueError('target vector exceeds fixed G or long-only constraints')
    state=wallet_value(wallet,prices);nav=state['nav'];quantities=state['quantities']
    if set(quantities)-set(frame.code):raise ValueError('target vector omits actual held identity')
    current=np.array([quantities.get(code,0.)*prices.get(code,0.) for code in frame.code],dtype=float)
    if not np.isfinite(current).all():raise ValueError('invalid current quote/mark')
    locked=~frame.tradable.to_numpy(dtype=bool)
    if np.any(np.abs(weights.to_numpy()[locked]*nav-current[locked])>max(EPS,nav*1e-10)):
        raise ValueError('untradable target changed; daily revalidation required')
    desired=weights.to_numpy()*nav
    band=no_trade_band_bps/10000*nav
    routine=~frame.reason.isin({'EXIT','G_REDUCTION'}).to_numpy()
    skipped=routine & ~locked & (np.abs(desired-current)<band)
    desired[skipped]=current[skipped]
    if desired.sum()>cap*nav+max(EPS,nav*1e-10):
        raise ValueError('routine band hides required G reduction')
    fixed=locked | skipped
    locked_gross=float(current[fixed].sum());available=cap*nav-locked_gross
    if available<-max(EPS,nav*1e-10):raise ValueError('G infeasible with untradable actual holdings')
    def notionals(post_nav):
        scale=max(0.,(cap*post_nav-locked_gross)/available) if available>EPS else 1.
        return np.where(fixed,current,desired*scale)
    lower,upper=nav*(1-2*rate),nav
    for _ in range(70):
        trial=(lower+upper)/2;value=nav-rate*float(np.abs(notionals(trial)[~locked]-current[~locked]).sum())
        if trial>value:upper=trial
        else:lower=trial
    post_nav=(lower+upper)/2;final=notionals(post_nav)
    if final.sum()>cap*post_nav+max(EPS,nav*1e-10):raise ValueError('post-cost G infeasible with locked holdings')
    delta=final-current
    tolerance=max(EPS,nav*1e-10)
    for i,row in frame.iterrows():
        if abs(delta[i])<=tolerance:continue
        price=prices.get(row.code,np.nan)
        if locked[i] or not math.isfinite(price) or price<=0:raise ValueError('changed target lacks executable current quote')
        if delta[i]>0:
            meta=accepted_identities.get(row.code)
            _identity(meta,row.code,decision,execution)
            if any(lot['accepted']['identity']==meta['identity'] and lot['accepted']!=meta for lot in wallet['lots']):
                raise ValueError('existing accepted identity metadata cannot drift')
            if row.target_pool not in {'MAIN','ACTIVATION'}:raise ValueError('buy requires explicit target pool')
    out=copy.deepcopy(wallet);actions=[];maximum=len(quantities)
    def priority(i):
        reason=frame.reason.iloc[i]
        return {'EXIT':0,'G_REDUCTION':1,'RISK_EXIT':2,'REPLACEMENT':3,'NEW_ENTRY':4,'ADD':4}.get(reason,5)
    order=sorted([i for i,d in enumerate(delta) if d<-tolerance],key=lambda i:(priority(i),frame.code.iloc[i]))
    order+=sorted([i for i,d in enumerate(delta) if d>tolerance],key=lambda i:(priority(i),frame.code.iloc[i]))
    for i in order:
        row=frame.iloc[i];code=row.code;price=float(prices[code]);notional=float(abs(delta[i]));fee=notional*rate;ids=[]
        if delta[i]<0:
            ratio=final[i]/current[i]
            for lot in out['lots']:
                if lot['accepted']['code']==code:lot['quantity']*=ratio;ids.append(lot['lot_id'])
            out['lots']=[lot for lot in out['lots'] if lot['quantity']>1e-12]
            out['cash']+=notional-fee;direction='SELL'
        else:
            if notional+fee>out['cash']+tolerance:raise ValueError('purchase cannot borrow Cash')
            out['fill_sequence']+=1;meta=copy.deepcopy(accepted_identities[code])
            lot_id=meta['identity']+'::'+execution.date().isoformat()+'::'+str(out['fill_sequence'])
            out['lots'].append({'lot_id':lot_id,'accepted':meta,'fill_date':execution.date().isoformat(),
                'quantity':notional/price,'cost_basis':price,'current_pool':row.target_pool,'lifecycle_state':'OPEN'})
            out['cash']-=notional+fee;direction='BUY';ids=[lot_id]
        if abs(out['cash'])<=tolerance:out['cash']=0.
        count=len(_inventory(out));maximum=max(maximum,count)
        actions.append({'code':code,'direction':direction,'reason':row.reason,
            'causal_facts':row.causal_facts,'routing_cause':row.routing_cause,'priority':priority(i),
            'price':price,'notional':notional,'fees':fee,'delta_quantity':float(delta[i]/price),'lot_ids':ids})
    pools=frame.set_index('code').target_pool.to_dict()
    for lot in out['lots']:
        if pools[lot['accepted']['code']] in {'MAIN','ACTIVATION'}:
            lot['current_pool']=pools[lot['accepted']['code']]
    actual=wallet_value(out,prices);fees=sum(a['fees'] for a in actions)
    if (abs(actual['nav']-(nav-fees))>tolerance*5 or out['cash']<-tolerance
            or actual['stocks']>cap*actual['nav']+tolerance*5):
        raise AssertionError('actual Cash/NAV/G accounting invariant failed')
    return {'wallet':out,'actions':actions,'fees':fees,'nav_before':nav,'nav_after':actual['nav'],
        'stock_after':actual['stocks'],'actual_holdings':actual['holdings'],
        'maximum_actual_holdings_during_execution':maximum,'action_count':len(actions),
        'routine_band_skips':int(skipped.sum()),'tracking_error_notional':float(np.abs(actual['nav']*weights.to_numpy()-final).sum()),
        'execution_abstraction':'CONTINUOUS_FRACTIONAL_EQUIVALENT','exact_Run1_D72_transfer':False}


def close_then_reprice(wallet, lot_ids, prices, executable_prices, target_builder, *, cost_bps=0., **execution_parameters):
    """Consume exact lot exits before building a fresh code-level target vector."""
    before=wallet_value(wallet,prices)
    closed=close_lots(wallet,lot_ids,executable_prices,cost_bps=cost_bps)
    vector=target_builder(copy.deepcopy(closed['wallet']))
    result=rebalance_wallet(closed['wallet'],vector,prices,cost_bps=cost_bps,**execution_parameters)
    result.update(nav_before=before['nav'],fees=result['fees']+closed['fees'],
        lot_exit_events=closed['events'],pending_lot_ids=closed['pending_lot_ids'],
        action_count=result['action_count']+len({e['code'] for e in closed['events']}),
        maximum_actual_holdings_during_execution=max(before['holdings'],result['maximum_actual_holdings_during_execution']))
    return result
