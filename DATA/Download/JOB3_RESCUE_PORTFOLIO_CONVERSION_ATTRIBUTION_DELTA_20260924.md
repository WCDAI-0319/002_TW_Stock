# Job3 Rescue — portfolio conversion attribution delta

status: USER_AUTHORIZED_IN_SCOPE_DELTA
task_id: JOB3-RESCUE-ENVELOPE-ARCHITECTURE-20260924
mainline_job: JOB3
execution_scope: SAME_EXISTING_ROADMAP_JOB_RUNNING_LOCK
uses_2026_outcomes: false

## Current established evidence

Leader-capture carrier tables are materialized for top-decile realised-return
audit cohorts:

- 2019: 7,819 identities
- 2024: 7,763 identities
- 2025: 6,599 identities

All are present in the frozen signal carrier.

Therefore the next binding question is not universe presence. It is conversion
from existing signal opportunity into portfolio exposure and captured return.

Realised-return leader labels remain diagnostic-only and MUST NOT enter any
promotable/live candidate logic.

## P0 — mandatory portfolio conversion attribution

For every leader identity in 2019, 2024, 2025, join the exact frozen portfolio
execution/accounting state and derive, at minimum:

- decision-time rank / score and percentile among same-decision-date candidates
- selected/eligible state
- liquidity eligibility
- funded yes/no
- funded amount/fraction
- initial position fraction
- same-code existing exposure at signal time
- cash available at signal time
- G state and outer cap at signal time
- portfolio gross exposure at signal time
- weakest funded holding score / rank if determinable
- whether stronger leader was blocked while weaker capital remained invested
- replacement opportunity flag (diagnostic)
- repeat signal ordinal / bounded-window repeat count
- existing same-code add opportunity
- actual add-lot count / incremental exposure
- holding sessions
- exit date/reason
- post-exit continuation return (diagnostic-only)
- maximum favourable excursion (diagnostic-only)
- whether a later observable repeat/strength signal occurred before/after exit
- capital freed after exit and where it was subsequently routed if traceable

Required machine-readable output:

DATA/derived/job3_rescue_20260924/portfolio_conversion_leader_attribution_2019_2024_2025.csv

Required report:

RESULTS/JOB3_RESCUE_PORTFOLIO_CONVERSION_ATTRIBUTION_20260924.md

## P1 — quantify the conversion funnel

For each problem year report BOTH leader-identity counts and capital/opportunity
weighted measures for these stages:

A. ranked too low
B. high-ranked but unfunded
C. funded but undersized
D. stronger leader blocked by weaker existing holding / no replacement
E. repeated strength observed but no add/re-size
F. funded and adequately sized but exited too early
G. correctly funded/sized/held but opportunity still insufficient
H. no material conversion defect

At minimum report:

- leader funded rate
- leader top-decile/top-quartile rank capture
- mean/median leader initial funded fraction
- total leader funded notional / all funded notional
- leader share of portfolio exposure
- leader repeat-signal rate
- leader add-lot rate
- leader median hold duration
- leader median post-exit continuation
- opportunity-weighted lost-return share by stage
- dominant loss stage(s)

Do the same for a same-date non-leader control cohort so the result is not
merely a descriptive leader profile.

## P2 — ranking separability

Using only decision-time fields already materialized in R2, evaluate:

- momentum 10/20
- volatility / efficiency
- volume acceleration 5/20
- trend/follow-through
- drawdown structure
- lane/tier
- revenue confirmation

For each field/family report:
- rank correlation / AUC or equivalent
- top-decile and top-quartile leader enrichment
- 2019/2024/2025 consistency
- control-year consistency
- missingness and PIT status

Then build a small interpretable ConvictionScore v1 from only complementary
decision-time features.

Do not fit directly to year identity.
Do not use realised-return labels inside the score at inference time.

## P3 — pure ranking ablation first

Before changing lifecycle or sizing, hold fixed:

- frozen universe
- frozen Select eligibility
- Entry
- Exit
- G
- liquidity
- current Sizing/Add-Reduce semantics
- execution

Change only capital priority/ranking to ConvictionScore v1.

Run full 2017-2025 stateful YEARLY_RESET NAV and formal 0050 comparison.

Report:
- leader rank capture
- funded capture
- annual return
- 2019/2024/2025 gap-closure ratio
- MDD
- turnover
- control-year damage

## P4 — automatic branch based on attribution

Do not stop after P0-P3.

### If rank improves but leaders remain unfunded
Build OpportunityQueue / ReplacementEngine:
- new stronger candidate may replace weakest eligible holding
- bounded replacement margin
- next-observable-open execution
- shared cash
- G cap
- per-code cap
- no leverage

### If leaders are funded but undersized
Reopen existing Sizing/Add-Reduce:
- conviction-proportional initial size
- rank-weighted size
- repeat-confirmation add
- conviction-delta add
- same-code stacking under existing capital constraints

### If leaders are funded/sized but exit too early
Build winner lifecycle:
- observable trend-strength hold extension
- repeat-confirmation extension
- trailing/trend-failure exit
- strong-winner extension + weak-failure release

### If multiple stages are material
Build the minimum integrated stack in causal order:
ConvictionScore -> Replacement -> Sizing/Add -> Winner Lifecycle

Every added layer requires ablation.

## P5 — rescue witness search continues

For every serious candidate, update:
DATA/derived/job3_rescue_20260924/rescue_candidate_registry.csv

A RESCUE_WITNESS remains:
same year-agnostic PIT-safe executable logic across 2017-2025, with target-year
return >= formal 0050 Total Return.

Targets:
- 2019 >= 36.1301%
- 2024 >= 49.2776%
- 2025 >= 38.0523%

Do not terminalize because a candidate is non-promotable or harms control years.
That damage is useful later conditionality evidence.

## Continue behavior

This is an in-scope delta for the SAME existing RUNNING ROADMAP_JOB.
Do not preflight a new task.
Do not create a new outer lock.
Consume this delta on resume and proceed through P0-P5 autonomously.

Do not stop at attribution/separability reporting.
Continue into the causally indicated executable architecture and rescue-witness
testing.

Do not start Job4.
Do not inspect 2026.
