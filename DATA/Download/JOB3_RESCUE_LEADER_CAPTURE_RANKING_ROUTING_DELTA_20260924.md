# Job3 Rescue — leader capture, ranking, capital routing, sizing and lifecycle delta

status: USER_AUTHORIZED_IN_SCOPE_DELTA
task_id: JOB3-RESCUE-ENVELOPE-ARCHITECTURE-20260924
mainline_job: JOB3
execution_scope: SAME_EXISTING_ROADMAP_JOB_RUNNING_LOCK
uses_2026_outcomes: false

## Purpose

R0 now establishes substantial stateful hindsight-only opportunity-set headroom
inside the frozen opportunity universe for all three primary problem years:

- 2019: +1,241.18%
- 2024: +4,342.55%
- 2025: +8,821.18%

These oracle figures are diagnostic only and must never be treated as strategy
performance. Their implication is narrower and important:

The frozen opportunity universe is not the irreducible blocker in 2019/2024/2025.

Therefore the immediate Job3 Rescue priority is no longer broad universe
expansion. First identify and repair the decision-time mechanisms that fail to
convert existing opportunity into funded, concentrated, persistent winner
exposure.

## Supersession / clarification of prior repeat-signal delta

The prior same-code stacking delta must NOT be interpreted as creating a new
capability that the project architecture previously forbade.

Existing architecture already assigns add/reduce and sizing ownership to Job2
capital/sizing/portfolio logic. However the frozen Job2 package did not promote
causal/repeat-signal stacking into a deterministic live rule.

Correct interpretation for this Rescue Job:

- Add/Reduce/Sizing are existing architectural capabilities.
- Same-code repeat/add research is REOPENED and expanded as part of Job3 Rescue.
- The research question is whether decision-time repeat strength / conviction
  should alter target size or create add lots under the existing shared-cash,
  G-cap, per-code-cap and stateful-NAV invariants.

Do not describe this as first-time authorization.

## Mandatory research order

### L0 — complete the valid stateful oracle / reachable-envelope record

Retain the constrained stateful oracle only as a diagnostic upper bound.

The oracle must preserve:
- one shared portfolio cash balance;
- actual capital occupancy;
- global G cap;
- no leverage;
- next-observable-open fills;
- bounded per-code concentration;
- stateful lot accounting;
- no duplicated full-capital base per overlapping identity.

Same-code repeat identities MAY be stacked only through additional lots/target
weight using the same cash/G/per-code constraints.

Persist non-stacking and add/reduce-capable oracle decompositions separately,
but do not delay the leader-capture work once the accounting is valid.

### L1 — Leader Capture Funnel for 2025 first, then 2019 and 2024

For each realized leader cohort, trace:

UNIVERSE
-> SIGNAL
-> SELECT
-> LIQUIDITY
-> RANK / SCORE
-> FUNDED
-> INITIAL SIZE
-> REPLACED / DISPLACED
-> REPEAT / ADD
-> HOLD
-> EXIT
-> POST-EXIT CONTINUATION (diagnostic only)

2025 is highest priority because frozen +6.02% versus formal 0050 +38.05%
coexists with an extremely large oracle envelope.

Required outputs:
- RESULTS/JOB3_RESCUE_2025_LEADER_CAPTURE_FUNNEL_20260924.md
- DATA/derived/job3_rescue_20260924/leader_capture_2025_funnel.csv
- analogous lighter-but-complete 2019 and 2024 funnel tables after 2025

Required loss-stage attribution:
A. missing/no signal
B. rejected by Select
C. low rank / low allocation priority
D. unfunded because capital occupied
E. funded but undersized
F. exited too early
G. repeat/add opportunity ignored
H. correctly held but insufficient opportunity

For each stage quantify:
- leader count;
- share of realized leader opportunity;
- approximate oracle opportunity cost;
- module/rule owner;
- decision-time repairability.

### L2 — Oracle separability / decision-time winner signature

Do NOT derive a live rule from future returns.

Use realized winner labels only to ask whether eventual winners were separable
at the decision timestamp using already-observable features.

At minimum compare winner vs non-winner distributions and rank separation for:
- RS20 / RS60 / RS120;
- stock-vs-industry relative strength;
- industry leadership / breadth;
- breakout / distance-to-high;
- trend persistence and acceleration;
- volume acceleration / confirmation;
- volatility efficiency / trend quality;
- MOPS revenue level / YoY / acceleration / persistence;
- signal freshness / repeat density;
- cross-lane agreement;
- current lane/tier/strength state;
- decision-time G as context only, not a state-specific downstream branch.

Required diagnostics:
- AUC/rank-lift or equivalent non-parametric separability;
- top-decile/top-quartile enrichment of leader labels;
- stability across 2019/2024/2025 and control years;
- PIT/availability status per feature;
- explicit rejection of features that separate only one target year.

Only decision-time fields may enter subsequent candidate builders.

### L3 — AlphaScore / ConvictionScore first

If L1 shows C/D/E/F/G dominate or L2 shows usable separation, build a
research-only AlphaScore / ConvictionScore layer.

Prefer rank/percentile/continuous scoring to brittle hard thresholds.

At minimum test:
- single-family score baselines;
- small interpretable multi-family score;
- score neighbourhood / weight perturbation;
- 2017-2025 identical logic;
- no year/date feature;
- no future labels in the live score.

Before adding more architecture, test whether AlphaScore alone:
- moves realized leaders into top-decile/top-quartile funding priority;
- improves target-year gap closure;
- preserves or quantifies control-year damage.

### L4 — Capital Routing / ReplacementEngine

If strong candidates are present but underfunded/displaced, build a stateful
OpportunityQueue / ReplacementEngine.

Minimum logic family:
- current holdings keep decision-time ConvictionScore snapshots;
- new candidate receives current ConvictionScore;
- replacement is allowed only when new score exceeds weakest held score by a
  bounded replacement margin;
- sell/reduce weakest eligible holding at next observable open;
- fund the stronger candidate from released capital;
- preserve shared cash, G cap, per-code cap, no leverage and lot auditability.

Test bounded replacement margins and top-N/priority variants.
Do not brute-force large grids.

### L5 — Sizing / existing Add-Reduce research

If leaders are funded but too small, or repeat confirmation is informative,
reopen the existing Sizing/Add-Reduce research capability.

At minimum test:
- conviction-proportional initial sizing;
- bounded rank-weighted sizing;
- second-confirmation add;
- Nth-repeat add within bounded decision-time window;
- add proportional to positive ConvictionScore delta;
- add only when the same-code signal strengthens relative to current position;
- replacement + add interaction.

Every add lot:
- uses same portfolio cash;
- executes next observable open;
- respects global G cap;
- respects per-code ceiling;
- is separately auditable.

### L6 — Winner lifecycle

If funded leaders are exited too early, build observable winner extension.

Candidate families:
- hold extension while RS/trend remains strong;
- breakout/trailing structure;
- observable trend failure exit;
- repeat-confirmation extension;
- strong-winner extension plus weak-failure early release;
- re-entry only on renewed observable confirmation.

Future MFE and post-exit return are diagnostics only and may not enter the live
rule.

### L7 — Integrated rescue stack

Combine only causally supported pieces in this order:

AlphaScore
-> capital routing/replacement
-> conviction sizing / repeat add
-> winner extension
-> weak-failure release

Every added layer requires ablation.

Do not assume all layers are needed.

## 2025 semiconductor/electronics sanity requirement

Because 2025 was a strong bull / semiconductor-electronics leadership year,
produce an explicit sanity audit without hard-coding "AI" as a future-known
theme.

Using dated industry taxonomy and decision-time market features, answer:
- were semiconductor/electronics leaders present in the frozen universe?
- did they generate signals?
- were they rejected, low-ranked, unfunded, undersized or exited early?
- did industry RS/breadth identify leadership while it was observable?
- did stock RS/breakout/volume/revenue confirmation distinguish leaders?
- did existing Select penalize already-strong winners?
- did equal allocation dilute leader exposure?
- did the model fail to add as conviction strengthened?

This audit is mandatory even if a rescue witness is found early.

## Source acquisition priority

Do NOT acquire new external source families until:
1. leader funnel is complete;
2. separability using current decision-time data is measured;
3. current-source AlphaScore / routing / lifecycle candidates are tested.

Only if current observable features cannot separate or route winners adequately
may the task acquire additional official/public PIT-safe sources under the
existing Rescue authority.

## Rescue witness and stopping rule

Continue until:
- 2019 has at least one executable year-agnostic candidate >= formal 0050;
- 2024 has at least one executable year-agnostic candidate >= formal 0050;
- 2025 has at least one executable year-agnostic candidate >= formal 0050;

OR every authorized ranking/routing/sizing/lifecycle/source/architecture path is
exhausted with quantified reachable-envelope and separability evidence.

A witness may damage control years. Preserve that damage as evidence.

Do NOT transition to Job4 here.

## Continue behavior

This is an in-scope delta for the existing RUNNING ROADMAP_JOB.
Do not acquire a new outer lock and do not run a new preflight.
Resume from the current executor checkpoint, consume this delta, and continue
autonomously through L0-L7.

Do not stop after funnel/separability reporting. Proceed to executable candidate
construction, stateful NAV, formal 0050 comparison, rescue-witness evaluation,
and the remaining target years.
