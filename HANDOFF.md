# Handoff

## Latest Checkpoint

Status: `JOB_1_M50_CA_ACCOUNTING_CLOSURE_READY_FOR_MANUAL_CODEX_EXECUTION`

## Active Task

Codex is authorized to execute exactly:
`JOB1-M50-CA-ACCOUNTING-CLOSURE-20260910-16`.

Purpose:
- close Monster50 holding-path corporate-action economics on the corrected FEATURE_CA_SAFE foundation;
- repair the no-event verification deficiency;
- rerun only fixed comparators;
- STOP for GPT review.

## Current Foundation

- Corrected fixed-rule stream: 9,410 triggers / 3,098 executable trades.
- Prior 3,073 PRE_CA_SAFE stream is historical diagnostic only.
- Prior audit used `entry_date <= event_date <= exit_date` and counted 74 crossings, including four entries on the event date.
- Active economic-entitlement rule is `entry_date < event_date <= exit_date`.
- `ENTRY_ON_CA_DATE` is a separate execution-edge diagnostic and does not receive the prior distribution.

## Corporate-Action Accounting Contract

Authority:
`MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md`.

Supported simple events:
- cash dividend -> economic cash entitlement;
- free stock distribution -> increased shares;
- economic wealth path -> `shares * raw_OHLC + accumulated_cash`.

Fail closed:
- paid-rights/cash-capital-increase;
- unsupported restructuring;
- missing required terms;
- source conflicts.

Official TWSE/TPEx historical ex-right/ex-dividend result routes are the preferred event-level sources. No unofficial source may silently substitute for missing official terms.

## Verification Requirement

The current same-function-twice no-event test is insufficient. The active task must create an independent expected no-event invariant, rerun the CA bug-specific tests, record exact commands/results, and preserve the 2026 seal.

## Hard Boundaries

- No tuning.
- No new Select/Entry/Exit thresholds.
- No D23 replacement.
- No TW-G/G work.
- No Rapid20.
- No Job 2.
- No 2026 outcomes.
- Run One read only.
- No automatic follow-on.

## Completion Gate

Required report:
`RESULTS/JOB_1_M50_CA_ACCOUNTING_CLOSURE_20260910.md`.

End exactly one:
- `JOB_1_M50_CA_ACCOUNTING_READY_FOR_GPT_REVIEW`
- `JOB_1_M50_CA_ACCOUNTING_BLOCKED`

Then STOP for GPT review.
