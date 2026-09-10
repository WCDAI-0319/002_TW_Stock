# Job 1 Final Conclusion Package

Status: `JOB_1_READY_FOR_USER_DECISION`

## Independent Lanes

| Lane | Completed evidence | Overall result | Formal status | Recommendation |
| --- | --- | --- | --- | --- |
| Monster50 primary/core | Fresh `M50-R2-D31STYLE-V1` stream; dated intervals; 60-session event quarantine; next-open D44/D42 ledger | 9,345 2018-2025 trades; 1.43% average; -2.16% median; PF 1.25; +10/+20/+30/+50 capture 20.77%/13.62%/7.75%/3.05% | `PIT_PROXY_RESEARCH_ONLY` | Keep as primary research candidate; do not formal-freeze. |
| Rapid20 challenger | Existing outcome-safe prior-year D32-style stream; same quarantined proxy source; D46 Max replay | 9,599 2018-2025 trades; 0.97% average; -3.00% median; PF 1.13; 5/8 positive years | `PIT_PROXY_RESEARCH_ONLY` | Retain separately as challenger; do not merge or replace Monster50. |

## Monster50 Yearly Proxy Results

| Year | Trades | Average return | Median return | Positive rate |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 905 | 0.61% | -1.94% | 41.10% |
| 2019 | 1,210 | 0.36% | -1.42% | 41.49% |
| 2020 | 1,221 | 4.29% | -1.32% | 45.45% |
| 2021 | 1,220 | 2.79% | -2.23% | 43.93% |
| 2022 | 1,230 | -1.26% | -3.27% | 36.50% |
| 2023 | 1,194 | 1.68% | -2.03% | 42.29% |
| 2024 | 1,210 | 2.25% | -1.82% | 44.55% |
| 2025 | 1,155 | 0.52% | -3.51% | 39.65% |

Maximum same-day candidates were 5 and maximum per-code trade count was 48. There are no 2026 rows and no duplicate `(signal_date, code)` trades. The ledger contains 41 incomplete D42 horizons; they are retained and labeled rather than silently discarded.

The 1%/5%/95%/99% return percentiles are -31.30%/-20.69%/+38.73%/+66.02%. Removing both 1% tails leaves a 1.08% average return; excluding the 41 incomplete horizons leaves 1.34% across 9,304 trades. The top code (`1475`) contributes 1.06% of aggregate positive return, so the result is not dependent on one code. Reproducible values are in `DATA/derived/monster50_job1/research_proxy_replay_20260910/robustness.json`.

## Formal Boundary

The research replay closes the repairable implementation and comparison remainder. It does not close the formal source gate: no certified full-period market/0050 source, original availability/vintage, or adjusted-price convention was found. The dated industry reconstruction is complete for the protected universe but is `USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT`, not `PIT_CERTIFIED`.

No aggregate performance metric selected thresholds or exits. The candidate protocol, exit rules, and daily cap were declared before the replay. D23/D30 accepted pools, labels, PnL, MFE/MAE, and 2026 outcomes were excluded from upstream generation.

## User Decision

Job 1 is complete at its user gate. The available evidence supports retaining Monster50 as the primary research candidate and Rapid20 as a separate challenger while formal certification remains pending. Job 2 is not authorized.
