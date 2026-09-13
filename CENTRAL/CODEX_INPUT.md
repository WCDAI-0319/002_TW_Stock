status: COMPLETE
task_id: JOB59R-G-C1-C5-FUSION-VALIDATION-20260914
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 3146c583919e7206cf165e2bdcc886fda8f592a1
dispatch_parent_commit: 71d531320cc9f20175e4eddd210503300d56d488
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB59R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- RESULTS/JOB58R_G_CRASH_REGIME_TOURNAMENT_20260913.md and all companion contract/comparison/event/control/LOEO evidence
- RESULTS/JOB57R_G_EXISTING_FOUNDATION_VALIDATION_TUNING_20260913.md
- RESULTS/JOB52_STAGE0_G4_CONTRACT_20260913.json through RESULTS/JOB52_STAGE6_G4_TERMINAL_20260913.md
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/
- CODE/tw_g/g4_research.py
- CODE/tw_g/g4_safety.py
- TW-G3 canonical engine/state artifacts referenced by CURRENT_STATUS
- CENTRAL/WORKSPACE_POLICY.md

target:
Run a bounded C1 x C5 fusion validation on the exact existing 2017-2025 foundation and JOB58R event/control framework. Test whether C1's early crash defence can be combined with C5's lower calm-Red burden and faster recovery without degrading temporary-shock discrimination. This is a research-only fusion study; do not auto-promote any candidate.

frozen_roster:
Freeze exactly three fusion variants plus the three comparators C1_FAST_DAMAGE, C5_RECOVERY_AWARE, and immutable TW-G3 before any fusion outcome is inspected. No fourth fusion, hidden sub-candidate, post-result replacement, or open-ended search is allowed.
- F1_C1_ENTRY_C5_EXIT: use C1's causal YELLOW/ORANGE/RED escalation and RED-entry logic unchanged until first RED; after RED entry, use C5's recovery/de-escalation/RED-exit logic unchanged. This is the preferred interpretable fusion and should be treated as the primary fusion candidate, not given a scoring advantage.
- F2_C1_ENTRY_C5_EXIT_CONFIRM: same as F1, but add exactly one preregistered structural-confirmation gate immediately before RED entry. The gate must use only existing JOB58R causal structural inputs and fixed pre-scoring parameters. It may delay RED; it may not alter YELLOW/ORANGE logic or use ex-post event labels.
- F3_C1_FAST_WITH_C5_HYSTERESIS: retain C1's crash-entry escalation and thresholds; apply C5-style hysteresis/recovery behavior to de-escalation after risk begins improving, including RED exit and downstream normalization. Do not change C1 entry thresholds after seeing outcomes.

fusion_contract:
- Reuse the exact JOB58R causal input mapping, source/PIT flags, frozen crash-event registry, and frozen temporary-shock/pullback control registry. Do not create a new control set or redefine events.
- Event peak, trough, event identity, forward drawdown, and the descriptive -5%/-10% bands remain EX-POST EVALUATION ONLY and must never enter candidate computation.
- The -10% drawdown level remains a descriptive/ranking reference, not a hard pass/fail threshold.
- Pre-peak warning is a bonus, not a hard gate.
- Temporary shocks may appropriately reach Yellow/Orange; a fusion is penalized for unnecessary or prolonged Red on the frozen shock controls.
- No macro/fundamental field may be newly introduced. Existing causal fields may be used only exactly within the JOB58R/JOB57R input boundary; missing context is never interpreted as healthy.
- Freeze every fusion rule, threshold, confirmation window, persistence rule, and hysteresis rule before tournament scoring. Only tiny training-fold-only calibration already allowed by the inherited JOB58R contract may be reused; do not expand grids.

evaluation:
Compare TW-G3, C1, C5, F1, F2, F3 on the exact same 2017-2025 framework and report at minimum:
1. Primary major/severe crash RED hits and per-event first YELLOW/ORANGE/RED timing.
2. Sessions from event peak to RED and drawdown-at-first-RED, including pre-peak / 0..-5 / -5..-10 / below -10 descriptive bands.
3. Calm-period RED burden and total RED duration.
4. Frozen temporary-shock/pullback behavior: Y/O/R incidence, RED duration, and normalization time.
5. RED exit lag and recovery/re-entry timing.
6. DD20/DD60/DD120 ordinal association on the same state-severity framework.
7. State churn / one-day Red flicker / whipsaw.
8. Cross-event/year concentration and leave-one-event-out robustness.
- Do not collapse selection to one scalar. Produce a Pareto-style comparison and explicitly show whether any fusion weakly/strictly dominates C1 or C5.
- No downstream PnL, allocation, sizing, NAV, Profit_Sum, portfolio returns, or 2026 outcome may participate in tuning or ranking.

decision_contract:
- The desired improvement is to retain C1-like crash responsiveness while moving calm-Red burden and RED-exit/recovery behavior toward C5.
- A fusion is credible only if its apparent gain is not explained by one event, one year, or loss of shock discrimination.
- F1 is preferred for interpretability if performance is materially comparable, but it must not be declared superior solely for simplicity.
- Do not auto-promote canonical G in this job. Return evidence for user choice.
- Terminal recommendation is exactly one of:
  G_FUSION_READY_FOR_USER_SELECTION
  G_FUSION_NO_CREDIBLE_IMPROVEMENT
- `G_FUSION_READY_FOR_USER_SELECTION` means at least one F1/F2/F3 is a credible non-dominated alternative to C1/C5 under the frozen framework.
- `G_FUSION_NO_CREDIBLE_IMPROVEMENT` means none of the three fusions offers a credible trade-off improvement; preserve C1/C5/TW-G3 as the prior choice set.

boundaries:
- 2026 remains completely sealed.
- No new data/source/search/acquisition, no G5 reopening, no paid/application/user-supplied data.
- No new feature family, architecture family, or open-ended parameter search.
- No canonical G promotion or mutation in this job.
- Do not modify TW-G3 formulas/weights/thresholds/state behavior or CODE/tw_g/engine.py.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, release, portfolio optimization, or strategy tuning.
- No unrelated cleanup or governance refactor.

acceptance:
- Exact F1/F2/F3 contracts and all parameters are hash-frozen before scoring outcomes.
- JOB58R event registry and shock-control registry are reused byte-for-byte or their exact frozen hashes are referenced; no post-hoc control/event selection.
- All six rows TW-G3/C1/C5/F1/F2/F3 receive the same comparable state-level metrics where logically defined.
- Per-event outputs include timing and drawdown-at-first-RED bands.
- Temporary-shock controls explicitly confirm whether any fusion creates new false/prolonged RED behavior.
- Recovery comparison quantifies whether fusion materially improves C1's 12-day RED-exit lag toward C5's 4.3-day reference without sacrificing crash responsiveness.
- Calm-Red comparison quantifies whether fusion improves C1's 0.83% burden toward C5's 0.42% reference.
- LOEO/concentration checks are included before any credibility conclusion.
- No 2026 or portfolio-performance metric is used.
- Result contains Pareto/non-dominated evidence and explicit C1/C5/fusion trade-offs for user selection.
- Terminal recommendation is exactly G_FUSION_READY_FOR_USER_SELECTION or G_FUSION_NO_CREDIBLE_IMPROVEMENT.
- No fusion is promoted canonical automatically; CURRENT_STATUS first Next Gate is explicit user selection if READY, otherwise the prior Job1 mainline review gate.
- Relevant tests/checks, rule audit, workspace hygiene, and Temporary Sweep pass or exact blockers are recorded.
- CODE/tw_g/engine.py remains byte-identical to JOB59R start.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB59R_G_C1_C5_FUSION_VALIDATION_COMPLETE | JOB59R_G_C1_C5_FUSION_VALIDATION_BLOCKED | JOB59R_G_C1_C5_FUSION_VALIDATION_FAILED
