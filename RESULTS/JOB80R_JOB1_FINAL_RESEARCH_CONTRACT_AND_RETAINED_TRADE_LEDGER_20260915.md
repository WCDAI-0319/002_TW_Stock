# JOB80R — Job1 Final Research Contract and Retained Trade Ledger

dispatch_task_id: `JOB80R-JOB1-FINAL-RESEARCH-CONTRACT-AND-RETAINED-TRADE-LEDGER-20260915`
input_blob: `b338af87065d8de5f37e0ef77fae08ede0d2c378`
terminal_status: `COMPLETE`

## Final frozen research contract

| Lane | Tier | Frozen selector | Retained policy | Status |
|---|---|---|---|---|
| Monster50 | Radar | `B_PARENT_REFERENCE` | `M50_TERMINAL_40BD` | Research-only transparent 40BD comparator |
| Monster50 | Core | `B_SOFT_W0.5_S3.50` | `M50_TERMINAL_40BD` | Research-only transparent 40BD comparator |
| Monster50 | High-Precision | `NOT_ASSIGNED` | NA | No uncapped semantic tier is assigned |
| Rapid20 | Radar | `D93_8_PARENT_UNCAPPED` | `D46-MAX-T40-20BD` | Research-only retained D46 comparator |
| Rapid20 | Core | `REFINE_S_R0.450_V2.500_D36_ON` | `D46-MAX-T40-20BD` | Research-only retained D46 comparator |
| Rapid20 | High-Precision | `W_V2.100_R0.750_D36_ON` | `D46-MAX-T40-20BD` | Conviction tier; not a replacement for Radar/Core |

Monster50’s native `>= +50% within 20 sessions` and Rapid20’s native `>= +30% within 10 sessions` labels remain ex-post research context only. They are not live take-profit or holding instructions. The two lineages remain separate: no selector, score, label, objective, policy, or cross-lane resonance rule was merged.

## Reconciliation

- Retained-policy ledger: 515,088 tier-membership trade rows.
- Unique underlying retained-ledger signals: 397,773 lane/date/code keys.
- Unique-signal registry: 492,819 rows, including frozen memberships that do not generate a terminal retained-policy trade because future execution data is unavailable inside the 2017–2025 sealed window.
- All five retained lane/tier contracts are present; sum of frozen metrics trade counts equals 515,088.
- All retained signal, entry, and exit dates are no later than 2025. No null/unknown policy ID was defaulted or converted.
- Monster50 Core membership has zero signals outside its Radar membership. Rapid20 memberships retain exact overlaps; they are not assumed disjoint.
- Every `Profit_Sum` remains `NON_PORTFOLIO_INDEPENDENT_TRADE_SUM`: no cash balance, allocation, sizing, capacity, netting, NAV, compounding, CAGR, or portfolio MDD is reported.

## Frozen retained-policy metrics

| Lane / tier | Trades | Mean return | Win rate | Profit factor | Profit Sum* | p05 / p95 | Mean hold |
|---|---:|---:|---:|---:|---:|---:|---:|
| M50 Radar | 396,247 | 2.438% | 45.280% | 1.411 | 9,659.987 | -23.843% / 40.845% | 40.00 BD |
| M50 Core | 116,432 | 3.047% | 44.812% | 1.444 | 3,547.558 | -26.094% / 48.418% | 40.00 BD |
| Rapid Radar | 1,526 | 1.512% | 42.136% | 1.163 | 23.078 | -30.971% / 40.000% | 18.05 BD |
| Rapid Core | 756 | 3.224% | 45.370% | 1.376 | 24.370 | -29.650% / 40.000% | 17.83 BD |
| Rapid High-Precision | 127 | 6.978% | 51.969% | 1.969 | 8.862 | -29.110% / 40.000% | 16.78 BD |

\*Arithmetic sum of independent trade returns only; it is not a portfolio return.

Full downside-tail counts, MFE/MAE, capture, giveback, exit reasons, yearly stability, code concentration, and repeat-code diagnostics are in the machine-readable contract directory.

## Readiness and remaining blockers

1. **Yes — Job1 research is sufficiently specified and reproducible for a research freeze.** Frozen Select/Entry tiers, retained exit policies, unique-signal semantics, independent-trade accounting, and 2026 sealing reconcile deterministically. No further 2017–2025 alpha or exit tuning is authorized or needed; it would be churn.
2. **Research-only/PIT blockers remain explicit.** Monster50 lacks certified raw-market/0050 provenance and an adjusted-price convention; its dated-industry reconstruction is not `PIT_CERTIFIED`. Rapid20 lacks complete 2017–2025 official TWSE/TPEx raw caches, independent lifecycle/transfer evidence, complete discontinuity-event ledgers, and a materialized official 0050 continuity history. Neither lane may be promoted or released.
3. **No Job1 formula or policy parameter is unresolved.** The remaining matters are formal source/PIT closure and later Job2 portfolio ownership, not a reason to reopen this research contract.
4. **The next gate is an explicit user freeze decision and/or separately authorized source/PIT closure.** Job2 allocation, sizing, NAV, and portfolio validation are out of scope and were not started.

## Artifacts

- `DATA/derived/job1_final/job80r_final_research_contract_20260915/job1_research_contract.csv`
- `DATA/derived/job1_final/job80r_final_research_contract_20260915/unique_signal_registry.csv.gz`
- `DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz`
- `DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_metrics.csv`
- `DATA/derived/job1_final/job80r_final_research_contract_20260915/reconciliation_audit.csv`

`JOB1_RESEARCH_CONTRACT_READY_FOR_FREEZE`

`JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_COMPLETE`
