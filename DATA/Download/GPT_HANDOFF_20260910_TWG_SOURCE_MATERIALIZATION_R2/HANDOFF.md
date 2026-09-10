# TW-G Source Materialization Round 2 — Consolidated Handoff

Status: `GPT_CONSOLIDATED_INGRESS_FOR_CODEX`

Purpose: unblock `JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19` by materializing the exact public/official source routes already researched by GPT. This is source/data engineering only, not G redesign or threshold tuning.

## Prior execution state
- TW-G engine/state logic is already implemented and tested.
- 2,194 decision dates exist for 2017-01-03 through 2025-12-31.
- Current formal state/cap is all NA because only P2.1/P2.2/P4.2/P4.5 are materialized; maximum pool coverage P2=30%, P4=25%.
- Preserve all existing deterministic/PIT/leakage guards.

## Canonical formula closure to materialize
P4.3 US 10Y real yield new GPT closure candidate:
`Risk = 0.70 * LevelPct(DFII10) + 0.30 * V20Pct(DFII10)`
where V20 = DFII10_t - DFII10_(t-20 US observations); level and V20 use separate existing daily PIT percentile distributions. Earliest use: next Taiwan tradable open. Canonicalize explicitly as a new closure decision; do not claim recovered legacy authority.

## Priority exact-source materialization
### Tier 1 — must attempt first
1. P1 market structure: TWSE official historical daily market/MI_INDEX family + TPEx historical daily close where required; combine with PIT trading-presence/listing/termination chain. Target P1.1/.2/.3/.4/.5/.7/.8/.9/.10/.11/.15/.16. P1.6 and P1.12-.14 stay NA.
2. P3.1 Taiwan realized vol from accepted Taiwan OHLCV.
3. P3.2 CBOE VIX historical data.
4. P3.4 Nasdaq SOX official index history.
5. P3.5 Nasdaq Composite COMP official index history.
6. P3.6 CBC NTD/USD interbank closing-rate history.
7. P3.7 Fed/FRED DEXJPUS H.10.
8. P3.8 TWSE T86 foreign net buy/sell + same-scope market turnover.
9. P4.3 DFII10 from existing repo FRED panel using frozen 70/30 formula.
10. P7.1 TWSE BWIBBU P/E/P/B history; strong PIT behavior stated by TWSE.

### Tier 2 — attempt after Tier 1
- P2.5 TWSE margin history.
- P4.1 Core CPI/Core PCE first-release via ALFRED vintages.
- P4.8 NFCI only with defensible publication/revision/vintage handling.
- P5.5 MOEA export orders release-time history.
- P6.1 industrial production; P6.2 exports; P6.3 retail sales; P6.4 unemployment; P6.5 payroll/wage from official Taiwan releases.
- P5.1 monthly revenue only if company-level PIT release/universe can be materialized without static historical backfill.
- P7.5 only with same-convention market-cap denominator; P7.7 only with valid listing/trading chain.

## Explicitly stay NA / deferred
- P2.3; P3.9; P4.4b; P5.2/.4/.6/.9; P6.6-.8; P7.6/.10.
- P2.6, P2.7, P7.2, P7.9 remain NA until exact series selection is unambiguous.
- P7.3/P7.4 remain conditional; do not count coverage merely because listing/industry candidate inputs exist. Industry-event official closure remains incomplete in some years.

## PIT rules
- Taiwan exchange EOD T -> earliest next Taiwan tradable open.
- US market/index close -> latest completed US session known before Taiwan cutoff; conservative next Taiwan tradable open.
- Fed H.10/FRED daily market-derived -> next Taiwan session, preserve series identity/revision notes.
- Slow macro -> actual release timestamp; if only release date is defensible, next Taiwan tradable session.
- ALFRED -> decision-time vintage only.
- Missing/timing uncertain -> NA, never zero/favorable fill/current-history backfill.

## Required execution
1. Phase 0 consume this entire Download package before substantive work; archive ingress per governance and empty Download.
2. Backup affected surfaces.
3. Acquire actual 2017-2025 raw bytes locally from the listed official/public routes; store provider/series/path identity, raw/extract hashes, schema/units, valid intervals, available-at and revision/vintage notes.
4. Implement/reuse source adapters with TDD. Do not redesign G.
5. Re-run the existing 2,194-date TW-G foundation using newly certified sources.
6. Report actual per-pool/per-year/date-level coverage and formal state counts. No source-existence proxy may count as coverage.
7. Deterministic replay, focused tests, full suite, git diff check, final Rule Audit, push and STOP for GPT review.

## Acceptance
Success does NOT require every sensor. Success requires:
- exact-source package materially increases operational coverage;
- at least one core pool P1/P2/P3 reaches >=40% on a meaningful historical interval, with priority target P1/P3 >=60% where source extraction supports it;
- formal G states are no longer universally NA on the operational interval;
- no PIT leakage/source substitution;
- P4.3 is either correctly materialized under the 70/30 closure or explicitly fail-closed with evidence;
- all remaining gaps are sensor-specific and explicit.

If official endpoints block automated historical acquisition, record exact blocker/route and continue with independent sources; do not abort the whole job after the first source failure.

Hard boundaries: no G threshold/cap optimization, no Monster50 D23/Select tuning, no Rapid20, no Job2, no 2026 strategy outcomes.
