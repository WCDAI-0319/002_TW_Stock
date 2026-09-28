status: READY
task_id: JOB4-V3-DILUTION-COMPRESSION-2024-2025-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 9c56ab037d95765d99897c74b69ef6f5d0f99555
dispatch_parent_commit: 431d5ce35efb059ea2b78d6ced9f7a01b55b6788
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4DIL2425
ingress: DATA/Download/JOB4_V3_DILUTION_COMPRESSION_2024_2025_20260928.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: medium
codex_execution_profile: Sol/medium for exact dilution/weight semantics, bounded selector x cap factorial, matched replay interpretation and active Jev ranking
mechanical_downgrade_allowed: Luna for deterministic tables/hash/audit only
rationale: established evidence already shows leaders are captured and weak-name dilution is the main mechanism; this task directly compresses the weak tail instead of repeating root-cause analysis

objective:
Keep JOB4_RESEARCH_BASELINE_V3 canonical while directly testing weak-name dilution compression for 2024/2025. Reuse existing S070/S075/S080 selector definitions and current/1.25/no-arbitrary-per-code-ceiling semantics in a bounded exact factorial, renormalize freed capital toward stronger retained names under the total G cap, quantify weak-tail capital transfer, proactively call Jev after exact metrics, and retain 2019 only as a non-target holdout.

durable_baton:
leaders_already_captured: true
leader_coverage_2019_2024_2025: 532/532;486/486;430/430
primary_mechanism: weak-name dilution and capital routing/concentration
user_single_stock_1pct_rule: false
incumbent_1pct_yo_ceiling_is_candidate_semantics_only: true
root_cause_rediscovery_forbidden: true

candidate_policy:
selector_axis: S070;S075;S080
per_code_ceiling_axis: CURRENT_YO_1PCT;EXISTING_1P25;NO_ARBITRARY_PER_CODE_CEILING
new_cap_grid: false
new_selector_grid: false
renormalize_survivors: true
total_g_cap_preserved: true
no_leverage: true

diagnostic_focus:
target_years: 2024;2025
2019_role: NON_TARGET_HOLDOUT
live_year_identity_allowed: false
success_rule: both 2024 and 2025 improve vs V3; geometric return improve/approximately preserve; dilution metrics move coherently; no single-year dependence or structural downside regime change

jev_active_invocation:
codex_must_initiate: true
may_load_gitignored_dotenv_for_typesafe_key: true
allowed_secret_names: TYPESAFE_API_KEY;JEV_API_KEY
secret_handling: process-memory only; never print/log/commit/serialize secret
required_call: lawful dilution-compression survivor ranking after exact factorial
advisory_only: true

boundaries:
No broad repo rescan. No leader-capture or benchmark-contribution rediscovery. No 2019-specific optimization. No year/date live rule. No unrestricted ML. No new selector/cap grid. No arbitrary rejection for a code exceeding 1% weight. No Job4.5 execution. No Freeze/production. No 2026.

completion:
Produce exact cap-binding attribution, bounded dilution-compression factorial, annual and weak-tail capital-transfer evidence, active Jev ranking, updated knowledge registry, exact lineage, exact-SHA CI and matching COMPLETE ACK; STOP without 2019 follow-on READY or Job4.5 READY.
