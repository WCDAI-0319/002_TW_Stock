# Workspace Policy

## Read Minimization

Use the normal recovery read order in `README.md`, then read only current-task referenced artifacts.

Do not routinely read `DATA/Initials/`, archived bootstrap files, original `Initial_Files/`, `CENTRAL/OPEN_PROBLEMS.md`, or `HISTORY/`.

Run One evidence access should use metadata/path/hash first, targeted semantic read second. Whole-repo semantic reread is prohibited absent a concrete blocker.

## Token-Efficient Authority Flow

- Store a fact once in its owner: contracts in `MODEL/` or `SPEC/`, machine evidence in a table or manifest, conclusions in one primary result, current gates in `CENTRAL/CURRENT_STATUS.md`, structural sequence in `ROADMAP.md`, non-mainline work in `CENTRAL/OPEN_PROBLEMS.md`, and session pointers only in `HANDOFF.md`.
- Handoffs contain authority pointers, the exact delta, boundaries, and acceptance criteria. They do not repeat frozen tables, formulas, or broad history unless the handoff is the authorized full replacement of that target.
- Normal recovery is incremental: inspect recent commits, the prior executor relative to `HEAD`, its diff, and only evidence needed for the active gate. Full bootstrap recovery is for a new workspace, reset state, or insufficient authority chain.
- The dispatch pair contains only active task, state, scope, acceptance token, and needed authority paths. Preflight limits `CODEX_INPUT.md` to 2500 bytes, `CODEX_JOB_STATE.md` to 1200 bytes, and one declared ingress handoff to 5000 bytes; an oversized handoff needs an exact non-empty `payload_exception_reason:` line.
- Consume frozen authority by verified path and hash; do not copy it into a handoff or re-search/reinterpret it. Record only what reproduces the decision.
- Each task has one primary human-readable result and, when applicable, one machine-readable table or manifest. Diagnostics reference them rather than duplicating their facts.
- Verification and backup are scoped to changed ownership and acceptance criteria. Preserve affected originals and manifests, not broad duplicate snapshots of unrelated authority.

## Skill-First Dispatch Contract

- Skill owns HOW; dispatch owns WHAT. When an applicable skill exists, a dispatch references it rather than repeating its SOP.
- Normal dispatch fields are `task_id`, `use_skills`, `authority`, `target`, `delta`, `boundaries`, and `completion`. `use_skills` is an ordered comma-separated list of repository-relative `SKILL.md` paths; an exception needs `skill_exception` and a reason.
- Preflight stops when a declared skill path is absent. Omitted SOP text never makes a declared skill optional.

## Temporary Research-Artifacts Lane

- `TEMPORARY/` is an explicitly non-canonical research-artifact lane, distinct from `DATA/Download/`. GPT may write only `TEMPORARY/**` in addition to dispatch controls; canonical governance, model, code, data, and results remain forbidden to GPT.
- `TEMPORARY/MANIFEST.csv` is required and owns `path,created_at,topic,artifact_type,purpose,source_or_basis,status`. Status is one of `TEMPORARY`, `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE`.
- Ordinary `do job` does not scan `TEMPORARY/` unless the active task explicitly references it. Cleanup uses the manifest first.
- Run a Temporary Sweep before a phase/job freeze or close, transition, major milestone/final handoff/checkpoint, explicit consolidation request, or Phase 2 cleanup execution. Resolve every item to promotion, supersession/archive with lineage, or discardable; unresolved items block closure and cleanup execution.
- Cleanup planning may precede sweep closure, but moving, archiving, deleting, or slimming requires the existing explicit user approval gate. Cleanup never deletes a temporary artifact without a manifest disposition and mapping, and never deletes unique evidence.

## Folder Ownership

- `CENTRAL/` is limited to active authority/control files and concise current recovery aids. Completed audits belong in `RESULTS/`; historical decision/execution streams and dated superseded deltas belong in `HISTORY/`.
- `tools/` is limited to repository/local operational tooling. Model and research runners belong with their branch implementation under `CODE/`.
- `CODE/` owns model/research implementation and branch-local runners.
- `RESULTS/` owns reports and completed audit evidence, not active governance authority.
- `HISTORY/` owns archived decisions, logs, superseded evidence, consumed ingress, and backups.
- `DATA/Download/` is temporary ingress only and must never become canonical truth.

Repository-architecture rule audits must inventory these folders and classify every unexpected file; textual consistency alone is insufficient.

## Bootstrap Gate

Normal mainline work may begin only after bootstrap reaches the user approval gate.

Bootstrap must complete governance skeleton, Mission migration, Initial Files classification, `MIGRATION_COMPLETENESS_AUDIT`, `NEW_PROJECT_FIT_AUDIT`, final governance/rule audit where applicable, bootstrap archival under `DATA/Initials/`, Git exclusion for `DATA/Initials/`, GitHub repository identity verification, and Genesis Backup.

## Default Local Tool Architecture

The project default structure includes local PGT/Codex communication tooling:

- `start_watcher_sync.bat`
- `tools/watch_codex_input.ps1`
- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`

Tooling role:

- `gpt-dispatch` owns `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, feasibility artifacts, and transient ingress; `main` never merges those control-plane transactions.
- `main` owns canonical implementation, research, governance, results, and checkpoints. Local execution reads `origin/gpt-dispatch` through Git objects/runtime copies only.
- A READY transaction requires `feasibility_status: FEASIBLE` and a dispatch-branch `feasibility_ref` whose machine header is `status: FEASIBLE`; unknown or blocked feasibility forbids READY and cannot be deferred to executor Phase 0.
- The watcher synchronizes and validates the manual inbox only; it does not launch Codex.
- `do job` is the default manual execution path. It pulls with `--ff-only`, runs `tools/do_job_preflight.ps1`, and proceeds only when the helper returns `EXECUTE`. The watcher is optional convenience tooling.
- `CODEX_INPUT_CONFIRM.md`, `CODEX_INPUT_AUTO.md`, CONFIRM mode, AUTO mode, and auto-authorization are superseded legacy architecture, not active authority.
- Git history and backups are provenance, not current dispatch authority.
- ChatGPT/PGT dispatches and orchestrates; Codex/local executor performs repository implementation work.
- does not own project mission, model truth, data truth, or current strategy results
- must not mutate Run One evidence
- must preserve Job 0-5 gates and 2026 holdout discipline

Runtime state/logs under `.codex-watcher/` are generated local artifacts and must not be Git-tracked.

## Run One Boundaries

Run One repository:

`https://github.com/WCDAI-0319/001_stock-strategy`

Run One is evidence, research history, failure memory, regression reference, source/PIT/data-gap record, and source of validated contracts/reusable code/tests/skills where independently verified.

Run One is not writable workspace, automatic Run Two architecture authority, or automatic formal-performance truth.

Formal local roots:

- `RUN_ONE_EVIDENCE_ROOT = 飆股`
- `RUN_ONE_EVIDENCE_ROOT` access: READ ONLY
- `RUN_TWO_ROOT = TW_Stock`
- `RUN_TWO_ROOT` access: WRITE ALLOWED

Do not mutate Run One.

## Data Download Ingress

`DATA/Download/` is the sole temporary data-ingress lane for GPT/PGT -> Codex/local-executor file transfer. Files in this directory may be Git-tracked temporarily so remote dispatch can synchronize them to the local repo.

Every Job must run this ingress preflight before substantive work:

1. Scan all files currently under `DATA/Download/`.
2. Determine each file's canonical destination from the active Job and repository contracts.
3. Validate the file sufficiently for ingestion, then move/materialize it into the correct canonical location and preserve required provenance/hash/source metadata.
4. Repair every active reference so no code, spec, manifest, audit, or output depends on a `DATA/Download/...` path.
5. Delete the consumed ingress copy from `DATA/Download/`.
6. Verify `DATA/Download/` is empty before substantive Job execution begins.

This ordering is a hard gate: do not perform the main Job first and clean Download afterward. It prevents ghost references to transient ingress paths.

Before any checkpoint/push, verify `DATA/Download/` is empty again. A non-empty Download directory blocks successful checkpoint/push unless the active transaction is explicitly the ingress-delivery commit itself.

Do not use `DATA/Download/` as canonical storage. Large CSV/JSON/text inputs are allowed through this lane subject to Git hosting limits; they must still be consumed, canonicalized, and removed before main Job work.

## Research Autonomy

Strategy-content research is autonomous within constraints. Agents may propose hypotheses, formulas, module challengers, interaction tests, and repair strategies.

Agents may not bypass PIT/source constraints, anti-overfit rules, validation gates, user approval, traceability, path/write boundaries, or 2026 holdout.

## Coordinator Authority

Coordinator may review outputs, check gates, detect conflicts, recommend GO/STOP, recommend candidates, and prepare next-job packages.

Coordinator may not substitute for user approval, self-authorize job transitions, treat recommendations as consent, or choose final on the user's behalf.

## Champion / Challenger Standard

Validated/reproducible strong priors are mandatory incumbents/champions and must be included in comparison. They are not automatically frozen authority.

Challenge only with concrete failure, PIT/source defect, materially different credible hypothesis, or meaningful chance to improve return, robustness, density, or execution.

Replacement requires `CLEAR_ROBUST_WIN`: relevant Stage C validation passes; improvement is not one exceptional year or a few trades; primary KPI improves broadly across years/regimes or shows comparable structural advantage; no material worsening of downside, execution, concentration, parameter stability, PIT, or source; trade-offs are explicit.

## Interaction Analysis

When modules interact, use attribution, ablation, staged factorial, sequential conditional optimization, and frozen-module comparisons.

Important interactions include Select x Entry, Select x G, Entry x G, Profit x Exit, Exit x G, Crash x Recovery, Crash x G, Market Safety x Allocation, Crash x Sizing, Allocation x capital utilization, and Profit x holding period.

## Execution And Liquidity

No fixed stock-selection liquidity threshold exists by default.

Use execution-feasibility constraints such as ADV/turnover fraction, slippage, price limits, suspension, and fill feasibility.

Routine daily smart-order actions should be `<=5` preferred; if Top5 materially harms performance, test 6-10. Routine maximum is `<=10/day`. Mandatory risk-reduction/exit orders are exempt.

Daily Action Plan should include ticker, action, buy/sell/hold/cancel, trigger, limit/execution constraint, size, priority, validity, cancel condition, reason, market state, crash/risk state, and model version.

## Git Discipline

- Confirm repository identity before connecting or pushing to a remote.
- Do not push merely because remote connectivity succeeds.
- Do not mix unrelated work into a checkpoint.

## Backup

Governance, workflow, authority-map, repository-structure, or file/folder architecture changes require a backup before mutation after bootstrap is complete.

Genesis Backup is required after bootstrap audits and GitHub verification.

## Audits

Bootstrap requires `MIGRATION_COMPLETENESS_AUDIT`, `NEW_PROJECT_FIT_AUDIT`, and final governance/rule audit where applicable.

Unresolved governance conflicts must be visible in `CENTRAL/CURRENT_STATUS.md` or the relevant audit record.
