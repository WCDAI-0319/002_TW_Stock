# GPT Handoff — Job 1 Data / Source Closure

Task target: `JOB1-DATA-SOURCE-CLOSURE-20260911-27`

Purpose: close the remaining Job 1 data/source gaps in one deterministic package. Do not split this into incremental source-search rounds. Do not treat contract-only/source-ready/formula-ready states as completion.

## 0. Authority / current truth

Read first:
- `CENTRAL/CURRENT_STATUS.md`
- root `HANDOFF.md`
- `RESULTS/GOV_STATUS_RECONCILIATION_20260911.md`
- `RESULTS/JOB_1_TWG_FINAL_G_CLOSURE_20260911.md`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/sensor_source_certification_matrix.csv`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/source_manifest.json`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/coverage_summary_by_pool_year.csv`
- `HISTORY/ingress/JOB1-TWG-FINAL-G-CLOSURE-20260911-24/HANDOFF.md`
- `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`
- `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_RULE_AUDIT_20260911.md`
- `HISTORY/ingress/JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25/HANDOFF.md`
- `CODE/rapid20/pit_sources.py`
- `DATA/derived/monster50_job1/industry_intervals_2017_2025_audit.json`

Current verified state:
- Monster50 dated-industry gap is closed. Preserve it; do not reopen or rebuild unless a validation failure proves corruption.
- TW-G has 69 conceptual sensors, but only 23 are PIT-materialized. 33 original contracts and 13 named `REPLACEMENT_V1` contracts still have `CONTRACT_ONLY_NO_DATE_LEVEL_VALUES` / pending-acquisition status.
- Rapid20 official source certification is blocked because the four complete official inventories were not materialized: TWSE/TPEx OHLCV, independent lifecycle/transfer, full discontinuity-event ledgers, and 0050 continuity inputs.
- Rapid20 source semantics and frozen thresholds are already specified and partially implemented in `CODE/rapid20/pit_sources.py`; do not re-research or retune them.

## 1. Phase 0 / backup / no false completion

1. Pull `main` fast-forward only and preflight the exact READY pair.
2. Consume this single Download handoff, archive it under the task id, and verify `DATA/Download/` empty before substantive work.
3. Run the repository backup workflow before mutating model/data/governance surfaces.
4. Preserve Run One as read-only.
5. No 2026 market/outcome data, no alpha/PnL/NAV work, no allocation/sizing, no Job 2, no threshold/cap tuning.
6. A task may end only as:
   - `JOB1_DATA_SOURCE_CLOSURE_COMPLETE`
   - `JOB1_DATA_SOURCE_CLOSURE_BLOCKED`
7. `COMPLETE` is forbidden if any G sensor remains contract-only/pending or if Rapid20 lacks a certified official 2017-2025 panel. If blocked, output one consolidated blocker table with exact source/family/date coverage and attempted official routes; do not create follow-up micro-jobs automatically.

## 2. Workstream A — TW-G 46-panel materialization

Use the current 69-row sensor matrix and archived Job24 handoff as the frozen source/formula authority.

### A1. Preserve the 23 already materialized sensors
- Do not change their formulas, pool weights, source lineage, thresholds, caps, percentile windows, or engine semantics.
- Revalidate hashes/lineage and keep them deterministic.

### A2. Materialize all 46 currently pending sensors
There are 33 original contracts and 13 already-named `REPLACEMENT_V1` contracts. For every pending sensor:
- acquire the actual 2017-2025 PIT-safe historical source panel from the frozen official/public route in the contract;
- preserve raw/source evidence with hash, schema, units, retrieval/source identity, observation date and `available_at` timing;
- materialize date-level values under the frozen formula;
- for the 13 replacement contracts, preserve the exact named replacement identity and do not silently relabel it as original;
- no future/current-value backfill across historical dates;
- date-level NA is allowed only for genuine warm-up, pre-publication, source outage, or formally documented unavailable observation dates — not because the whole sensor was never acquired.

Terminal per-sensor status at task completion may be only:
- `PIT_CERTIFIED_MATERIALIZED`
- `PIT_CERTIFIED_REPLACEMENT_MATERIALIZED`

Forbidden terminal states at COMPLETE:
- `EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION`
- `REPLACEMENT_V1_CONTRACT_PENDING_ACQUISITION`
- `CONTRACT_ONLY_NO_DATE_LEVEL_VALUES`
- source-ready/formula-ready/pending acquisition/permanent conceptual NA.

### A3. Rebuild G outputs
After all 69 sensors have real panels:
- rebuild `sensor_risk_observations.csv`;
- rebuild source manifest / sensor certification matrix / source-attempt ledger;
- rebuild per-date/per-pool coverage and per-year coverage;
- replay the 2017-2025 daily G ledger with the frozen state engine;
- report Green/Yellow/Orange/Red/NA counts, every Red route, P1×P3, Pressure and Recovery routes;
- deterministic replay/hash must pass;
- do not tune anything in response to resulting states.

Acceptance for A:
- 69/69 sensors have real historical PIT panels;
- zero contract-only sensors;
- all source/evidence lineage is reproducible;
- P5/P7 cannot remain 0% merely because their panels were never materialized;
- date-level NA reasons are explicit and auditable.

## 3. Workstream B — Rapid20 official source closure

Use `HISTORY/ingress/JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25/HANDOFF.md` as the frozen specification. Do not re-search thresholds or change generator logic.

### B1. Materialize official 2017-2025 market cache
Build a reproducible official TWSE + TPEx source inventory for every required trading session:
- TWSE bulk daily market rows from official `MI_INDEX` (with official per-stock fallback only when necessary);
- TPEx official Daily Stock Quotes / Mainboard daily quotes (with official per-stock fallback only when necessary);
- preserve official raw response bytes or a durable compressed raw cache that remains reproducible and within repository/file-size policy;
- source manifest must include route, requested/data date, raw SHA256, schema, units and cache path;
- canonicalize OHLCV and audit uniqueness/integrity.

Do not claim PASS using URL descriptions or probe success only. Actual historical cache/materialized rows are required.

### B2. Independent full-market lifecycle / transfer chain
Build dated 2017-2025 ordinary-common-equity intervals for the full Rapid20 universe using official listing/delisting/transfer evidence plus daily quote presence.
- exclude ETF/ETN/warrant/preferred/TDR/fund/CB/non-common instruments;
- close/open market intervals across TPEx↔TWSE transfers;
- no duplicate same code/date across markets;
- do not reuse the Monster50 448-code industry set as the Rapid20 market universe.

### B3. Complete corporate-action discontinuity ledgers
Materialize and certify TWSE + TPEx event families required by the archived handoff, including:
- ex-right/ex-dividend;
- capital reduction / resumption;
- par-value change;
- split/merge and other official common-stock price-scale discontinuities/resumptions needed for raw-price continuity.

Map events to observed stock sessions. Freeze event session `e` through next 60 observed sessions (`e..e+60`, 61 rows) as unsafe. First clean row is `e+61`.

### B4. 0050 continuity benchmark
Materialize official 0050 2017-2025 daily history and official event-reference rows. Build the frozen continuity convention from the archived handoff so cash distributions cannot mechanically contaminate market-wide `rs20`.

### B5. Certified feature panel and candidates
Using only official/preserved data:
- compute frozen `ret60`, `ret10`, `ret20`, `vol20`, `vol5_20`, `rs20`;
- use the frozen recovered annual threshold table exactly as already embedded in `CODE/rapid20/pit_sources.py` with proof SHA256 `465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205`;
- assert `training_end < signal_date` for every candidate;
- produce 2018-2025 annual source coverage and candidate counts;
- produce official-vs-legacy feature/signal overlap diagnostics on CA-clean overlap only, diagnostic only, no retuning.

Acceptance for B:
- actual official historical source inventories exist, not description-only;
- full-market lifecycle is independently certified;
- complete required CA families are materially represented;
- 0050 continuity history is materially represented;
- certified 2017-2025 feature panel/materializer and 2018-2025 candidate outputs exist;
- no 2026, PnL/NAV, exits, D32/D36 optimization or threshold search.

## 4. Workstream C — management truth reconciliation

At the end, reconcile canonical status files to actual evidence from A+B:
- `CENTRAL/CURRENT_STATUS.md`
- root `HANDOFF.md`
- `CENTRAL/ROADMAP.md`
- `CENTRAL/OPEN_PROBLEMS.md`

Rules:
- do not leave stale text saying G has 46 pending if A succeeded;
- do not leave Rapid20 as `PIT_PROXY_RESEARCH_ONLY` if B genuinely passed;
- if A or B is blocked, state the exact blocker and do not imply completion;
- Monster50 dated-industry remains closed unless a new evidence failure proves otherwise;
- `OPEN_PROBLEMS.md` must no longer misleadingly say `No open problems recorded yet` while unresolved mainline blockers exist. If its intended ownership is non-mainline backlog, explicitly say `No non-mainline backlog; mainline blockers are tracked in CURRENT_STATUS` instead of an unqualified no-problems statement.

## 5. Workstream D — GPT write-scope guard (L2 enforcement)

Implement a mechanical repo guard so GPT write scope is not merely prose.

Required allowlist for GPT-originated dispatch commits:
- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `DATA/Download/**`

Implement, test and integrate a guard (recommended path `tools/gpt_write_scope_guard.py`) that:
- receives or resolves a dispatch base commit and current preflight HEAD;
- obtains changed paths for the dispatch range;
- hard-fails if any changed path is outside the allowlist;
- hard-fails if the dispatch base is missing/invalid when a GPT dispatch is expected;
- prints a concise offending-path list;
- has unit tests for allowed and forbidden changes.

Wire it into the normal Codex preflight path so future `do job` runs fail closed before consuming Download if GPT modified canonical/model/code/result paths directly.

For future dispatches, formalize a `dispatch_base_commit` field in the job-state/preflight contract. This job's dispatch base is the executor completion commit immediately before GPT staging: `f98e036c5abf95e643a9a18ca9161e54aefc4214`.

The guard itself must not be bypassable by simply omitting the field; missing field in a GPT-dispatch context is a preflight failure.

## 6. Verification / required outputs

Run and record:
- focused G materialization/source tests;
- focused Rapid20 source/lifecycle/CA/0050/PIT tests;
- GPT write-scope guard tests and a preflight self-test against this dispatch range;
- deterministic G replay;
- deterministic Rapid20 source/feature replay;
- full repository tests;
- `git diff --check`;
- repository ownership audit;
- final Rule Audit with unresolved count = 0 for a COMPLETE result.

Produce one final result package that includes:
1. G 69-sensor terminal matrix with actual panel status, source, hash, valid_from/to and per-year coverage;
2. G state/replay summary;
3. Rapid20 official raw-cache/source manifest and inventory counts;
4. Rapid20 lifecycle/transfer audit;
5. Rapid20 CA ledger/quarantine audit;
6. 0050 continuity audit;
7. Rapid20 certified feature/candidate coverage summary;
8. official-vs-legacy diagnostics;
9. GPT write-scope guard audit;
10. canonical status reconciliation summary;
11. if BLOCKED, one consolidated blocker table, not separate future-round requests.

## 7. Completion rule

`JOB1_DATA_SOURCE_CLOSURE_COMPLETE` only if:
- TW-G has 69/69 materially populated PIT panels with only certified original/replacement statuses;
- Rapid20 has materially present official 2017-2025 source inventories and a certified feature/candidate foundation;
- management docs match the evidence;
- GPT write-scope guard is integrated and passing;
- tests/replay/diff/ownership/Rule Audit pass;
- `DATA/Download/` is empty;
- no 2026 or unauthorized Job2/portfolio work occurred.

Otherwise end `JOB1_DATA_SOURCE_CLOSURE_BLOCKED` with the single consolidated evidence table and STOP.
