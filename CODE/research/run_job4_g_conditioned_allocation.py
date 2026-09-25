"""Bounded Job4 G-conditioned allocation experiment on the frozen OBS10 cohort.

The frozen G state is read at the signal-date decision cutoff.  The experiment
does not change identities, entry/exit dates, G caps, or execution accounting;
only already-admissible cohort allocation fractions differ.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research import run_job2_block_g_portfolio_nav as nav

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job4_20260925'
QUARANTINE = ROOT.parent / 'TW_Stock_JOB3_RESCUE_QUARANTINE_20260925'
CARRIER_REL = 'DATA/derived/job3_rescue_20260924/ret20_priority_only_v1.csv.gz'
G = ROOT / 'DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay/daily_g_ledger_2017_2025.csv'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def carrier_path() -> Path:
    manifest = pd.read_csv(QUARANTINE / 'MANIFEST.csv')
    row = manifest.loc[manifest.relative_path.str.replace('\\\\', '/', regex=False).eq(CARRIER_REL)]
    if len(row) != 1:
        raise ValueError('carrier not uniquely quarantined')
    path = QUARANTINE / CARRIER_REL
    if digest(path) != row.iloc[0].sha256 or path.stat().st_size != int(row.iloc[0].size_bytes):
        raise ValueError('carrier quarantine hash mismatch')
    return path


def weights(frame: pd.DataFrame, mode: str, power: float) -> pd.Series:
    # Every row remains eligible.  A small positive floor makes the frozen
    # execution engine's admissible-fraction contract explicit.
    base = pd.Series(1.0, index=frame.index)
    score = frame.ret20_percentile.clip(lower=0.01).pow(power)
    if mode == 'GLOBAL_RET20':
        return score
    if mode == 'G_CONDITIONED_RET20':
        # Do not make G deterioration more aggressive: Yellow/Orange/Red use
        # the frozen equal-M routing, and Red is separately denied by G=0.
        return score.where(frame.g_state.eq('GREEN'), base)
    if mode == 'NOOP':
        return base
    raise ValueError(mode)


def build(candidate: str, mode: str, power: float) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    carrier = pd.read_csv(carrier_path(), parse_dates=['signal_date', 'entry_date', 'exit_date'], dtype={'code': str})
    if carrier[['signal_date', 'entry_date', 'exit_date']].stack().max() > pd.Timestamp('2025-12-31'):
        raise ValueError('2026 sealed')
    g = pd.read_csv(G, usecols=['decision_date', 'g_state', 'current_cap'], parse_dates=['decision_date'])
    frame = carrier.drop(columns=['decision_date', 'g_state', 'current_cap'], errors='ignore').merge(
        g, left_on='signal_date', right_on='decision_date', how='left', validate='many_to_one'
    ).drop(columns=['decision_date'])
    if frame.g_state.isna().any() or frame.current_cap.isna().any():
        raise ValueError('missing G is not conservative')
    # Existing carrier is exactly the frozen observable-10-day identity cohort.
    if not frame.eligible_obs_10d.astype(bool).all():
        raise ValueError('unexpected non-OBS10 carrier identity')
    raw = weights(frame, mode, power)
    frame['m_score'] = raw
    # Fractions need only be relative within a decision cohort; NAV normalizes
    # them after shared-cash and published-G constraints are applied.
    frame['allocation_fraction'] = raw
    frame['sized_allocation_fraction'] = raw
    frame['allocation_candidate_id'] = candidate
    frame['sizing_candidate_id'] = 'UNCAPPED_EQUAL_M_BASELINE'
    path = OUT / f'{candidate}.csv.gz'
    frame.to_csv(path, index=False, compression={'method': 'gzip', 'compresslevel': 1})
    meta = {'candidate_id': candidate, 'mode': mode, 'ret20_power': power,
            'decision_time_g_join': 'signal_date exact frozen ledger row; next observable open execution unchanged',
            'g_deterioration_rule': 'equal-M for non-GREEN; no G cap expansion',
            'identities': len(frame), 'carrier_sha256': digest(carrier_path()), 'g_sha256': digest(G),
            'candidate_sha256': digest(path), 'uses_2026_outcomes': False}
    (OUT / f'{candidate}.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    return path


def run(candidate: str, mode: str, power: float) -> None:
    path = build(candidate, mode, power)
    nav.run(path, G, nav.DEFAULT_SOURCE, OUT / candidate)


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('candidate')
    p.add_argument('mode', choices=['NOOP', 'GLOBAL_RET20', 'G_CONDITIONED_RET20'])
    p.add_argument('power', type=float)
    a = p.parse_args()
    run(a.candidate, a.mode, a.power)
