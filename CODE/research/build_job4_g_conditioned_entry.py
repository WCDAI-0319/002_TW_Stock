"""Build one-observable-session delayed Entry candidates for Job4."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import DEFAULT_SOURCE, _archive_for_year

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job4_20260925'


def build(candidate: str, mode: str) -> Path:
    frame = pd.read_csv(OUT / 'JOB4_NOOP.csv.gz', parse_dates=['signal_date', 'entry_date', 'exit_date'], dtype={'code': str})
    frame['entry_delay_sessions'] = 0
    for year in range(2017, 2026):
        eligible = frame.entry_date.dt.year.eq(year)
        if not eligible.any():
            continue
        market = load_nested_yearly_market_csv(_archive_for_year(DEFAULT_SOURCE, year), year)
        market['date'] = pd.to_datetime(market.date); market['code'] = market.code.astype(str).str.zfill(4)
        market = market.sort_values(['code', 'date'])
        market['next_date'] = market.groupby('code', sort=False).date.shift(-1)
        market['next_open'] = market.groupby('code', sort=False).open.shift(-1)
        lookup = market[['code', 'date', 'next_date', 'next_open']].rename(columns={'date': 'entry_date'})
        block = frame.loc[eligible].copy()
        block['_index'] = block.index
        block['code'] = block.code.astype(str).str.zfill(4)
        block = block.merge(lookup, on=['code', 'entry_date'], how='left', validate='many_to_one')
        if mode == 'GLOBAL':
            apply = pd.Series(True, index=block.index)
        elif mode == 'G_CONDITIONED':
            apply = block.g_state.eq('YELLOW')
        else:
            apply = block.g_state.isin(['YELLOW', 'ORANGE'])
        invalid = apply & (block.next_date.isna() | block.next_open.isna() | block.next_open.le(0) | block.next_date.ge(block.exit_date))
        frame.drop(index=block.loc[invalid, '_index'], inplace=True)
        valid = apply & ~invalid
        frame.loc[block.loc[valid, '_index'], 'entry_date'] = block.loc[valid, 'next_date'].to_numpy()
        frame.loc[block.loc[valid, '_index'], 'entry_price'] = block.loc[valid, 'next_open'].to_numpy()
        frame.loc[block.loc[valid, '_index'], 'entry_delay_sessions'] = 1
    path = OUT / f'{candidate}.csv.gz'
    frame.to_csv(path, index=False, compression='gzip')
    return path


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('candidate'); p.add_argument('mode', choices=['GLOBAL', 'G_CONDITIONED', 'G_CONDITIONED_YELLOW_ORANGE'])
    a = p.parse_args(); print(build(a.candidate, a.mode))
