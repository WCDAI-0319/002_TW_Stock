# TW_G3 Source-Family Exhaustive Recovery Contract v0.1

Status: GPT-approved dispatch input
Date: 2026-09-13
Scope: Job1 TW-G3 source/PIT completion only

## Identity
This task continues from completed JOB38. TW_G3 remains the existing tuned 69-slot TW-G architecture with integrity repair. No model redesign, retuning, Core reduction, Stage Engine, or semantic substitution is authorized.

Canonical semantic authority on main:
- `MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md`
- `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`
- `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`

## Hard execution rule: source-family first
Recovery must be organized by source/provider family, never sensor-by-sensor.

Before acquiring or re-parsing a source family, enumerate every TW-G3 original slot, approved proxy, sidecar series, and historical backfill that can legitimately consume that family. Within the same bounded family work unit:
1. inspect retained raw/cache and prior provenance first;
2. determine the complete required 2017-2025 date/endpoint/field inventory for all consumers;
3. acquire the missing family data in one coordinated pass as far as the provider permits;
4. parse/normalize reusable source tables once;
5. fan out all legitimate sensor materializations from those normalized tables;
6. run focused family-level PIT/source tests;
7. write a source-family exhaustion record before moving to another family.

Do not repeat discovery, download, parsing, or historical reconstruction separately for sensor A, then sensor B, then sensor C when they share a source family. Retrying inside the same active family work unit is allowed when needed for correctness/provider behavior; reopening a closed family later is not allowed unless there is a new official endpoint/file/version, newly supplied evidence, or explicit user authorization.

## Source-family exhaustion record
Each family must end with a durable machine-readable closure row/object containing at least:
- family_id / provider
- endpoints/files actually inspected
- retained raw/cache reused
- acquired artifacts and hashes
- date coverage and missing intervals
- all TW-G3 consumer sensor_ids considered
- materialized/backfilled sensors
- sidecar-only consumers
- unsupported/invalid consumers and exact reason
- PIT/release-clock certification result
- blocker evidence if any
- closure_state
- reopen_condition

Allowed closure states:
- `EXHAUSTED_SUCCESS`
- `EXHAUSTED_NO_VALID_SOURCE`
- `COMMERCIAL_REQUIRED`
- `IRREDUCIBLE`
- `BLOCKED_EXTERNAL_UNRESOLVED`

A closed family is authoritative evidence against later redundant source research. Future execution must reuse its retained artifacts/closure record first.

## Required family work units
The executor must derive the exact consumer list from the current 69-slot manifest and code, but at minimum cover these families and cross-pool consumers in one unit each:

### TWSE / TPEx market, universe, valuation, foreign-flow, margin, listing family
Jointly cover all legitimate consumers including P1 breadth/leadership/concentration/limit-down families, P2.5 historical margin backfill, P3.8 foreign spot flow, P7.1/P7.3/P7.4/P7.5/P7.7/P7.9, and the warrant-side input of P7.6 where applicable. Reuse retained `MI_INDEX`, `T86`, `MI_MARGN`, listing/lifecycle, market-value, price, turnover, and prior acquisition evidence before network acquisition.

The known TWSE Anti-DDoS challenge must be handled at family level: inventory every required endpoint/date hole first, make only the authorized coordinated acquisition attempt(s) within this family unit, record one consolidated blocker/evidence package if still blocked, and do not let one blocked TWSE sensor trigger repeated later attempts for other TWSE sensors.

### TAIFEX family
Jointly cover original P3.9 foreign institutional TX futures positioning/OI, P7.6 TX/TXO inputs, and retained Put/Call sidecar evidence. Do not let Put/Call OI occupy P3.9 original semantics.

### MOPS / XBRL / company-filing family
Jointly cover P5.1, P5.3, original P5.7, P5.8, and any legitimate filing-based support for P7.8 plus sidecar-only P5.9/P7.10. Build/reuse filing timestamps, PIT company universe, taxonomy/membership and financial-fact extraction once for all consumers. Do not promote sidecars into original slots without semantic authorization.

### MOEA family
Jointly cover P5.5 export orders, P6.1 industrial production, P6.3 retail sales, and one exhaustive official-source check for any original-semantic support relevant to P5.6. Electronic export orders remain sidecar unless they satisfy the already-frozen original semantic contract; no semantic weakening is authorized.

### FSC family
Jointly cover historical backfill/certification for P2.7, the valid consumer-spending component of P6.6, and P6.7. Reuse monthly banking/credit-card release calendars and raw tables across sensors.

### CBC family
Jointly cover historical backfill/certification for P2.6, P3.6, P4.6, the Taiwan 10Y component required by P7.2, and retained P6.8 bounced-check sidecar evidence. Do not treat bounced checks as original bankruptcy/business-closure semantics.

### DGBAS family
Jointly cover P4.7, P6.4 and P6.5 with one 2017-2025 release-calendar/vintage reconstruction where available.

### US public macro/rates/credit families
For FRED/ALFRED/Fed/Treasury/OFR, jointly validate and backfill all legitimate consumers before closing the provider family, including P2.1/P2.2/P2.3/P2.4 and P4.1/P4.2/P4.3/P4.4a/P4.4b/P4.5/P4.8 as applicable. Historical SEP/dot work for P4.4b must preserve original semantics; the prior US2Y-minus-target replacement remains sidecar only.

CBOE and Nasdaq/market-index providers should likewise be validated once per provider family for their complete 2017-2025 consumer set rather than revisited per sensor.

### Commercial / structured-feed semantic gaps
Handle P5.2 analyst revisions, P5.4 company guidance/orders, P5.6 semiconductor utilization/demand and any other exact original-semantic commercial/structured gap in one exhaustive research unit. Search for PIT-safe original-semantic sources once. If none is available under current public/free authorization, close with `COMMERCIAL_REQUIRED` or `IRREDUCIBLE`; do not repeatedly re-search in later jobs absent new evidence/authorization.

## Coverage and interval rule
Do not limit work to the 25 rows currently marked PENDING. The family inventory must also inspect `COMPLETE`/`PARTIAL` rows whose valid interval may be shorter than the required historical contract and decide whether the short interval is:
- legitimate formula/source warm-up or structural eligibility; or
- an acquisition/materialization gap that should be backfilled.

Never shrink coverage denominators or rewrite valid_from merely because current materialization starts late. `STRUCTURAL_NOT_ELIGIBLE` requires positive contract/evidence support; otherwise missing source history remains an acquisition/materialization gap.

## Blocker propagation
A blocker in one independent source family must not terminate the entire job immediately. Record the family blocker, continue every other independent authorized family, and aggregate unresolved family blockers at terminal review. Do not duplicate network attempts against the same blocked family from another sensor path.

## Frozen boundaries
- Preserve all 69 original slots, original weights, pool budgets and frozen G engine behavior.
- Preserve JOB38 semantic decisions, approved proxies and sidecar/fail-closed boundaries.
- No 2026 outcomes, downstream PnL or performance may influence acquisition, source choice, formula, replacement or closure classification.
- No Job2, allocation, sizing, NAV, optimization or release work.
- Do not intentionally modify `CODE/tw_g/engine.py`.
- Do not bypass anti-bot/Anti-DDoS controls or use unauthorized scraping methods.
- Codex network acquisition stays inside RUN_TWO_ROOT according to current data/workspace policy; do not use Windows Downloads as a staging lane.

## Terminal acceptance
The terminal result must include:
- a complete source-family-to-sensor map covering all 69 slots plus approved sidecars;
- one durable exhaustion record for every source family actually required;
- consolidated 2017-2025 valid intervals and exact structural vs acquisition/materialization gap classification;
- reuse of retained raw/cache wherever valid, with hashes/provenance;
- no redundant family acquisition/research performed sensor-by-sensor;
- updated TW_G3 integrity manifest/source certification outputs;
- focused family tests and terminal full replay/verification as required by current policy;
- explicit proof that frozen G engine/weights/semantic boundaries did not drift.

Task COMPLETE is allowed only after every authorized independent family has been processed to a terminal closure classification and no `BLOCKED_EXTERNAL_UNRESOLVED` family remains. If one or more families remain externally blocked after all other independent families are processed, terminal state is BLOCKED with one consolidated blocker package per family, not repeated per sensor.
