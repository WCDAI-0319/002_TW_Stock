# Codex Input

Status: READY

## Task

`JOB_1_MONSTER50_SOURCE_ACQUISITION_FRESH_GENERATOR_AND_CONCEPT_REBUILD_20260909`

## User Direction

Proceed with the next Monster50 Job 1 work. If genuine blockers are encountered, do not stop merely because the old implementation path is blocked: build a concrete plan to work around or replace the blocked implementation route, then execute the safest valid path within the contracts below.

The user restates the core Monster50 concept as the controlling research objective:

> Monster50 starts from the historical mother set of stocks that, within a one-month horizon, at some point achieved more than +50%. Use that mother set as the research target population, then discover decision-time/PIT-safe selection and entry methods that produce high average return per position while still retaining a meaningful number of opportunities/trades.

This concept controls the rebuild. Old D20 taxonomy/multiplier mechanics are not the objective and must not be resurrected merely because an old path used them.

Run One remains READ ONLY.

## Critical Label-vs-Signal Boundary

The historical +50%/one-month outcome may be used only as an ex-post research label / mother-set definition during development.

It MUST NOT be used as a live signal, entry input, ranking input, source gate, or any feature available to the strategy at decision time.

All deployable Select/Entry inputs must be decision-time / PIT-safe and independently reproducible from fresh sources.

Do not use 2026 outcomes. Development remains 2017-01-01 through 2025-12-31; 2026 stays sealed until Job 5.

## First Objective — Freeze the Monster50 Research Contract

Before coding the fresh generator, reconcile the exact meaning of the research label from latest current-model evidence.

At minimum resolve and record:

- what `one month` means in the current lineage (e.g. trading-day horizon vs calendar-month convention);
- exact return reference point / price convention used to determine `> +50%`;
- handling of suspensions, splits, capital reductions, rights issues and other corporate actions;
- whether the label is first-hit within horizon, max return within horizon, or another explicitly evidenced contract;
- duplicate-event / overlapping-window treatment;
- minimum data availability needed to construct the historical mother set without contaminating live inputs.

If latest evidence does not uniquely determine one exact convention, do NOT silently guess. Define a small set of defensible candidate label contracts, explain their differences, and choose a development contract using source validity, stability and non-2026 evidence. Keep alternatives documented.

## Second Objective — Acquire / Materialize Genuine Current Sources

Close the genuine current-generation blockers only:

1. raw market / 0050 provenance needed by the rebuilt lane;
2. dated industry membership only if the fresh current Select/Entry generator directly uses it;
3. corporate-action truth / adjusted-price convention;
4. any other source proven necessary by the fresh current generator.

Do NOT reacquire D20 Type1 taxonomy or legacy 1.10-to-1.01 multiplier simply to reproduce the old generation.

Prefer official or source-verifiable data with explicit provenance, hashes/manifests, event time, publication/available-at rules and PIT status.

## Third Objective — Build a Fresh Monster50 Generator

Build a fresh, outcome-independent generator for current Monster50 research.

Required separation:

`Historical label builder (future outcome allowed only here for research truth)`

→ `feature snapshot builder (decision-time only)`

→ `Select candidate generation`

→ `Entry candidate generation`

→ later Profit/Exit replay under current D42/D43 + D44 + D69 + D72 lineage.

The generator must not ingest accepted legacy trades, recovered winner lists, future returns, MFE, MAE, first-hit labels, realized PnL, NAV or other downstream/evaluation fields as live Select/Entry inputs.

## Research Goal

The optimization target is NOT simply maximum hit rate and NOT simply reproducing old accepted Monster50 trades.

The target is a robust trade-off between:

1. high average realized return per position / per trade;
2. meaningful opportunity count / trade count / coverage;
3. robustness across years and regimes;
4. acceptable downside / failure behavior;
5. reproducibility and PIT safety.

Avoid a trivial solution that achieves very high average return by selecting only a handful of obvious historical winners.

Explicitly measure the return-vs-count frontier. At minimum report:

- number of candidates / entries;
- average and median trade return under the current replay contract when that stage is authorized;
- Monster50-label capture / recall;
- precision / hit rate as diagnostic metrics;
- yearly distribution;
- concentration by ticker / industry / period;
- opportunity cost / missed Monster50 population;
- parameter-neighborhood stability.

Use progressive validation and no year-specific tuning. 2026 remains untouched.

## Authorized Self-Breakthrough Rule

If a source or old formula path is genuinely unavailable, Codex is authorized to create and execute a documented recovery plan instead of immediately stopping, provided all of the following remain true:

- the Monster50 concept above is preserved;
- no future leakage enters deployable inputs;
- no 2026 outcome is used;
- Run One is not mutated;
- no legacy-only rule is silently promoted to current;
- any replacement source/formula is clearly labeled as a new Run Two candidate, not falsely described as recovered legacy truth;
- materially different model semantics are compared against the incumbent/current strong prior before promotion;
- evidence, tradeoffs and failure modes are recorded.

Examples of allowed recovery actions:

- replace an unavailable source with a documented PIT-safe proxy;
- rebuild a missing source from official event/listing history;
- implement a new candidate Select/Entry formula from the Monster50 research objective when the old exact formula is not recoverable;
- run Stage A/B/C development validation on 2017-2025 to compare candidates;
- reject a blocked legacy implementation route and continue with a cleaner Run Two candidate if evidence supports it.

Do not use this authorization to redefine Monster50 into a different objective.

## Required Work

1. Produce a frozen/current Monster50 research-label contract.
2. Materialize the required source provenance and corporate-action convention.
3. Build the fresh historical mother-set label builder.
4. Build a fresh decision-time feature snapshot pipeline.
5. Build Select/Entry generator candidates starting from current D31/D36 strong-prior evidence where recoverable, but allow new Run Two candidates if the exact old formula is not recoverable.
6. Keep D20 Type1/taxonomy/multiplier `LEGACY_ONLY` unless new direct evidence proves a current dependency.
7. Run guard tests for future-label contamination and 2026 holdout contamination before evaluation.
8. Run progressive 2017-2025 development validation focused on the average-return-vs-trade-count frontier and robustness.
9. Preserve D42/D43, D44, D69, D72 as current downstream strong priors; do not silently replace them during Select/Entry research.
10. Update current authority, source manifest/catalog, dependency manifest, decision log and Job 1 conclusion as required.
11. If an unrecoverable blocker remains after reasonable self-recovery attempts, stop with the smallest genuine blocker and the attempted resolution paths.

## Deliverables

At minimum produce:

1. `MODEL/Monster50/MONSTER50_RESEARCH_LABEL_CONTRACT.md`
2. `RESULTS/JOB_1_MONSTER50_SOURCE_AND_GENERATOR_PLAN.md`
3. fresh source / provenance manifests
4. fresh label-builder and feature-snapshot code with tests
5. fresh Select/Entry generator candidate code with tests
6. `RESULTS/JOB_1_MONSTER50_RETURN_COUNT_FRONTIER.md`
7. guard-test evidence for no future-label leakage and no 2026 use
8. updated `MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json`
9. updated Job 1 conclusion / status / handoff / decision records

## Hard Constraints

- Long-only, no leverage, no shorting, no directional derivatives/futures.
- Do not use 2026 strategy outcomes.
- Do not mutate Run One.
- Do not feed future labels or downstream realized results into deployable Select/Entry features.
- Do not resurrect legacy D20 taxonomy/multiplier as current requirements without direct evidence.
- Do not optimize for a tiny sample that destroys useful trade count.
- Do not claim a formal/live Monster50 model until source/PIT, leakage guards, and validation gates pass.
- Do not start Job 2.

## Completion Gate

If a robust, PIT-safe fresh Monster50 Select/Entry candidate is produced and the current source/formula gate closes:

- prepare the Job 1 Monster50 candidate review package;
- report the return-vs-count frontier, incumbent comparison, robustness and remaining downstream work;
- STOP for explicit user review before formal promotion / Job 1 core freeze.

If the gate remains blocked after authorized recovery attempts:

- stop with only the smallest genuine blocker set;
- include the recovery attempts and best next plan.

## Evidence Roots

- `RUN_TWO_ROOT = TW_Stock`, write allowed
- `RUN_ONE_EVIDENCE_ROOT = C:\Users\User\Desktop\OPEN_AI\飆股`, read only
