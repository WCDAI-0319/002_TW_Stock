status: COMPLETE
task_id: JOB4-V3-STRONG-MARKET-CAPTURE-2024-2025-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 88bcfc5ea740a47278e085af72e1b00a29ea1397
dispatch_parent_commit: 2f10b1b2a0b83c6ecc5c8d6d8f8d3408d63e159b
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4SMC2425
ingress: DATA/Download/JOB4_V3_STRONG_MARKET_CAPTURE_2024_2025_20260928.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: medium
codex_execution_profile: Sol/medium for exact V3 overlap semantics, bounded strong-state resolver/sizing design, matched replay interpretation, and active Jev ranking
mechanical_downgrade_allowed: Luna for deterministic tables/hash/audit only
rationale: user explicitly wants 2024/2025 solved first and confirms Sizing must be considered; 2019 is deferred

objective:
Keep JOB4_RESEARCH_BASELINE_V3 canonical while resolving the common 2024/2025 strong-market under-capture first. Reuse existing candidate evidence, prove component overlap, explicitly test lawful nonduplicative Sizing/CAP/concentration actions on V3, derive a year-agnostic strong-state resolver from observable PIT-safe fields, proactively call Jev before and after bounded matched replays, and retain 2019 only as a non-target holdout. Stop at the Job4 user gate.

diagnostic_focus:
target_years: 2024;2025
live_year_identity_allowed: false
2019_role: NON_TARGET_HOLDOUT
success_rule: both 2024 and 2025 improve vs V3; long-horizon geometric return not materially worse; no single-year dependence; no structural downside regime change

candidate_policy:
reuse_first: true
priority_existing_knobs: CAP0125;SIZING001_STRONG_STATE;COMPOSITE_SELECT_110;existing compatible lifecycle/concentration actions
sizing_first_class_hypothesis: true
global_sizing001_adoption_forbidden: true
already_in_v3_do_not_double_add: GREEN_RET20_TILT;MIDDLE130;YELLOW75
new_threshold_grid: false
new_sizing_grid: false
beta_sleeve_reopen: false

jev_active_invocation:
codex_must_initiate: true
may_load_gitignored_dotenv_for_typesafe_key: true
allowed_secret_names: TYPESAFE_API_KEY;JEV_API_KEY
secret_handling: process-memory only; never print/log/commit/serialize secret
required_calls: strong-market hypothesis ranking including POSITION_SIZING_TOO_CONSERVATIVE after overlap/state summary; lawful survivor ranking after exact replay
advisory_only: true

boundaries:
No broad repo rescan. No 2019-specific optimization. No year/date live rule. No unrestricted ML. No new threshold or sizing grid search. No Job4.5 execution. No Freeze/production. No 2026. Do not double-count V3 components or add incompatible historical gains.

completion:
Produce exact V3 component overlap map, bounded strong-state sizing/cap/concentration candidate replays, 2024/2025 resolution matrix, active Jev evidence, updated knowledge registry, exact lineage, exact-SHA CI and matching COMPLETE ACK; STOP without 2019 follow-on READY or Job4.5 READY.
