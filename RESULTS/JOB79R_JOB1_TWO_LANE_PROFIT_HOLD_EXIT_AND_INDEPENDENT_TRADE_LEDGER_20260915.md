# JOB79R — Job1 Two-Lane Profit/Hold/Exit and Independent Trade Ledger

dispatch_task_id: `JOB79R-JOB1-TWO-LANE-PROFIT-HOLD-EXIT-AND-INDEPENDENT-TRADE-LEDGER-20260915`
input_blob: `c12ba647d18614d2812b897914cad569b10fe2eb`
terminal_status: `COMPLETE`

## Scope and guardrails

- Frozen Select/Entry inputs only: M50 `B_PARENT_REFERENCE` Radar and `B_SOFT_W0.5_S3.50` Core; Rapid `D93_8_PARENT_UNCAPPED` Radar, `REFINE_S_R0.450_V2.500_D36_ON` Core, and `REFINE_W_V2.100_R0.750_D36_ON` High-Precision.
- Every admissible date/code is an independent trade, entered at the next observable open. Overlap is retained; there is no allocation, capital competition, NAV, compounding, or portfolio result.
- The research window is 2017–2025 only. All signal, entry, and exit dates in the 2,199,326-row ledger are no later than 2025. Missing future observations are omitted rather than filled from 2026.
- `Profit_Sum` means the arithmetic sum of independent trade returns (`NON_PORTFOLIO_INDEPENDENT_TRADE_SUM`), not portfolio profit or a deployable return.

## Semantic compatibility audit

| Lane | Existing evidence | Job79R treatment |
|---|---|---|
| M50 | D42/D43 hold-30/exit-warning and D44 proof prior | `COMPATIBLE_WITH_EXPLICIT_EXECUTION_MAPPING`: applied only as downstream historical execution mechanics to frozen D20 B-family signals. This does not assert an old D31 tier identity or change the selector. |
| M50 | D69/D72 | `HISTORICAL_REFERENCE_ONLY`; no exact B-family mapping, so excluded from the grid. |
| Rapid | D46 Fast / Max / Balanced | `DIRECT_COMPATIBLE`; replayed on all three frozen tiers. |
| Rapid | D58/D62/D63/D64 repair branches | `HISTORICAL_REFERENCE_ONLY`; retained in the audit, not substituted into D46. |

The M50 baseline is `M50_TERMINAL_40BD` (no active exit). Its comparison grid additionally contains D44 proof only, D42 exit only, and combined D42+D44. A D42 variant is fail-closed when its observed exit would require an unobserved next open.

## Independent-trade results

| Lane / tier | Policy | Trades | Mean return | Win rate | Profit factor | Mean hold (BD) | Mean MFE | Mean MAE | Mean giveback |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| M50 Radar | Terminal 40BD | 396,247 | 2.438% | 45.280% | 1.411 | 40.00 | 17.814% | -11.768% | 15.376% |
| M50 Radar | D42 exit only | 396,239 | 2.006% | 46.459% | 1.344 | 37.16 | 15.316% | -11.572% | 13.310% |
| M50 Radar | D44 proof only | 451,107 | 0.865% | 43.315% | 1.238 | 14.80 | 10.495% | -7.092% | 9.630% |
| M50 Radar | D42+D44 | 451,104 | 0.632% | 44.090% | 1.178 | 13.03 | 8.987% | -6.949% | 8.355% |
| M50 Core | Terminal 40BD | 116,432 | 3.047% | 44.812% | 1.444 | 40.00 | 21.280% | -13.406% | 18.233% |
| M50 Core | D42 exit only | 116,428 | 2.512% | 46.718% | 1.377 | 36.07 | 17.746% | -13.071% | 15.234% |
| M50 Core | D44 proof only | 132,205 | 1.241% | 41.394% | 1.282 | 16.22 | 13.402% | -8.635% | 12.161% |
| M50 Core | D42+D44 | 132,203 | 0.958% | 42.724% | 1.225 | 13.63 | 11.143% | -8.376% | 10.185% |
| Rapid Radar | D46 Max | 1,526 | 1.512% | 42.136% | 1.163 | 18.05 | 21.230% | -17.752% | 19.718% |
| Rapid Core | D46 Max | 756 | 3.224% | 45.370% | 1.376 | 17.83 | 22.890% | -17.378% | 19.666% |
| Rapid High-Precision | D46 Max | 127 | 6.978% | 51.969% | 1.969 | 16.78 | 27.366% | -17.056% | 20.389% |

The omitted Rapid Fast/Balanced rows are retained in `trade_metrics.csv`; they do not alter Select/Entry membership. Return tails, yearly concentration, and repeat-code diagnostics are separately materialized, not inferred from this table.

## Retained research policies

`JOB79R_PROFIT_HOLD_EXIT_RECOMMENDED`

- M50 Radar and Core: retain `M50_TERMINAL_40BD` as the transparent no-active-exit research comparator. The active historical mappings do not earn a policy promotion from this in-sample comparison.
- Rapid Radar, Core, and High-Precision: retain `D46-MAX-T40-20BD` as the fixed D46 research comparator. This is a bounded historical comparison result, not an out-of-sample claim or deployment approval.

No M50/Rapid formula is merged, no tier is promoted, and formal source/release blockers remain unchanged.

## Artifacts and verification

- Full ledger: `DATA/derived/job1_profit_hold_exit/job79r_two_lane_20260915/independent_trade_ledger.csv.gz`
- Metrics, return tails, annual coverage, repeat-code diagnostics, semantic audit, and source manifest share that directory.
- Reconciliation: ledger rows = 2,199,326; sum of all `trade_metrics.csv` trade counts = 2,199,326; `policy_id` null count = 0; all dated ledger fields remain within 2017–2025.
- Tests cover ledger-path diagnostics, 2026 sealing, M50 grid next-open behavior, fail-closed D42 boundary, and nested-tier policy restoration.

`JOB79R_JOB1_TWO_LANE_PROFIT_HOLD_EXIT_AND_INDEPENDENT_TRADE_LEDGER_COMPLETE`
