# Job4 Pre-Execution Integration — 2026-09-27

task_id: JOB4-PREFLIGHT-G-SEMANTIC-INTEGRATED-ROADMAP-JOB-20260927
status: COMPLETE

## Decision

**PRE-EXECUTION FINALIST: `FRONT_MIDDLE_BACK + CURRENT_G`.** This is a research finalist, not a Freeze or production promotion. Job4.5, Job5, Job6, Freeze, and 2026 outcomes remain unauthorized.

No source/PIT-admissible G challenger displaced the incumbent. The source rescues improve the evidence map: P2.4 SLOOS now has a task-local 2017-2025 first-release panel, and FINRA margin debt has an official 2017-2025 sidecar with a conservative availability clock. Neither result changes an incumbent weight. CAPE, AAII, full Taiwan breadth, and the older P2.1 archive remain explicit gaps.

The finalist produced 25.22% mean return and 3.60% mean 0050 excess for 2018-2025. Excluding 2020, mean excess was 1.18%. Its 2022 return was -3.98%, 2022 MDD -9.98%, and full-window worst annual MDD -23.86%. This preserves the Job3 alpha finding but also preserves the downside and cost objections.

## G semantic completeness

- Fast/current deterioration is represented by credit, funding, broad financial conditions, Taiwan liquidity/deleveraging, and a breadth architecture. Only P2.3 has full 2017-2025 operational coverage under the strict matrix rule; several exact sensors have partial intervals.
- P1.7-P1.14 are semantically present but data-inactive. They are not counted as live breadth evidence.
- Structural vulnerability is largely incomplete. P7.5 is active, while Taiwan valuation, ERP, speculation, crowding, and funding-mismatch slots are mostly inactive or semantically broken.
- Defensive/offensive rotation, US CAPE, FINRA margin debt, and AAII are separately named gaps/sidecars. They do not inherit old sensor identities or weights.
- CAPE is not used as an automatic G brake. No structural-vulnerability gating rule was promoted.

Canonical rows: `22` in `g_semantic_completeness_matrix.csv`.

## Source and PIT rescue

- [Federal Reserve SLOOS DDP](https://www.federalreserve.gov/datadownload/Choose.aspx?rel=SLOOS): existing ALFRED initial-release bytes were reused, not reacquired. The two incumbent components were averaged and mapped from actual release date to the first same-or-later Taiwan decision date. This repairs the evidence panel without creating a duplicate P2.4 or changing a weight.
- [FINRA margin statistics](https://www.finra.org/rules-guidance/key-topics/margin-accounts/margin-statistics): official monthly workbook captured. Values are in USD millions. The filtered panel is 2017-2025 only; availability is conservatively set to the 21st of the following month. February 2010 aggregation changes and post-2021 reporting-method changes are recorded. It remains a sidecar.
- [Yale Shiller data](https://www.econ.yale.edu/~shiller/data.htm): the primary page establishes monthly CAPE lineage, but current runtime could not retrieve the raw workbook and historical vintages/available-at are unproven. It remains source-identified, PIT-unproven.
- [FRED/ICE HY OAS](https://fred.stlouisfed.org/series/BAMLH0A0HYM2): current evidence covers only 2024-08-21 through 2025-12-31. The official page states that only three years remain starting April 2026. No duplicate P2.1 was created and no full-history claim was made.
- [AAII official historical page](https://www.aaii.com/sentimentsurvey/sent_results): the page was validated, but a complete free 2017-2025 chain was not established. Exact AAII stays inactive; no proxy inherits its identity.

## Benchmark-capture root cause

The bridge is exact and non-double-counted: `0050 - NO_G_BASE`, plus `NO_G_BASE - CURRENT_BASE`, minus the exact Shapley contribution of FRONT, MIDDLE, and BACK. The first term is intentionally not split further because the portfolio-level universe → selector → target-allocation join does not exist. A guessed split would be false precision.

| Year | FMB | 0050 | Gap pp | Outer G pp | Universe/selector/target unresolved pp | FRONT pp | MIDDLE pp | BACK pp |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2019 | 18.71% | 36.13% | 17.42 | 8.93 | 9.57 | -0.28 | -0.37 | -0.43 |
| 2024 | 16.34% | 49.28% | 32.94 | 1.05 | 32.92 | -0.25 | -0.51 | -0.27 |
| 2025 | 7.72% | 38.05% | 30.33 | 2.74 | 29.59 | -0.73 | -0.82 | -0.44 |

Positive component values widen the benchmark gap; negative values close it. Cost is excluded from this zero-cost bridge and retained as a diagnostic only.

## G incumbent and bounded diagnostics

| Candidate | Mean return | Mean excess | Excess ex-2020 | 2022 return | Worst MDD | Gross utilization | Finalist eligible |
|---|---:|---:|---:|---:|---:|---:|---|
| CURRENT | 25.22% | 3.60% | 1.18% | -3.98% | -23.86% | 72.66% | True |
| RELAX_005 | 25.84% | 4.22% | 1.67% | -4.11% | -24.65% | 76.33% | False |
| RELAX_010 | 26.45% | 4.83% | 2.15% | -4.24% | -25.43% | 80.00% | False |
| NO_G_CAP_UPPER_BOUND | 27.41% | 5.79% | 3.42% | -12.83% | -32.50% | 98.93% | False |

`RELAX_005`, `RELAX_010`, and `NO_G_CAP_UPPER_BOUND` are transforms of the incumbent ledger, not source-rescued G models. They bound false-brake opportunity but cannot be promoted. The mean matched G×FMB interaction was 0.86 pp; the full year-by-year 2×2 matrix is preserved.

## Integration and robustness

- The full Job3 2^3 cube is reused and decomposed with exact three-factor Shapley values. The matched G×FMB 2×2 adds the previously missing exposure interaction.
- All candidates use one year-agnostic rule, YEARLY_RESET, next-observable-open execution, shared cash, and 2017-2025 inputs only.
- 2022 downside, strongest-year exclusion, exclusion of 2019/2024/2025, adjacent FRONT parameter evidence, utilization, effective holdings, turnover, and cost sensitivity are preserved in the machine matrices.
- At 5/10/25 bps, FMB mean 0050 excess is 1.62%, -0.33%, and -5.98%. No execution policy is optimized here.
- No Add/Reduce, hysteresis, batching, no-trade scheduling, target-delta threshold, liquidity-priority, or action-budget logic was introduced.

## Unresolved risk and readiness

Formal PIT/source certification remains blocked by the market/benchmark proxy package, inactive breadth, incomplete HY OAS archive, and non-vintage CAPE/AAII evidence. The large 2019/2024/2025 benchmark gaps remain real. The 2022 downside and 10/25-bps cost sensitivity prevent a production claim. Jev was unavailable; every required lifecycle checkpoint records a deterministic fallback and no Jev truth or authorization is claimed.

## Terminal state

`JOB4_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5`

jev_checkpoint_manifest: DATA/derived/job4_preexecution_integration_20260927/jev_lifecycle_checkpoints.json

Job4 is COMPLETE. `FRONT_MIDDLE_BACK + CURRENT_G` is the single pre-execution finalist. It is `PIT_PROXY_RESEARCH_ONLY`, `NOT_FROZEN`, and requires a separate user decision before any Job4.5 READY or execution.
