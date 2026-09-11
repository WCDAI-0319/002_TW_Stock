# GPT Handoff — Job 1 Data / Source Closure

Task target: `JOB1-DATA-SOURCE-CLOSURE-20260911-27`

Purpose: close the remaining Job 1 data/source gaps **and preserve all high-value research artifacts produced during the recent Job 1 analysis** in one deterministic package. Do not split this into incremental source-search rounds. Do not treat contract-only/source-ready/formula-ready or description-only states as completion.

## 0. Authority / current truth

Read first:
- `CENTRAL/CURRENT_STATUS.md`
- root `HANDOFF.md`
- `RESULTS/GOV_STATUS_RECONCILIATION_20260911.md`
- all relevant `HISTORY/ingress/**` Job 1 handoffs from the current research sequence, especially Jobs 19–26;
- `RESULTS/JOB_1_TWG_FINAL_G_CLOSURE_20260911.md`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/sensor_source_certification_matrix.csv`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/source_manifest.json`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/coverage_summary_by_pool_year.csv`
- `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`
- `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_RULE_AUDIT_20260911.md`
- `HISTORY/ingress/JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25/HANDOFF.md`
- `CODE/rapid20/pit_sources.py`
- `DATA/derived/monster50_job1/**`, especially `industry_reconstruction_20260909/` and `industry_intervals_2017_2025_audit.json`.

Current verified state:
- Monster50 dated-industry gap is closed and already has real derived artifacts. Preserve them and do not rebuild unless validation proves corruption.
- TW-G has 69 conceptual sensors, but only 23 are PIT-materialized. 33 original contracts and 13 named `REPLACEMENT_V1` contracts still have contract-only/pending status.
- Rapid20 official source certification is blocked because the four complete official inventories were not materialized: TWSE/TPEx OHLCV, independent lifecycle/transfer, full discontinuity-event ledgers, and 0050 continuity inputs.
- Rapid20 source semantics and frozen thresholds are already specified and partially implemented; do not re-research or retune them.
- Important manually organized Monster50 research artifacts already exist in repo, including `listing_initial_industry_2017_2025_compact.csv`, `listing_initial_industry_2017_2025_audit.csv`, `tpex_termination_2017_2025_compact.csv`, `industry_change_events_2017_2025_audited_compact.csv`, `industry_change_event_coverage_audit_2017_2025.csv`, `industry_anchor_2025_immutable_compact.csv`, and related source-pack files. These are examples of the class of artifacts that must never be lost or reduced to prose only.

## 1. Phase 0 / backup / no false completion

1. Pull `main` fast-forward only and preflight the exact READY pair.
2. Consume this single Download handoff, archive it under the task id, and verify `DATA/Download/` empty before substantive work.
3. Run the repository backup workflow before mutating model/data/governance/preflight surfaces.
4. Preserve Run One as read-only.
5. No 2026 market/outcome data, no alpha/PnL/NAV work, no allocation/sizing, no Job 2, no threshold/cap tuning.
6. A task may end only as:
   - `JOB1_DATA_SOURCE_CLOSURE_COMPLETE`
   - `JOB1_DATA_SOURCE_CLOSURE_BLOCKED`
7. `COMPLETE` is forbidden if any G sensor remains contract-only/pending, Rapid20 lacks a certified official 2017-2025 panel, or any high-value research artifact identified by Workstream E is missing without an explicit recoverability/blocker disposition.

## 2. Workstream E — Research Artifact Preservation Sweep (run before A/B, finalize after A/B)

This workstream exists to prevent loss of research progress that may currently live only in chat-derived handoffs, narrative reports, or transient intermediate files.

### E1. Build a complete Job 1 research-artifact inventory
Scan and cross-reference:
- all relevant `HISTORY/ingress/**` handoffs from the active Job 1 research sequence;
- `RESULTS/**` referenced by those handoffs;
- `DATA/derived/**` Job 1 outputs;
- `MODEL/**` current definitions/contracts;
- `CODE/**` implementations created from research;
- current canonical status/handoff documents.

Create a durable inventory table, preferably `DATA/derived/job1_research_artifact_inventory_20260911.csv`, with at least:
- `artifact_id`
- `research_area` (`Monster50`, `TW-G`, `Rapid20`, governance/source research)
- `artifact_description`
- `origin_job_or_handoff`
- `expected_artifact_type` (`DATA_TABLE`, `SOURCE_MAP`, `THRESHOLD_TABLE`, `MAPPING`, `EVENT_LEDGER`, `AUDIT`, `CODE`, `CONTRACT`, `RESULT_SUMMARY`)
- `repo_path`
- `sha256_or_blob_sha`
- `preservation_status`
- `authority_status`
- `superseded_by`
- `reconstruction_possible`
- `notes`.

Allowed preservation statuses:
- `PRESERVED_DATA`
- `PRESERVED_CODE`
- `PRESERVED_CONTRACT`
- `PRESERVED_RESULT`
- `SUPERSEDED_WITH_LINEAGE`
- `MISSING_RECONSTRUCTABLE`
- `MISSING_UNRECOVERABLE`.

Do **not** use `PRESERVED_DOC_ONLY` as sufficient for any artifact whose substance is tabular/mapping/source-evidence/numeric data.

### E2. Mandatory high-value artifact classes
At minimum verify and preserve repo equivalents for:

**Monster50 industry reconstruction**
- initial-listing industry table and audit;
- TPEx termination table;
- listing/delisting/transfer/event-chain tables;
- 2025 immutable industry anchor;
- industry change event table + coverage audit;
- residual tables/chains;
- final dated industry intervals + audit + failures;
- source/evidence pack and code-name map.

Known examples already present and to be protected:
- `DATA/derived/monster50_job1/industry_reconstruction_20260909/listing_initial_industry_2017_2025_compact.csv`
- `.../listing_initial_industry_2017_2025_audit.csv`
- `.../tpex_termination_2017_2025_compact.csv`
- `.../industry_change_events_2017_2025_audited_compact.csv`
- `.../industry_change_event_coverage_audit_2017_2025.csv`
- `.../industry_anchor_2025_immutable_compact.csv`
- `DATA/derived/monster50_job1/industry_residual_v2_2017_2025.csv`
- `DATA/derived/monster50_job1/industry_intervals_2017_2025.csv`
- `DATA/derived/monster50_job1/industry_intervals_2017_2025_audit.json`.

**TW-G research**
- 69-sensor source/certification matrix;
- 23 existing materialized sensor panels/observations;
- all 33 original pending contracts and 13 named replacement definitions;
- source-attempt ledger;
- source manifest;
- exact source route/evidence mapping;
- formula IDs / lineage IDs / contract evidence hashes;
- pool/year coverage tables;
- deterministic replay artifacts;
- any source research tables extracted from archived handoffs that contain unique structured facts not otherwise represented.

**Rapid20 research**
- frozen 2018–2025 threshold table as a standalone durable data artifact, not only embedded in code/handoff;
- proof SHA256 and training_start/training_end chain;
- official source-route/source-family map;
- ordinary-common universe/lifecycle source specification;
- corporate-action source-family map and exact `e..e+60` semantics;
- 0050 continuity source/reference convention;
- any manually curated source/evidence tables from the archived Job25 handoff;
- prior legacy/proxy research outputs with explicit `legacy/proxy` authority labeling, not silently mixed with official-certified outputs.

### E3. Recover missing high-value artifacts
For every `MISSING_RECONSTRUCTABLE` item:
- reconstruct it from existing archived handoffs, committed code/constants, source manifests, or already committed derived outputs;
- store it under an appropriate durable `DATA/derived/**`, `MODEL/**`, or `RESULTS/**` path;
- preserve lineage back to the source handoff/job and hashes;
- do not invent rows/values that are not recoverable.

If a high-value artifact is known from the research record but cannot be reconstructed from repo/handoff evidence, mark `MISSING_UNRECOVERABLE`, identify exactly what is missing, why it matters, and force overall `JOB1_DATA_SOURCE_CLOSURE_BLOCKED`.

### E4. No silent deletion / supersession
- Do not delete or replace a unique research artifact merely because a newer consolidated artifact exists.
- If superseded, preserve explicit mapping from old artifact to new authority.
- Transient logs can be archived/cleaned only if they contain no unique research facts.
- Any artifact used to justify a model/source decision must have a durable repo referent.

### E5. Final artifact-preservation outputs
Produce:
- `DATA/derived/job1_research_artifact_inventory_20260911.csv`
- `RESULTS/JOB1_RESEARCH_ARTIFACT_PRESERVATION_20260911.md`

The result must report counts by preservation status and list every missing/unrecoverable item explicitly.

## 3. Workstream A — TW-G 46-panel materialization

Use the current 69-row sensor matrix and archived Job24 handoff as the frozen source/formula authority.

### A1. Preserve the 23 already materialized sensors
- Do not change formulas, pool weights, source lineage, thresholds, caps, percentile windows, or engine semantics.
- Revalidate hashes/lineage and keep them deterministic.

### A2. Materialize all 46 currently pending sensors
For every pending sensor:
- acquire the actual 2017-2025 PIT-safe historical source panel from the frozen official/public route;
- preserve raw/source evidence with hash, schema, units, retrieval/source identity, observation date and `available_at` timing;
- materialize date-level values under the frozen formula;
- preserve exact `REPLACEMENT_V1` lineage where applicable;
- no future/current-value backfill across historical dates.

Terminal per-sensor status at COMPLETE may be only:
- `PIT_CERTIFIED_MATERIALIZED`
- `PIT_CERTIFIED_REPLACEMENT_MATERIALIZED`.

Forbidden at COMPLETE:
- pending acquisition
- contract-only
- source-ready/formula-ready
- permanent conceptual NA.

### A3. Rebuild G outputs
Rebuild observations, source manifest, certification matrix, source-attempt ledger, date/pool/year coverage, and the 2017–2025 G ledger. Report all state counts/routes and deterministic hashes. Do not tune thresholds/caps/engine.

Acceptance for A:
- 69/69 sensors have real historical PIT panels;
- zero contract-only sensors;
- all source/evidence lineage reproducible;
- date-level NA reasons explicit and auditable.

## 4. Workstream B — Rapid20 official source closure

Use `HISTORY/ingress/JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25/HANDOFF.md` as frozen specification.

### B1. Official 2017–2025 market cache
Materialize reproducible official TWSE + TPEx OHLCV inventories for all required sessions. Preserve raw bytes or durable compressed cache, route/date/hash/schema/units, canonicalized rows and integrity audits. URL descriptions or route probes alone do not count.

### B2. Independent lifecycle / transfer chain
Build full-market dated ordinary-common-equity intervals; exclude ETF/ETN/warrant/preferred/TDR/fund/CB/non-common; reconcile TPEx↔TWSE transfers; no duplicate code/date; do not reuse Monster50's 448-code set as full universe.

### B3. Complete corporate-action discontinuity ledgers
Materialize both-market ex-right/ex-dividend, capital reduction/resumption, par-value changes, split/merge and other required price-scale discontinuity/resumption events. Map to observed sessions. Quarantine `e..e+60`; first clean row `e+61`.

### B4. 0050 continuity benchmark
Materialize official 0050 2017–2025 daily history plus official event-reference rows and build the frozen continuity convention.

### B5. Certified feature panel / candidates
Compute frozen features and use recovered annual thresholds verbatim; assert `training_end < signal_date`; output 2018–2025 source coverage/candidate counts and official-vs-legacy diagnostics without retuning.

Acceptance for B:
- actual official historical source inventories exist;
- lifecycle, CA ledgers, 0050 continuity, feature panel/materializer and candidate outputs materially exist;
- no 2026, PnL/NAV, exits, D32/D36 optimization or threshold search.

## 5. Workstream D — GPT write-scope guard

Implement and integrate mechanical guard allowing GPT dispatch writes only to:
- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `DATA/Download/**`.

Use `dispatch_base_commit`; hard-fail on forbidden paths or missing/invalid base. Add tests and wire into normal Codex preflight before Download consumption.

This job's dispatch base: `f98e036c5abf95e643a9a18ca9161e54aefc4214`.

## 6. Workstream C — management truth reconciliation

Only after A+B+E evidence is known, reconcile:
- `CENTRAL/CURRENT_STATUS.md`
- root `HANDOFF.md`
- `CENTRAL/ROADMAP.md`
- `CENTRAL/OPEN_PROBLEMS.md`.

Do not leave stale or falsely reassuring status. `OPEN_PROBLEMS.md` must not state an unqualified `No open problems recorded yet` while mainline blockers exist; if it owns only non-mainline backlog, explicitly redirect mainline blockers to `CURRENT_STATUS`.

## 7. Verification / required outputs

Run and record:
- research-artifact inventory/preservation audit;
- focused G materialization/source tests;
- focused Rapid20 source/lifecycle/CA/0050/PIT tests;
- GPT write-scope guard tests and preflight self-test;
- deterministic G replay;
- deterministic Rapid20 source/feature replay;
- full repository tests;
- `git diff --check`;
- repository ownership audit;
- final Rule Audit.

Final package must include:
1. research-artifact inventory CSV + preservation report;
2. G 69-sensor terminal matrix and replay summary;
3. Rapid20 official raw-cache/source manifest;
4. Rapid20 lifecycle/transfer audit;
5. Rapid20 CA ledger/quarantine audit;
6. 0050 continuity audit;
7. Rapid20 certified feature/candidate coverage summary;
8. official-vs-legacy diagnostics;
9. GPT write-scope guard audit;
10. canonical status reconciliation summary;
11. if BLOCKED, one consolidated blocker/evidence table.

## 8. Completion rule

`JOB1_DATA_SOURCE_CLOSURE_COMPLETE` only if:
- artifact preservation sweep has no unexplained high-value missing artifacts and no `MISSING_UNRECOVERABLE` item;
- TW-G has 69/69 materially populated PIT panels with certified original/replacement statuses only;
- Rapid20 has materially present official 2017–2025 inventories and certified feature/candidate foundation;
- management docs match evidence;
- GPT write-scope guard is integrated/passing;
- tests/replay/diff/ownership/Rule Audit pass;
- `DATA/Download/` is empty;
- no 2026 or unauthorized Job2/portfolio work occurred.

Otherwise end `JOB1_DATA_SOURCE_CLOSURE_BLOCKED` with the single consolidated evidence table and STOP.