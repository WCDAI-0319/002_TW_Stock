status: READY
task_id: JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 0ede9441e987addb12772b32cff188a01ba7f1b6
dispatch_parent_commit: e90b30581088689a22ce036a487d1028ee159249
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: TASK
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4BSL2
ingress: DATA/Download/JOB4_BASELINE_V2_YELLOW75_INTERACTION_20260928.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: high
codex_execution_profile: GPT-6 Astra/high for exact interaction replay, research-baseline authority update, and semantic verification
mechanical_downgrade_allowed: Luna for deterministic table generation/hash/audit only
jev_status: capability blocked unless credential lawfully appears
rationale: user has explicitly selected the improved strategy as the new research baseline and accepted the observed Yellow75 risk tradeoff; one exact 2x2 is required before combining them

objective:
Promote ROBUST_SELECT110_SEL070 to JOB4_RESEARCH_BASELINE_V2 (research-only, not Frozen), preserve FMB as prior incumbent evidence, reclassify FALSE_BRAKE_YELLOW75 as a user-accepted G tradeoff, run only the exact Current-vs-Yellow75 x FMB-vs-BaselineV2 2x2 interaction, update durable knowledge, and stop at the Job4 user gate.

boundaries:
No new threshold search. No additional module-family research. No Job4.5 execution. No Freeze/production. No 2026. Do not relabel prior conclusions unknown. Do not automatically combine Yellow75 with Baseline V2 without the matched interaction evidence.

completion:
Baseline V2 is canonical research baseline regardless of the D-cell result. Record whether Yellow75 remains additive on top of it; publish exact annual/interaction evidence, updated knowledge registry/decision authority, exact-SHA CI and matching COMPLETE ACK; STOP without Job4.5 READY.
