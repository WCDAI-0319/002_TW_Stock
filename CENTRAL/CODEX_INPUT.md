status: BLOCKED
task_id: JOB2A4-TWG-DATA-TRUST-ALIGNMENT-AND-FORMAL-G-RELEASE-CLOSURE-20260919
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 2268a008eaad0192cc081cc4ab1a2dd2172b793b
dispatch_parent_commit: 4387ee0fffcbcd6999413864f07a5281a9d24fb1
mainline_job: JOB2
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2A4
additional_skills: global:implement,global:tdd,global:code-review

objective:
Execute Job2 Block A under the approved ACTIVE_JOB_CONTRACT: first synchronize coordinator/executor planning ownership, then align DATA trust authority to the approved Job2 reconstruction doctrine, close the selected Balanced Engine-Aligned formal G predicate as far as existing and authorized evidence permits, and materialize formal release evidence only if the predicate actually passes.

exact_authority:
- CENTRAL/ACTIVE_JOB_CONTRACT.json
- CENTRAL/ROADMAP.md#Job-2
- CENTRAL/WORKSPACE_POLICY.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- RESULTS/JOB2A2_TWG_FORMAL_G_RELEASE_GATE_DECISION_PACKAGE_20260919.md
- RESULTS/JOB2A3_TWG_TRUST_POLICY_RELAXATION_RECONCILIATION_20260919.md

phase_0_required_workflow_sync:
Before substantive Block A work, make the minimal durable workflow clarification:
- GPT/PGT coordinator owns material Job planning: wayfinder/grill/questionnaire/user decision/Decision Envelope synthesis.
- Codex/local executor owns repository synchronization and execution from an already approved Job Contract: research, data, implementation, TDD, review, evidence, terminalization.
- Normal Job-launch planning must not be re-created as Codex HITL.
- Executor may PENDING only for an exact reserved-user or outside-envelope decision under ACTIVE_JOB_CONTRACT.
Update only the smallest canonical workflow authority/doc pointer required. Verify it, then CONTINUE in this same task; do not terminalize or ask for another user approval after this sync.

block_a_contract:
Apply the already approved Job2 decisions:
- Formal G predicate = JOB2A2 Candidate B / Balanced Engine-Aligned.
- Historical reconstruction = verified continuous forward chain may support same-source historical bulk reconstruction without historical repeated-capture formality; preserve explicit gaps/discontinuities and never favorable-fill unknowns.
- Source fallback = semantic-equivalent proxy allowed only with explicit mapping, timing alignment, units/scale, continuity, and unchanged sensor meaning.
- Current individual trust baseline = JOB2A3 reconciled truth; do not revert to blanket repeated-capture gating.
- 2026 strategy outcomes remain sealed.

required_work:
1. Incremental read only: CURRENT_STATUS -> ACTIVE_JOB_CONTRACT -> DATA trust policy/manifest -> JOB2A3 reconciliation -> JOB2A2 selected predicate -> exact source/sensor pointers needed.
2. Synchronize DATA/PROJECT_DATA_TRUST_POLICY.md to the user-approved continuous-forward-chain historical reconstruction doctrine without weakening provenance, available-at, semantic continuity, revision handling, or explicit NA/gap rules.
3. Re-evaluate the 69 TW-G sensors deterministically under the aligned doctrine using existing evidence and any source/proxy validation already authorized by the active contract.
4. Where a pending sensor can be closed by an already-authorized exact/semantic-equivalent source path and existing evidence, validate and promote only if evidence actually satisfies the aligned policy.
5. Do not promote from URL existence alone; fail closed on unresolved semantics/timing/continuity.
6. Recompute pool/year/formal row readiness for the selected Candidate B predicate.
7. Separate mathematical warm-up from source-unavailable intervals and gate-policy failure.
8. P5/P7 complete-year breadth requirements remain binding; do not silently weaken or defer them.
9. If the selected predicate passes for a defensible formal interval/year, materialize the formal G-release evidence/ledger required to unblock the next sequential Job2 block.
10. If it does not pass after all in-envelope authorized closure work is exhausted, finish with an exact evidence-backed Block A blocker state and the smallest next internal action allowed by the active contract. Do not ask the user unless the remaining action is truly outside/reserved by the Decision Envelope.
11. Do not start Blocks B-G unless Block A reaches evidence-backed formal release in this task and the active contract/prerequisites explicitly permit same-task continuation. Otherwise terminalize Block A cleanly for the next internal task.

soft_checkpoint:
At each natural sub-block boundary run applicable research/data validation; use code-review for code/tooling changes plus the Job-level drift check from WORKSPACE_POLICY. PASS or REPAIRABLE_WITHIN_ENVELOPE continues automatically. Only OUTSIDE_ENVELOPE may PENDING.

outputs:
- updated canonical DATA trust authority/manifest only where justified
- deterministic reconciled sensor/pool/year/formal-readiness evidence under selected Candidate B
- formal G release artifact/ledger only if predicate passes
- RESULTS/JOB2A4_TWG_DATA_TRUST_ALIGNMENT_AND_FORMAL_G_RELEASE_CLOSURE_20260919.md
- minimal CURRENT_STATUS sync

tests_and_verification:
- deterministic 69-sensor trust reconciliation
- selected Candidate B readiness tests
- no 2026 outcome/alpha/PnL leakage
- DATA/source validator
- relevant model-version/cutover audits proving no model-version change unless a formal G release artifact is explicitly allowed without version promotion
- focused workflow ownership regression if code/policy tooling changes
- repository ownership audit
- rule audit
- git diff --check
- workspace hygiene
- exact final main SHA governance.yml SUCCESS before terminal ACK

completion:
JOB2A4_FORMAL_G_RELEASE_COMPLETE
JOB2A4_FORMAL_G_RELEASE_BLOCKED
JOB2A4_FORMAL_G_RELEASE_FAILED

interruption_rule:
Do not voluntarily stop after phase_0, trust-policy alignment, sensor reconciliation, source/proxy validation, or readiness recomputation. Continue through all in-envelope Block A work, verification, commit/push, exact-SHA CI and terminal ACK. PENDING is only for an exact reserved-user/outside-envelope decision; ordinary evidence gaps that are exhausted become evidence-backed BLOCKED, not a preference-to-stop checkpoint.
