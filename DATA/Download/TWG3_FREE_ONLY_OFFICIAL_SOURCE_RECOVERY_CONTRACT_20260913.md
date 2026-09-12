# TW_G3 FREE-ONLY Official Source Recovery Contract v0.1

Status: GPT-approved dispatch input
Date: 2026-09-13
Scope: Job1 TW-G3 free official source recovery only

## Identity
This task follows JOB39/JOB40. TW_G3 remains the existing tuned 69-slot TW-G architecture. This task does not reopen paid-source feasibility, does not purchase data, and does not redesign or retune G.

Canonical authorities on main:
- `RESULTS/JOB39_TWG3_SOURCE_FAMILY_EXHAUSTION_20260913.json`
- `RESULTS/JOB40_TWSE_OFFICIAL_MINIMUM_BUNDLE_FEASIBILITY_20260913.md`
- `MODEL/TW_G/TW_G3_INTEGRITY_REPAIR_CONTRACT.md`
- `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv`
- `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`

## User decision: FREE-ONLY
The user has explicitly rejected paid data for this recovery path.

Hard financial rule:
- total acquisition spend = NT$0;
- do not purchase, subscribe, request paid trials, accept quotes, register paid accounts, or send the JOB40 inquiry;
- do not recommend reopening the paid TWSE/TPEx bundle inside this task.

## Objective
Perform one final source-family-first discovery pass for genuinely new FREE OFFICIAL routes capable of supplying unresolved TW_G3 2017-2025 source/PIT history. If a new qualifying free official route is found, carry it through validation, acquisition, normalization, PIT certification, fan-out to every legitimate consumer in that source family, replay, and durable closure in the same task. Do not stop at merely finding a URL.

If no qualifying new free official route exists for a family, close that family durably and do not repeat the same search in later work absent a recorded reopen condition.

## Anti-repeat rule
JOB39 source-family exhaustion evidence is the baseline. Do not re-search endpoints/files/routes already exhausted there merely because a different sensor depends on them.

A family may be reopened only for one of these reasons:
1. a genuinely new official free bulk/open-data/API/archive endpoint or file not assessed by JOB39/JOB40;
2. a newly released official historical archive/version that changes 2017-2025 availability;
3. newly supplied official evidence/artifacts from the user;
4. explicit future user authorization to reopen a paid or otherwise excluded route.

When a family is searched, enumerate all its unresolved/short-history TW_G3 consumers first and perform discovery/acquisition/parse/fan-out once for the whole family. No sensor-by-sensor A/B/C repetition.

## Required family handling
At minimum revisit only to the extent allowed by the reopen rule:

### TWSE / TPEx
Priority family. Search for new free official routes outside the already-blocked historical MI_INDEX/T86 endpoint path and outside paid Data E-Shop products. Candidate route classes may include official open-data portals, bulk downloads, downloadable historical archives, public APIs, static historical files, or official cross-linked datasets hosted by TWSE/TPEx or another Taiwan government body with authoritative provenance.

If a qualifying route exists, jointly evaluate/fan out all legitimate TWSE/TPEx consumers: P1.1-P1.16, P2.5, P3.1, P3.8, P7.1, P7.3, P7.4, P7.5, P7.7, P7.9 and the applicable TWSE/TPEx-side input of P7.6. Net out retained cache/current valid intervals first.

Do not bypass Anti-DDoS/anti-bot controls. Do not use mirrors, unofficial datasets, browser-challenge circumvention, or paid E-Shop products.

### TAIFEX
Only reopen if a genuinely new free official historical foreign-institution TX positioning/OI route or other frozen-semantic source is found. Existing Put/Call OI sidecar is not P3.9 original semantics.

### MOPS / XBRL / company filings
Only search for new free official bulk/archive/API methods that can establish contemporaneous filing timestamps, PIT universe, taxonomy and fact provenance across 2017-2025 once for all filing consumers. Do not repeat previously exhausted per-company/per-sensor searches.

### MOEA / MOF, FSC, CBC, DGBAS
Search only for previously unassessed free official archives/bulk files/APIs capable of closing the recorded source/PIT gaps. Process each provider family once and reuse one normalized source layer across all consumers.

### US public-source families
Only reopen where JOB39 recorded a gap and there is a genuinely new free official route/version not already assessed. P4.4b still requires historical SEP/dot original semantics; the prior US2Y-minus-target series remains sidecar only.

### Commercial/structured original-semantic gaps
P5.2 analyst revisions, P5.4 company guidance/orders, P5.6 semiconductor utilization/demand and equivalent commercial-only gaps remain `COMMERCIAL_REQUIRED` unless a genuinely new free official original-semantic structured source is discovered. Do not repeatedly search generic web/free mirrors for substitutes.

## Qualification rules for a new route
A route is usable only if all applicable conditions pass:
- official authoritative provenance;
- free access under this task;
- reproducible retrieval without bypassing controls;
- fields preserve the frozen original sensor semantics;
- sufficient date coverage or a clearly bounded valid interval;
- PIT/release timing can be certified;
- raw artifacts/hash/provenance can be retained inside repo policy;
- any derived reconstruction preserves the frozen denominator/universe/taxonomy/timing contract.

If any condition fails, do not promote the route into an original slot.

## Execution behavior when a route qualifies
For the source family in the same work unit:
1. inventory every affected original slot/approved sidecar/short-history backfill;
2. reuse current raw/cache before network acquisition;
3. acquire the full needed 2017-2025 family history as far as the official free route permits;
4. retain raw data with provenance/hash;
5. normalize once into reusable source tables;
6. fan out every legitimate consumer;
7. update valid intervals and semantic/source-PIT evidence;
8. run focused PIT/source/materialization tests;
9. run required terminal replay if canonical outputs change;
10. emit one durable family closure record.

## Closure states
Use explicit family-level terminal states, including at minimum:
- `FREE_ROUTE_RECOVERED`
- `EXHAUSTED_NO_NEW_FREE_ROUTE`
- `BLOCKED_EXTERNAL_FREE_ROUTE`
- `COMMERCIAL_REQUIRED`
- `IRREDUCIBLE`

Each closure must include route(s) assessed, consumers, artifacts/hashes, exact valid intervals, unresolved gaps, reason, and a precise reopen_condition.

`EXHAUSTED_NO_NEW_FREE_ROUTE` means later executors must not search the same family again merely because another sensor remains NA.

## Boundaries
- NT$0 only. No paid data, quote, subscription, checkout, account purchase, or trial requiring payment.
- Do not send the JOB40 inquiry draft.
- Do not bypass anti-bot/Anti-DDoS controls.
- Official free sources only for canonical recovery; unofficial mirrors may not become source truth.
- Preserve all 69 original slots, weights, pool budgets, formulas, thresholds and G engine behavior.
- Preserve JOB38 semantic decisions: only P2.3/P6.7 approved proxy inheritance; sidecar/semantic-break replacements remain fail-closed unless original semantics are recovered.
- Do not intentionally modify `CODE/tw_g/engine.py`.
- No 2026 outcomes or downstream PnL/performance in source selection or closure decisions.
- No Job2, Monster50/Rapid20 alpha changes, allocation, sizing, NAV, optimization, release, or performance work.
- Do not reclassify missing history as structural merely to improve coverage.

## Acceptance
- JOB39/JOB40 evidence is reused rather than repeated.
- Every source family actually reopened satisfies a recorded reopen reason and is handled source-family-first.
- No same-provider A/B/C sensor-by-sensor repeated discovery/acquisition/parsing occurs.
- Any newly discovered qualifying free official route is taken through acquisition, PIT certification and all legitimate family consumers in the same task, not left as a future research note.
- Families with no new free route receive durable `EXHAUSTED_NO_NEW_FREE_ROUTE` or other precise terminal closure and reopen condition.
- Updated TW_G3 artifacts, if any, preserve exact semantics and valid intervals and keep missing data as NA.
- Frozen G engine/weights show zero intentional drift.
- Applicable focused tests, terminal replay, workspace hygiene and Rule Audit pass or report only precise external blockers.
- Push terminal checkpoint to main and publish terminal dispatch ACK.

Completion:
`JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_COMPLETE | JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_BLOCKED | JOB41_TWG3_FREE_ONLY_OFFICIAL_SOURCE_RECOVERY_FAILED`
