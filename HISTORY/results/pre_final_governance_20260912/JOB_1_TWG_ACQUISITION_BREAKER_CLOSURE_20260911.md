# Job 1 TW-G Acquisition Breaker Closure

Final state: `TW_G_ACQUISITION_BREAKER_CLOSURE_READY_FOR_GPT_FREEZE_REVIEW`

## Completed

- Replayed 2,194 Taiwan decision dates from 2017-01-03 through 2025-12-31 with deterministic replay match.
- Preserved and replayed the 108 official monthly TAIEX OHLC snapshots for P1.1-P1.5 and P1.16.
- Materialized P4.4a from the direct FRED/Board DFEDTARU package.
- Crawled 324 original DGBAS release pages and acquired 106 CPI ODS, 108 manpower ODS, and 108 earnings PDFs.
- Materialized P4.7 from 106 CPI release-page/ODS pairs. CPI observations run 2017-03 through 2025-11, use the release page PostDate, and become eligible at the next Taiwan decision session.
- Materialized P6.4 from 108 manpower release-page/ODS pairs. Unemployment observations run 2017-01 through 2025-11, use PostDate, and become eligible at the next Taiwan decision session.
- Crawled the MOF export parent archive and cached 128 linked monthly release pages.
- Recovered valid TWSE MI_MARGN temporary responses into 724 schema-valid JSON cache objects without using an incomplete panel in the model.

## Replay Result

- Materialized sensors: 23.
- Formal states: Green 683, Yellow 850, Orange 408, Red 1, warm-up NA 252.
- P4 mean valid-weight coverage: 59.17% for 2021-2025.
- P6 mean valid-weight coverage: 12.50% for 2020-2025.
- P4.7 formula: `ANNUALIZED_3M_CPI_INFLATION_MINUS_12M_CPI_INFLATION`.
- P6.4 formula: `0.60_UNEMPLOYMENT_RATE_0.40_DELTA3M`.

## Preserved Blocks

- P2.5: MI_MARGN route yielded 724 valid objects, but resumed sequential acquisition encountered HTML protection pages. No partial data was materialized.
- P3.8: T86 route probes succeeded for 2017, 2020, and 2025. A full same-scope daily panel was not cached; FMTQIK was not substituted.
- P6.1 and P6.3: documented MOEA routes returned Cloudflare HTML 403 to command-line acquisition. The industrial-production archive was browser-readable, but no local original-release cache was created.
- P6.2: MOF release pages were cached; the original trade-table attachment family remains to be fully cached and PIT-validated.
- P6.5: original DGBAS earnings package is cached, but employment-growth period and RealWageGrowth deflation timing are not frozen.

## Boundary

No threshold or cap tuning, no proxy substitution, no Alpha/outcome inputs, no 2026 outcomes, and no Monster50/Rapid20/Job 2 work occurred.
