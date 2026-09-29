# Job4.5 research execution abstraction authorization

status: USER_AUTHORIZED_REOPEN
task_id: JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User decision

On 2026-09-29 the user explicitly corrected the Job4.5 execution boundary:

1. The algorithm is NOT required to predict or certify the exact number of shares executable on a given day. Realized same-day market capacity, queue position and exact fills are external execution uncertainty and must not be a hard research gate.
2. The research portfolio is NOT required to round positions/orders to integer shares or 1,000-share board lots. Continuous fractional-equivalent / odd-lot accounting is an accepted research abstraction.
3. Historical tick/order-book acquisition is therefore NOT required merely to continue or complete Job4.5 research.
4. Existing daily liquidity/turnover evidence may remain a diagnostic or sensitivity/risk indicator, but failure to prove exact intraday capacity must not invalidate an otherwise lawful research candidate.
5. Execution costs/slippage remain sensitivity assumptions and must be disclosed; do not mislabel them as certified realized fills/costs.

## Fixed boundaries

- Preserve JOB4_RESEARCH_BASELINE_V4 and all closed Job3/Job4 alpha conclusions.
- Preserve G/RED/no-leverage semantics at the portfolio-accounting level.
- Do not reinterpret G as a requirement to prove exchange-level instantaneous liquidation capacity.
- Do not purchase paid historical order-book data for this research requirement.
- No Freeze/production, Job5/6 or 2026 outcomes.
- This abstraction is research/backtest semantics only; any future production/broker execution implementation may separately require integer/odd-lot routing, market-capacity controls and broker-specific costs.

## Required continuation

Remove the paid/custom-source and integer-order-unit blockers from Job4.5 research. Reconcile the Job4.5 engine/guard definitions so continuous fractional-equivalent accounting is explicit and deterministic. Resume the already-authorized Track A execution-efficiency and Track B labeled Add/Reduce work using the fixed V4 target, existing lawful data, conservative cost/liquidity sensitivities, exact shared-cash NAV, G/RED/no-leverage accounting and 2017-2025 YEARLY_RESET validation.

Do not rerun closed alpha research. Do not turn liquidity sensitivity into a hard feasibility gate unless a separate user instruction later requires production-grade execution certification.
