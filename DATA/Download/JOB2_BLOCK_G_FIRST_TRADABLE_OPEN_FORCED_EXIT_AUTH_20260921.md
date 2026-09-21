status: USER_AUTHORIZED_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB
uses_2026_outcomes: false

# Job2 Block G — FIRST_TRADABLE_OPEN_FORCED_EXIT authority

Authorize an execution-honest treatment for positions that cannot be sold when G requires exposure reduction to zero.

## Rule
- If a held frozen lot has no source-backed tradable market row at the session when G requires reduction, do NOT fabricate a sale.
- Keep the lot in NAV as involuntary locked exposure, marked with the last decision-time observable valuation until a new source-backed tradable observation appears.
- While required G cap is zero, prohibit all new buys and all discretionary exposure expansion.
- Submit the locked lot for forced liquidation at the first source-backed tradable open.
- Use that first observable open as the execution price unless the recovered execution contract proves a more specific source-backed rule.
- Record locked gross exposure separately from executable/tradable exposure; do not hide it by redefining G, NAV, or gross.

## Interpretation
This is not an intentional G-cap breach. The target G cap remains zero; any positive locked exposure is classified as involuntary non-executable exposure caused by market unavailability.

## Candidate comparison
Evaluate at minimum:
1. NO_FILTER + FIRST_TRADABLE_OPEN_FORCED_EXIT
2. OBSERVABLE_20D + FIRST_TRADABLE_OPEN_FORCED_EXIT
3. any simpler decision-time liquidity filter already tested that materially improves robustness when combined with this rule.

Do not performance-fit a new threshold from the 11 known events. Use only already-defined decision-time filters plus this execution semantic.

## Acceptance
Select the simplest robust execution Candidate that:
- has zero fabricated same-day exits;
- has no unresolved execution shortfalls after first-tradable handling;
- preserves explicit target G cap and separate actual locked exposure accounting;
- has deterministic source-backed execution timing;
- does not materially sacrifice YEARLY_RESET wealth without compensating execution robustness.

## Terminal chain
After a valid Portfolio/Execution Candidate is obtained:
1. run final true stateful 2017-2025 YEARLY_RESET AUM/NAV profit_sum;
2. report yearly start NT$1,000,000 -> year-end values plus MDD/utilization/idle cash/turnover/locked exposure diagnostics;
3. revalidate LIGHT_SWITCH_015 on the true portfolio engine and reopen only Stage-2 light-switch if materially dominated;
4. run bounded in-envelope refinement only if materially indicated;
5. produce Job2 final package and stop only at lifecycle Freeze/cross-Job user gate.

Preserve COMPOSITION_027, frozen Job1, and sealed 2026.