# Job2 Block C — D5/D7 reconstruction gate

Status: `PASS_SOURCE_RECONSTRUCTION__D7_GENERATED__CRASH_VALIDATION_ACTIVE`

The validated official TWSE historical route has produced an auditable D5
panel for 2,194 2017-2025 trading dates.  The D5 source/PIT conclusion is
recorded in `DATA/JOB2_BLOCK_C_CRASH_D5_SOURCE_PIT_GATE_20260920.md`.

Frozen `M10_CANDIDATE_STAGE_D6_V0` D7 formulas were replayed without changing
their pressure weights, stage boundaries, or permission map.  The resulting
ledger is `DATA/derived/job2_block_c/d7_rebuild_20260920/d7_stage_2017_2025.csv`:

| D7 result | Rows |
| --- | ---: |
| `NORMAL` | 1,806 |
| `LOCAL_SHOCK` | 139 |
| `BROAD_STRESS` | 85 |
| `EARLY_SYSTEMIC` | 58 |
| `CASCADE` | 35 |
| `CAPITULATION` | 24 |
| source/warm-up missing, permission `0.00` | 47 |

The D7 output SHA-256 is
`bf79998d7ba7a8a42fd6100225144f4ac6e7ed5cf34ffb6c4f65d6fc66d2d6ca`.
The cited D7 recurrence is fully materialized: `net_crash` and
`net_recovery` are the positive pressure difference; debt begins at
`EARLY_SYSTEMIC`; RCR confirms only when debt is repaid and recovery pressure
passes on two of the latest three valid observations.  It yields 51 confirmed
Recovery events. Missing inputs neither accrue recovery credit nor release
permission.
This is a deterministic data/source closure and generated strong-prior replay,
not an optimized Crash candidate, portfolio NAV, or performance claim.
