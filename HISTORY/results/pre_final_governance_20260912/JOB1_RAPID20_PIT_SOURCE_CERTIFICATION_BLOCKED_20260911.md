# Job 1 Rapid20 PIT Source Certification — Blocked

Status: `RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED`

## Verified implementation boundary

- `CODE/rapid20/pit_sources.py` preserves official raw response bytes with path, SHA256, retrieval time, schema, units, and data date; separately applies independently supplied lifecycle intervals; quarantines each corporate-action event session through its next 60 observed sessions; computes the official 0050 reference-price continuity series; and emits frozen D93 candidates only when `training_end < signal_date`.
- `tests/test_rapid20_pit_sources.py` verifies the ordinary-common filter, raw-source manifest, transfer interval boundary, exact 61-session quarantine, 0050 continuity, frozen threshold/time boundary, and deterministic replay hash.
- Fresh official route probes succeeded for TWSE `MI_INDEX` and TPEx `afterTrading/otc` on 2017-01-03.  The current TPEx official pages identify `bulletin/exDailyQ` for ex-right/ex-dividend events and `bulletin/revivt` for capital-reduction resumption events.  These probes are not historical materialization evidence.
- The consumed handoff threshold table is transcribed verbatim in code, with its stated authority SHA256 `465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205`.  No threshold search or adjustment occurred.

## Certification blockers

The following required evidence is not present in the repository and was not inferred:

1. A complete 2017-2025 raw-byte cache and source manifest for every TWSE and TPEx trading session, including parsed/canonicalized OHLCV rows and integrity audit.
2. An independent, dated full-market ordinary-common lifecycle and transfer chain.  The existing Monster50 448-code industry intervals were not read or reused for Rapid20.
3. Complete TWSE and TPEx event ledgers covering ex-right/ex-dividend, capital reduction, par-value change, split/merge, and all relevant resumption events, with each event mapped to the stock's observed session.
4. Full official 0050 history plus official event-reference rows sufficient to materialize the continuity benchmark for every 20-session window.
5. Consequently, no certified 2018-2025 feature panel, annual source/candidate count, or official-versus-legacy overlap diagnostic can be emitted.  No performance, PnL, NAV, exit, D32/D36 research, or 2026 data was generated.

## Required next evidence

Deliver the four source inventories above through the approved official endpoints, then run the materializer and its source/schema/lifecycle/event/0050 audits.  The module is intentionally fail-closed until those inventories are available.  Rapid20 therefore remains `PIT_PROXY_RESEARCH_ONLY`.
