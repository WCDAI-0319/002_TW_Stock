status: COMPLETE
task_id: GOV63R-GOVERNANCE-DRIFT-YIELD-GUARDS-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: d03267009b450591218c4656ddc2b219c7a82ca1
dispatch_parent_commit: 46aa319792f01359844aa20f48980125d4a37fd7
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV63R

use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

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
Apply the user-approved bounded governance correction after GOV62R. Fix causes of governance drift while preserving the JOB61R Monster50 blocker and all research/model/data outcomes. This task owns five exact governance changes: Run Two job ownership alignment, concise replace-not-append current status, minimal skill inheritance, executor no-active-yield semantics, and audited HANDOFF removal if safe.

1_job_ownership_alignment:
- Restore/clarify the original Run Two separation in ROADMAP and MODULE_CONTRACTS.
- Job1 owns the pure core trade baseline: Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger. Job1 must not optimize, select, or tune Select/Entry/Profit/Exit behavior as a function of G. A frozen G/F1 compatibility interface may remain for later work, but G is not an active Job1 alpha-rule input or tuning axis.
- Job2 owns formal Market Safety/G, Crash, Recovery, Allocation/M, Sizing, portfolio exposure and NAV/compounding.
- Job3 owns 0050-relative attribution and integrated repair under its existing staged gate.
- Job4 owns G-conditioned cross-module interaction optimization, including Green/Yellow/Orange/Red sensitivity changes to Select/Entry/Profit/Exit and other approved interactions.
- F1 remains frozen/provisional for future Job2/Job4 use; do not retune or delete it.
- Add an authority-delta rule: user-approved module/job ownership changes must be synchronized into canonical owner files before later dispatches rely on them; conversation-only changes are insufficient authority.

2_current_status_replace_not_append:
- Refactor CENTRAL/CURRENT_STATUS.md into concise current truth, not a chronological job diary.
- Preserve current operative facts needed to resume Job1: JOB61R exact blockers, dated-industry PASS, monthly-revenue optional status, Rapid20 independence/blocker, F1 frozen/deferred status, holdout boundary, exact Next Gate.
- Replace historical completed-job narratives with compact conclusions plus cold evidence pointers only where useful. RESULTS remains cold/on-demand evidence and is not read by default.
- Add a durable replace-not-append rule to canonical workflow authority so future terminal sync updates current facts instead of accumulating history.

3_minimal_skill_inheritance:
- Each dispatch declares only skills actually needed by the task.
- required_skills is reserved for skills whose absence makes the task unsafe/incorrect; use_skills must not be a conservative all-skills superset.
- Phase/job closure may require broader skills; ordinary bounded work must not inherit unrelated optimize/performance/profit_sum/release/etc.
- Before publishing READY, dispatch authoring must validate every declared required_skills path exists at the dispatch base. A nonexistent required path must be corrected before READY. Executor preflight remains fail-closed as a second line of defense.
- Update only the canonical policy/template/tooling that owns this behavior; no new registry.

4_executor_yield_contract:
Root cause: preflight correctly creates RUNNING, but current governance allows a turn to end while executor_status remains ACTIVE, producing stale 'still running' state.
- Once RUNNING is acquired with executor_status ACTIVE, intentional user-facing progress yield is illegal while ACTIVE.
- Normal execution stays ACTIVE until genuine terminal COMPLETE/BLOCKED/FAILED publish; only then return the normal final result.
- Need user input -> set PENDING before yielding and state exact needed decision/input.
- Recoverable time/session interruption -> set INTERRUPTED before yielding and state resumable interruption, never 'still running'.
- Continue resumes the same RUNNING lock by INTERRUPTED/PENDING -> ACTIVE without second preflight.
- ACTIVE means execution is actually continuing in current control flow, not merely that RUNNING was once acquired.
- Do not claim involuntary hard termination can always transition state; document that residual limitation. Normal intentional path must never return while ACTIVE.
- Update WORKSPACE_POLICY/AGENTS/tools docs and exact executor tooling/instructions needed; add focused lifecycle validation if tooling changes.
- Preserve lock ownership, no-second-preflight, PENDING/CONTINUE, terminal ACK, same-session legal commit behavior.

5_handoff_audited_removal:
- GOV62R made README the sole stable recovery entry and HANDOFF deprecated/non-required.
- Perform a targeted dependency audit for HANDOFF.md: exact code/tool/policy/reference consumers only, no broad semantic rescan.
- If no live required dependency: back up affected governance files, migrate any unique stable pointer to its proper existing owner if needed, remove HANDOFF.md, and remove stale claims that it is an active recovery layer.
- Do not substitute SKILLS/cleanup-research-artifacts/SKILL.md for this governance-file removal; that skill is scoped to research-artifact cleanup. Use backup + targeted rule audit + workspace hygiene and the user's explicit removal approval.
- If a live dependency prevents safe removal, keep HANDOFF deprecated and record exact blocker/smallest follow-up; create no replacement handoff file.

boundaries:
- Governance-only. Preserve JOB61R mainline_status and exact Monster50 source/formula blockers.
- Do not solve market/0050 provenance, 111 CA entitlement gaps, or D31/D36 formula selection.
- No G retuning, Monster50 optimization, Rapid20 research, Profit/Exit optimization, Job2+, allocation/NAV/PnL, or 2026 access.
- No broad repo rescan or unrelated cleanup.
- Back up every governance/tool file before mutation per backup skill.
- CURRENT_STATUS terminal sync leaves the mainline Next Gate semantically unchanged except clarifying G-conditioned interaction is deferred to Job4.

acceptance:
- ROADMAP/MODULE_CONTRACTS place pure core trade modeling in Job1 and G-conditioned alpha interaction optimization in Job4; Job2/Job3 remain coherent.
- Authority-delta guard prevents conversation-only module/job boundary drift.
- CURRENT_STATUS is materially slimmer/current-state-oriented; historical RESULTS remain cold/on-demand.
- Canonical workflow authority states replace-not-append behavior.
- Skill inheritance is minimal-by-task; required skill paths are existence-validated before READY.
- Intentional user-facing yield while ACTIVE is prohibited; PENDING/INTERRUPTED/terminal paths explicit; Continue resumes same lock; focused validation passes for changed tooling.
- HANDOFF removed only if targeted dependency audit proves safe; otherwise exact live dependency recorded.
- JOB61R blocker and 2026 seal unchanged.
- Targeted rule audit, workspace hygiene, backup checks, and any required Temporary Sweep pass or exact blockers recorded.
- Terminal recommendation exactly one of: GOV_GOVERNANCE_DRIFT_YIELD_GUARDS_COMPLETE, GOV_GOVERNANCE_DRIFT_YIELD_GUARDS_BLOCKED.

outputs:
- RESULTS/GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_20260914.md
- Update canonical governance files/tooling only as required by the five deltas.
- Update CENTRAL/CURRENT_STATUS.md concisely while preserving JOB61R mainline truth.

completion: GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_COMPLETE | GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_BLOCKED | GOV63R_GOVERNANCE_DRIFT_YIELD_GUARDS_FAILED
