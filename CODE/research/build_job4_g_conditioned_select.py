"""Build a bounded, decision-time G-conditioned Select eligibility test."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job4_20260925'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(candidate: str, mode: str, cutoff: float) -> Path:
    if not 0 < cutoff < 1:
        raise ValueError('cutoff must be in (0, 1)')
    source = OUT / 'JOB4_NOOP.csv.gz'
    frame = pd.read_csv(source, parse_dates=['signal_date', 'entry_date', 'exit_date'], dtype={'code': str})
    if frame[['signal_date', 'entry_date', 'exit_date']].stack().max() > pd.Timestamp('2025-12-31'):
        raise ValueError('2026 sealed')
    low = frame.ret20_percentile.lt(cutoff)
    reject = low if mode == 'GLOBAL' else low & frame.g_state.eq('YELLOW')
    result = frame.loc[~reject].copy()
    if result.empty or not result.eligible_obs_10d.astype(bool).all():
        raise ValueError('invalid eligibility result')
    result['allocation_candidate_id'] = candidate
    path = OUT / f'{candidate}.csv.gz'
    result.to_csv(path, index=False, compression={'method': 'gzip', 'compresslevel': 1})
    (OUT / f'{candidate}.json').write_text(json.dumps({
        'candidate_id': candidate, 'mode': mode, 'ret20_cutoff': cutoff,
        'rule': 'remove only signal-time bottom ret20 percentile identities; conditional rule applies only in frozen YELLOW',
        'input_identities': len(frame), 'kept_identities': len(result), 'removed_identities': int(reject.sum()),
        'input_sha256': digest(source), 'candidate_sha256': digest(path), 'uses_2026_outcomes': False,
    }, indent=2) + '\n', encoding='utf-8')
    return path


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('candidate'); p.add_argument('mode', choices=['GLOBAL', 'G_CONDITIONED']); p.add_argument('cutoff', type=float)
    a = p.parse_args(); print(build(a.candidate, a.mode, a.cutoff))
