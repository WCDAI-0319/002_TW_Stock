status: COMPLETE
task_id: JOB4-PREFLIGHT-G-SEMANTIC-INTEGRATED-ROADMAP-JOB-20260927
task_class: large_feature
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 00d9b6c0e5a7f06f4948cfcfcc6877fe01808507
dispatch_parent_commit: 5e4247b798678ac67a1ecf3f34b089fafb876d30
mainline_job: JOB4
transition_from_job: JOB3
transition_to_job: JOB4
authority_mode: GOVERNANCE_TRANSITION
bootstrap_preflight_transition_required: true
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4PGS
ingress: DATA/Download/JOB4_PREFLIGHT_G_SEMANTIC_INTEGRATED_ROADMAP_JOB_20260927.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: high
codex_execution_profile: GPT-6 Astra/high for transition/preflight semantics, G architecture/source governance, cross-module causal integration and terminal Job4 review
mechanical_downgrade_allowed: Luna only for bounded scans, hashes, fixtures, repetitive deterministic transforms
agent_plan: coordinator plus at most two read-only workers when supported; source/PIT rescue and independent interaction review; coordinator owns all canonical mutation
jev_checkpoints: TASK_START_CONTEXT, MULTI_PATH_NEXT_ACTION, BLOCKED_PRECHECK, MODEL_READINESS, DATA_READINESS, INTERACTION_REVIEW, TERMINAL_UNRESOLVED_RISK, NEXT_RUNTIME_RECOMMENDATION
escalation_condition: authority conflict, bootstrap lifecycle ambiguity, source/PIT ambiguity affecting live G semantics, cross-module causal ambiguity, unexpected regression failure, destructive/high-risk disposition
rationale: this is a one-outer-lock cross-Job transition combining permanent workflow repair, G source/semantic governance, causal attribution, and Job4 pre-execution integration

objective:
Execute the entire user-authorized combined outer transaction defined by the ingress: permanently repair post-terminal preflight transition semantics, cross JOB3FBM into Job4, perform G semantic completeness and free/public source rescue, diagnose residual benchmark capture, test G and cross-module interactions, integrate supported components, and complete Job4 at the pre-execution finalist user gate.

bootstrap:
The current canonical preflight predates GOVERNANCE_TRANSITION and may fail before RUNNING. Follow Block 0 of the ingress exactly: one-time scoped bootstrap repair, exact-SHA CI, rebind this SAME READY pair to the repaired exact main SHA without changing task semantics, then immediately rerun normal preflight and acquire one ROADMAP_JOB RUNNING lock. Do not create a second task or ask for an intermediate user command.

authority:
This user message explicitly authorizes the JOB3 -> JOB4 transition and the preflight/G governance changes in the ingress. FRONT_MIDDLE_BACK is the mandatory incumbent/champion but not Frozen. Job4.5, Freeze, Job5, Job6 and 2026 outcomes remain outside this envelope.

boundaries:
No Job4.5 execution. No Freeze or production promotion. No 2026 strategy outcomes. No year/date identity as a live rule. No future return/MFE/MAE/perfect-exit/post-exit leakage. No silent G sensor substitution or duplicate weighting. No deletion/move of quarantine/archive evidence without separate authority.

completion:
Do not stop after preflight repair, source rescue, one G candidate, or one interaction. Continue through all lawful Job4 blocks. End only with Job4 terminal evidence, exact lineage/readiness, exact pushed-SHA governance CI success, matching COMPLETE ACK, and STOP at JOB4_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5.
