status: BLOCKED
task_id: JOB4_5-EXECUTION-SOURCE-UNBLOCK-REOPEN-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: d070872dc215d9e56613cbbd2de1d2e725dc09fe
dispatch_parent_commit: 4ebc0fb92d427fe23c62dbd6ab9d863183a8fa56
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB45SRC
ingress: DATA/Download/JOB4_5-EXECUTION-SOURCE-UNBLOCK-REOPEN-20260929.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/validation/SKILL.md

runtime_recommendation:
gpt_coordinator_model_class: GPT-5.6 Sol
gpt_reasoning_level: high
codex_execution_profile: Sol/high for source/PIT/execution semantics and cross-market reconciliation; Luna/medium allowed for deterministic hashes, coverage tables, downloads and replay bookkeeping
mechanical_downgrade_allowed: true

authority:
The user's 2026-09-29 explicit authorization resolves the terminal Job4.5 external execution-source/credential gate. This is a same-Job GOVERNANCE_REOPEN only. JOB4_RESEARCH_BASELINE_V4 remains fixed and 2026 remains sealed.

delta:
Resume Job4.5 from JOB4_5_EXECUTION_FEASIBILITY_SOURCE_BLOCKED. First rank and validate the minimum historical execution-time liquidity/cost source bundle needed for actual fixed-V4 trades. Check retained catalog/evidence first, then free official/reconcilable sources, then already-accessible credentialed official/vendor sources. New-source use and already-available required credentials are authorized. Paid purchases/subscriptions and new user-supplied credentials are NOT implicitly authorized.

Source acceptance must cover the fixed-V4 2017-2025 traded universe as actually needed across TWSE/TPEx, decision-time/open or intraday executable liquidity/price, corporate-action/unit reconciliation, historical fee/tax/slippage evidence or a bounded source-grounded cost model, provenance and PIT/availability semantics.

Official source families to verify before broader vendor search include TWSE Data E-Shop historical trading information (5-level order book, intraday data with order type/order-book log) and TPEx Trading Information Store transaction/order/disclosure history. Published product dates/prices are leads, not evidence until independently reconciled and recorded.

After a source passes, rerun only the fixed-V4 Job4.5 execution-feasibility and matched Track A/Track B cells necessary to close the blocker. Require simultaneous executable-liquidity feasibility, opening G/RED/no-leverage compliance, exact accounting, source/PIT fitness and lineage. Do not tune around a source failure.

boundaries:
No broad repo rescan. No reopen of closed Job3/Job4 alpha research. No V4/G/Select/I/M/major lifecycle redesign absent a proven implementation defect. No hard-G/RED rule change. No Freeze/production, Job5/6 or 2026. No paid transaction, subscription, account creation requiring user action, or irreversible cleanup. If payment or a new user-supplied credential is necessary, publish an exact BLOCKED/PENDING package with source, coverage, cost and why free/already-accessible alternatives fail. If sourced evidence proves liquidity and fixed G structurally incompatible, stop at a separate architecture/hard-guard user gate.

completion:
Continue autonomously through the existing Job4.5 Contract once the source prerequisite is lawfully closed. Produce source/provenance audit, deterministic guard matrix, matched replay evidence, independent semantic review and terminal Jev recheck when available. End only with a lawful Job4.5 Final Integrated Model/Pareto finalist ready for the reserved Freeze gate, or an evidence-backed terminal blocker/user gate.
