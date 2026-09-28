status: COMPLETE
task_id: JOB4-V3-CAPITAL-PRIORITY-COVERAGE-CLOSURE-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 9c56ab037d95765d99897c74b69ef6f5d0f99555
dispatch_parent_commit: 00073ddcf6bdce367eb9db509e6f16f528318f1f
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4CAPPRI
ingress: DATA/Download/JOB4_V3_CAPITAL_PRIORITY_COVERAGE_CLOSURE_20260928.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: medium
codex_execution_profile: Sol/medium for exact mechanism-coverage semantics, bounded current-carrier NAV closure, and active Jev ranking
mechanical_downgrade_allowed: Luna for deterministic coverage tables/hash/audit only
rationale: user correctly identified that FRONT/MIDDLE/BACK and generic dilution controls are already researched; this task must identify and run only a genuinely missing capital-priority mechanism

objective:
Do not repeat FRONT/MIDDLE/BACK, generic Add/Reduce, Select, Allocation, Sizing/CAP, Lifecycle or G-conditioning research. First build an exact mechanism-coverage matrix from retained artifacts. Then run only genuinely missing current-carrier full-NAV capital-priority mechanisms, limited to strong/weak tier priority and I-confirmed repeat-confirmation promotion. Use V3 and the provisional V3_SELECT075 variant as references, proactively call Jev after deterministic coverage, and close any mechanism already tested or redundant.

durable_closed_paths:
FRONT:true
MIDDLE:true
BACK:true
FRONT_MIDDLE_BACK:true
generic_add_reduce:true
generic_sizing_cap:true
allocation034:true
dynamic_lifecycle:true
generic_select_concentration:true
g_conditioning:true
root_cause_leader_absence:false_and_rejected:true

candidate_gaps:
strong_weak_tier_priority: verify current-carrier full-NAV status
repeat_confirmation_capital_promotion: verify current-carrier full-NAV status
no_third_mechanism: true

references:
canonical: JOB4_RESEARCH_BASELINE_V3
provisional: V3_SELECT075_REPLACEMENT
diagnostic_target_years: 2024;2025
2019_role: NON_TARGET_HOLDOUT
user_single_stock_1pct_rule: false

jev_active_invocation:
codex_must_initiate: true
may_load_gitignored_dotenv_for_typesafe_key: true
allowed_secret_names: TYPESAFE_API_KEY;JEV_API_KEY
secret_handling: process-memory only; never print/log/commit/serialize secret
required_call: rank only genuinely missing mechanisms after deterministic coverage matrix
advisory_only: true

boundaries:
No broad repo rescan. No repeat of known root-cause analysis. No new multipliers, add fractions, thresholds or mechanism families. No year/date live rule. No future outcome labels. No Job4.5 execution. No Freeze/production. No 2026. If all relevant mechanisms are already closed, STOP with ALL_RELEVANT_MECHANISMS_ALREADY_CLOSED rather than inventing work.

completion:
Produce mechanism coverage matrix, run only the genuine missing current-carrier NAV closure if any, update knowledge registry, publish exact evidence/CI/ACK, and STOP at the Job4 user gate without 2019 follow-on READY or Job4.5 READY.
