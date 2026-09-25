# Job4 G-Conditioned Optimization — One-Shot Execution Plan

> For agentic workers: use repository-local research/data/optimize/validation
> procedures and an inline coordinator. Do not create a second controller,
> daemon, persistent agent tier, or per-candidate outer task/lock.

Status: `CANONICAL_ACTIVATION_PLAN`

Task: `JOB4-G-CONDITIONED-RECURSIVE-OPTIMIZATION-20260925`

Scope: `ROADMAP_JOB`; `uses_2026_outcomes: false`

## Goal and starting state

Evaluate whether decision-time conditioning on frozen G adds robust incremental
portfolio value. This is not a claim that Job3 reached 0050 or that conditioning
will work. The frozen starting composition is `COMPOSITION_027` +
`LIGHT_SWITCH_015` + `EQUAL_SCORE_BASELINE` + `UNCAPPED_EQUAL_M_BASELINE` +
`OBSERVABLE_10D` + `FIRST_TRADABLE_OPEN_FORCED_EXIT`.

G engine/sensors/thresholds/caps/source rules and Recovery Wave2 boundary are
fixed. Ret20 and T86 remain controls only. Job1/Job2 frozen history and Job3
terminal reports remain immutable. Freeze, Job5, 2026 outcomes, paid sources,
and trust-policy relaxation are not authorized.

## One outer lifecycle

After exact-SHA activation CI, publish matching READY input/state, run normal
preflight once, acquire one `ROADMAP_JOB` lock, and continuously execute:

1. `FOUNDATION`
2. `ROUND1_MODULES`
3. `ROUND2_INTERACTIONS`
4. `ROUND3_VALIDATION`
5. `FINAL_PACKAGE`

Each family/round record is an internal evidence checkpoint. Failed candidates
or blocked source-qualified paths do not stop the Job while an authorized path
remains. This is a finite two-round budget, not exhaustive proof.

## Foundation before outcome inspection

- Reconcile frozen identities, G ledger, code/version/source hashes, annual NAV
  and 0050 convention from exact manifests; never glob superseded artifacts.
- Verify event ordering, one shared cash pool, no duplicate full capital, no
  later-day exit proceeds funding earlier opens, locked first-tradable-open
  treatment, YEARLY_RESET eligibility and year-end mark-to-market.
- Distinguish initial `UNCAPPED_EQUAL_M` sizing from add/replacement caps. Do
  not falsely assert a universal 10% initial code cap.
- Audit 0050 total-return versus strategy price/corporate-action/dividend basis.
  If an accounting defect is real, version it and replay all compared streams;
  otherwise label the precise qualification.
- Complete the due scoped architecture review, limited to G-conditioned module
  interfaces. Before outcomes, predeclare G-state support threshold and shared
  fallback using unique state decision dates/codes, not overlapping lot count.
- Prove no-op conditioning reproduces baseline; future-G mutation cannot change
  earlier actions; missing G is conservative; outcome columns are rejected.

Decision-time G interface: entry sees only the latest prior observable G and
uses no earlier than next observable tradable open. Held lifecycle may see later
observable G but cannot rewrite prior entry. G deterioration cannot expand risk;
RED with zero cap cannot enter.

## Round 1 — bounded module families

Each center rule has paired `GLOBAL`, `G_CONDITIONED`, and no-op controls. Use
the same 2017–2025 rule; year/date identity is never a feature. Predeclare one
economical center plus at most two adjacent variants before each family; retain
at most two meaningful survivors per family.

| Family | Isolation requirement |
| --- | --- |
| Select/ranking | Separate eligibility from ranking/allocation and never expand universe by hindsight. |
| Entry | Hold identities/exits and capital semantics fixed where possible; quantify missed moves. |
| Profit/Exit | Test winner extension and weak-failure release separately before coupling. |
| Allocation/Sizing/Add-Reduce | Separate priority, initial size and repeat/add effects; preserve shared cash/caps. |
| Crash/Recovery | Keep G/Crash sources and Wave2 fixed; exact PIT-blocked path, no proxy. |
| Portfolio/Execution | Separate alpha from timing, action count, cost and cap changes. |

## Round 2 — causal interactions

Only combine Round-1 survivors in dependency order. Each pair uses frozen/frozen,
A-only, B-only and A+B; report marginal A/B, total, and interaction residual by
year. Priority pairs are ranking×allocation/sizing, lifecycle×add/reduce,
entry×exit, crash/recovery×re-entry, and execution/liquidity×deployment. Skip
a pair without standalone evidence unless a predeclared falsifiable
interaction-only hypothesis exists. At most three finalists and one bounded
refinement; every serious finalist is compared to same-module GLOBAL use.

## Round 3 — validation only

No new alpha families. Run full yearly-reset 2017–2025 NAV; expanding chronology
(2018–2020 training then 2021 validation, expanding to 2025) with overlapping
outcome purge; leave-one-year-out; separate 2019/2024/2025 exclusion; adjacent
parameter/G-transition sensitivity; unique-date/code/state/lane concentration;
turnover/utilization/leader capital/MDD/locked exposure; and separately labeled
cost/action-feasibility stress. This is reuse-aware robustness, not untouched OOS.
Adversarial review covers PIT/time joins, accounting, candidate selection, folds,
module boundaries, cap claims and benchmark comparability.

## Decision and deliverables

Pre-results acceptance is robust realizable return, not a target-year fit. A
candidate cannot win solely for 2019/2024/2025, a single point, sparse support,
or lower MDD purchased with material return loss. Preserve material trade-offs;
annual floor failure is reported rather than fitted away.

Write `DATA/derived/job4_20260925/` with preregistration, input/baseline
manifests, candidate/rejection registries, state support, yearly KPIs,
conditional/global/interaction/robustness/execution/PIT/final verification.
Write `RESULTS/JOB4_FINAL_DECISION_PACKAGE_20260925.md` with exactly one:

- `JOB4_COMPLETE__RECOMMENDED_CANDIDATE__AWAITING_USER_FREEZE`
- `JOB4_COMPLETE__TRADEOFF_CANDIDATES__AWAITING_USER_DECISION`
- `JOB4_COMPLETE__NO_ROBUST_IMPROVEMENT__BASELINE_RETAINED`
- `JOB4_BLOCKED__ALL_REMAINING_IN_SCOPE_PATHS_REQUIRE_EXTERNAL_EVIDENCE`

Use `tools/finalize_dispatch.ps1`; only an exact successful main governance CI
then ACKs the outer lock. Final Freeze and Job5 are user-only decisions.
