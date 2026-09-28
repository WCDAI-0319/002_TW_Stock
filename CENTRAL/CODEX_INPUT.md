status: COMPLETE
task_id: JOB4-BASELINE-V3-STATE-BETA-RESOLVER-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: a6c7147c5b3c7edc28ee197a05c25fe6c120b558
dispatch_parent_commit: 4e0e59916165da4194e331472a6d9713e6ed8100
mainline_job: JOB4
reopen_job: JOB4
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB4BSL3
ingress: DATA/Download/JOB4_BASELINE_V3_STATE_BETA_RESOLVER_20260928.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: medium
codex_execution_profile: Sol/medium for state-signature semantics, alpha/beta architecture, exact replay interpretation, and active Jev reasoning; Luna may be used for bounded deterministic transforms/hash/audit
rationale: user prefers long-horizon return maximization and has authorized Baseline V3; remaining problem is semantic state resolution rather than broad model search

objective:
Promote SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G to JOB4_RESEARCH_BASELINE_V3, preserve prior knowledge, then test whether an observable year-agnostic state resolver and bounded residual 0050 beta sleeve can reduce 2019/2024/2025 under-capture while improving long-horizon geometric return. Proactively call Jev for state-hypothesis ranking and final resolver ranking. Stop at the Job4 user gate.

investment_objective:
primary: MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN
local_tradeoffs_allowed: true
per_year_dominance_required: false
hard_guards: no leverage/cap breach; RED remains zero; no PIT/chronology leakage; no year identity; no future benchmark return; no 2026 fitting

state_resolver:
year_identity_forbidden: true
candidate_policies: V3 concentrated alpha; V2 Current-G; V2 Yellow75; residual 0050 beta sleeve
beta_sleeve_scopes: GREEN;GREEN_YELLOW;NON_RED
alpha_priority: true
total_exposure_never_above_g_cap: true

jev_active_invocation:
codex_must_initiate: true
may_load_gitignored_dotenv_for_typesafe_key: true
allowed_secret_names: TYPESAFE_API_KEY;JEV_API_KEY
secret_handling: process-memory only; never print/log/commit/serialize secret
required_calls: state-hypothesis ranking before bounded resolver replay; resolver/beta-sleeve ranking after exact results
advisory_only: true

boundaries:
No broad repo rescan. No repeat of 2019/2024/2025 root-cause discovery. No unrestricted ML/grid search. No Job4.5 execution. No Freeze/production. No 2026. Do not use benchmark future returns or calendar year in live logic. If executable 0050 accounting is unavailable, retain beta sleeve as diagnostic only rather than fail-open.

completion:
Baseline V3 becomes canonical Job4 research baseline. Complete bounded state-resolver/beta-sleeve study, weak-year resolution matrix, active Jev ranking, knowledge-registry update, exact lineage, exact-SHA CI and matching COMPLETE ACK; STOP without Job4.5 READY.
