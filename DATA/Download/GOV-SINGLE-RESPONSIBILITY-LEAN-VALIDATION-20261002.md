status: USER_AUTHORIZED_REOPEN
task_id: GOV-SINGLE-RESPONSIBILITY-LEAN-VALIDATION-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# GOV-SINGLE-RESPONSIBILITY-LEAN-VALIDATION-20261002

## User authorization

The user authorizes one governance simplification/refactor based on strict responsibility uniqueness, minimum reads/tokens, clear ownership cuts, and no semantic conflict.

Governance/workflow architecture only. No research/model/baseline/KPI/G/holdings/2026/Freeze/production/Job transition change.

## Target architecture — keep it simple

There are only three responsibility layers:

### 1. WORKSPACE_POLICY owns WHEN

`CENTRAL/WORKSPACE_POLICY.md` is the sole human authority for deciding which Skill(s) are required for a task/situation.

It must clearly define the trigger conditions for existing project Skills, including at least:

- workspace-hygiene
- rule_audit
- backup
- cleanup
- data
- research
- validation
- optimize
- performance
- profit_sum
- release

Examples of intended semantics:
- governance/workflow/authority/structure mutation -> governance repair bundle including rule_audit and backup as appropriate;
- governance read-only audit -> workspace-hygiene + rule_audit;
- Candidate/Freeze/model-lifecycle validation -> validation;
- research/data work -> research/data as applicable;
- cleanup -> cleanup with its required guard Skills;
- release/production milestone -> release plus the checks that release Skill itself requires.

Major milestone/full checks are not a separate global framework. They belong inside the relevant Skill, and WORKSPACE_POLICY decides when that Skill is mandatory.

### 2. Each SKILL owns HOW

Each Skill owns its complete procedure after invocation:
- required reads;
- pre-checks;
- work steps;
- post-checks;
- full/major-node checks where applicable;
- evidence/receipt requirements;
- fail-closed conditions.

If a large/full validation is required at Candidate, Freeze, Release, major governance/architecture change, repository-wide cleanup, etc., the relevant Skill must explicitly contain that procedure.

Do not duplicate those domain procedures in WORKSPACE_POLICY, finalizer, terminal validator, or generic CI.

### 3. Global lifecycle owns ONLY completeness/integrity

Generic preflight/finalizer/CI may verify only universal lifecycle invariants and Skill-routing completeness:

- exact task/input/base identity;
- READY/RUNNING/single-writer lock ownership;
- allowed write scope;
- terminal evidence/status/token identity;
- exact pushed SHA;
- matching remote CI result;
- matching dispatch ACK;
- required Skill selection matches WORKSPACE_POLICY;
- every selected Skill produced its required completion receipt/check result.

Generic lifecycle code must NOT independently decide to run model/research/data/rule/cleanup/etc. validators.

## Root conflict to remove

Current repo violates the design above because:
- Skill-first policy says only applicable Skills should run;
- `validate_terminal_evidence.ps1`, global CI and some terminal rules independently run model/research/domain checks for every terminal;
- Validation Skill currently says every terminal, including governance work, must perform model-lifecycle completeness.

These are conflicting trigger owners.

Remove this conflict.

## Required work

### A. Build one concise responsibility/trigger audit

Trace only the active path:

`dispatch -> WORKSPACE_POLICY routing -> selected Skills -> execution -> Skill completion receipts -> terminal/finalizer -> remote CI -> ACK`

For each existing domain check, determine:
- WHEN owner;
- HOW owner;
- whether a second trigger/procedure owner exists.

Fix duplicates so:
- WHEN = WORKSPACE_POLICY only;
- HOW = selected Skill only;
- generic lifecycle = completeness/integrity only.

Do not invent a new validation-profile hierarchy or another routing framework.

### B. Repair WORKSPACE_POLICY Skill triggers

Ensure WORKSPACE_POLICY has one concise, nonduplicated rule/table defining when each project Skill is required.

The task dispatcher/preflight must be able to detect:
- required Skill omitted -> STOP;
- irrelevant extra Skill that causes unnecessary broad work -> reject or warn/fail according to existing deterministic routing semantics;
- correct Skill set -> proceed.

Do not paste Skill procedures into WORKSPACE_POLICY.

### C. Move domain post-checks back into Skills

At minimum correct:
- model lifecycle/version/reference checks -> validation Skill;
- research conclusion checks -> research Skill where relevant;
- rule/authority/folder-system audit -> rule_audit Skill;
- workspace state checks -> workspace-hygiene Skill;
- backup checks -> backup Skill;
- data/PIT/source checks -> data Skill;
- release-wide checks -> release Skill.

If a Skill requires another Skill at a major milestone, encode that dependency once through WORKSPACE_POLICY routing/bundle semantics; do not duplicate its procedure.

### D. Slim generic terminal/finalizer/CI

Remove unconditional domain checks from:
- `tools/validate_terminal_evidence.ps1`;
- `tools/finalize_dispatch.ps1`;
- `.github/workflows/governance.yml`;
- any equivalent generic terminal path.

Generic remote CI should validate universal lifecycle integrity plus the receipts/checks required by the selected Skills for that exact task. It must not always run Job4/Job4.5/model/research/governance suites.

### E. Repair Rule Audit blind spot

Rule Audit must detect future cases where the same semantic check has:
- two WHEN owners;
- two HOW owners;
- a generic lifecycle path bypassing Skill routing;
- policy saying a Skill is conditional while runtime/CI makes it unconditional.

Add this as a normal semantic/responsibility conflict check, not as another standalone governance framework.

### F. Minimize reads/tokens

Preserve and strengthen:
- normal recovery: README -> CURRENT_STATUS -> active control pair -> exact pointer;
- WORKSPACE_POLICY is read for routing/ownership, not every Skill file;
- only selected Skills are read;
- each selected Skill reads only its own required authority/evidence;
- unchanged verified hashes/pointers are reused;
- cold RESULTS/HISTORY remain on-demand;
- Rule Audit is scoped to affected governance surfaces unless the task itself is repo-wide governance/cleanup.

## Acceptance

PASS only if:

1. WORKSPACE_POLICY is the sole WHEN owner for Skill invocation.
2. Each Skill is the sole HOW owner for its domain procedure, including its major-node/full checks.
3. Generic lifecycle code contains no unconditional model/research/data/rule/cleanup procedures.
4. Preflight/dispatcher catches a required Skill omission.
5. Selected Skill completion receipts are checked before terminal completion.
6. Validation Skill no longer claims every unrelated terminal must run model lifecycle checks.
7. Remote CI executes only universal integrity + selected-Skill-required checks for the exact task.
8. A simple verification/read-only fixture closes without unrelated Skill/domain checks.
9. A Candidate/Freeze/release/governance-major fixture proves the appropriate Skill still invokes its full required checks.
10. Rule Audit catches an injected duplicate WHEN/HOW trigger conflict.
11. Default recovery/read path remains minimal and selected-Skill-only.
12. Single-writer/CAS/exact-SHA/ACK, retry, MISS_MODEL, runtime levels, Jev boundaries remain intact.
13. No protected research/model/data semantics change.
14. Exactly one focused independent review of responsibility uniqueness/semantic consistency.
15. Exact-main CI and matching COMPLETE ACK succeed.

## Boundaries

- No new generic validation framework/profile hierarchy.
- No follow-on governance READY.
- No broad repo scan unless required by selected rule_audit scope.
- Unrelated findings are EVIDENCE_ONLY and nonblocking.
- Preserve Job4.5/V4, 2026 seal, Job5/6, Freeze and production boundaries.

## Recovery

Incremental read only. The current task may cross the legacy heavy terminal path once while replacing it. Critical defects in this refactor may be repaired in the same task; unrelated findings do not expand scope.
