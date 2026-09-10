# Repo Hygiene + Original Workflow Repair

status: USER_APPROVED_TASK
Date: 2026-09-10
Task ID: `GOV-REPO-HYGIENE-WORKFLOW-REPAIR-20260910-18`
Recommended Codex model: `GPT-5.6 Sol / High`

## 1. Objective
Perform one governance/repository-hygiene repair. Do NOT redesign the dispatch architecture.

Keep the original operating model:

`GPT -> CENTRAL/CODEX_INPUT.md + CENTRAL/CODEX_JOB_STATE.md + optional DATA/Download payload -> user says do job -> Codex pull/preflight -> Phase 0 Download consumption -> execute -> verify -> Rule Audit where required -> push`

The immediately preceding task `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17` is explicitly SUPERSEDED and must not be implemented.

## 2. Workflow contract to preserve

### 2.1 Canonical dispatch
- `CENTRAL/CODEX_INPUT.md` remains the sole human-readable formal dispatch inbox.
- GPT/PGT may author the READY dispatch and matching `CENTRAL/CODEX_JOB_STATE.md` transaction state.
- Codex/local executor consumes the dispatch, performs repository implementation, closes state, and pushes the result.
- Do NOT add a `PROPOSED_CODEX_TASK -> intake -> CODEX_INPUT` translation layer.
- Do NOT require a second repository.

### 2.2 Download ingress is Phase 0
`DATA/Download/**` remains the sole temporary GPT/PGT -> local payload/evidence ingress lane.

For every `do job`, before substantive task work:
1. pull `main` with `--ff-only`;
2. validate the active READY `CODEX_INPUT` / `CODEX_JOB_STATE` pair;
3. scan ALL files under `DATA/Download/`;
4. classify each ingress file against the active task;
5. validate manifest/hash/provenance where supplied;
6. canonicalize useful material to its correct durable destination;
7. repair references so no active artifact depends on a Download path;
8. remove consumed ingress;
9. verify `DATA/Download/` is empty;
10. only then begin substantive task execution.

If an ingress item is unrelated, ambiguous, conflicting, unsafe, or cannot be canonicalized, fail closed instead of silently ignoring it.

Before final checkpoint/push, verify `DATA/Download/` is empty again.

Current `CENTRAL/WORKSPACE_POLICY.md` already expresses most of this behavior. Preserve it; repair only contradictory/newer residues.

## 3. Backup hard gate
This task changes governance/workflow documentation, folder ownership, repository structure, references, and Rule Audit behavior.

Before first such mutation, execute `SKILLS/backup/SKILL.md` and create a timestamped backup covering every file to be moved/edited/deleted, including at minimum:
- `README.md`
- `AGENTS.md` if changed
- `CENTRAL/WORKSPACE_POLICY.md`
- `CENTRAL/DISCUSSION_BRIEF.md`
- affected CENTRAL historical/nonstandard files
- `tools/README.md`
- every research runner moved out of `tools/`
- `SKILLS/rule_audit/SKILL.md`
- affected tests/references
- current control/recovery files if changed.

Record backup manifest and `HISTORY/backup/BACKUP_HISTORY.md` entry.

## 4. CENTRAL ownership repair
Use README responsibility ownership as the governing principle, not filename preference.

### 4.1 Files expected to remain active in CENTRAL
Keep active governance/control owners in `CENTRAL/`:
- `SPEC.md`
- `ROADMAP.md`
- `CURRENT_STATUS.md`
- `OPEN_PROBLEMS.md`
- `WORKSPACE_POLICY.md`
- `CODEX_INPUT.md`
- `CODEX_JOB_STATE.md`
- `DISCUSSION_BRIEF.md` only if it remains a concise current discussion/recovery aid rather than a historical dump.

### 4.2 Nonstandard/currently suspicious CENTRAL files
Explicitly review:
- `CENTRAL/BOOTSTRAP_AUDIT.md`
- `CENTRAL/DECISION_LOG.md`
- `CENTRAL/EXECUTION_LOG.md`
- `CENTRAL/JOB1_G_CONDITIONING_DELTA_20260910.md`

Required treatment:
- completed bootstrap/audit evidence belongs under `RESULTS/` or `HISTORY/`, not active CENTRAL;
- historical decision/execution streams belong under `HISTORY/` unless a current authority contract explicitly requires otherwise;
- dated Job-specific delta files must not remain indefinite parallel authority in CENTRAL. Preserve their still-active semantics in the correct authority owner(s), then archive the dated delta with provenance.

For `JOB1_G_CONDITIONING_DELTA_20260910.md` specifically:
- preserve the user-approved semantic change that Job 1 may consume frozen daily TW-G as an exogenous branch condition;
- preserve calendar years as post-hoc robustness only;
- preserve Job 2 ownership of allocation/sizing/NAV;
- preserve the latest-G fingerprint and source/coverage fail-closed requirements in an appropriate durable model/contract location if they are not already fully owned elsewhere;
- do not lose or silently simplify these details during relocation;
- do not reopen or tune G.

### 4.3 DISCUSSION_BRIEF
Refresh it to current state and make it compact.
Remove stale claims including, if still present:
- 3,073 as the current Monster50 baseline;
- Codex `IDLE_GPT_PREWORK` when no longer true;
- year-conditioned GOOD/BRIDGE/STRESS as the primary live development mechanism.

Current relevant facts to preserve:
- corrected feature foundation: 9,410 triggers / 3,098 executable trades;
- CA accounting strict crossings: 70 trade paths / 250 label paths / 111 events;
- 3,028 no-event trade paths economically eligible;
- affected events remain source-missing fail-closed;
- CA source gap blocks formal full-sample PnL/freeze, but the separate GPT decision on censored-research permission is NOT made by this governance task;
- daily G-conditioning is the active user-approved Job 1 direction;
- 2026 sealed, Run One read only, no Job 2.

Do not turn DISCUSSION_BRIEF into a duplicate of ROADMAP/CURRENT_STATUS.

## 5. `tools/` folder ownership repair
`tools/` is for repository/local operational tooling, not branch research runners.

Keep operational tooling there, including as applicable:
- `tools/do_job_preflight.ps1`
- `tools/watch_codex_input.ps1`
- `tools/README.md`
- any genuine repo-level audit/maintenance helper whose purpose is repository operations rather than model research.

Explicitly review/move these research runners out of `tools/`:
- `run_monster50_ca_accounting_closure.py`
- `run_monster50_data_foundation_audit.py`
- `run_monster50_research_proxy.py`
- `run_monster50_tuning.py`
- `run_rapid20_recovery.py`

Preferred destinations should follow existing module structure, e.g. module-local runner locations under `CODE/monster50/` and `CODE/rapid20/`. Choose the smallest coherent layout consistent with current imports; do not create an elaborate new framework.

After moves:
- repair imports;
- repair tests;
- repair active docs/commands/references;
- preserve Git history by moves/renames where practical;
- no active reference may still point to the old `tools/run_*` paths.

Update `tools/README.md` so its actual contents match its stated responsibility.

## 6. Rule Audit blind-spot repair
Current audits previously reported `Wrong-location Artifacts = 0` despite obvious model/research runners under `tools/` and dated Job-specific authority in CENTRAL. Strengthen `SKILLS/rule_audit/SKILL.md` so future audits MUST inspect folder ownership, not only textual contradictions.

At minimum add explicit checks for:
- `CENTRAL/`: active authority/control only; completed audits/logs/job-specific dated deltas cannot remain as unclassified current artifacts;
- `tools/`: operational tooling only; model/research runners are wrong-location artifacts;
- `CODE/`: model/research implementation and runners;
- `RESULTS/`: reports/audit evidence/results, not active governance authority;
- `HISTORY/`: archived decisions/logs/superseded evidence/backups;
- `DATA/Download/`: temporary ingress only, never canonical truth.

Rule Audit must inventory actual top-level contents of governed folders during repo-architecture audits and classify unexpected files.

Do not create a heavyweight lint framework unless needed. A small deterministic helper/test is allowed if it materially prevents recurrence.

## 7. Workflow tooling regression
The current `do job` behavior already recognizes canonical READY plus optional Download ingress. Do not replace it with the superseded Download-to-CODEX_INPUT translation architecture.

Verify existing behavior still supports:
- dispatch-only change: executable when CODEX_INPUT/JOB_STATE match;
- dispatch + Download payload: executable, with Download required to be consumed first by task Phase 0;
- unrelated Class C canonical mutation arriving with dispatch: fail closed/require explicit handling;
- dirty tree / branch mismatch / state hash mismatch: STOP.

Only modify `tools/do_job_preflight.ps1` or watcher scripts if necessary to remove a contradiction or add a narrowly justified guard. Avoid unrelated refactor.

## 8. Knowledge preservation / reference repair
Before deleting or moving anything:
- locate all active references to the affected files;
- distinguish current authority from historical references;
- repair current references;
- historical references may remain only when clearly historical and still resolvable or intentionally archived.

No substantive user-approved research decision may disappear because of hygiene cleanup.

## 9. Tests / verification
Run focused tests for changed operational/governance behavior and then the complete repository test suite.

Record exact commands and outputs.

Verification must include:
- all moved research runners remain executable/importable as required;
- no current reference points to old runner paths;
- `do job` dispatch semantics remain the original lightweight workflow;
- Phase 0 Download-first rule remains explicit and unambiguous;
- Download empty before completion;
- 2026 boundary unchanged;
- Run One unchanged;
- no model/tuning output generated by this governance task.

## 10. Mandatory final Rule Audit
AFTER all moves, documentation changes, tests, state reconciliation, and cleanup, run the repository `SKILLS/rule_audit/SKILL.md` against the final repository state.

Required report:
`RESULTS/GOV_REPO_HYGIENE_WORKFLOW_RULE_AUDIT_20260910.md`

The report must include the complete required count table, including Wrong-location Artifacts, Legacy Residues, Version/Generation Conflicts, Dead/Stale References, Repairs Applied, User Decisions Required, Total Unresolved, and Status.

Completion requires:
- `Status = PASS`
- `Total Unresolved = 0`

If NG:
- repair issues and rerun;
- if a genuine user decision is required, end BLOCKED and do not declare success.

## 11. Completion report
Create:
`RESULTS/GOV_REPO_HYGIENE_WORKFLOW_REPAIR_20260910.md`

It must state:
1. exact files moved/archived/retained and why;
2. all active references repaired;
3. final CENTRAL file inventory and responsibility classification;
4. final tools file inventory and responsibility classification;
5. final original workflow contract;
6. tests run/results;
7. final Rule Audit result;
8. `DATA/Download` empty confirmation;
9. any remaining non-governance research blockers, without acting on them.

## 12. Completion state
End exactly one:
- `GOV_REPO_HYGIENE_WORKFLOW_READY_FOR_GPT_REVIEW`
- `GOV_REPO_HYGIENE_WORKFLOW_BLOCKED`

Update `CENTRAL/CODEX_INPUT.md`, `CENTRAL/CODEX_JOB_STATE.md`, `CENTRAL/CURRENT_STATUS.md`, and `HANDOFF.md` consistently at completion, push, and STOP.

No automatic follow-on.
