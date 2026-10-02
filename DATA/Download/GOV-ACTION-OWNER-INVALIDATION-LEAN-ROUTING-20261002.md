status: USER_AUTHORIZED_REOPEN
task_id: GOV-ACTION-OWNER-INVALIDATION-LEAN-ROUTING-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# Action × Owner × Invalidation Lean Routing

## Goal
Replace path-driven over-selection and repeated terminal validation with one fail-closed routing model that minimizes real executions without weakening authority or evidence integrity.

## Core semantic split
Keep normal read minimization. Reading a file is never itself a project-Skill trigger.

Machine routing must distinguish:
1. mutation scope: canonical owners that may actually be changed;
2. read/evidence inputs: read-only sources, never owner-Skill triggers;
3. explicit domain actions: validation/data/research/audit actions required by the task even when their targets are read-only;
4. reserved/destructive actions: actions requiring special approval, rollback protection or fresh verification.

For compatibility, retain `scope_paths` as the dispatch machine field for intended mutation scope only. Do not place read-only evidence/validation targets in scope_paths. Add the minimum compatible explicit action metadata/schema required for domain-action routing; do not create a second controller or duplicate policy owner.

## Action × owner routing
Required project Skills must derive from task purpose + actual mutation owner class + explicit domain action + reserved action, not from read paths.

At minimum distinguish these owner semantics:
- GOVERNANCE_POLICY / ENFORCEMENT: WORKSPACE_POLICY, DISPATCH_CONTRACT, SKILL_ROUTING_POLICY and governance-routing/enforcement code. Semantic mutation requires rule_audit.
- LIFECYCLE_STATE: CURRENT_STATUS, ACTIVE_JOB_CONTRACT, MAINLINE_AUTHORIZATION and dispatch lifecycle state. Ordinary terminal/state synchronization is owned by generic lifecycle integrity and must not by itself trigger full rule_audit.
- NAVIGATION: README/AGENTS pointer/navigation edits receive only lightweight reference/responsibility integrity unless the task explicitly changes governance semantics.
- MODEL_AUTHORITY: actual model/Candidate/Freeze semantic mutation requires Validation. Read-only MODEL access does not.
- DATA_AUTHORITY: actual data/source/provenance/PIT semantic mutation or an explicit data-readiness/certification action requires Data. Reading replay inputs/evidence does not.
- EVIDENCE/RESULT outputs do not trigger a domain owner merely because evidence is written.
- IMPLEMENTATION changes select the procedure required by the affected behavior; do not treat every CODE/tools read as Validation/governance.

Terminal actual-delta checking must still fail closed on an undeclared mutation and must add/require the correct owner procedure when an actual owner was changed. Read-only paths cannot be used to bypass a task's explicit domain action.

## Backup minimization
Remove Backup as an unconditional dependency of governance_repair/repository_cleanup/architecture_cleanup.

Default tracked Git-reachable mutation uses the exact base commit/blob as rollback and creates no physical backup generation.

Select Backup only when rollback cannot be proven from reachable Git or another exact retained canonical object, including at minimum:
- history rewrite or operation that can make the required original commit/blob unreachable;
- unique non-Git/untracked/local-only state that must survive mutation;
- external state mutation not recoverable from repository truth;
- raw representation that cannot be faithfully reconstructed from Git;
- irreversible/unique-evidence destructive action whose guard explicitly requires retained rollback material.

Backup procedure itself chooses the smallest lawful form: exact Git pin/manifest before physical copies; copy only bytes Git cannot reproduce. Never create a broad duplicate snapshot for ordinary tracked edits.

## Single-execution / invalidation rule
A check that already PASSed for an exact evidence fingerprint must not execute again unless invalidated.

Bind each reusable check receipt to enough deterministic identity to prove reuse, including:
- task/input/base/status;
- Skill/check/command identity and Skill/check source hashes;
- relevant target/input fingerprint;
- result/output hash;
- final or checked mutation state identity.

A later checkpoint/post-check/terminal/CI reuses PASS when all relevant identities are unchanged. Re-execute only when:
1. prior result missing/failed/incomplete;
2. relevant target/input bytes changed;
3. checker/Skill/command source changed;
4. an explicit acceptance requirement demands a fresh run;
5. a named high-risk reserved gate explicitly requires fresh verification.

Record reuse explicitly as REUSE_PRIOR_PASS / SKIP_ALREADY_VERIFIED rather than silently pretending execution occurred.

## Execution planner
Order work to minimize executions:
- perform mutations that would invalidate the same check before scheduling its final check where safety allows;
- pre-check only when needed to guard a mutation;
- after a PASS, subsequent stages consume the receipt unless invalidated;
- same predicate + same fingerprint executes at most once per task;
- errors or relevant mutations invalidate only affected checks, not the whole validation stack.

The governance stage bundle may retain conceptual pre/post responsibilities, but repeated labels do not imply repeated execution.

## Terminal and CI
Local executor owns full selected Skill checks and major/full checks once at the final stable relevant state.

Terminal/finalizer verifies receipts and relevant fingerprints. It does not rerun an unchanged domain check merely because terminal packaging or lifecycle-state files changed.

Remote GitHub CI:
- always verifies exact task/input/base/status/token/SHA, actual mutation scope, receipt integrity and lightweight universal lifecycle invariants;
- reuses valid local selected-Skill PASS receipts when checker/source/targets are unchanged;
- reruns only invalidated selected checks or explicit fresh-required gates;
- must not unconditionally rerun governance_full_regressions/model_full_regressions after a trusted unchanged receipt.

Keep universal lifecycle tests lightweight and domain-neutral. Do not move domain suites into generic CI under another name.

## Governance-file anti-recursion
Terminal writes to CURRENT_STATUS / ACTIVE_JOB_CONTRACT / MAINLINE_AUTHORIZATION or equivalent lifecycle state must not recursively classify the terminal as a new semantic governance mutation requiring another full rule audit. Generic lifecycle integrity owns those state transitions.

Policy/enforcement mutations still require rule_audit. Navigation-only README/AGENTS changes remain lightweight. A task that actually changes governance meaning through a navigation file must declare that explicit action and cannot hide behind NAVIGATION classification.

## Regression requirements
Add deterministic RED->GREEN coverage for at least:
- read-only README/AGENTS/MODEL/DATA/CODE/governance files do not trigger owner Skills;
- explicit model validation action selects Validation even with no MODEL mutation;
- explicit data readiness/source/PIT action selects Data even with no DATA mutation;
- MODEL mutation selects Validation; DATA authority mutation selects Data;
- lifecycle-state-only terminal synchronization does not trigger full rule_audit;
- governance policy/enforcement mutation does trigger rule_audit;
- navigation-only README/AGENTS mutation does not trigger full governance suite;
- ordinary Git-tracked reachable mutation does not select Backup;
- history-unreachability/non-Git unique-state reserved action does select Backup;
- CI reuses unchanged PASS receipt without executing the selected check;
- relevant target/checker/command change invalidates and reruns exactly the affected check;
- prior FAIL/missing receipt reruns;
- fresh-required reserved gate reruns;
- actual undeclared owner mutation fails closed;
- one task with multiple checkpoints executes the same unchanged check at most once;
- generic CI contains no hidden domain-suite bypass.

## Boundaries
Governance-only same-Job4.5 task. No model/research/data semantic change, no replay, no Capital Rotation, no 2026, Job5/6, Freeze, production, source/PIT adoption or history rewrite/ref deletion.

Do not alter historical terminal evidence. Do not create a parallel router/checker/registry. WORKSPACE_POLICY remains WHEN owner; selected Skills remain HOW owners; SKILL_ROUTING_POLICY remains checked projection.

## Completion
COMPLETE only when:
- routing semantics above are canonical and projected once;
- existing valid dispatch/reopen/transition behavior remains fail-closed;
- backup selection is minimal and protected cases remain covered;
- read-only false triggers are eliminated;
- receipt reuse/invalidation works locally and in terminal CI;
- actual CI demonstrates unchanged selected full checks are skipped/reused while invalidated checks still execute;
- rule/responsibility audit has zero unresolved overlap/duplication;
- exact-SHA CI and matching ACK complete.
