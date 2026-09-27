status: READY
task_id: JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 0ede9441e987addb12772b32cff188a01ba7f1b6
dispatch_parent_commit: 0adb8e1df322b8e786247b0d8c25bfdda64101d4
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
codex_execution_profile: GPT-6 Astra/high for exact interaction replay, long-horizon objective evaluation, active Jev calls, legacy-candidate salvage triage, bounded composite integration, research-baseline authority update, and semantic verification
mechanical_downgrade_allowed: Luna for deterministic table generation/hash/audit only
rationale: user prioritizes long-term geometric return maximization, accepts local trade-offs, selected Baseline V2, wants proactive Jev calls, and authorizes re-evaluation of previously rejected but still valid candidates under the corrected objective

objective:
Promote ROBUST_SELECT110_SEL070 to JOB4_RESEARCH_BASELINE_V2 (research-only, not Frozen), run the exact Current-vs-Yellow75 x FMB-vs-BaselineV2 2x2, evaluate it primarily by long-horizon geometric return, then perform a reuse-first Legacy Candidate Salvage Sweep. Reclassify prior rejections into INVALID vs LOCAL_TRADEOFF vs DOMINATED, project only compatible local-tradeoff survivors onto Baseline V2, run bounded non-double-counted composites, proactively call Jev to rank lawful survivors, update durable knowledge, and stop at the Job4 user gate.

investment_objective:
primary: MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN
local_tradeoffs_allowed: true
per_year_dominance_required: false
hard_guards: no cap/leverage violation; no RED bypass; no PIT/chronology leakage; no single-year dependence hidden by averages; no catastrophic downside-regime shift; no 2026 fitting

salvage_policy:
reuse_first: true
rejection_classes: REJECTED_INVALID;REJECTED_LOCAL_TRADEOFF;REJECTED_DOMINATED;ACTIVE_SALVAGE_CANDIDATE
may_reopen: REJECTED_LOCAL_TRADEOFF only, unless new evidence repairs an INVALID path
new_threshold_search: false
new_module_family_invention: false
required_outputs: legacy_candidate_salvage_registry.csv;salvage_candidate_long_horizon_comparison.csv;salvage_composite_ablation.csv;objective_function_reclassification_summary.json

jev_active_invocation:
codex_must_initiate: true
may_load_gitignored_dotenv_for_typesafe_key: true
allowed_secret_names: TYPESAFE_API_KEY;JEV_API_KEY
secret_handling: process-memory only; never print/log/commit/serialize secret
required_calls: final Current-vs-Yellow75 decision and salvage survivor ranking under long-horizon geometric-return objective
advisory_only: true

boundaries:
No new threshold search. No new module-family invention. No Job4.5 execution. No Freeze/production. No 2026. Do not relabel prior conclusions unknown. Do not resurrect REJECTED_INVALID without new evidence fixing the invalidity. Do not reject a candidate merely because one year/MDD cell worsens when long-horizon geometric return improves and structural risk guards remain intact. Do not add gains from incompatible historical engines as if additive.

completion:
Baseline V2 is canonical research baseline. Complete Yellow75 interaction, objective-function reclassification, reuse-first salvage projection, bounded composite ablation, and active Jev ranking; publish annual/interaction/geometric-return/salvage evidence, updated knowledge registry/decision authority, exact-SHA CI and matching COMPLETE ACK; STOP without Job4.5 READY.
