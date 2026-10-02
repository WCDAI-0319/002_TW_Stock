"""Job4 information/momentum ownership aliases over the verified legacy bridge.

This adapter changes component ownership names. It preserves the exact existing
engine score, row identities and ordering. Behavioral challengers must use a
separate registered score definition and affected-chain replay.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def restore_information_momentum(bridge: pd.DataFrame) -> pd.DataFrame:
    required = {
        'independent_information_i', 'm_fundamental_first_revenue',
        'm_fundamental_repeat_revenue', 'm_fundamental', 'm_momentum',
        'strategy_prior', 'repeat_confirmation_interaction', 'legacy_score', 'm_score',
    }
    if missing := required.difference(bridge.columns):
        raise ValueError('OWNERSHIP_LINEAGE_MISSING ' + ','.join(sorted(missing)))
    for name in ['signal_date', 'entry_date', 'exit_date']:
        if name in bridge:
            dates = pd.to_datetime(bridge[name], errors='raise')
            if dates.isna().any() or (len(dates) and (
                dates.min() < pd.Timestamp('2017-01-01') or dates.max() > pd.Timestamp('2025-12-31')
            )):
                raise ValueError('OUTSIDE_DEVELOPMENT_2017_2025; 2026 remains sealed')
    values = {name: pd.to_numeric(bridge[name], errors='raise').to_numpy(dtype=float)
              for name in required}
    if any(not np.isfinite(value).all() or (value <= 0).any() for value in values.values()):
        raise ValueError('NONFINITE_OR_NONPOSITIVE_OWNERSHIP_LINEAGE')
    if not np.array_equal(values['independent_information_i'], np.ones(len(bridge))):
        raise ValueError('UNVERIFIED_INDEPENDENT_NEWS_FEED')
    fundamentals = values['m_fundamental_first_revenue'] * values['m_fundamental_repeat_revenue']
    if not np.allclose(fundamentals, values['m_fundamental'], rtol=1e-12, atol=1e-12):
        raise ValueError('FUNDAMENTAL_LINEAGE_DRIFT')
    decomposed = fundamentals * values['m_momentum'] * values['strategy_prior'] * values['repeat_confirmation_interaction']
    if not np.allclose(decomposed, values['legacy_score'], rtol=1e-12, atol=1e-12):
        raise ValueError('OWNERSHIP_SCORE_PARITY_DRIFT; affected replay required')
    if not np.array_equal(values['m_score'], values['legacy_score']):
        raise ValueError('ENGINE_SCORE_PARITY_DRIFT; affected replay required')
    out = bridge.copy()
    out['I_revenue_layer1'] = values['m_fundamental_first_revenue']
    out['I_revenue_layer2'] = values['m_fundamental_repeat_revenue']
    out['I_fundamental'] = values['m_fundamental']
    out['I_event_news'] = values['independent_information_i']
    out['I_total'] = out.I_fundamental * out.I_event_news
    out['M_total'] = values['m_momentum']
    out['score_owner'] = 'I_INFORMATION_FUNDAMENTALS__M_PURE_MOMENTUM'
    out.attrs['ownership_only'] = True
    out.attrs['legacy_engine_score_preserved'] = True
    out.attrs['unverified_information_subcomponents'] = 'neutral; independent news/events, financial quality, orders/Capex require verified feeds'
    return out
