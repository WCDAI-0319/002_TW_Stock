# Job 1 Run One Rapid20 Addon Recovery Map

Status: `VERIFIED_READ_ONLY_LINEAGE__REBUILD_CANDIDATES_PENDING`

## D46 Profit Ownership

Run One `CODE/n100_replay/rapid20_profit_redesign_d46.py` defines three retained candidate branches, all downstream of fixed D32/D36 entries:

| Branch | Candidate | Rule |
| --- | --- | --- |
| Fast | `D46-FAST-T30-10BD` | +30% target, 10-session maximum hold |
| Max | `D46-MAX-T40-20BD` | +40% target, 20-session maximum hold |
| Balanced | `D46-BAL-HIT30-TRAIL12-15BD` | D5 MFE >=10%, drawdown >-10%, then +30% activation with 12% trailing giveback, 15-session maximum hold |

The historical selection among these candidates used replay metrics. They are therefore historical profit priors, not forward-selected parameters. Their mechanics are independently recoverable as downstream-only evaluation rules.

## D56 Selection Sensitivity

Run One `CENTRAL/EXECUTION_LOG.md` records: current D36 had 128 entries / 34 hits; restoring ranks R7/R8 had 132 / 35; no-D36 had 140 / 35. R7/R8 restored 2019 `5259`, but no-D36 weakened every D46 candidate. The retained decision was current D36, with R7/R8 as coverage sensitivity only.

Ownership: `BASE_SELECT_ENTRY` sensitivity. The historical exclusions are outcome-selected and cannot be copied into the Run Two proxy.

## D58 Composite Boundary

Run One `filler20_wide_quick_exit_d58.py` combines Monster50 bridge rows, Rapid20 R7/R8 restoration, and D46 replay rows. It replaces only negative weak/Filler trades when an alternative has no worse return and no longer holding period. This is result-derived, cross-lane replay logic and remains `HISTORICAL_ONLY`.

The tested quick concepts were nevertheless explicit:

| Candidate | Failure check | Failure condition |
| --- | --- | --- |
| `D58-QE-05BD-NOIGNITE` | D5 | MFE <5% or drawdown <=-8% |
| `D58-QE-10BD-MFE-LT10` | D10 | MFE <10% or drawdown <=-10% |

## D62/D63 Follow-through Lineage

Run One D62 isolates Filler20 no-follow-through as an exit overlay: D1 close below entry open; D3 MFE <4%; or their union. D63 adds a stricter conditional path: D1 close <=-3%, otherwise D3 close <0 with MFE3 <4% and MAE3 <=-5%.

The old same-day-close release is diagnostic-only. The outcome-safe Run Two reconstruction may observe the same D1/D3 prices at close and execute no earlier than the next session open. It must be evaluated as `FAILURE_EXIT / FAST_LOSS_CUT`, not Entry gating or portfolio release.

## Ownership Boundary

`D59` G/Crash and `D61` industry attribution remain downstream diagnostics. `D58`, `D63`, and `D64` composite lane/capital-release paths remain historical-only. The independent rebuild candidates are D46 profit branches and D62-style early failure exit features, using raw observed post-entry OHLCV only.
