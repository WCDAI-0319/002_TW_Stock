# Agent Operating Contract

## Dispatch mode

For checkouts with the main-only control pair, recover README → CURRENT_STATUS →
the main INPUT and STATE → the same TASK. CENTRAL/DISPATCH_CONTRACT.md owns
conditional publication, native admission, continuation and closure. The
published INPUT, Writer and TASK remain bound. The Writer reads back durable
RUNNING before work and keeps material writes on main.

The original GOV-003-FULL-CUTOVER-RESTART-20261107 lock follows its exact-base legacy
procedure until verified CI, ACK and transport retirement. The remainder of
this file retains that procedure and historical verification.

## Authority Precedence

1. Current explicit user instruction
2. Active repository authority files
3. Verified evidence and source manifests
4. Historical logs, backups, and bootstrap archives

## Required Recovery

Use the minimal read order in `README.md`. Keep recovery task-scoped.

## Protected Rules

- Do not treat `DATA/Initials/`, `PROJECT_GOVERNANCE_STANDARD.md`, `PROJECT_MISSION_DIRECTIVE.md`, or original `Initial_Files/` as daily authority after bootstrap archival.
- Do not promote releases, alter global governance, or change authority ownership without explicit user approval unless a formal authority file delegates that decision.
- Verify relevant evidence before claiming work is complete, migrated, audited, backed up, pushed, or passing.

Workflow details are owned by `CENTRAL/WORKSPACE_POLICY.md`.

Agent delegation, reuse, compact-baton fallback, and parallel-dispatch rules are owned solely by `CENTRAL/WORKSPACE_POLICY.md` under **Agent Reuse And Parallel Dispatch**.

## Local Tooling

`do job` is the manual executor entry. A supervisor may initiate the same governed entry; `gpt-dispatch` remains the only control-plane and transient-ingress owner. Treat `tools/.runtime/codex/` only as generated local runtime-copy state.

Preflight is the absolute first execution gate: before it returns `EXECUTE`, main is read-only except fetch/pull/status/rev-parse/read operations and ignored runtime copies. `EXECUTE` means the remote READY pair was atomically converted to a durable `RUNNING` lock. On `STOP`, report the task and machine reason; never repair, commit, push, or mutate tracked state. After the lock, task-owned legal changes and ordinary checks continue without re-preflight until a genuinely terminal durable publish.

While a RUNNING task is `ACTIVE`, the executor continues in its current control flow and must not intentionally return a user-facing progress update. `PENDING` is only for a needed user decision/input; `INTERRUPTED` is only for an unavailable external result/dependency, unavoidable session ending, or recoverable blocker. Detailed interruption semantics are owned by `CENTRAL/WORKSPACE_POLICY.md`. `Continue` returns either genuine activity state to ACTIVE on the same lock, without preflight. Hard termination cannot always persist a transition; it is not a permitted reason to leave an intentional yield marked ACTIVE.

The effective Job envelope composes SPEC + ROADMAP(active Job) + MAINLINE_AUTHORIZATION + thin ACTIVE_JOB_CONTRACT + task delta; a runtime pointer never owns KPI or Job rules. Task COMPLETE is not Job COMPLETE.

For an applicable repository skill, follow the Skill-First Dispatch Contract in `CENTRAL/WORKSPACE_POLICY.md`; dispatch defines the task and the skill defines the procedure.
