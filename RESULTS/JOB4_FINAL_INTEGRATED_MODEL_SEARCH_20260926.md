# Job4 Final Integrated Model Search

dispatch_status: `COMPLETE`
task_id: `JOB4-FINAL-INTEGRATED-MODEL-SEARCH-20260926`

## Decision

`JOB4_FINAL_MODEL_CANDIDATE__AWAITING_USER_FREEZE`

The robust research finalist is
`RET20_X_ALLOCATION_034_X_REVENUE_STRONG__EXIT_PLUS_10`. It is **not Frozen**.
It keeps the Job2 universe, entry, G / `LIGHT_SWITCH_015`, execution and shared
cash architecture; ranks same-timestamp candidates by PIT-safe ret20, applies
Allocation-034 and the decision-time revenue overlay (confirmed 1.40,
available-unconfirmed 0.50), then extends qualifying high-ret20 positions by a
fixed ten observable sessions after the frozen exit. It contains no year/date
identity, future return, future MFE, hindsight leader label, or 2026 outcome.

## Annual result

All figures are 2017--2025 yearly-reset stateful portfolio returns. Excess is
against the source-backed formal 0050 total-return series, but remains a
qualified diagnostic comparison because strategy market accounting is still
`PIT_PROXY_RESEARCH_ONLY`.

| Year | Frozen | Finalist | Effect vs frozen | Formal 0050 | Qualified excess |
|---:|---:|---:|---:|---:|---:|
| 2017 | 0.0000% | 0.0000% | +0.0000 pp | 17.9695% | -17.9695 pp |
| 2018 | 0.2316% | 21.3240% | +21.0924 pp | -5.4689% | +26.7929 pp |
| 2019 | 14.8013% | 16.6218% | +1.8205 pp | 36.1301% | -19.5083 pp |
| 2020 | 62.6615% | 76.5331% | +13.8716 pp | 30.1447% | +46.3884 pp |
| 2021 | 27.2643% | 33.7866% | +6.5223 pp | 19.9111% | +13.8755 pp |
| 2022 | -1.6668% | -3.3026% | -1.6358 pp | -21.8251% | +18.5226 pp |
| 2023 | 25.2516% | 32.8398% | +7.5882 pp | 26.7651% | +6.0747 pp |
| 2024 | 21.7823% | 27.9406% | +6.1583 pp | 49.2776% | -21.3370 pp |
| 2025 | 6.0193% | 13.6237% | +7.6044 pp | 38.0523% | -24.4286 pp |

The candidate improves 7/8 invested years, with +7.8777 pp mean annual effect.
It is a robust integrated Job4 candidate, not a Job3 rescue witness: it does
not meet the formal 0050 return in 2019, 2024, or 2025.

## Attribution and architecture decision

The non-double-counted declared order is frozen -> ret20 -> Allocation-034 ->
revenue -> lifecycle. The annual causal table is preserved in
`module_interaction_causal_table.csv`; ret20 and Allocation-034 main effects and
their interaction are separated before adding revenue and lifecycle increments.

Ranking and Allocation-034 alone improved several years but did not close the
conversion leak. The strong revenue layer improved 6/8 years and increased
leader funded-notional share from 8.5950% to 9.4213% (2019), 7.9054% to 8.9463%
(2024), and 9.4169% to 11.4154% (2025). Mean leader initial funded fraction also
rose in all three years. Funded breadth declined slightly, so the observed
mechanism is concentration of capital on better-ranked leaders rather than
claiming more leaders were discovered.

The remaining repeatable bottleneck was winner lifecycle. The +10-session layer
adds +3.4411 pp mean over the revenue finalist and produces the broad 7/8-year
result. It hurts 2021 by 3.3732 pp relative to the revenue layer, a preserved
trade-off, while adding materially in 2018, 2023, 2024, and 2025.

Entry timing, recycle/replacement, and G conditioning were retained as matched
counterfactual evidence. Wave 3 Select 0.70/0.75/0.80 was preregistered only if
needed; it was not activated after a serious finalist emerged, because inherited
Select75 evidence was narrower and 2020-concentrated. This avoids spending the
last wave on an unsupported exact-point search.

## Robustness

- Removing strongest contributor 2018: +5.9899 pp mean, 6/7 positive.
- Removing 2019/2024/2025 together: +9.4877 pp mean, 4/5 positive.
- Revenue weak/center/strong: +2.5846/+3.3692/+4.4367 pp mean; each 6/8 positive.
- Lifecycle +5/+10/+20: +6.4437/+7.8777/+5.8486 pp mean; each 7/8 positive.
- Expanding chronology uses the same fixed candidate without refitting.
- Worst MDD deterioration is 1.9861 pp; cap invariants pass in every year.
- Mean utilization rises from 68.0945% to 68.9561%; mean turnover rises by
  NTD 0.2091m. Mechanical 10/20 bps stress remains positive in 6/8 years.
- Total funded entry lots rise from 272,055 to 277,194. No cap-shortfall session
  occurs; maximum cap residual is numerical noise (1.63e-08).
- The +10 extension creates 4,412 positions whose candidate exit lies in the
  next calendar year. Their original eligibility exits remain same-year; the
  yearly-reset engine marks any still-open exposure at the final session and
  restarts from fresh capital, so no position/PnL crosses the reset boundary.
  The inherited JSON label `excluded_cross_year_frozen_identities` is therefore
  a diagnostic count of changed exits, not the eligibility filter used here.

This is reuse-aware historical validation, not independent untouched OOS. The
evidence supports asking the user to Freeze or reject the model; it does not
authorize automatic Freeze, Job5 fine-tuning, or Job6/2026 evaluation.

## Evidence package

Machine evidence is under
`DATA/derived/job4_final_integrated_20260926/`, including:

- `baseline_accounting_manifest.json`
- `leakage_waterfall_declared_order.csv`
- `bottleneck_ranking.csv`
- `candidate_registry_and_rejection_ledger.csv`
- `module_interaction_causal_table.csv`
- `yearly_kpi_matrix.csv`
- `leave_one_year_out.csv`, `fixed_candidate_exclusions.csv`, and
  `expanding_chronology.csv`
- `adjacent_parameter_sensitivity.csv` and `turnover_cost_stress.csv`
- leader conversion summaries, `exact_lineage_manifest.csv`,
  `decision_summary.json`, and `FINAL_VERIFICATION.md`

No Job1/Job2 frozen history was modified. No Job5/Job6 task was started and no
2026 strategy outcome was read.
