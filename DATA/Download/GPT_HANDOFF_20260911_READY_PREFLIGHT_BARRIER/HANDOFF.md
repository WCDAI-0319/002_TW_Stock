# Job38 — READY/Preflight Mutation Barrier

Task: `GOV-READY-PREFLIGHT-MUTATION-BARRIER-20260911-38`
Main base: `c4a5a540ee3fac26efc9cfea1d6be3f761b2e17d`

## Incident

Job37 was dispatched against main `09e2d86...` at 14:13:58Z. Before Job37 preflight completed, the local executor committed `c4a5a540...` (`ignore durable local raw backup`) to main at 14:15:05Z. Preflight then correctly rejected Job37 as stale. This was not a new dispatch; it was an executor-side main mutation before the execution gate.

## Required fix

1. `do job` must treat preflight as the absolute first execution gate. Before preflight returns `decision=EXECUTE`, main is read-only except for `git fetch`, `git pull --ff-only`, status/rev-parse/read operations, and ignored runtime-copy creation performed by the preflight itself.
2. Before `EXECUTE`, forbid all tracked-file writes, backups, cleanup, auto-repair, `.gitignore` repair, code/data/governance edits, commits, and pushes. Skills/handoff may be read only after the preflight eligibility check needed to authorize execution; no skill procedure may mutate before EXECUTE.
3. If preflight returns STOP because of stale SHA, dirty tree, dispatch mismatch, authorization mismatch, or any other reason, executor must not repair the repo. It must report the exact Job/task_id, STOP reason, current main SHA, dispatch base SHA, and leave tracked state unchanged.
4. Update AGENTS/WORKSPACE_POLICY/tools documentation so this is one authoritative rule, not duplicated competing rules.
5. Update `tools/do_job_preflight.ps1` output so STOP results expose enough machine fields to distinguish stale/dirty/mismatch while preserving read-only failure behavior. Do not add watcher, ancestry, merge/rebase, or another long-lived state machine.
6. Add regression tests proving at minimum:
   - main advances after dispatch -> preflight STOP; no extra commit or tracked-file mutation is produced by preflight;
   - dirty tracked worktree -> STOP; dirty content is not auto-repaired or committed;
   - valid READY/current main -> EXECUTE;
   - stale STOP cannot be converted into a repair flow by documented do-job semantics.
7. Preserve terminal output contract:
   `JOB`, `STATUS`, `TOKEN`, `SUMMARY`.

## Job37 handling

The stale Job37 dispatch is superseded administratively, not research-BLOCKED. Preserve its handoff/feasibility as historical transient evidence. After Job38 reaches terminal COMPLETE, re-arm the same Job37 scope against the new current main HEAD; do not create a new research Job number for the TW-G recovery.

## Verification

Run focused dispatch/preflight tests, full tests, ownership audit, Rule Audit with `Total Unresolved=0`, and `git diff --check`.

## Boundaries

Governance/tooling/tests only. No TW-G, Monster50, Rapid20, source-materialization, 2026, Job2, allocation, sizing, NAV, optimization, or release changes.

## Terminal

JOB: GOV-READY-PREFLIGHT-MUTATION-BARRIER-20260911-38
STATUS: COMPLETE | BLOCKED
TOKEN: GOV_READY_PREFLIGHT_MUTATION_BARRIER_COMPLETE | GOV_READY_PREFLIGHT_MUTATION_BARRIER_BLOCKED
SUMMARY: concise barrier/test result; if BLOCKED, exact irreducible blocker
