# Job 1 Final Conclusion Package

Status: `SUPERSEDED_BY_JOB_1_TUNING_CONCLUSION_PACKAGE_20260910`

Superseded checkpoint. The completed performance-tuning conclusion is `RESULTS/JOB_1_TUNING_CONCLUSION_PACKAGE_20260910.md`.

## Independent Lanes

| Lane | Completed evidence | Overall result | Formal status | Recommendation |
| --- | --- | --- | --- | --- |
| Monster50 primary/core | Fresh `M50-R2-D31STYLE-V1` stream; dated intervals; 60-session event quarantine; next-open D44/D42 replay; active-position suppression audit | **3,073 executable non-overlapping 2018-2025 trades**; 1.51% average; -2.08% median; PF 1.27; +10/+20/+30/+50 capture 20.31%/13.67%/8.23%/3.12% | `PIT_PROXY_RESEARCH_ONLY` | Keep as primary research candidate; do not formal-freeze. |
| Rapid20 challenger | Existing outcome-safe prior-year D32-style stream; same quarantined proxy source; D46 Max replay | 9,599 2018-2025 trades; 0.97% average; -3.00% median; PF 1.13; 5/8 positive years | `PIT_PROXY_RESEARCH_ONLY` | Retain separately as challenger; do not merge or replace Monster50. |

## Monster50 Position-Semantic Correction

The original 9,345-row `independent_trade_ledger_2017_2025.csv` is retained as a signal-level diagnostic replay, not executable portfolio trade count. Its replay treated each executable signal independently and therefore allowed the same code to open overlapping simulated trades.

The corrected execution semantics are `ONE_ACTIVE_POSITION_PER_CODE`: while a code has an active position, additional Monster50 triggers are retained as signals but do not open another position. A signal on the position's exit date is eligible for next-open re-entry because the prior exit executes at that date's open.

The complete trigger stream contains **9,410 signals**:

- `EXECUTED_ENTRY`: 3,073
- `SUPPRESSED_ACTIVE_POSITION`: 6,282
- `INSUFFICIENT_EXIT_HORIZON`: 55

Thus 6,282 overlapping triggers were removed from executable trade counting. Relative to the old independent-trade count, the active-position suppression rate is **67.22%**. These suppressed triggers are not discarded: `trigger_signal_ledger_2017_2025.csv` records their signal date, code, entry tier, active entry/exit dates, and ordinal `suppressed_trigger_index` for future scale-in/scale-out and signal-persistence research.

Canonical corrected artifacts:

- `DATA/derived/monster50_job1/research_proxy_replay_20260910/active_suppressed_trade_ledger_2017_2025.csv`
- `DATA/derived/monster50_job1/research_proxy_replay_20260910/trigger_signal_ledger_2017_2025.csv`
- `DATA/derived/monster50_job1/research_proxy_replay_20260910/active_suppression_metrics.json`

The old independent ledger remains intentionally preserved for reproducibility and must not be used as portfolio trade density.

## Monster50 Corrected Yearly Proxy Results

| Year | Trades | Average return | Median return | Positive rate |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 298 | -0.21% | -3.89% | 39.93% |
| 2019 | 391 | 0.33% | -1.78% | 39.13% |
| 2020 | 437 | 4.56% | -0.84% | 46.22% |
| 2021 | 380 | 1.48% | -3.62% | 41.58% |
| 2022 | 406 | -0.76% | -3.48% | 35.22% |
| 2023 | 384 | 1.77% | -1.87% | 42.45% |
| 2024 | 411 | 2.31% | -1.30% | 45.01% |
| 2025 | 366 | 1.91% | -2.35% | 43.44% |

The correction changes density far more than edge quality: average return rises from the old independent 1.43% to 1.51%, median improves from -2.16% to -2.08%, and PF rises from 1.25 to 1.27. The central issue was therefore duplicated position counting, not disappearance of the observed research edge.

## Trigger-Ledger Boundary

Repeated triggers are retained only as research observations at this stage. They do **not** yet authorize adding, reducing, pyramiding, resetting exits, or changing position size. Any future use must be tested as a separate stateful sizing/management module using decision-time information only. Recommended interaction dimensions include trigger ordinal × entry tier × current unrealized PnL × holding age; do not promote a single trigger-count rule without cross-analysis.

## Formal Boundary

The research replay closes the repairable implementation and comparison remainder. It does not close the formal source gate: no certified full-period market/0050 source, original availability/vintage, or adjusted-price convention was found. The dated industry reconstruction is complete for the protected universe but is `USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT`, not `PIT_CERTIFIED`.

No aggregate performance metric selected thresholds or exits. The candidate protocol, exit rules, and daily cap were declared before the replay. D23/D30 accepted pools, labels, PnL, MFE/MAE, and 2026 outcomes were excluded from upstream generation.

## User Decision

Job 1 remains at its user gate. The corrected position-semantic evidence supports retaining Monster50 as the primary research candidate and Rapid20 as a separate challenger while formal certification remains pending. Job 2 is not authorized.
