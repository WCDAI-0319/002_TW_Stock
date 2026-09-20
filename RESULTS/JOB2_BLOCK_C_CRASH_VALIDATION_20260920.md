# Job2 Block C — frozen Crash validation

Status: `D7_STRONG_PRIOR_NOT_PROMOTED__RECOVERY_INPUT_AVAILABLE`

The frozen D7 stage/permission map was tested only against the frozen
2018-2025 Job1 independent-trade ledger (515,088 rows), using the primary
NT$1,000,000 per-year equal-notional accounting proxy.  This is not executable
portfolio NAV and uses no 2026 outcome.

| Measure | Baseline | D7 permission-only |
| --- | ---: | ---: |
| Mean yearly return | 2.1847% | 1.9407% |
| Worst yearly return | -4.4096% | -4.3662% |
| Worst proxy MDD | -4.6433% | -4.6008% |
| Independent-trade profit sum | 13,263.8560 | 11,968.4778 |
| Mean permission | 1.0000 | 0.9641 |

Six of eight years have a marginally improved proxy MDD, but D7 lowers
yearly return in seven years and worsens both 2022 return and proxy MDD. The
full profit sum falls by 1,295.3782 points. The result is an irreducible,
small safety-versus-return trade-off rather than a clear robust winner.

Accordingly D7 is **not promoted** to an active standalone Crash exposure
permission. Its source-reconstructed stage and 51 RCR-confirmed Recovery
events remain available as fixed upstream research inputs for the sequential
Recovery block. The detailed overlays, yearly comparison, and stage diagnostics
are in `DATA/derived/job2_block_c/crash_validation_20260920/`.
