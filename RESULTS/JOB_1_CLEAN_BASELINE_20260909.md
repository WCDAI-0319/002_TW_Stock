# Job 1 Clean Baseline — 2026-09-09

Status: `ACTIVE_RECOVERY_BASELINE`

Purpose: establish one clean Job 1 baseline after Run One authority reconciliation. This file supersedes intermediate Job 1 interpretation notes for execution planning, but does not override SPEC/ROADMAP or promote research-only evidence to formal PIT authority.

## Run One Authority Filter

Mandatory authority references:

- `RESULTS/RUN1_LATE_STAGE_EVOLUTION_AUDIT_20260909.md`
- `RESULTS/RUN1_FINAL_COMPONENT_AUTHORITY_MAP_20260909.md`
- `RESULTS/RUN1_FINAL_AUTHORITY_RESOLUTION_DETAIL_20260909.md`

Intermediate / superseded Run One artifacts are skipped unless a current-layer contract explicitly depends on them.

## Monster50 Clean Baseline

### Objective

Historical mother set: stocks that achieve >+50% within 20 trading days primary, with 40 trading days as extended diagnostic. This is ex-post research labeling only; it is never a live signal, fixed profit target, holding cap, or forced exit.

### Current strong-prior stack

- Select / Entry: `D31/D36`
- Early failure: `D44`
- Hold / continuation / Profit / Exit: `D42/D43`, with `D42-HOLD30-EXITWARN` as the carried rule
- Repeated-loss route: `D69`
- Company-loss-memory exit: `D72-C6-WEAK-ONLY-REPEAT-D3-GUARDED`
- D47 = primary checkpoint/freeze
- D50-QUALITY / D50-BALANCED = retained coverage alternatives only

### Remaining true blocker

The original D31-style Select/Entry concept consumes dated industry information through features including `industry_rs20` and `stock_vs_ind20`. Static present-day industry backfill is prohibited. Therefore formal Monster50 validation remains blocked until a reproducible dated-industry history/source is recovered or the user explicitly approves a separate industry-free challenger.

## Rapid20 Clean Baseline

### Current strong-prior stack

- Generator: `RAPID20-D93-8-GENERATED-SCANNER`
- Select / Entry: `D32/D36`
- Profit family:
  - `D46-FAST-T30-10BD`
  - `D46-MAX-T40-20BD`
  - `D46-BAL-HIT30-TRAIL12-15BD`

### Current research candidate

`R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1 + D46-MAX-T40-20BD`

Observed 2018-2025 research-proxy diagnostics:

- trades: 9,599
- average return: about +0.97%
- median return: about -3.00%
- profit factor: about 1.13
- positive years: 5 / 8

This is `RESEARCH_CANDIDATE_ONLY`, not freeze-ready, because the source chain remains `PIT_PROXY_RESEARCH_ONLY` and loss tails remain weak.

### Recovered but not selected

- D58 proof-fast / quick-loss concept was reconstructed outcome-safely with next-open execution. Neither tested D58 proxy challenger beat D46 Max.
- D62 no-follow-through variants were reconstructed with next-open execution and failed incremental acceptance because winner sacrifice exceeded loser reduction.
- D63/D64 accepted-path composites remain historical/regression evidence only.

### Remaining useful Rapid20 research directions

Do not spend more cycles mechanically retuning D58/D62. The next valid research targets are:

1. `EARLY_NG / BAD_TRADE_DISCRIMINATION`
   - study common decision-time characteristics of trades that fail early;
   - tighten pool / ignition only where robustly justified;
   - preserve opportunity count and avoid winner destruction.
2. `WINNER_CAPTURE`
   - identify decision-time continuation evidence that allows clear winners to stay beyond crude fixed horizons/targets;
   - compare against D46 Max/Balanced while controlling give-back.
3. Preserve D58/D62 as priors/challengers if a newly discovered feature family gives them a clean conditional owner; do not promote them unconditionally.

## D69 / D72 Scope

- D69 is Monster50-specific repeated-loss protection:
  - weak same-code cluster cap 3 within 10 days;
  - addon cap 2 within 10 days;
  - strong excluded.
- D72 is Monster50 weak/addon exit tightening, not a Rapid20 rule and not an entry block.

## Job 1 Execution Rule From Here

Do not reopen intermediate Run One branches by D-number sequence. Work only from the clean current-layer contracts above.

Priority order:

1. Attempt Monster50 dated-industry source recovery/reconstruction because original-definition-first remains controlling.
2. In parallel only where independent and cheap, continue Rapid20 targeted research on early-NG discrimination and winner capture; do not retune already rejected D58/D62 unconditional overlays.
3. Use 2017-2025 only; 2026 sealed.
4. Any new threshold must be outcome-safe / prior-period / walk-forward and not year-specific.
5. End Job 1 only when a genuine freeze candidate exists or the remaining tradeoff truly requires user semantics/source authorization.

## Regression References

- D73/D74/D75 remain important regression/freeze evidence but are not source truth.
- D68-C4 belongs to Crash/M10 downstream architecture, not Job 1 candidate ranking.
- D77/D78 remain Job 2 portfolio/sizing/benchmark work and stay out of Job 1.
