status: READY
task_id: GOV63R-GOVERNANCE-DRIFT-YIELD-GUARDS-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: d03267009b450591218c4656ddc2b219c7a82ca1
dispatch_parent_commit: 46aa319792f01359844aa20f48980125d4a37fd7
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV63R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- AGENTS.md
- HANDOFF.md
- tools/README.md
- tools/do_job_preflight.ps1
- tools/set_executor_status.ps1
- RESULTS/GOV62R_README_RECOVERY_CONSOLIDATION_20260914.md
- RESULTS/JOB61R_MONSTER50_SOURCE_GENERATOR_GATE_20260914.md

target:
Apply the user-approved bounded governance correction after GOV62R. Fix the causes of governance drift rather than only current symptoms, while preserving the JOB61R Monster50 blocker and all research/model/data outcomes. This task owns five exact governance changes: Run Two job ownership alignment, concise replace-not-append current status, minimal skill inheritance, executor no-active-yield semantics, and audited HANDOFF removal if safe.

1_job_ownership_alignment:
- Restore/clarify the original Run Two separation in ROADMAP and MODULE_CONTRACTS.
- Job1 owns the pure core trade baseline: Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger. Job1 must not optimize, select, or tune Select/Entry/Profit/Exit behavior as a function of G. A frozen G/F1 compatibility interface may remain available for later work, but G must not be an active Job1 alpha-rule input or tuning axis.
- Job2 owns formal Market Safety/G, Crash, Recovery, Allocation/M, Sizing, portfolio exposure and NAV/compounding.
- Job3 owns 0050-relative attribution and integrated repair under its existing staged gate.
- Job4 owns G-conditioned cross-module interaction optimization, including any Green/Yellow/Orange/Red sensitivity changes to Select/Entry/Profit/Exit and other approved interactions.
- F1 remains a frozen/provisional research artifact for future Job2/Job4 use; do not retune or delete it.
- Do not open Job2, Job3, Job4 execution or 2026 in this governance task.
- Add an explicit authority-delta rule: when user-approved module/job ownership changes, the canonical owner files must be synchronized before a later dispatch may rely on the changed boundary. Conversation-only ownership decisions are not sufficient authority.

2_current_status_replace_not_append:
- Refactor CENTRAL/CURRENT_STATUS.md into concise current truth, not a chronological job diary.
- Preserve all current operative facts needed to resume Job1, especially JOB61R exact blockers, dated-industry PASS, monthly-revenue optional status, Rapid20 independence/blocker, F1 frozen/deferred status, current holdout boundaries, and exact Next Gate.
- Historical completed-job narratives must be replaced by compact conclusions plus cold evidence pointers only where useful. RESULTS is cold/on-demand evidence and is not read by default.
- Prefer a stable structure such as: status header; current mainline truth; frozen decisions/interfaces; active blockers; deferred/non-blocking debt; next gate; concise governance state/cold pointers.
- Add a durable replace-not-append rule to the canonical workflow authority so future terminal synchronization updates current facts instead of accumulating full historical narratives.
- Do not require arbitrary byte/line limits; correctness and concise current authority are the goal.

3_minimal_skill_inheritance:
- Tighten the Skill-First Dispatch Contract so each dispatch declares only skills actually needed by the task.
- required_skills is reserved for skills whose absence would make the task unsafe/incorrect; use_skills may include other genuinely applicable procedure skills, but must not be a conservative all-skills superset.
- Phase/job closure may legitimately require broader backup/cleanup/release/audit skills; ordinary bounded research/governance tasks should not inherit unrelated optimize/performance/profit_sum/release/etc.
- Update only the canonical policy/template/tooling actually responsible for this behavior. Do not create another registry or duplicate policy owner.

4_executor_yield_contract:
Root cause already established: preflight correctly creates the RUNNING lock, but governance currently permits an executor turn to end while executor_status remains ACTIVE, producing stale 'still running' state and forcing the user to ask again.
Implement the strongest enforceable no-active-yield contract using the existing lifecycle; do not add a daemon/watcher.
- Once RUNNING is acquired with executor_status ACTIVE, an intentional user-facing progress reply/yield is illegal while ACTIVE.
- Normal execution remains ACTIVE until a genuine terminal COMPLETE/BLOCKED/FAILED checkpoint is published; only then should the executor give the normal final user-facing result.
- If execution needs user input, transition to PENDING before yielding and state exactly what input/decision is needed.
- If execution must yield before terminal for a recoverable interruption/time/session boundary, transition to INTERRUPTED before yielding; the reply must say the task is interrupted/resumable, not 'still running'.
- Continue resumes the same RUNNING lock by INTERRUPTED/PENDING -> ACTIVE without a second preflight.
- ACTIVE must mean the executor is actually continuing execution in the current control flow, not merely that a RUNNING state was once acquired.
- Do not claim the platform can prevent an involuntary hard termination. If a hard termination cannot run a transition, document that residual limitation explicitly; the designed normal path must nevertheless never intentionally return a user-facing turn while ACTIVE.
- Update WORKSPACE_POLICY/AGENTS/tools docs and the exact executor tooling/instructions needed to make this behavior operationally enforceable where possible. Add focused tests/validation for changed lifecycle tooling if tooling code changes.
- Preserve existing lock ownership, no-second-preflight, PENDING/CONTINUE, terminal ACK, and same-session legal commit behavior.

5_handoff_audited_removal:
- GOV62R already made README the sole stable recovery entry and HANDOFF a deprecated non-required layer.
- Perform a targeted dependency audit for HANDOFF.md: exact code/tool/policy/reference consumers only, not a full-repo semantic rescan.
- If there is no live required dependency, follow cleanup + backup policy, migrate any uniquely required stable pointer to its proper existing owner if needed, then remove HANDOFF.md and all stale claims that it is an active recovery layer.
- If a live dependency prevents safe removal, keep HANDOFF deprecated, record the exact dependency and smallest follow-up action, and do not create another handoff-like file.

boundaries:
- Governance-only. Preserve JOB61R mainline_status and exact Monster50 source/formula blockers.
- Do not solve market/0050 provenance, 111 CA entitlement gaps, or D31/D36 formula selection here.
- No G retuning, Monster50 optimization, Rapid20 research, Profit/Exit optimization, Job2+, allocation/NAV/PnL, or 2026 access.
- No broad repo rescan or unrelated cleanup.
- Back up every governance/tool file before mutation per backup skill; use cleanup skill for HANDOFF deletion if authorized by dependency audit.
- CURRENT_STATUS terminal synchronization must leave the mainline Next Gate semantically unchanged except for clarifying that G-conditioned interaction work is deferred to Job4.

acceptance:
- ROADMAP/MODULE_CONTRACTS unambiguously place pure core trade modeling in Job1 and G-conditioned alpha interaction optimization in Job4; Job2/Job3 ownership remains coherent.
- An authority-delta guard prevents future conversation-only module/job boundary drift.
- CURRENT_STATUS is materially slimmer and current-state-oriented; historical RESULTS remain cold/on-demand evidence.
- Canonical workflow authority states replace-not-append current-status behavior.
- Skill inheritance is minimal-by-task and no longer defaults to a broad superset.
- Intentional user-facing yield while executor_status ACTIVE is prohibited; PENDING/INTERRUPTED/terminal paths are explicit and Continue resumes same lock. Focused validation passes for any changed tooling.
- HANDOFF.md is removed only if targeted dependency audit proves removal safe; otherwise exact live dependency is recorded without reactivating HANDOFF as normal recovery.
- JOB61R blocker and 2026 seal are unchanged.
- Targeted rule audit, workspace hygiene, backup checks, and Temporary Sweep where required pass or exact blockers are recorded.
- Terminal recommendation is exactly one of: GOV_GOVERNANCE_DRIFT_YIELD_GUARDS_COMPLETE, GOV_GOVERNANCE_DRIFT_YIELD_GUARDS_BLOCKED.

outputs:
- RESULTS/GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_20260914.md
- Update canonical governance files/tooling only as required by the five deltas above.
- Update CENTRAL/CURRENT_STATUS.md with concise governance completion/blocker while preserving JOB61R mainline truth.

completion: GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_COMPLETE | GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_BLOCKED | GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_FAILED
