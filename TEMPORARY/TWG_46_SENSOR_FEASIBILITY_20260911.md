status: FEASIBLE
scope: JOB1-TWG-46-SENSOR-MATERIALIZATION-CLOSURE-20260911-34
checked_at: 2026-09-11
main_base_commit: f5299998c05fab07d351011cc44867e6bb7ff474

# TW-G 46-sensor pre-dispatch feasibility

Authority: `HISTORY/ingress/JOB1-TWG-FINAL-G-CLOSURE-20260911-24/HANDOFF.md` plus current Job1 status/source-attempt evidence. This feasibility is coordinator work and is complete before READY.

## Verdict
FEASIBLE. All 46 pending frozen contracts map to public/official reproducible source families or already-acquired official release caches. The remaining problem is acquisition/parser implementation and bulk historical materialization, not absence of a source contract. No executor Phase-0 feasibility work is required.

## Source-family closure map

1. TWSE/TPEx daily market, PIT universe, mcap, valuation, flow, margin, foreign holdings — P1.6-P1.15 as applicable; P2.5; P3.8; P7.1/P7.3/P7.4/P7.5/P7.7/P7.9; P7.6R component B. Official historical CSV/query pages exist for MI_INDEX, TPEx daily quotes/market value/PE-PB, BWIBBU, T86, MI_MARGN, MI_QFIIS. Existing dated listing/type/industry chain supplies PIT universe semantics. Verdict FEASIBLE.
2. Federal Reserve ALFRED/FRED vintages — P2.4, P3.10 US2Y component, P4.1, P4.8, P4.4bR. ALFRED provides vintage observations; FRED provides DGS2/DFEDTARU. Earliest-vintage/next-TW-session timing is frozen. Verdict FEASIBLE.
3. OFR Financial Stress Index — P2.3R. Official OFR FSI exposes Download all data, includes Funding category, daily history since 2000, two-business-day publication lag. Verdict FEASIBLE.
4. TAIFEX — P3.9R and P7.6R component A. Official Put/Call Ratio exposes Put OI/Call OI and historical TX/TXO data-download routes. Verdict FEASIBLE.
5. MOPS/XBRL + monthly revenue — P5.1/P5.3/P5.8/P7.8 and P5.2R/P5.7R/P5.9R/P7.10R. MOPS exposes monthly revenue, XBRL single-company and bulk document download; IFRS/XBRL coverage predates 2017. Actual filing/publication timestamp is used where available; frozen conservative fallback applies only where authorized. Verdict FEASIBLE.
6. MOEA archives — P5.5/P6.1/P6.3/P5.6R. Industrial-production historical monthly pages expose downloadable tables; export-order and retail-statistics routes/attachments are official and frozen in Job24. Verdict FEASIBLE.
7. MOF trade monthly archive — P6.2. Official monthly import/export archive enumerates years/months and Job24 records 128 release pages already cached. Verdict FEASIBLE.
8. NDC PMI/NMI — P5.4R and P6.6R NMI component. Historical 2017 release pages expose PMI/NMI historical ODS/XLSX attachments and publication dates. Verdict FEASIBLE.
9. FSC/Banking Bureau — P2.7, P6.6R card-spend component, P6.7R. Official Financial Indicators PDFs contain Domestic Banks statistics; official credit-card query supports historical date ranges and fields including monthly card sales and delinquency ratio. Verdict FEASIBLE.
10. DGBAS earnings — P6.5. Job24 records 108 official earnings releases/PDFs already acquired; CPI as-of logic is frozen. Verdict FEASIBLE.
11. CBC — P7.2 and P6.8R. Official government-bond yield/statistics route plus monthly bounced-check releases/attachments with publication dates. Verdict FEASIBLE.
12. Existing market/FX/index caches — P3.10 non-US2Y components and all dependencies already represented by the 23 certified foundation or existing official source adapters; no new conceptual source gap. Verdict FEASIBLE.

## Executor-capability check

- Codex/local executor already runs Python/PowerShell, HTTP acquisition, archive parsing, hash/provenance generation, tests, and deterministic replay in this repo.
- Current `CODE/tw_g` materializer is offline-first; this job must implement/reuse the missing acquisition adapters rather than pretending parser presence equals acquisition capability.
- Pre-existing gitignored `DATA/raw/**` cannot be inspected remotely, but completion does not depend on assuming those caches exist: missing official payloads are authorized to be acquired in-job from the verified families above; existing valid caches should be reused after local inventory.
- Job24 permits explicitly certified partial valid intervals when a historical subperiod cannot be obtained, with date-level NA reducing coverage; it does not permit permanent conceptual blanks.

## Acceptance reachability

Reachable under frozen boundaries: preserve 23 certified sensors, acquire/materialize all 33 ORIGINAL + 13 named REPLACEMENT_V1 contracts, certify source/available_at/hash/valid intervals, rebuild the 2,194-date 2017-2025 ledger, replay deterministically, run full tests/audits, and stop before 2026/Job2. Missing adapters or bulk download volume are implementation work, not a feasibility blocker.

Hard rule for dispatch: do not reopen formulas/replacements/weights/thresholds/caps/engine; do not return a new feasibility blocker merely because an adapter is not yet written. A genuine blocker requires an official family to be unreachable or semantics impossible under Job24 after attempted implementation and cache reuse.