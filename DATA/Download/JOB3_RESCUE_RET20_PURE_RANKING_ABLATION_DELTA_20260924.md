# Job3 Rescue — ret20 pure-ranking ablation and interaction delta

status: USER_AUTHORIZED_IN_SCOPE_DELTA
task_id: JOB3-RESCUE-ENVELOPE-ARCHITECTURE-20260924
mainline_job: JOB3
execution_scope: SAME_EXISTING_ROADMAP_JOB_RUNNING_LOCK
uses_2026_outcomes: false

## Established evidence

R2 separability is complete across 2018-2025.

Current-source decision-time feature evidence:
- ret20 is the strongest current-source separator;
- 2019 top-decile leader enrichment for ret20 is 1.80x;
- ret10 and volatility quality are also positively separating;
- volume acceleration is weaker but usable as a secondary input.

This clears the causal gate for a PIT-safe decision-time ConvictionScore/ranking
candidate.

## A0 — mandatory pure-ranking ablation first

Do NOT begin with ret20 combined with Allocation-034 only.

Construct a pure-ranking candidate in which:
- frozen universe remains unchanged;
- frozen Select eligibility remains unchanged;
- Entry remains unchanged;
- Exit remains unchanged;
- G / LIGHT_SWITCH_015 remains unchanged;
- OBSERVABLE_10D remains unchanged;
- current frozen sizing/add-reduce semantics remain unchanged;
- execution remains unchanged;
- the only changed behavior is candidate capital priority/ranking based on
  cross-sectional decision-time ret20 percentile/rank.

The ranking must be:
- computed cross-sectionally using only candidates available at that decision
  timestamp;
- continuous/rank-based rather than a hard future-derived winner threshold;
- identical across 2017-2025;
- PIT-safe and 2026-sealed.

Candidate id:
RET20_PRIORITY_ONLY_V1

## A1 — stateful full-stack evaluation

Run identical 2017-2025 YEARLY_RESET portfolio NAV.

Required annual outputs:
- strategy return / year-end wealth;
- formal 0050 return and excess;
- gap closure for 2019 / 2024 / 2025;
- MDD;
- utilization / idle cash;
- turnover;
- forced exits / locked exposure;
- all cap invariants.

Required leader-conversion outputs for 2019 / 2024 / 2025:
- leader top-decile and top-quartile rank capture;
- leader funded rate;
- leader funded-notional share;
- mean/median leader initial funded fraction;
- leader exposure share;
- same-date non-leader comparison.

This candidate MUST be evaluated before any ret20 x Allocation-034 result is
used for causal interpretation.

## A2 — ret20 x Allocation-034

After A0-A1, construct:

RET20_PRIORITY_X_ALLOCATION_034_V1

Hold all other modules fixed.

Run the same 2017-2025 stateful NAV and formal 0050 comparison.

## A3 — decomposition

Use the existing frozen control, Allocation-034-only evidence, ret20-only, and
ret20 x Allocation-034 to compute:

- ret20 marginal effect;
- Allocation-034 marginal effect;
- combined effect;
- interaction residual;

for:
- YEARLY_RESET profit-sum;
- mean year-end wealth;
- 2019 return;
- 2024 return;
- 2025 return;
- MDD;
- turnover;
- leader funded capture.

Do not call a combined gain a ranking gain without this decomposition.

## A4 — bounded ret20 neighbourhood

If ret20 priority is positive, test only a bounded robustness family around its
continuous priority strength / transform, e.g.:
- weak tilt;
- center tilt;
- stronger tilt;

or equivalent percentile-power transforms.

Do not brute-force a wide parameter grid.

Reject exact-point optima lacking neighbouring support.

## A5 — automatic next branch

Do not stop after A0-A4.

### Case 1 — leader rank capture improves materially, but funded capture/NAV does not
Immediately build OpportunityQueue / ReplacementEngine:
- stronger new candidate may displace weakest currently held eligible position;
- bounded score/replacement margin;
- next observable open;
- shared cash;
- G cap;
- per-code cap;
- no leverage.

### Case 2 — funded capture improves but exposure remains too small
Reopen existing Sizing/Add-Reduce:
- conviction-proportional initial sizing;
- rank-weighted sizing;
- repeat-confirmation add;
- conviction-delta add.

### Case 3 — leaders are funded/sized but captured return remains low because of early exits
Proceed directly to Winner Lifecycle:
- observable trend-strength extension;
- repeat-confirmation extension;
- trend-failure / trailing exit;
- strong-winner extension plus weak-failure release.

### Case 4 — ret20 ranking effect is weak or unstable
Build ConvictionScore v2 using only complementary decision-time fields already
shown to separate:
- ret10;
- volatility/trend quality;
- volume acceleration as secondary;
- revenue confirmation;
- lane/tier only if incremental and not merely a repackaging of incumbent Select.

Require ablation for every added family.

## A6 — rescue witness requirement remains active

Continue searching until same-rule 2017-2025 PIT-safe executable candidates
reach:

- 2019 >= 36.1301%
- 2024 >= 49.2776%
- 2025 >= 38.0523%

A witness may harm control years; preserve and quantify that damage.

Update:
DATA/derived/job3_rescue_20260924/rescue_candidate_registry.csv

Do not terminalize solely because ret20 or ret20 x Allocation-034 fails the
global promotion standard.

## Continue behavior

This is an in-scope delta for the SAME existing RUNNING ROADMAP_JOB.

Do not preflight a new task.
Do not create another outer lock.
Resume from the current executor checkpoint and consume all accumulated
in-scope deltas.

Do not stop after the ret20 report. Continue into the causally indicated
Replacement / Sizing-Add / Winner-Lifecycle / ConvictionScore-v2 branch and
rescue-witness testing.

Do not start Job4.
Do not inspect 2026.
