status: COMPLETE
task_id: JOB71R-PROJECT-WIDE-ISOLATED-FIRST-CAPTURE-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: a066a1fbb91866a1e02c2fd89761f99bd359fb21
dispatch_parent_commit: f32fb3a020d69ef4f4e7e16373d2ca39f76bc4de
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB71R

use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/derived/project_data_audit/exact_route_resolution_20260914.csv
- DATA/derived/project_data_audit/prospective_capture_schedule.csv
- RESULTS/JOB70R_PROJECT_WIDE_EXACT_FREE_ROUTE_RESOLUTION_20260914.md
- RESULTS/JOB69R_PROJECT_WIDE_PROSPECTIVE_PIT_CAPTURE_BOOTSTRAP_20260914.md
- CODE/research/forward_pit_capture.py
- CODE/research/pit_evidence.py
- CODE/research/project_data_audit.py

target:
Execute isolated, crash-resilient first prospective captures for exactly the 23 JOB70R source records whose exact free route is resolved and whose first capture is still pending. Eliminate the JOB70R batch-failure mode by making each source attempt an independent durable transaction: persist immutable source evidence first, then immediately persist that source's result before moving to the next source. Do not touch the 43 JOB70R exact blockers except to preserve them unchanged.

delta:
- Reuse JOB70R route contracts and JOB69R/JOB70R capture infrastructure incrementally. Do not re-research route identity, rebuild dependency inventories, or reopen the 43 blocked source records.
- Freeze the JOB71R baseline from DATA/derived/project_data_audit/exact_route_resolution_20260914.csv: exactly the 23 records reported by JOB70R as exact free route resolved / first capture pending. If the live count differs, reconcile the exact delta against JOB70R terminal evidence before capture; do not silently change scope.
- Execute one source_id at a time. A network timeout, disconnect, schema failure, HTTP/source error, or publication-metadata ambiguity for one source must not abort or erase already completed source results and must not prevent attempts on later source_ids.
- For a successful source transaction, write immutable raw payload/metadata under DATA/raw/forward_pit/<source_id>/<retrieval_timestamp>/ first; verify the artifact exists and hash/metadata are available; only then persist that source's success result and update registry/schedule evidence as applicable.
- For a failed source transaction, immediately persist a per-source failure result with the exact attempted route, retrieved/attempt timestamp, failure class, concrete error/evidence, whether any partial local artifact exists, and the next safe retry requirement. Then continue to the next source.
- The compact JOB71R result matrix must be written incrementally/atomically per source rather than only once after the entire batch. The task must be resumable after interruption without losing prior source outcomes.
- Resume behavior must be idempotent and append-only: never overwrite immutable raw observations; completed source_ids with verified result + retained artifact/hash are skipped on restart unless a narrowly justified diagnostic re-fetch is explicitly needed. A same-publication-session retry never counts as a second publication cycle.
- Use bounded per-source network attempts. A transient failure may receive at most one same-session diagnostic retry when useful; after that, record the exact result and continue rather than looping or globally aborting.
- Preserve each JOB70R exact route contract and dependent lineage. Do not substitute alternative providers during capture. If the exact route itself is proven wrong or unavailable by direct evidence, record that evidence as a JOB71R capture blocker/result; do not silently rewrite source semantics.
- Keep SRC_TWSE_LIVE_MARKET and SRC_TWSE_CA_TERMS outside the 23-source baseline because their JOB69R first observations already exist. Do not recapture them except for a narrowly justified revision/overwrite diagnostic, which does not advance certification.
- Update DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv only with truthful new capture evidence/result state. Route identity remains separate from capture outcome; a transient capture failure must not erase a valid JOB70R exact-route contract.
- Update DATA/derived/project_data_audit/prospective_capture_schedule.csv only for successfully captured sources where the next repeated-evidence requirement can now advance from first-capture-pending to its frequency-appropriate repeat requirement.
- Add the smallest focused code/test changes necessary to guarantee per-source durability, resumability, append-only behavior, and failure isolation. Do not refactor unrelated data/research infrastructure.

execution_model:
- Single executor, sequential source transactions. Do not parallelize the 23 captures because registry/result-matrix writes are shared state and JOB71R exists specifically to remove partial-batch/shared-write failure risk.
- Deterministic order is preferred, e.g. stable source_id order or the order frozen in the JOB70R resolution matrix. Record the chosen order in the terminal result.
- Each source transaction reaches one durable terminal capture outcome before the executor proceeds to the next source.
- A process/network interruption must leave all earlier source transactions recoverable from their immutable raw/metadata artifacts plus the incrementally persisted result matrix.

per_source_terminal_outcomes:
Each of the 23 baseline source_ids must end with exactly one JOB71R capture outcome, using a compact derived vocabulary owned by the JOB71R result matrix, such as:
- CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT
- CAPTURE_FAILED_TRANSIENT_NETWORK
- CAPTURE_FAILED_ROUTE_RESPONSE
- CAPTURE_FAILED_SCHEMA_OR_FIELDS
- CAPTURE_FAILED_PUBLICATION_OR_TIMING_EVIDENCE
- CAPTURE_FAILED_OTHER_EXACT
The project-wide canonical forward_status vocabulary remains owned solely by DATA/PROJECT_DATA_TRUST_POLICY.md; do not replace it with these derived capture-result labels.

boundaries:
- Scope is only the 23 JOB70R exact-free-route-resolved / first-capture-pending source records.
- Do not research, repair, substitute, or materialize the 43 JOB70R blocked sources in this task.
- No historical reconstruction, historical panel materialization, historical-relaxation promotion, or 2017-2025 coverage repair.
- No Monster50, Rapid20, TW-G, Crash, Recovery, Profit, Exit, allocation, sizing, execution, NAV, ranking, threshold, formula, weight, engine, or alpha research/tuning.
- No downstream performance, accepted trades, returns, hit labels, MFE/MAE, PnL/NAV, or calendar-year outcome evidence may be inspected or used.
- Do not inspect or use 2026 strategy outcomes. Source values, raw payloads, schema, timestamps, publication metadata, route behavior, and provenance are allowed.
- Free-only policy remains binding. No paid acquisition, account/subscription creation, quote request, terms acceptance, or paid/unapproved source substitution.
- JOB71R is first-capture durability work, not certification. Do not promote any of these 23 sources to FORWARD_PIT_CERTIFIABLE in this task. Successful sources remain pending frequency-appropriate repeated evidence.
- No same-session retry counts as a distinct publication cycle.
- Do not mutate completed JOB69R/JOB70R terminal results to rewrite history. Create JOB71R-specific evidence/result artifacts.
- No daemon, watcher, scheduled workflow, broad ingestion subsystem, cleanup, archive move, or unrelated governance change.

outputs:
- DATA/derived/project_data_audit/isolated_first_capture_20260914.csv as the compact incrementally durable machine-readable JOB71R matrix containing all 23 baseline source_ids and their per-source terminal capture outcomes.
- Immutable raw/metadata evidence under DATA/raw/forward_pit/ for every successful first capture, according to repository tracking policy.
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv updated with truthful first-capture evidence/results while preserving JOB70R exact route identity and all 43 blocker rows.
- DATA/derived/project_data_audit/prospective_capture_schedule.csv updated only where a successful first capture changes the next repeat-evidence requirement.
- CODE/research/forward_pit_capture.py and focused tests only as needed for per-source atomic persistence, idempotent resume, append-only observation handling, and failure isolation.
- RESULTS/JOB71R_PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_20260914.md as the single primary human-readable terminal result.
- CENTRAL/CURRENT_STATUS.md concise replace-not-append terminal sync.

acceptance:
- The baseline is exactly the 23 JOB70R exact-free-route-resolved / first-capture-pending source records; every baseline source_id is represented exactly once in isolated_first_capture_20260914.csv.
- All 23 source_ids are attempted unless an earlier durable local artifact proves that exact source transaction already completed under JOB71R; restart/resume never duplicates or overwrites an existing observation.
- Each source reaches a durable per-source terminal outcome before the next source begins.
- A failure on one source never erases prior outcomes and does not stop attempts on later source_ids unless the executor itself becomes impossible to continue; any such task-level stop must preserve the already written per-source matrix and exact resumable position.
- Every successful result has an immutable retained payload/metadata artifact, SHA256, offset-aware retrieved_at, exact source identity/route, and exposed publication/available_at evidence before success is recorded.
- Every failed result records the exact attempted route, failure class/error evidence, timestamp, partial-artifact state, and next safe retry requirement.
- The result matrix is incrementally persisted and can reconstruct progress after an involuntary interruption; no all-or-nothing end-of-batch write remains.
- The 43 JOB70R exact blockers remain unchanged in scope and semantics.
- Existing JOB69R first captures remain intact and are not double-counted.
- No source is promoted to FORWARD_PIT_CERTIFIABLE; successful first captures only advance their prospective evidence state toward future repeated-observation work.
- 2026 strategy-outcome seal remains intact.
- Focused tests covering incremental persistence, failure isolation, idempotent resume, append-only paths, and no-overwrite behavior pass when code is touched; project data/registry validation and repository ownership/hygiene checks pass or exact blockers are reported.
- Terminal result reports: 23 baseline count, attempted count, successful first captures, failures by exact category, skipped-as-already-complete count if any, and exact next repeated-evidence requirement for each success.
- Terminal recommendation is exactly one of:
  PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_READY
  PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_PARTIAL
  PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_BLOCKED

completion: JOB71R_PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_COMPLETE | JOB71R_PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_BLOCKED | JOB71R_PROJECT_WIDE_ISOLATED_FIRST_CAPTURE_FAILED
