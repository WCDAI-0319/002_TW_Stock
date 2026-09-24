# Job3 Rescue: exhaustive reachable-envelope result

Task: `JOB3-RESCUE-ENVELOPE-ARCHITECTURE-20260924`

Terminal dispatch status: `COMPLETE`

Status: `EXHAUSTIVE_REACHABLE_ENVELOPE_NO_DURABLE_RESCUE_WITNESS`.

This closes the active Job3 Rescue envelope without changing the frozen model,
without opening Job4, and without reading 2026 outcomes. Every executable
candidate used the 2017-2025 stateful yearly-reset NAV convention: NT$1m each
calendar year, frozen entry/exits unless the named bounded lifecycle branch
changed them, frozen `LIGHT_SWITCH_015` G, OBS10, same cash pool, no leverage,
per-code cap, and lot-level accounting. The complete machine-readable annual
registry (including 2020-2023 controls) is
`DATA/derived/job3_rescue_20260924/rescue_candidate_registry_20260925.csv`.

## Witness result

| Problem year | Formal 0050 total return | Best reachable candidate | Strategy return | Formal gap |
| --- | ---: | --- | ---: | ---: |
| 2019 | 36.1301% | `RET20_X_REVENUE_STRONG` | 15.7904% | -20.3397 pp |
| 2024 | 49.2776% | `RET20_LIFECYCLE_PLUS_5` | 25.8825% | -23.3951 pp |
| 2025 | 38.0523% | `RET20_X_ALLOCATION_034_X_REVENUE_STRONG` | 12.0742% | -25.9781 pp |

No target reaches formal 0050. Accordingly there is no `RESCUE_WITNESS`, no
revised integrated baseline, and no promotion or Freeze recommendation.

## Causal findings and exhausted paths

- Reachability is not an opportunity-set blocker. The constrained,
  hindsight-only stateful oracle is 1,241.18% (2019), 4,342.55% (2024), and
  8,821.18% (2025); it is diagnostic-only and never entered a decision rule.
  The existing leader audits also show frozen signal carriers in all three
  years, so universe expansion was not prioritized.
- Pure decision-time `ret20` ranking is positive but insufficient: 14.8561%,
  23.1541%, and 7.8057% in 2019/2024/2025. Allocation-034 alone is 14.9976%,
  22.2081%, and 7.3957%; their interaction is 14.9357%, 23.2198%, and 9.3072%.
  The pre-registered weak/center/strong ret20 tilts also remain well below the
  witnesses. The registry records the full annual and control-year effects.
- Portfolio conversion confirms that ranking does not solve the funding
  bottleneck. Under the strongest revenue overlay, audited top-decile leaders
  have funded rates of 46.50% / 53.83% / 60.39% and mean initial funded
  fractions of 0.1475% / 0.1530% / 0.2236% (2019/2024/2025). This remains a
  shared portfolio cash pool, not independent capital for overlapping
  identities.
- Add/Reduce was reopened under its existing legal same-code, next-observable
  open semantics. Ret20-gated repeat-add fractions 25%, 50%, and 100% executed
  only 86, 85, and 84 adds respectively and were flat-to-negative versus pure
  ret20; this route does not repair leader exposure.
- The `OpportunityQueue / ReplacementEngine` was implemented and replayed at
  10%, 25%, and 50% priority margins. It generated 1,021/667/334 replacement
  entries in 2019 and substantial additional turnover, while worsening or
  failing to improve the target-year return profile. The route is rejected as
  churn/deleveraging under the same G and per-code caps.
- Winner lifecycle extensions of +5/+10/+20 observable sessions were tested.
  The best point is +5: 15.3019%, 25.8825%, 9.6523%; +10 is 15.3216%,
  24.9253%, 9.0684%; +20 decays to 15.2963%, 24.3443%, 7.8857%. The bounded
  neighbourhood is not a durable witness.
- Current-source Conviction v2 was falsified progressively. `ret20+ret10`,
  `ret20+ret10+vol20`, and full ret20/ret10/vol20/volume formulations produce
  14.8167/22.9657/7.7412, 14.8033/22.2889/7.4976, and
  14.7558/22.3474/7.3889 percent respectively.
- The certified MOPS revenue reconstruction was then overlaid on ret20 with
  weak/center/strong decision-time multipliers. The strongest is
  15.7904%/25.1562%/9.8835%; adding Allocation-034 yields
  15.7718%/25.7750%/12.0742%. These monotonic local improvements still leave
  20.34--25.98 pp target gaps, and do not justify more parameter search.
- A free official TWSE T86 historical schema probe succeeded for representative
  2019, 2024, and 2025 sessions, but its project trust gate remains
  `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE` / `HISTORICAL_FAIL`. The 2026 seal
  forbids the forward observation required to lift that gate in this task, so
  no T86-fed historical candidate was lawful. The exact evidence and boundary
  are in `t86_source_gate_20260925.json`; the paid e-shop route was not used.

Every listed stateful NAV manifest reports passed open-cap invariants; the
registry retains MDD, utilization, turnover, and yearly controls. The best
three-factor 2025 candidate has MDD -17.0766%, utilization 78.0649%, turnover
NT$25.435m, and zero cap-shortfall sessions, so the failure is return
insufficiency rather than an accounting/cap violation.

## Terminal conclusion

The authorized ranking, allocation, lawful add/reduce, replacement routing,
bounded lifecycle, current-source Conviction v2, certified revenue overlay,
and reachable official-source paths have been exhausted within the frozen Job3
envelope. Remaining hypotheses require either a separately authorized
forward-PIT source-capture gate or G-conditioned downstream specialization;
the latter is explicitly Job4-owned and was not started. The frozen baseline
remains the current model truth pending a future user decision.

## Verification

Focused regression tests for the stateful NAV engine, ret20 ranking, legal
adds, replacement engine, lifecycle, Conviction v2, revenue overlay, and
candidate registry pass (25 tests). `repository_ownership_audit.py .` passes,
the terminal current-status token validates, and every evaluated NAV reports
passed cap invariants. A repository-wide `unittest discover` run executed 473
tests but has eight pre-existing failures outside this Rescue delta: three
historical-reconstruction expectation mismatches, two active-contract schema
expectations already absent before this terminal status-only update, and three
modules whose `pytest` dependency is not installed in the bundled runtime.
