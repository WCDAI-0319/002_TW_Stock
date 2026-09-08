# Module Contracts

Status: ACTIVE

## Inheritance Classes

Every material Run One rule, module, or data artifact should be classified as `MUST_PRESERVE_CONTRACT`, `STRONG_PRIOR_REBUILD`, `CHALLENGEABLE_INCUMBENT`, `DIAGNOSTIC_ONLY`, or `SUPERSEDED_BY_USER`.

Run One artifacts are evidence, not authority. Explicit validated contracts, user-approved invariants, and proven data-sanity rules are inherited by default unless superseded by later user decision, invalidated by source/PIT audit, or explicitly reopened.

## G / Market Safety

Run Two G taxonomy is exactly:

`GREEN`, `YELLOW`, `ORANGE`, `RED`

This four-state taxonomy supersedes conflicting older Run One taxonomy.

G owns market/system safety state, outer exposure permission/cap, and risk tightening. G does not own candidate ranking.

Run One TW-G v0.2 is the formal strong-prior direction for Market Safety: P1-P7 pools/sensors, Taiwan target semantics, CoverageFactor-adjusted StressBreadth, fail-closed unresolved sensors, and source/PIT-gated external indicators.

Do not redesign G from zero merely because source certification is incomplete.

## M / Allocation

M owns candidate quality/allocation ranking and distribution of capital within allowed exposure.

Run One invariant:

`candidate_score = M`

under neutral I.

G constrains total exposure but does not rank candidates. M10/Crash does not rank candidates.

## I / Information

Default:

`I = 1.00`

Run One did not validate a sufficient PIT-safe non-neutral information feed. I remains neutral until a new PIT-safe implementation exists, passes validation, and user approves reopening/adoption where required.

## Sizing

Sizing applies after candidate eligibility/ranking and market controls.

Core contract:

`sized_exposure <= G / Market_Safety cap`

M allocates within G cap. Crash Permission may reduce eligibility/exposure but may not expand exposure beyond G cap.

## Execution

Execution is downstream of sizing. It may produce order plans, fills, trade ledgers, NAV, and evaluation artifacts.

Downstream outputs must not feed upstream Select, Entry, or ranking.

## Crash / Recovery

Crash State strong-prior architecture:

`raw market inputs -> D5-style features -> D7-style candidate stage / permission / regime`

Finite historical lookup schedules are `DIAGNOSTIC_ONLY`. A forward engine must generate state from current data rather than replay a finite table.

Historical Run One Crash Permission behavior is evidence/strong prior where compatible. Any old taxonomy conflicting with the four-state G framework is `SUPERSEDED_BY_USER`.

Recovery is distinct and must measure first meaningful recovery wave participation, second-wave participation, delay, missed upside, and false recovery cost.

## Select / Entry Strong Priors

Run Two must not treat Select/Entry as blank slate. Run One contains Monster50 formulas/generation logic, Rapid20 formulas/generator lineage, lane-specific Entry policies, timing contracts, strong/weak tier concepts, and source/PIT blockers.

Required behavior:

1. preserve defined formula/hypothesis as strong prior where verified
2. rebuild trusted source/PIT chain
3. fresh-regenerate
4. reproduce/compare
5. challenge only when justified

Accepted D65/D73-style ledgers are regression/history, not the fresh generation starting point.

## Monster50 Strong Prior

Job 0 must recover and verify the D20/current Monster50 contract, including where supported: PIT-valid historical industry membership; no current/static industry backfill; monthly revenue vintage timing; corporate-action truth; separate fundamental ranking in semiconductor vs non-semiconductor universes; revenue-feature lineage; industry multiplier lineage; unresolved Type1/taxonomy/source gaps; final-score/selection-gate lineage; D31/D36 Select/Entry lineage; D42/D43 hold/profit behavior; D44 early failure behavior; D69 repeated-loss effect; D72 weak-only company-memory behavior.

## Rapid20 Strong Prior

Job 0 must recover and verify current Rapid20 lineage, including where supported: raw-OHLCV generated scanner lineage; D32/D36 Select/Entry lineage; D46 Fast profit/exit candidate; unresolved D56/D58 quick-exit ownership; prior-year threshold discipline; decision-time-only inputs.

Treat unresolved ownership as unresolved, not as permission to silently choose.

## Profit / Exit Research

Profit and Exit remain challengeable research areas.

Preserve current Run One behaviors as incumbents/evidence: Monster50 D42/D43, Monster50 D44, D69, D72, Rapid20 D46 Fast, and D56/D58 unresolved semantics.

Profit research may compare fast-turnover/compound, max-profit, and balanced styles where useful. Do not require exactly three candidates when fewer genuine alternatives exist.

Exit research should distinguish bad-stock early failure, main-move end, post-profit continuation/hold, capital release, overlay exit, and market-driven risk exit.
