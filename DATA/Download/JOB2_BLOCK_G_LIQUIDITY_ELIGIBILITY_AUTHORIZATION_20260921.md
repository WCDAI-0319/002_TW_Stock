status: USER_AUTHORIZED_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB
uses_2026_outcomes: false

# Job2 Block G — authorize PIT-safe liquidity eligibility filter

User selects option 1: authorize a PIT-safe liquidity eligibility filter as a Block G execution-layer rule.

## Boundary
- This filter belongs only to Portfolio/Execution eligibility.
- It MUST NOT alter frozen Job1 Select, Entry, Profit, or Exit definitions.
- It MUST NOT use future suspension, delisting, missing-row, exit, return, or outcome knowledge.
- It MUST use only information available by the candidate decision/entry time.
- COMPOSITION_027, current LIGHT_SWITCH_015, frozen Job1 identities, and sealed 2026 remain unchanged unless later Job2 terminal revalidation explicitly reopens only the allowed block.

## Required research
Construct and compare bounded PIT-safe liquidity-eligibility Candidates using decision-time-known trading/liquidity status and source-backed historical observability.
At minimum include:
1. no-filter research baseline;
2. minimal eligibility rule sufficient to exclude identities lacking a defensible executable path;
3. one or more bounded robustness variants if the exact threshold has a material tradeoff.

Prefer binary/status-based rules over performance-fitted liquidity thresholds where possible.
Do not tune the filter from knowledge of the 28 future shortfall events themselves except to diagnose the failure mode; candidate features and thresholds must be defined from decision-time observables and evaluated across the full 2017-2025 period.

## Acceptance criteria
Select the simplest robust Candidate that:
- eliminates material G=0 executable cap shortfalls without fabricated fills;
- preserves honest actual economic exposure accounting;
- does not materially degrade YEARLY_RESET wealth without compensating execution robustness;
- has deterministic source/PIT provenance and explicit available_at semantics.

Report excluded identities/opportunities by year and reason, return impact, MDD, utilization, turnover, idle cash, and any remaining locked exposure.

## Continue automatically
After selecting the Block G execution-eligibility Candidate:
1. rerun true stateful daily Portfolio/NAV;
2. produce final 2017-2025 YEARLY_RESET NT$1,000,000 -> year-end table;
3. revalidate LIGHT_SWITCH_015 under the true portfolio engine; reopen only Stage-2 light-switch if materially dominated;
4. perform bounded in-envelope Job2 refinement only if materially indicated;
5. produce Job2 final package and stop only at the actual lifecycle Freeze/cross-Job user gate.

Emergency same-day fictional liquidation and intentional temporary G-cap breach remain NOT authorized.