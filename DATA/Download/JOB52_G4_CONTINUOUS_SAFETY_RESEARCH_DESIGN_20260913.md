# JOB52 G4 Continuous Safety Research Design

## Goal
Research a materially redesigned G while preserving its mission: a PIT-safe macro/market safety engine that estimates current market safety, warns before major drawdowns, and later serves as the upstream control signal for pool-entry caps and strategy aggressiveness.

## Core concept
G4 is a continuous 0-100 Safety Score. Higher = safer. Green/Yellow/Orange/Red are downstream decision mappings, not the primitive research target.

G4 must estimate three related quantities from decision-time information only:
1. safety level / future downside distribution;
2. pre-peak hazard for a later major/severe crash;
3. deterioration dynamics: velocity, acceleration, persistence, and regime transition risk.

Ex-post peaks and troughs are evaluation anchors only. They must never enter features, fit-time transforms, or decision-time logic.

## Research freedom
Parameters, formulas, pool count, pool membership, variables, transforms, lookbacks, weights, interaction structure, score architecture, and decision thresholds may change.

The concept may not change: G remains a market-safety / crash-risk engine. It is not an alpha-selection model and must not optimize portfolio PnL in this job.

## Candidate information families
Stage 1 may retain, delete, merge, or add PIT-safe variables from these economic families:
- Taiwan market internals: breadth, dispersion, trend, turnover/liquidity, leverage/margin, foreign/futures positioning where reproducible.
- Liquidity/credit: funding stress, yield spreads, financial-condition proxies, credit-risk proxies.
- Macro growth/inflation: industrial activity, trade/exports, labor, inflation, surveys where release timing is reproducible.
- Rates/FX: yield curve, policy/market rates, TWD/USD and major FX stress, rate volatility where auditable.
- Global transmission: US/global equity stress, volatility, semiconductors, credit/liquidity transmission, with availability lag enforced.
- Positioning/sentiment: only if PIT-safe and auditable.
- Energy/geopolitical stress: only if the variable can be objectively timestamped and reproduced; narrative/news labels alone are not eligible.

New data must follow existing source policy: OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK. No purchase is authorized. Source/PIT gaps fail closed.

## Architecture families to compare
At minimum compare three bounded families after Stage 1 freezes the eligible feature universe:
A. Interpretable additive/monotone safety model: pool/family latent risks + monotone nonlinear transforms + bounded interactions.
B. Multi-task hazard model: shared features predicting 1-20 / 21-40 session pre-peak hazard plus future 20/60/120-session downside severity.
C. Dynamic latent-state model: continuous Safety Score with temporal velocity/acceleration/persistence and cross-family synchronization/regime-transition terms.

Optional fourth family is allowed only if it is structurally distinct, PIT-safe, and added before OOS scoring. Do not create an unbounded model zoo.

## Validation and anti-overfit contract
- 2026 is completely sealed.
- Use expanding chronological folds. The first eligible OOS fold starts no earlier than 2020. Each test fold may use only earlier data for fitting, transforms, calibration, and feature selection.
- 2018 is development/warm-up evidence; 2021 10-15% correction is an explicit negative/control challenge; 2020, 2022, and 2024 major/severe episodes are primary crash challenges.
- Freeze candidate family definitions, feature families, and search budget before the primary OOS tournament.
- Hard cap the search budget. Prefer <=12 materially distinct candidate specifications total across all architecture families after screening.
- No downstream performance, portfolio PnL, allocation, or stock-selection outcome may be used to select G4.
- No candidate may be promoted in JOB52. The strongest possible result is RESEARCH_CANDIDATE_READY_FOR_USER_REVIEW.

## Evaluation metrics
Primary:
- pre-peak event recall within 1-20 trading sessions before eligible major/severe peak;
- lead sessions for first and closest valid warning;
- calm-period false-warning episodes and days;
- event-level remaining peak-to-trough downside after warning.

Secondary:
- 21-40 session extended warning;
- 20/60/120-session future maximum drawdown calibration/ranking;
- score monotonicity versus future downside;
- score/state persistence and whipsaw;
- 2021 correction discrimination;
- fold-to-fold parameter/feature stability;
- leave-one-event sensitivity and ablation by economic family.

A candidate cannot be called credible merely because one crash is caught. It must show broad evidence across the primary events and materially controlled false-warning burden.

## Decision mapping layer
Only after a continuous Safety Score candidate is frozen within Stage 4 may JOB52 research a monotone operational mapping to Green/Yellow/Orange/Red and abstract control intensity.

Permitted outputs are research mappings such as safety bands, monotone pool-cap multipliers, and strategy-mode labels (aggressive / normal / defensive / risk-off). Do not run portfolio allocation, NAV, sizing, PnL, or Job2 optimization. Any cap/mode mapping remains unvalidated policy for later Job2 work.

## Staged execution contract
Stages are durable research checkpoints, not approval gates. The executor must automatically continue from one authorized stage to the next unless a true blocker appears.

### Stage 0 — Contract freeze
Publish `RESULTS/JOB52_STAGE0_G4_RESEARCH_CONTRACT_20260913.md` recording objective, label semantics, fold rules, search-budget ceiling, source/PIT rules, and 2026 seal.

### Stage 1 — Feature/source architecture
Publish:
- `RESULTS/JOB52_STAGE1_G4_FEATURE_ELIGIBILITY_20260913.csv`
- `RESULTS/JOB52_STAGE1_G4_ARCHITECTURE_CANDIDATES_20260913.md`
Record every retained/new/dropped variable family, PIT status, source, lag, transform eligibility, and reason. Freeze the eligible feature universe and candidate-family budget before OOS scoring.

### Stage 2 — Development screening
Build deterministic research code under `CODE/tw_g/g4_research/` with focused tests. Use only development/training information to reduce the frozen candidate budget to a small finalist set. Publish `RESULTS/JOB52_STAGE2_G4_SCREENING_20260913.json` plus concise human summary.

### Stage 3 — Chronological OOS tournament
Evaluate finalists on expanding chronological folds and primary 2020/2022/2024 crash events, with 2021 as correction discrimination. Publish event/fold matrices and `RESULTS/JOB52_STAGE3_G4_OOS_TOURNAMENT_20260913.md`.

### Stage 4 — Robustness and interpretation
For surviving candidates run economic-family ablation, leave-one-event sensitivity, false-warning analysis, calibration, score stability, and feature/parameter stability. Publish `RESULTS/JOB52_STAGE4_G4_ROBUSTNESS_20260913.md` and machine-readable summary.

### Stage 5 — Operational mapping study
For the strongest surviving continuous score only, study monotone Green/Yellow/Orange/Red thresholds and abstract pool-cap/strategy-mode mappings without portfolio outcomes. Publish `RESULTS/JOB52_STAGE5_G4_DECISION_MAPPING_20260913.md`.

### Stage 6 — Terminal synthesis
Publish `RESULTS/JOB52_G4_CONTINUOUS_SAFETY_RESEARCH_20260913.md` and one machine summary. Terminal recommendation must be exactly one of:
- `G4_RESEARCH_CANDIDATE_READY_FOR_USER_REVIEW`
- `G4_RESEARCH_NEEDS_MORE_INFORMATION`
- `G4_RESEARCH_NO_ROBUST_IMPROVEMENT`

## Continuity requirement
Do not stop after a stage merely to report progress. Write the stage artifact, keep the same RUNNING lock, and continue immediately. If the runtime itself forces a turn stop, publish executor_status `INTERRUPTED`; `Continue` resumes the same JOB52 without new preflight or new dispatch.

## Boundaries
- 2026 sealed.
- No canonical G/RED promotion.
- No Job2, allocation, sizing, NAV, PnL, release, or Profit_Sum conclusions.
- No use of downstream strategy outcomes to tune G.
- Do not modify Monster50/Rapid20 research.
- Preserve source/PIT traceability and fail closed on uncertified variables.
