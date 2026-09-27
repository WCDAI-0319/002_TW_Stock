# Job3 Loser-Dilution Three-Stage Continuation

task_id: `JOB3-LOSER-DILUTION-THREE-STAGE-CONTINUATION-20260927`
status: `COMPLETE`
decision_status: `RESEARCH_ONLY_NOT_FROZEN`
data_window: `2017-01-01 through 2025-12-31`

## Decision

Retain `FRONT_MIDDLE_BACK` as the strongest in-scope Job3 research candidate from this matched experiment, not as a production strategy, PIT-certified result, release, or Freeze. On the 2018–2025 yearly-reset replay it returns 25.22% mean annual return and +3.60 percentage-point mean excess over 0050, versus 21.91% and +0.29 pp for the matched baseline. Excluding 2020, mean excess is +1.18 pp versus -1.72 pp for baseline. This survives the strongest invested-year exclusion, but leaves large benchmark deficits in 2019, 2024, and 2025.

The candidate's downside trade-off is real: 2022 return is -3.98% versus -3.49% baseline and 2022 MDD is -9.98% versus -9.64%; overall 2018–2025 worst MDD is unchanged at -23.86%. Mean effective holdings fall from 503 to 331, while turnover notional rises 7.8% (33.15M to 35.73M per annual replay average). The candidate reduces diagnostic loser-coded capital-days by 3.79%, but this hindsight label is attribution only and is not a live selection input.

At 5 bps modeled one-sided cost, FMB mean return/excess is 23.24%/+1.62 pp. At 10 and 25 bps it is 21.29%/-0.33 pp and 15.64%/-5.98 pp. It remains respectively 2.99 pp and 2.54 pp better than the matched baseline under those cost cases, but is below 0050 in absolute mean return at 10/25 bps. These are sensitivities, not observed execution costs.

## Scope and methods

This same-lock task resumed at FRONT attribution and completed FRONT, MIDDLE, BACK, all seven matched factor combinations plus BASE, the causal interaction accounting, and in-scope robustness. All cells use the same full cohort, yearly reset, capital-constrained no-leverage replay and next-observable-open execution. Main matrix costs are zero; transaction costs are separate sensitivities. 2017 is retained as an empty annual cohort. 2020 is the strongest-year exclusion check and 2022 is the required downside control.

- FRONT: multiply decision-time RADAR tier-identity score by 0.50 and renormalize same-date cohort targets. Adjacent 0.75 sensitivity: mean excess +1.15 pp and excluding-2020 mean excess -0.88 pp, versus +2.07 pp and approximately 0.00 pp at 0.50. The 0.50 setting is retained for the mean and strongest-year-exclusion evidence, with the 2022 downside noted above.
- MIDDLE: fixed `CURRENT_G__IM_POWER_STRONG_120`; I×M score power 1.20.
- BACK: `D62-F1-D1-CLOSE-DOWN-NEXTOPEN`, restricted to I-revenue-unconfirmed and not-high-precision rows. Exit at following observable session open when entry-session close is below entry price. It used no MFE/MAE or future labels as inputs; 288,236 eligible and 155,320 exits applied. I-revenue flag cross-check disagreements: zero; annual eligibility preserved.

| Matched cell | Mean return | Mean 0050 excess | Excess excluding 2020 | Mean effective holdings | 2022 return | Loser-coded capital-day reduction |
|---|---:|---:|---:|---:|---:|---:|
| BASE | 21.91% | +0.29 pp | -1.72 pp | 503.0 | -3.49% | 0.00% |
| FRONT_ONLY | 23.69% | +2.07 pp | ~0.00 pp | 414.3 | -3.64% | 0.76% |
| MIDDLE_ONLY | 22.75% | +1.13 pp | -1.04 pp | 428.6 | -3.67% | 1.66% |
| BACK_ONLY | 22.47% | +0.84 pp | -1.41 pp | 459.7 | -3.63% | 1.85% |
| FRONT_MIDDLE | 24.48% | +2.86 pp | +0.65 pp | 363.1 | -3.84% | 2.09% |
| MIDDLE_BACK | 23.28% | +1.66 pp | -0.74 pp | 394.3 | -3.79% | 3.35% |
| FRONT_BACK | 24.49% | +2.86 pp | +0.56 pp | 375.1 | -3.81% | 2.64% |
| FRONT_MIDDLE_BACK | 25.22% | +3.60 pp | +1.18 pp | 331.4 | -3.98% | 3.79% |

Across 2018–2025, average marginal effects on return were FRONT +1.78 pp, MIDDLE +0.84 pp, BACK +0.56 pp. Pairwise and triple interaction residuals are small in aggregate: combined uplift beyond additive main effects is approximately +0.13 pp. The combination is therefore mostly additive rather than dependent on a large three-way synergy. Exact per-year interaction rows are in the machine-readable artifact.

## Integrity, lineage, and limits

All eight main-matrix replays passed capital invariants; maximum cap shortfall was 3.38e-9 and maximum gross price-PnL reconciliation residual was 1.94e-8 NTD. Replay chronology is next-observable-open. The frozen carrier, G ledger, legacy archive, benchmark, reference P&L, runner and engine hashes are recorded in the lineage manifest. Legacy market and benchmark source status remains `PIT_PROXY_RESEARCH_ONLY`; this is not formal PIT certification. No 2026 outcomes were accessed. No Job3.5/Job4, Freeze, or quarantine/archive deletion occurred.

Hindsight loser/leader labels use the unchanged carrier or baseline code-P&L solely for attribution; they do not feed live features or rules. `formal_0050_excess` is a research comparison over these source proxies, not an investable or audited return claim. Promotion, decision-time evidence certification, and any later Job transition remain separate gates.

Primary machine evidence:

- `DATA/derived/job3_loser_dilution_three_stage_20260927/matched_seven_cell_summary.csv`
- `DATA/derived/job3_loser_dilution_three_stage_20260927/matched_seven_cell_annual_metrics.csv`
- `DATA/derived/job3_loser_dilution_three_stage_20260927/matched_seven_cell_interactions.csv`
- `DATA/derived/job3_loser_dilution_three_stage_20260927/matched_loser_capital_days.csv`
- `DATA/derived/job3_loser_dilution_three_stage_20260927/front_adjacent_parameter_sensitivity.csv`
- `DATA/derived/job3_loser_dilution_three_stage_20260927/matched_cost_sensitivity.csv`
- `DATA/derived/job3_loser_dilution_three_stage_20260927/three_stage_lineage_manifest.json`
