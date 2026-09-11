# Workspace Policy

This file owns governance mechanics only: routing, Git, audit, backup, runtime, checkpoint, terminal publication, and context-retrieval behavior. Research formulas and current execution facts belong elsewhere.

## 1. Artifact ownership registry

| Artifact | Type | Canonical owner | Active location | Lifecycle | Writer policy |
| --- | --- | --- | --- | --- | --- |
| current execution truth | mutable state | `CENTRAL/CURRENT_STATUS.md` | `CENTRAL/` | overwrite on material state change | one coordinator/writer for the active task |
| research contract | normative research | `CENTRAL/SPEC.md` + canonical `MODEL/` contract | `CENTRAL/`, `MODEL/` | frozen/versioned | explicit authorized research change only |
| research sequence/gates | normative sequence | `CENTRAL/ROADMAP.md` | `CENTRAL/` | stable; change only when roadmap changes | coordinator with user gate where required |
| governance mechanics | normative governance | `CENTRAL/WORKSPACE_POLICY.md` | `CENTRAL/` | stable/versioned by Git | governance maintainer |
| recovery navigation | pointer aid | `README.md`, `HANDOFF.md` | root | thin; pointer changes only | governance maintainer; no mutable facts |
| agent procedure routing | operating interface | `AGENTS.md` | root | thin | governance maintainer; no mutable facts |
| data role/PIT semantics | stable data registry | `DATA/DATA_CATALOG.md` | `DATA/` | append/revise stable definitions | data work only |
| source identity/provenance | stable source registry | `DATA/SOURCE_MANIFEST.md` | `DATA/` | append/revise provenance | data work only |
| procedure | HOW-only skill | each `SKILLS/*/SKILL.md` | `SKILLS/` | procedural | skill maintainer; references global policy |
| active research evidence | task/result evidence | producing task | `RESULTS/ACTIVE/` | retained while current/recovery-relevant | producing task; never authority over contracts/state |
| superseded/historical evidence | archive | Git history or `HISTORY/` | `HISTORY/` | immutable/read-only | append/archive only |
| code/test/tool implementation | executable | owning module/tool | `CODE/`, `tests/`, `tools/` | normal Git lifecycle | task owner within scope |
| dispatch receipt | control-plane state | `gpt-dispatch:CONTROL_STATE.md` | `gpt-dispatch` only | replace per terminal/control transition | control-plane writer only; pointer to main truth |
| runtime/cache | ephemeral | none | local ignored/temp storage only | disposable | never authority, never required for recovery |

A mutable fact has one canonical owner only. References may name the owner/path but must not copy changing values such as active blocker, authorization, next gate, current counts, or terminal research state.

## 2. Branch and routing model

- `main` is the only canonical branch for project/research/governance/data/code truth.
- `gpt-dispatch` is a narrow control plane. Its tracked tree is only `CONTROL_STATE.md`; it must not mirror main, carry research files, payload copies, mutable blockers, or model/data truth.
- A control receipt points to the published main commit/status. It is not a second authority.
- Governance/maintenance tasks use descriptive IDs, not research Job numbers.

## 3. Progressive disclosure and token economy

Default recovery is `README -> CURRENT_STATUS -> ACTIVE_TASK -> exact pointers`.

Prefer pointer-first and section-first reads. Read whole files only when a referenced section is insufficient. Whole-repo scans are exceptions for governance audits, unresolved reference repair, or explicit user requests.

Machine-verifiable evidence is checked by programs/tests. The LLM consumes the concise pass/fail summary plus only decision-relevant failures; raw listings and full machine evidence are not copied into prompts by default.

There are no small byte-count limits for dispatch/recovery documents. Efficiency comes from single ownership, narrow pointers, archival separation, and progressive disclosure.

## 4. Authorization and feasibility

Before a task mutates the repository, confirm that the requested change is feasible with available permissions/tools and does not cross a protected research gate.

Authorization is semantic and scope-based. Do not bind a task to an exact source SHA that becomes stale because the task itself publishes progress. SHA checks are only concurrency guards immediately before publishing.

A dirty local worktree is not by itself a semantic blocker. Protect unrelated user changes, operate in isolated scope where possible, and block only when safe attribution/merge is impossible.

Normal progress and durable checkpoints within one authorized task do not require repeated re-arm. New scope, a protected user gate, or a terminal USER_DECISION may require fresh authorization.

## 5. Check, checkpoint, terminal

- `check`: verify an invariant/test/gate. PASS means continue automatically.
- `checkpoint`: durable recovery point only when losing the state would be costly or the task is about to cross a meaningful boundary. A routine stage is not a checkpoint.
- terminal states are only `COMPLETE`, `BLOCKED`, `ERROR`, `USER_DECISION`.

A terminal state must be published in durable remote truth before execution stops. Publish/update `main` first; then publish the control receipt on `gpt-dispatch`; then remote-verify both refs. Never display a terminal state while GitHub still exposes an earlier READY/current state.

No ACK/finalizer/watcher choreography is required. A successful ordinary check is not a stop and does not require a second command.

## 6. Backup and rollback

Tracked text/config/code rollback uses Git history by default. Do not create duplicate physical backups for ordinary tracked files.

Physical backup is reserved for irreplaceable untracked/raw/binary material that will be destructively transformed and cannot be reconstructed from Git/source provenance. Such backup belongs outside active retrieval and must have a minimal provenance note.

Historical duplicate tracked backups are not active authority and need not be carried forward in the current tree; prior Git commits preserve them.

## 7. RESULTS and HISTORY

`RESULTS/ACTIVE/` contains only current or recovery-relevant research evidence. It is not a permanent audit log.

When evidence becomes superseded and still has provenance value, move it out of the active retrieval surface to `HISTORY/`. If Git history already preserves a tracked governance/config artifact and no independent evidentiary value exists, deletion is preferred over another archive copy.

`HISTORY/` is never loaded by default and never overrides active authority.

## 8. Audit semantics

Governance audit must check semantics, not only filenames/byte size. At minimum verify canonical-owner uniqueness, no duplicate mutable state, no retired-path references in the active surface, RESULTS/HISTORY separation, skill/routing consistency, CURRENT_STATUS pointer correctness, and protected research gates.

Use `python tools/governance_audit.py` for the machine-verifiable subset. Report only its summary unless a failure needs repair.

## 9. Git publication

Before publish: run relevant tests, full repository tests when feasible, `python tools/governance_audit.py`, and `git diff --check`.

After publish: verify the remote `main` SHA. For terminal publication, update `gpt-dispatch:CONTROL_STATE.md` to point to that SHA, then verify the remote gpt-dispatch SHA/tree.

Do not treat a successful local check as durable truth until the required remote publication is complete.