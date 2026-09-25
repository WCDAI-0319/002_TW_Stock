"""Bounded T86 ranking research; never modifies the frozen execution engine."""
from __future__ import annotations

import numpy as np
import pandas as pd


def flow_features(panel, calendar, windows=(5, 20)):
    """Own-flow normalized strength; full source-session windows, NA preserved."""
    calendar = pd.DatetimeIndex(calendar)
    if calendar.empty or not calendar.is_unique or not calendar.is_monotonic_increasing:
        raise ValueError('source calendar must be unique and increasing')
    if calendar.year.max() > 2025:
        raise ValueError('sealed source date')
    panel = panel.copy()
    panel['report_date'] = pd.to_datetime(panel.report_date)
    if not panel.report_date.isin(calendar).all():
        raise ValueError('source observations outside calendar')
    if panel.duplicated(['security_code', 'report_date']).any():
        raise ValueError('duplicate source observation')
    blocks = []
    for code, block in panel.groupby('security_code', sort=False):
        values = block.set_index('report_date').reindex(calendar)
        result = pd.DataFrame({'report_date': calendar, 'code': code})
        for field in ('trust', 'dealer', 'foreign'):
            flow = pd.to_numeric(values[field + '_net'], errors='raise')
            for window in windows:
                rolling = flow.rolling(window, min_periods=window)
                signed = rolling.sum()
                scale = flow.abs().rolling(window, min_periods=window).sum()
                strength = signed / scale.replace(0, np.nan)
                strength = strength.mask(scale.eq(0), 0)
                result[f'{field}_sum_{window}'] = signed.to_numpy()
                result[f'{field}_strength_{window}'] = strength.to_numpy()
                result[f'{field}_persistence_{window}'] = np.sign(flow).rolling(window, min_periods=window).mean().to_numpy()
        blocks.append(result)
    return pd.concat(blocks, ignore_index=True)


def join_available_features(rows, features, availability):
    """Attach latest source-session snapshot available at signal close, no ffill."""
    left = rows.copy()
    left['signal_date'] = pd.to_datetime(left.signal_date)
    if left.signal_date.dt.year.gt(2025).any():
        raise ValueError('sealed signal date')
    mapping = pd.DataFrame({'report_date': pd.to_datetime(list(availability)),
                            'available_at': pd.to_datetime(list(availability.values()), utc=True)})
    dates = pd.DataFrame({'signal_date': sorted(left.signal_date.unique())})
    dates['cutoff'] = dates.signal_date.dt.tz_localize('Asia/Taipei') + pd.Timedelta(hours=13, minutes=30)
    dates['cutoff'] = dates.cutoff.dt.tz_convert('UTC')
    matched = pd.merge_asof(dates.sort_values('cutoff'), mapping.sort_values('available_at'),
                            left_on='cutoff', right_on='available_at', direction='backward')
    if (matched.report_date >= matched.signal_date).any():
        raise ValueError('same-day source not permitted')
    right = features.copy()
    right['report_date'] = pd.to_datetime(right.report_date)
    left = left.merge(matched, on='signal_date', how='left', validate='many_to_one', sort=False)
    return left.merge(right, on=['code', 'report_date'], how='left', validate='many_to_one', sort=False)


def priority_rows(rows, *, t86_weight, candidate_id, flow_column='trust_strength_20'):
    """Only score/priority weights change; missing flow never removes identities."""
    if t86_weight not in (0.25, 0.5, 0.75, 1):
        raise ValueError('outside predeclared neighbourhood')
    if flow_column not in ('trust_strength_20', 'dealer_persistence_20'):
        raise ValueError('outside bounded feature declarations')
    output = rows.copy()
    if pd.to_datetime(output.signal_date).dt.year.gt(2025).any():
        raise ValueError('sealed signal date')
    unique = output[['signal_date', 'code', flow_column]].drop_duplicates()
    if unique.duplicated(['signal_date', 'code']).any():
        raise ValueError('conflicting code snapshot')
    unique['t86_percentile'] = unique.groupby('signal_date')[flow_column].rank(pct=True)
    output = output.merge(unique[['signal_date', 'code', 't86_percentile']],
                          on=['signal_date', 'code'], how='left', validate='many_to_one', sort=False)
    if t86_weight == 1:
        priority = output.t86_percentile.fillna(0.5)
    else:
        priority = ((1 - t86_weight) * output.ret20_percentile + t86_weight * output.t86_percentile).fillna(output.ret20_percentile)
    if not priority.between(0, 1).all():
        raise ValueError('invalid percentile')
    output['priority_percentile'] = priority
    output['conviction_multiplier'] = 0.5 + priority
    output['m_score'] = output.conviction_multiplier
    output['allocation_fraction'] = output.current_cap * output.m_score / output.groupby('signal_date').m_score.transform('sum')
    output['sized_allocation_fraction'] = output.allocation_fraction
    output['allocation_candidate_id'] = candidate_id
    return output


def separation_metrics(score, label):
    """Descriptive rank statistics; no significance claim for overlapping lots."""
    valid = score.notna()
    x, y = score[valid], label[valid].astype(bool)
    positives, negatives = int(y.sum()), int((~y).sum())
    auc = ((x.rank()[y].sum() - positives * (positives + 1) / 2) / (positives * negatives)
           if positives and negatives else np.nan)
    return {'eligible': len(x), 'coverage': float(valid.mean()), 'auc': float(auc),
            'rank_correlation': float(x.rank().corr(y.astype(float))) if x.nunique() > 1 and y.nunique() > 1 else np.nan}


def date_matched_difference(rows, score, label):
    """Equal-date mean of leader-minus-control means on dates having both."""
    means = rows.groupby(['signal_date', label])[score].mean().unstack(label)
    if True not in means or False not in means:
        return np.nan
    return float((means[True] - means[False]).dropna().mean())


def attribute_funding(rows, events, nav):
    """Exact frozen-entry lot order attribution, no prorating excluded identities."""
    output = rows.copy().reset_index(drop=True)
    output['identity_index'] = output.index
    for column in ('signal_date', 'entry_date', 'exit_date'):
        output[column] = pd.to_datetime(output[column])
    eligibility_exit = pd.to_datetime(output.get('yearly_reset_eligibility_exit_date', output.exit_date))
    eligibility = output.entry_date.dt.year.eq(eligibility_exit.dt.year)
    eligible = output.loc[eligibility & output.sized_allocation_fraction.gt(0)].sort_values(['entry_date', 'code', 'exit_date']).copy()
    eligible['ordinal'] = eligible.groupby('entry_date').cumcount()
    entries = events.loc[events.event_type.eq('FROZEN_ENTRY')].copy()
    entries['entry_date'] = pd.to_datetime(entries.date)
    entries = entries.sort_values(['entry_date', 'lot_id'])
    entries['ordinal'] = entries.groupby('entry_date').cumcount()
    mapped = entries.merge(eligible[['identity_index', 'entry_date', 'ordinal', 'code', 'sized_allocation_fraction']],
                            on=['entry_date', 'ordinal'], how='left', suffixes=('', '_expected'), validate='one_to_one')
    if mapped.identity_index.isna().any() or not mapped.code.eq(mapped.code_expected).all():
        raise ValueError('funded lot order does not reconcile to carrier')
    counts = eligible.groupby('entry_date').size().reindex(entries.entry_date.unique())
    if not counts.eq(entries.groupby('entry_date').size().reindex(counts.index)).all():
        raise ValueError('partially funded cohort violates frozen replay convention')
    expected = mapped.groupby('entry_date').notional.transform('sum') * mapped.sized_allocation_fraction / mapped.groupby('entry_date').sized_allocation_fraction.transform('sum')
    if {'m_score', 'allocation_fraction'}.issubset(eligible.columns):
        equal_dates = [date for date, block in eligible.groupby('entry_date')
                       if block.m_score.eq(1.).all() and np.allclose(block.sized_allocation_fraction, block.allocation_fraction)]
        equal_mask = mapped.entry_date.isin(equal_dates)
        equal_notional = mapped.groupby('entry_date').notional.transform('mean')
        expected = expected.mask(equal_mask, equal_notional)
    if not np.allclose(mapped.notional, expected):
        raise ValueError('lot notional does not match frozen priority weights')
    output['initial_funded_notional'] = output.identity_index.map(mapped.set_index('identity_index').notional).fillna(0.)
    daily = output.groupby('entry_date').initial_funded_notional.transform('sum')
    output['initial_funded_fraction'] = output.initial_funded_notional / daily.where(daily.gt(0), 1.)
    nav = nav.copy()
    nav['date'] = pd.to_datetime(nav.date)
    output['initial_nav_fraction'] = output.initial_funded_notional / output.entry_date.map(nav.set_index('date').opening_nav)
    output['funded'] = output.initial_funded_notional.gt(0)
    return output
