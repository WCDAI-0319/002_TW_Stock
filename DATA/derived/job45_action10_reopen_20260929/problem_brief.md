# Job4.5 compound-return / Action10 problem brief

task_id: `JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929`

## Problem

The fixed `JOB4_RESEARCH_BASELINE_V4` carrier produces economically excessive routine target-maintenance actions. The prior execution-abstraction Pareto exercise reduced churn but did not satisfy the user's hard operational constraint: maximum routine actions per trading day must be at most 10. The corrected objective ranks lawful candidates only by compounded 2017-2025 terminal wealth, equivalently the geometric return of the same yearly-reset annual-return chain.

## Attribution to test

- Primary: excessive admissions and daily target maintenance generate weak-name dilution and routine churn.
- Secondary: same-day capital is not always routed to the highest-value lawful opportunity when routine capacity is scarce.
- Residual: already-held names can retain capital after observable decision-time score deterioration.
- Interaction: small rebalances and low-advantage replacements can consume Action10 capacity without a sufficient economic upgrade.

## Frozen modules and allowed scope

- Preserve the V4 signal/alpha carrier, G/RED/no-leverage, shared cash, `YEARLY_RESET`, and continuous fractional-equivalent accounting.
- Change only the research execution layer: admission compression, action-cap routing, residual deterioration exit, and replacement/no-trade suppression.
- Inherit closed FRONT/BACK/Select/lifecycle/conviction/deterioration findings; do not rerun closed generic research.
- Treat inherited terminal/max-hold lifecycle liquidations and G/RED cap enforcement as independently labeled mandatory exceptions. Profit-taking, entry, discretionary exit/replacement, rebalance, and Add/Reduce remain routine.

## Experiment design

Use the existing 10-bps central research cost convention for primary search/ranking. Run a complete four-factor interaction matrix around an Action10 control:

1. decision-time entry-pool compression,
2. conviction-aware same-day capital routing,
3. residual score-deterioration early exit,
4. no-trade plus meaningful-replacement-advantage suppression.

Every cell enforces a total maximum of 10 routine actions per trading day. Serious survivors receive 5/10/25-bps cost sensitivity, complete 2017-2025 yearly-reset replay, action distribution, G/accounting guards, yearly/downside/turnover/idle-cash diagnostics, and 2024/2025 causal attribution. Calendar year is never a live feature.

## PIT limits

Only decision-time carrier fields, prior-session/open information already lawful in the fixed carrier, and 2017-2025 outcomes may be used. No 2026 data, paid execution data, realized order-book capacity, or future-aware label may control a decision.

## Deliverable and terminal decision

Select exactly one research finalist: the deterministic-guard-passing Action10 candidate with highest full-horizon compounded terminal wealth. Exact numerical ties may retain multiple finalists. If no coherent candidate satisfies Action10, return an evidence-backed nearest lawful frontier and root cause. The result remains `PIT_PROXY_RESEARCH_ONLY`, not Frozen or production-ready, and stops at the separate user Freeze gate.
