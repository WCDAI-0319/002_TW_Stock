status: COMPLETED
watcher_execution: MANUAL
task_id: JOB1-M50-DATA-FOUNDATION-AUDIT-20260910-15
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input

## Purpose
Execute only the local/full-data Monster50 Data Foundation Audit required before any further Job 1 alpha tuning.

This task establishes a feature-CA-safe Monster50 research foundation and quantifies holding-path corporate-action contamination. It MUST NOT perform autonomous tuning.

## Read first
Follow current repo governance/read order, especially:
- README.md
- AGENTS.md
- CENTRAL/SPEC.md
- CENTRAL/ROADMAP.md
- CENTRAL/CURRENT_STATUS.md
- HANDOFF.md
- CENTRAL/WORKSPACE_POLICY.md

Run One evidence root is READ ONLY. 2026 remains sealed.

## Phase 0 — DATA/Download ingress preflight (HARD GATE)
`DATA/Download/GPT_HANDOFF_20260910_14/` currently contains the completed GPT handoff payload.

Before substantive model work:
1. Scan every file under DATA/Download/.
2. Validate HANDOFF_MANIFEST.md and recorded hashes sufficiently for ingestion.
3. Materialize durable Run One reference/evidence files into an appropriate versioned Run Two evidence location, preserving original local path, SHA256, authority status, and PIT status. Do not present copied Run One material as new Run Two canonical model truth.
4. For `run_two/SKILLS/rule_audit/SKILL.md`, compare with the existing local canonical skill. If byte-identical, retain canonical source and delete ingress copy. If different, report conflict and fail closed rather than silently overwrite.
5. Repair active references so no code/spec/output depends on DATA/Download paths.
6. Delete consumed ingress copies.
7. Verify DATA/Download/ is empty.

Do not begin Phase 1 until Download is empty.

## Phase 1 — TDD reproduce the confirmed compressed-time feature bug
Target test file:
- tests/test_monster50_research_proxy_replay.py

Write failing regression tests BEFORE production code changes for all of:
- event date through the following 60 sessions cannot emit an eligible signal;
- first safe post-quarantine ret60 must not reference a pre-event price;
- first safe post-quarantine rolling feature must use genuine chronological history;
- quarantined/invalid constituent must not enter same-date industry/market aggregate;
- no-event sequences remain unchanged;
- 2026 input remains rejected;
- quarantine off-by-one semantics are explicitly locked/documented.

Verify the new tests fail on the current implementation for the intended reason.

Known GPT synthetic reproduction already confirmed the defect:
- compressed-time first-safe-date ret60 example: -50%
- chronological-safe ret60: 0%
- contaminated industry_ret20 example: -25%
- clean industry_ret20: 0%

Do not treat this synthetic example as the full-data result; reproduce with tests and then run the actual data.

## Phase 2 — Minimal feature-sequence fix
Primary target:
- CODE/monster50/research_proxy_replay.py
- specifically build_research_proxy_snapshot() and only directly necessary helpers/tests

Required semantics:
1. preserve full chronological rows per code;
2. attach dated industry/lifecycle membership without introducing future information;
3. compute stock-only rolling/return features on the full chronological sequence;
4. prevent implicit pct_change fill behavior (`fill_method=None` or explicit equivalent);
5. only after stock feature calculation apply ca_quarantine60 and feature-validity gating;
6. same-date industry/market aggregates use only clean + feature-valid constituents;
7. derive industry_rs20 / stock_vs_ind20 from those clean aggregates;
8. emit only clean eligible rows.

Do NOT change Select thresholds, Entry logic, D44/D42 Exit logic, rank caps, or any strategy tuning parameters.

## Phase 3 — Holding-path corporate-action audit
Using the existing official/research event ledger used for corporate-action quarantine, quantify contamination for the existing Monster50 executable trade stream and research-label horizons.

For every executable trade, mark at minimum:
- ENTRY_ON_CA_DATE
- MID_HOLD_CA_CROSS
- EXIT_ON_CA_DATE
- PATH_CA_CLEAN

Use the inclusive audit window:
`entry_date <= event_date <= exit_date`

Report separately signals whose next-open entry is on the corporate-action event date.

For research labels, mark at minimum:
- LABEL_HORIZON_CA_CROSS
- LABEL_PATH_CA_CLEAN

The label audit window begins at the label's next-open entry and continues through its declared forward horizon.

Break down crossing counts by:
- year
- code
- event type where available
- entry tier
- exit reason
- realized-return bucket
- MFE bucket

IMPORTANT: quantify only. Do NOT invent or silently choose an adjusted-price/cash-distribution convention in this task.

## Phase 4 — Rebuild feature-CA-safe foundation
Write new versioned outputs under:
`DATA/derived/monster50_job1/data_foundation_audit_20260910/`

Do not overwrite prior research_proxy_replay or tuning artifacts.

Required compact outputs:
- feature_ca_safe_candidates_2017_2025.csv
- feature_ca_safe_trigger_ledger_2017_2025.csv
- feature_ca_safe_active_trade_ledger_2017_2025.csv
- trade_ca_path_audit_2017_2025.csv
- label_ca_path_audit_2017_2025.csv
- old_vs_feature_ca_safe_metrics.csv
- yearly_metrics.csv
- tier_mix.csv
- exit_reason_metrics.csv
- ca_crossing_summary.json

If some large row-level file is impractical to Git-track, retain the deterministic local artifact and commit a compact manifest/hash plus the summary required for GPT review. Do not omit the comparison metrics.

Semantic labeling:
- feature-corrected results: FEATURE_CA_SAFE
- results still using raw holding-path prices where a CA path crossing exists: PATH_CA_CONVENTION_PENDING
- path-clean diagnostic subset: PATH_CA_CLEAN_ONLY

Do not call the full PnL 'CA-safe' until the holding-path price convention is resolved.

## Phase 5 — Existing RET60 survivorship only
Re-evaluate ONLY the already-defined existing gates:
- RET60_Q20
- RET60_Q40
- RET60_Q60

No new Q thresholds.

Report them on:
1. the feature-corrected executable stream; and
2. PATH_CA_CLEAN_ONLY diagnostic subset.

Purpose: determine whether the prior ret60 quality-separation finding survives the feature fix. This is NOT a new tuning search.

## Phase 6 — Verification
Run all relevant Monster50 tests plus the new regression tests.

Verify:
- compressed-time bridge is gone;
- no-event regression is unchanged except where a documented bug correction necessarily affects output;
- 2026 seal remains enforced;
- one-active-position-per-code semantics remain intact;
- Run One was not modified;
- DATA/Download/ is empty before final checkpoint/push;
- no autonomous follow-on task is created.

Ordinary research/DATA/CODE/test work does not require rule_audit solely by name. If this task changes governance, workflow authority, or durable repository architecture beyond ordinary derived-data materialization, then follow the actual `SKILLS/rule_audit`/backup governance. Otherwise do not broaden the governance change surface.

## Required comparison report
Create:
`RESULTS/JOB_1_M50_DATA_FOUNDATION_AUDIT_20260910.md`

It must answer explicitly:
1. Was the compressed-time bug reproduced before the fix?
2. Exact root cause?
3. Candidate/trigger/executable counts before vs after?
4. Candidate/trigger overlap/Jaccard where meaningful?
5. Tier mix before vs after?
6. Overall and yearly realized metrics before vs after, with PATH_CA_CONVENTION_PENDING clearly marked where applicable?
7. How many executable trades cross a corporate action?
8. How many research-label horizons cross a corporate action?
9. How many next-open entries occur on the event date?
10. Which exit reasons / return buckets / MFE buckets are most affected?
11. Do RET60_Q20/Q40/Q60 findings survive?
12. What exact holding-path price/return convention decision remains for GPT/user?

## Hard boundaries
- No Monster50 autonomous tuning.
- No new Select/Entry/Exit thresholds.
- No D23 replacement implementation yet.
- No G/TW-G implementation or tuning.
- No Rapid20 work.
- No Job 2 / sizing / allocation / add-reduce / NAV.
- No 2026 outcome access.
- No Run One mutation.
- No automatic follow-on.

## Completion
End with exactly one status:
- `JOB_1_M50_DATA_FOUNDATION_READY_FOR_GPT_REVIEW`
- `JOB_1_M50_DATA_FOUNDATION_BLOCKED`

Update CENTRAL/CODEX_JOB_STATE.md accordingly and report the pushed commit SHA.

## Execution Result
Final state: `JOB_1_M50_DATA_FOUNDATION_READY_FOR_GPT_REVIEW`.

The completed audit consumed the GPT handoff ingress, rebuilt the fixed-rule
Monster50 feature-CA-safe foundation, and recorded corporate-action path
crossings without choosing a price-adjustment convention. No tuning, Job 2,
Rapid20, TW-G, 2026, or Run One mutation occurred.
