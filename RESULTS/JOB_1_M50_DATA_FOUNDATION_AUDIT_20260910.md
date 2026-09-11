# Job 1 Monster50 Data Foundation Audit

Status: `JOB_1_M50_DATA_FOUNDATION_READY_FOR_GPT_REVIEW`

## Scope And Boundary

This is a research-proxy sanitation audit over 2017-2025 only. It preserves the
existing fixed D31-style generator, next-open replay, one-active-position-per-code
rule, D44/D42 exits, and RET60 Q20/Q40/Q60 comparisons. It does not tune,
introduce a new threshold, implement D23, use Rapid20, access 2026, or resolve a
holding-path price convention.

The full regenerated evidence is in
`DATA/derived/monster50_job1/data_foundation_audit_20260910/`.

## Feature-Sequence Finding

1. **Reproduced before fix:** yes. The regression fixture produced first-safe
   `ret60=-50%`, `vol5_20=1.142857`, and a contaminated unaffected-stock
   `stock_vs_ind20=+25%`; correct chronological values are `0%`, `1.0`, and
   `0%` respectively.
2. **Root cause:** `build_research_proxy_snapshot()` removed rows marked
   `ca_quarantine60` before per-code `pct_change` and rolling calculations.
   Removing t0 through t+60 compressed the timeline so t+61 could look back to
   a pre-event row. The same invalid first-safe row also entered date/industry
   aggregates.
3. **Repair:** compute stock features on the complete dated chronological
   sequence with `pct_change(..., fill_method=None)`, then retain only clean,
   finite-feature rows for date/industry aggregates and signal output.
4. **Off-by-one contract:** event session t0 through t+60 are ineligible; t+61
   is the first potentially eligible session and its 60-session return begins
   at t+1. Regression tests also lock event exclusion, clean aggregation,
   no-event stability, and the 2026 seal.

## Before And After

| Stream | Candidates | Triggers | Executable trades | Mean | Median | Win rate | PF | Semantic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| PRE_CA_SAFE_DIAGNOSTIC | 9,410 | 9,410 | 3,073 | 1.51% | -2.08% | 41.72% | 1.272 | diagnostic only |
| FEATURE_CA_SAFE | 9,410 | 9,410 | 3,098 | 1.48% | -2.15% | 41.51% | 1.261 | `PATH_CA_CONVENTION_PENDING` |

Candidate overlap is 7,714 of 11,106 unique signal/code pairs (Jaccard
0.6946); 1,696 pairs are old-only and 1,696 are corrected-only. Tier mix stays
strongly concentrated: corrected trades are 3,017 `STRONG_BROAD`, 79
`STRONG_CORE`, one `WEAK_BROAD`, and one `WEAK_CORE`.

The full yearly comparison is in `yearly_metrics.csv`. Corrected yearly mean
returns are 2018 +0.09%, 2019 +0.76%, 2020 +4.16%, 2021 +1.66%, 2022 -0.58%,
2023 +2.16%, 2024 +2.25%, and 2025 +0.79%. These are raw-price holding-path
results, not a final CA-safe PnL claim.

## Corporate-Action Path Audit

Of 3,098 corrected executable trades, 74 cross at least one recorded corporate
action under the inclusive `entry_date <= event_date <= exit_date` window;
four have entry on the event date and nine exit on it. Of 9,297 candidate-proxy
research-label horizons, 265 cross at least one corporate action. The event
ledger does not distinguish subtypes beyond `EX_RIGHT_OR_EX_DIVIDEND`.

Affected trade exits are concentrated in `D44_PROOF_FAILURE` (51 of 74), then
`D42_TERMINAL` (14), `D42_EXIT_WARNING` (7), and continuation target (2).
Return buckets are 47 losses, 14 at 0-10%, five at 10-20%, five at 20-30%, and
three at 30-50%; MFE buckets and year/code/tier/event/exit breakdowns are in
`ca_crossing_summary.json` and `trade_ca_path_audit_2017_2025.csv`.

## RET60 Survivorship

| Existing gate | Corrected trades / mean / PF | PATH_CA_CLEAN_ONLY trades / mean / PF |
| --- | --- | --- |
| RET60_Q20 | 2,605 / 1.81% / 1.321 | 2,538 / 1.90% / 1.340 |
| RET60_Q40 | 2,053 / 2.27% / 1.406 | 1,997 / 2.37% / 1.429 |
| RET60_Q60 | 1,468 / 2.14% / 1.374 | 1,431 / 2.30% / 1.406 |

The existing quality-separation finding survives the feature correction: Q40
has the strongest mean/PF of the three fixed gates, while Q20 retains more
trades. This is a survivorship comparison only, not authorization to select or
tune a winner.

## Required GPT/User Decision

The unresolved decision is the holding-path price/return convention for a
trade that crosses a corporate action: either a certified adjusted-price/cash
distribution convention with event-level reconciliation, or an explicit
path-clean-only research scope. Until that decision and supporting source work
exist, any all-trade result with a crossing is labelled
`PATH_CA_CONVENTION_PENDING`; no full PnL is called CA-safe.
