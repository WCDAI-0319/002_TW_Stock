status: BLOCKED
task_id: JOB47-TWG-RED-LINE-PREDICTIVE-TUNING-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 4cd3ed7c13b9c59fb507c2141dba35b45ab25186
dispatch_parent_commit: e3664a651f71f00157a21cb7e11860df9bb903a5
mainline_job: JOB1
uses_2026_outcomes: false

use_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/JOB47_TWG_PREDICTIVE_EARLY_RISK_DESIGN_20260913.md on gpt-dispatch (user-approved design)
- DATA/Download/JOB47_TWG_RED_LINE_IMPLEMENTATION_PLAN_20260913.md on gpt-dispatch (implementation plan)
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- RESULTS/JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_RECOVERY_20260913.md
- RESULTS/JOB45_TWG3_69_SLOT_INTERVAL_MATRIX_20260913.json
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md

target:
Execute the approved JOB47 RED-first predictive tuning study. Preserve the original four-state semantics and TW-G3 as immutable champion; tune and validate only the RED boundary as a severe/systemic full-exit line using PIT-safe 2017-2025 Taiwan-market future outcomes as supervised labels. Complete the objective event registry, chronological walk-forward validation, champion evaluation, Challenger A/B/C, ablation/event-exclusion robustness, and final champion-vs-challenger recommendation in this single job.

delta:
- Ingest the approved JOB47 design and implementation plan exactly; do not reopen design choices unless execution exposes a genuine contradiction/blocker.
- Freeze an objective non-overlapping 2017-2025 Taiwan broad-market drawdown registry before tuning. Severity bands: 10-15% correction diagnostic, 15-20% major drawdown, >=20% severe crash. These are outcome labels, not RED trigger definitions.
- Keep `CODE/tw_g/engine.py` behavior immutable as the TW-G3 champion. Candidate logic must live in isolated JOB47 research modules/configs until a later user-approved promotion.
- Build 5/20/60-trading-day future-risk labels; primary supervised target is imminent 15%+ major drawdown risk at the 20-day horizon. 20%+ severe crash is a required separate challenge metric.
- Primary model selection must be chronological expanding walk-forward with test years 2020-2025 and train dates strictly earlier than each test year. 2017-2019 are descriptive/warm-up history. Event-exclusion checks are secondary robustness and must be labeled non-chronological when they use later history.
- Challenger A: bounded coordinate/block tuning of existing RED-route thresholds/persistence under the frozen search space in the implementation plan. Preserve Green/Yellow/Orange semantics except reading incumbent Orange as Pressure-RED prerequisite.
- Challenger B: deterministic L2-regularized pool-level supervised RED risk model using only PIT-safe pool/state/coverage/Pressure/velocity/acceleration/route/missingness features.
- Challenger C: deterministic L2-regularized sensor-level supervised RED risk model using only currently PIT-certified/materialized sensor values and explicit missingness/availability indicators.
- Standardization, imputation and threshold selection are fit on training folds only. Missing numeric values may become zero only after train-only standardization and paired missingness indicators; no future-derived fill.
- Evaluate every candidate on RED timing/protection, 15%+/20%+ recall, misses, false RED count/days, 10-15% corrections escalated to RED, false-RED missed upside, persistence/whipsaw, 5/20/60-day RED-vs-non-RED separation, calibration/discrimination where applicable.
- Run route/pool/sensor-family ablation and event-exclusion robustness. Identify dependence on one fragile source family or one historical event.
- Apply the plan's explicit `CLEAR_ROBUST_WIN` gate. If mixed, return `TRADEOFF_NOT_CLEAR_WINNER`; if no material improvement, return `NO_CLEAR_WINNER`.
- Use three independent domains plus coordinator where supported: A event/labels/splits/leakage; B Challenger A+B; C Challenger C/ablation/false-RED; coordinator owns definitions, anti-leakage, frozen finalists and terminal recommendation.
- Continue through all currently executable JOB47 work; do not stop after event-registry creation, one challenger, or a provisional intermediate result.
- Produce one concise primary human result plus compact machine-readable comparison/timing/ablation artifacts and deterministic replay hashes.
- Update `CENTRAL/CURRENT_STATUS.md` only at terminal to record the JOB47 recommendation and next user gate; do not canonically replace RED.

boundaries:
- Total spend NT$0. No purchase, subscription, paid trial, checkout, or paid-only data.
- Public/authorized access only; no anti-bot/anti-DDoS bypass or unauthorized credentials.
- 2026 remains completely sealed. Reject any input row dated 2026-01-01 or later.
- No Monster50/Rapid20 trade outcomes, PnL, hit rate, MFE/MAE, allocation, sizing, NAV, compounding, or Job2 results as G features or labels.
- No canonical MODEL/G promotion, release, or replacement in JOB47 even if a challenger wins. A winner is recommendation-only pending explicit user approval.
- Do not separately tune Yellow, Orange, Recovery, allocation, sizing, Crash Permission, or portfolio behavior.
- Do not fabricate the 35 unavailable/fail-closed slots or use near proxies to improve predictive fit.
- New source recovery is incidental only and must pass existing semantic/source/PIT certification before use; do not turn JOB47 back into a broad source-search job.
- Ordinary research/CODE/DATA changes do not trigger governance backup. If governance/authority structure is changed, follow Backup Skill before mutation.
- Temporary Sweep before terminal checkpoint; do not delete/move research evidence without separate cleanup approval.

acceptance:
- Objective event registry is frozen before tuning and contains every mechanically detected 10%+ episode with 15%+/20%+ severity labels.
- Walk-forward splits are reproducible, chronological, and prove 2026 exclusion.
- TW-G3 champion RED performance is evaluated without intentional `CODE/tw_g/engine.py` drift.
- Challenger A, B and C all reach frozen finalist or evidence-backed BLOCKED state; no candidate is silently skipped.
- Every finalist has untouched chronological test-year results plus full-period diagnostic replay and deterministic hashes.
- Per-event table reports peak-to-RED trading days, drawdown at first RED, drawdown already suffered, remaining drawdown, persistence and misses.
- False-RED/opportunity-cost, 10-15% correction discrimination, 15%+/20%+ recall, 5/20/60-day separation, ablation and event-exclusion evidence are published.
- Final result is exactly one of CLEAR_ROBUST_WIN, TRADEOFF_NOT_CLEAR_WINNER, or NO_CLEAR_WINNER with champion-vs-challenger evidence.
- No 2026 outcome is accessed; no alpha/PnL leakage; no canonical RED promotion; no Job2 work.
- Focused tests and full relevant TW-G tests pass, workspace hygiene is reported, and terminal checkpoint is pushed to main with matching dispatch ACK.

completion: JOB47_TWG_RED_LINE_PREDICTIVE_TUNING_COMPLETE | JOB47_TWG_RED_LINE_PREDICTIVE_TUNING_BLOCKED | JOB47_TWG_RED_LINE_PREDICTIVE_TUNING_FAILED
