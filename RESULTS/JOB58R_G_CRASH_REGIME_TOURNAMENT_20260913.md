# JOB58R G crash-regime candidate tournament

Task: `JOB58R-G-CRASH-REGIME-CANDIDATE-TOURNAMENT-20260913`  
Completion: `JOB58R_G_CRASH_REGIME_TOURNAMENT_COMPLETE`  
Recommendation: `G_TOURNAMENT_READY_FOR_USER_SELECTION`

## Scope and frozen contract

Five research-only policies were frozen before any tournament result:
`C1_FAST_DAMAGE`, `C2_BALANCED_CONFIRMATION`,
`C3_STRUCTURAL_CONFIRMATION`, `C4_SHOCK_FILTER`, and
`C5_RECOVERY_AWARE`; immutable TW-G3 is the same-framework benchmark. The
candidate contract hash is
`a60b90d6d93af1dce97f100d69872032c2d16a0bd5e40335d52e23c911e4fabe`.

Inputs are only contemporaneous or trailing transforms of the frozen
2017--2025 official TAIEX close panel and existing frozen TW-G3 structural
signals. Peak, trough, event identity, and forward drawdown are rejected at
the candidate boundary and are used only after scoring for evaluation. No
macro/fundamental field with a causal, date-aligned frozen interface was
available, so none was used and missing context was not treated as healthy.
No threshold was chosen on OOS outcomes: confirmation, recovery and shock
filter settings are preregistered constants. No 2026 data, new data/source,
feature family, allocation/PnL metric, engine change, or canonical promotion
occurred.

## Compact comparison

| Candidate | Primary RED hits | Median RED timing | Calm RED | RED exit lag | DD20/60/120 ordinal association | Pareto result |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| TW-G3 | 2/3 | 61 sessions after peak | 0.00% | 13.5 d | 0.022 / 0.044 / -0.049 | non-dominated benchmark |
| C1 Fast Damage | 3/3 | 7 sessions after peak | 0.83% | 12.0 d | 0.096 / 0.122 / 0.102 | non-dominated, earliest defence |
| C2 Balanced | 3/3 | 35 sessions after peak | 0.83% | 7.0 d | 0.077 / 0.116 / 0.114 | dominated by C5 |
| C3 Structural | 2/3 | 107 sessions after peak | 0.00% | 4.0 d | 0.123 / 0.128 / 0.096 | non-dominated, lowest churn |
| C4 Shock Filter | 3/3 | 118 sessions after peak | 0.00% | 7.0 d | 0.069 / 0.103 / 0.114 | non-dominated, most conservative shock filter |
| C5 Recovery Aware | 3/3 | 35 sessions after peak | 0.42% | 4.3 d | 0.093 / 0.128 / 0.137 | non-dominated, balanced recovery trade-off |

All four mechanically frozen 5--10% temporary-shock controls triggered
Yellow and (except C3) Orange as appropriate; none triggered Red for any
candidate or TW-G3. The controls and their behavior are separate from the
canonical major/severe events. C1 reached Red in the 5--10% drawdown band for
all four major/severe events; the slower profiles generally first reached Red
below -10%, which is descriptive evidence rather than an automatic rejection.

## User decision

This result deliberately does not choose a canonical G. The clear choice set
is C1 for earliest defensive escalation versus C5 for the full-primary-event
coverage with lower calm-Red burden and shorter exit, with TW-G3/C3/C4
retained as conservative Pareto references. C2 is retained in the evidence
but is dominated by C5 on this comparison. A later explicit user-selection
and promotion task is required before any canonical change.

Evidence: candidate contract, per-event Y/O/R timing, shock controls,
comparison table, LOEO table, and machine summary are the companion JOB58R
artifacts in `RESULTS/`.
