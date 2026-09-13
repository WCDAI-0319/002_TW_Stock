status: COMPLETE
task_id: JOB57R-G-EXISTING-FOUNDATION-VALIDATION-TUNING-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: d9ebcd968791ac80ff8304b908e6b6114416e8f2
dispatch_parent_commit: 0cbbe41c2201ed72082015cf6bc0209317e83ebe
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB57R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/CURRENT_STATUS.md
- RESULTS/JOB48_TWG_RED_LINE_RECOVERY_AND_RESUME_20260913.md and its official 2017-2025 TAIEX close/event-label artifacts
- RESULTS/JOB50_TWG_RED_PREPEAK_REEVALUATION_20260913.md
- RESULTS/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_20260913.md
- RESULTS/JOB52_STAGE0_G4_CONTRACT_20260913.json through RESULTS/JOB52_STAGE6_G4_TERMINAL_20260913.md
- CODE/tw_g/g4_research.py
- CODE/tw_g/g4_safety.py
- DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/
- TW-G3 canonical engine/state artifacts referenced by CURRENT_STATUS
- RESULTS/JOB56D_G5_CLOSURE_AND_FALLBACK_20260913.md; G5 data-foundation branch stays closed
- CENTRAL/WORKSPACE_POLICY.md

target:
Validate whether the existing G information foundation has useful future-downside safety signal and tune exactly one constrained continuous-Safety challenger against immutable TW-G3. This is an existing-foundation research/tuning task only. Do not reopen G5 source discovery or acquire new data.

delta:
- Preserve TW-G3 as the immutable benchmark and canonical baseline during this job. Do not alter its formulas, weights, thresholds, state behavior, source semantics, or engine.
- Reuse only the frozen 2017-2025 information/features, causal timing rules, labels, and research artifacts already available to JOB52/TW-G3 at dispatch start. No new source, candidate family, feature acquisition, or 2026 data is allowed.
- Keep the G5 closure intact: the 8-feature/4-family G5 foundation gate is not the gate for this task because this task does not claim a G5 clean rebuild. It asks only whether the existing admissible/research foundation can produce a better G signal than TW-G3.
- First reproduce/freeze the JOB52 benchmark results and exact feature/provenance boundary. Preserve source-integrity flags; do not silently upgrade PIT_AMBER inputs to certified status.
- Evaluate TW-G3 and the frozen JOB52 candidates on one common chronological framework before tuning. Report pre-peak warning, calm-period warning burden, DD20/DD60/DD120 downside association, recovery/re-entry lag, event/year concentration, and leave-one-event-out stability.
- Tune exactly ONE challenger, initialized from the strongest JOB52 warning candidate (B1 or the exact equivalent identified in JOB52 evidence). The architecture family must be frozen before new tuning outcomes are inspected.
- Allowed tuning dimensions are bounded to existing-model parameters only: regularization/feature shrinkage within the frozen feature set, horizon-loss weighting around the already approved 20D > 60D > 120D priority, bounded calibration, temporal smoothing/persistence/hysteresis, and warning thresholds derived from training folds. No feature search, no new transformations beyond JOB52-approved transforms, no architecture tournament, and no post-event hand tuning.
- Preserve the approved Safety interpretation: continuous 0-100, higher safer; 20D carries highest horizon weight, then 60D, then 120D; future max drawdown is primary and 10/15/20% tail discrimination is auxiliary. Misses and false alarms are treated symmetrically in the balanced evaluation.
- Use nested/expanding chronological OOS so tuning choices are made on training/validation history only. Historical OOS results must not be rewritten by final full-period calibration.
- Hard evaluation dimensions: (1) primary pre-peak warning coverage for major/severe episodes, (2) calm-period false-warning burden, (3) monotonic/rank association with future DD20/DD60/DD120, (4) recovery and meaningful re-entry lag, (5) cross-event/year stability, (6) LOEO robustness.
- Explicitly compare against the known JOB52 B1 weakness: warning coverage alone is insufficient if calm-warning burden remains high or future-downside association remains near zero.
- Do not use downstream PnL, allocation, sizing, NAV, Profit_Sum, or strategy returns to choose/tune G. Selection is G-signal-only.
- Produce exactly one tuned challenger artifact and one comparison table versus TW-G3 and frozen JOB52 baselines. No second challenger may be introduced after seeing results.
- Terminal recommendation is exactly one of:
  G_EXISTING_FOUNDATION_CHALLENGER_READY_FOR_ROBUSTNESS
  TWG3_REMAINS_BEST_AVAILABLE
- `G_EXISTING_FOUNDATION_CHALLENGER_READY_FOR_ROBUSTNESS` means research candidate only, not canonical promotion. If any winning result depends on PIT_AMBER or otherwise non-canonical source inputs, record that dependency explicitly and keep it research-only pending a later robustness/provenance decision.
- If the challenger does not show a balanced improvement across warning quality, downside association, recovery behavior, and robustness, return TWG3_REMAINS_BEST_AVAILABLE; do not lower floors post hoc.
- Do not execute the former G5 JOB57/JOB58 plan. JOB57R is a separate bounded existing-foundation study authorized by the user after JOB56D closure.
- Follow JOB53 Reuse-First policy. Use at most two independent analysis lanes plus one coordinator and avoid duplicate broad repo reads.
- Run focused tests/checks plus terminal rule audit, workspace hygiene, and Temporary Sweep. Verify CODE/tw_g/engine.py remains byte-identical to JOB57R start.

boundaries:
- 2026 remains completely sealed.
- No source search/acquisition, no application/manual-review routes, no paid data, no user-supplied new data.
- No new feature family or architecture tournament.
- No canonical G promotion in this job.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, release, portfolio optimization, or strategy-parameter tuning.
- Do not modify canonical TW-G3 formulas/weights/thresholds/state behavior or CODE/tw_g/engine.py.
- No unrelated cleanup or governance refactor.

acceptance:
- JOB52/TW-G3 baseline metrics are reproduced under a common chronological evaluation contract before challenger tuning conclusions.
- One and only one challenger architecture/family is frozen before tuning outcome inspection; tuning search is bounded and recorded.
- 2017-2025 only; no 2026 observation, label, or outcome is read.
- No new feature/source is introduced; feature provenance and PIT status remain explicit.
- Comparison includes pre-peak warnings, calm false-warning burden, DD20/DD60/DD120 association, recovery/re-entry lag, concentration, chronological OOS, and LOEO robustness.
- No downstream portfolio-performance metric participates in tuning or selection.
- Terminal recommendation is exactly G_EXISTING_FOUNDATION_CHALLENGER_READY_FOR_ROBUSTNESS or TWG3_REMAINS_BEST_AVAILABLE.
- If challenger wins, it is stored as a research candidate with complete parameter/config/hash/provenance evidence and is NOT promoted canonical in this job.
- If TW-G3 wins, no further automatic G tuning is authorized.
- CENTRAL/CURRENT_STATUS.md synchronizes to JOB57R terminal truth and first Next Gate before terminal ACK.
- Relevant tests/checks and terminal audits pass or exact blockers are recorded; engine remains byte-identical.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB57R_G_EXISTING_FOUNDATION_VALIDATION_TUNING_COMPLETE | JOB57R_G_EXISTING_FOUNDATION_VALIDATION_TUNING_BLOCKED | JOB57R_G_EXISTING_FOUNDATION_VALIDATION_TUNING_FAILED
