status: COMPLETE
task_id: GOV65R-REMOTE-CI-AND-FOUNDATION-SYNC-GUARDS-20260917
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c1adc8ec63479748d8aea1988fb0ea2d4d7b0f3f
dispatch_parent_commit: fe557e7fffd0b716d453e7350d0cd74399a6ac05
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV65R

required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/WORKSPACE_POLICY.md
- CENTRAL/CURRENT_STATUS.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- MODEL/LATEST_MODEL.md
- MODEL/MODULE_CONTRACTS.md
- MODEL/JOB1_RESEARCH_FREEZE.yaml
- MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- .github/workflows/governance.yml
- tools/do_job_preflight.ps1
- tools/ack_dispatch.ps1

fresh_remote_evidence:
- Exact main c1adc8ec63479748d8aea1988fb0ea2d4d7b0f3f governance run 35176473484 is FAILURE.
- Both managed TEMPORARY tests fail remotely, flat and nested. Remote changed_paths are already slash-normalized, so the prior path-normalization-only hypothesis is incomplete. Re-open root-cause investigation and instrument the exact failing predicate before repair.

architecture_first_audit:
- Before changing model/version structure, incrementally audit the existing canonical MODEL rules and recent model-management usage to determine exactly how versions, frozen/incumbent state, candidates/challengers, CURRENT/LATEST pointers, and candidate disposition are currently represented.
- Do not assume a new Version/Candidate schema and do not create a candidate registry or one-file-per-candidate scheme unless existing authority explicitly requires it.
- Preserve the existing model/version representation wherever it already owns candidate/frozen semantics. The purpose is to close missing validation/reference gates, not redesign MODEL organization by preference.
- Record the discovered existing model/version/candidate management rule and the minimum actual gap in the GOV65R result.

validation_skill_required:
- Create one repository skill named `SKILLS/validation/SKILL.md` (exact path may follow an already-established repository skill naming convention discovered during audit; do not create a second equivalent skill).
- Skill owns HOW only; MODEL files own model/version/candidate/frozen truth.
- Keep only two model lifecycle validation profiles: `candidate` and `freeze`.
- `candidate`: when a research alternative becomes a managed candidate under the existing Version representation, require enough exact contract/parameters, evidence, reference identity, source/PIT status, and known blockers to make it reproducible and comparable. Candidate may remain research-only or below formal PIT threshold, but this must be explicit.
- `freeze`: before a candidate/incumbent may become the frozen/formal version, require the exact final contract, required validation/reconciliation, complete Reference Data Index, canonical DATA placement, provenance/hash, minimum trust/PIT, pointer/current synchronization, and reverse checks.
- Validation must follow the existing Version/Candidate storage convention discovered by the audit; it must not invent another registry or parallel model authority.

model_reference_contract:
- Every managed model Version representation that consumes data must contain or directly own a small `Reference Data Index` for its frozen/incumbent and managed candidates according to the existing model/version structure. Do not split candidates into new standalone files merely to satisfy this task if the current Version owner keeps them together.
- Each direct reference minimally declares stable reference id, canonical repository-relative DATA path, dependency role, required minimum existing trust/PIT class, and source/catalog pointer; include pinned hash/reference identity when immutable reproduction requires it.
- Model declares requirements/pointers only. DATA_CATALOG owns actual data semantics/location/trust state; SOURCE_MANIFEST owns provenance/source/hash; PROJECT_DATA_TRUST_POLICY owns trust/PIT taxonomy and ordering.
- A candidate can use research-only/non-PIT data if clearly declared and allowed for candidate research. Freeze/formal promotion is stricter.

formal_freeze_preconditions:
- Before freeze/formal promotion, every consumed reference must already be materialized in its correct canonical DATA location and registered through existing DATA/source/trust owners.
- DATA/Download, TEMPORARY, machine-local paths, conversation-only artifacts, or external-only identities cannot substitute for consumed canonical data.
- Resolve every reference against DATA_CATALOG, SOURCE_MANIFEST and PROJECT_DATA_TRUST_POLICY. Missing/wrong path, absent provenance, hash mismatch, unknown trust class, or actual trust below the model-declared minimum fails closed.
- Reuse the existing trust/PIT taxonomy. Do not invent a new grade system.
- Preserve current truth: Job1 remains RESEARCH_ONLY__NOT_PIT_CERTIFIED and TW-G remains JOB2_G_GATE_BLOCKED unless real evidence independently satisfies their existing gates.

foundation_overdesign_cleanup:
- GOV64R/GOV65R introduced two active Foundation manifests: `DATA/FOUNDATION_REFERENCE_MANIFEST.csv` and `DATA/FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv`.
- Audit unique information in both. Under the approved simplified architecture, model-reference requirements belong in the existing model Version owner, data truth in DATA_CATALOG, provenance/hash in SOURCE_MANIFEST, trust taxonomy in PROJECT_DATA_TRUST_POLICY, and validation HOW in Validation skill.
- If no unique canonical fact remains after migration, retire/delete BOTH active Foundation manifests and remove all active pointers, validator branches, tests, Workspace Policy text, CURRENT/LATEST references, and CI assumptions that exist only for them.
- Do not create replacement foundation/compatibility/promotion registries. Preserve historical incident evidence only in existing RESULTS/HISTORY/backup mechanisms.

remote_ci_and_temporary_repair:
- Backup before main mutation.
- Instrument/reproduce Test-ManagedTemporaryRoot to identify the exact predicate/set mismatch on Windows CI; prove RED, minimal root-cause fix, then GREEN for flat+nested managed artifacts while unmanaged dirty tree still fails closed.
- Keep terminal remote-CI semantics: all task main changes including final result/status must be pushed first; exact final main SHA `.github/workflows/governance.yml` must conclude SUCCESS before COMPLETE. Earlier green, pending, missing, cancelled or failed does not count.
- No main mutation after exact remote green before control-plane ACK.
- If local executor lacks Actions-read auth after final push, retain the same RUNNING lock and INTERRUPT with exact candidate SHA. Do not mark BLOCKED solely for missing local token; control plane may independently verify exact SHA and terminalize only if green and main unchanged.

required_sequence:
1. Incremental audit existing model/version/candidate/freeze management. No full-repo rescan.
2. State the existing representation and minimum gaps in result/work notes before redesigning anything.
3. Backup affected files.
4. Build Validation skill using existing model representation: candidate + freeze only.
5. Add/repair model-local Reference Data Index within that existing representation.
6. Remove both redundant Foundation manifests and all active dependent governance if their facts have been fully absorbed by canonical owners.
7. Repair Windows TEMPORARY root cause test-first.
8. Ensure exact-final-head remote CI terminal guard is correct.
9. Run two independent verification passes.

verification_pass_A:
- Relevant full tests GREEN including flat+nested managed TEMPORARY and unmanaged dirty rejection.
- Validation candidate/freeze behavior tested against existing model representation.
- Every managed model data consumer/candidate/frozen entry required by existing Version rules has valid Reference Data Index coverage.
- Indexed canonical paths exist in correct DATA location; catalog/source/provenance/hash/trust checks resolve; freeze threshold enforced.
- repository ownership audit and git diff --check PASS.

verification_pass_B_reverse:
- Search for any active references to either Foundation manifest or equivalent replacement layer; no parallel authority may remain if retired.
- Search for model Versions/candidates/frozen entries consuming data without required Reference Data Index coverage.
- Search indexes for Download/TEMPORARY/local absolute/dead/wrong DATA paths, missing catalog/source/provenance, insufficient/unknown PIT/trust, hash mismatch.
- Search stale CURRENT/LATEST pointers, duplicate current authority, contradictory candidate/frozen disposition, older generation presented as current, and candidate/freeze records outside the discovered canonical Version representation.
- Verify research-only/non-PIT state was not accidentally promoted.
- Exact final main SHA governance workflow SUCCESS and no later main mutation before ACK.
- Rule Audit Total Unresolved = 0 for COMPLETE.

root_cause_output_required:
- Exact Windows TEMPORARY predicate failure.
- Existing model/version/candidate management representation and why prior discussion risked inventing a parallel structure.
- Data/version desynchronization cause: model candidate/freeze transition lacked a mandatory model-local Reference Data Index plus canonical-data/source/PIT validation gate.
- Why both Foundation manifests became redundant synchronization surfaces and how their removal/absorption reduces recurrence risk.

boundaries:
- Do not reopen Job1 selector/threshold/exit research.
- No Job2 Block A acquisition.
- No allocation/sizing/NAV/release work.
- No 2026 outcomes.
- No new agent/subagent/worker.

success:
- Existing model Version/Candidate architecture is preserved and made explicit rather than replaced without evidence.
- Validation skill provides only candidate and freeze gates.
- Model-local Reference Data Index plus existing DATA/SOURCE/TRUST owners make reference location/provenance/PIT requirements directly verifiable.
- Both redundant Foundation manifests and dependent duplicate governance are removed if no unique truth remains.
- Windows managed TEMPORARY behavior passes actual remote Windows CI.
- Exact final main SHA remotely green before COMPLETE.
- Double-check finds no unhandled active drift.

completion: GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_COMPLETE | GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_BLOCKED | GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_FAILED
