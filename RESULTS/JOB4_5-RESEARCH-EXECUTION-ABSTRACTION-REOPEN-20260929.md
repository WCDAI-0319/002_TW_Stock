# Job4.5 research execution abstraction reopen — terminal decision package

task_id: `JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929`
status: `COMPLETE`
terminal_state: `JOB4_5_RESEARCH_PARETO_FINALISTS__AWAITING_USER_FREEZE_DECISION`
terminal_status_sync_token: `JOB45ABS`
fixed_research_baseline: `JOB4_RESEARCH_BASELINE_V4`
execution_abstraction: `CONTINUOUS_FRACTIONAL_EQUIVALENT`
freeze_status: `NOT_FROZEN`
jev_checkpoint_manifest: DATA/derived/job45_execution_abstraction_20260929/jev_lifecycle_checkpoints.json

## Decision

Job4.5 research is complete at a genuine strict multi-objective Pareto set. No
single Final Integrated Model can be selected without inventing a preference
over return, action burden, turnover, downside and target tracking. Ten
candidates remain on the strict frontier; `BAND05` is excluded by measured
strict dominance.

This terminal implements the user's explicit research boundary. Exact shares,
queue position, fills, order-book capacity, integer-share rounding and
1,000-share board-lot rounding are not research survival gates. The engine now
labels continuous fractional-equivalent quantities explicitly and rejects an
unknown abstraction. Daily liquidity remains a diagnostic/sensitivity only.
The 5/10/25-bps cost/slippage values are assumed research sensitivities, never
certified realized execution.

No Freeze or production promotion is made. Job5/6 remain closed and no 2026
strategy outcome was accessed.

## Completed envelope

The fixed V4 target was replayed as 11 matched families by three costs, for 33
complete cells:

- Track A controls and efficiency: `EXACT`, `BAND05`, `BAND10`,
  `BUDGET050_ERROR`, `BUDGET100_ERROR`, `BUDGET200_ERROR`.
- Track B labeled Add/Reduce: `BUDGET100_EVENT`,
  `BUDGET100_CONVICTION`, `BUDGET100_DETERIORATION`,
  `BUDGET100_PROFIT_HARVEST` and integrated
  `BUDGET100_OPPORTUNISTIC`.
- Costs: 5, 10 and 25 bps in every family.
- Validation: independent 2017-2025 `YEARLY_RESET` cohorts. 2017 is retained as
  the zero-action initialization year; return aggregation uses invested
  2018-2025.
- Accounting: exact shared cash, no leverage, G open/tradable cap with the
  inherited locked/untradable exception, RED zero-new-deployment, yearly reset,
  code-PnL reconciliation and nonnegative cash.

All 33 cells pass the research G/accounting guard under the inherited
open/tradable-cap semantics. There are zero open-cap shortfall sessions, zero
negative-cash rows, matching fixed-V4 fingerprints and no 2026 use. The engine
retains its explicit locked/untradable exception: only unavoidable locked
exposure above the cap is excluded from the executable-shortfall test; locked
holdings otherwise consume available cap. The observed maximum locked cap
excess is NT$6,945.7161. This is not reclassified as executable capacity or
silently counted as a guard failure. Liquidity was not re-evaluated in these 33 cells;
its screen state is `NOT_REEVALUATED_IN_THIS_RESEARCH_ABSTRACTION`, while prior
liquidity diagnostics remain inherited evidence and are not a research
rejection condition under this authority.

Primary matrices:

- `DATA/derived/job45_execution_abstraction_20260929/research_guard_matrix.csv`
- `DATA/derived/job45_execution_abstraction_20260929/yearly_robustness_matrix.csv`
- `DATA/derived/job45_execution_abstraction_20260929/cost_robustness_matrix.csv`
- `DATA/derived/job45_execution_abstraction_20260929/matched_cost10_deltas.csv`
- `DATA/derived/job45_execution_abstraction_20260929/pareto_finalists.csv`

## Measured tradeoffs

Percent figures below are geometric annual equivalents. Actions and turnover
are the 10-bps annual means. `min cost` is the worst geometric result across
5/10/25 bps, and LOYO is the worst leave-one-year-out geometric result across
the same cost family.

| Family | 5 bps | 10 bps | 25 bps | min-cost | min LOYO | annual actions | annual turnover NT$ m |
|---|---:|---:|---:|---:|---:|---:|---:|
| EXACT | 27.4669% | 25.4785% | 19.6985% | 19.6985% | 15.8842% | 53,139.5 | 35.533 |
| BAND10 | 26.1500% | 24.5080% | 19.6995% | 19.6995% | 16.2836% | 8,717.4 | 29.510 |
| BUDGET050_ERROR | 25.6384% | 24.0812% | 19.4389% | 19.4389% | 15.9317% | 10,281.4 | 28.868 |
| BUDGET100_ERROR | 26.6610% | 24.9014% | 19.8569% | 19.8569% | 16.2238% | 11,768.9 | 31.129 |
| BUDGET200_ERROR | 26.7184% | 24.9299% | 19.7734% | 19.7734% | 16.0936% | 12,407.9 | 31.751 |
| BUDGET100_EVENT | 26.6230% | 24.8682% | 19.8506% | 19.8506% | 16.1827% | 11,798.4 | 30.996 |
| BUDGET100_CONVICTION | 26.6085% | 24.8653% | 19.8757% | 19.8757% | 16.2130% | 11,792.0 | 30.986 |
| BUDGET100_DETERIORATION | 26.6017% | 24.8537% | 19.8823% | 19.8823% | 16.2341% | 11,800.4 | 30.978 |
| BUDGET100_PROFIT_HARVEST | 26.6514% | 24.9034% | 19.8825% | 19.8825% | 16.2583% | 11,772.5 | 31.109 |
| BUDGET100_OPPORTUNISTIC | 26.6183% | 24.8688% | 19.8971% | 19.8971% | 16.2341% | 11,800.6 | 30.980 |

The observations are bounded and preference-sensitive:

- `EXACT` has the highest 5/10-bps geometric return and essentially zero
  tracking error, but about 53,140 annual actions.
- `BAND10` cuts the action count by 83.6%, has the strongest worst-cost LOYO
  result and the least-bad worst MDD (-21.9197%), but its mean tracking error is
  8.1707%.
- `BUDGET050_ERROR` has the lowest turnover but the weakest cost-robust return
  and worse annual downside in this envelope.
- `BUDGET100_ERROR` is the error-priority balance control. At 10 bps it gives
  24.9014% with 11,768.9 actions and 4.2085% mean tracking error.
- `BUDGET200_ERROR` improves 10-bps return and tracking versus the 100-action
  control at higher action/turnover burden; it is not a universal winner.
- `BUDGET100_PROFIT_HARVEST` is the strongest matched Track B 10-bps tradeoff:
  versus `BUDGET100_ERROR`, return is +0.0021 percentage points, MDD improves
  0.0104 points and turnover falls NT$19.8k, while actions rise 3.6 and tracking
  error worsens 0.0034 points. This is real but economically very small.
- `BUDGET100_OPPORTUNISTIC` has the highest 25-bps/min-cost geometric result,
  19.8971%, but trails the error control at 10 bps and gives up downside and
  action metrics. The preferred candidate therefore changes with the assumed
  cost and utility function.

## Strict Pareto proof

The frontier uses no invented tolerance or release threshold. Candidate A
strictly dominates B only when A is no worse on every available objective and
strictly better on at least one:

1. minimum 5/10/25-bps geometric return (maximize);
2. 10-bps mean annual actions (minimize);
3. 10-bps mean annual turnover (minimize);
4. worst 5/10/25-bps annual MDD (maximize / less negative);
5. 10-bps mean target-tracking error (minimize).

`BAND05` is strictly dominated by `BUDGET200_ERROR`: min-cost return 19.5430%
versus 19.7734%, actions 12,552.4 versus 12,407.9, turnover NT$31.773m versus
NT$31.751m, worst MDD -22.6517% versus -22.5687%, and tracking error 3.7650%
versus 3.7321%. This remains true after the full 5/10/25-bps replay; it is not
an extrapolation from the 10-bps cell.

No other candidate is strictly dominated across all five objectives. The
genuine Pareto finalist set is therefore:

1. `BAND10`
2. `BUDGET050_ERROR`
3. `BUDGET100_CONVICTION`
4. `BUDGET100_DETERIORATION`
5. `BUDGET100_ERROR`
6. `BUDGET100_EVENT`
7. `BUDGET100_OPPORTUNISTIC`
8. `BUDGET100_PROFIT_HARVEST`
9. `BUDGET200_ERROR`
10. `EXACT`

The set is deliberately not collapsed with a hidden score, rounding rule or
materiality threshold. Selecting one is the reserved user preference/Freeze
decision.

## Track B disposition

Track B was not blended into Track A and was not allowed to inherit a favorable
label. Each ordering was run against the same V4 target, 100-per-side action
budget, shared cash and cost family. All five Track B candidates survive strict
Pareto because their small return, turnover, downside or tracking differences
trade off. None is promoted as a unique alpha or production improvement.

The prior evidence review is retained at
`DATA/derived/job45_execution_abstraction_20260929/prior_evidence_review.md`.
It correctly classified earlier exact/band/budget evidence as reusable,
previous liquidity/inventory G failures as rejected under their own semantics,
and the old execution-source/order-unit block as superseded only for this
explicit research abstraction. No prior blocker evidence was deleted.

## Model and data readiness

- Model maturity: `RESEARCH_PARETO_FINALISTS_NOT_FROZEN`.
- Data maturity: fixed-V4 PIT proxy research evidence, not production PIT or
  realized-execution certification.
- Reproducibility: runners, fingerprints, 33 replay cells, 297 yearly rows,
  matched deltas and aggregate matrices are retained.
- Robustness: complete 5/10/25-bps family, 2017-2025 yearly reset, worst annual
  return/MDD and leave-one-year-out minimum geometry.
- Unresolved only for production: broker order units/routing, realized capacity,
  queue/fill, calibrated fees/slippage and any hard live capacity guard.

The Jev lifecycle manifest is
`DATA/derived/job45_execution_abstraction_20260929/jev_lifecycle_checkpoints.json`.
Jev is advisory only; when credentials are unavailable, typed checkpoints
record deterministic fallback rather than blocking or deciding the result.

## Governance and verification

The pre-terminal authority and CI workflow are preserved in
`HISTORY/backup/2026-09-29-job45-research-execution-abstraction/`. Rule and
workspace audits are retained beside the replay matrices. The independent
semantic review verifies the abstraction, Pareto logic, matched Track B
interpretation and no-Freeze/no-2026 boundaries.

Terminal synchronization requires the full local governance suite, a clean
diff check, push to `main`, exact pushed-SHA governance CI success and dispatch
ACK against input blob `99dd2e1ee76ba54c1cd65b91a4d9b8c9c19cb352`.

## Reserved next decision

The next gate is a user decision among the ten measured Pareto finalists and,
separately, whether to authorize formal Freeze/production. A preference may
weight return fidelity, operational action burden, turnover, downside or target
tracking, but this task does not invent that utility function.

Any production/broker implementation, integer or odd-lot routing, hard market
capacity guard, calibrated execution source, Job5/6 entry or 2026 outcome use
requires new explicit authority.
