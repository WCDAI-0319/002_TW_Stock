# Job4 — I×M Target Weight → Add/Reduce → Winner Lifecycle

task_id: JOB4-IM-ADDREDUCE-LIFECYCLE-OPTIMIZATION-20260926
status: USER_AUTHORIZED
mainline_job: JOB4
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## Goal

Continue Job4 from the corrected full-cohort target-weight engine and build the final integrated architecture in strict causal order:

1. decision-time I×M target weights;
2. add/reduce execution and turnover algorithm around those targets;
3. winner lifecycle / 40BD repair;
4. integrated 2017-2025 validation.

Do not mix all three layers in one search. Each layer must establish a research winner/control before the next layer is allowed to modify behavior.

The corrected target-weight contract is immutable for this task:
target exposure = G × current NAV;
cross-sectional target distribution = normalized positive I×M over all lifecycle-valid investable unique codes;
existing holdings and new candidates compete in the same target pool.

## A0 — lineage recovery before new scoring

The current canonical architecture has I=1 and M=1 because no non-neutral score survived formal promotion. Before inventing a new score, perform targeted recovery of prior user/Run1 research evidence.

Recovery fingerprints to search in exact HISTORY/DATA/model pointers, not a broad repo scan:

### Historical I research fingerprint
A prior user-approved research candidate may have used:
- evidence blend E = 0.5 Company + 0.3 Industry + 0.2 Theme;
- nonlinear transform f(E) = tanh(3 E^3);
- asymmetric I approximately 1 + 0.15*C*f(E) when positive and 1 - 0.25*C*|f(E)| when negative;
- bounded I in approximately [0.75, 1.15];
- G excluded from I.

This fingerprint is a RECOVERY TARGET, not current authority. It may enter a challenger only if exact source fields, PIT/available-at semantics, confidence C, and formula provenance are recovered and validated. Otherwise mark RECOVERY_NOT_AUTHORIZED and do not reconstruct from memory.

### Historical M research fingerprint
Prior evidence may include categories such as STRONG_IGNITION, STRONG_BRIDGE_RECLAIM, MONSTER50_ADDON, MONSTER50_WEAK_IGNITION, FILLER20_WEAK_IGNITION, REPEAT_PRESSURE and D79-related precedence. Current repo already says D79 is noncanonical diagnostic. Recover exact source/decision-time semantics before use; never promote a label merely because its old numeric weight is remembered.

Also inventory current-source research:
- ret20 / ret10;
- volatility/trend quality;
- volume acceleration;
- revenue confirmation;
- repeat strengthening;
- lane/tier only where current semantics are valid.

Produce:
DATA/derived/job4_im_addreduce_lifecycle_20260926/im_lineage_recovery_matrix.csv

Columns: candidate family, intended I or M role, exact formula/source, PIT status, current availability, recovered authority, admissible for research, reason.

## A1 — bounded I×M replay on corrected engine

Semantic ownership:
- I = fundamental/information confirmation. It must not duplicate M price/strength ranking and must not consume G.
- M = candidate quality/allocation ranking and capital distribution within G.
- G = outer exposure only.

Mandatory corrected-engine controls:
1. I=1, M=1 target-weight baseline.
2. ret20-as-M only.
3. prior Allocation-034 / ret20-allocation construction replayed under corrected target weights with its exact recovered semantics.
4. revenue confirmation as I-only where its PIT availability is valid.
5. ret20-M × revenue-I.
6. the prior Job4 finalist score stack (ret20 × Allocation-034 × revenue strong) replayed under corrected target weights, WITHOUT its old Exit+10 at this stage.
7. any recovered historical I-v0.2 or M strong-prior challenger only if A0 validates it.

Do not giant-grid. For any continuous transform use center plus at most two adjacent variants.

For each candidate report:
- 2017-2025 YEARLY_RESET return;
- formal/qualified 0050 excess;
- MDD;
- utilization / idle cash;
- turnover / action count;
- leader daily exposure share and average/peak leader weight for 2019/2024/2025;
- concentration;
- strongest-year exclusion;
- adjacent-parameter stability;
- capital redistributed from weaker to stronger targets.

Use the same score rule across years. 2019/2024/2025 are diagnostics, not fitting keys.

Select at most two serious I×M finalists. Prefer simpler semantics when performance is equivalent.

## B — Add/Reduce execution and turnover algorithm

Only after A selects a fixed I×M research winner.

Important invariant:
I×M target weights define WHERE portfolio exposure should converge. Add/Reduce controls HOW/WHEN executable orders move toward those targets. It may not confer permanent capital ownership on incumbents or redefine G.

Because a frictionless unconstrained same-open rebalance reaches the same final targets regardless of order, an Add/Reduce algorithm must declare the actual constraint/objective that makes it economically meaningful: turnover/no-trade band, action budget, liquidity/executability, or bounded tracking error. Do not claim alpha from mere order sorting when all deltas execute fully at the same price.

Mandatory families, bounded:

### B0 exact-target control
Execute every target delta. This is the A winner control.

### B1 no-trade / hysteresis
Test a small bounded family of target-distance bands. Small target changes remain untouched; material deviations rebalance. Quantify tracking error versus turnover saved.

### B2 conviction-aware delta
Use decision-time change in M/I×M:
- target decrease + deteriorating trend/conviction => higher reduction urgency;
- target increase + strengthening conviction/repeat confirmation => higher add urgency.
No future return/MFE.

### B3 observable profit-state reduction
Current unrealized P&L and profit relative to current holding/portfolio cohort are PIT-safe engine state. Test only as an execution-priority/tie-breaker or bounded trim modifier around a negative target delta.
Do NOT sell a winner merely because profit is high when target/conviction remains strong.
Explicitly compare:
- deterioration-first;
- profit-harvest-first;
- deterioration × profit interaction.

### B4 event-driven repeat/add
Recover the prior event-driven concept where available: persistent identical signals alone should not cause daily pyramiding; a new observable strengthening event may trigger movement toward the higher target. Validate exact prior evidence before using it.

### B5 constrained execution priority
If action/liquidity limits bind, test which reductions/adds execute first:
- largest normalized target error;
- worst conviction deterioration for reductions;
- strongest conviction improvement for adds;
- liquidity-aware tie break.

Use at most 3 serious integrated Add/Reduce candidates. Preserve exact-target control.

Required metrics:
return, MDD, turnover, action count, tracking error to theoretical targets, leader exposure, capital-days, missed target notional, slippage/cost sensitivity, and control-year damage.

## C — Winner lifecycle / 40BD

Only after A+B are fixed.

The corrected audit shows almost all audited leaders are held, but 2019/2024/2025 leader exits are overwhelmingly TERMINAL_40BD. Separate Profit and Exit mechanisms.

Controls:
- frozen lifecycle;
- fixed +5/+10/+20 observable-session extension as calibration controls;
- dynamic observable winner extension.

Dynamic extension may use only current:
- I×M / conviction state and change;
- ret10/ret20/trend persistence;
- revenue confirmation where available;
- repeat strengthening;
- warning/failure state.

Research questions:
1. Should a high-conviction winner survive beyond 40BD while trend/confirmation remains strong?
2. Should weak/failing positions exit earlier to recycle capital?
3. Is Profit harvest distinct from terminal/failure Exit?
4. Does the dynamic rule beat a simple fixed extension across years and strongest-year exclusion?

No future MFE/post-exit continuation in live logic.

## D — interaction matrix and final integration

For the final serious components run causal cells:
- I/M winner only;
- Add/Reduce winner only on the same I/M target architecture where meaningful;
- Lifecycle winner only;
- I/M + Add/Reduce;
- I/M + Lifecycle;
- I/M + Add/Reduce + Lifecycle.

Report marginal effects and interaction residuals. Do not assume all layers must survive.

## E — final validation

2017-2025 YEARLY_RESET:
- annual return and qualified formal 0050 comparison;
- MDD;
- utilization / idle cash;
- turnover / action count;
- target tracking error;
- leader daily exposure / average and peak weight;
- P&L concentration and bottom-half drag;
- capital-days leaders vs nonleaders;
- strongest-year exclusion;
- leave-one-year-out / reuse-aware chronology;
- adjacent parameters;
- 10/20 bps cost sensitivity or existing verified cost convention;
- G/cap/shared-cash/no-leverage/event-order/PIT invariants.

For 2019/2024/2025 produce a final code/episode funnel:
signal -> lifecycle-valid -> target weight -> actual weight -> adds/reductions -> exit reason -> captured return / diagnostic continuation.
Do not revert to identity funded-rate.

## Stop / terminal

Run A0 -> A1 -> B -> C -> D -> E continuously under one ROADMAP_JOB lock.
A failed candidate/family is not a stop.
Do not stop after I×M, Add/Reduce, or lifecycle report.

Terminal exactly one:
- JOB4_INTEGRATED_FINAL_CANDIDATE__AWAITING_USER_FREEZE
- JOB4_INTEGRATED_TRADEOFF_CANDIDATES__AWAITING_USER_DECISION
- JOB4_IM_ADDREDUCE_LIFECYCLE__NO_ROBUST_IMPROVEMENT

Outputs:
RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md
DATA/derived/job4_im_addreduce_lifecycle_20260926/

## Boundaries

- Corrected full-cohort target-weight semantics are fixed.
- Old residual-capacity engine is historical diagnostic only.
- Upstream Universe/Select/Entry and G definitions/caps remain fixed.
- Prior Allocation/Sizing/Add/Reduce/Replacement/integrated NAV results from the old executor are evidence requiring replay, not current performance truth.
- No year/date special cases.
- No future return, future winner, MFE/MAE, post-exit future return or benchmark hindsight in live rules.
- No automatic Freeze.
- No Job5/Job6.
- No 2026 outcomes.
