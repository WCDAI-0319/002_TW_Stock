# JOB57R existing-foundation validation and tuning

Task: `JOB57R-G-EXISTING-FOUNDATION-VALIDATION-TUNING-20260913`

Completion: `JOB57R_G_EXISTING_FOUNDATION_VALIDATION_TUNING_COMPLETE`

Terminal recommendation: `TWG3_REMAINS_BEST_AVAILABLE`

## Problem brief and fixed scope

The problem was whether the already retained 2017--2025 causal foundation
could improve future-downside safety without reopening G5 data discovery. The
immutable comparator is TW-G3. The only challenger was frozen before tuning
outcomes: `B1R_RIDGE_LAMBDA`, a B1 multitask-hazard equivalent whose sole
tunable axis is ridge lambda `{1, 5, 20}`. Features, labels, fold years,
scaler, score mapping, 10th-percentile training-only warning threshold, and
bands remain B1/JOB52 contracts. Every outer fold chooses lambda only from a
strictly earlier inner period.

## Common chronological comparison

| Candidate | Primary warnings | Calm warning burden | DD20 / DD60 / DD120 Spearman | Outcome |
| --- | ---: | ---: | --- | --- |
| TW-G3 | Not comparable as a continuous date-level score | Not comparable | Not comparable | Immutable canonical baseline |
| JOB52 B1 | 2 / 3 | 13.95% | 0.009 / -0.009 / 0.018 | Rejected JOB52 baseline |
| B1R ridge-lambda | 2 / 3 | 15.35% | 0.022 / 0.008 / 0.030 | Rejected challenger |

The challenger selected lambda `1.0` from the frozen grid in each expanding
outer fold. Its marginal DD-rank changes do not compensate for a 1.40
percentage-point increase in calm warnings, no additional primary event hit,
and concentration on E002/E005. Leave-one-event-out recall is 1/2 when E002
or E005 is omitted; the apparent 2/2 result after omitting E004 reflects the
same two hits and is not independent stability. Five-session safe re-entry is
zero sessions for the two in-fold measurable troughs and unavailable for E005
within its fold, so it supplies no discriminating improvement.

TW-G3's retained date-level `g_state` is unavailable as a common continuous
metric in these rows; it is therefore not given a spurious zero-warning win.
It remains the canonical baseline because the research challenger did not
meet the pre-frozen balanced-improvement gate. This task uses no portfolio,
PnL, allocation, sizing, NAV, or 2026 outcome.

No canonical engine, formula, weight, threshold, state behavior, source
semantic, or data status changed. No further automatic G tuning is authorized.
The exact input/code hashes, fold metrics, event rows, re-entry evidence, and
research-only result are in the companion JSON/CSV artifacts.
