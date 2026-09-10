# Single-Writer Download Intake Workflow Change Spec

Status: `USER_APPROVED_BOOTSTRAP_TASK`
Date: 2026-09-10
Task ID: `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17`
Recommended Codex model: `GPT-5.6 Sol`

## 1. Objective

Restore a clean single-writer repository architecture while preserving the convenience of GPT remote handoff delivery.

Target architecture:

`User -> GPT research/design -> DATA/Download/GPT_HANDOFF_* -> Codex/local intake -> canonicalize/verify/execute -> GitHub main`

After migration:

- GPT/PGT may READ the repository broadly as needed.
- GPT/PGT may WRITE through GitHub only under `DATA/Download/**`.
- Everything under `DATA/Download/**` is non-authoritative ingress until Codex/local intake validates and materializes it.
- Codex/local executor is the sole canonical writer for `CENTRAL/**`, `MODEL/**`, `CODE/**`, `RESULTS/**`, `HANDOFF.md`, `README.md`, `AGENTS.md`, `SKILLS/**`, and other formal repository paths.
- GPT must not directly author or transition `CENTRAL/CODEX_INPUT.md` or `CENTRAL/CODEX_JOB_STATE.md` after this bootstrap.
- The user's normal operation remains exactly: GPT prepares a package; user says `do job` in Codex.

This task changes workflow/governance infrastructure only. It must not perform Job 1 model research, CA research, D23, TW-G, Rapid20, Job 2, or 2026 work.

## 2. Why this migration is required

The current repo policy already states that ChatGPT/PGT dispatches/orchestrates and Codex/local executor performs repository implementation, while `DATA/Download/` is the GPT -> Codex ingress lane. However current tooling still requires GPT-side canonical READY mutations in `CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md` before `do job` can execute.

That creates two formal writers and allows GPT-side research conclusions to bypass local backup, tests, canonicalization, and Rule Audit.

The migration must remove that contradiction.

## 3. Bootstrap constraint

Current `tools/do_job_preflight.ps1` requires both canonical control files to be READY. This task is therefore the final one-time old-style bootstrap transaction.

Do not preserve this bootstrap exception as a normal future path.

After successful migration, a future GPT handoff must require only files under `DATA/Download/**`; no GPT-authored canonical READY commit is permitted.

## 4. Read first

Follow normal repo recovery order:

1. `README.md`
2. `AGENTS.md`
3. `CENTRAL/SPEC.md`
4. `CENTRAL/ROADMAP.md`
5. `CENTRAL/CURRENT_STATUS.md`
6. `HANDOFF.md`
7. `CENTRAL/WORKSPACE_POLICY.md`

Then read:

- `tools/do_job_preflight.ps1`
- `tools/watch_codex_input.ps1`
- `start_watcher_sync.bat` if present/relevant
- `SKILLS/backup/SKILL.md`
- `SKILLS/rule_audit/SKILL.md`
- this full Download package.

## 5. Phase 0 — Preflight

Before mutation:

- confirm repository identity `WCDAI-0319/002_TW_Stock` and branch `main`;
- confirm current task ID is exactly `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17`;
- confirm working tree is clean except approved generated local runtime state;
- confirm this Download package is the only intended ingress package for this bootstrap;
- confirm 2026 and Run One boundaries remain untouched;
- confirm no model task is active in parallel.

If a conflicting task or unexpected canonical change is present, STOP and report rather than merge assumptions.

## 6. Phase 1 — Mandatory Backup Skill before governance mutation

This task changes workflow/governance and therefore MUST execute `SKILLS/backup/SKILL.md` before the first canonical mutation.

Backup every pre-change file that will be touched, including at minimum when modified:

- `README.md`
- `AGENTS.md`
- `CENTRAL/WORKSPACE_POLICY.md`
- `tools/do_job_preflight.ps1`
- `tools/watch_codex_input.ps1` if changed
- `start_watcher_sync.bat` if changed
- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `CENTRAL/CURRENT_STATUS.md`
- `HANDOFF.md`
- any other governance/workflow file added to scope.

Create one timestamped folder under `HISTORY/backup/`, preserve paths/hashes/provenance, write `BACKUP.md`, and update `HISTORY/backup/BACKUP_HISTORY.md`.

Do not mutate governance first and back it up afterward.

## 7. New ingress package contract

Future GPT package root:

`DATA/Download/GPT_HANDOFF_<timestamp>_<slug>/`

Required files:

### 7.1 `HANDOFF_MANIFEST.md`

Minimum metadata before the first heading:

- `status: PROPOSED`
- `handoff_id`
- `task_id`
- `target_repo`
- `target_branch`
- `created_by: GPT`
- `created_at`
- `authority: NON_CANONICAL_INGRESS`

The manifest must list every package file. Local intake should calculate/record actual file hashes in its durable intake receipt; GPT-supplied hashes may be checked when present but are not the sole trust boundary.

### 7.2 `PROPOSED_CODEX_TASK.md`

Required future package file containing the complete executable task contract. It is a proposal, not authority, until local intake validates it.

### 7.3 Optional supporting files

Examples:

- `RESEARCH_SYNTHESIS.md`
- `DECISIONS.md`
- `PROPOSED_CHANGES/**`
- `SOURCE_EVIDENCE/**`
- CSV/JSON evidence.

All optional files must receive an explicit intake disposition. No file may silently disappear.

## 8. Local intake semantics

Implement a small isolated intake helper rather than turning `do_job_preflight.ps1` into an unbounded monolith. Preferred shape:

`tools/intake_gpt_handoff.ps1`

`do_job_preflight.ps1` may call it or share a small helper, but the user-facing command remains `do job`.

### 8.1 `do job` future flow

Required logical flow:

1. verify clean local state;
2. `git pull --ff-only origin main`;
3. inspect remote changes since pre-pull HEAD;
4. if an existing legitimate canonical READY task is active, do not ingest another package;
5. otherwise scan `DATA/Download/` for GPT handoff packages;
6. require exactly one valid unconsumed package for automatic intake;
7. validate package schema, repo, branch, task identity, and non-authoritative status;
8. validate that the GPT delivery did not modify paths outside `DATA/Download/**` in the ingress transaction;
9. intake/canonicalize package content locally;
10. materialize local `CENTRAL/CODEX_INPUT.md` and matching `CENTRAL/CODEX_JOB_STATE.md` from the validated task proposal;
11. run the requested task in the same `do job` session;
12. update canonical result/state/handoff files locally;
13. verify and run required audits;
14. consume/delete the transient Download package;
15. verify `DATA/Download/` empty;
16. commit and push canonical results;
17. STOP at the requested review gate.

The user must not need to run a separate `ingest`, `prepare`, or `arm` command.

### 8.2 Fail-closed intake rules

STOP without executing when any of these occurs:

- zero handoff packages and no canonical READY task;
- more than one unconsumed GPT handoff package;
- missing/malformed manifest;
- missing `PROPOSED_CODEX_TASK.md`;
- task ID mismatch;
- repo/branch mismatch;
- package declares itself canonical/authoritative;
- unexpected path traversal or file outside package root;
- active canonical task already exists;
- dirty working tree before pull/intake;
- GPT ingress transaction changed any path outside `DATA/Download/**` under the new workflow;
- proposed change conflicts with current explicit user instruction or higher repo authority;
- knowledge-ingest disposition is incomplete.

Invalid intake must not partially mutate canonical files.

## 9. Knowledge preservation contract

This is a core requirement, not an optional report.

Before deleting a GPT handoff package, Codex/local must produce a durable intake receipt/audit that accounts for every substantive package file and important decision.

Create a compact durable report, for example:

`RESULTS/GPT_HANDOFF_INGEST_AUDIT_<task_id>.md`

For every file or substantive decision classify one disposition:

- `CANONICALIZED`
- `EVIDENCE_PRESERVED`
- `SUPERSEDED_WITH_REASON`
- `REJECTED_WITH_REASON`
- `DEFERRED_WITH_POINTER`

The report must identify the final canonical/evidence destination or explicit reason for non-promotion.

Hard rule:

> No substantive GPT research/decision may be deleted from Download solely because Codex executed only one subset of the proposal.

If a useful decision is not part of the immediate code execution, preserve it in the correct durable research/decision artifact with authority labeling, or record an explicit deferred pointer.

## 10. Canonical authority rules

`DATA/Download/**` never owns project truth.

Files under `PROPOSED_CHANGES/**` must never be blindly copied over canonical files. Codex/local must:

- read the current canonical target;
- diff/reconcile the proposal;
- apply user instruction and authority precedence;
- preserve useful content;
- reject stale/superseded/conflicting content explicitly;
- update canonical file only after this reconciliation.

After migration, GPT direct writes to these paths are prohibited by repo contract:

- `CENTRAL/**`
- `MODEL/**`
- `CODE/**`
- `RESULTS/**`
- `HANDOFF.md`
- `README.md`
- `AGENTS.md`
- `SKILLS/**`
- `tools/**`
- `HISTORY/**`
- all other non-Download formal paths.

This is a workflow enforcement contract inside this repository. Do not claim it is a GitHub permission-level sandbox unless a separate GitHub identity/ruleset is later configured.

## 11. Control-file semantics after migration

`CENTRAL/CODEX_INPUT.md` remains the human-readable local/canonical execution record, but GPT no longer writes it directly.

`CENTRAL/CODEX_JOB_STATE.md` remains its machine transaction state, but GPT no longer writes it directly.

Local intake owns creating/updating the matching pair.

At minimum preserve:

- matching `task_id`;
- `input_path`;
- `input_hash_or_blob` matching the materialized canonical input;
- target repo/branch;
- status transition consistency.

No remote dual-writer READY transaction is part of the normal post-migration path.

## 12. Watcher treatment

Current watcher is optional and watches canonical `CODEX_INPUT` changes. Under the new workflow GPT no longer changes that remote file.

Choose the smallest coherent treatment and document it:

Preferred minimal option:

- keep `do job` as the only supported GPT-ingress execution path;
- mark `watch_codex_input.ps1` / `start_watcher_sync.bat` as legacy/compatibility diagnostics for canonical control state, not GPT handoff intake;
- do not claim the watcher detects new GPT handoff packages unless it is actually updated and tested to do so.

Do not expand this task into an unnecessary watcher rewrite unless required for consistency.

## 13. TDD / verification requirements

Because behavior changes, create tests before implementation for the new intake behavior and observe the relevant pre-change failure where feasible.

Tests must exercise real filesystem/git behavior in an isolated temporary test repo or equivalent controlled fixture. Avoid tests that call the same code for expected and actual values.

At minimum verify:

1. valid Download-only handoff + no canonical READY -> intake becomes executable;
2. user still needs only `do job`, no second intake command;
3. malformed manifest -> STOP with no canonical mutation;
4. missing proposed task -> STOP;
5. multiple unconsumed handoffs -> STOP;
6. repo/branch/task mismatch -> STOP;
7. dirty working tree -> STOP;
8. existing active canonical READY task blocks new intake;
9. GPT ingress that changes a non-Download path -> STOP under the new mode;
10. a valid package materializes matching CODEX_INPUT/JOB_STATE locally;
11. input hash/state match after materialization;
12. every package file receives a knowledge-ingest disposition before deletion;
13. Download package is removed only after durable ingestion succeeds;
14. final successful checkpoint requires `DATA/Download/` empty;
15. invalid intake leaves canonical state unchanged;
16. existing ordinary repo/model tests still pass.

Record exact commands and pass/fail counts in the final report.

## 14. Files expected to change

Expected primary changes:

- `CENTRAL/WORKSPACE_POLICY.md`
- `README.md`
- `AGENTS.md` only as a thin high-visibility protected-rule pointer if needed
- `tools/do_job_preflight.ps1`
- new `tools/intake_gpt_handoff.ps1` or equivalent focused helper
- workflow tests/fixtures
- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`
- `CENTRAL/CURRENT_STATUS.md`
- `HANDOFF.md`
- `RESULTS/GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_MIGRATION_20260910.md`
- `RESULTS/GPT_HANDOFF_INGEST_AUDIT_GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17.md`
- final Rule Audit report.

Change watcher files only if needed by the coherent minimal design.

Do not touch model/data research files except reading them to preserve current project state.

## 15. Interaction / regression review

Explicitly review interactions with:

- `DATA/Download` cleanup hard gate;
- `do job` pull/preflight flow;
- manual dispatch compatibility;
- current watcher behavior;
- backup requirement;
- Rule Audit requirement;
- `check and push` / checkpoint semantics if referenced by repo rules;
- recovery read order;
- current Job 1 review state.

The migration must not accidentally authorize the pending CA-censored research gate or any model work.

## 16. Mandatory final Rule Audit — LAST GOVERNANCE GATE

After implementation, tests, documentation, state reconciliation, and Download consumption are complete, run `SKILLS/rule_audit/SKILL.md` over the changed governance/workflow surface.

This Rule Audit is mandatory even if all functional tests pass.

Create:

`RESULTS/GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_RULE_AUDIT_20260910.md`

The report must include the full required count table from the repo Rule Audit skill:

- Semantic Conflicts
- Logic Conflicts
- AGENTS Conflicts
- WORKSPACE_POLICY Conflicts
- README Responsibility Violations
- Rule/Authority Duplications
- Responsibility Overlaps
- Legacy Residues
- Wrong-location Artifacts
- Version/Generation Conflicts
- Dead/Stale References
- Missing Registrations/Documentation
- Orphan/Redundant Artifacts
- Unexpected Conflicts
- Repairs Applied
- User Decisions Required
- Total Unresolved
- Status

Hard gate:

- `PASS` only when `Total Unresolved = 0`.
- If Rule Audit is `NG`, repair and rerun the audit before calling the migration complete.
- If unresolved issues require user judgment, STOP and report them; do not silently choose.
- Do not claim success based only on tests.

The final pushed state must contain the PASS audit report.

## 17. Final migration verification

Before final commit/push verify all of:

- future GPT handoff can be delivered with writes under `DATA/Download/**` only;
- a Download-only valid handoff can be executed by the user's single `do job` command;
- canonical CODEX_INPUT/JOB_STATE are local-intake materializations, not required GPT remote writes;
- GPT proposals are explicitly non-authoritative before intake;
- knowledge-ingest audit prevents useful GPT decisions from disappearing;
- multiple/malformed/conflicting packages fail closed;
- non-Download GPT ingress is rejected by the new workflow contract/preflight;
- Download is empty at final checkpoint;
- backup exists for this governance migration;
- functional tests pass with fresh output;
- full relevant repo test suite passes;
- Rule Audit PASS with `Total Unresolved = 0`;
- no model research or 2026 outcome was executed;
- no follow-on task was automatically created.

## 18. Required migration report

Create:

`RESULTS/GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_MIGRATION_20260910.md`

It must answer:

1. exact old workflow and failure mode;
2. exact new workflow;
3. files changed;
4. how `do job` performs Download intake;
5. package schema;
6. how invalid/multiple packages fail closed;
7. how canonical CODEX_INPUT/JOB_STATE are materialized;
8. how GPT knowledge preservation is guaranteed/audited;
9. watcher disposition;
10. backward/bootstrap behavior and confirmation that old GPT canonical READY writes are no longer normal workflow;
11. exact test commands/results;
12. backup location;
13. Rule Audit report/status/counts;
14. remaining limitations, including that same-repo path restriction is workflow-level rather than GitHub credential-level hard isolation.

## 19. Hard boundaries

- No Monster50 research/tuning.
- No CA-censored research gate decision implementation.
- No D23.
- No TW-G/G.
- No Rapid20.
- No Job 2.
- No 2026 outcomes.
- Run One remains read only.
- No unrelated refactor.
- No autonomous follow-on.

## 20. Completion state

End in exactly one:

- `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_READY_FOR_GPT_REVIEW`
- `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_BLOCKED`

Update canonical state/recovery files consistently, push the verified migration and Rule Audit report, then STOP for GPT review.
