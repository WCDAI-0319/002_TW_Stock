status: COMPLETE
task_id: GOV71R-EXIT-V1-MIGRATION-PILOT-STAGED-CUTOVER-20260918
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 3cc506fddfccf5af999cc9cedc4c831c6a829de9
dispatch_parent_commit: a46fa3b6823cea2e6e2d0ac46c0509539c9d6ec4
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV71R

required_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Execute the first functional Module Version migration pilot by creating Exit V1 as a complete two-lane snapshot under the existing Architecture, while adding staged migration support so modules can be migrated one at a time without falsely declaring global CUTOVER. This task validates the new Module Version architecture end-to-end. It must not change any model rule, selector, threshold, exit parameter, research result, source/PIT classification, or Job gate.

scope_summary:
- Migrate only functional Module: Exit.
- Required lanes: Monster50 + Rapid20.
- Preserve Architecture Version: ARCH-V1-RECOVERED-20260918.
- Preserve MIGRATION_GATE_ACTIVE globally after this pilot.
- Allow validated migrated Module rows to exist under MIGRATION_GATE_ACTIVE.
- Ordinary research/Candidate/Freeze promotion remains fail-closed while MIGRATION_GATE_ACTIVE.
- Do not migrate Select, Entry, Profit, G / Market Safety, Crash, Recovery, Allocation / M, Sizing, or Portfolio / Execution in this task.
- Do not create new agents/subagents/workers.

canonical_exit_truth:
- Primary frozen Job1 truth: MODEL/JOB1_RESEARCH_FREEZE.yaml.
- Exact supporting legacy detail may be read incrementally from:
  - MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
  - MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json
  - MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
  - MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml only where needed to resolve exact deterministic semantics and only where not superseded by the later Job1 freeze.
- Frozen Exit identities must remain semantically identical to Job1:
  - Monster50 retained exit policy identity: M50_TERMINAL_40BD.
  - Rapid20 retained exit policy identity: D46-MAX-T40-20BD.
- Do not invent missing rule details. If exact deterministic Exit semantics cannot be represented without guessing, fail closed and report the exact unresolved source/contract gap instead of creating Exit V1.

target_snapshot:
Create:
MODEL/modules/Exit/V1/MODULE_VERSION.json

It must be a complete Exit Module Version snapshot and contain at minimum the existing schema-required keys:
- schema
- module = Exit
- version = V1
- architecture_version = ARCH-V1-RECOVERED-20260918
- lanes with exactly Monster50 and Rapid20
- freeze
- candidates
- reference_dependencies
- validation

Snapshot semantics:
- candidates must reflect current managed-candidate truth. Current Job1 freeze says no active managed candidates; do not convert retained/rejected/historical research evidence into Candidates.
- freeze must preserve the current frozen research status and identities without upgrading trust or release maturity.
- snapshot must explicitly preserve that Job1 is RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED where applicable.
- include provenance/evidence pointers sufficient for reverse-check, but do not duplicate mutable DATA provenance/source facts into MODEL.
- no second registry or sidecar Version authority.

reference_dependencies:
Derive exact declared dependencies from DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv consumer_scopes. For Exit the expected direct scoped dependency set currently includes:
- Exit:Monster50 -> M50_HOLD_EXIT_STATE
- Exit:Rapid20 -> R20_D46_EXIT
Do not hard-code this merely because it is stated here: the executor must derive and verify from the manifest and fail closed if canonical manifest scope differs.
No extra/unknown dependency is allowed.

migration_validation_semantics:
This task is a representation migration of an already user-approved frozen research state, NOT a new Candidate promotion and NOT a new Freeze promotion.
- Do not weaken or reinterpret the existing Candidate or Freeze profiles.
- Do not add a third Candidate/Freeze profile to SKILLS/validation/SKILL.md.
- Do not apply freeze-profile PIT eligibility as if this task were promoting a new release-quality Freeze; that would incorrectly reject the already frozen research-only Job1 state.
- The Exit V1 snapshot must nevertheless contain a completed migration/reconciliation validation record proving:
  - structure complete;
  - architecture/lane contract exact;
  - dependency-set equality PASS;
  - reference identity resolution PASS;
  - legacy frozen Exit semantics == Exit V1 semantics;
  - no Candidate creation;
  - no trust/release promotion;
  - no model parameter delta.
- If a validation skill clarification is needed, keep exactly the two managed promotion profiles (candidate/freeze) and describe migration reconciliation separately as governance migration, not as a third promotion profile.

staged_latest_model_contract:
Keep:
<!-- MODULE_VERSION_COMPOSITION: MIGRATION_GATE_ACTIVE -->

Under MIGRATION_GATE_ACTIVE, MODEL/LATEST_MODEL.md may now contain zero or more validated migrated Module rows:
| Module | Latest Version |
| Exit | MODEL/modules/Exit/V1/MODULE_VERSION.json |

Required semantics:
- rows under MIGRATION_GATE_ACTIVE are authoritative only for modules already migrated;
- pending modules remain governed by the explicit legacy migration inputs/pins until migrated;
- migrated rows never imply global CUTOVER;
- ordinary model research, Candidate formation, and Freeze promotion remain blocked globally while MIGRATION_GATE_ACTIVE unless a later explicit governance decision changes that gate;
- do not create a separate staged registry or migration-status file.

model_version_audit_repair:
Repair tools/model_version_audit.py so:
1. governance mode under MIGRATION_GATE_ACTIVE validates every composition row that is present instead of returning before row validation.
2. zero staged rows remains valid during the migration gate.
3. every staged row must satisfy the same Module, Architecture Version, required-lane, snapshot structure, dependency-set, validation-transaction, uniqueness, and dangling-pointer checks used for cutover rows.
4. --mode cutover must still fail whenever state is MIGRATION_GATE_ACTIVE.
5. CUTOVER is legal only when the LATEST composition contains exactly the full functional Module set declared by MODEL/ARCHITECTURE.md, each exactly once. A partial composition must fail CUTOVER.
6. module/lane topology continues to come only from MODEL/ARCHITECTURE.md; do not reintroduce hard-coded topology.
7. staged rows must not permit Monster50/Rapid20 as top-level Module versions.

model_reference_audit_repair:
The current model_reference_audit legacy Markdown parser is not sufficient for Module Version JSON rows after migration.
Repair it without creating duplicate authority:
- During migration gate:
  - validate migrated Module Version JSON rows directly from each snapshot's reference_dependencies;
  - continue using the legacy audit-owner block only for still-unmigrated legacy coverage.
- After final CUTOVER:
  - discover active owners solely from LATEST Module Version rows;
  - validate JSON snapshot dependency identities against canonical DATA dependency/catalog/source/trust authority;
  - do not expect a Markdown "Reference Data Index" inside MODULE_VERSION.json.
- Keep reference audit focused on identity/linkage/trust authority availability. Do not duplicate module_dependency_audit set-equality logic except by calling/reusing canonical helpers where appropriate.
- Existing candidate/freeze profile semantics remain unchanged for managed promotions.

legacy_reference_owner_handling:
Because Monster50/Rapid20 legacy detail is still needed for pending Select/Entry/Profit modules, do not remove their legacy owner paths solely because Exit migrated. Reconcile the reference-audit discovery so a migrated Exit row is validated as JSON while pending modules can still rely on explicit legacy migration owners until their own migration.
Do not allow migrated Exit truth to fall back silently to legacy files after Exit V1 exists.

reverse_equivalence_gate:
Produce an explicit semantic mapping table proving old Exit truth == new Exit V1 for:
- Monster50 frozen exit identity and all exact deterministic clauses actually required by that identity;
- Rapid20 frozen D46-MAX-T40-20BD identity and exact deterministic clauses actually required by that identity;
- lane membership;
- candidate inventory;
- research-only/PIT/release status;
- 2026 sealed boundary;
- dependency identities.
Any unresolved mismatch is BLOCKED, not "close enough."

tests_required:
Add focused tests covering at least:
- MIGRATION_GATE_ACTIVE + zero rows -> governance PASS.
- MIGRATION_GATE_ACTIVE + valid Exit V1 row -> governance PASS.
- MIGRATION_GATE_ACTIVE + invalid/dangling/wrong-lane Exit row -> governance FAIL.
- MIGRATION_GATE_ACTIVE + --mode cutover -> FAIL.
- CUTOVER + partial module set -> FAIL.
- CUTOVER + invalid top-level Monster50/Rapid20 -> FAIL.
- Architecture topology is still parsed from ARCHITECTURE.md.
- model_reference_audit can validate Module Version JSON rows.
- migrated Exit references cannot silently use only legacy owner parsing.
- exact Exit dependency set equality passes only for canonical Exit scopes.
- no managed Candidate appears in Exit V1.
- reverse-equivalence check for Exit frozen semantics.

current_status_sync:
CENTRAL/CURRENT_STATUS.md currently still says GOV70 exact-SHA CI pending even though control-plane ACK completed. Reconcile it in this task:
- preserve GOV70 as completed prior governance;
- record GOV71 pilot state/result;
- keep JOB2_G_GATE_BLOCKED;
- keep MIGRATION_GATE_ACTIVE after Exit V1;
- make clear Exit is migrated, other functional Modules remain pending;
- ordinary Job2 research remains blocked by migration gate plus existing G gate.

rule_audit:
Run Rule Audit after all changes. Explicitly check:
- no second Version/migration registry;
- no new architecture authority;
- no stale claim that the first pilot globally replaces MIGRATION_GATE_ACTIVE;
- no legacy file still claiming to be Exit authority after Exit V1;
- no contradiction between README, WORKSPACE_POLICY, ARCHITECTURE, LATEST_MODEL, Validation Skill, model audits, and CURRENT_STATUS;
- no stale retired MODULE_CONTRACTS references;
- no module-version truth copied into job/phase status files.

backup_and_hygiene:
- Backup required before governance/authority/file-architecture mutations.
- Workspace Hygiene is audit-only; do not perform unrelated cleanup.
- Do not delete legacy evidence because Exit V1 supersedes it as target authority.
- Preserve provenance and history.

report:
Create one canonical result:
RESULTS/GOV71R_EXIT_V1_MIGRATION_PILOT_STAGED_CUTOVER_20260918.md

It must include:
- Exit V1 snapshot summary;
- exact old->new semantic mapping;
- dependency derivation;
- staged migration behavior;
- validator/reference-audit changes;
- tests and Rule Audit results;
- list of still-pending functional Modules;
- confirmation Architecture Version unchanged;
- confirmation no model/research/trust/2026 outcome change;
- blockers if any.

hard_boundaries:
- No model research.
- No parameter changes.
- No Candidate creation.
- No Freeze promotion beyond representation of the already-approved frozen Job1 research state.
- No source/PIT reclassification.
- No Job2 G research.
- No 2026 outcome access.
- No bulk migration.
- No cleanup/deletion.
- No new registry.
- No new agent/subagent/worker.
- No direct mutation of gpt-dispatch except normal executor lifecycle controls.

verification:
- relevant focused tests;
- tools/model_version_audit.py --repo . --mode governance;
- tools/model_version_audit.py --repo . --mode cutover must remain blocked while MIGRATION_GATE_ACTIVE;
- tools/module_dependency_audit.py for Exit V1 declarations;
- tools/model_reference_audit.py candidate-profile linkage check as applicable without promoting candidate state;
- repository ownership audit;
- Rule Audit PASS only if Total Unresolved = 0;
- git diff --check;
- governance CI.
- final pushed exact main SHA governance.yml must be SUCCESS before terminal ACK.
- no main mutation after exact-SHA remote green before terminal ACK.

completion: GOV71R_EXIT_V1_MIGRATION_PILOT_COMPLETE | GOV71R_EXIT_V1_MIGRATION_PILOT_BLOCKED | GOV71R_EXIT_V1_MIGRATION_PILOT_FAILED
