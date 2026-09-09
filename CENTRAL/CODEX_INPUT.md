# Codex Input

Status: READY

## Task

`JOB_1_MONSTER50_SOURCE_RECOVERY_AND_RAPID20_ADDON_RECONSTRUCTION_20260909`

## User Direction

Continue Job 1 from the latest final-tradeoff state. Do not freeze Rapid20 as rejected yet.

Two directions are now explicitly approved:

1. **Monster50**: preserve the original/current D31-style definition and first attempt to recover or reconstruct the required dated-industry history so the original-definition-first candidate can be formally validated.
2. **Rapid20**: do not abandon the lane based on the current raw D32-style + D46 Fast proxy result. Run One previously went through a similarly weak stage and later improved by adding bad-trade discrimination, faster bad-trade exits, tighter early pool/ignition rejection, and better winner-hold / full-block capture logic. Recover that Run One addon lineage first and rebuild it outcome-safely before deciding Rapid20 is rejected.

Run One remains READ ONLY. No 2026 outcomes. Job 2 remains unauthorized.

## Mandatory Recovery Seed

Before doing new Rapid20 design, read and expand:

`RESULTS/JOB_1_RUN1_RAPID20_RECOVERY_MAP_SEED.md`

This seed was built from direct Run One GitHub evidence and is intended to prevent loss of the later Rapid20/Filler20 improvement lineage. Verify every clue against Run One artifacts, but do not ignore or bypass the seed.

High-priority recovered clues already identified:

- D46 retained three Profit/Exit candidates, not only Fast:
  - `D46-FAST-T30-10BD`
  - `D46-MAX-T40-20BD`
  - `D46-BAL-HIT30-TRAIL12-15BD`
- D56 tested D36 / exclusion sensitivity for Rapid20 filler coverage and is not automatically the quick-exit owner.
- D58 is a critical branch: Run One explicitly accepted lower-precision filler entries if winners stayed and weak/filler losses became small and fast. Reported equal-unit return improved from 1635.18% baseline to 1948.08% wide+quick; Filler20 attribution improved from 358.30% to 671.20%; negative weak/filler median holding improved from 10bd to 5bd with 42 quick replacements.
- D59 Crash permission helped some losers but was not the core repair; keep G/Crash ownership downstream.
- D61 is industry/M-layer attribution on the fixed D58 path and must not be silently promoted to Entry gating.
- D62 directly studied negative Filler trades / no-follow-through early exit on the D58 wide+quick path and is high priority for bad-trade / early-NG reconstruction.
- D63/D64 contain later conditional Filler20 release / stack comparisons and should be inspected after D58/D62 with ownership separated from Job 2 portfolio logic.

Required recovery order:

1. D46 exact three-way Profit/Exit formulas and ownership.
2. D56 exact D36/exclusion variants and final read.
3. D58 exact wide/filler definition, quick-exit trigger, replacement semantics, and yearly results.
4. D62 exact no-follow-through / bad-trade features, thresholds, and acceptance status.
5. D63/D64 later addon/release logic if it belongs to Job 1 rather than portfolio/G ownership.
6. Search D60+ and archived histories for any additional early-NG, bad-stock commonality, repeated-failure, or winner-hold addons omitted from the seed.

Do not rely on the user's memory to enumerate these modules again. Treat Run One forensic recovery as part of the job contract.

## Priority A — Monster50 Original Definition First

Current Monster50 concept and authority remain unchanged:

- historical mother set: >+50% within 20 trading days primary; 40 trading days extended diagnostic;
- label is ex-post research only, never live signal / profit target / holding cap / forced exit;
- Select/Entry strong prior: D31/D36 concept;
- downstream strong priors: D42/D43 Hold/Profit, D44 Early Failure, D69 Repeated-Loss Permission, D72 Weak-only Company Memory;
- D20 Type1/taxonomy/multiplier remains LEGACY_ONLY.

The current D31-style rebuild uses dated industry membership plus `industry_rs20` / `stock_vs_ind20`. Therefore:

1. search Run One evidence, archived data, backups, code, manifests, execution logs, and historical research artifacts for reconstructible dated industry membership / interval lineage;
2. attempt official/public/versioned historical sources if locally accessible;
3. if exact historical interval membership can be reconstructed reproducibly, materialize/hash/catalog it and validate Monster50;
4. do not static-backfill present-day industry labels;
5. if after serious reconstruction the original industry inputs remain unavailable, only then prepare a clearly separate industry-free Monster50 challenger specification for user comparison; do not silently redefine the incumbent.

## Priority B — Rapid20 Is NOT Rejected Yet

Treat the current 9,296-trade proxy result as a **weak baseline**, not a final rejection.

Current observed baseline:

- `R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1`
- `D46-FAST-T30-10BD`
- 2018-2025 research proxy
- 9,296 evaluated trades
- average return about +0.35%
- median about -1.65%
- loss rate about 55.9%

This baseline demonstrates that the raw entry/exit stack is too permissive / too slow on losers; it does NOT prove the Rapid20 concept is invalid.

## Recover Run One Rapid20 Addon Lineage Before New Design

Search Run One READ ONLY across:

- `MODEL/`
- `DATA/`
- `RESULTS/`
- `CODE/`
- `HISTORY/backup/`
- execution logs
- handoff/status files
- candidate registries
- archived experiments

Recover exact evidence for the later Rapid20 improvements.

### 1. Bad-stock / bad-trade commonality addon

Research the losing / weak Rapid20 population and recover features that were used to identify common characteristics of bad candidates early.

Key intent:
- identify patterns shared by trades that quickly deteriorate;
- distinguish healthy ignition from false ignition;
- use only PIT-safe decision-time features in deployable rules;
- labels/outcomes may be used for historical supervised research/evaluation, but never as contemporaneous inputs.

Trace all relevant Run One addon IDs and formulas. D56/D58/D62 are already known clues; do not assume they are the only relevant modules.

### 2. Faster bad-trade exit

Recover the Run One logic that tightened exits for clear losers / failed ignition.

Goal:
- bad trades should exit quickly enough to reduce average loss materially;
- avoid arbitrary fixed stop rules unless they are actually supported by recovered lineage / robust validation;
- distinguish initial failure, failed continuation, weak ignition, repeated-loss patterns, and any rapid invalidation logic if Run One did so.

Explicitly resolve which later module owned this function and how it interacted with D46.

### 3. Tighten pool / ignition standards for obvious early NG cases

Recover whether Run One later tightened:
- entry-pool eligibility;
- strong / weak pool split;
- ignition confirmation;
- exclusion rules;
- minimum quality / momentum / relative-strength / liquidity / structure requirements;
- repeated-failure / company-memory logic if applicable.

The aim is not to maximize hit rate by destroying trade count. Compare return improvement against opportunity count and active months.

### 4. Capture winners more completely

Recover the later winner-hold / profit logic that attempted to capture the **full profitable block / major move**, instead of exiting good trades too early.

For clearly profitable Rapid20 trades:
- compare Fast, Max, Balanced D46 branches and any later hold/continuation addons;
- determine whether D46 Fast was later superseded, conditioned, or augmented;
- identify rules that let valid winners continue while avoiding major give-back;
- do not use +20%, +30%, or any fixed gain as a mandatory exit unless that is current recovered authority and survives robust PK.

## Rapid20 Research Structure

Build the Rapid20 recovery as four separable layers:

1. `BASE_SELECT_ENTRY`
2. `EARLY_NG_FILTER / BAD_TRADE_DISCRIMINATION`
3. `FAILURE_EXIT / FAST_LOSS_CUT`
4. `WINNER_HOLD / PROFIT_CAPTURE`

For each layer record:
- Run One lineage / artifact IDs;
- exact formula / thresholds where recoverable;
- current vs legacy status;
- PIT status;
- whether outcome-selection contaminated the historical implementation;
- outcome-safe reconstruction rule if needed.

Do not let one leaky historical threshold invalidate the entire concept if an outcome-safe reconstruction preserving the same idea is possible.

## Rapid20 Validation Sequence

Use the existing quarantined research proxy as the starting dataset unless a better certified source becomes available.

Run controlled incremental PK so we can see which addon actually creates value:

- B0 = current base D32-style + D46 Fast baseline
- B1 = B0 + recovered early-NG / bad-stock filter
- B2 = B1 + recovered fast failure exit
- B3 = B2 + recovered winner-hold / full-block capture
- B4 = recovered/tightened pool or ignition variant if Run One evidence supports it
- B5 = best recovered integrated Run One-style stack, with ownership violations removed
- challengers only where needed

For each increment report at minimum:
- trade count
- active months
- average return
- median return
- win/loss rate
- average winner
- average loser
- tail losses
- holding period
- concentration
- yearly distribution
- parameter-neighborhood stability
- opportunity cost / missed strong winners
- profit-factor or equivalent return decomposition if available

Key decomposition required:

`Portfolio/route improvement = fewer bad entries + smaller loss per bad trade + better capture per good trade`

Quantify these three contributions separately.

## Progressive Validation

2017-2025 only; 2026 sealed.

Stage A:
- PIT/leakage/sanity/sample checks
- verify every addon uses decision-time-only deployable inputs

Stage B:
- yearly distribution
- downside / concentration
- strong vs weak pools
- parameter neighborhoods
- addon-by-addon incremental contribution

Stage C:
- walk-forward / prior-period calibration where applicable
- leave-one-period/year-out or rolling validation
- stability / no year-specific rescue

Do not repeatedly retune to fix individual years.

## Selection Standard

Rapid20 should only be finally rejected after the recovered Run One improvement path has been tested outcome-safely.

A valid recovered/rebuilt Rapid20 does NOT need to beat Monster50 on every metric. It may survive as a secondary lane if it provides robust incremental opportunities with attractive realized return and manageable overlap.

Do not reject solely because the raw baseline has low average return.

## Job 1 Completion Target

Continue until both decisions are genuinely mature:

### Monster50
- original D31-style source route validated and tested; OR
- original source route proven genuinely unavailable after documented attempts, with an explicit industry-free challenger tradeoff prepared.

### Rapid20
- Run One addon lineage recovered;
- bad-trade filter / early-NG tightening / fast-failure exit / winner-hold logic tested incrementally;
- final outcome-safe Rapid20 candidate selected, tradeoff identified, or robustly rejected only after this recovery path.

Then update:
- `RESULTS/JOB_1_MONSTER50_FINAL.md`
- `RESULTS/JOB_1_RAPID20_FINAL.md`
- `RESULTS/JOB_1_CORE_TRADE_MODEL_COMPARISON.md`
- `RESULTS/JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE.md`
- definition inheritance audit
- model authority
- source manifests/catalogs
- CURRENT_STATUS
- HANDOFF
- DECISION_LOG
- CODEX_JOB_STATE

## Valid Final States

Only:

- `JOB_1_CORE_TRADE_MODEL_READY_FOR_USER_FREEZE`
- `JOB_1_FINAL_TRADEOFF_AWAITING_USER_DECISION`
- `JOB_1_IRREDUCIBLE_BLOCKER_AWAITING_USER_DECISION`

Intermediate checkpoints are not terminal outcomes.

## Hard Constraints

- Run One READ ONLY.
- 2017-2025 development only.
- 2026 strategy outcomes sealed.
- Long-only; no leverage, shorts, or directional derivatives/futures.
- No future labels/PnL/MFE/MAE/first-hit/NAV in deployable inputs.
- No year-specific tuning.
- Preserve original/current definitions first.
- Do not start Job 2.

## Final Reporting

Report only:
- terminal Job 1 state;
- Monster50 source/validation result;
- Rapid20 recovered addon lineage and final candidate/result;
- exact contribution of bad-entry reduction, loss reduction, and winner capture;
- remaining true tradeoff/blocker if any;
- final commit SHA.
