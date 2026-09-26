"""Validation-only diagnostics for the predeclared Job4 Yellow Entry rule."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job4_20260925'


def main() -> None:
    frozen = pd.read_csv(OUT / 'JOB4_NOOP/yearly_reset_portfolio_profit_sum.csv')
    global_ = pd.read_csv(OUT / 'JOB4_GLOBAL_ENTRY_DELAY1/yearly_reset_portfolio_profit_sum.csv')
    yellow = pd.read_csv(OUT / 'JOB4_GCOND_ENTRY_DELAY1/yearly_reset_portfolio_profit_sum.csv')
    frame = frozen[['year', 'yearly_return', 'mdd', 'turnover_notional', 'mean_gross_utilization', 'all_open_cap_invariants_pass']].merge(
        global_[['year', 'yearly_return']], on='year', suffixes=('_frozen', '_global')
    ).merge(yellow[['year', 'yearly_return', 'mdd', 'turnover_notional', 'mean_gross_utilization', 'all_open_cap_invariants_pass']], on='year', suffixes=('', '_yellow'))
    frame['effect_vs_frozen_pp'] = 100 * (frame.yearly_return - frame.yearly_return_frozen)
    frame['premium_vs_global_pp'] = 100 * (frame.yearly_return - frame.yearly_return_global)
    frame.to_csv(OUT / 'validation_yearly.csv', index=False)
    loo = []
    for excluded in frame.year:
        keep = frame.loc[frame.year.ne(excluded)]
        loo.append({'excluded_year': int(excluded), 'mean_effect_vs_frozen_pp': float(keep.effect_vs_frozen_pp.mean()),
                    'mean_premium_vs_global_pp': float(keep.premium_vs_global_pp.mean()),
                    'positive_premium_years': int(keep.premium_vs_global_pp.gt(0).sum()), 'years': len(keep)})
    pd.DataFrame(loo).to_csv(OUT / 'validation_leave_one_year_out.csv', index=False)
    chronology = []
    # This is a reuse-aware chronological diagnostic, not an untouched OOS
    # selection exercise: the simple Yellow rule was predeclared, but its
    # Round-1 retention was assessed on this same historical interval.
    for validation_year in range(2021, 2026):
        training = frame.loc[frame.year.lt(validation_year)]
        validation = frame.loc[frame.year.eq(validation_year)].iloc[0]
        chronology.append({
            'training_through': validation_year - 1,
            'validation_year': validation_year,
            'training_mean_effect_vs_frozen_pp': float(training.effect_vs_frozen_pp.mean()),
            'training_mean_premium_vs_global_pp': float(training.premium_vs_global_pp.mean()),
            'validation_effect_vs_frozen_pp': float(validation.effect_vs_frozen_pp),
            'validation_premium_vs_global_pp': float(validation.premium_vs_global_pp),
        })
    pd.DataFrame(chronology).to_csv(OUT / 'validation_expanding_chronology.csv', index=False)
    targets = [2019, 2024, 2025]
    exclusion = []
    for excluded in targets:
        keep = frame.loc[frame.year.ne(excluded)]
        exclusion.append({'excluded_target_year': excluded, 'mean_effect_vs_frozen_pp': float(keep.effect_vs_frozen_pp.mean()),
                          'mean_premium_vs_global_pp': float(keep.premium_vs_global_pp.mean()), 'years': len(keep)})
    pd.DataFrame(exclusion).to_csv(OUT / 'validation_target_exclusion.csv', index=False)
    # Costs are transparent diagnostic stresses on reported annual turnover;
    # they are not a replacement for a source-backed brokerage model.
    stress = []
    for bps in (0, 10, 20):
        annual_drag = yellow.turnover_notional * (bps / 10_000) / yellow.starting_capital
        stress.extend({'year': int(y), 'cost_bps_per_turnover': bps, 'return_after_cost_proxy': float(r - d)}
                      for y, r, d in zip(yellow.year, yellow.yearly_return, annual_drag))
    pd.DataFrame(stress).to_csv(OUT / 'validation_cost_sensitivity.csv', index=False)
    execution = yellow[['year', 'funded_entry_lots', 'frozen_exit_lots', 'turnover_notional', 'maximum_cap_shortfall',
                        'cap_shortfall_sessions', 'all_open_cap_invariants_pass', 'mean_gross_utilization', 'mean_idle_cash']].copy()
    execution['candidate_id'] = 'JOB4_GCOND_ENTRY_DELAY1'
    execution.to_csv(OUT / 'validation_execution.csv', index=False)


if __name__ == '__main__':
    main()
