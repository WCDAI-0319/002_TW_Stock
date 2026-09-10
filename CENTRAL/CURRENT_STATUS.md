# Current Status

Status: `TW_G_ALL_POOLS_FOUNDATION_READY_FOR_GPT_FREEZE_REVIEW`

## Execution Result

The final one-pass P1-P7 source closure completed. The deterministic 2017-2025 ledger contains 2,194 Taiwan decision dates. Twelve sensors are materialized, and every other sensor has a precise final NA classification. P3 reaches 65% valid-weight coverage and is operational on 1,942 dates from 2018-01-10 through 2025-12-31; P2 is operational on 333 dates after the new P2.6 warm-up.

Formal state counts are Green 890, Yellow 804, Orange 248, Red 0, and 252 warm-up `NA`. P4.3 remains exactly `0.70*LevelPct(DFII10)+0.30*V20Pct(DFII10)`. P2.6 is CBC Interbank Overnight Call-loan Rate with the frozen `0.60*(rate-Median60)+0.40*Delta5` transform.

## Materialized Sources

Newly materialized in the final closure: P2.6 CBC Interbank Overnight Call-loan Rate. Previously materialized P3.1, P3.2, P3.4-P3.7, P4.3, P2.1, P2.2, P4.2, and P4.5 remain preserved.

## Review Boundary

- The historical source/coverage gate is ready for GPT freeze review; this is not automatic approval to condition Job 1 alpha on G.
- The final matrix records 12 `PIT_CERTIFIED_MATERIALIZED`, 32 `FINAL_NA_PUBLIC_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE`, and 25 `FINAL_NA_FORMULA_OR_DENOMINATOR_NOT_FROZEN` rows. P2.5, P3.8, and P7.9 have route-specific final evidence; no proxy was substituted.
- No Monster50 D23/Select tuning, Rapid20 research, Job 2, allocation/sizing/NAV, or 2026 outcome work was performed.
- Run One remained read only. STOP for GPT review.
