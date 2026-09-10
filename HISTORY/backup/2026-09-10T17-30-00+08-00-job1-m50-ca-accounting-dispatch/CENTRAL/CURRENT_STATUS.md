# Current Status

Status: `JOB_1_M50_GPT_REVIEW_COMPLETE__CA_SOURCE_MATERIALIZATION_PENDING`

## Current Phase

Job 1 remains open. Monster50 and Rapid20 remain independent alpha branches. Job 2 is not authorized. 2026 remains sealed. Run One remains read only.

The completed local audit is:
`RESULTS/JOB_1_M50_DATA_FOUNDATION_AUDIT_20260910.md`.

The GPT review is:
`RESULTS/JOB_1_M50_DATA_FOUNDATION_GPT_REVIEW_20260910.md`.

## Monster50 Data Foundation

Accepted:
- the compressed-time corporate-action feature bug was reproduced and the chronological feature-sequence repair is structurally correct;
- event session t0 through t+60 remains ineligible, with t+61 first potentially eligible;
- corrected fixed-rule research-proxy stream = 9,410 triggers and 3,098 executable trades;
- corrected all-trade metrics remain `FEATURE_CA_SAFE / PATH_CA_CONVENTION_PENDING` until holding-path accounting is materialized.

The prior 3,073-trade PRE_CA_SAFE stream is historical diagnostic evidence only.

The audit's inclusive `entry_date <= event_date <= exit_date` count found 74 event crossings, including four `ENTRY_ON_CA_DATE`. GPT review changes the economic-entitlement test to `entry_date < event_date <= exit_date`: an investor entering on the ex-date does not receive the prior distribution. Entry-on-event remains a separate execution-edge diagnostic and must be reclassified during the next local materialization.

## Corporate-Action Holding-Path Decision

The approved research contract is:
`MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md`.

Primary convention:
- cash dividends increase trade cash;
- free stock distributions increase share count;
- the economic path is `shares * raw_OHLC + accumulated_cash`;
- event terms may affect the path only on/after the event date and may never feed pre-event Select/Entry;
- cash-capital-increase/paid-rights events and any unsupported event type fail closed until an explicit economic-rights convention exists.

Official historical TWSE/TPEx ex-right/ex-dividend result tables are the preferred event-level reconciliation sources. Source materialization and replay are still pending, so no full crossing PnL is yet called CA-safe.

## Verification Gap

`test_no_event_sequence_is_unchanged` is not sufficient evidence of before-vs-after invariance because it calls the same current function twice. The next local verification must replace/supplement it with a pinned pre-fix no-event baseline or equivalent independent expected-output fixture and record the actual test command/result.

This is a verification gap, not evidence that the production repair is wrong.

## Monster50 Architecture After Foundation Closure

After CA path source/accounting verification passes, resume from the full PIT-safe eligible ordinary-equity universe and build a fresh upstream quality/ignition layer replacing the semantic role of D23. Existing D31/D36 and RET60 Q20/Q40/Q60 remain lineage/survivorship comparators only.

Research order:
`PIT-safe mother set -> D23 replacement / quality -> Select -> Entry -> Profit/Exit`.

Candidate roles remain `BALANCED`, `HIGH_PRECISION`, and `HIGH_CAPTURE` only when evidence supports distinct Pareto candidates.

## G-Conditioned Job 1

`CENTRAL/JOB1_G_CONDITIONING_DELTA_20260910.md` is the active user-approved delta.

Calendar years are post-hoc robustness/attribution only and may not select live parameters. Job 1 may later consume a frozen decision-time TW-G state as an exogenous branch condition after G authority/source/coverage review. Job 1 still does not own allocation, sizing, add/reduce, portfolio exposure, or NAV.

No formal 2017-2025 daily TW-G state ledger currently exists. Missing/low-coverage G data must remain unavailable/fail-closed rather than being treated as Green.

## Rapid20

Rapid20 remains separate. Before its tuning it still requires:
- 0050 benchmark corporate-action sanitation;
- one-active-position-per-code correction;
- corrected executable baseline;
- only then its own G-conditioned research.

## Next Gate

No new Codex task is currently authorized.

The next execution-dependent closure, when separately authorized, is limited to:
1. materialize official event-level corporate-action terms for the affected Monster50 trade/label paths;
2. reclassify true entitlement crossings using `entry_date < event_date <= exit_date`;
3. implement/replay the approved economic holding-path convention, failing closed on complex paid-rights/unsupported events;
4. repair the no-event regression verification and rerun relevant tests;
5. STOP for GPT review before any TW-G, D23, Entry, Exit, Rapid20, or tuning work.
