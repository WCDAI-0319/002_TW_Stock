---
name: profit_sum
description: Procedure for profit_sum after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Profit Sum

Profit Sum is the stacked-trade/portfolio aggregate, distinct from non-stacked Performance. For Job2, `YEARLY_RESET` is the primary comparison basis unless a task explicitly authorizes another basis: each 2017-2025 calendar year starts with NT$1,000,000, has no carried positions or PnL, and reports start capital, year-end value, and yearly return.

Report MDD, utilization, idle cash, turnover, exposure/opportunity loss, and available crash/recovery costs as secondary diagnostics. State PIT status, dividend treatment, comparison boundary, 0050 convention, and caveats. `profit_sum` reports/evaluates only; it does not tune, validate model structure, Freeze, or Release.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: One fixed stacked portfolio/package and its authoritative comparison basis. Compute the full applicable yearly-reset comparisons, MDD/utilization/idle-cash/turnover/exposure/cost diagnostics with explicit dividend/PIT/0050 conventions.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [],
  "major_checks": [],
  "manual_checks": [
    "stacked_yearly_reset_full_comparison"
  ],
  "owner": "SKILLS/profit_sum/SKILL.md"
}
```
