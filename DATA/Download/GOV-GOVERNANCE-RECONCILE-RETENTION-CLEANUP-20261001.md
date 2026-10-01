status: USER_AUTHORIZED_REOPEN
task_id: GOV-GOVERNANCE-RECONCILE-RETENTION-CLEANUP-20261001
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
dispatch_base_commit: 6c37f408baf1846d7003bda6a41d7bf260ac8749

# User-authorized one-shot governance reconciliation and retention cleanup

This ingress is the executable condensed form of the user-reviewed V2 plan.
The task is ONE-SHOT. It MUST NOT publish or trigger any follow-on governance READY.

## Objective

Preserve verified correctness fixes; remove or roll back speculative/noncritical governance expansion; add anti-self-expansion governance boundaries; and clean repository byproducts, superseded governance artifacts, redundant evidence, old backups, consumed ingress and completed temporary artifacts using an exact retention manifest.

Do not change the research model, research conclusions, KPI, Job design, G semantics, holdings ceiling, 2026 seal, Freeze/production authority, or research baseline.

## Four hard constraints

1. Cleanup is driven by an exact file-level retention manifest.
   - Classify every candidate path as KEEP / COMPACT / DELETE / NEEDS_REVIEW.
   - NEEDS_REVIEW is preserved.
   - A folder may be deleted only when all contained rows/files are individually DELETE.
   - Location under DATA, old age, or lack of a direct pointer is never sufficient by itself.
   - Before DELETE confirm no current model reproducibility, Job replay, PIT/source provenance, model-lineage, Research Knowledge Registry, or unique non-rebuildable evidence dependency.

2. Before destructive work, verify the actual local workspace.
   - If uncommitted/untracked bytes exist, preserve them OUTSIDE the repo and verify readback/restore before deletion.
   - If the worktree is clean, record that fact; do not create gratuitous snapshots.
   - Existing tracked Git history is a rollback source, but do not assume untracked bytes exist in history.

3. Use only existing lifecycle states.
   - No new SUPERSEDED/ABORTED state machine.
   - Do not redesign lifecycle as part of cleanup.

4. Completion restores research eligibility only.
   - Do not start replay or research.
   - Do not blindly write Job4.5/V4/next-research examples as facts.
   - Before terminal, re-read current SPEC, ROADMAP, MAINLINE_AUTHORIZATION, ACTIVE_JOB_CONTRACT, CURRENT_STATUS and current research/model authority.
   - Terminal state only says governance cleanup completed and research is eligible for a separate future formal dispatch if canonical authority supports it.

## Keep

Keep current canonical truth and minimum reproducibility-critical evidence:
- GOVAUTO2 canonical SPEC / ROADMAP / Job rules / KPI / 0050 / <=15 holdings / G gate.
- GPT-6.1 Sol routing.
- SOL_HIGH / SOL_XHIGH auto; Astra/Pro manual-only.
- Dot = continuity supervisor only.
- Codex = canonical single writer.
- main = durable canonical truth.
- Active model/source/PIT/replay/lineage evidence actually required by current canonical authority.
- Unique non-rebuildable evidence.

Keep only minimal implementation + minimal permanent regression tests for verified execution bugs:
- actual execution-checkout identity/readiness;
- native Git/push failure must not report EXECUTE/COMPLETE;
- exact task/input/base/thread/target ownership;
- only own task/lock may be mutated;
- same-lock INTERRUPTED/CONTINUE correctness;
- actually reproduced exact-ref/publication race correctness;
- necessary durable publication readback.

Do not treat all existing post-Dot hardening as automatically KEEP. Every implementation must justify itself against verified correctness.

## Roll back / downgrade unless proven necessary for current correctness

Candidates include:
- generic relocation framework and row-level relocation gate;
- generic backup-move machinery created for a single incident;
- secure idle/released-writer proof as a normal research prerequisite;
- host/queue observability capability as a research blocking gate;
- implementation/pseudocode duplicated into policy;
- audit-only framework;
- reviewer scratch tooling;
- duplicate validators;
- repeated red/green harnesses;
- generic infrastructure created from a theoretical edge case;
- superseded OpenClaw-specific active governance;
- superseded Action10 hard-gate governance;
- superseded fixed-architecture Job5 governance;
- stale control-plane experiments;
- legacy active-looking contracts that are fully superseded.

A file containing both verified bug-fix behavior and speculative framework behavior must be slimmed, not blindly deleted.

## Governance anti-self-expansion rules

Research/implementation same-Job continuation may remain autonomous where canonical Job authority permits it.

Governance behavior is different:
- A governance task may retry/repair/resume/wait for CI INSIDE the same authorized task.
- After governance terminal, Dot/supervisor MUST NOT publish another governance READY automatically.
- Audit -> repair -> acceptance -> repair recursion is prohibited.
- A new governance task requires a new explicit user command.
- Scope expansion to a generic framework/service/protocol must be recorded as PROPOSED_SCOPE_EXPANSION and not implemented without explicit user approval.

Finding classes:
- EXECUTION_BLOCKER: wrong writer, wrong authority, false EXECUTE, false COMPLETE, lock ownership corruption, canonical mutation/data corruption, deterministic execution-safety failure.
- HARDENING, CAPABILITY_GAP, EVIDENCE_ONLY, BACKLOG: do not block research by default.
- Unsupported observability is not itself proof that research must remain HOLD.

## Evidence budget

For future governance tasks, default durable output is:
- one human result;
- one machine manifest;
- necessary code;
- necessary tests;
- necessary policy/contract changes;
- one minimal rollback/backup manifest only when current policy truly requires it;
- unique non-rebuildable evidence.

Do not keep in current repo unless uniquely required:
- fixture stdout/stderr;
- per-transaction JSON traces;
- reviewer scratch scripts;
- duplicate source copies;
- repeated red/green logs;
- repeated CI excerpts;
- disposable native test repos;
- rebuildable machine outputs.

Prefer TEMPORARY/CI artifact/repo-external storage for disposable evidence, with compact hash/pointer only where useful.

## Retention audit

Scan the whole repository, not only Dot-era paths.

Build an exact retention manifest with at least:
- path;
- current owner;
- live references;
- unique-evidence status;
- rebuildability;
- current Job/model dependency;
- model reproducibility dependency;
- PIT/source provenance dependency;
- Research Knowledge Registry dependency;
- age/supersession;
- rollback value;
- disposition KEEP/COMPACT/DELETE/NEEDS_REVIEW;
- reason.

Explicit audit candidates include, but are not limited to:
- DATA/derived/gov_ai_dot61_postcheck_20261001/**
- DATA/derived/gov_execution_recovery_guards_20261001/**
- DATA/derived/gov_recovery_acceptance_20261001/**
- DATA/derived/gov_ai_routing_dot61_20261001/**
- other governance/audit byproducts;
- old intermediate/rebuildable DATA outputs;
- consumed DATA/Download;
- completed TEMPORARY;
- stale RESULTS used only as superseded audit evidence;
- obsolete governance docs/tools/tests;
- redundant HISTORY/backup snapshots.

DELETE only exact manifest rows. NEEDS_REVIEW stays.

## Backup retention

The target steady state is:
- latest valid rollback path;
- major milestone backups only;
- unique-evidence backups only.

Redundant same-day governance repair/acceptance backups, micro-fix backups, and backups fully covered by a newer valid rollback path are deletion candidates.

Do not create another large backup tree merely to delete old backup trees. Follow current backup policy minimally until this task lawfully simplifies it. If current rules force a new backup, keep it minimal and include it in final retention review.

## DATA/Download and TEMPORARY

- DATA/Download is transport inbox only. Consumed ingress should be removed.
- TEMPORARY should be empty or contain only current recovery-value entries with clear expiry at terminal.
- Neither location is canonical archive.

## Execution phases

0. Freeze:
   - No research.
   - No second executor.
   - No automatic governance follow-on.
   - Verify exact main / dispatch / checkout identity.

1. Safety/readiness:
   - Read current authorities incrementally.
   - Confirm workspace status.
   - Preserve only non-Git local bytes if any and verify restore; otherwise do not generate gratuitous backup artifacts.

2. Read-only retention audit:
   - Produce exact file-level KEEP/COMPACT/DELETE/NEEDS_REVIEW manifest before cleanup.
   - Continue independent rows; ambiguous rows become NEEDS_REVIEW.

3. Governance reconciliation:
   - Preserve verified correctness fixes.
   - Roll back speculative hardening/generalized gates.
   - Add anti-self-expansion, finding severity, scope-expansion approval, evidence budget, retention semantics.
   - Keep authority ownership concise; do not paste implementation into policy.

4. Repo cleanup:
   - Execute only DELETE/COMPACT rows.
   - Clean superseded DATA byproducts, redundant governance evidence, old backups, consumed ingress, completed TEMPORARY, stale legacy governance and duplicates.
   - Do this in this task, not one folder per future task.

5. Minimal regression:
   Verify only the relevant core guarantees:
   - runtime routing/manual-only profiles;
   - single writer;
   - READY/RUNNING ownership;
   - exact identity;
   - native Git failure behavior;
   - retained exact-ref race guard;
   - own-task mutation;
   - same-lock interrupt/resume;
   - canonical ownership;
   - no research/model/KPI/Job/G/holdings/2026 drift.

6. One independent review only:
   - critical deterministic correctness failure: repair inside THIS task;
   - noncritical finding: BACKLOG;
   - capability gap: BACKLOG;
   - hardening suggestion: BACKLOG.
   - Never create a follow-on governance task from this review.

7. Terminal:
   - current tree clean;
   - authority concise;
   - no stale RUNNING;
   - critical unresolved = 0;
   - required CI PASS;
   - terminal ACK;
   - no automatic follow-on READY;
   - status becomes governance reconciliation complete / research eligible for a later separate formal dispatch only.

## Current Status at terminal

Do not copy old R1-R6/eight-case narratives into CURRENT_STATUS.
Re-read live authority and record only minimal current facts.

Do not declare research started.
Do not automatically clear or rewrite research conclusions beyond removing governance-only blockers that this reconciliation explicitly determines were noncritical.

## Completion criteria

COMPLETE only when:
- verified bug fixes retained;
- speculative/noncritical governance expansion rolled back or demoted;
- byproduct cleanup executed from exact manifest;
- DATA retention policy established;
- old backups reduced according to retention rules;
- consumed Download/completed Temporary cleaned;
- stale legacy governance removed or compactly indexed;
- no stale RUNNING;
- governance terminal cannot auto-spawn governance READY;
- finding severity and scope-expansion rules are effective;
- evidence budget effective;
- SPEC / ROADMAP / MODEL / registry / KPI / G / <=15 holdings / 2026 boundaries have no unauthorized drift;
- one independent review complete;
- required CI PASS;
- terminal ACK;
- no follow-on governance task;
- research eligibility restored only, with next research determined later from canonical authority.

## Non-goals / prohibitions

Do NOT:
- modify research strategy/model/baseline;
- run Job4.5 replay;
- open Job5 or Job6;
- read 2026 outcomes;
- Freeze or promote production;
- change Primary KPI;
- re-research G;
- build a new generic framework/daemon/service;
- add credentials/permissions;
- rewrite Git history;
- create a follow-on governance task from noncritical findings;
- activate Astra/Pro.

Runtime for this task is GPT-6.1 Sol XHigh. Astra/Pro may only be recommended, never activated.

Final principle:
Governance exists to let research continue reliably. Current tree should contain current truth, reproducibility-critical evidence, a valid rollback path, and current executable tooling—not every historical byproduct.
