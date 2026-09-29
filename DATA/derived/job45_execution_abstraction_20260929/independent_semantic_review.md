# Independent semantic review

Task: `JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929`
Reviewer roles: two independent read-only evidence reviewers
Status: `PASS`

The reviewers independently recomputed and verified:

- 33 cells, 297 annual rows and 297 NAV files covering 2017-2025
  `YEARLY_RESET`;
- all candidate-input fingerprints, geometric returns and leave-one-year-out
  results;
- exact shared-cash/G/accounting reconciliation within numerical tolerance,
  including maximum gross reconciliation difference of NT$6.985e-9;
- the inherited locked/untradable semantics: only unavoidable locked exposure
  above the cap is excluded from executable-shortfall, locked holdings otherwise
  consume available cap, and maximum observed locked cap excess is
  NT$6,945.716117;
- the exact ten-candidate strict Pareto frontier, with only `BAND05` dominated
  and only by `BUDGET200_ERROR`;
- Track B matched figures, including profit-harvest versus error-priority at
  10 bps: +0.002096 percentage points geometry, +3.625 actions and
  -NT$19,820.20 turnover;
- nullable liquidity status in all 33 rows as
  `NOT_REEVALUATED_IN_THIS_RESEARCH_ABSTRACTION`, not a fabricated measured
  failure;
- continuous fractional-equivalent research-only semantics, uncalibrated costs,
  diagnostic-only liquidity, no invented release threshold, and no
  Freeze/production, Job5/6, 2026 access or prior-evidence deletion.

The second reviewer additionally reconciled 72,402 NAV rows with zero
executable-cap violations, incorrect locked-excess exclusions, negative cash
or RED additions. The reviewers observed all 28 focused
portfolio/abstraction tests passing. No semantic correction remains. The
durable registry conclusion is supported only inside this tested research
envelope, not as production certification or universal optimality. Exact
pushed-SHA CI is deliberately left to the terminal coordinator workflow rather
than claimed by this review.
