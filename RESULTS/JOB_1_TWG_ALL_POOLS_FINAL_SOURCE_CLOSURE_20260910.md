# Job 1 TW-G All-Pools Final Source Closure

Status: `TW_G_ALL_POOLS_FOUNDATION_READY_FOR_GPT_FREEZE_REVIEW`

## Result

The final P1-P7 source pass regenerated the 2,194-row 2017-2025 TW-G ledger. The source certification matrix has 12 `PIT_CERTIFIED_MATERIALIZED` rows, 32 `FINAL_NA_PUBLIC_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE` rows, and 25 `FINAL_NA_FORMULA_OR_DENOMINATOR_NOT_FROZEN` rows. No source is left in a provisional round state.

P2.6 is newly materialized from 170 official CBC Interbank Overnight Call-loan history pages. Its raw page aggregate SHA-256 is `2fea4d543dbdd92436fcfed8c8bf088908442006b93f2b12e8b36a52169f0025`; the frozen transform is `0.60*(rate-Median60)+0.40*Delta5`, eligible on the next Taiwan tradable open.

## Coverage And State

| Pool | Mean valid-weight coverage | Operational dates |
| --- | ---: | ---: |
| P1 | 0.00% | 0 |
| P2 | 28.59% | 333 |
| P3 | 59.36% | 1,942 |
| P4 | 33.02% | 0 |
| P5 | 0.00% | 0 |
| P6 | 0.00% | 0 |
| P7 | 0.00% | 0 |

Formal state counts: Green 890, Yellow 804, Orange 248, Red 0, and warm-up NA 252. The daily ledger canonical SHA-256 is `6f46236dffe55570c56e1056d5ffdad893e056aa5369b44e070334c1704af14e`.

## Final Closures

- P2.5: the official TWSE MI_MARGN route returned 72 valid responses and then HTTP 403 for 2,122 of 2,194 dated requests. Partial data was not used.
- P3.8: the official TWSE T86 route was verified, but a complete same-scope daily foreign-flow and turnover extract was not obtainable. Monthly turnover was rejected as a substitute.
- P7.9: official MI_QFIIS endpoint variants were not directly obtainable. No reconstructed crowding proxy was accepted.

The complete route ledger is `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/source_attempt_ledger.csv`. The complete final matrix is `final_irreducible_na_matrix.csv` in the same directory.

## Boundary

This is a GPT freeze-review package only. It does not approve G-conditioned alpha work, Monster50 tuning, Rapid20, Job 2, allocation/NAV work, or use of 2026 outcomes.
