status: COMPLETE
task_id: JOB83R-JOB1-FREEZE-AND-JOB2-ENTRY-GATE-20260916
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: d7d093614c457f027020489a9115b8cb4a011197
dispatch_parent_commit: 3f854a81e6a7e1d0e421f47b2e1634e88b2a584f
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB83R

use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/data/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/performance/SKILL.md, SKILLS/profit_sum/SKILL.md, SKILLS/release/SKILL.md, SKILLS/research/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

skill_scope_note:
- Full Run Two safety/workflow inheritance is retained.
- No cleanup/archive campaign is authorized; cleanup-research-artifacts is safety inheritance only.
- No release/production promotion is authorized.
- No model optimization is authorized in JOB83R; optimize/release are inherited but must not change Job1 or tune Job2 parameters.

authority:
- README.md
- AGENTS.md
- CENTRAL/ROADMAP.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- RESULTS/JOB80R_JOB1_FINAL_RESEARCH_CONTRACT_AND_RETAINED_TRADE_LEDGER_20260915.md
- RESULTS/JOB81R_JOB1_ALPHA_STRENGTH_AUDIT_20260916.md
- RESULTS/JOB82R_RAPID20_GLOBAL_DENOMINATOR_AND_CAUSAL_STACKING_ALPHA_RESEARCH_20260916.md
- DATA/derived/job1_final/job80r_final_research_contract_20260915/job1_research_contract.csv
- DATA/derived/job1_final/job80r_final_research_contract_20260915/unique_signal_registry.csv.gz
- DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz
- DATA/derived/job1_alpha_research/job82r_rapid_denominator_stacking_20260916/

user_decision:
- User explicitly accepts Job1 as complete and authorizes transition to Job2.
- Cross-lane M50 x Rapid20 stacking/confirmation belongs to Job2, not Job1.

objective:
Perform the Run Two cross-job transition cleanly:
1. Formally freeze/close Job1 research without changing any Job1 selector, tier, exit policy, label, or accounting semantics.
2. Establish the Job2 ownership/entry contract, explicitly moving causal M50 x Rapid20 stacking/confirmation into Job2 while keeping M50 and Rapid20 base lineages frozen and separate.
3. Execute the required Job2 entry-gate audit for TW-G / Market Safety source/PIT/freeze readiness using incremental reads and currently available materialized data. Materialize/reconcile currently available source panels where already supported by repo/data inputs, but do not invent missing sources.
4. Produce an exact next execution sequence for Job2. Do not run portfolio allocation/NAV until the Market Safety/G entry gate is explicitly ready.

PHASE 0 — FORMAL JOB1 FREEZE

Freeze the current Job1 research state from JOB80 plus the diagnostic evidence of JOB81/JOB82.

Frozen Job1 base contract:
Monster50:
- Radar: `B_PARENT_REFERENCE`
- Core: `B_SOFT_W0.5_S3.50`
- High-Precision: `NOT_ASSIGNED`
- retained policy: `M50_TERMINAL_40BD`

Rapid20:
- Radar: `D93_8_PARENT_UNCAPPED`
- Core: `REFINE_S_R0.450_V2.500_D36_ON`
- High-Precision: `W_V2.100_R0.750_D36_ON`
- retained policy: `D46-MAX-T40-20BD`

Shared Job1 freeze semantics:
- Universe -> Select -> Entry -> Profit/Hold/Exit -> Independent Trade Ledger is complete for research.
- Nested tier memberships and unique-signal registry semantics remain exactly as JOB80.
- Profit_Sum remains NON_PORTFOLIO independent-trade arithmetic only.
- No G-conditioned alpha, allocation, sizing, NAV, capital competition, or compounding belongs to Job1.
- 2026 remains sealed.
- Research/source/PIT blockers remain explicit and do NOT reopen Job1 alpha research.
- JOB82 causal stacking evidence is not inserted into the Job1 base contract.

Create or update the smallest appropriate canonical Job1 freeze artifact under the existing MODEL/CENTRAL architecture. If modifying an existing authority artifact, obey backup skill first. Label the frozen research state explicitly:
`JOB1_RESEARCH_COMPLETE_FROZEN__RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED`.

PHASE 1 — JOB2 OWNERSHIP CONTRACT

Follow CENTRAL/ROADMAP.md Job2 ownership:
`Market Safety / G -> Crash -> Recovery -> Allocation / M -> Sizing -> Portfolio / daily NAV`

Add the user-authorized Job2 cross-branch layer:
`Frozen Job1 branch signals -> causal stacking / cross-lane confirmation -> downstream Job2 branch/allocation decisions`.

Stacking ownership rules:
- Stacking belongs to Job2 from this transition forward.
- It may consume ONLY frozen Job1 tier/event identity unless a later separately authorized Job2 research task expands inputs.
- It must not modify or retune M50/Rapid20 base selectors or exit policies.
- JOB82 candidate evidence is retained as research evidence, especially the M50-anchored Rapid-HP recent confirmation family.
- No symmetric future-looking +/- window may become a live rule; any formal stacking rule must remain causal.
- Stacking is G-independent at this stage. G-conditioned alpha-rule interaction remains Job4 ownership per ROADMAP.
- Job2 may later use stacking as cross-branch confirmation/priority/allocation evidence, but JOB83R does not choose capital weights.

Create a concise machine/human-readable Job2 entry/ownership contract under the existing MODEL/Job2-style structure or nearest canonical equivalent. Do not invent a second competing authority path.

PHASE 2 — TW-G / MARKET SAFETY ENTRY-GATE AUDIT

ROADMAP requires TW-G source/PIT/freeze questions to be closed before formal Job2 portfolio work.

Use incremental targeted reads only. At minimum inspect current TW-G foundation/contract, current materialization manifests/outputs, current source trust policy, and exact existing status pointers. Do NOT rely on stale remembered counts.

Reconcile exactly:
- conceptual sensor count
- currently materialized sensor count
- materially populated historical PIT panel count
- missing/unmaterialized count
- any permanently blank/not-applicable sensors
- operational date coverage
- source/provenance/PIT class for each sensor or sensor family
- formula/threshold status: frozen vs unresolved
- dependencies required for GREEN/YELLOW/ORANGE/RED daily state
- whether current TW-G can generate a deterministic complete historical daily G ledger for 2017-2025 without fabricated fills

If repo/data already contains source material that can deterministically materialize missing panels under current contracts, materialize/reconcile it within this job using the data/research skills. Do not use downstream strategy performance to infer missing data or taxonomy.

If any sensor/source remains unavailable:
- fail closed for that sensor
- record exact missing source/panel, years, required fields, available_at/PIT rule, expected canonical output path, and whether free/public retrieval is possible under current policy
- do not substitute static/current values or synthetic zeros

Do not broad-rescan Run One. Do not open 2026 strategy outcomes.

PHASE 3 — JOB2 GATE CLASSIFICATION

Classify TW-G readiness into exactly one of:
- `JOB2_G_GATE_READY`: enough contract-complete and data-complete historical PIT inputs exist to produce the intended TW-G daily state without fabricated fills.
- `JOB2_G_GATE_RESEARCH_PROXY_READY`: deterministic research-proxy G ledger can be produced, but formal PIT/source certification remains blocked; portfolio research may proceed only if explicitly labeled proxy and ROADMAP/governance permits it.
- `JOB2_G_GATE_BLOCKED`: required historical panels are materially missing enough that even a defensible research-proxy G ledger is incomplete.

Do not call contract completeness data completeness.
Do not relax source/PIT blockers merely to advance Job2.

PHASE 4 — JOB2 EXECUTION SEQUENCE

Produce a concise ordered Job2 plan based on actual gate state. Preserve these ownership boundaries:
A. Market Safety / TW-G source and historical daily ledger closure.
B. Causal stacking / cross-lane confirmation formalization using frozen Job1 events.
C. Crash state / crash permission.
D. Recovery.
E. Allocation / M and branch-priority interaction.
F. Sizing / add-reduce.
G. Portfolio execution + daily NAV / independent yearly 1,000,000 TWD simulations for 2017-2025.

Do not automatically execute B-G in JOB83R. JOB83R is the transition + entry-gate job.

For each next block, specify:
- owner
- frozen upstream inputs
- exact unresolved questions
- required artifacts/data
- stop condition / user gate

PHASE 5 — STATUS / HANDOFF PACKAGE

Update `CENTRAL/CURRENT_STATUS.md` replace-not-append so it clearly states:
- Job1 research is COMPLETE and FROZEN.
- Job1 formal source/PIT/release blockers remain documented but no longer imply alpha research is open.
- Job2 is now the active mainline.
- Stacking belongs to Job2.
- Exact TW-G entry-gate classification.
- Exact next authorized gate after JOB83R.

Produce:
- canonical Job1 frozen research contract/status pointer
- Job2 entry/ownership contract
- TW-G sensor/source readiness matrix
- exact Job2 entry-gate decision
- concise transition result `RESULTS/JOB83R_JOB1_FREEZE_AND_JOB2_ENTRY_GATE_20260916.md`
- a compact baton/handoff artifact if the existing governance has a canonical handoff location; otherwise keep the result + CURRENT_STATUS sufficient and do not proliferate files.

agent_policy:
- Reuse ONE existing/reused suitable coordinator/research executor only.
- Do not create, spawn, or dispatch any new agent/subagent/worker.
- If direct resume is unavailable, use compact baton/state handoff to an already-existing suitable context only.
- Same lineage/domain/stage must reuse existing context where possible.

boundaries:
- Job1 base is frozen; no M50/Rapid Select/Entry/Exit retuning.
- No new Job1 High-Precision M50 rule.
- Stacking ownership moves to Job2; do not rewrite Job1 to contain it.
- No G-conditioned alpha-rule tuning in Job2; that remains Job4.
- No allocation/sizing/NAV optimization in JOB83R.
- No Job3/Job4/Job5 work.
- No 2026 strategy prices/outcomes/validation/tuning.
- No release/production promotion.
- No cleanup/archive campaign.
- Incremental reads only; no broad repo or Run One scan.
- Preserve formal M50/Rapid source/PIT blockers.

terminal_recommendation_exactly_one_of:
- JOB83R_JOB1_FROZEN_JOB2_G_GATE_READY
- JOB83R_JOB1_FROZEN_JOB2_G_PROXY_GATE_READY
- JOB83R_JOB1_FROZEN_JOB2_G_GATE_BLOCKED
- JOB83R_TRANSITION_BLOCKED

completion: JOB83R_JOB1_FREEZE_AND_JOB2_ENTRY_GATE_COMPLETE | JOB83R_JOB1_FREEZE_AND_JOB2_ENTRY_GATE_BLOCKED | JOB83R_JOB1_FREEZE_AND_JOB2_ENTRY_GATE_FAILED