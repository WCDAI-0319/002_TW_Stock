"""Matched research concentration hypotheses over the fixed Capital Auction.

Only a downstream excess-weight power changes. The caller still owns final
score timing/definition and actual holdings; this component never fills orders
or selects a winner from historical returns.
"""
from __future__ import annotations

import numpy as np

from CODE.research.job4_capital_auction import auction_targets, DEFAULT_PARAMETERS


POLICY_FAMILY = {
    'broad': {'kind': 'FIXED_POWER', 'power': 1.},
    'medium': {'kind': 'FIXED_POWER', 'power': 2.},
    'concentrated': {'kind': 'FIXED_POWER', 'power': 4.},
    'adaptive_gap': {'kind': 'EXCESS_GAP_POWER', 'minimum': 1., 'maximum': 4.},
    'adaptive_hhi': {'kind': 'EXCESS_HHI_POWER', 'minimum': 1., 'maximum': 4.},
}


def concentration_targets(frame, *, policy, cap, score_definition, **parameters):
    """Return the auction vector plus quality and concentration diagnostics.

    Adaptive power uses positive original quality excess over Cash among legal
    tradable names, limited to available fifteen slots after locked holdings.
    Gap is (top1-top2)/top1; HHI is sum(excess shares squared). Each maps to
    1+3*statistic. Zero excess maps to power one. Raw candidate count cannot
    increase deployment, change the score or create a minimum holding count.
    """
    if policy not in POLICY_FAMILY:
        raise ValueError('unknown concentration policy')
    if 'concentration_power' in parameters:
        raise ValueError('concentration policy owns the single downstream power')
    # Existing auction validation owns legality, actual state and numerical
    # constraints. The broad projection is also the fixed-policy comparator.
    broad=auction_targets(frame, cap=cap, score_definition=score_definition,
                          concentration_power=1., **parameters)
    state=broad['targets']
    cash=parameters.get('cash_score', DEFAULT_PARAMETERS['cash_score'])
    full=parameters.get('full_quality_ratio', DEFAULT_PARAMETERS['full_quality_ratio'])
    slots=15-int((state.current_weight.gt(0) & ~state.tradable).sum())
    lawful=state.loc[state.legal & state.tradable & state.final_score.gt(cash)]
    lawful=lawful.sort_values(['final_score','code'], ascending=[False,True], kind='mergesort').head(slots)
    excess=(lawful.final_score-cash).to_numpy(dtype=float)
    # Scale first to avoid overflow while keeping score-share statistics exact.
    scaled=excess/excess.max() if len(excess) else np.array([], dtype=float)
    shares=scaled/scaled.sum() if len(scaled) else scaled
    gap=float(1-scaled[1]) if len(scaled)>1 else float(bool(len(scaled)))
    hhi=float(np.square(shares).sum()) if len(shares) else 0.
    definition=POLICY_FAMILY[policy]
    power=definition['power'] if definition['kind']=='FIXED_POWER' else 1.+3.*(gap if policy=='adaptive_gap' else hhi)
    result=broad if power==1. else auction_targets(frame, cap=cap,
        score_definition=score_definition, concentration_power=power, **parameters)
    actual_load=float(state.current_weight.sum())
    held_quality=float(np.dot(state.current_weight, state.final_score)/actual_load) if actual_load>0 else None
    result.update(concentration_policy=policy, concentration_power=float(power),
        concentration_diagnostics={
            'top1_top2_excess_gap': gap,
            'top1_topN_excess_ratio': float(shares[0]) if len(shares) else 0.,
            'scaled_excess_dispersion': float(scaled.std()/scaled.mean()) if len(scaled) else 0.,
            'strong_breadth': int(lawful.final_score.ge(cash*full).sum()),
            'marginal_score_to_cash': float(lawful.final_score.iloc[-1]/cash) if len(lawful) else None,
            'quality_effective_names': 1./hhi if hhi>0 else 0.,
            'actual_stock_load': actual_load,
            'held_score_weighted_mean': held_quality,
            'G_cap': float(cap),
            'locked_stock_weight': result['locked_weight'],
            'target_K': result['K'],
            'target_effective_holdings': result['effective_holdings'],
            'target_stock_weight': result['stock_weight'],
            'cash_weight': result['cash_weight'],
        })
    return result
