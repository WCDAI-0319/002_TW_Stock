# Job4.5 compound-return / Action10 / capital-routing / early-exit reopen

status: USER_AUTHORIZED_REOPEN
task_id: JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929
task_class: research_optimize
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User authorization and corrected objective

On 2026-09-29 the user explicitly authorized continuing Job4.5 and corrected its terminal objective.

The strategy is a long-horizon investment model. Candidate ranking has ONE optimization KPI:
- maximize 2017-2025 compounded terminal wealth, equivalently the geometric annual return from the same annual-return chain.

Do not use a multi-objective Pareto utility over return, MDD, turnover, tracking error or action burden to select the winner. Those remain diagnostics/guards only.

Operational feasibility is a hard constraint:
- maximum ROUTINE actions per trading day <= 10;
- this is a per-day maximum, not an annual or daily average;
- mandatory risk-reduction/exit actions may exceed the routine budget only when independently labeled and justified by the inherited governance exception;
- the exception must not be used for ordinary rebalance, replacement, profit-taking, entry or discretionary Add/Reduce.

No simultaneous-holdings-count <=10 constraint exists.

## Research problem

The prior Job4.5 downstream throttle reduced actions but the best low-action family still remains far above the user's <=10/day requirement. Do not solve this only by truncating an existing high-churn target list.

Research the upstream causes of action generation while preserving the fixed Job4 V4 signal architecture and closed research knowledge:

1. POOL / ENTRY COMPRESSION
   - reduce weak-name admission and low-value churn using lawful decision-time evidence;
   - reuse retained FRONT/Select/conviction evidence before proposing any new mechanism;
   - do not reopen closed generic FRONT/Select research merely under a new name.

2. SAME-DAY CAPITAL ROUTING
   - when multiple lawful candidates compete for finite capital, rank/fund the highest-value opportunities first;
   - preserve fixed V4 signal semantics while changing the allocation/routing layer only as needed;
   - explicitly study funding displaced from weak names into stronger names.

3. RESIDUAL BAD-STOCK EARLY EXIT
   - identify decision-time deterioration in already-held weak names and release capital earlier when evidence supports it;
   - reuse prior BACK/lifecycle/deterioration evidence first;
   - only test residual mechanisms not already closed or exact compatibility of retained mechanisms on the V4 carrier.

4. REPLACEMENT / NO-TRADE INTERACTION
   - suppress small target/rank changes that create pointless churn;
   - require a meaningful replacement advantage before selling one acceptable holding merely to buy another;
   - test interaction with capital routing and early exit rather than optimizing each mechanism independently.

2024 and 2025 are primary failure-diagnostic cohorts for weak-name dilution, funding/routing and bad-stock persistence. They are NOT live year features and no year-specific rule is allowed. 2019 remains a useful non-target diagnostic. Final ranking is always the full 2017-2025 compounded objective.

## Evaluation

For every serious survivor:
- report compounded terminal wealth / geometric return over 2017-2025 as the sole ranking metric;
- report per-day routine action distribution including maximum, p95, mean and days >10;
- hard reject any candidate with routine max >10;
- separately report mandatory risk-exit exception counts/days;
- report 2024/2025 attribution: weak-name admissions avoided, bad holdings exited earlier, capital released, destination of released capital and resulting return delta;
- report yearly returns, MDD, turnover, cost sensitivity, idle cash, tracking error and G/RED/no-leverage/accounting only as diagnostics/guards;
- 5/10/25 bps may remain cost sensitivities. Do not create a weighted score from them. Use the existing central research cost convention consistently for primary ranking and disclose it exactly; cost-family robustness is diagnostic.

The winner is the lawful Action10-compliant candidate with the highest full-horizon compounded result. If no candidate satisfies <=10/day without destroying the strategy, return evidence-backed failure plus the nearest lawful frontier and root cause; do not silently relax the action limit.

## Boundaries

- Preserve JOB4_RESEARCH_BASELINE_V4 alpha/signal architecture unless a proven implementation defect requires a separate gate.
- Preserve G/RED/no-leverage portfolio accounting.
- Preserve continuous fractional-equivalent research accounting.
- Exact same-day market capacity/order-book/fill is external execution uncertainty, not a research hard gate.
- No paid historical execution data.
- No 2026 outcomes.
- No Freeze/production.
- No Job5/6.
- No calendar-year identity as a live rule.
- No closed-research rerun: consult RESEARCH_KNOWLEDGE_REGISTRY and retained evidence first.
- Do not optimize action count by arbitrary output truncation without testing upstream pool/entry/routing/exit/replacement causality.

## Completion

Continue autonomously through the full same-Job Job4.5 envelope. Complete interaction analysis across the four mechanisms above, deterministic guards, 2017-2025 replay, action10 compliance, 2024/2025 causal attribution, independent review and terminal Jev ranking after deterministic filtering when available.

Terminal success requires ONE research finalist selected by full-horizon compound return among candidates satisfying max routine actions <=10/day, ready for a separate user Freeze decision. A small finalist set is allowed only if exact compound results are indistinguishable within deterministic numerical tolerance, not because of invented preference weights.
