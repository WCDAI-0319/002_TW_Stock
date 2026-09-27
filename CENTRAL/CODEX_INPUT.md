status: READY
task_id: JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 0ede9441e987addb12772b32cff188a01ba7f1b6
dispatch_parent_commit: 3bae5aff6382bfdb7fe315b6520171916bc43796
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
codex_execution_profile: GPT-6 Astra/high for exact interaction replay, long-horizon objective evaluation, active Jev calls, research-baseline authority update, and semantic verification
mechanical_downgrade_allowed: Luna for deterministic table generation/hash/audit only
rationale: user explicitly prioritizes long-term geometric return maximization, accepts local trade-offs, has selected Baseline V2, and wants Codex to proactively call Jev rather than wait for passive intervention

objective:
Promote ROBUST_SELECT110_SEL070 to JOB4_RESEARCH_BASELINE_V2 (research-only, not Frozen), preserve FMB as prior incumbent evidence, reclassify FALSE_BRAKE_YELLOW75 as a user-accepted G tradeoff, run only the exact Current-vs-Yellow75 x FMB-vs-BaselineV2 2x2 interaction, evaluate it primarily by long-horizon geometric return with local trade-offs allowed, proactively call Jev on the final trade-off using compact deterministic state, update durable knowledge, and stop at the Job4 user gate.

investment_objective:
primary: MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN
local_tradeoffs_allowed: true
per_year_dominance_required: false
hard_guards: no cap/leverage violation; no RED bypass; no PIT/chronology leakage; no single-year dependence hidden by averages; no catastrophic downside-regime shift; no 2026 fitting

jev_active_invocation:
codex_must_initiate: true
may_load_gitignored_dotenv_for_typesafe_key: true
allowed_secret_names: TYPESAFE_API_KEY;JEV_API_KEY
secret_handling: process-memory only; never print/log/commit/serialize secret
required_decision_call: compare BASELINE_V2_CURRENT_G vs BASELINE_V2_YELLOW75 after exact 2x2 metrics using geometric return, mean return, downside, utilization, turnover, strongest-year exclusion and interaction evidence
advisory_only: true

boundaries:
No new threshold search. No additional module-family research. No Job4.5 execution. No Freeze/production. No 2026. Do not relabel prior conclusions unknown. Do not reject a candidate merely because one year/MDD cell worsens when long-horizon geometric return improves and structural risk guards remain intact. Do not automatically combine Yellow75 with Baseline V2 without matched interaction evidence.

completion:
Baseline V2 is canonical research baseline regardless of D-cell result. Record whether Yellow75 remains additive on top of it under the long-horizon objective; preserve active Jev output if service authentication succeeds or exact non-secret blocker if it does not; publish annual/interaction/geometric-return evidence, updated knowledge registry/decision authority, exact-SHA CI and matching COMPLETE ACK; STOP without Job4.5 READY.
