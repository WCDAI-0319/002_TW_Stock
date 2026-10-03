"""Decision-state Main/Activation routing over the shared research auction.

Pool changes are proposals for the execution/lot owner. Accepted identity,
quantity, age and cost basis are never reconstructed or modified here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from CODE.research.job4_concentration import concentration_targets


MAIN_POLICIES = {'refill': 0., 'fullmarket': 0., 'hybrid': .2}
ACTIVATION_POLICIES = {
    'off': None,
    'm65': {'ret20_floor': .65, 'revenue_confirmation_required': False},
    'm70_i': {'ret20_floor': .70, 'revenue_confirmation_required': True},
}
HYSTERESIS_FAMILY = (0., .1, .2, .35)


def route_targets(frame, *, cap, score_definition, main_policy='fullmarket',
                  activation_policy='off', concentration_policy='broad',
                  incumbent_hurdle=None, **auction_parameters):
    """Route a full current Universe without using residual Cash as a trigger.

    Main is present if any actual MAIN weight exists, even pending/illegal,
    or any explicit Main entry flag exists. Refill restricts movable capital
    to actual Main holdings; rerank admits all explicit Main competition;
    hybrid uses a held-score priority hurdle (default .2). Quality deployment
    still uses original scores. Hysteresis is one shared auction parameter.

    Only true Main-empty admits wider Universe floors: observable/trend-valid,
    legal/tradable, ret20 percentile >= .65, or >= .70 with I confirmation.
    All compete with Cash. On Main return, eligible Activation names propose
    promotion; others surrender, preserving untradable pending holdings.
    """
    if main_policy not in MAIN_POLICIES or activation_policy not in ACTIVATION_POLICIES:
        raise ValueError('unknown Main/Activation policy')
    required={'current_pool','main_entry_eligible','ret20_percentile',
              'research_feature_eligible','trend_valid','i_revenue_confirmed',
              'code','current_weight','legal','tradable','final_score'}
    if not required<=set(frame):
        raise ValueError('routing requires explicit actual pools and decision-time admission state')
    state=frame.copy(deep=True).reset_index(drop=True)
    for column in ['main_entry_eligible','research_feature_eligible','trend_valid',
                   'i_revenue_confirmed','legal','tradable']:
        if not state[column].map(lambda x:isinstance(x,(bool,np.bool_))).all():
            raise ValueError('routing flags must be actual booleans')
    if not state.current_pool.isin({'MAIN','ACTIVATION','CASH_OR_UNHELD'}).all():
        raise ValueError('unknown actual holding pool')
    state['current_weight']=pd.to_numeric(state.current_weight, errors='raise')
    held=state.current_weight.gt(0)
    if (held & state.current_pool.eq('CASH_OR_UNHELD')).any():
        raise ValueError('actual stock weight requires Main or Activation identity')
    rank=pd.to_numeric(state.ret20_percentile, errors='raise')
    if (rank.notna() & ~rank.between(0.,1.)).any():
        raise ValueError('invalid observable ret20 percentile')
    main_held=held & state.current_pool.eq('MAIN')
    activation_held=held & state.current_pool.eq('ACTIVATION')
    empty=not main_held.any() and not state.main_entry_eligible.any()
    input_legal=state.legal.copy()
    surrender=pd.Series(False,index=state.index)
    if empty:
        quality=ACTIVATION_POLICIES[activation_policy]
        eligible=pd.Series(False,index=state.index)
        if quality is not None:
            eligible=(state.research_feature_eligible & state.trend_valid
                      & rank.ge(quality['ret20_floor']))
            if quality['revenue_confirmation_required']:
                eligible &= state.i_revenue_confirmed
        state['legal']=input_legal & eligible
        phase='TRUE_MAIN_EMPTY_ACTIVATION' if quality is not None else 'TRUE_MAIN_EMPTY_CASH'
    else:
        main_eligible=main_held | state.main_entry_eligible
        eligible=main_held if main_policy=='refill' else main_eligible
        state['legal']=input_legal & eligible
        surrender=activation_held & ~state.main_entry_eligible
        phase='MAIN_'+main_policy.upper()
    hurdle=MAIN_POLICIES[main_policy] if incumbent_hurdle is None else incumbent_hurdle
    result=concentration_targets(state, policy=concentration_policy, cap=cap,
        score_definition=score_definition, incumbent_hurdle=hurdle, **auction_parameters)
    targets=result['targets']
    positive=targets.target_weight.gt(0)
    locked=held & ~targets.tradable
    targets['target_pool']=np.where(positive,'ACTIVATION' if empty else 'MAIN','CASH_OR_UNHELD')
    targets.loc[locked & positive,'target_pool']=targets.loc[locked & positive,'current_pool']
    promotion=activation_held & state.main_entry_eligible & state.legal & positive & ~locked & (not empty)
    targets['routing_cause']='NONE'
    targets.loc[promotion,'routing_cause']='ACTIVATION_PROMOTION_TO_MAIN'
    targets.loc[surrender,'routing_cause']='ACTIVATION_SURRENDER_TO_MAIN'
    targets.loc[surrender & locked,'routing_cause']='ACTIVATION_SURRENDER_PENDING_UNTRADABLE'
    targets.loc[empty & activation_held & ~state.legal,'routing_cause']='ACTIVATION_DAILY_QUALITY_EXIT'
    targets.loc[empty & activation_held & ~state.legal & locked,'routing_cause']='ACTIVATION_QUALITY_EXIT_PENDING_UNTRADABLE'
    result.update(true_main_empty=bool(empty), routing_phase=phase,
        main_policy=main_policy, activation_policy=activation_policy,
        incumbent_hurdle=float(hurdle),
        promotion_codes=targets.loc[promotion,'code'].tolist(),
        surrender_codes=targets.loc[surrender,'code'].tolist(),
        routing_attribution={
            'unused_G_before':max(0.,float(cap)-float(state.current_weight.sum())),
            'unused_G_target':max(0.,float(cap)-result['stock_weight']),
            'held_main_refill_weight':float(targets.loc[main_held,'delta'].clip(lower=0).sum()),
            'challenger_entry_weight':float(targets.loc[~held & (not empty),'target_weight'].sum()),
            'activation_target_weight':float(targets.loc[targets.target_pool.eq('ACTIVATION'),'target_weight'].sum()),
        })
    return result
