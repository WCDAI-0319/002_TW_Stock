status: USER_AUTHORIZED_DECISION
task_id: JOB2-ROADMAP-CONTINUATION-TRUST-DOCTRINE-RECONCILE-THROUGH-G-20260919
scope: SAME_RUNNING_ROADMAP_JOB
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# Job2 lifecycle Freeze authority

The user explicitly authorizes lifecycle Freeze of Job2 using the selected final execution candidate:

- G composition: COMPOSITION_027
- Stage-2 light switch: LIGHT_SWITCH_015
- Allocation: EQUAL_SCORE_BASELINE
- Sizing: UNCAPPED_EQUAL_M_BASELINE
- Liquidity eligibility: OBSERVABLE_10D
- Locked-exposure execution: FIRST_TRADABLE_OPEN_FORCED_EXIT

## Freeze basis

The final fixed cross-candidate review in
RESULTS/JOB2_FINAL_CROSS_CANDIDATE_REVIEW_20260921.md established that:

- NO_FILTER, OBSERVABLE_5D, OBSERVABLE_10D, and OBSERVABLE_20D all have zero material target-cap shortfalls under FIRST_TRADABLE_OPEN_FORCED_EXIT.
- OBSERVABLE_10D leads the full 2017-2025 YEARLY_RESET primary wealth metric among the fixed candidates.
- OBSERVABLE_10D also has the least-negative mean and worst MDD in that fixed comparison.
- Relative to NO_FILTER, OBSERVABLE_10D materially reduces locked lots while retaining a simpler rule than OBSERVABLE_20D.
- The lower 2025 result versus NO_FILTER is accepted as a diagnostic trade-off and must not trigger retroactive threshold tuning inside Job2.
- OBSERVABLE_20D is not selected because its stricter restriction does not preserve the primary wealth/drawdown advantage and has a worse 2025 result.

## Required lifecycle actions

1. Freeze the above Job2 candidate as the canonical Job2 result.
2. Preserve COMPOSITION_027, LIGHT_SWITCH_015, frozen Job1 Select/Entry/Profit/Exit, and all existing Job2 no-promotion decisions.
3. Record the final fixed candidate matrix as decision evidence.
4. Update canonical current status / model authority / relevant Job2 result pointers as required by existing governance.
5. Complete terminal lifecycle synchronization for this SAME RUNNING ROADMAP_JOB.
6. Do not open Job3, create a new task, or use 2026 outcomes.
7. After Job2 Freeze is durably complete, stop at the Job2 -> Job3 user gate.

## Job3 carry-forward note

Do not execute this work inside Job2. Carry forward for Job3:
- Run One -> Run Two attribution / reconciliation across 2017-2025;
- explicit 2025 deep-dive;
- interaction analysis across Alpha, G, liquidity eligibility, capital competition/allocation, and execution semantics;
- investigate the monotonic 2025 degradation from NO_FILTER -> OBS5 -> OBS10 -> OBS20 without using it to retro-fit Job2.

The inherited market panel remains PIT_PROXY_RESEARCH_ONLY; preserve that limitation exactly. Freeze means lifecycle/model decision Freeze for Job2, not a claim of formal PIT-certified live performance.
