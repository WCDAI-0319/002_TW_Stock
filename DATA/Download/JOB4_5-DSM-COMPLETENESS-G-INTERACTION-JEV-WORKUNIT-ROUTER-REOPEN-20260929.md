# Job4.5 DSM completeness + G interaction + Jev work-unit router reopen

status: USER_AUTHORIZED_REOPEN
task_id: JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User authorization

Three ordered linked work units inside the same Job4.5 corrective envelope:
W1 = detailed dispatch-vs-result completeness audit.
W2 = G x DSM interaction research to repair weak years without year-specific live rules.
W3 = implement work-unit-level AI routing using Jev advisory triage plus deterministic floors and reuse-first agent/thread orchestration.

W3 routing infrastructure must become usable early enough to route W1/W2. W1 defines the corrected research space before W2 closes. Final integration follows all three. No Freeze/production/Job5/6/2026 authority.

## Preserve current evidence

- RESULTS/JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929.md
- DATA/derived/job45_dynamic_state_machine_20260929/terminal_manifest.json
- candidate_terminal_summary.csv, matched_seven_cell_causal_matrix_results.csv, architecture_gap_decomposition.csv under that derived directory.

Measured discovery to preserve: DSM_K1 70.838978x / 60.5409% at 10bps; K3 21.938524x / 40.9364%; K5_GSCALED 14.611508x / 34.7133%; K5 7.627618x / 25.3266%. K1 has 2020 -30.43%, 2021 +543.62%, worst annual MDD -59.66%, only 14 entries / 1 replacement / 0 weak exits. K8/K10/expansions were rejected under the tested same-day G/lifecycle contraction semantics because >10 actions were required. That is NOT a user holdings-count cap. Action10 limits daily human orders, not holdings. No user YELLOW/ORANGE 1% per-stock ceiling exists.

# W3 — Jev work-unit AI router + reuse-first orchestration

Upgrade current task-level runtime recommendation into work-unit-level advisory routing. Extend existing Jev seam rather than create a parallel adviser.

Each material work unit records at minimum: work_unit_id, parent_task_id, goal, task_type, complexity, semantic_ambiguity, interaction_depth, governance_risk, evidence_conflict, dependencies, recommended_model_class, recommended_reasoning, minimum_model_floor, downgrade_allowed, escalation_triggers, jev_confidence_or_uncertainty, deterministic_override, effective_model_and_reasoning, routing_reason, reused_agent_or_thread, reuse_handle_or_baton_pointer, new_agent_reason_if_any.

Deterministic minimum intent:
- mechanical hash/CI/format/table/filter: Luna/Medium when adequate;
- deterministic replay with fixed semantics: Luna/Medium or GPT-5.6 Sol/Medium;
- bounded semantic research / causal reconciliation: >= GPT-5.6 Sol/Medium;
- PIT semantic ambiguity / hard causal / cross-module semantic transfer: >= GPT-5.6 Sol/High;
- architecture, >=3 materially interacting modules, contradictory evidence, architecture-ceiling attribution, terminal architecture integration: GPT-6 Sol/High.
- deterministic guards/tests/hashes outrank Jev. User runtime override is authoritative.

Use/extend tools/jev_checkpoints.py and CENTRAL/SKILL_ROUTING_POLICY.json. Add typed work-unit routing decision/checkpoint only if needed and keep backward compatibility. If Jev credential is unavailable, deterministic floors still route the work and record jev_unavailable; absence of Jev must never default architecture work to Luna.

Agent/thread reuse is mandatory per CENTRAL/WORKSPACE_POLICY.md Agent Reuse And Parallel Dispatch. Before new agent creation, resume a trustworthy same-lineage/same-domain child/thread when available using delta-only instructions and exact pointers. If unavailable, use the smallest compact baton. New agent only for independent domain/review, intentional reset, or unavailable/failed/untrustworthy prior agent. Workers do not recursively spawn cascades.

Record reused-handle count, new-agent count, reason for each new agent, compact-baton/repeated-context size where practical, and whether parallel scopes are genuinely independent. Do not optimize raw agent count; optimize useful context reuse.

W3 acceptance: routing schema/policy, deterministic floor/escalation/fallback tests, Jev-unavailable fallback, user-override precedence, reuse-first tests, and one routing manifest for W1/W2. No daemon/watcher/new controller tier. Jev never owns Freeze/PIT certification/job transition/destructive cleanup.

# W1 — Dispatch-vs-result completeness audit

Perform requirement-by-requirement comparison of the authorized DSM ingress/dispatch + exact Run1 pointers versus actual terminal implementation/tests/results. Produce machine-readable matrix: requirement_id, original_intent, exact_source_pointer, implemented_semantics, tested_candidates/cells, result, COMPLETE/PARTIAL/MISINTERPRETED/OMITTED/INFEASIBLE/SUPERSEDED, evidence, materiality, required_followup.

Suspected gaps to verify rather than assume:

1. HOLDINGS RANGE / K SEARCH
- Action10 does not imply holdings <=10.
- Base K 1..10 was a search neighborhood; bull/strong-opportunity expansion up to 15 was authorized as hypothesis.
- Audit whether K8/K10/K12/K15 were unfairly eliminated because implementation demanded all G contraction orders same day.
- Distinguish exposure reduction from position-count liquidation. Determine whether holdings >10 can coexist with <=10 daily actions without violating inherited G semantics.
- Audit missing K2/K4/K6/K7/K9 and lawful >10 states using coarse-to-fine search.

2. STATE-MACHINE ACTIVATION
- K1 only 14 entries / 1 replacement / 0 weak exits.
- Identify authorized mechanisms that were tested-but-inactive versus structurally unreachable or omitted: Entry/Hold hysteresis, D58/D63/D69/D72 weak proof, winner persistence, challenger replacement, ignition/breadth expansion, allocation weighting.

3. RUN1 TRANSFER FIDELITY
- exact D72 versus generic 5/3 hypothesis;
- BALANCED_ADDON unmapped;
- D58/D62/D63/D69/D72/D73/D74 reusable semantics versus approximations;
- OpportunityQueue/ReplacementEngine fidelity;
- recover exact retained state/materialization before inventing new sources.

4. CONCENTRATION ROBUSTNESS
- K1 strongest-year dependence;
- strongest-code / cluster dependence;
- complete K1/K2/K3/K4/K5 curve;
- strongest-year-excluded and strongest-code/cluster-excluded diagnostics where causally valid;
- exact 2021/2024/2025 code/trade contribution behind extreme returns.

5. BULL EXPANSION / IGNITION
- Was opportunity breadth meaningfully active or only a candidate flag?
- Were expansion candidates performance-tested or rejected before meaningful performance?
- Identify lawful alternative contraction semantics already allowed by G; do not weaken G without authority.

6. IDLE CASH
- verify G_REQUIRED / OPPORTUNITY_REQUIRED / AVOIDABLE definitions and whether concentration masks opportunity scarcity.

7. 50% CAGR GAP
- distinguish broad architecture improvement from single-year/single-code concentration and identify missing conditions that materially change the ceiling.

W1 ends with prioritized missing-condition registry, not a winner.

## W1 hard closure loop — Audit -> Repair -> Verification

W1 is NOT complete when gaps are merely listed.

For every material requirement classified PARTIAL, MISINTERPRETED or OMITTED:
1. identify the smallest lawful corrective work unit;
2. reuse existing evidence/code/agent/thread first;
3. repair semantics/implementation where needed;
4. replay only affected cells/dependencies unless a changed semantic dependency requires broader replay;
5. rerun deterministic guards and update the requirement coverage matrix;
6. close the item only as COMPLETE, VERIFIED_INFEASIBLE, or OUTSIDE_AUTHORITY_USER_GATE.

A material gap that remains testable inside the active Job4.5 envelope MUST be repaired/tested autonomously before W1.5 begins. Do not stop merely to report it.

INFEASIBLE requires exact evidence showing why no lawful in-envelope implementation/test path remains. If another lawful implementation exists, continue to it.

SUPERSEDED items preserve evidence and require no replay unless a current dependency revives them under an allowed condition.

If repair changes shared semantics that invalidate downstream prior cells, mark those cells stale and replay the affected dependency closure before proceeding.

Only stop for the user when correction would require authority outside this envelope, such as weakening/changing protected G semantics beyond authorized interaction, Freeze/production, Job5/6, 2026 access, destructive unique-evidence disposition, or another reserved user decision.

W1.5 may start only after all material W1 rows are COMPLETE, VERIFIED_INFEASIBLE, SUPERSEDED_WITH_NO_CURRENT_DEPENDENCY, or OUTSIDE_AUTHORITY_USER_GATE.


# W1.5 — K1 weak-year root-cause attribution

This work unit is mandatory after W1 completeness audit and before W2 G x DSM tuning.

Goal: determine WHY DSM_K1 performs poorly in weak years/regimes before assigning the defect to G. Do not tune G until this attribution is complete.

Primary diagnostic years include 2019, 2020, 2022 and any other materially weak K1 year identified by same-convention comparison. 2021/2024/2025 are positive controls. Year identity is diagnostic only and must never enter live rules.

For every weak year, decompose at least:
- selection/ranking error: wrong stock became K1 versus stronger lawful alternatives available at the same decision time;
- concentration error: selected name was reasonable but K1 concentration amplified an ordinary miss;
- G exposure/timing error: G allowed too much exposure during deterioration, reduced too late, or prevented useful participation/re-entry;
- entry timing / ignition error;
- hold persistence / hysteresis error;
- weak/no-follow-through proof failure and whether an observable earlier exit existed;
- challenger/replacement failure: stronger lawful candidate appeared but did not displace incumbent;
- opportunity scarcity versus avoidable missed opportunity;
- exit timing / winner-loss asymmetry;
- action-budget interaction;
- cost/execution sensitivity where material.

Required counterfactual diagnostics must remain PIT-safe for promotable conclusions. Hindsight/oracle may be used only as labeled upper bounds to identify where value was lost, never as a live feature.

For each weak year produce a causal waterfall / attribution matrix identifying the dominant loss stage(s), evidence strength, whether the cause is shared across multiple years/regimes, and the lawful repair family. Compare with positive-control years so a repair does not destroy the mechanism that created 2021/2024/2025 gains.

Explicitly answer:
1. Is the weak year primarily a G problem, selection problem, concentration problem, lifecycle problem, replacement problem, or interaction?
2. Would K2/K3 or dynamic K have reduced the loss using only information available then?
3. Did a stronger challenger exist while the losing K1 position remained held?
4. Did observable deterioration precede the realized loss enough to support earlier exit?
5. Did G state/transition contain useful information before the loss?
6. Which causes repeat across years and therefore justify a global live rule?

W1.5 terminal artifact: machine-readable weak-year causal attribution matrix + concise root-cause report. W2 may only tune G dimensions supported by W1.5 evidence; non-G causes must be routed to the appropriate DSM mechanism rather than forced into G.

AI routing floor:
- deterministic trade/code/year attribution extraction: GPT-5.6 Sol/Medium or Luna/Medium only when semantics are fixed;
- causal interpretation across selection/concentration/G/lifecycle/replacement: GPT-6 Sol/High;
- final cross-year root-cause synthesis: GPT-6 Sol/High.

# W2 — G x DSM interaction / weak-year repair

Test whether one unchanged, year-agnostic DSM can condition concentration/slots/allocation/hold/exit/replacement/participation on observable G state to improve weak regimes/years while preserving compound wealth. Do not optimize separate live rules for individual years.

Required matched interaction families:
- G state x K/concentration;
- G state x total exposure utilization;
- G state x entry threshold;
- G state x hold tolerance / weak proof;
- G state x challenger replacement hurdle;
- G state x winner persistence;
- G state x opportunity breadth / bull expansion;
- G transition velocity/direction if already lawful/retained.

Use weak years only as diagnostics. Same rule across 2017-2025. Existing G sensors/semantics remain source of state. Do not reopen generic closed G research; this is matched G x DSM interaction. No hindsight/year identity/2026/leverage.

Important hypothesis to test, not assume: K1 may be too concentrated in some G states while K3/K5 dilute winners globally. A G-conditioned concentration state machine may occupy the middle: concentrate when G/opportunity supports it, diversify/reduce slots/exposure when G is fragile, and broaden only when G + opportunity + action feasibility permit.

Daily human actions remain <=10 TOTAL but are not a holdings-count cap. If immediate G compliance requires >10 orders for a high-K book, identify the exact G invariant and whether an already-authorized exposure-level mechanism can comply without same-day full liquidation. If not, report architecture conflict rather than treating all K>10 as intrinsically invalid.

W2 evaluation: sole primary ranking remains 2017-2025 same-chain compound wealth at central cost convention. Mandatory diagnostics: yearly returns, strongest-year-excluded compound, strongest-code/cluster attribution, MDD, G-state attribution, K distribution by G, total actions/day, idle-cash categories, 5/10/25bps serious-survivor sensitivity, 2019/2020/2021/2024/2025, 0050. Higher wealth that is hidden single-year/code concentration must be explicitly maturity-blocked rather than silently promoted.

# Work-unit routing for this task

- W3A routing policy/schema/tests: architecture/governance => GPT-6 Sol/High floor.
- W1A exact coverage extraction: GPT-5.6 Sol/Medium; escalate High on ambiguity.
- W1B Run1 transfer fidelity: GPT-5.6 Sol/High.
- W1C concentration/strongest-code diagnostics: GPT-5.6 Sol/Medium; architecture interpretation => GPT-6 Sol/High.
- W1D G/Action10/K semantics audit: GPT-6 Sol/High.
- W2A G x K/exposure interaction design: GPT-6 Sol/High.
- W2B bounded fixed-semantics replay: Luna/Medium or GPT-5.6 Sol/Medium.
- W2C lifecycle/replacement G interactions: GPT-5.6 Sol/High.
- W2D integrated ceiling/robustness review: GPT-6 Sol/High.
- terminal coordinator integration: GPT-6 Sol/High.

Jev advises each unit; deterministic floors are binding minima.

# Agent reuse plan

Before new agents, inspect resumable handles/threads from just-completed DSM and earlier same-domain Run1/G work. Preferred reuse: DSM G/K/capital worker -> W1D/W2A/W2B; Run1 lifecycle/Replacement worker -> W1B/W2C; ceiling/attribution worker -> W1C/W2D; prior independent semantic reviewer may be resumed for final adversarial review if independence is preserved. If unavailable, use compact batons with exact pointers; do not resend full history. Every new agent needs recorded reason.

# Completion

Complete only when: W3 routing + deterministic floors + reuse-first orchestration is implemented/tested and used where runtime supports it; W1 detailed intent-vs-result matrix and prioritized missing-condition registry complete; material in-envelope omissions/misinterpretations tested or dispositioned; W2 matched year-agnostic G x DSM study complete on corrected space; holdings count and Action10 kept distinct; K1 strongest-year/code/cluster attribution complete; Run1 transfer fidelity/unreachable mechanisms classified; same-convention terminal comparison covers V4, prior A10, DSM K1/K3/K5 and serious corrected DSM/G survivors; deterministic PIT/leakage/G/RED/cash/no-leverage/accounting/no-2026 guards pass; Jev terminal ranking only after deterministic filtering when available; independent semantic/adversarial review confirms no material original condition silently dropped; exact-SHA CI and terminal sync; stop before Freeze/production/Job5/6/2026.

Do not stop merely because one branch fails. Continue through remaining lawful in-envelope paths.