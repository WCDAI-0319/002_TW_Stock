"""Construct PIT-safe fixed-horizon Job4 exit extensions.

The only conditional input is frozen G state already available at the original
signal.  A fixed number of later observable sessions is scheduled when the
original frozen exit becomes known; no future return, MFE, or winner label is
read by the decision rule.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import DEFAULT_SOURCE, _archive_for_year

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job4_20260925'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(candidate: str, mode: str, sessions: int) -> Path:
    if sessions <= 0:
        raise ValueError('sessions must be positive')
    source = OUT / 'JOB4_NOOP.csv.gz'
    frame = pd.read_csv(source, parse_dates=['signal_date', 'entry_date', 'exit_date'], dtype={'code': str})
    if frame[['signal_date', 'entry_date', 'exit_date']].stack().max() > pd.Timestamp('2025-12-31'):
        raise ValueError('2026 sealed')
    original_exit = frame.exit_date.copy()
    for year in range(2017, 2026):
        mask = frame.exit_date.dt.year.eq(year)
        if not mask.any():
            continue
        market = load_nested_yearly_market_csv(_archive_for_year(DEFAULT_SOURCE, year), year)
        market['date'] = pd.to_datetime(market.date)
        market['code'] = market.code.astype(str).str.zfill(4)
        dates = {code: pd.DatetimeIndex(sorted(rows.date.unique())) for code, rows in market.groupby('code')}
        close = market.set_index(['date', 'code']).close
        for index, row in frame.loc[mask].iterrows():
            eligible = mode == 'GLOBAL' or (mode == 'G_CONDITIONED' and row.g_state == 'GREEN')
            if not eligible:
                continue
            schedule = dates.get(str(row.code).zfill(4), pd.DatetimeIndex([]))
            position = schedule.get_indexer([row.exit_date])[0]
            target = position + sessions
            if position < 0 or target >= len(schedule):
                continue
            target_date = schedule[target]
            # YEARLY_RESET cannot introduce a cross-year identity.
            if target_date.year != year:
                continue
            target_close = close.get((target_date, str(row.code).zfill(4)))
            if pd.isna(target_close) or target_close <= 0:
                continue
            frame.at[index, 'exit_date'] = target_date
            frame.at[index, 'exit_price'] = float(target_close)
            frame.at[index, 'exit_reason'] = f'JOB4_{mode}_FIXED_{sessions}D_EXTENSION'
    frame['yearly_reset_eligibility_exit_date'] = original_exit
    frame['allocation_candidate_id'] = candidate
    path = OUT / f'{candidate}.csv.gz'
    frame.to_csv(path, index=False, compression={'method': 'gzip', 'compresslevel': 1})
    changed = int((frame.exit_date != original_exit).sum())
    (OUT / f'{candidate}.json').write_text(json.dumps({
        'candidate_id': candidate, 'mode': mode, 'extension_sessions': sessions,
        'decision_rule': 'fixed horizon after original exit, conditional only on original signal-time frozen G',
        'changed_exits': changed, 'input_sha256': digest(source), 'candidate_sha256': digest(path),
        'uses_2026_outcomes': False,
    }, indent=2) + '\n', encoding='utf-8')
    return path


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('candidate'); p.add_argument('mode', choices=['GLOBAL', 'G_CONDITIONED']); p.add_argument('sessions', type=int)
    a = p.parse_args(); print(build(a.candidate, a.mode, a.sessions))
