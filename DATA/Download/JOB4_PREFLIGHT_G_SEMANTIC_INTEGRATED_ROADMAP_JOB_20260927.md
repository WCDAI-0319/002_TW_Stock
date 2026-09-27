# JOB4 Prefight Lifecycle Repair + G Semantic Completeness + Pre-Execution Integration

status: USER_AUTHORIZED_TRANSITION
task_id: JOB4-PREFLIGHT-G-SEMANTIC-INTEGRATED-ROADMAP-JOB-20260927
task_class: large_feature
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
transition_from_job: JOB3
transition_to_job: JOB4
mainline_job: JOB4
execution_scope: ROADMAP_JOB
authority_mode: GOVERNANCE_TRANSITION
uses_2026_outcomes: false
bootstrap_preflight_transition_required: true

## User authorization

On 2026-09-27 the user explicitly authorized one combined outer transaction that must:

1. permanently repair the fragmented post-terminal preflight lifecycle;
2. incorporate the newly agreed G semantic-completeness/source-rescue governance;
3. cross JOB3FBM into Job4 using FRONT_MIDDLE_BACK as the mandatory Job3 incumbent, not as a Freeze;
4. execute Job4 through its terminal pre-execution decision package;
5. STOP at the Job4 -> Job4.5 user gate.

This authorization does NOT authorize Job4.5 execution, Freeze, production promotion, Job5, Job6, or opening 2026 strategy outcomes.

## Exact starting state

Expected origin/main:
aa84b3fb05754bef76847ef0c989d7516587f520

Expected origin/gpt-dispatch parent before publication of the matching transition READY:
46e60f126ee8b7309d746d6c47290b127b57e58e

Starting canonical state:
- Job3 research COMPLETE at JOB3FBM.
- FRONT_MIDDLE_BACK is RESEARCH_CANDIDATE / PIT_PROXY_RESEARCH_ONLY.
- Job4 Roadmap semantics are already defined in CENTRAL/ROADMAP.md.
- Job4 is not yet activated.
- Current do_job_preflight.ps1 requires an ACTIVE Job Contract and therefore cannot consume a legal post-terminal cross-Job transition directly.
- .codex/config.toml selects gpt-6-astra with high reasoning.

## Runtime

GPT coordinator:
- GPT-5.6 Sol / High.

Codex:
- GPT-6 Astra / High for preflight semantics, G architecture/source governance, cross-module causal analysis, integration, and terminal decision package.
- Luna may be used only for bounded mechanical scans, hashes, fixtures, repetitive validation, or high-volume deterministic transforms when semantically safe.

Agents:
- coordinator owns all canonical mutations, integration, contract changes, and final conclusions;
- if child agents are supported, use at most two read-only workers in parallel:
  A. G source/PIT rescue and semantic-overlap audit;
  B. benchmark-capture/interaction independent review.
- workers must not write the same authority/model/result paths or spawn cascades.
- if child-agent resume is available, reuse before replacement.

Jev:
- apply TASK_START_CONTEXT, MULTI_PATH_NEXT_ACTION when applicable, BLOCKED_PRECHECK before outer blocking, MODEL_READINESS, DATA_READINESS, INTERACTION_REVIEW, TERMINAL_UNRESOLVED_RISK, NEXT_RUNTIME_RECOMMENDATION;
- invoke when available, otherwise record explicit deterministic fallback/skip;
- Jev never authorizes transition, source/PIT certification, Freeze, or model truth.

# Block 0 — One-time bootstrap and permanent preflight lifecycle repair

The existing preflight cannot legally begin this cross-Job transition from a terminal Job3 contract. This is the final authorized bootstrap for that defect.

## 0A. Bootstrap rule

Before normal do-job execution, if the current canonical preflight stops solely because this exact transition READY references a terminal Job3 contract / current JOB3 authorization:

- treat this ingress as explicit user authorization for a one-time scoped bootstrap repair;
- do not start Job4 research before the repaired preflight obtains the RUNNING lock;
- mutate no model/data/result evidence in the bootstrap;
- scoped backup first;
- repair the lifecycle code + policy + regression tests only;
- push the bootstrap repair to main and require exact-SHA governance CI success;
- rebind the SAME remote READY pair to that exact new main SHA, preserving task_id, transition metadata, objective, boundaries, and ingress identity;
- do not create a second task;
- then immediately rerun normal preflight, acquire RUNNING, and continue the same outer ROADMAP_JOB without yielding for another user command.

This one-time rebind exists only to escape the current circular defect and must not remain necessary after the permanent repair.

## 0B. Permanent authority mode

Add a first-class transition mode to canonical preflight, named:

GOVERNANCE_TRANSITION

Normal/default dispatch semantics remain fail-closed and unchanged.

A transition dispatch is legal only when ALL are true:

- authority_mode == GOVERNANCE_TRANSITION;
- explicit transition_from_job and transition_to_job are present;
- task id and user authorization ingress are bound to the READY pair;
- current Job Contract is terminal, not ACTIVE;
- no conflicting active task exists;
- transition_from_job equals current MAINLINE_AUTHORIZATION.mainline_job and terminal contract mainline_job;
- transition_to_job is a Roadmap-legal user-approved next phase for this task;
- uses_2026_outcomes matches current authorization and remains false here;
- task scope cannot silently Freeze/promote/delete unique evidence/open 2026;
- exact dispatch base equals main HEAD at normal task start;
- RUNNING lock is acquired BEFORE target-job canonical authority/model research mutation.

After RUNNING:
- first canonical work unit activates the target Job Contract and MAINLINE_AUTHORIZATION for the same task;
- subsequent work remains under that one ROADMAP_JOB lock.

Normal active-job mode:
- still requires matching ACTIVE contract;
- cannot use transition mode as a generic bypass.

## 0C. Required regression cases

At minimum test:

1. normal READY + matching ACTIVE contract => EXECUTE;
2. normal READY + terminal contract => STOP;
3. GOVERNANCE_TRANSITION + explicit user authorization + exact from/to + terminal contract => EXECUTE;
4. missing/incorrect user authorization ref => STOP;
5. transition_from mismatch => STOP;
6. illegal/unsupported transition_to => STOP;
7. conflicting active task => STOP;
8. 2026 mismatch => STOP;
9. transition cannot authorize Freeze/promotion/quarantine deletion implicitly;
10. RUNNING lock occurs before target Job canonical mutation;
11. after repair, a future post-terminal governance/Job transition does not require a separate activation commit;
12. stale main/dispatch base still fails closed.

Update WORKSPACE_POLICY / relevant governance authority so this is one canonical supported path, not a hidden exception.

# Block 1 — Activate Job4 under the same RUNNING outer lock

After repaired preflight succeeds:

- activate this exact task as the Job4 ROADMAP_JOB;
- MAINLINE_AUTHORIZATION.mainline_job = JOB4;
- Job4 authorized = true only for this outer contract;
- Job4.5 remains false/unauthorized;
- Job5/Job6 remain unauthorized;
- 2026 remains sealed;
- FRONT_MIDDLE_BACK is the mandatory incumbent/champion starting candidate, not Frozen and not automatically accepted as final;
- preserve Job1/Job2 frozen evidence and completed Job3 evidence.

Do not introduce a separate Job4 activation task.

# Block 2 — G Semantic Completeness Governance

The user intent is NOT to bolt a video-derived mini-model onto G.

Requirement:

Existing G should be at least as semantically complete as the three broad pre-crash families below while remaining materially stronger through its existing Taiwan/global breadth, volatility, macro, fundamentals, leverage, crowding, crash, and recovery architecture.

Build a canonical semantic-completeness matrix with, at minimum:

- concept family;
- concept/signal;
- current TW-G exact sensor(s);
- semantic-equivalent sensor(s);
- source/PIT state;
- historical usable interval;
- overlap/dedup semantic key;
- whether current G fully covers the concept;
- whether the concept is only architecturally present but data-inactive;
- genuine gap requiring a new candidate/sidecar;
- double-counting risk;
- proposed disposition.

## 2A. Credit / lending / financial stress

Must cover or explicitly gap:

- US high-yield OAS / credit spread;
- investment-grade/Treasury spread;
- SLOOS lending-standard tightening;
- funding stress;
- broad financial conditions;
- Taiwan liquidity/default/deleveraging context.

Known incumbent mappings include P2.1, P2.2, P2.3, P2.4, P2.5-P2.7, P4.8. Verify against current authority; do not rely on this ingress as source truth.

## 2B. Market breadth / participation / hidden fragility

Must cover or explicitly gap:

- 50DMA/200DMA breadth;
- advance-decline trend;
- new-high/new-low;
- equal-weight vs cap-weight divergence;
- top-contribution concentration / leader dependence / leader fragility;
- defensive-vs-offensive sector rotation.

Known incumbent architecture includes P1.7-P1.14. Several are currently data/PIT incomplete; distinguish semantic existence from operational contribution.

Defensive rotation appears to be a genuine gap unless current evidence proves an exact equivalent. Prefer a PIT-safe Taiwan construction from existing dated universe/industry/price data where defensible; global sector rotation may remain context/sidecar if source semantics or PIT are weaker.

## 2C. Valuation / leverage / speculation / sentiment

Must cover or explicitly gap:

- Taiwan valuation / ERP;
- margin leverage;
- options/warrant speculation;
- IPO speculative activity;
- unprofitable-stock mania;
- crowding/funding mismatch;
- US CAPE structural valuation;
- US margin debt / investor leverage;
- investor sentiment excess such as AAII, or a clearly documented alternative semantic candidate if exact free history is unavailable.

Known incumbent architecture includes P7.1-P7.10 and P2.5. Do not silently treat a new US series as the same sensor or inherit an old weight.

## 2D. G design principle

Separate:

FAST RISK / CURRENT DETERIORATION
- credit;
- breadth;
- volatility;
- liquidity;
- cross-asset disorder.

STRUCTURAL VULNERABILITY
- valuation;
- leverage;
- speculation;
- crowding;
- sentiment.

Do NOT implement:
CAPE high => automatically lower G.

Instead test whether structural vulnerability improves the interpretation/timing of fast deterioration, especially:

- earlier legitimate risk reduction before severe drawdown;
- fewer false brakes in healthy bull regimes;
- no year-specific fitting.

Any new G semantic candidate is challenger/sidecar first. The frozen incumbent remains mandatory champion. No new input inherits an old slot/weight without explicit semantic-equivalence certification.

# Block 3 — Free/Public Source Rescue

Use reuse-first acquisition:
1. existing current repo bytes/hashes;
2. archived project evidence / Run One read-only evidence where exact lineage exists;
3. official/free external source;
4. Tier B/C only under current source acceptance policy.

Never reacquire data already present and verifiable.

## 3A. SLOOS — high priority direct incumbent rescue

Current G already owns P2.4 sloos_tightening.

Official route:
https://www.federalreserve.gov/datadownload/Choose.aspx?rel=SLOOS

The Federal Reserve DDP currently exposes downloadable SLOOS chart data / all observations. Validate exact required series, historical observation coverage, release timestamps/available-at mapping, revision behavior, and next Taiwan decision eligibility.

Goal:
extend/repair P2.4 historical decision-time coverage if evidence supports it.

Do not create a duplicate SLOOS sensor.

## 3B. FINRA US margin debt — new leverage candidate

Official route:
https://www.finra.org/rules-guidance/key-topics/margin-accounts/margin-statistics

FINRA states margin statistics are monthly, generally published in the third week following the reference month, and offers historical download beginning January 1997.

Treat as a new US leverage candidate / structural-vulnerability sidecar unless semantic governance explicitly assigns a new slot.

Required:
- capture exact historical data;
- document units, breaks, reporting-rule changes, publication convention, and available-at treatment;
- prove or conservatively fail closed on decision-time mapping;
- do not use 2026 strategy outcomes. 2026 source/publication metadata may be used only for source-chain validation if allowed by current data policy.

## 3C. Shiller/Yale CAPE — structural valuation candidate

Primary free academic source:
https://www.econ.yale.edu/~shiller/data.htm

The source provides U.S. stock-market/CAPE data with long monthly history.

Required:
- validate raw downloadable lineage and formula/fields;
- assess historical revision/vintage/available-at risk;
- do not certify PIT merely because the current file reconstructs old months;
- if exact historical release/vintage timing cannot be proven, retain research-only/sidecar status rather than fail-open.

## 3D. HY OAS archive limitation

Current G already has P2.1 us_hy_oas.

FRED/ICE route:
https://fred.stlouisfed.org/series/BAMLH0A0HYM2

Current FRED/ICE notes state that starting April 2026 the series retains only three years of observations.

Therefore:
- first search preserved repo/Run One snapshots/hashes for older official FRED history;
- then examine auditable archive/vendor routes allowed by Tier B/C policy;
- do not pretend current FRED alone reconstructs 2017-2025;
- never duplicate P2.1 merely to bypass missing history.

## 3E. Taiwan breadth

For P1.7-P1.14:
- reuse existing TWSE/TPEx daily security/lifecycle data first;
- reconstruct survivorship-safe PIT panels where feasible;
- exact universe membership/date availability is mandatory;
- if full reconstruction is not defensible, preserve explicit NA/gap status.

## 3F. AAII / sentiment

Do not assume complete free 2017-2025 historical data exists.

Search/validate free historical chain. If unavailable:
- keep exact AAII candidate source-incomplete;
- optionally evaluate a distinct free sentiment concept only as a separately named semantic challenger;
- no proxy may inherit AAII identity.

# Block 4 — Job4 Benchmark-Capture Root Cause

Start from existing exact Job3 lineage and reuse existing replays/code.

Do not rerun from zero unless hash/semantic/timing/PIT incompatibility makes reuse invalid.

Mandatory diagnostic anchors:
- 2019 FMB 18.71% vs 0050 36.13%, residual about -17.42 pp;
- 2024 FMB 16.34% vs 0050 49.28%, residual about -32.94 pp;
- 2025 FMB 7.72% vs 0050 38.05%, residual about -30.33 pp.

These years are diagnostics only, never live features or fitting keys.

Quantify non-double-counted contribution to each residual gap from:

1. OUTER G / participation:
   - allowed G cap;
   - actual gross utilization;
   - idle cash/opportunity loss;
   - legal bounded exposure counterfactuals;
   - distinguish risk control from false braking.

2. UNIVERSE / SELECTOR / BENCHMARK CAPTURE:
   - universe miss;
   - selector miss;
   - target-allocation miss;
   - market/industry/size drivers where PIT-safe.

3. CONCENTRATION / CAPITAL ROUTING:
   - effective holdings;
   - top score cohort capital;
   - remaining loser dilution;
   - score quality vs transform strength.

4. LIFECYCLE:
   - winner under-participation;
   - weak-stock capital persistence;
   - only contemporaneously observable proposals may become executable.

5. INTERACTIONS:
   - G x selection;
   - G x concentration;
   - selection x concentration;
   - concentration x lifecycle;
   - G x concentration x lifecycle;
   - include G semantic/source changes only after standalone effects are established.

6. COST/EXECUTION:
   - diagnostics only in Job4;
   - do not optimize execution policy here.

# Block 5 — G Incumbent vs Challengers

The goal is BOTH:

EARLY RISK DETECTION
and
FALSE-BRAKE REDUCTION.

Use the current/frozen G as mandatory incumbent.

Test only source/PIT-admissible, year-agnostic bounded challengers supported by semantic completeness and attribution.

At minimum compare as evidence permits:

- incumbent G;
- incumbent + repaired currently-defined sensors (source rescue only);
- incumbent + breadth completeness where repaired;
- structural-vulnerability sidecar/challenger;
- supported interaction/gating formulation between structural vulnerability and fast risk;
- no-G/full-G only as diagnostics/upper bounds where already lawful, never as automatically deployable candidates.

Do not tune thresholds solely against portfolio return.

Candidate acceptance requires broad causal and robustness evidence, including:
- 2017-2025 yearly-reset;
- 2022 downside/control behavior;
- strongest-year exclusion;
- target-year exclusion diagnostics;
- adjacent parameter/neighborhood stability where parameters exist;
- MDD;
- false-brake rate / lost upside;
- risk-event timing;
- G utilization / idle cash;
- source/PIT state;
- no meaningful deterioration hidden by one strong year.

# Block 6 — Job4 Alpha/Exposure Integration

Integrate only supported Job3 FMB components and supported Job4 G/selection/concentration/lifecycle findings.

Required matched factorial/ablation must make interaction residual visible; do not attribute all improvement to one module after integration.

No Add/Reduce, hysteresis, no-trade scheduling, action budgets, target-delta thresholds, batching, liquidity execution priority, or execution-cost optimization. Those remain Job4.5.

Use a single year-agnostic rule across 2017-2025.

No future winner labels, future return, MFE/MAE, perfect exit, post-exit outcomes, or benchmark hindsight in live logic.

# Block 7 — Full Job4 Robustness / Finalist Decision Package

Before Job4 completion:

- complete 2017-2025 YEARLY_RESET replay;
- exact 0050 yearly comparison;
- module and interaction ablation;
- strongest-year exclusion;
- diagnostic exclusion of 2019/2024/2025 without fitting to them;
- adjacent-parameter stability;
- MDD/downside;
- G state/utilization/false-brake metrics;
- concentration/effective holdings/leader exposure;
- turnover/action burden/cost sensitivity as diagnostics only;
- PIT/source readiness dimension-by-dimension;
- reproducible exact lineage/hashes;
- independent/adversarial review when available.

Job4 output:
- one PRE-EXECUTION FINALIST if evidence clearly supports one; OR
- up to three materially different trade-off finalists if genuinely unresolved.

Do not Freeze.

If no challenger robustly improves the incumbent architecture, retaining incumbent components is valid.

# Block 8 — Terminal state

Produce at minimum:

- RESULTS/JOB4_PREEXECUTION_INTEGRATION_20260927.md
- machine-readable terminal manifest JSON;
- G semantic completeness matrix;
- G source/PIT rescue matrix;
- benchmark-capture attribution matrix;
- G challenger comparison;
- interaction/ablation matrix;
- yearly-reset comparison;
- exact lineage/source manifest;
- unresolved risk/readiness summary.

Terminal authority:
- Job4 COMPLETE;
- PRE-EXECUTION FINALIST or <=3 trade-off finalists recorded;
- Job4.5 unauthorized;
- Freeze unauthorized;
- Job5/6 unauthorized;
- 2026 sealed.

Stop at:
JOB4_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5

Do not publish or execute Job4.5 READY.

## Preflight/terminal validation

Required:
- scoped backup before governance/workflow/model authority mutation;
- preflight lifecycle regressions;
- focused G/source/PIT tests;
- research/replay tests;
- model-version/model-reference/repository ownership audits as applicable;
- rule audit;
- workspace hygiene;
- git diff --check;
- legal terminal finalize path;
- exact pushed-SHA governance CI success;
- matching terminal dispatch ACK.

## Agent output discipline

If workers are used:
- each produces one compact evidence baton/result only;
- coordinator verifies and integrates;
- no duplicated broad repo summaries;
- no concurrent mutation to authority/model files.

## Outer BLOCKED rule

Do not stop because one G source or challenger fails.

Continue all lawful in-envelope alternatives.

Outer BLOCKED is legal only after:
- blocked prerequisite is exact;
- attempted paths are recorded;
- every remaining in-envelope path is proven non-actionable;
- required unblock evidence is explicit;
- BLOCKED_PRECHECK is invoked or deterministically skipped with reason.

