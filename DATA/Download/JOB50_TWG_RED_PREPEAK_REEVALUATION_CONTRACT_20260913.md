# JOB50 TW-G RED Pre-Peak Evaluation Contract

Task: `JOB50-TWG-RED-PREPEAK-REEVALUATION-20260913`
Status: USER_APPROVED_DESIGN

## Purpose
Re-evaluate the frozen JOB48 TW-G3 champion, Challenger A, and Challenger B RED outputs against the user's actual objective: RED should warn before the ex-post market peak of a later >=15% / >=20% drawdown episode. This job changes evaluation only. It does not tune, retrain, or alter any model.

## Frozen inputs
- `RESULTS/JOB48_TWG_RED_TIMING_20260913.csv`
- `DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv`
- `RESULTS/JOB48_TWG_RED_LINE_COMPARISON_20260913.json`
- `RESULTS/JOB48_TWG_RED_ABLATION_20260913.json`

Champion/A/B prediction series are frozen exactly as JOB48 emitted them. No threshold refit, parameter search, label-driven tuning, or feature change.

## Event scope
Primary positive events are `MAJOR_15_20` and `SEVERE_20_PLUS`. `CORRECTION_10_15` is diagnostic only. Primary OOS scoring uses event peaks in JOB48 test years 2020-2025; 2018 is descriptive/warm-up only. 2026 remains sealed.

## Pre-peak success definition
The ex-post peak date is an evaluation anchor only and may never become a decision-time feature.

For each eligible event and frozen model series:
1. Express every RED date as trading-day lead versus event peak: negative=before peak, zero=peak day, positive=after peak.
2. Primary success: at least one RED strictly 1-20 trading days before peak.
3. Extended warning: 21-40 trading days before peak.
4. Very-early precursor: >40 trading days before peak; report separately, not as primary success.
5. Peak-day/post-peak RED is not a pre-peak hit; report separately as late/protective behavior.
6. For hits, report first and closest RED, lead days, index at RED, distance from future peak, and remaining peak-to-trough drawdown potentially avoidable.

## False-warning accounting
Classify contiguous RED episodes into: `PREPEAK_PRIMARY`, `PREPEAK_EXTENDED`, `VERY_EARLY_PRECURSOR`, `POSTPEAK_PROTECTIVE`, `CORRECTION_ESCALATION`, `UNATTACHED_FALSE`. Do not mechanically call every non-primary RED day false. Report episode count, RED days, episode lengths, and occupancy. Separate unattached false time from protective post-peak time.

## Required comparison
For Champion, A, B report OOS eligible events, primary/extended pre-peak recall, per-event first/closest RED lead, median lead, distance to future peak, remaining avoidable drawdown, post-peak-only misses, unattached false episodes/days, correction escalation, persistence and whipsaw.

Do not declare a winner from daily `major20` recall. The question is event-level pre-peak warning quality.

## Decision rule
Output exactly one recommendation: `PREPEAK_EVIDENCE_SUPPORTS_B_NEXT_HYPOTHESIS`, `PREPEAK_EVIDENCE_SUPPORTS_CHAMPION_RETENTION`, or `PREPEAK_EVIDENCE_INCONCLUSIVE`. A may be marked `RESEARCH_PATH_CLOSED` only if frozen evidence shows no credible pre-peak advantage and materially greater burden.

## Boundaries
No tuning/retraining/refitting/search. No new sensors/features/thresholds/formulas/weights/routes/state changes. No Yellow/Orange/Recovery tuning. No PnL, Job2, allocation, sizing, NAV, Monster50/Rapid20 outcomes, or 2026. Do not mutate JOB48 results. TW-G3 remains immutable champion.

## Terminal artifacts
- `RESULTS/JOB50_TWG_RED_PREPEAK_REEVALUATION_20260913.md`
- `RESULTS/JOB50_TWG_RED_PREPEAK_EVENT_MATRIX_20260913.csv`
- `RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json`
- deterministic replay/hash evidence
- terminal `CENTRAL/CURRENT_STATUS.md` update with evidence conclusion and next user gate
