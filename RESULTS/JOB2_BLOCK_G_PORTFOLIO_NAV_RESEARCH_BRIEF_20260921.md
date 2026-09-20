# Job2 Block G — stateful Portfolio / Execution candidate research brief

Status: `AUTHORIZED_RESEARCH_IN_PROGRESS`

## Fixed package

Use only the frozen Job1 identity/entry/exit ledger, Block E
`EQUAL_SCORE_BASELINE`, Block F `UNCAPPED_EQUAL_M_BASELINE`,
`COMPOSITION_027`, and `LIGHT_SWITCH_015`. Crash and Recovery have no
promoted capital modifier. The 2017--2025 research range is sealed against
2026.

## Execution and timing contract

For a trading session D, the G decision published after the preceding trading
session's close supplies D's opening gross-exposure cap. At D open: execute
frozen exits; proportionally reduce open lots if their opening gross exposure
exceeds that cap; then divide residual cash/risk capacity equally across D's
new eligible frozen identities. At D close, mark remaining lots using the
same-day official-archive close. Positions are fractional research lots, with
zero fees/slippage because no approved PIT-safe cost model is present.

Every calendar year starts with NT$1,000,000 and no carry. A frozen trade that
would cross a year boundary is excluded rather than forcing an invented
year-end exit. The archive market panel is an inherited `PIT_PROXY_RESEARCH_ONLY`
source; results must retain that status even though the G cap source is formal.

## Acceptance evidence

Produce daily cash/gross/NAV, executed entry/exit/reduction lots, yearly-reset
profit_sum, MDD, utilization, idle cash, turnover, missed-capacity diagnostics,
price/provenance hashes, and timing/cap invariant checks. This is the first
stateful Portfolio / Execution Candidate, not a Freeze or production trading
claim.
