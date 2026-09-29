# Job4.5 Compound-Return / Action10 Reopen — Terminal Research Decision Package

task_id: `JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929`
status: `COMPLETE`
terminal_state: `JOB4_5_ACTION10_COMPOUND_FINALIST__AWAITING_USER_FREEZE_DECISION`
terminal_status_sync_token: `JOB45A10`
jev_checkpoint_manifest: DATA/derived/job45_action10_reopen_20260929/jev_lifecycle_checkpoints.json

## Decision

`A10_Q90_D10_ADV25` is the unique research finalist. It is the lawful candidate with the highest full 2017-2025 same-chain compounded terminal wealth after deterministic Action10 filtering.

- Compounded terminal wealth: **5.372056x**.
- Same-chain geometric annual return: **20.538762%**.
- Primary ranking cost: **10 bps**, the existing central research convention.
- Maximum routine actions on any trading day: **10**; days above 10: **0**.
- Mandatory inherited lifecycle/G-cap exceptions: **7,755 actions on 1,021 days**, separately labeled and excluded from the routine budget.
- Status: `PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN`.

No multi-objective utility, MDD weight, turnover weight, action average, cost-family score, calendar-year preference, or holdings-count cap was used to select the winner. No Freeze or production promotion is authorized.

## Fixed carrier and tested intervention

The fixed `JOB4_RESEARCH_BASELINE_V4` signal/target architecture was preserved. The research layer retained shared cash, no leverage, next-observable-open execution, G/RED caps, continuous fractional-equivalent accounting, and independent 2017-2025 yearly resets. It changed only the admission, routing, residual-exit, and replacement/no-trade layers:

- top-decile admission compression for new names while preserving already-active names (`entry_pool_quantile=0.90`);
- opportunistic same-day Add/Reduce capital routing;
- losing-holding early exit after a 10% score deterioration (`early_exit_score_drop_ratio=0.10`);
- 25 bps no-trade band plus a 25% minimum replacement advantage;
- one shared hard routine-action budget of 10 per trading day.

Inherited lifecycle exits (`TERMINAL_40BD`, `max_hold_20bd`) and G/RED cap enforcement are mandatory exceptions. Profit-taking, ordinary replacement, entries, and discretionary Add/Reduce remain routine actions and cannot bypass the budget. There is no simultaneous-holdings-count constraint.

## Search coverage and causal interaction

The bounded search contains 31 primary 10-bps candidates: a complete 16-cell four-factor interaction matrix plus 15 integrated neighborhood variants. Every candidate has full 2017-2025 coverage and passes the Action10, G/RED, no-leverage, cash, accounting, and no-2026 deterministic guards.

On the 16-cell factorial matrix, the high-minus-low effects on compounded terminal wealth were:

| Mechanism/effect | Wealth-multiple effect |
|---|---:|
| Pool compression | +0.008080x |
| Same-day routing | -0.226265x |
| Residual early exit | +0.054231x |
| Replacement/no-trade suppression | +0.653234x |
| Pool × routing | +0.031776x |
| Routing × replacement | +0.193449x |
| Early exit × replacement | +0.016227x |

The factorial evidence rules out a story in which one mechanism works independently everywhere: replacement suppression is the largest main effect, while routing is negative alone in this neighborhood but recovers material value through interaction with pool and replacement controls. The final integrated neighborhood therefore supplies the terminal selection evidence rather than an isolated single-factor result.

## Full-horizon ranking

The six serious 10-bps survivors were:

| Rank | Candidate | Wealth | Geometric return | 2019 | 2024 | 2025 | Worst annual MDD | Max routine/day |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | A10_Q90_D10_ADV25 | 5.372056x | 20.5388% | 14.1454% | 27.9486% | 12.3541% | -20.6516% | 10 |
| 2 | A10_Q90_D10_ROUTE_CONVICTION_ADV25 | 5.196712x | 20.0951% | 14.2646% | 26.1636% | 14.1421% | -20.6121% | 10 |
| 3 | A10_Q90_D10 | 5.149591x | 19.9736% | 14.6566% | 27.3863% | 12.3922% | -20.8313% | 10 |
| 4 | A10_Q90_D10_ROUTE_CONVICTION | 5.115793x | 19.8859% | 14.7995% | 25.5833% | 14.1738% | -20.7585% | 10 |
| 5 | A10_Q90 | 5.051266x | 19.7169% | 14.6338% | 25.5894% | 12.4853% | -20.7722% | 10 |
| 6 | A10_ROUTE_CONVICTION | 4.859313x | 19.2027% | 15.8224% | 23.9695% | 14.6925% | -20.1116% | 10 |

The winner has 12,916 routine actions across all sessions, p95 10/day, mean 5.8870/day, and zero days above 10. Its 35,418 suppressed admissions and 940 residual early exits show that the result is not an end-of-pipeline truncation of the old high-churn target list.

## 2024/2025 attribution

The matched comparator is the naive Action10 control `A10_P0R0E0N0`, which keeps the same fixed carrier and daily routine budget without the four causal mechanisms.

| Year | Winner return | Control return | Delta | Admissions avoided | Early exits | Capital released | Same-day increases | Newly-valid share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2024 | 27.9486% | 20.2942% | +7.6543 pp | 5,088 | 155 | NT$1,490,230.71 | NT$3,086,942.79 | NT$1,246,271.90 |
| 2025 | 12.3541% | 12.3481% | +0.0061 pp | 4,718 | 145 | NT$1,047,810.26 | NT$2,381,557.66 | NT$1,163,316.70 |

`released_capital_destinations_2024_2025.csv` records the destination code, action count, rank, notional, and newly-valid label for every same-day target increase on an early-exit date. These are descriptive same-day flows under shared cash; they are not a claim that every increase was funded exclusively by a particular sale.

## Cost and operational robustness

All six serious survivors were replayed at 5/10/25 bps. The winner remains first among this survivor set at every tested cost:

| Cost | Winner wealth | Winner geometric return | Runner-up wealth |
|---:|---:|---:|---:|
| 5 bps | 5.724475x | 21.3928% | 5.553583x |
| 10 bps | 5.372056x | 20.5388% | 5.196712x |
| 25 bps | 4.400958x | 17.8977% | 4.284536x |

Costs remain assumed research sensitivities, not calibrated realized fills. Exact same-day capacity, queue position, order-book state, and broker routing remain external production uncertainties. Daily liquidity remains diagnostic only, consistent with the authorized research abstraction.

## Deterministic guard result

- 31/31 primary candidates have 2017-2025 replay coverage.
- 31/31 have maximum routine actions/day <=10 and zero routine days above budget.
- 31/31 pass open G-cap invariants, cap-shortfall-session, nonnegative-cash, and no-2026 checks.
- The winner's maximum numerical cap shortfall is below `1e-6`; recorded cap-shortfall sessions are zero.
- All fingerprints bind the fixed V4 source pin, engine semantics, Action10 configuration, cost, and no-2026 status.

Independent review caught and rejected earlier replay generations in which same-day re-entry additions could inherit a lifecycle-exit exception, small genuine lifecycle exits could be suppressed by the no-trade band, and an untradable lifecycle exit could lose mandatory status before its next tradable open. The engine now permits lifecycle exceptions only for genuine held-code full reductions after same-day active-state resolution, persists suspended exit intent until liquidation or genuine reactivation, forces those reductions through the discretionary band, and applies replacement advantage persistently to unheld challengers at capacity. Regression tests cover all four cases. The invalidated pre-fix replay directories are preserved locally for audit and are not used by any ranking or terminal manifest.

## Boundary and next decision

This package supersedes only the prior Job4.5 multi-objective Pareto **selection logic**. It preserves the earlier Job4.5 replay evidence and its execution-risk cautions. Job3, `JOB3FBM`, fixed Job4 V4, historical rejected paths, and all prior evidence remain retained.

The next gate is a separate user decision: Freeze `A10_Q90_D10_ADV25`, retain it as research-only, or open another explicitly authorized task. This task does not authorize Freeze/production, Job5, Job6, or any 2026 outcome access.

## Evidence map

- `DATA/derived/job45_action10_reopen_20260929/primary_candidate_summary.csv`
- `DATA/derived/job45_action10_reopen_20260929/factorial_interaction_effects.csv`
- `DATA/derived/job45_action10_reopen_20260929/serious_survivor_cost_sensitivity.csv`
- `DATA/derived/job45_action10_reopen_20260929/winner_yearly_metrics.csv`
- `DATA/derived/job45_action10_reopen_20260929/winner_action_distribution.csv`
- `DATA/derived/job45_action10_reopen_20260929/causal_attribution_2024_2025.csv`
- `DATA/derived/job45_action10_reopen_20260929/released_capital_destinations_2024_2025.csv`
- `DATA/derived/job45_action10_reopen_20260929/research_guard_matrix.csv`
- `DATA/derived/job45_action10_reopen_20260929/winner_selection.json`
- `DATA/derived/job45_action10_reopen_20260929/research_execution_manifest.json`
