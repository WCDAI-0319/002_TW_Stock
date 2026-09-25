# Job3 Information Expansion — T86 PIT Gate

status: USER_AUTHORIZED_BOUNDED_POST_JOB3_EVIDENCE_TASK
task_id: JOB3-INFORMATION-EXPANSION-T86-PIT-GATE-20260925
mainline_job: JOB3
execution_scope: TASK
uses_2026_outcomes: false

## Purpose

Job3 Rescue is terminal and remains immutable. Job4 is NOT authorized.

This is a separately governed, bounded evidence-only drill-down authorized by the user after Job3 Rescue concluded that:
- the 2019/2024/2025 leader opportunity set exists inside the frozen signal carrier;
- current decision-time ranking/routing/sizing/lifecycle features cannot close the formal 0050 gaps;
- official TWSE T86 historical schema is reachable, but historical use is blocked until the project-wide forward-PIT trust gate is satisfied.

The task answers only:

1. Can TWSE T86 be upgraded to FORWARD_PIT_CERTIFIABLE under DATA/PROJECT_DATA_TRUST_POLICY.md?
2. If yes, can same-source 2017-2025 T86 be reconstructed as HISTORICAL_VERIFIED_RECONSTRUCTION?
3. If yes, does institutional-flow data add measurable decision-time information beyond ret20, before any new Rescue or Job4 work is authorized?

No model Freeze/promotion is permitted in this task.

## 2026 seal clarification

2026 STRATEGY OUTCOMES remain sealed.

This source-certification task MAY inspect a current 2026 T86 source observation strictly for:
- endpoint/source availability;
- schema and units;
- raw snapshot capture;
- retrieval/publication/available-at timing;
- source identity/provenance;
- deterministic normalization/replay;
- revision/overwrite/missing/outage semantics.

It MUST NOT inspect or use 2026:
- strategy trades;
- strategy NAV/PnL/performance;
- future-winner/hit labels;
- MFE/MAE;
- benchmark-relative strategy outcomes;
- 2026 price-return labels for feature evaluation.

The 2026 forward capture must remain isolated from 2017-2025 candidate research.

## Governance synchronization

Before substantive work:
- incremental read only;
- backup affected canonical governance/data authority files;
- synchronize CENTRAL/ACTIVE_JOB_CONTRACT.json and CENTRAL/CURRENT_STATUS.md to this bounded T86 Information Expansion gate;
- preserve Job1/Job2 freezes and the terminal Job3 Rescue package unchanged;
- do not reopen Job3 Rescue conclusions;
- do not start Job4.

At terminal, record that Job3 Rescue remains terminal and Job4 remains unopened.

## T0 — Forward PIT certification

Use the free official TWSE T86 route already identified in:
DATA/derived/job3_rescue_20260924/t86_source_gate_20260925.json

Expected source family:
TWSE T86 institutional investor buy/sell net.

Build the complete deterministic forward chain required by DATA/PROJECT_DATA_TRUST_POLICY.md:
- exact source identity and request contract;
- one immutable retained raw capture with SHA256;
- retrieval timestamp;
- source publication/available-at semantics;
- normalized canonical schema with explicit units;
- deterministic capture -> normalize -> replay path;
- schema/version evidence;
- fail-closed handling for missing/outage/empty response;
- revision/overwrite policy;
- conservative decision-time rule, normally observation at trading day t usable no earlier than t+1 unless source evidence proves stricter timing;
- tests demonstrating no same-day lookahead.

One complete deterministic chain may certify forward PIT when policy requirements are satisfied; do not invent a multi-cycle requirement unless T86-specific evidence makes it necessary.

Required verdict:
FORWARD_PIT_CERTIFIABLE
or
FORWARD_PIT_CAPABLE_PENDING_EVIDENCE with exact blocker.

If forward certification fails, stop the information-value path and terminalize this bounded task with the exact blocker. Do not relax the trust policy.

## T1 — Historical reconstruction gate

Only if T0 = FORWARD_PIT_CERTIFIABLE:

Reconstruct same-source T86 for 2017-2025 using the free official route.

Required checks:
- coverage by trading date/security;
- schema/unit continuity;
- deterministic replay;
- retained source/provenance/hash evidence;
- future-field isolation;
- conservative availability timing;
- revision treatment;
- explicit NA/gap/censoring rules;
- no outcome-derived filling.

Required verdict:
HISTORICAL_VERIFIED_RECONSTRUCTION
or
HISTORICAL_FAIL with exact blocker.

If historical reconstruction fails:
- classify T86 as FORWARD_ONLY_SHADOW where appropriate;
- do not run 2017-2025 decision-time feature or NAV research;
- terminalize with the exact blocker.

## T2 — Bounded institutional-flow feature construction

Only if T1 passes.

Use 2017-2025 only.

Construct a small interpretable, PIT-safe feature family. Prefer normalized flows so cross-sectional comparison is meaningful. At minimum evaluate:
- foreign investor net flow;
- investment trust net flow;
- total institutional net flow;
- short and medium cumulative windows such as 5-session and 20-session;
- normalization by same-day/trailing canonical turnover or another defensible decision-time scale.

Dealer flow may be retained as a secondary diagnostic, not automatically promoted into the combined score.

All T86 observations for day t must obey the certified earliest-use timestamp.

No year/date identity, future return, future winner, future MFE, benchmark-leader label, or 2026 observation may enter a live candidate.

## T3 — Information-value / separability test

Use the already materialized Job3 leader audit labels only as diagnostic outcomes; never as inference inputs.

Measure for 2019/2024/2025 and available control years:
- rank correlation / AUC or equivalent;
- top-decile/top-quartile leader enrichment;
- incremental separability beyond ret20;
- missingness/coverage;
- stability across years;
- industry/lane concentration where relevant.

Use bounded one-factor ablation:
- existing RET20_PRIORITY_ONLY as incumbent reference;
- strongest defensible T86-only score;
- RET20 + T86 combined score.

Do not giant-grid weights/windows. Use a small pre-declared neighbourhood only if the center formulation shows real incremental information.

## T4 — Pure-ranking stateful NAV ablation

Only if T86 shows non-trivial incremental separability.

Hold fixed:
- frozen universe;
- frozen Select eligibility;
- Entry;
- Exit;
- G / LIGHT_SWITCH_015;
- OBS10;
- frozen sizing/add-reduce semantics;
- execution;
- no leverage/per-code caps/shared cash.

Change only capital priority/ranking.

Run 2017-2025 YEARLY_RESET NAV for:
- T86-only priority;
- RET20 + T86 priority;
- existing RET20_PRIORITY_ONLY reference.

Report:
- annual returns / year-end wealth;
- formal 0050 excess;
- 2019/2024/2025 gap closure;
- MDD;
- utilization / idle cash;
- turnover;
- cap invariants;
- leader funded rate / funded-notional share / initial funded fraction where available.

This is an information-value test, not a Rescue witness search and not a model promotion.

## T5 — Decision package

Required human-readable result:
RESULTS/JOB3_INFORMATION_EXPANSION_T86_PIT_GATE_20260925.md

Required durable evidence under:
DATA/derived/job3_t86_pit_gate_20260925/

Update canonical source/data authorities only when supported by evidence:
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
and any exact source-specific contract needed for deterministic replay.

Terminal conclusion must be exactly one of:

A. T86_FORWARD_GATE_BLOCKED
   - exact missing evidence and no historical use.

B. T86_FORWARD_CERTIFIED__HISTORICAL_FAIL
   - forward-only shadow; no historical model use.

C. T86_HISTORICAL_RECONSTRUCTION_VERIFIED__NO_INCREMENTAL_INFORMATION_VALUE
   - Job3 Rescue conclusion remains unchanged.

D. T86_HISTORICAL_RECONSTRUCTION_VERIFIED__INCREMENTAL_INFORMATION_VALUE_SUPPORTED
   - quantify information/NAV increment;
   - do NOT reopen Rescue or start Job4 automatically;
   - next gate is explicit user decision between a bounded upstream-alpha Rescue reopen and Job4.

## Continuous execution

Run T0 -> T5 continuously inside this one TASK lock.

Do not return progress-only checkpoints.
Do not stop after source capture, historical materialization, separability, or a single ablation.
Only stop at the first logically terminal gate above or a genuine external dependency that cannot be resolved inside this task.

Do not start Job4.
Do not inspect 2026 strategy outcomes.
