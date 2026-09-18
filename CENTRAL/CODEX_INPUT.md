status: COMPLETE
task_id: GOV72R-FULL-MODULE-MIGRATION-TRANSACTION-20260918
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 7d13719a4118cbab1607a5cdbf5e4f9112cc7c6a
dispatch_parent_commit: 2e8b60ca53409ef65c2b9eca26717855c45d68e3
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV72R

required_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Finish the current functional Module Version migration as one fail-closed, rollback-capable transaction. Pre-check every remaining functional Module, create a durable rollback checkpoint only after pre-check is acceptable, migrate every READY Module in one batch, run full post-check/post-audit, and accept only if all acceptance checks pass. Any post-migration NG must restore the repository to the backup checkpoint so no failed partial migration remains current truth.

transaction_name:
MODULE_MIGRATION_TRANSACTION_V1

architecture:
- MODEL/ARCHITECTURE.md remains the sole Model Architecture + Module Contracts authority.
- Architecture Version must remain ARCH-V1-RECOVERED-20260918 unless pre-check finds an actual topology contradiction; such contradiction is BLOCKED, not permission to change Architecture in this task.
- Functional Modules are derived only from ARCHITECTURE.md.
- Exit V1 is already migrated and must be preserved exactly unless the transaction rolls back to its pre-task state.
- Monster50 and Rapid20 remain lanes/submodels, never top-level Module Versions.
- Do not create any new registry, migration-status file, owner registry, or parallel truth layer.

remaining_modules_to_precheck:
- Select
- Entry
- Profit
- G / Market Safety
- Crash
- Recovery
- Allocation / M
- Sizing
- Portfolio / Execution

precheck_phase:
PRE-CHECK MUST BE READ-ONLY with respect to canonical main truth. Do not mutate MODEL/LATEST/governance/data/model files before pre-check concludes.

For each remaining Module, produce a deterministic readiness record containing:
- module name;
- required lanes from MODEL/ARCHITECTURE.md;
- exact current/frozen truth owner(s);
- exact current/frozen identity;
- exact deterministic rules/parameters required to reconstruct the current state;
- managed Candidate inventory/disposition;
- complete effective dependency identities derived from DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv;
- source/PIT/release maturity;
- 2026 holdout state;
- legacy/current conflicts if any;
- reverse-equivalence method;
- readiness = READY | NOT_READY;
- blocker(s), with exact path/evidence if NOT_READY.

READY requires all of:
1. one unambiguous current/frozen state can be identified without guessing;
2. exact deterministic semantics/parameters required for the current state are available;
3. Candidate/Freeze disposition is explicit;
4. dependency set is derivable exactly from canonical manifest consumer scopes;
5. old -> new equivalence can be checked deterministically;
6. no trust/PIT/release upgrade is required to represent the existing state;
7. no architecture/topology change is required;
8. no 2026 outcome access is required.

NOT_READY means no migration for that Module. Do not invent a V1.

transaction_entry_gate:
- If any remaining Module is NOT_READY because current truth is ambiguous or incomplete, do NOT start the migration batch.
- Instead produce a PRECHECK_BLOCKED result with the exact blockers and leave current repository truth unchanged except the terminal audit/result/status evidence required to record the block.
- The user's intent is to finish this migration now, so pre-check should exhaust existing canonical/recovered evidence incrementally before declaring NOT_READY; however no guessing is allowed.
- Do not turn this into new research. Recover only existing current/frozen truth.

precheck_expected_attention:
Explicitly examine known likely ambiguity boundaries:
- Select vs Entry ownership for Monster50/Rapid20;
- Profit vs Exit ownership, especially Monster50 D42/D43/D44/D69/D72 and Rapid20 D46 family;
- G / Market Safety frozen engine vs currently blocked historical/source coverage;
- Crash and Recovery recovered strong-prior/current-state boundary;
- Allocation / M, Sizing, and Portfolio / Execution where Job1 may explicitly say NOT_JOB1 or no current release state.
A missing active strategy state may still be representable as an explicit canonical "not assigned/not active/not authorized" current state if and only if existing authority clearly says so and the target Module Version schema can represent it without inventing a rule.

precheck_artifact:
Create one machine-readable/readable precheck artifact only after the read-only analysis is complete:
RESULTS/GOV72R_MODULE_MIGRATION_PRECHECK_20260918.md
If writing this result would technically mutate main before the backup checkpoint, stage it locally but do not commit/push it until after the backup checkpoint is established. The logical PRE-CHECK must remain based on the exact dispatch_base_commit.

backup_checkpoint_phase:
Run only if pre-check permits the migration batch.

Create a durable rollback node BEFORE any migration mutation:
- exact pre-migration main SHA;
- timestamped HISTORY/backup folder;
- copy every file that may be modified by the migration transaction, preserving relative paths;
- include MODEL/LATEST_MODEL.md, all active authority files to be synchronized, validators/tests/skills if modified, current status, README/AGENTS/WORKSPACE_POLICY if modified, and all pre-existing Module Version snapshots affected;
- record SHA-256/pre-change hashes;
- record Architecture Version and LATEST composition;
- record exact rollback instructions;
- update HISTORY/backup/BACKUP_HISTORY.md;
- create a dedicated backup checkpoint commit whose message clearly identifies GOV72R PRE-MIGRATION BACKUP CHECKPOINT.
- Push this backup checkpoint to main before migration mutation so the rollback node is durable and remotely recoverable.
- Record its exact commit SHA as rollback_checkpoint_sha.

The backup checkpoint may contain only backup/checkpoint evidence and the precheck result/status needed to establish the transaction gate. It must not contain migrated Module truth.

migration_phase:
After durable backup checkpoint exists, migrate ALL Modules marked READY by pre-check in one batch.

For each migrated Module:
- create MODEL/modules/<Module>/V1/MODULE_VERSION.json unless an existing validated V1 already exists (Exit);
- complete snapshot with architecture_version, exact required lanes, current Freeze/current-state representation, managed Candidates, exact reference_dependencies, and migration reconciliation validation;
- preserve research-only/non-PIT/release/blocked/not-authorized states exactly;
- never promote Candidate, Freeze, release, or trust maturity;
- never change formulas, parameters, selectors, thresholds, or current job ownership;
- copy unchanged lane state into the complete snapshot where applicable;
- migrated Module truth becomes authoritative through LATEST; legacy files remain evidence/history/pins and must not remain competing current owners.

Exit:
- preserve MODEL/modules/Exit/V1/MODULE_VERSION.json exactly unless a validation bug is discovered.
- If Exit requires mutation to pass the transaction, treat that as a precheck conflict and BLOCK rather than silently revising its semantics.

LATEST behavior:
- During local migration/post-check, MIGRATION_GATE_ACTIVE may remain while validating the batch.
- If and only if post-check proves every functional Module declared by ARCHITECTURE has one valid complete Version row, convert MODEL/LATEST_MODEL.md to global CUTOVER.
- CUTOVER composition must contain exactly the full functional Module set from ARCHITECTURE, each exactly once.
- No partial CUTOVER.
- At accepted global CUTOVER, legacy reference-audit owner fallback must be retired from active discovery; legacy artifacts remain evidence/history only.

special_current-state_representation:
Do not fabricate "frozen models" where the current truth is explicitly no active Job1/Job2 model.
Where authority clearly states states such as NOT_JOB1, NOT_ASSIGNED, NOT_AUTHORIZED, BLOCKED, or no released portfolio model, a V1 may represent that exact current state only if:
- the state is explicit in existing authority;
- its semantics are deterministic;
- the snapshot does not imply a model rule exists when it does not;
- dependency declarations reflect actual effective dependencies of that state;
- reverse-equivalence proves no new strategy semantics were introduced.
If this cannot be represented under the current Module Version schema without lying, mark that Module NOT_READY and BLOCK the batch.

postcheck_phase:
After all migration mutations are complete, run POST-CHECK before any migration commit is pushed.

POST-CHECK must verify:
1. full functional Module set in LATEST exactly equals ARCHITECTURE topology;
2. every Module snapshot schema/Architecture Version/lanes is exact;
3. all dependency sets equal canonical manifest-derived effective scopes;
4. model_reference_audit resolves Module Version JSON owners without legacy fallback for migrated modules;
5. Candidate inventory/dispositions are identical to pre-migration truth;
6. Freeze/current-state identities and exact rules/params are semantically identical to pre-migration truth;
7. source/PIT/release maturity is unchanged;
8. 2026 remains sealed;
9. Job1 frozen research truth is unchanged;
10. Job2 G gate and ownership boundaries are unchanged except representation pointers;
11. no duplicate authority/second truth remains active;
12. no stale legacy owner still claims current Module authority after global CUTOVER;
13. no retired MODULE_CONTRACTS references or legacy top-level Monster50/Rapid20 Version semantics remain active;
14. no module is missing from CUTOVER;
15. no extra module exists;
16. README, AGENTS, WORKSPACE_POLICY, ARCHITECTURE, Validation Skill, LATEST, CURRENT_STATUS, tools, tests, CI wiring, and Rule Audit remain mutually consistent;
17. repository ownership/folder placement remains valid;
18. git diff --check passes.

mandatory_postchecks:
- tools/model_version_audit.py --repo . --mode governance
- tools/model_version_audit.py --repo . --mode cutover
- tools/model_reference_audit.py --repo . --profile candidate
- tools/module_dependency_audit.py for every migrated Module/lanes
- tools/repository_ownership_audit.py
- tools/foundation_integrity_audit.py if present/applicable
- full relevant governance test suite
- all focused module migration/equivalence tests added by this transaction
- Rule Audit using current SKILLS/rule_audit/SKILL.md
- Workspace Hygiene audit
- git diff --check

postcheck_result:
Create:
RESULTS/GOV72R_FULL_MODULE_MIGRATION_POSTCHECK_20260918.md
It must include a Module-by-Module equivalence matrix and all mandatory Rule Audit counts.

accept_or_rollback:
IF POST-CHECK PASS:
- commit migration as one accepted migration transaction (one or more local commits are okay, but final accepted main history must clearly retain the backup checkpoint ancestor);
- push final migration result to main;
- run exact-SHA governance CI;
- only exact final main SHA SUCCESS permits terminal ACK.

IF ANY POST-CHECK NG:
- DO NOT push failed migration mutations.
- restore the complete working tree/index to rollback_checkpoint_sha, preserving only separately authorized failure evidence in a way that does not reintroduce migration truth;
- verify rollback equivalence:
  - MODEL/LATEST_MODEL.md exactly matches checkpoint;
  - all Module Version files and governance owners match checkpoint;
  - Architecture Version matches;
  - git diff against rollback_checkpoint_sha contains no migration mutations;
- create a failure/blocker result that records the NG findings and rollback verification without making failed migration truth current;
- push only the rollback-safe failure evidence/status if needed;
- terminal status BLOCKED or FAILED, never COMPLETE.

rollback_semantics:
Rollback is a full transaction rollback, not selective patching of failing Modules after post-check. If the batch migration reaches POST-CHECK and any acceptance item fails, return to the backup checkpoint. A new authorized transaction would be required to try again.
Pre-check NOT_READY stops before backup/migration and therefore needs no rollback.

interruption_rule_repair:
Update CENTRAL/WORKSPACE_POLICY.md in this transaction so executor interruption semantics match the user's instruction:
- PENDING only for genuine user decision/input.
- INTERRUPTED only when:
  1. an external verification/result is genuinely not yet available (for example exact-SHA remote CI),
  2. an external dependency/input is genuinely unavailable,
  3. the execution environment/session is involuntarily or unavoidably ending and cannot continue,
  4. a recoverable blocker requires a future resume but no user decision is yet required.
- Completing a phase, creating a backup, making a checkpoint, long task duration, token/context conservation, or simply preferring to stop are NOT valid reasons to voluntarily INTERRUPT.
- Once ACTIVE, continue through PRE-CHECK, backup, migration, post-check, local tests, commit/push until a genuine external/user/blocker gate or terminal state.
- Exact-SHA CI wait remains a valid intentional INTERRUPTED point because the remote result is external and not yet available.
- Keep Continue semantics for genuine PENDING/INTERRUPTED states.
Update README wording only if needed to remain consistent; do not duplicate the detailed rule there.

validation_skill:
Preserve exactly Candidate and Freeze promotion profiles.
Keep migration reconciliation as a governance representation transaction, not a third promotion profile.
Add only minimal procedure text if needed to reference the PRE-CHECK -> BACKUP -> MIGRATE -> POST-CHECK -> ACCEPT/ROLLBACK transaction; do not duplicate this dispatch's detailed checklist into the skill unless it is a durable reusable rule.

rule_audit_durable_check:
Ensure Rule Audit recognizes:
- accepted Module migration requires precheck/readiness, rollback checkpoint, postcheck, and no unresolved authority conflict;
- partial/failed migration truth after a rollback-required NG is a governance failure.
Do not copy model semantics into Rule Audit.

current_status:
Current main status still says GOV71 exact remote CI pending although GOV71 terminal ACK is complete.
Synchronize this during GOV72:
- GOV71 completed;
- GOV72 current transaction state/result;
- preserve JOB2_G_GATE_BLOCKED and 2026 holdout;
- if global CUTOVER succeeds, state it precisely;
- if precheck BLOCKED or transaction rolls back, state existing staged Exit-only migration remains current truth.

report:
Create one canonical terminal result:
RESULTS/GOV72R_FULL_MODULE_MIGRATION_TRANSACTION_20260918.md

Include:
- precheck outcome for every remaining Module;
- rollback checkpoint SHA if migration started;
- modules migrated;
- old->new semantic equivalence;
- final LATEST state;
- whether global CUTOVER occurred;
- postcheck results;
- Rule Audit counts;
- interruption-rule repair;
- rollback evidence if NG;
- confirmation no research/parameter/PIT/release/2026 outcome change.

hard_boundaries:
- No new strategy research.
- No parameter tuning.
- No new Candidate formation.
- No Freeze promotion.
- No source/PIT reclassification.
- No 2026 outcome access.
- No new Architecture Version unless task BLOCKS for contradiction; do not change topology here.
- No new registry.
- No cleanup/deletion of evidence.
- No new agent/subagent/worker.
- Do not force-push or rewrite remote main history.
- Failed migration mutations must never be pushed.
- Backup checkpoint may be pushed because it is the durable rollback node.

terminal_gate:
- exact final pushed main SHA governance.yml SUCCESS required for COMPLETE.
- if waiting on exact-SHA CI, INTERRUPTED is allowed and should be the only planned voluntary interruption.
- no main mutation after exact-SHA remote green before terminal ACK.

completion:
GOV72R_FULL_MODULE_MIGRATION_COMPLETE
GOV72R_FULL_MODULE_MIGRATION_PRECHECK_BLOCKED
GOV72R_FULL_MODULE_MIGRATION_ROLLED_BACK_BLOCKED
GOV72R_FULL_MODULE_MIGRATION_FAILED
