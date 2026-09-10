# Job 1 Tuning Conclusion Package

Status: `JOB_1_TUNING_READY_FOR_USER_DECISION`

## Scope and Boundary

This package completes the approved Monster50-only performance-tuning work on the one-active-position-per-code research-proxy baseline. It retains all **9,410** trigger signals, including **6,282** active-position suppressions, and evaluates the **3,073** executable 2018-2025 trades. The proxy/source and adjusted-price certification boundary remains unchanged: no model is formally frozen and Job 2 is not authorized. Rapid20 remains an independent challenger and is not merged into this analysis.

## Pareto Candidates

| Candidate | Trades | Mean | Win rate | PF | Positive years | Worst year | Baseline +20 / +50 opportunity retention | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Baseline | 3,073 | 1.51% | 41.72% | 1.27 | 6/8 | -0.76% | 100% / 100% | Reference. |
| `RET60_Q20` | 2,585 | 1.97% | 42.71% | 1.36 | 7/8 | -0.90% | 81.67% / 75.00% | Balanced research finalist. |
| `RET60_Q40` | 2,046 | 2.50% | 43.60% | 1.46 | 6/8 | -0.44% | 59.29% / 53.13% | Highest mean/PF; materially lower upside retention. |
| `RET60_Q60` | 1,457 | 2.12% | 44.13% | 1.37 | 7/8 | -0.30% | 33.57% / 34.38% | Over-selective boundary check; not a finalist. |
| `EARLY_D5_MFE5_DD10` | 3,073 | 1.22% | 38.27% | 1.24 | 7/8 | -0.34% | 89.29% / 89.58% | Defensive exit tradeoff only. |

`RET60` is calculated from historical data available at signal time. Q20/Q40/Q60 are a coarse, ordered neighborhood rather than an exact-point search. Q20 and Q40 improve mean return and PF relative to baseline; Q40 has the strongest aggregate result but loses nearly half of the baseline >=+50% opportunities. Retain both for user decision, without promoting either to a frozen model.

## Exit and Failure Findings

Across the baseline, losing trades have materially weaker early proof and deeper adverse paths than large winners. `EARLY_D5_MFE5_DD10` exits 1,655 trades early, including 1,290 eventual losers, and improves affected loser return by 2.15 percentage points on average. It also prematurely cuts 45 eventual >=+20% and 10 eventual >=+50% outcomes. Its lower overall mean and PF make it a defensive research alternative, not an incumbent replacement.

The baseline's >=+50% outcomes have high MFE and high realized/MFE capture, whereas loser paths show low MFE and larger MAE. The evidence supports further failure-state research but does not support a blanket early-exit promotion.

## Selection, Rank, and Weak Years

Entry-tier and daily-rank results are not monotonic: Top1 has strong aggregate return but retains only 11.19% of baseline >=+20% opportunities and 5.21% of >=+50% opportunities. Rank caps therefore fail the capture/density tradeoff. Feature buckets show positive `ret60` and `ret20` direction across stronger outcome groups; industry relative strength does not justify a sign change.

2018 and 2022 have lower MFE opportunity, weaker early proof, and poor large-win shares versus strong years. The diagnosis does not apply a hindsight regime rule or year-specific exclusion. Any market/regime response remains outside Job 1.

## Recommendation and Next Gate

Keep the baseline as the reference research proxy. Retain `RET60_Q20` as the balanced selection finalist and `RET60_Q40` as the higher-return, lower-capture finalist for explicit user choice. Retain `EARLY_D5_MFE5_DD10` only as a defensive exit comparison. Do not combine these candidates, authorize position sizing, or begin Job 2.

Canonical evidence is under `DATA/derived/monster50_job1/tuning_20260910/`, in particular `candidate_pareto_metrics.csv`, `baseline_path_diagnostics_2018_2025.csv`, `feature_outcome_interactions.csv`, `weak_year_decomposition.csv`, and `early_exit_impact.csv`.
