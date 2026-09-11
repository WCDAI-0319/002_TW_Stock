# GPT Handoff — Job 1 Status Reconciliation

Date: 2026-09-11
Repo: `WCDAI-0319/002_TW_Stock`
Branch: `main`
Scope: **governance/status reconciliation only**

## Purpose

Reconcile the repository's canonical management/status documents with the latest verified Job 1 evidence.

This handoff is the only ingress payload. Do **not** treat it as authority over the repo without first re-reading the referenced evidence on current `main`.

Do not perform model research, source acquisition, G materialization, Rapid20 materialization, backtests, threshold tuning, 2026 analysis, Job 2, allocation, sizing, or NAV work in this task.

## Latest verified evidence

Latest reviewed commit:

- `1f0ae28052569bf2670ffc19150c9e46ea9953d6` — `record Rapid20 PIT source certification blocker`

Read at minimum before editing canonical status:

- `CENTRAL/CURRENT_STATUS.md`
- `CENTRAL/ROADMAP.md`
- `CENTRAL/OPEN_PROBLEMS.md`
- `HANDOFF.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `CENTRAL/CODEX_INPUT.md`
- `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED_20260911.md`
- `RESULTS/JOB1_RAPID20_PIT_SOURCE_CERTIFICATION_RULE_AUDIT_20260911.md`
- `RESULTS/JOB_1_TWG_FINAL_G_CLOSURE_20260911.md`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/sensor_source_certification_matrix.csv`
- `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/coverage_summary_by_pool_year.csv`
- `DATA/derived/monster50_job1/industry_intervals_2017_2025_audit.json`

If current `main` is newer than the commit above, re-evaluate this handoff against the newer evidence and fail closed on conflicts rather than overwriting newer truth.

---

# 1. Canonical truth that must be reflected

## A. Rapid20

`JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25` ended:

`RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED`

Verified implementation work exists and its tests passed, but **formal PIT source certification did not complete**.

The missing source-materialization evidence is:

1. Complete 2017-2025 official TWSE + TPEx raw-byte OHLCV cache / manifest / canonicalized rows / integrity audit.
2. Independent dated full-market ordinary-common lifecycle + transfer chain.
3. Complete TWSE + TPEx price-discontinuity event ledgers covering relevant ex-right/ex-dividend, capital reduction, par-value change, split/merge and resumption families.
4. Complete official 0050 history plus official reference-price/event inputs sufficient to create a PIT-safe continuity benchmark.

Consequences:

- no certified 2018-2025 Rapid20 feature panel;
- no certified annual source/candidate counts;
- no official-vs-legacy overlap diagnostic;
- Rapid20 remains `PIT_PROXY_RESEARCH_ONLY`.

Do not describe Job25 as successful certification.

The blocked job itself verified:

- 155 tests passed;
- `git diff --check` passed;
- repository ownership audit passed;
- no 2026/outcome tuning/D32-D36 optimization/PnL/NAV work occurred.

## B. TW-G

`TW_G_FROZEN_FOR_JOB1_RESEARCH` must be described precisely as a **contract/engine research freeze**, not as full historical data completion.

Current verified 69-sensor state:

- 23 `PIT_CERTIFIED_MATERIALIZED`
- 33 `EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION`
- 13 `REPLACEMENT_V1_CONTRACT_PENDING_ACQUISITION`
- permanent conceptual blanks = 0
- actual sensors still lacking historical PIT panels = 46

Current deterministic replay based on the materialized coverage:

- 2,194 decision dates
- Green 683
- Yellow 850
- Orange 408
- Red 1
- NA 252
- sole Red: `2024-07-19`

Latest-year average valid-weight coverage:

- P1 50.00%
- P2 46.67%
- P3 72.50%
- P4 59.17%
- P5 0.00%
- P6 12.50%
- P7 0.00%

Therefore the repository must **not** imply that G data is complete merely because all 69 concepts have executable original/replacement contracts.

User-approved interpretation and completion rule going forward:

- G architecture/formulas/source contracts are frozen.
- Historical PIT data materialization is incomplete.
- A future G data-completion task must not accept `contract only`, `pending acquisition`, `source ready`, `formula frozen`, `acquisition blocked`, or `replacement contract only` as a completed sensor.
- Final sensor completion may only be treated as complete when the sensor has an actual PIT-certified historical panel, original or explicitly named replacement.
- Date-level NA is allowed for genuine warm-up, not-yet-published observations, insufficient same-date valid coverage, or true per-date source outage; permanent whole-sensor blankness is not an acceptable completion state.

## C. Monster50 dated industry

This blocker is closed.

`DATA/derived/monster50_job1/industry_intervals_2017_2025_audit.json` currently records:

- `missing_historical_tradable_security_date_industry = 0`
- unmapped codes = 0
- unresolved market rows = 0
- lifecycle conflict codes = 0
- event-chain conflict codes = 0
- failure rows = 0

Do not re-open dated-industry reconstruction unless newer evidence explicitly invalidates this audit.

---

# 2. Canonical document reconciliation

## `CENTRAL/CURRENT_STATUS.md`

Update it so the top-level repository/Job1 status is not misleadingly just the component state `TW_G_FROZEN_FOR_JOB1_RESEARCH`.

It must clearly state all three current facts together:

1. Monster50 dated-industry hard gap is closed.
2. Rapid20 official PIT source certification is blocked on source inventories/materialization and remains proxy-only.
3. TW-G contract/engine is frozen, but only 23/69 sensors are materially PIT-populated; 46 require historical panel materialization before G data can be called complete.

The next mainline recommendation must be explicit and singular:

> **TW-G historical PIT panel materialization completion for the remaining 46 sensors**, preserving frozen formulas/engine/caps/thresholds and using original or already-defined `REPLACEMENT_V1` lineage as applicable.

Rapid20 remains a known source-materialization blocker to be resumed under a separately authorized source-inventory/materialization task; do not silently merge that work into this status-reconciliation task.

## `HANDOFF.md`

Replace the stale G-only handoff framing with a current Job1 handoff that tells the next session to read:

1. latest commits;
2. `CENTRAL/CURRENT_STATUS.md`;
3. Rapid20 blocked result + audit;
4. G final closure result + sensor matrix + coverage summary;
5. Monster50 industry audit.

It must state that the immediate mainline is G data completion, while Rapid20 is separately blocked on the four source inventories above.

Do not imply authorization for Job2, allocation/sizing/NAV, 2026, or alpha tuning.

## `CENTRAL/OPEN_PROBLEMS.md`

Respect this file's declared ownership: it owns **non-mainline backlog**.

Do **not** dump the current mainline G/Rapid20 blockers into this file merely to make it non-empty. If there is still no non-mainline backlog after checking repo truth, leave its semantic content unchanged.

Only update it if reconciliation finds an actually owned non-mainline problem that current evidence requires recording.

## `CENTRAL/ROADMAP.md`

Preserve the six-job architecture and existing durable contracts.

Do not rewrite the roadmap wholesale.

Add or adjust only the minimum Job1 current-gate text needed to make the execution sequence unambiguous:

1. Monster50 dated-industry prerequisite: closed.
2. Rapid20 source certification: blocked pending official source materialization.
3. TW-G research contract/engine: frozen, but historical panel coverage incomplete.
4. Current next mainline: complete the remaining 46 TW-G PIT panels before using G as a materially complete historical conditioning ledger.
5. Formal Monster50/Rapid20 Job1 rebuild follows the required source/data gates; no Job2 until explicit user approval.

If ROADMAP ownership rules say volatile current status should remain solely in `CURRENT_STATUS.md` / `HANDOFF.md`, then do not duplicate volatile counts there; instead add only the durable gate rule and keep exact counts in current status. Prefer ownership correctness over duplication.

---

# 3. Required execution procedure

1. Pull/verify current `main` and confirm no newer evidence invalidates this handoff.
2. Consume this handoff as the sole `DATA/Download` ingress.
3. Perform the repository's required backup procedure before mutating canonical governance/status files.
4. Re-read target files immediately before editing; patch current content rather than replacing newer truth blindly.
5. Apply only status/governance reconciliation described above.
6. Do not modify model formulas, source data, research code, thresholds, alpha logic, 2026 data, or portfolio logic.
7. Run the relevant governance/ownership checks and `git diff --check`.
8. Ensure the resulting canonical docs agree with the cited RESULTS/audits and do not contradict each other.
9. Archive the consumed ingress according to repository policy and verify `DATA/Download/` is empty.
10. Commit and push.

---

# 4. Acceptance criteria

PASS only if all are true:

- `CURRENT_STATUS.md` no longer makes G contract freeze look like full G data completion.
- Rapid20 is explicitly recorded as `RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED` / `PIT_PROXY_RESEARCH_ONLY` with the real source-materialization gaps.
- Monster50 dated-industry is explicitly treated as closed, not an active blocker.
- The next mainline is unambiguous: remaining 46 TW-G PIT panels must be materially completed under frozen G contracts.
- `HANDOFF.md` reflects current Rapid20 + G + Monster50 state rather than the stale G-only view.
- `OPEN_PROBLEMS.md` retains its non-mainline ownership semantics.
- `ROADMAP.md` remains structurally intact and only gains the minimum durable Job1 gating clarification if appropriate.
- No model/data research or source acquisition was performed in this reconciliation task.
- No 2026, Job2, allocation, sizing, NAV, or outcome tuning was introduced.
- governance/ownership checks pass.
- `DATA/Download/` is empty after consumption.

If evidence conflicts with this handoff, do not force the patch. Produce one concise reconciliation blocker explaining the exact conflict and stop.
