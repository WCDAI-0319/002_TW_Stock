# Governance Maintenance + Jev Integration + Job3 Continuation Preparation

status: USER_AUTHORIZED_TRANSITION
task_id: GOV-TWSTOCK-GOVERNANCE-JEV-DATA-HYGIENE-JOB3-CONTINUATION-20260927
task_class: architecture_review
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB3
uses_2026_outcomes: false
execution_scope: TASK

## User authorization

User explicitly authorized this governance maintenance on 2026-09-27 and explicitly corrected the Job3 interpretation:

- The prior task JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927 is COMPLETE as a bounded research task.
- Its selected candidate CURRENT_G__IM_POWER_STRONG_120 is a useful **middle-layer allocation baseline/candidate**, not the complete Job3 General Solution.
- Job3 must continue the loser-dilution problem across three causal layers:
  1. FRONT: loser avoidance in Select / Entry.
  2. MIDDLE: I×M / concentration / winner overweight and capital routing.
  3. BACK: observable loser-deterioration patterns and earlier exit.
- Existing research/data/code MUST be reused first. Do not restart these three lines from zero.

No 2026 outcomes. No Freeze. No Job3.5 execution optimization during this governance maintenance.

## Exact starting state

Expected origin/main at transition start:
09e3e23cdaa41cb9984db7808f3cc6b1653454bb

Expected origin/gpt-dispatch parent before this ingress:
9c9d7b912fb06fe38bcabe9258697bc2e1fd01e4

The ingress commit itself may advance gpt-dispatch; the parent SHA above is provenance, not a requirement that current gpt-dispatch HEAD remain equal to it.

Before mutation:
- fetch origin/main and origin/gpt-dispatch;
- verify origin/main is the expected SHA or STOP and report;
- verify no RUNNING dispatch owner exists;
- verify clean main worktree except explicitly classified local-only governance audit input;
- do not reset/rebase/force.

## Required local input

Read and ingest:
C:\Users\User\Desktop\OPEN_AI\TW_Stock\DATA\Download\TW_Stock_Governance_Audit_20260927.md

Treat it as audit input, not authority. Promote validated findings to canonical governance/result files, then classify/remove the transient copy only after preservation of unique evidence.

## Phase A — scoped backup and authority reconciliation

Before first mutation follow SKILLS/backup/SKILL.md.

Back up only files actually touched, preserving paths/hashes and adding thin BACKUP_HISTORY index.

Reconcile at minimum:
- CENTRAL/ROADMAP.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/MAINLINE_AUTHORIZATION.json
- CENTRAL/ACTIVE_JOB_CONTRACT.json
- CENTRAL/WORKSPACE_POLICY.md
- CENTRAL/SKILL_ROUTING_POLICY.json
- CENTRAL/ARCHITECTURE_REVIEW_STATE.json
- README.md
- AGENTS.md
- MODEL/ARCHITECTURE.md
- .codex/config.toml only if needed to remove stale hard-coded governance assumptions; do not force a user model choice
- affected tools/tests

Required semantic repairs:
1. Clear stale contradiction where MAINLINE_AUTHORIZATION still says the completed Job3 task is ACTIVE.
2. Keep roadmap ownership:
   Job3 = General Solution / alpha + exposure architecture;
   Job3.5 = Add/Reduce/action burden/execution;
   Job4 = final integration/robustness/freeze candidate;
   Job5 = bounded fine-tune;
   Job6 = sealed 2026.
3. Remove/supersede stale text that assigns all G-conditioned interaction exclusively to the old Job4 meaning.
4. Keep one owner per mutable fact; README/AGENTS remain short entry points.
5. Mark CURRENT_G__IM_POWER_STRONG_120 as MIDDLE_LAYER_BASELINE / research evidence, not complete General Solution Final.
6. Current Job3 remains open for the three-stage loser-dilution continuation.

## Phase B — fix confirmed governance/tooling defects

### B1 dependency-audit fail-open defect

Confirmed prior audit finding:
DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv may express a module-only consumer scope such as:
Portfolio / Execution

while tools/module_dependency_audit.py only matches:
Portfolio / Execution:Core

This can produce expected={} and allow an empty reference dependency declaration to pass.

Determine the intended legal scope semantics, then repair fail-closed behavior and tests. Unknown module/lane/scope must not silently mean no dependency.

Regression cases:
- module-only dependency
- module:lane dependency
- shared dependency across lanes
- unknown module
- unknown lane
- empty declaration
- extra/unknown dependency
- EVALUATION_ONLY exclusion
- all existing module snapshots

Do not rewrite historical Freeze evidence to hide a newly discovered validation gap. Record correction lineage.

### B2 preflight mutable-authority ordering

tools/do_job_preflight.ps1 currently reads MAINLINE_AUTHORIZATION before pull and later may compare a stale in-memory authorization after main changes.

Repair so mutable main authority used for execution checks is read from the final aligned main HEAD after ff-only synchronization.

Add regression fixtures for stale local main, legal ff-only, true divergence, dirty tree, changed authorization, blob mismatch.

### B3 activation / state semantics

Document and test a non-circular COMPLETE -> approved activation -> ACTIVE contract -> exact-SHA CI -> READY path.

Do not create a daemon/controller tier.
Do not make ingress-parent SHA equal current dispatch HEAD forever.
Parent/provenance, input blob, dispatch state blob, and start-main SHA are distinct concepts.

Reconcile RUNNING/ACTIVE/INTERRUPTED semantics so lock ownership and observable executor activity are not conflated.

## Phase C — Jev advisory integration

Jev is installed in the local Codex environment. First verify its executable/tool contract locally; do not assume an undocumented command/API.

Jev is an **advisory/triage layer only**. It never becomes a canonical authority owner.

Integrate its permitted use into existing WORKSPACE_POLICY + SKILL_ROUTING_POLICY (prefer existing owners; do not add another controller authority).

Permitted Jev decision classes include:
1. context relevance / which files or sections deserve full model read;
2. task complexity and model recommendation: Luna vs Sol / reasoning effort;
3. blocker classification and likely root-cause domain;
4. next-action / next-step ranking when multiple lawful in-envelope paths exist;
5. whether an unattempted path appears actionable and therefore a task must not claim outer BLOCKED yet;
6. Candidate/model maturity triage;
7. Candidate/model duplicate/dominated/trade-off shortlist;
8. data-governance risk classification;
9. data completeness / missing evidence triage;
10. duplicate, superseded, rebuildable, local-only, unique-evidence and cleanup-candidate classification;
11. source/artifact relevance and stale-pointer triage.

Hard precedence:
deterministic rule / exact authority / tests / CI / hashes / PIT validation
> Jev advisory
> Luna/Sol escalation
> user-reserved decision / Freeze.

Jev MUST NOT:
- Freeze/promote production model;
- alter Roadmap or user gates autonomously;
- certify PIT/source integrity;
- delete unique evidence;
- override deterministic validation;
- generate live G/I/M investment decisions as model truth;
- treat a probability/classification as proof.

Require:
- typed output or constrained schema;
- confidence/uncertainty when supported;
- escalation threshold for ambiguous/high-risk decisions;
- deterministic fallback when Jev is unavailable;
- task evidence records Jev use only when it materially changes routing/triage.

## Phase D — GPT-6 / token-minimization governance

Update governance wording for GPT-6-era execution without hard-wiring one runtime model as project truth.

Policy goals:
- Jev can recommend routing.
- Luna handles mechanical/high-volume/read/filter/replay work by default when adequate.
- Sol handles semantic bugs, cross-module reasoning, architecture/governance, hard causal research and final integration.
- actual effective model/reasoning/config source is recorded per task when relevant.
- user-selected runtime override remains authoritative over repo defaults.

Token/context rules:
- same verified hash: do not reread full file without reason;
- exact pointer/section before broad file;
- summarize/filter large CSVs programmatically before LLM review;
- cold RESULTS/HISTORY are read only by exact evidence pointer;
- continuation prompts carry delta + exact pointers, not full history;
- one primary result + one machine manifest per task where possible;
- skill HOW is referenced, not pasted into dispatch;
- full replay only when changed dependency/semantic requires it.

Measure read-count / bytes-or-chars / repeated-hash reads when practical; do not invent exact token savings.

## Phase E — workspace / data hygiene

Inspect these sibling local directories, read-only first:
- C:\Users\User\Desktop\OPEN_AI\TW_Stock_JOB3_RESCUE_QUARANTINE_20260925
- C:\Users\User\Desktop\OPEN_AI\TW_Stock_quarantine_JOB4_PREFLIGHT_RECOVERY_20260926_131500
- C:\Users\User\Desktop\OPEN_AI\TW_Stock_WORKSPACE_RECOVERY

For each collect:
- git remote
- branch / HEAD
- merge-base / ancestry to canonical main
- git status
- unique commits
- tracked/untracked unique files
- file hashes for unique evidence
- whether each item already exists in canonical main/history/backup
- size

Classify each:
KEEP_ACTIVE
MERGE_EVIDENCE
BACKUP_ONLY
SAFE_TO_DELETE_AFTER_APPROVAL
UNKNOWN_BLOCKED

Do not delete any sibling directory in this task unless an existing explicit cleanup authority already permits it and unique-evidence + backup/restore checks pass. Otherwise only produce a cleanup recommendation.

Also audit repository:
- stale/dead pointers
- duplicate authority
- superseded governance left as active wording
- duplicate candidate/data artifacts
- mislocated DATA/RESULTS/HISTORY files
- local-only ignored artifacts lacking restore coverage
- current source/dependency completeness

Separate statuses:
DEFINITION_COMPLETE
REFERENCE_COMPLETE
BYTES_PRESENT
REBUILDABLE
REPLAY_VERIFIED
PIT_CERTIFIED
RESTORE_TESTED

Never collapse them into one PASS.

## Phase F — Job3 reuse inventory and continuation plan

This is a HARD reuse-first requirement.

Before running any new Job3 research, create a machine-readable reuse matrix with:
artifact/path | hash | original task | semantics | decision-time/PIT status | compatible with corrected target-weight engine? | FRONT/MIDDLE/BACK role | REUSE_DIRECT / REPLAY_ONLY / DIAGNOSTIC_ONLY / SUPERSEDED | reason.

Do NOT broad-rescan or regenerate data already available and semantically compatible.
Do NOT regenerate candidate carriers merely for convenience.
Recompute only when:
- source/hash is missing or unverifiable;
- old artifact used the invalid residual-capacity engine and no corrected-engine projection is possible;
- timing/semantic mismatch makes direct reuse unsafe;
- new candidate rule requires genuinely new decision-time fields.

### Known FRONT evidence to inventory first

- DATA/derived/job1_select_entry/job78r_tier_contract_20260915/
- DATA/derived/rapid20_job1/job77r_select_entry_20260915/
- DATA/derived/job3_attribution/reentry_comparison_20260921_v1/
- DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f*_2025_*/
- DATA/derived/job4_20260925/round1_select_causal.csv
- DATA/derived/job4_20260925/round1_entry_causal.csv
- DATA/derived/job4_20260925/round1_entry_neighbourhood.csv
- DATA/derived/job4_20260925/round1_reentry_yearly.csv
- CODE/monster50/select_entry_generator.py
- CODE/rapid20/job77r_select_entry.py
- CODE/research/build_job3_reentry_comparison.py

Goal:
identify decision-time loser patterns that support upstream exclusion/downweight or Entry confirmation, without using realized loser labels live.

### Known MIDDLE evidence to inventory first

- DATA/derived/job3_general_solution_20260927/
  including feature_separability/, fixed_direction_feature_auc.csv,
  candidate_summary.csv, causal_decomposition.csv,
  current reference and IM_POWER_STRONG_120 replay.
- DATA/derived/job3_corrective_20260923/i_allocation_interaction_decomposition.csv
- DATA/derived/job4_im_addreduce_lifecycle_20260926/a1_im_candidate_comparison.csv
- DATA/derived/job4_im_addreduce_lifecycle_20260926/a1_ret20_allocation034*/
- DATA/derived/job4_im_addreduce_lifecycle_20260926/a1_revenue*/
- CODE/research/build_job3_i_revenue_*.py
- CODE/research/build_job3_i_repeat_add_orders.py
- CODE/research/build_job3_rescue_ret20_priority.py
- CODE/research/run_job3_general_solution_gxm.py

CURRENT_G__IM_POWER_STRONG_120 is the middle-layer baseline, not final Job3.

Goal:
find better year-agnostic capital concentration using existing decision-time evidence before inventing new features.

### Known BACK evidence to inventory first

- DATA/derived/job3_second_revision/root_cause_20260922/yearly_selected_exit_reason.csv
- DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f*_2025_*/
- DATA/derived/job3_third_revision/run1_full_recovery_20260923/r5_d72_weak_repeat_d3_2025_summary.json
- DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_only_exit_pinned*/
- DATA/derived/job4_20260925/round1_exit_causal.csv
- DATA/derived/job4_20260925/ROUND1_EXIT_DECISION.md
- DATA/derived/job4_im_addreduce_lifecycle_20260926/c_lifecycle_comparison.csv
- DATA/derived/job4_im_addreduce_lifecycle_20260926/b2_deterioration_x_profit_budget250/
- DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/
- DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit5_nav/
- DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit10_nav/
- DATA/derived/job4_final_integrated_20260926/wave2_finalist_exit20_nav/
- CODE/research/build_job3_run1_failure_exit.py
- CODE/research/build_job3_run1_d72_weak_repeat_exit.py
- CODE/research/build_job3_rescue_winner_lifecycle.py
- CODE/research/run_job4_im_addreduce_lifecycle.py

Goal:
separate observable post-entry deterioration from hindsight loser status and test earlier exit only where decision-time evidence supports it.

### Next Job3 research order after governance

FRONT attribution/reuse
-> MIDDLE attribution/reuse
-> BACK attribution/reuse
-> minimal new tests only for unresolved gaps
-> matched three-axis causal matrix:
  FRONT only
  MIDDLE only
  BACK only
  FRONT+MIDDLE
  MIDDLE+BACK
  FRONT+BACK
  FRONT+MIDDLE+BACK
-> robustness / chronology / strongest-year exclusion / risk / cost / PIT/source checks
-> true GENERAL_SOLUTION candidate.

Do not use calendar-year identity as a live feature.
2019/2024/2025 are diagnostics, not fitting keys.
2022 remains mandatory downside control.
No 2026.

Job3.5 starts only after this three-stage General Solution is selected.

## Deliverables for this governance task

1. RESULTS/GOV_TWSTOCK_GOVERNANCE_JEV_DATA_HYGIENE_20260927.md
2. DATA/derived/gov_twstock_20260927/governance_conflict_matrix.csv
3. DATA/derived/gov_twstock_20260927/model_data_completeness_matrix.csv
4. DATA/derived/gov_twstock_20260927/workspace_quarantine_inventory.csv
5. DATA/derived/gov_twstock_20260927/jev_advisory_validation.csv
6. DATA/derived/gov_twstock_20260927/job3_three_stage_reuse_matrix.csv
7. docs/superpowers/plans/2026-09-27-job3-loser-dilution-three-stage-continuation.md
8. regression tests for repaired dependency/preflight/activation semantics
9. scoped backup + rollback mapping

## Terminal behavior

After governance changes:
- run targeted tests;
- run full governance/rule/reference/model dependency checks required by changed scope;
- push main;
- require exact pushed main SHA governance CI success;
- update CURRENT_STATUS concisely;
- reset ARCHITECTURE_REVIEW_STATE only if the required read-only architecture review was actually completed and evidenced.

Then prepare the next Job3 continuation:
- create/activate an ACTIVE_JOB_CONTRACT for the user-authorized three-stage Job3 continuation;
- publish a matching READY pair on gpt-dispatch using the exact post-governance main SHA;
- STOP after READY publication.

Do NOT execute the Job3 research in the same governance-maintenance transaction.
Do NOT cross to Job3.5.
Do NOT Freeze.
