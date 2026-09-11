# Handoff

## Latest Checkpoint

Status: `JOB_1_M50_GPT_REVIEW_COMPLETE__CA_SOURCE_MATERIALIZATION_PENDING`

## Latest Closure

- Codex completed `JOB1-M50-DATA-FOUNDATION-AUDIT-20260910-15` and stopped for GPT review.
- The compressed-time corporate-action feature defect is accepted as reproduced and structurally repaired. The corrected fixed-rule research-proxy stream is 9,410 triggers / 3,098 executable trades. See `RESULTS/JOB_1_M50_DATA_FOUNDATION_AUDIT_20260910.md`.
- GPT review defines the holding-path convention in `MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md`: supported events use explicit shares + cash economic accounting; paid-rights/cash-capital-increase and unsupported event types fail closed.
- Economic event ownership is `entry_date < event_date <= exit_date`. The audit's 74 inclusive crossings include four `ENTRY_ON_CA_DATE` rows that must be reclassified; entering on the ex-date receives no prior distribution.
- The existing `test_no_event_sequence_is_unchanged` is insufficient evidence of pre-fix vs post-fix invariance because it calls the same current function twice. The next local verification must use an independent/pinned expected baseline and record the actual test result.
- Existing corrected all-trade PnL remains `PATH_CA_CONVENTION_PENDING` until official event terms are materialized and replayed.

## Current Research Direction

Monster50 remains the primary Job 1 alpha branch. After CA path closure, do not resume year-conditioned tuning. The active user-approved direction is `CENTRAL/JOB1_G_CONDITIONING_DELTA_20260910.md`:

`decision-time data -> frozen TW-G -> daily G state -> branch-local Select/Entry/Profit/Exit conditioning`

Calendar years are post-hoc robustness/attribution only. G itself may not be retuned from Monster50 outcomes. Job 1 does not own allocation, sizing, add/reduce, portfolio exposure, or NAV.

The next Monster50 architecture after foundation closure is:

`full PIT-safe eligible universe -> PIT-safe D23 replacement / quality -> Select -> Entry -> Profit/Exit`

Existing D31/D36 and RET60 Q20/Q40/Q60 remain incumbent/survivorship evidence, not the architecture center.

## Rapid20

Rapid20 remains independent and is not next. It still requires 0050 benchmark corporate-action sanitation and same-code one-active-position correction before its own G-conditioned research.

## Protected Boundaries

- 2026 sealed until Job 5.
- Run One read only.
- No Job 2.
- No autonomous follow-on.
- No Codex task is currently authorized after the completed audit.

## Next Gate

When separately authorized, the next local execution is a narrow Monster50 CA-accounting closure only:
1. materialize official TWSE/TPEx event terms for the affected trade/label paths;
2. reclassify economic crossings with strict entry-date semantics;
3. implement/replay the approved shares + cash path and fail closed on complex events;
4. repair the no-event regression verification;
5. rerun relevant fixed comparators and tests;
6. STOP for GPT review.

Historical forensic/tuning packages remain available in `RESULTS/` and Git history but are not the immediate recovery pointer.
