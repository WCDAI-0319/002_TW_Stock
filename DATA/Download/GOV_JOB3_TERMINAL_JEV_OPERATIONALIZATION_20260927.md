# Job3 Terminal Authority Repair + Jev Operationalization

status: USER_AUTHORIZED_TRANSITION
task_id: GOV-JOB3-TERMINAL-JEV-OPERATIONALIZATION-20260927
task_class: architecture_review
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB3
uses_2026_outcomes: false
execution_scope: TASK

## User authorization and objective

User explicitly authorized this bounded governance repair on 2026-09-27 after Job3 three-stage research completed.

This task MUST NOT start Job3.5, Job4, Job5, Job6, Freeze, production promotion, or 2026 evaluation.

Objectives:
1. close the remaining Job3 terminal-authority contradictions;
2. operationalize Jev so it participates at useful decision points rather than existing only as a validated-but-unused capability;
3. remove the global hard confidence gate semantics;
4. integrate model maturity, data completeness, unresolved-risk, blocker, candidate, cleanup, and next-runtime advisory checkpoints;
5. require a terminal recommendation for the next GPT/Codex AI level and context/reasoning profile;
6. preserve deterministic authority, PIT/source, CI, hash, user-gate, and Freeze precedence.

## Exact starting state

Expected origin/main:
de36208f9b421aed275785c9d10643cea237bcb1

Expected origin/gpt-dispatch parent before this ingress:
2355f03ca173ad26b6c1ef787bc023468fcf8a1c

Before mutation:
- fetch origin/main and origin/gpt-dispatch;
- verify origin/main is the expected SHA or STOP and report;
- verify no RUNNING dispatch owner exists;
- require clean main worktree;
- do not reset/rebase/force;
- follow SKILLS/backup/SKILL.md before first governance mutation.

## Phase A — Job3 terminal authority reconciliation

The Job3 research transaction is already terminal:
- CURRENT_STATUS says JOB3-LOSER-DILUTION-THREE-STAGE-CONTINUATION-20260927__COMPLETE;
- gpt-dispatch CODEX_INPUT and CODEX_JOB_STATE are COMPLETE;
- terminal main SHA de36208f9b421aed275785c9d10643cea237bcb1 passed exact-SHA governance CI;
- result is RESULTS/JOB3_LOSER_DILUTION_THREE_STAGE_CONTINUATION_20260927.md;
- FRONT_MIDDLE_BACK remains RESEARCH_ONLY_NOT_FROZEN and PIT_PROXY_RESEARCH_ONLY.

Repair canonical authority so no completed task remains ACTIVE.

At minimum reconcile:
- CENTRAL/ACTIVE_JOB_CONTRACT.json
- CENTRAL/MAINLINE_AUTHORIZATION.json
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- CENTRAL/SKILL_ROUTING_POLICY.json
- affected tools/tests only where needed

Required semantics:
- completed Job3 task is terminal/complete, not ACTIVE;
- Job3 remains at user decision gate JOB3FBM;
- no Job3.5 or later phase is authorized;
- no production Freeze/adoption;
- 2026 remains sealed;
- do not rewrite Job3 research evidence or historical Job1/Job2 Freeze evidence;
- quarantine/archive cleanup remains separately gated.

## Phase B — remove the global Jev confidence permission gate

Current policy uses confidence_threshold=0.75 as if advisory output below the threshold cannot be used.

Replace that with:
- confidence is advisory metadata, NOT a binary permission gate;
- low-confidence output may still inform low/medium-risk routing or triage;
- confidence affects presentation, uncertainty, optional escalation, and corroboration expectations;
- deterministic facts and user-reserved gates, not confidence, decide authority;
- Jev unavailable/malformed remains non-blocking with deterministic fallback;
- disagreement with exact authority/tests/CI/hash/PIT/source evidence is logged and deterministic evidence wins.

Do not invent a replacement universal threshold.

Risk governs allowed effect:
- LOW: context relevance, read priority, runtime/model/reasoning suggestion, next-step ordering. Jev may directly influence advisory routing.
- MEDIUM: blocker/root-cause triage, candidate shortlist, research-path ranking, maturity assessment, data-gap prioritization. Jev may influence which lawful path is tested next but must be checked against evidence/results.
- HIGH: cleanup/deletion disposition, PIT/source certification, Freeze/promotion, roadmap/job transition, destructive repository action. Jev may only flag/triage; existing deterministic/user gates remain mandatory.

## Phase C — Jev lifecycle decision checkpoints

Do NOT call Jev in every replay/test loop.

For each eligible decision point below, the workflow must either:
A. invoke Jev with minimized typed input; or
B. record a deterministic skip reason.

A skip is valid when:
- deterministic authority already yields one unique lawful answer;
- there is no meaningful decision to rank;
- identical decision_class + materially identical input/evidence hashes already have a reusable Jev result;
- outbound-data/data-minimization policy forbids safe input;
- Jev is unavailable/malformed;
- the checkpoint is irrelevant to the task.

Eligible checkpoints:

1. TASK_START_CONTEXT
- relevant files/sections/evidence;
- what can remain cold;
- broad-read avoidance;
- initial runtime model/reasoning recommendation.

2. MULTI_PATH_NEXT_ACTION
- when >=2 lawful in-envelope paths exist;
- rank next actions and identify likely information gain.

3. BLOCKED_PRECHECK
- before claiming outer BLOCKED/INTERRUPTED for a research/governance problem;
- identify credible unattempted lawful paths or root-cause domains.

4. CANDIDATE_TRIAGE
- when multiple material Candidates exist, especially >=3;
- duplicate/dominated/complementary/trade-off/maturity triage;
- never Freeze or promote.

5. MODEL_READINESS
- when a model/candidate materially takes shape, finalist selection is approached, or a Job decision gate is reached.

6. DATA_READINESS
- when model readiness is evaluated or source/reference/replay/PIT completeness could change interpretation.

7. INTERACTION_REVIEW
- when >=2 modules/rules jointly affect the outcome;
- flag missing interaction cells, attribution gaps, or likely confounding;
- prefer interaction analysis over isolated parameter tuning when evidence warrants it.

8. CLEANUP_QUARANTINE_TRIAGE
- unique/rebuildable/superseded/duplicate/local-only/restore-risk classification;
- never delete unique evidence or bypass cleanup approval.

9. TERMINAL_UNRESOLVED_RISK
- before task terminal package;
- identify material unresolved paths, evidence gaps, and whether task closure overclaims maturity.

10. NEXT_RUNTIME_RECOMMENDATION
- every terminal task that has a plausible next task/decision;
- recommend the next GPT coordinator and Codex execution capability level.

## Phase D — model readiness and data completeness advisory schema

At MODEL_READINESS / DATA_READINESS, produce a typed or constrained record covering at minimum:

Model:
- maturity: EXPLORATORY / RESEARCH_CANDIDATE / GENERAL_SOLUTION_CANDIDATE / INTEGRATION_READY / PROMOTION_BLOCKED;
- alpha/effect evidence strength;
- cross-year/regime robustness;
- strongest-year dependence;
- interaction coverage and unresolved interactions;
- parameter/neighborhood stability;
- concentration/utilization and structural side effects;
- downside/MDD behavior;
- turnover/cost/execution sensitivity;
- benchmark dependence;
- hindsight/leakage risk;
- candidate uniqueness vs duplicate/dominated alternatives;
- reproducibility/lineage state;
- unresolved material paths.

Data:
- DEFINITION_COMPLETE;
- REFERENCE_COMPLETE;
- BYTES_PRESENT;
- REBUILDABLE;
- REPLAY_VERIFIED;
- PIT_CERTIFIED;
- RESTORE_TESTED where relevant;
- source/provenance integrity;
- decision-time availability;
- legacy-engine or semantic incompatibility;
- missing source bytes/coverage;
- whether each gap is harmless for current research, material to interpretation, or blocking promotion.

Do not collapse these dimensions into one PASS.

Jev output is advisory; deterministic audits and exact source evidence own the factual status.

## Phase E — next-run AI level recommendation

Every completed task with a plausible next step must leave a compact machine/human-readable recommendation containing:

- next_task_type;
- gpt_coordinator_model_class: Luna / Sol / other available class without hard-wiring project truth;
- gpt_reasoning_level: instant/medium/high or current equivalent;
- codex_execution_profile/model recommendation when relevant;
- rationale;
- context_scope/exact pointers to read;
- cold paths to avoid;
- expected mechanical-vs-semantic workload;
- escalation_condition;
- whether Jev should be used at task start and for which decision classes;
- evidence hashes supporting the recommendation where practical.

User-selected runtime override remains authoritative.

The recommendation is advisory and may become stale if task scope changes.

## Phase F — Jev evidence and caching contract

When Jev is invoked or skipped at an eligible checkpoint, evidence should capture:

checkpoint
decision_class
risk_level
jev_invoked
input_scope
input_evidence_hashes_or_compact_fingerprint
result
confidence_or_uncertainty
deterministic_facts
advisory_effect
override_or_fallback
material_effect
skip_reason
effective_runtime_model/reasoning when relevant

Rules:
- no secrets/API keys;
- no raw large repository payload when compact facts/hashes suffice;
- same decision class + materially unchanged evidence should reuse cached advisory output rather than repeat the call;
- changed semantics/evidence invalidates reuse;
- do not invent token savings;
- measure calls/read bytes/chars only when practical.

## Phase G — regression tests

Add/repair targeted tests proving at least:

1. confidence below 0.75 is not automatically discarded as advisory;
2. low-confidence LOW-risk advice may influence lawful routing while retaining uncertainty;
3. HIGH-risk Jev advice cannot authorize deletion, PIT certification, Freeze, promotion, roadmap/job transition, or destructive writes;
4. deterministic rule/CI/hash/PIT/source conflict always wins over Jev;
5. unavailable/malformed Jev falls back without blocking ordinary lawful work;
6. eligible decision checkpoints require invoke-or-skip evidence;
7. identical evidence/class may reuse prior Jev output instead of repeated calls;
8. changed evidence invalidates reuse;
9. BLOCKED_PRECHECK cannot claim outer blocked while a credible unattempted lawful path remains without explicit disposition;
10. candidate/model readiness schema covers required fields;
11. data readiness preserves separate completeness dimensions;
12. terminal package contains next-runtime recommendation when a next task exists;
13. completed Job3 authority cannot remain ACTIVE;
14. this governance task does not create Job3.5 READY or open 2026.

Do not weaken existing governance tests to make these pass.

## Phase H — current quarantine/data limits remain intact

Preserve prior governance decisions:
- JOB3_RESCUE quarantine = BACKUP_ONLY;
- JOB4_PREFLIGHT recovery = UNKNOWN_BLOCKED;
- WORKSPACE_RECOVERY = UNKNOWN_BLOCKED;
- no deletion/move without separate authority and restoration/unique-evidence checks.

Current model/data package remains PIT_PROXY_RESEARCH_ONLY unless exact deterministic certification separately proves otherwise.

## Architecture / execution topology

This task spans several concerns but mutates overlapping authority files.

Default execution should therefore remain one coordinated transaction to avoid conflicting writes.

If local agent delegation is available:
- Agent A may perform read-only terminal-authority/workflow analysis and regression design.
- Agent B may perform read-only Jev lifecycle/readiness/schema/test design.
- Coordinator owns all canonical file mutations, interaction reconciliation, final test execution, push, and terminal evidence.

Do not let multiple agents modify the same authority files concurrently.

## Deliverables

At minimum:
1. terminal-synchronized canonical authorities;
2. operational Jev policy/checkpoint/readiness schema in existing owners;
3. targeted implementation/helpers only if required;
4. regression tests;
5. one concise primary result, e.g.
   RESULTS/GOV_JOB3_TERMINAL_JEV_OPERATIONALIZATION_20260927.md
6. one compact machine-readable Jev checkpoint/readiness policy or validation artifact only if it materially improves reproducibility;
7. scoped backup + rollback mapping;
8. terminal next-run AI level recommendation.

Avoid creating another controller tier or duplicate authority file.

## Verification and terminal behavior

After changes:
- run targeted regression tests;
- run full governance/rule/reference/model-dependency checks required by changed scope;
- run git diff --check;
- verify worktree clean after commit;
- push main through the existing legal terminal workflow;
- require exact pushed main SHA governance CI success;
- terminal-sync this governance task as COMPLETE;
- leave Job3 at JOB3FBM user decision gate.

STOP after governance COMPLETE.

Explicitly prohibited in this transaction:
- no Job3.5 READY;
- no Job3.5 execution;
- no Job4/5/6;
- no Freeze/promotion;
- no 2026 outcomes;
- no quarantine/archive deletion.
