status: COMPLETE
task_id: JOB72R-PROJECT-WIDE-PROSPECTIVE-EVIDENCE-ACCUMULATION-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 46cede08ca437e64834c69b83df2a421391e1d43
dispatch_parent_commit: 0cc26e6722f92b4dd02b35d4a5477bddffe84e10
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB72R

use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/derived/project_data_audit/isolated_first_capture_20260914.csv
- DATA/derived/project_data_audit/prospective_capture_schedule.csv
- RESULTS/JOB71R_PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_20260914.md
- RESULTS/JOB70R_PROJECT_WIDE_EXACT_FREE_ROUTE_RESOLUTION_20260914.md
- CODE/research/forward_pit_capture.py
- CODE/research/pit_evidence.py
- CODE/research/project_data_audit.py

target:
Advance project-wide prospective PIT evidence without fabricating repeated observations. First retry exactly the 10 JOB71R transient FRED capture failures while preserving their exact JOB70R route contracts. Separately evaluate the 13 JOB71R successful first-capture routes against their cadence/publication identity and capture a second observation only when a genuinely distinct source-native publication/session is already available. If a distinct cycle is not yet available, persist NOT_DUE with the exact next eligibility condition instead of re-fetching or counting same-session data.

delta:
- Reuse JOB71R terminal evidence and registry/schedule state incrementally. Do not re-research exact route identity, reopen the 43 JOB70R blockers, or rebuild dependency inventories.
- Baseline A is exactly the 10 JOB71R source_ids recorded as CAPTURE_FAILED_TRANSIENT_NETWORK: SRC_TWG_BAA10Y, SRC_TWG_BAMLH0A0HYM2, SRC_TWG_COMP, SRC_TWG_DEXJPUS, SRC_TWG_DFEDTARU, SRC_TWG_DFII10, SRC_TWG_DGS2, SRC_TWG_MEAN_DRTSCILM_DRTSCIS, SRC_TWG_SOX, SRC_TWG_T10Y2Y.
- Retry each Baseline A source independently with bounded network attempts. A same-session retry is allowed because no prior successful observation exists for these source_ids. On success, persist immutable raw/metadata first, then atomically record the source result. On failure, persist the exact failure and continue.
- Baseline B is exactly the 13 JOB71R source_ids with CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT.
- Before any Baseline B re-fetch, determine whether a source-native observation/publication cycle distinct from the retained JOB71R first observation is available now, using the source cadence and publication identity/timestamp/version evidence already frozen in the registry/schedule contract.
- If no distinct cycle is defensibly available, do not fetch merely to create another timestamp. Persist NOT_DUE_FOR_DISTINCT_REPEAT with the exact next eligibility rule or publication/session condition.
- If a distinct cycle is defensibly available, capture it append-only under DATA/raw/forward_pit/<source_id>/<retrieval_timestamp>/, retain publication/version identity, verify it is not the same source-native observation as JOB71R, then advance that source's repeated-evidence state truthfully.
- DAILY sources require a distinct trading/publication session, not merely a later wall-clock retrieval. WEEKLY/MONTHLY/EVENT sources require a distinct actual publication/event/version cycle unless the source-native immutable version contract proves a new observation.
- Never count a same-publication-session diagnostic re-fetch as repeated evidence. Duplicate payload/hash or unchanged source-native observation identity remains diagnostic only and must not advance certification evidence.
- Preserve one-source-at-a-time durable transactions. A failure or NOT_DUE outcome for one source must not abort later source processing.
- Update DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv only with truthful capture evidence while preserving route identity and canonical forward_status vocabulary.
- Update DATA/derived/project_data_audit/prospective_capture_schedule.csv with the next exact remaining evidence requirement for every source touched.
- Produce one compact JOB72R machine-readable matrix covering all 23 source_ids: 10 transient-retry sources plus 13 repeat-due-gated sources, each represented exactly once.
- Add only the smallest focused code/test changes needed for due-gating, source-native observation identity comparison, and isolated retry durability. Do not refactor unrelated capture/data infrastructure.

execution_model:
- Single executor, deterministic sequential source transactions. Do not parallelize because registry, schedule, and result-matrix writes are shared state.
- Process Baseline A retries first, then Baseline B due-gated repeat evaluation.
- Every source reaches a durable JOB72R terminal row before proceeding to the next.
- Do not wait for future publication cycles, sleep until a later date, create a daemon, or create a scheduled workflow. NOT_DUE is a valid terminal outcome for this bounded job.

job72_result_vocabulary:
Use a JOB72R-derived result label without replacing project-wide forward_status vocabulary:
- RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT
- RETRY_FAILED_TRANSIENT_NETWORK
- RETRY_FAILED_ROUTE_RESPONSE
- RETRY_FAILED_SCHEMA_OR_FIELDS
- REPEAT_CAPTURED_DISTINCT_OBSERVATION_PENDING_MORE_EVIDENCE
- NOT_DUE_FOR_DISTINCT_REPEAT
- REPEAT_DIAGNOSTIC_SAME_OBSERVATION_NOT_COUNTED
- REPEAT_FAILED_EXACT

boundaries:
- Scope is only the 10 JOB71R transient capture failures and 13 JOB71R successful first-capture routes.
- Do not research, repair, substitute, or materialize the 43 JOB70R blocked sources.
- No historical reconstruction, historical panel materialization, historical-relaxation promotion, or 2017-2025 coverage repair.
- No Monster50, Rapid20, TW-G, Crash, Recovery, Profit, Exit, allocation, sizing, execution, NAV, ranking, threshold, formula, weight, engine, or alpha research/tuning.
- No downstream performance, accepted trades, returns, hit labels, MFE/MAE, PnL/NAV, calendar-year identity, or 2026 strategy outcomes may be inspected or used.
- Free-only remains binding. No paid acquisition, account/subscription creation, quote request, terms acceptance, or provider substitution.
- Do not promote any source to FORWARD_PIT_CERTIFIABLE solely from one retry or one additional observation. Certification requires DATA/PROJECT_DATA_TRUST_POLICY.md frequency-appropriate evidence and validator proof; module-specific policies may remain stricter.
- Do not mutate JOB69R/JOB70R/JOB71R terminal results to rewrite history.
- The previously removed untracked route_resolution_capture_20260914.csv is not canonical evidence and must not be reconstructed or relied upon.
- No cleanup, archive move, unrelated governance change, daemon, watcher, or scheduled workflow.

outputs:
- DATA/derived/project_data_audit/prospective_evidence_accumulation_20260914.csv as the compact 23-row JOB72R matrix.
- Immutable raw/metadata evidence under DATA/raw/forward_pit/ only for newly successful captures.
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv updated with truthful new capture evidence while preserving exact route identity and all 43 blocker rows.
- DATA/derived/project_data_audit/prospective_capture_schedule.csv updated with each touched source's next exact evidence requirement / next eligibility condition.
- CODE/research/forward_pit_capture.py and focused tests only if minimal due-gating or observation-identity support is required.
- RESULTS/JOB72R_PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_20260914.md as the single primary human-readable terminal result.
- CENTRAL/CURRENT_STATUS.md concise replace-not-append terminal sync.

acceptance:
- The matrix contains exactly 23 unique source_ids: the 10 JOB71R transient failures and 13 JOB71R successful first-capture routes.
- All 10 transient-failure routes are independently retried or have an exact task-level impossibility recorded; no single failure stops later retries.
- Every successful retry has immutable retained payload/metadata, SHA256, offset-aware retrieved_at, exact route identity, and exposed publication/available_at evidence before success is recorded.
- Every one of the 13 repeat candidates is due-gated before re-fetch. A source with no new defensible publication/session ends NOT_DUE_FOR_DISTINCT_REPEAT and is not fetched just to manufacture a second timestamp.
- Any repeated observation counted as distinct must prove a different source-native publication/session/event/version identity from the retained JOB71R observation. Same-session or duplicate-observation retrievals never advance evidence.
- Registry and schedule updates preserve project forward-state vocabulary and exact route contracts. Transient failure does not erase route identity.
- The 43 JOB70R blockers remain unchanged.
- No source is historically relaxed or certified by assertion. Any certification consideration remains a later gate unless the project validator independently proves the complete policy requirement, in which case report the evidence but do not silently promote beyond this dispatch scope.
- 2026 strategy-outcome seal remains intact.
- Focused relevant tests, project data/registry validation, and repository ownership/hygiene checks pass or exact pre-existing/out-of-scope blockers are reported without disguising them.
- Terminal result reports counts for: 10 retry attempts and outcomes; 13 due-gate outcomes; distinct repeat captures; NOT_DUE; diagnostics not counted; remaining evidence requirements.
- Terminal recommendation is exactly one of:
  PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_READY
  PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_PARTIAL
  PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_BLOCKED

completion: JOB72R_PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_COMPLETE | JOB72R_PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_BLOCKED | JOB72R_PROJECT_WIDE_PROSPECTIVE_EVIDENCE_ACCUMULATION_FAILED
