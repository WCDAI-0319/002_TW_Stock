status: COMPLETE
task_id: JOB52-G4-CONTINUOUS-SAFETY-RESEARCH-20260913
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 8dc8f70614b3da0f50ca674f6556cd1349cd91c7
dispatch_parent_commit: 58b8923fbc83a69919758c7e64a15fd519b11a01
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB52

use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/data/SKILL.md, SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- DATA/Download/JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_DESIGN_20260913.md on gpt-dispatch
- DATA/Download/JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_PLAN_20260913.md on gpt-dispatch
- RESULTS/JOB51_GOV_EXECUTOR_PREPEAK_RESEARCH_20260913.md
- RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json
- RESULTS/JOB50_TWG_RED_PREPEAK_EVENT_MATRIX_20260913.csv
- RESULTS/JOB48_TWG_RED_TIMING_20260913.csv
- DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md

target:
Research G4 as a continuous 0-100 market-safety / crash-risk engine. Preserve the G mission but allow parameters, formulas, variables, pool structure, transforms, lookbacks, weights, interactions, architecture and decision thresholds to change. G4 must estimate macro/market safety from PIT information, warn before major drawdowns, and produce an upstream safety signal suitable for later pool-cap and strategy-aggressiveness control. This job researches and validates candidates only; it does not canonically promote G4 or enter Job2.

delta:
- Execute the approved JOB52 design and staged implementation plan exactly.
- The central primitive is a continuous Safety Score 0-100, higher = safer. Green/Yellow/Orange/Red become a downstream decision-mapping layer rather than the primitive model target.
- Research three linked targets: safety/downside level, pre-peak crash hazard, and deterioration dynamics (velocity/acceleration/persistence/regime transition).
- Ex-post peaks/troughs are evaluation anchors only and must never enter decision-time features or fitting transforms.
- Research freedom includes adding/dropping/recombining variables and economic pools, changing formulas, lookbacks, transforms, weights, nonlinearities, interactions and model family. Preserve interpretability/provenance at the economic-family level.
- New variables may be acquired only from free/public auditable sources under OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK. No purchase, anti-bot bypass, or unverifiable narrative label is authorized. Source/PIT gaps fail closed.
- At minimum compare: (A) interpretable additive/monotone safety model, (B) multi-task hazard/downside model, and (C) dynamic latent-state model with temporal and cross-family synchronization. A fourth structurally distinct family is allowed only if frozen before primary OOS scoring.
- Use expanding chronological folds; all feature selection, transforms and calibration are fit inside each training window. 2018 is development/warm-up evidence; 2021 correction is a negative/control challenge; 2020/2022/2024 are primary major/severe crash challenges.
- Freeze eligible feature universe and candidate search budget before primary OOS scoring. Post-freeze budget is <=12 materially distinct candidate specifications total.
- Primary evaluation: 1-20 trading-session pre-peak event recall, first/closest lead, calm false-warning episodes/days, and remaining peak-to-trough downside after warning. Secondary: 21-40 extended warning, 20/60/120-session downside calibration/ranking, score monotonicity, persistence/whipsaw, correction discrimination, fold stability, leave-one-event sensitivity and economic-family ablation.
- Only after a continuous score survivor is frozen may Stage 5 study monotone Green/Yellow/Orange/Red thresholds and abstract pool-cap multipliers / strategy-mode labels. Do not use portfolio outcomes to choose them.
- Stage artifacts are mandatory and durable, but they are NOT approval gates. Produce Stage 0 through Stage 5 artifacts, then continue automatically to Stage 6 terminal synthesis without waiting for user input unless a genuine blocker exists.
- Stages: 0 contract freeze; 1 feature/source + architecture freeze; 2 development screening; 3 chronological OOS tournament; 4 robustness/ablation/stability; 5 operational mapping study; 6 terminal synthesis.
- Use independent lanes/agents where supported: feature/source eligibility; architecture/modeling; robustness/mapping; coordinator owns PIT/leakage contract, stage integration, candidate budget and terminal recommendation.
- Do not stop on a progress-only response after any stage. Write the stage artifact and continue under the same RUNNING lock. If runtime interruption forces a nonterminal turn end, publish executor_status INTERRUPTED so Continue resumes the same JOB52 without new preflight.
- Terminal recommendation must be exactly one: G4_RESEARCH_CANDIDATE_READY_FOR_USER_REVIEW, G4_RESEARCH_NEEDS_MORE_INFORMATION, or G4_RESEARCH_NO_ROBUST_IMPROVEMENT.

boundaries:
- 2026 remains completely sealed; reject any row dated 2026-01-01 or later.
- No canonical G/RED promotion and no change to current production TW-G3 engine behavior.
- No Job2, allocation, sizing, NAV, PnL, Profit_Sum, release, or downstream portfolio optimization.
- Do not use Monster50/Rapid20 outcomes or downstream strategy performance to select G4.
- Do not mutate unrelated model research or perform unrelated cleanup.
- Any pool-cap or strategy-mode mapping is research-only and explicitly requires later Job2 validation.

acceptance:
- Stage 0 through Stage 5 artifacts exist and each records deterministic inputs/config/hash sufficient to resume/review the stage.
- Stage 1 provides an explicit RETAIN/ADD/DROP/RESEARCH_ONLY PIT/source matrix and freezes <=12 post-screen candidate specifications before primary OOS scoring.
- Research code has focused tests for PIT availability, release lags, no peak/trough leakage, fold isolation, event scoring and false-warning accounting.
- Stage 3 publishes comparable Champion/G4 event and fold matrices for the primary challenge sequence.
- Stage 4 publishes leave-one-event sensitivity, family ablation, calibration/score stability and feature/parameter stability.
- Stage 5 maps only a frozen score candidate to monotone states/cap/mode research controls and contains no portfolio optimization.
- No artifact contains 2026 outcomes; current canonical `CODE/tw_g/engine.py` behavior/hash is unchanged.
- Terminal result links all stage artifacts and emits exactly one allowed recommendation without promoting a model.
- Relevant tests, rule audit, workspace hygiene and required Temporary Sweep pass or precise blockers are reported.
- `CENTRAL/CURRENT_STATUS.md` and Next Gate synchronize to JOB52 before terminal ACK.
- Push only the terminal main checkpoint, then publish matching gpt-dispatch terminal ACK.

completion: JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_COMPLETE | JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_BLOCKED | JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_FAILED
