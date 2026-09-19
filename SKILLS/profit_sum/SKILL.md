---
name: profit_sum
description: Evaluate stacked portfolio aggregates and yearly-reset comparisons; not tuning, structural validation, Freeze, or release.
---

# Profit Sum

Profit Sum is the stacked-trade/portfolio aggregate, distinct from non-stacked Performance. For Job2, `YEARLY_RESET` is the primary comparison basis unless a task explicitly authorizes another basis: each 2017-2025 calendar year starts with NT$1,000,000, has no carried positions or PnL, and reports start capital, year-end value, and yearly return.

Report MDD, utilization, idle cash, turnover, exposure/opportunity loss, and available crash/recovery costs as secondary diagnostics. State PIT status, dividend treatment, comparison boundary, 0050 convention, and caveats. `profit_sum` reports/evaluates only; it does not tune, validate model structure, Freeze, or Release.
