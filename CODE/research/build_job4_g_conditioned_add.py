"""Build a bounded Green-only variant of the existing second-confirmation add."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.research.build_job3_rescue_ret20_add_orders import build_ret20_second_confirmation_adds
from CODE.research.build_job3_ignition_event_ledger import build as build_ignitions

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job4_20260925'


def main(candidate: str, mode: str) -> None:
    rows = pd.read_csv(OUT / 'JOB4_NOOP.csv.gz', compression='gzip', low_memory=False)
    if pd.to_datetime(rows.signal_date, errors='raise').dt.year.gt(2025).any():
        raise ValueError('2026 sealed')
    adds = build_ret20_second_confirmation_adds(build_ignitions(rows), add_fraction=.10, minimum_percentile=.75)
    if mode == 'G_CONDITIONED':
        adds = adds.loc[adds.g_state.eq('GREEN')].copy()
    adds['entry_kind'] = f'{mode}_RET20_HIGH_SECOND_CONFIRMATION_ADD'
    if not adds.empty and adds.entry_date.le(adds.signal_date).any():
        raise ValueError('non-next-observable add')
    adds.to_csv(OUT / f'{candidate}_add_orders.csv.gz', index=False, compression='gzip')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('candidate'); p.add_argument('mode', choices=['GLOBAL', 'G_CONDITIONED'])
    a = p.parse_args(); main(a.candidate, a.mode)
