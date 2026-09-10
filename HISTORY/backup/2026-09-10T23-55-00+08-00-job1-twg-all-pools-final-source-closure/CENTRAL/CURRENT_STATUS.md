# Current Status

Status: `TW_G_SOURCE_MATERIALIZATION_R2_READY_FOR_GPT_REVIEW`

## Execution Result

TW-G source materialization round 2 completed. The deterministic 2017-2025 ledger contains 2,194 Taiwan decision dates. P3 reaches 65% valid-weight coverage and is operational on 1,942 dates from 2018-01-10 through 2025-12-31.

Formal state counts are Green 976, Yellow 749, Orange 217, Red 0, and 252 warm-up `NA`. P4.3 is exactly `0.70*LevelPct(DFII10)+0.30*V20Pct(DFII10)`. Two complete runs produced identical hashes.

## Materialized Sources

Newly materialized: P3.1 TAIEX realized volatility, P3.2 CBOE VIX, P3.4 Nasdaq SOX, P3.5 Nasdaq Composite, P3.6 CBC NTD/USD, P3.7 FRED DEXJPUS, and P4.3 DFII10. Existing P2.1, P2.2, P4.2, and P4.5 remain preserved.

## Review Boundary

- The historical source/coverage gate is ready for GPT review; this is not automatic approval to condition Job 1 alpha on G.
- P1, P3.8, P7.1, and attempted Tier 2 gaps remain fail-closed with sensor-specific reasons in the source attempt and failure ledgers.
- No Monster50 D23/Select tuning, Rapid20 research, Job 2, allocation/sizing/NAV, or 2026 outcome work was performed.
- Run One remained read only. STOP for GPT review.
