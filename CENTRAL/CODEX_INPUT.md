status: BLOCKED
task_id: JOB2-AUTONOMOUS-CONTINUATION-A5-THROUGH-G-20260919
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: fe341ac6a34af57b9fcc41c77bcd251d5b79fdd4
dispatch_parent_commit: d5001dea099c12a0114ab797199b033b89d295d3
mainline_job: JOB2
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2CONT
additional_skills: global:implement,global:tdd,global:code-review,global:diagnosing-bugs

objective:
Continue Job2 autonomously from the current Block-A P5/P7 breadth blocker. First durably synchronize the user's newly approved Job2 autonomy decisions, then execute JOB2A5 P5/P7 semantic-source/breadth closure. If and only if Block A reaches evidence-backed formal G release, continue in the SAME RUNNING task through Job2 Blocks B-G, including permitted cross-block recursive optimization, until Job2 reaches its Roadmap conclusion package or a genuine contract-defined blocker/user gate.

exact_authority:
- CENTRAL/ACTIVE_JOB_CONTRACT.json
- CENTRAL/ROADMAP.md#Job-2
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/ARCHITECTURE.md
- MODEL/LATEST_MODEL.md
- MODEL/JOB1_RESEARCH_FREEZE.yaml
- MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- RESULTS/JOB2A4_TWG_DATA_TRUST_ALIGNMENT_AND_FORMAL_G_RELEASE_CLOSURE_20260919.md
- RESULTS/JOB2A3_TWG_TRUST_POLICY_RELAXATION_RECONCILIATION_20260919.md
- RESULTS/JOB2A2_TWG_FORMAL_G_RELEASE_GATE_DECISION_PACKAGE_20260919.md

phase_0_user_authority_sync:
The following decisions are explicitly user-approved and supersede narrower prior wording where it conflicts. Apply them minimally to CENTRAL/ACTIVE_JOB_CONTRACT.json and the smallest canonical lifecycle/workflow authorities needed for consistency before substantive work. This sync is not a user gate and must not terminate the task.

1. Candidate semantics:
- Use one unified concept: Candidate.
- AI may autonomously create, modify, retain, compare, combine, replace, and reject Candidates inside the active Job.
- Candidate creation/promotion/retention is NOT a user gate merely because it is a Candidate.
- Eliminate the special user-gated "Managed Candidate promotion" concept/wording where it conflicts with this decision.
- Candidate lifecycle must remain reproducible and traceable under existing Module Version/dependency/PIT rules.
- Freeze remains a user decision.
- An irreducible material trade-off with no evidence-backed clear choice remains a user decision.
- Do not silently equate Candidate with Freeze/current. Preserve whatever pointer/version mechanics are required for unambiguous current-vs-candidate truth.

2. Job2 recursive optimization authority:
- Within Job2, Blocks B-G belong to one integrated stacking/safety/capital/portfolio optimization space.
- AI may cross-compare, iterate, backtrack, retune, recombine, and recursively optimize B-G parameters/Candidates based on full-stack evidence.
- A locally best block result does not have to remain fixed if another B-G combination yields a better integrated result.
- Job1 frozen alpha identities/rules remain fixed: do not retune/reopen Monster50 or Rapid20 Job1 Select/Entry/Profit/Exit frozen rules.
- Job4 remains the owner of G-conditioned changes that reach back into Job1 alpha modules or otherwise cross the frozen Job1 boundary.
- No 2026 outcomes.

3. Execution/capital autonomy:
- Within real-world, PIT-safe, legally/operationally feasible constraints, AI may autonomously optimize Job2 execution/capital policies rather than defaulting to the most conservative convention.
- Optimization objectives must consider total return, capital utilization, MDD/downside, robustness/stability, and execution feasibility; do not optimize a single KPI blindly.
- Real-world facts/constraints are NOT free optimization knobs: fees, taxes, available-at timing, executable price knowledge, settlement/cash availability, slippage facts/models, and other market/accounting facts must be evidence-based and cannot be selected merely because they improve backtest results.
- If multiple feasible execution policies exist, compare them as strategy Candidates; choose/iterate autonomously unless an irreducible material trade-off remains.

phase_0_consistency:
- Update reserved_user_decisions so Candidate creation/promotion is no longer reserved; Freeze remains reserved.
- Update research/autonomy wording so new Candidate directions inside Job2 B-G may be researched and compared autonomously when they remain inside functional-module ownership/frozen boundaries.
- Preserve cross-Job transition as a user gate.
- Preserve exact architecture/module ownership and fail closed on a true topology/frozen-boundary change.
- Do not create a new agent/subagent/worker.

block_a5_p5_p7_closure:
Start from the JOB2A4 evidence-backed blocker. Pursue P5 and P7 only as needed to satisfy the selected Balanced Engine-Aligned Candidate-B formal G predicate.
Required behavior:
1. Incremental read only. Do not full-repo rescan.
2. Enumerate exact P5/P7 sensors, their current trust states, formulas/semantics, timing/available-at requirements, weights, and the minimum coverage contribution needed for the complete-year breadth gate.
3. Search/recover/materialize exact-source or semantic-equivalent source/proxy paths authorized by ACTIVE_JOB_CONTRACT.
4. Prefer primary/official deterministic sources where available. A semantic-equivalent path must document canonical sensor mapping, timing alignment, units/scale, definition continuity, revision behavior, historical interval, and forward reproducibility.
5. The approved continuous-forward-chain doctrine applies: once the forward chain is verified and continuous, same-source historical bulk reconstruction is allowed without historical repeated-capture formality; known errors/discontinuities/unavailable intervals remain explicit.
6. Do not promote from URL existence, vague source-family similarity, or favorable backfill. Unknown remains NA/fail-closed.
7. Materialize enough deterministic historical evidence to recompute daily P5/P7 coverage and Candidate-B complete-year breadth.
8. Reconcile DATA trust state only when evidence passes canonical policy.
9. Recompute the 69-sensor, pool/year/row/formal readiness evidence after each justified closure batch.
10. If Candidate B passes, materialize the formal 2017-2025 G ledger/release artifact required by architecture and continue immediately into Blocks B-G.
11. If authorized paths are exhausted and Candidate B still fails, terminalize evidence-backed BLOCKED with exact residual P5/P7 sensors, missing evidence/source intervals, achieved coverage by year, and smallest next action. Do not ask the user merely because source work is difficult.

conditional_blocks_b_to_g:
These sections activate only after an evidence-backed formal G release exists.

B_CAUSAL_STACKING_CROSS_LANE_CONFIRMATION:
- Start from frozen Job1 Monster50/Rapid20 outputs and JOB2_ENTRY_OWNERSHIP_CONTRACT strong-prior evidence.
- Job2 may optimize only stacking/confirmation behavior; do not change frozen Job1 Select/Entry/Profit/Exit rules.
- Generate deterministic forward-safe stacking/confirmation Candidates, including but not limited to the retained M50-anchored Rapid high-precision family where justified.
- Parameters such as confirmation window, strength, precedence, overlap/duplicate handling, and stacking thresholds are Job2-owned and may be optimized.
- Use causal/PIT-safe inputs only.

C_CRASH:
- Use the strong-prior D5-style features -> D7-style generated candidate-stage/permission architecture where compatible, but do not treat old finite lookup schedules as authority.
- Research/compare Crash Candidates on false positives, crash protection, downside/MDD, missed upside, and execution feasibility.

D_RECOVERY:
- Research/compare Recovery Candidates without preset priority over Crash.
- Measure first/second-wave participation, recovery delay, false recovery cost, missed upside, MDD, and interaction with G/Crash.
- Preserve frozen G caps and state semantics.

E_ALLOCATION_M:
- M owns candidate ranking/distribution within allowed exposure; G is outer cap and does not rank.
- I remains neutral unless separately authorized by existing authority.
- Optimize allocation/branch-priority policies inside Job2 based on integrated evidence.

F_SIZING:
- Optimize sizing/add/reduce inside G/Crash limits.
- Never expand exposure beyond G cap; no leverage/short directional/derivatives directional exposure.

G_PORTFOLIO_DAILY_NAV_AND_2017_2025_EVALUATION:
- Build executable daily portfolio/NAV under evidence-based market/accounting constraints.
- Each calendar year independently starts Jan 1 with NT$1,000,000 and ends at year-end mark-to-market.
- Evaluate 2017-2025 yearly return, CAGR reference, MDD, capital utilization, idle cash, opportunity loss, turnover, exposure, crash behavior, losing-year behavior, G regime exposure, crash false positives, recovery delay, missed upside, and execution feasibility.
- Compare meaningful Candidate combinations, not only each block's local best.
- B-G may recursively iterate/backtrack based on full-stack evidence until convergence/clear robust frontier, subject to compute/time practicality and the frozen Job1 boundary.
- Avoid year-specific exceptions and avoid tuning to calendar identity.
- 2026 remains sealed.

optimization_and_selection_rule:
- AI may autonomously create and manage Candidates and eliminate clearly dominated/failing Candidates.
- Prefer evidence-backed Pareto improvement across return, downside, utilization, robustness, and execution.
- A clear robust winner may advance autonomously inside Job2.
- Do not stop merely because two Candidates differ; only PENDING when the remaining choice is a genuinely irreducible MATERIAL trade-off that the approved objectives/evidence cannot resolve.
- At Job2 conclusion, preserve meaningful finalists and present the Roadmap conclusion package. Freeze/cross-Job transition remains user-owned.

soft_checkpoints:
At each major block boundary and after material recursive changes:
- run applicable tests/data/PIT validation;
- run code-review for code/tooling changes;
- run Job-level drift check against objective, ACTIVE_JOB_CONTRACT, Job1 freeze, PIT/source/holdout, cumulative scope, architecture ownership, and 2026 seal.
PASS or REPAIRABLE_WITHIN_ENVELOPE => repair/recheck/continue automatically.
OUTSIDE_ENVELOPE => precise PENDING only for the exact unresolved decision.

outputs:
- updated ACTIVE_JOB_CONTRACT and minimal lifecycle/workflow authority sync for the three approved decisions
- A5 P5/P7 source/proxy mapping and evidence package
- updated DATA trust/coverage evidence only where justified
- formal G release/ledger if and only if Candidate B passes
- if G releases: reproducible Block B-G Candidate/evidence artifacts, integrated full-stack evaluation, and Job2 conclusion package
- RESULTS/JOB2_AUTONOMOUS_CONTINUATION_A5_THROUGH_G_20260919.md
- minimal CURRENT_STATUS synchronization at durable terminal state

verification:
- Candidate lifecycle/authority regression after phase_0 sync
- deterministic P5/P7 source/PIT/coverage reconciliation
- selected Candidate-B formal readiness tests
- no Job1 frozen-rule mutation
- no 2026 outcome/strategy leakage
- no downstream NAV/PnL/future-label feedback into upstream alpha
- module/reference/dependency audits
- repository ownership audit
- rule audit
- git diff --check
- workspace hygiene
- exact final main SHA governance.yml SUCCESS before terminal ACK

completion:
JOB2_AUTONOMOUS_CONTINUATION_COMPLETE
JOB2_AUTONOMOUS_CONTINUATION_BLOCKED
JOB2_AUTONOMOUS_CONTINUATION_FAILED

interruption_rule:
Do not stop after authority sync, A5 source discovery/materialization, successful G release, or any ordinary B-G block completion. Continue autonomously across B-G and permitted recursive iterations. PENDING is only for Freeze, cross-Job transition, an irreducible material trade-off, a true topology/frozen-boundary change, or another exact outside-envelope decision. External dependency/CI waiting uses INTERRUPTED. An exhausted evidence/source path is BLOCKED, not PENDING.
