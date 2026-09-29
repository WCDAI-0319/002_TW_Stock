status: COMPLETE
task_id: JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 5cfd25031cdf7ada633c19a46c0944a806899af8
dispatch_parent_commit: 941df107f3c1465c95be1808252eaaabf7bd5abf
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB45A10
ingress: DATA/Download/JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: high
codex_execution_profile: GPT-5.6 Sol/high for interaction design, residual closed-research reconciliation, capital-routing/early-exit integration and terminal selection; Sol/medium or Luna/medium for deterministic replay, hashes and tables
mechanical_downgrade_allowed: true

authority:
The user's 2026-09-29 explicit Go authorizes this same-Job4.5 GOVERNANCE_REOPEN. It corrects the prior Pareto terminal: long-horizon compound return is the sole ranking objective, and maximum routine actions per trading day <=10 is a hard operational constraint. No holdings-count cap exists.

delta:
Supersede the prior multi-objective Pareto decision logic for Job4.5 selection while preserving its measured evidence. Do not Freeze any prior Pareto finalist.

Research and integrate four interacting mechanisms on the fixed V4 carrier: upstream Pool/Entry compression, same-day capital routing, residual bad-stock early exit, and replacement/no-trade suppression. Reuse RESEARCH_KNOWLEDGE_REGISTRY and retained FRONT/BACK/Select/lifecycle/conviction/deterioration evidence first; closed generic research must not be rerun unless an allowed reopen condition is proven.

2024/2025 are primary failure-diagnostic cohorts for weak-name dilution, funding/routing and bad-stock persistence, with 2019 as a non-target diagnostic. No calendar-year live rule or year-specific tuning.

Routine action budget semantics:
- <=10 is a HARD PER-TRADING-DAY MAXIMUM, not an average.
- Routine includes entry, discretionary exit/replacement, rebalance, Add/Reduce and profit-taking.
- Mandatory inherited risk-reduction/exit actions may exceed 10 only when independently labeled and justified; report them separately and never use the exception for routine actions.
- Do not impose a <=10 simultaneous-holdings constraint.

Ranking semantics:
- sole ranking KPI = full 2017-2025 compounded terminal wealth, equivalently geometric annual return from the same annual-return chain;
- use the existing central research cost convention consistently for primary ranking and state it explicitly;
- MDD, turnover, action burden below the hard max, tracking error, idle cash, yearly returns, 0050 and 5/10/25-bps cost family are diagnostics/guards, not weighted objectives and not a Pareto utility.

For serious survivors report routine daily-action max/p95/mean/days>10, mandatory-risk-exit exceptions, full compound result, and 2024/2025 causal attribution: weak admissions avoided, earlier exits, capital released, where released capital was routed, and return effect.

Do not solve Action10 only by truncating the existing high-churn output. Test upstream compression and the allocation/exit/replacement interaction so the <=10/day model remains economically coherent.

boundaries:
Preserve JOB4_RESEARCH_BASELINE_V4 signal/alpha architecture absent proven implementation defect. Preserve G/RED/no-leverage, shared cash and continuous fractional-equivalent research accounting. Exact same-day market capacity/fill remains external execution uncertainty, not a hard research gate. No paid execution data, Freeze/production, Job5/6 or 2026. No broad repo rescan. No hidden weighted score or user-preference Pareto ranking.

completion:
Continue autonomously through the full same-Job Job4.5 envelope. Terminal success requires one lawful research finalist: the highest 2017-2025 compounded-return candidate among those with max routine actions <=10/day and all deterministic/governance guards passing. Multiple finalists are allowed only for deterministic numerical ties, not tradeoff preferences. If Action10 is infeasible without strategy collapse, return an evidence-backed blocker/nearest lawful frontier and root cause rather than relaxing the limit. Run interaction analysis, independent semantic review, terminal Jev ranking after deterministic filtering when available, exact-SHA CI and terminal sync. Stop at the separate user Freeze gate.
