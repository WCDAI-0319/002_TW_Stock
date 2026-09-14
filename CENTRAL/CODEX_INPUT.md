status: COMPLETE
task_id: JOB70R-PROJECT-WIDE-EXACT-FREE-ROUTE-RESOLUTION-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 9e4d26130938f18bdea6849843c03a9ebf3fee1c
dispatch_parent_commit: 9f6a9e6747a36eeecc9b0cc1e79ee90ac2b01a64
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB70R

use_skills: SKILLS/data/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- CENTRAL/ROADMAP.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/derived/project_data_audit/prospective_capture_schedule.csv
- RESULTS/JOB69R_PROJECT_WIDE_PROSPECTIVE_PIT_CAPTURE_BOOTSTRAP_20260914.md
- MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
- MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- CODE/research/forward_pit_capture.py
- CODE/research/pit_evidence.py
- CODE/research/project_data_audit.py

target:
Resolve the JOB69R exact-route identity gap for the current project-wide free prospective source chain. Baseline is 68 distinct current source records: 2 already first-captured and 66 marked exact-route unresolved. Convert every unresolved record into either a defensible exact free route contract or a precise evidence-backed blocker, without historical reconstruction, model research, or 2026 strategy-outcome access.

delta:
- Reuse JOB69R inventory, registry, runner, and terminal evidence incrementally. Do not rebuild the 86 dependency rows or 69-sensor G inventory from scratch.
- First consolidate the 66 unresolved source_ids into canonical provider/upstream families so shared endpoints are researched once and mapped back to every dependent source_id.
- For each unresolved source_id, establish the most exact defensible current free source identity: provider, product/series/table, exact public endpoint or official acquisition route, required fields, units, cadence, coverage semantics, publication semantics, conservative available_at rule, revision/vintage behavior, raw-retention capability, timestamp capability, schema/version evidence, missing/outage behavior, and automation feasibility.
- Exact route identity may be an API endpoint, downloadable official file/table, or other reproducible official/free publication route. Do not invent precision where the authority or provider documentation does not support it.
- Preserve original sensor/dependency semantics. A route that is merely similar, convenient, current, or downstream-equivalent is not a valid replacement.
- When a newly resolved exact free route is reachable now, use the existing prospective capture path to retain one immutable first observation and map that evidence to all legitimate dependent source_ids. Add only the smallest adapter/code change required by the exact route; do not refactor the capture framework gratuitously.
- A same-publication-session re-fetch may test overwrite/revision behavior but is not a second publication cycle. Do not promote any source solely because it was fetched once.
- Existing SRC_TWSE_LIVE_MARKET and SRC_TWSE_CA_TERMS first captures remain JOB69R evidence. Do not spend this task recapturing them except for a narrowly justified revision/overwrite diagnostic; any same-session re-fetch does not advance certification.
- Update DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv with exact truthful route/evidence state using only DATA/PROJECT_DATA_TRUST_POLICY.md forward states. Route-resolution evidence may use a separate derived resolution status, but do not invent a new canonical forward_status vocabulary.
- Produce one compact machine-readable resolution matrix under DATA/derived/project_data_audit/ that maps all 66 baseline unresolved source_ids to provider family, exact route or exact blocker, semantics/timing evidence, capture result if attempted, and dependent modules/sensors.
- Update prospective_capture_schedule.csv only where newly resolved route identity changes the next prospective evidence requirement.
- Synchronize DATA/SOURCE_MANIFEST.md or DATA/DATA_CATALOG.md only when their canonical ownership requires a newly established provenance/data-semantics fact; do not duplicate the registry narrative.

execution_decomposition:
- Coordinator first freezes a non-overlapping provider-family ownership map from the 66 unresolved source_ids and identifies shared upstreams/endpoints before workers begin.
- Planned worker wave: 3 independent workers maximum, plus coordinator.
- Worker A: Taiwan official ecosystem, including TWSE/TPEx/MOPS/TAIFEX/CBC/FSC/DGBAS/MOF and other Taiwan official publishers actually present in the unresolved set.
- Worker B: US/global macro official or institutional ecosystem, including FRED/ALFRED/Federal Reserve/BEA/BLS/OFR and other comparable official/institutional publishers actually present in the unresolved set.
- Worker C: market/index/residual ecosystem, including CBOE/Nasdaq/index publishers and genuinely residual unresolved sources not owned by A/B.
- Shared endpoints, common upstream mirrors, or ambiguous ownership must have one owner only. Coordinator resolves overlap before parallel work or converts that item to sequential ownership.
- Reuse an existing worker context when available and trustworthy. Do not spawn more than 3 workers without explicit user approval. If the frozen family map yields fewer than 3 genuinely independent scopes, collapse the wave rather than manufacturing parallelism.
- Coordinator alone integrates the registry/result matrix, checks semantic identity, free-only compliance, lineage, cross-worker conflicts, and terminal recommendation.

exact_blocker_standard:
An unresolved record may terminate as blocked only with the most specific evidence-supported reason available, for example: no source-specific public endpoint/table can be identified; required fields are absent; route is paid-only/external under project policy; login/terms/anti-bot prevents reproducible acquisition; publication/available_at semantics cannot be defended; upstream identity is ambiguous; semantic identity fails; schema/version behavior is insufficient; or the route is unstable/unavailable. Do not leave generic phrases such as documented source family, official/free provider family, or route unresolved when a more exact blocker can be established.

boundaries:
- No historical reconstruction, historical panel materialization, historical-relaxation promotion, or 2017-2025 coverage repair in this task. The remaining TW-G historical PIT panel gaps are a separate later job.
- No Monster50, Rapid20, TW-G, Crash, Recovery, Profit, Exit, allocation, sizing, execution, NAV, ranking, threshold, formula, weight, engine, or alpha research/tuning.
- No downstream performance, accepted-trade, return, hit-label, MFE/MAE, PnL/NAV, or calendar-year outcome evidence may be used to choose or infer a source.
- Do not inspect or use 2026 strategy outcomes. Source availability, schema, timestamps, raw payloads, documentation, and provenance are allowed.
- Free-only remains binding. Do not purchase, subscribe, request a paid quote, create a paid account, accept paid terms, or silently substitute a paid/unapproved vendor.
- Do not weaken project-wide or module-specific source/PIT standards. TW-G's stricter source acceptance policy remains controlling for G source promotion.
- No source is FORWARD_PIT_CERTIFIABLE by assertion or one fetch. Certification requires the project policy's frequency-appropriate repeated evidence and validator proof.
- Do not mutate completed JOB69R terminal result evidence to rewrite history. Create JOB70R-specific derived evidence/result artifacts instead.
- No daemon, watcher, scheduled workflow, or broad new ingestion subsystem.
- No cleanup, archive move, or deletion beyond task-owned transient/runtime artifacts unless separately authorized.

outputs:
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv updated with exact route/evidence state for the 66 baseline unresolved records.
- DATA/derived/project_data_audit/exact_route_resolution_20260914.csv as the compact machine-readable JOB70R resolution matrix.
- DATA/derived/project_data_audit/prospective_capture_schedule.csv updated only where route resolution changes the next evidence requirement.
- Immutable first-capture raw/metadata evidence under DATA/raw/forward_pit/ for newly resolved routes actually reachable now, according to repository tracking policy.
- CODE/research/forward_pit_capture.py and focused tests only if a minimal new adapter is required; otherwise leave capture code unchanged.
- RESULTS/JOB70R_PROJECT_WIDE_EXACT_FREE_ROUTE_RESOLUTION_20260914.md as the single primary human-readable terminal result.
- CENTRAL/CURRENT_STATUS.md concise replace-not-append terminal sync.

acceptance:
- Start from the JOB69R baseline of 66 exact-route-unresolved source records. If the live registry count differs, reconcile the exact delta against JOB69R evidence before proceeding; do not silently change scope.
- Every baseline unresolved source_id is represented exactly once in the resolution matrix and ends with either: (a) a defensible exact free route contract, or (b) a precise evidence-backed blocker.
- Every resolved route states provider, exact product/series/table/acquisition route, required fields/units, cadence, publication semantics, conservative available_at, revision/vintage behavior, raw/timestamp/schema evidence, automation feasibility, and lineage to dependent source_ids/modules.
- Shared source families/endpoints are deduplicated without losing per-source_id or per-dependency lineage.
- Newly resolved reachable routes are first-captured immutably when feasible; payload/hash/retrieved_at and exposed publication metadata are retained. Failure to capture is recorded as an exact blocker/result, not hidden.
- No same-session re-fetch is counted as distinct repeated evidence.
- No source is promoted outside the allowed project forward-state vocabulary, and no promotion to FORWARD_PIT_CERTIFIABLE occurs without independently sufficient repeated evidence plus validator proof.
- Existing Monster50/Rapid20/TW-G stricter contracts remain unchanged except for truthful source-evidence pointers that do not relax them.
- 2026 strategy-outcome seal remains intact.
- Focused relevant tests pass for any code touched; project data/registry validation and repository ownership/hygiene checks pass or exact blockers are reported.
- Terminal result reports counts by resolved exact free route, exact blocker category, newly first-captured route, and any still pending repeated-evidence requirement.
- Terminal recommendation is exactly one of:
  PROJECT_WIDE_EXACT_ROUTE_RESOLUTION_READY
  PROJECT_WIDE_EXACT_ROUTE_RESOLUTION_PARTIAL
  PROJECT_WIDE_EXACT_ROUTE_RESOLUTION_BLOCKED

completion: JOB70R_PROJECT_WIDE_EXACT_FREE_ROUTE_RESOLUTION_COMPLETE | JOB70R_PROJECT_WIDE_EXACT_FREE_ROUTE_RESOLUTION_BLOCKED | JOB70R_PROJECT_WIDE_EXACT_FREE_ROUTE_RESOLUTION_FAILED
