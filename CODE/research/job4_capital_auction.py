"""Research target-vector auction; numerical component, not a fill simulator.

Inputs are explicit final scores and actual weights at one decision clock. Scores
are ordinal quality hypotheses, not forecasts of financial returns. The caller
owns signal/data timing, actual lot identity, lifecycle legality and fills.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class AuctionInfeasible(ValueError):
    """Actual untradable holdings prevent the fixed G target constraint."""


DEFAULT_PARAMETERS = {
    'cash_score': 1., 'full_quality_ratio': 2., 'concentration_power': 1.,
    'minimum_target_weight': .01, 'incumbent_hurdle': 0.,
}
ADD_FACTS = {
    'new_signal': 'NEW_SIGNAL_ADD', 'i_confirmation_changed': 'I_CONFIRMATION_ADD',
    'momentum_strength_changed': 'MOMENTUM_STRENGTH_ADD',
    'rank_promoted': 'RANK_PROMOTION_ADD', 'g_recovered': 'G_RECOVERY_ADD',
    'capital_released': 'CAPITAL_RELEASE_ADD',
}


def auction_targets(frame, *, cap, score_definition, cash_score=1.,
                    full_quality_ratio=2., concentration_power=1.,
                    minimum_target_weight=.01, incumbent_hurdle=0.):
    """Solve all target weights once, with no minimum or requested K.

    Stock quality excess is max(effective_score-cash_score,0). Deployment depends
    only on best *unadjusted* legal quality: (best/cash_score-1)/(full_ratio-1),
    clipped to [0,1]. Powered excess shares set weights; sub-minimum targets go
    to Cash, without a second normalization. Retain at most fifteen actual
    stock positions, including locked holdings. Tie-breaking is lexical code.

    Incumbent hysteresis, when explicitly requested, multiplies held score for
    allocation priority only. It cannot manufacture deployable quality or relax
    G. Concentration is a single downstream power; original scores stay intact.
    """
    required={'code','final_score','current_weight','legal','tradable'}
    if not required <= set(frame):
        raise ValueError('auction requires an explicit score, weight and legality state')
    if not isinstance(score_definition,str) or not score_definition.strip():
        raise ValueError('final scores require an exact definition identity')
    params=[cap,cash_score,full_quality_ratio,concentration_power,minimum_target_weight,incumbent_hurdle]
    if not all(np.isfinite(p) for p in params):
        raise ValueError('auction parameters must be finite')
    if not 0<=cap<=1 or cash_score<=0 or full_quality_ratio<=1 or not 1<=concentration_power<=4:
        raise ValueError('invalid G budget or quality/concentration hypothesis')
    if not 0<=minimum_target_weight<=1 or not 0<=incumbent_hurdle<=.5:
        raise ValueError('invalid target floor or incumbent hurdle')
    out=frame.copy(deep=True).reset_index(drop=True)
    if out.code.isna().any() or out.code.astype(str).duplicated().any():
        raise ValueError('one row per explicit stock code required')
    out['code']=out.code.astype(str)
    if out.code.str.strip().eq('').any():
        raise ValueError('blank stock identity')
    if out.code.eq('CASH').any():
        raise ValueError('CASH is the solver-owned residual asset')
    for column in ['legal','tradable',*set(ADD_FACTS).intersection(out.columns)]:
        if not out[column].map(lambda x:isinstance(x,(bool,np.bool_))).all():
            raise ValueError('legal/tradable/causal flags must be actual booleans')
    for column in ['final_score','current_weight']:
        out[column]=pd.to_numeric(out[column],errors='raise').astype(float)
        if not np.isfinite(out[column]).all() or out[column].lt(0).any():
            raise ValueError('invalid actual state or score')
    if out.current_weight.gt(1).any() or out.current_weight.sum()>1+1e-10:
        raise ValueError('actual portfolio must be long-only and unlevered')
    held=out.current_weight.gt(0)
    if held.sum()>15:
        raise ValueError('actual simultaneous holdings exceed fifteen')
    locked=held & ~out.tradable
    locked_weight=float(out.loc[locked,'current_weight'].sum())
    if locked_weight>cap+1e-10:
        raise AuctionInfeasible('G_CAP_BLOCKED_BY_UNTRADABLE_HOLDINGS')
    out['auction_effective_score']=out.final_score * np.where(held,1+incumbent_hurdle,1.)
    movable=out.legal & out.tradable
    best=float(out.loc[movable,'final_score'].max()) if movable.any() else cash_score
    quality_share=float(np.clip((best/cash_score-1)/(full_quality_ratio-1),0,1))
    available=max(0.,cap-locked_weight)
    budget=available*quality_share
    out['target_weight']=0.
    out.loc[locked,'target_weight']=out.loc[locked,'current_weight']
    slots=15-int(locked.sum())
    eligible=out.loc[movable & out.auction_effective_score.gt(cash_score)].copy()
    eligible=eligible.sort_values(['auction_effective_score','code'],ascending=[False,True],kind='mergesort').head(slots)
    if len(eligible) and budget>0:
        excess=eligible.auction_effective_score-cash_score
        # Scaling before the power avoids overflow and leaves normalized weights exact.
        priority=(excess/excess.max()).pow(concentration_power)
        target=budget*priority/priority.sum()
        target=target.where(target.ge(minimum_target_weight),0.)
        out.loc[eligible.index,'target_weight']=target
    out['delta']=out.target_weight-out.current_weight
    reasons=[];facts=[]
    g_reduction=cap<out.current_weight.sum()-1e-10
    for i,row in out.iterrows():
        extra=[]
        if locked.iloc[i]:
            reason='PENDING_EXIT_UNTRADABLE' if not row.legal else 'HOLD_UNTRADABLE'
        elif row.current_weight>0 and not row.legal:
            reason='EXIT'
        elif row.delta < -1e-10:
            reason='G_REDUCTION' if g_reduction else ('REPLACEMENT' if row.target_weight==0 else 'RANK_DEMOTION_REDUCE')
        elif row.delta > 1e-10:
            reason='NEW_ENTRY' if row.current_weight==0 else 'ADD'
            extra=[label for key,label in ADD_FACTS.items() if key in out and bool(row[key])]
            if not extra:extra=['TARGET_DELTA_ADD__CAUSE_NOT_SUPPLIED']
        else:reason='MAINTAIN' if row.target_weight>0 else 'CASH_WINS'
        reasons.append(reason);facts.append('|'.join(extra))
    out['reason']=reasons;out['causal_facts']=facts
    stock=float(out.target_weight.sum())
    count=int(out.target_weight.gt(0).sum())
    if stock>cap+1e-10 or count>15 or out.target_weight.lt(0).any():
        raise AssertionError('auction invariant violation')
    weights=out.loc[out.target_weight.gt(0),'target_weight']
    effective=float(stock**2/(weights.pow(2).sum())) if stock>0 else 0.
    return {'targets':out,'cash_weight':max(0.,1-stock),'stock_weight':stock,'K':count,
            'effective_holdings':effective,'G_cap':float(cap),'locked_weight':locked_weight,
            'quality_deployment_fraction':quality_share,'score_definition':score_definition,
            'capital_reconciliation':{'stocks_plus_cash':stock+max(0.,1-stock),
                                      'target_stock_budget_respected':True},
            'fills_performed':False}
