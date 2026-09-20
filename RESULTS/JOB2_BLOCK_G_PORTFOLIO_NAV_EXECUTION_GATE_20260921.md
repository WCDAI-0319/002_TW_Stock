# Job2 Block G — Portfolio / Execution / daily NAV gate

Status: `BLOCKED__FROZEN_IDENTITY_LIQUIDITY_CAP_SHORTFALL__NO_FORMAL_PORTFOLIO_CANDIDATE`

Basis: `TRUE_STATEFUL_DAILY_MARK_TO_MARKET_YEARLY_RESET_PORTFOLIO_NAV__FRACTIONAL_ZERO_COST_RESEARCH_EXECUTION`

## Completed work

The first stateful Portfolio / Execution replay is complete. It uses frozen
Job1 identities; Block E `EQUAL_SCORE_BASELINE`; Block F
`UNCAPPED_EQUAL_M_BASELINE`; `COMPOSITION_027`; and `LIGHT_SWITCH_015`.
Every 2017--2025 calendar year independently starts with NT$1,000,000 and no
position carry. The result has 2,194 daily MTM rows and 577,216 executed entry
or exit lot events. 2026 is absent.

The opening sequence is deterministic and PIT-safe: prior-session G decision
cap -> frozen exits -> pro-rata sale of tradable open lots -> equal split of
remaining capacity across that day's frozen identities -> close mark. A
signal whose code has no next global session row retains Job79R's exact
code-specific `next observable open` rule. No frozen trade crosses a calendar
year boundary, so none had to be force-closed for YEARLY_RESET.

## Execution reconciliation

The Job79R independent ledger contains 154 target prices below the observed
low on their exit date: a gap-up target-fill assumption. The stateful replay
preserves each frozen exit trigger/date, but uses that day's observed open for
such a gap-up exit. 89 funded lots therefore receive an explicit
`GAP_UP_TARGET_OPEN` execution adjustment. This is an execution-price
reconciliation, not a Select/Entry/Profit/Exit trigger change; it never feeds
upstream. All remaining funded exits use a frozen price observable in the
same-day OHLC range.

## YEARLY_RESET research output

The unbuffered research candidate ends at a mean NT$1,146,692.79 across
2017--2025 (arithmetic sum of annual profits: NT$1,320,235.08). Annual
year-end values are retained in the evidence ledger; the worst annual return
is -8.6732% (2022) and worst daily MTM MDD is -27.5342% (2018). These are
stateful portfolio research measurements, not a performance release, because
the inherited market panel remains `PIT_PROXY_RESEARCH_ONLY` and the cap gate
below fails.

## Fail-closed cap gate

There are **28 material opening cap-shortfall sessions**, all on G=0 days.
On those dates, one or more already-open frozen lots had no market row. They
can be marked to their last observable close but cannot honestly be sold at
the opening session. The maximum unresolved gross is NT$12,427.15. The three
sub-1e-5 numerical residuals are excluded by a recorded tolerance and are not
counted as shortfalls.

A uniform 95% execution buffer was separately materialized. It still leaves
30 material shortfall sessions because a G=0 cap cannot accommodate any
untradable positive exposure. Thus a positive global deployment buffer cannot
repair the issue. Repair requires one of the following scope changes:

1. permit a frozen-identity eligibility/liquidity filter;
2. permit an explicit emergency valuation/liquidation or temporary-cap-breach
   policy; or
3. provide a source-backed execution convention that proves the missing-row
   lots could actually be exited.

Each changes an unresolved material execution boundary. The executor does not
choose among them or label the result cap-compliant.

## Durable evidence

`DATA/derived/job2_block_g/portfolio_nav_20260921_v2/` contains the daily NAV,
lot events, cap-reduction/shortfall ledger, YEARLY_RESET table, source hashes,
and result manifest. The evaluator is
`CODE/research/run_job2_block_g_portfolio_nav.py`; tests cover pro-rata cap
reduction, code-specific next-observable execution timing, observable target
fills, untradable lot handling, and non-expanding execution buffer behavior.

This is the true terminal Job2 blocker: a fully cap-compliant executable
Portfolio / NAV Candidate cannot be created from the frozen identities without
one of the listed external/authority decisions. No lifecycle Freeze, formal
portfolio release, or 2026 result has been created.
