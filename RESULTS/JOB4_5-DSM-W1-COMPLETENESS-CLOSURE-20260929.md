# Job4.5 DSM W1 dispatch completeness — Audit → Repair → Verification

task_id: JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929
status: VERIFIED_CLOSED; W1.5 dependency released, not a terminal Job decision
uses_2026_outcomes: false

## Closure

Original dispatch coverage: 15 material rows; 12 COMPLETE and 3 VERIFIED_INFEASIBLE. No material PARTIAL/MISINTERPRETED/OMITTED row remains unclosed. Full original intent, exact pointers, repair, tested cells and evidence are in `DATA/derived/job45_dsm_reopen_20260929/w1_coverage.json`; prioritized gaps are in `w1_missing_condition_registry.json`.
Candidate closure: **17** full 2017–2025 verified replays, **3** exact Action10 lifecycle rejections. All completed cells use fixed V4 scored SHA `dd8b1194b038d9bb449fa0236936ef9403795db0d46ae8cec6d5e2f0fe8d2f6e`, engine SHA `b6372777496da54ff6b8dfe48c24611252d34d26098b731eefa4f6fb6b193bae`, 10 bps and no 2026. Focused regression suite: 46 tests passed. Two duplicate interrupted partial replays are preserved and excluded in `w1_duplicate_partial_dispositions.json`.

## Base K curve — slots are admissions, not an Action10 holdings ceiling

| Base K | Wealth x | Geometric annual | Worst annual MDD | Max total daily actions |
|---:|---:|---:|---:|---:|
| 1 | 70.838978 | 60.5409% | -59.66% | 2 |
| 2 | 14.414176 | 34.5100% | -48.16% | 4 |
| 3 | 21.933903 | 40.9331% | -39.83% | 5 |
| 4 | 13.893363 | 33.9611% | -34.55% | 7 |
| 5 | 7.629742 | 25.3305% | -38.74% | 8 |
| 6 | 12.050161 | 31.8592% | -33.67% | 10 |
| 7 | 19.428684 | 39.0466% | -30.88% | 10 |
| 8 | 14.180020 | 34.2654% | -29.76% | 10 |
| 9 | 13.016025 | 32.9937% | -30.69% | 10 |
| 10 | 12.180913 | 32.0174% | -31.69% | 10 |

The K curve is non-monotone. The prior blanket K8/K10 rejection was overbroad: cap-first reduces exposure sufficiently using at most ten total orders and keeps inherited G/RED/lifecycle invariants. It does not cap holdings at ten or exempt mandatory orders.

## Corrective and expansion cells

| Candidate | Disposition |
|---|---|
| DSM_K1_HOLD_DROP05 | 51.021987x, guard PASS |
| DSM_K1_HOLD_DROP20 | 70.850509x, guard PASS |
| DSM_K3_POWER125 | 24.043219x, guard PASS |
| DSM_K5_POWER125 | 7.491630x, guard PASS |
| DSM_K1_RUN1_ENTRYFIRST | 70.838978x, guard PASS |
| DSM_K3_RUN1_ENTRYFIRST | 21.943413x, guard PASS |
| DSM_K5_RUN1_ENTRYFIRST | 7.625337x, guard PASS |
| DSM_K5_EXP12_CAPFIRST_V2 | STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: mandatory lifecycle actions exceed daily limit |
| DSM_K8_EXP15_CAPFIRST_V2 | STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: mandatory lifecycle actions exceed daily limit |
| DSM_K10_EXP15_CAPFIRST_V2 | STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: mandatory lifecycle actions exceed daily limit |

The three expansion cells reached an inherited mandatory lifecycle day requiring more than ten actions; their named `REJECTED_ACTION10_G_CONTRACTION` wrapper must be read with the precise rejection reason, not as proof that holdings above ten are intrinsically illegal. No return ranking is assigned to incomplete expansion replays.

## Activation, Run1 fidelity, concentration and idle cash

- The prior 14-entry/one-replacement statement was a 2022 slice. Full-chain K1 has 63 dynamic entries, six replacement pairs (five STRONG overrides, one margin-tested) and zero dynamic weak exits. State decisions and funded orders remain distinguished.
- The opt-in Run1 entry-first/positive-repeat repair replayed K1/K3/K5; all three remain at zero funded WEAK events in the fixed-V4 selected cells. Exact D72 D5/tightened-D3, BALANCED_ADDON and identity-lot exits are not claimed: exact source/engine conditions are missing. D58/D62/D63/D73/D74 regression lessons are not promoted as live rules.
- K1 70.838978x drops to 11.006x when its strongest 2021 factor is omitted (34.96% geometric over eight years); the 50% aspiration is not strongest-year robust. Top-code positive gross P&L shares for 2021/2024/2025 are 64.94/77.23/61.90%, from codes 2609/8937/2344. These winners also appear in K3/K5. Removing a code's ex-post P&L while retaining its capital path would not be a valid replay or causal code-exclusion; code shares are explicitly attribution diagnostics only. No PIT sector taxonomy is available, so no industry-cluster exclusion is invented.
- Actual-cash reconciliation fixed K1's 611 historical bucket-mismatch days (max 79,159 NTD). Reconciled K1 mean fractions: G-required 24.4747%, opportunity-required 10.3373%, avoidable 0.1989%; max residual under 2.4e-10 NTD. Economics/NAV were not changed by the classification repair.

W1 closes coverage, not strategy selection. W1.5 must attribute weak-year causes before any W2 G tuning. Fixed V4 remains canonical research baseline; all DSM findings remain PIT-proxy research, not Freeze or production.
