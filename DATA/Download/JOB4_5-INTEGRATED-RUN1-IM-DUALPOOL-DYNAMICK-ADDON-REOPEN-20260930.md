# Job4.5 Integrated Run1 + I/M ownership + Dual-Pool + Dynamic-K + ADDON reopen

status: USER_AUTHORIZED_REOPEN
task_id: JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930
task_class: research_data
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

## User intent

Integrate the prior Run1/D72/D57/ADDON/Dynamic-K/G/Exit/Dual-Pool analysis package and the 2026-09-30 I/M ownership + dedup audit into one autonomous Job4.5 research chain.

Core user definitions:
- I = Information only: new information/events/news and their credibility/timeliness.
- M = fundamentals + momentum. Revenue/profit/financial quality AND price/volume/trend/relative strength/ignition belong to M subcomponents.
- Same evidence must not be disguised and rewarded repeatedly across layers.
- G = market/risk environment; G may condition how strict Select/Entry/Hold/Replacement/Exit/portfolio deployment is, but G does not own stock-specific Exit.
- Action10 = <=10 TOTAL human order actions/day. It is not a holdings-count cap.
- K is not a fixed single number. Number of holdings is an output of market state, opportunity quality/breadth, current portfolio load/quality, capital, G and Action10.
- Strong/credible ignition or confirmation may justify soft-slot expansion, subject to G/cash/Action10; it may not bypass hard risk or Exit.
- Add-on, candidate expansion, repeat-strength promotion and ordinary rebalancing must be distinct concepts and separately attributed.

No Freeze/production/Job5/6/2026 authority follows.

## Existing evidence to reuse first

Current Job4.5 terminal:
- RESULTS/JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929.md
- RESULTS/JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md
- RESULTS/JOB4_5-DSM-W15-K1-WEAK-YEAR-ROOT-CAUSE-20260929.md
- RESULTS/JOB4_5-DSM-G-INTERACTION-W2-REOPEN-20260929.md
- DATA/derived/job45_dsm_reopen_20260929/

Run1 exact/high-priority pointers:
- MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml
- RESULTS/RUN1_FINAL_AUTHORITY_RESOLUTION_DETAIL_20260909.md
- RESULTS/JOB2_BLOCK_E_D63_D65_D72_RECONSTRUCTION_20260920.md
- DATA/derived/job2_block_e/d63_d65_d72_reconstruction_20260920/
- Run1 original repo WCDAI-0319/001_stock-strategy, READ ONLY:
  - DATA/COMPANY_LOSS_MEMORY_EXIT_D72.md
  - CODE/n100_replay/company_loss_memory_exit_d72.py
  - DATA/INTEGRATED_V2_STACK_D73.md
  - DATA/RESEARCH_V2_FREEZE_D74.md
  - CODE/n100_replay/monster50_high_return_coverage_d57.py
  - DATA/REPEATED_LOSS_LOOP_D69.md
  - DATA/GIM_PORTFOLIO_GOVERNOR_D79B.md

Current scoring/allocation pointers:
- CODE/research/run_job4_im_addreduce_lifecycle.py
- CODE/research/run_job3_loser_dilution_three_stage.py
- CODE/research/run_job4_baseline_v2_salvage.py
- CODE/research/run_job4_capital_priority.py
- CODE/research/run_job4_target_weight_portfolio.py
- CODE/research/job45_g_dsm_interaction.py
- DATA/Download/IM_FACTOR_OWNERSHIP_DEDUP_AUDIT_20260930.md

Closed research is reused by verified pointer/hash before any rerun. Do not rebuild old research merely to rename it.

# Overall workflow

Execute one outer Roadmap-Job transaction with ordered work units:

W0 = work-unit routing / existing-agent reuse manifest
W1 = Run1 final authority + D72/D57/ADDON exact semantic closure
W2 = I/M ownership and dedup architecture closure
W3 = current score/ranking truth and add-on/rebalance attribution closure
W4 = Main-Signal Pool vs No-Signal Activation Pool design + matched implementation
W5 = Dynamic-K / G / Portfolio-Load / Portfolio-Quality interaction design
W6 = Exit / Replacement / Add-on integration
W7 = same-wallet integrated 2017-2025 replay, causal attribution, robustness and terminal review

Each material gap uses Audit -> Repair -> Verification. Merely listing a gap is not completion.
If a changed semantic invalidates downstream cells, mark them stale and replay the affected dependency closure only.

# W0 — routing and agent reuse

Use the already implemented work-unit router/Jev seam and existing Agent Reuse And Parallel Dispatch governance.

Required behavior:
- reuse trustworthy same-lineage/same-domain agent/thread first;
- delta-only continuation with exact pointers;
- compact baton if native resume unavailable;
- new agent only for independent domain/review or unavailable/failed/untrustworthy prior owner;
- no recursive agent cascades;
- one outer writer/lock owner.

Jev is advisory only. If unavailable, deterministic floors control:
- architecture, >=3 material module interactions, terminal integration: GPT-6 Sol / High minimum; Extra High recommended for coordinator/adversarial synthesis if runtime supports it;
- hard causal/cross-module semantic transfer: GPT-5.6 Sol / High minimum;
- bounded research/interpretation: GPT-5.6 Sol / Medium;
- fixed replay/hash/table/tests: Luna / Medium when adequate.

Record effective routing and reuse/new-agent reasons.

# W1 — Run1 final semantics, D72, D57 and ADDON closure

Goal: establish what the retained Run1 final stack actually was and what concepts are authority versus diagnostic/challenger, before current redesign.

## W1A — D72 exact semantics

Compare original Run1 D72 implementation/report against current Run2 reconstruction.

Must explicitly adjudicate:
- D72 is Exit overlay, not Entry block.
- Monster50 WEAK repeat can tighten D5 -> D3.
- ADDON remains D5.
- STRONG is excluded from D72 weak tightening.
- Recover and preserve original D5 predicate from Run1 code if present.
- Compare original D3 predicate/guard with the later Run2 D1/D3 <= -3% reconstruction; do not call them identical unless proven.
- Identify what cannot be faithfully represented by current pooled-code accounting versus identity/lot semantics.
- Do not use a generic 5/3 timer as exact D72 unless exact equivalence is proven.

## W1B — Run1 final integrated stack

Reconstruct the retained conceptual composition and status of:
- D31/D36 Select/Entry
- D42/D43 hold/profit/exit
- D44 early failure
- D68 crash permission
- D69 weak/addon repeated-loss permission
- D72 company-memory exit
- D73/D74 integrated/frozen research package
- later G/M/sizing work only as correctly scoped diagnostic/current component evidence

Do not compare legacy summed-trade-return percentages directly to current portfolio NAV CAGR without a matched replay.

## W1C — ADDON taxonomy and exact recoverability

Separate at least:
1. BALANCED_ADDON candidate-generation/entry tier.
2. D57 stronger ADDON / E3 ADDON filter and Coverage Bridge candidate expansion.
3. same-code repeat-confirmation capital promotion.
4. actual add-to-existing-position order.
5. generic target rebalance increase.

For each:
- source/authority;
- eligibility;
- whether it creates a new candidate, new identity, or increases an existing position;
- whether current carrier contains exact identities;
- whether it is live authority, retained challenger, diagnostic only, or unavailable;
- interaction with D69/D72/Exit.

Do not synthesize missing ADDON identities from hindsight.

W1 closure output:
- exact semantic matrix;
- authority/status matrix;
- migration gaps;
- smallest lawful repair units.
Material in-envelope gaps must be repaired and selectively replayed before W2.

# W2 — I/M ownership and dedup closure

User semantics are binding:
- I = Information only.
- M = Fundamentals + Momentum.

## W2A — evidence ownership map

Build a machine-readable lineage:
raw evidence -> transformed feature -> I/M subcomponent -> score use -> eligibility/filter use -> allocation use -> add/replacement use -> exit/risk use.

At minimum audit:
- revenue/fundamental confirmation;
- ret10/ret20/relative strength/volume/trend;
- tier identity;
- RADAR/Core/High Precision;
- ignition type;
- repeat confirmation;
- Run1 weak/addon state;
- G state.

Classify each repeated use:
- SAME_EVIDENCE_DUPLICATE_REWARD
- SAME_EVIDENCE_DIFFERENT_NONSCORING_ROLE
- LEGITIMATE_INTERACTION_TERM
- INDEPENDENT_NEW_INFORMATION
- UNRESOLVED

## W2B — semantic correction

Revenue/fundamental evidence belongs to M, not I.
If no independent information/news/event feed exists in the authorized current carrier, I remains neutral rather than relabeling fundamentals as I.

Do not invent I from unavailable data.

## W2C — preserve-behavior bridge then dedup challengers

First construct a behavior-preserving score decomposition that reproduces current ordering/targets while relabeling ownership correctly. Prove same rows/ranks/targets/order events within tolerance.

Then build bounded dedup challengers, removing/merging same-evidence reward only after attribution.

Required comparisons:
- current legacy composite score;
- ownership-correct but behavior-equivalent bridge;
- minimal dedup;
- dedup + explicit legitimate interaction terms.

Do not simultaneously change candidate pool, G, Exit, K and score semantics in this cell. Isolate score effects first.

# W3 — current ranking and add-on/rebalance truth

Goal: answer exactly how stocks compete for capital.

## W3A — score truth

For each decision date/code, expose:
- M_fundamental subscore
- M_momentum subscore
- combined M
- independent I (or neutral)
- I x M base priority
- explicit interaction/confirmation modifiers, each separately named
- final allocation priority

Do not store everything in an opaque m_score without decomposition.

## W3B — ranking population

Distinguish:
- valid existing holdings;
- new main-signal candidates;
- ADDON candidates;
- repeat-confirmation candidates;
- activation-pool candidates.

Ranking score does not itself imply Entry eligibility.

## W3C — add-order reason taxonomy

Every TARGET_INCREASE must be attributable to one primary reason:
- NEW_MAIN_ENTRY
- NEW_ACTIVATION_ENTRY
- ADDON_NEW_IDENTITY
- REPEAT_STRENGTH_ADD
- SCORE_REALLOCATION_ADD
- G_CAP_RECOVERY_ADD
- CASH_RELEASE_REALLOCATION_ADD
- OTHER_EXPLICIT_REASON

Do not call all target increases "add-on".
Report counts/notional/PnL contribution by reason and year.

# W4 — Dual-Pool selection architecture

Implement two distinct candidate modes sharing one wallet/accounting/risk system.

## Main-Signal Pool

When at least one valid main-strategy holding signal/opportunity exists:
- existing healthy holdings + valid new main signals + legitimate ADDON/repeat confirmations compete for capital;
- compare using ownership-correct priority;
- persistent holding/hysteresis prevents trivial rank jitter turnover;
- challenger can replace weakest eligible holding only above a tested hurdle;
- stock-specific Exit remains independent.

## No-Signal Activation Pool

Activate only when there is no valid main-strategy opportunity/holding signal according to an exact decision-time definition.

Activation pool:
- may draw from broader/lower-confidence opportunity candidates;
- has its own minimum quality floor;
- must compete against CASH;
- cannot bypass G/crash permission/Exit/Action10;
- main-signal opportunity reappearance has priority and defines surrender/promotion semantics.

First version must test the user's strict split:
MAIN_SIGNAL_PRESENT -> no activation entry
NO_MAIN_SIGNAL -> activation pool may deploy

A separate later cell may test residual-cap activation while main signals exist, but do not mix it into the first causal comparison.

Required matched cells:
- main-only + cash;
- main + strict no-signal activation;
- main + naive forced activation upper-risk comparator;
- if justified after first results, main + residual-cap activation as a separate clearly labeled challenger.

# W5 — Dynamic K / G / Portfolio Load / Portfolio Quality

Do not optimize fixed K as final architecture.

Define K/actual holdings as an emergent result of:
- G/risk state;
- main opportunity count/quality/breadth;
- activation opportunity count/quality;
- portfolio load;
- portfolio quality;
- strong/normal/weak/deteriorating composition;
- available cash;
- Action10;
- hard exposure constraints.

## G-conditioned strictness

Test one year-agnostic mapping where G may condition:
- Select floor;
- Entry floor;
- allocation concentration;
- soft target slots;
- replacement hurdle;
- proof tolerance / Exit strictness where Exit module explicitly permits such conditioning.

G does NOT replace stock Exit and does not make a bad stock good.

## Soft K

Test soft-slot behavior:
- no arbitrary hard K1/K3 final choice;
- strong/credible signals may expand beyond normal soft target;
- weak/low-quality signals do not fill slots merely to hit K;
- bull/strong breadth can increase holdings beyond 10 if lawful;
- Action10 remains daily order limit, not holdings cap.

High-holdings states must be tested against future G/lifecycle contraction feasibility.
Do not reject >10 holdings merely because same-day liquidation would be inconvenient; identify exact hard invariant and test lawful staged/exposure-first alternatives where authority permits. Never weaken inherited hard G/RED silently.

## Portfolio Load / Quality

Research state examples, not hard-coded final buckets:
- EMPTY/SPARSE/NORMAL/CROWDED load;
- STRONG/HEALTHY/MIXED/CONTAMINATED quality.

If weak/early-failure evidence appears, prune weak holdings first rather than mechanically shrinking all positions.

# W6 — Exit, Replacement and Add-on integration

Stock-specific Exit belongs to Exit logic:
- D42/D43/D44/D69/D72 exact/retained semantics where available;
- Rapid20 lane exit remains lane-specific;
- new deterioration hypotheses remain clearly labeled challengers, not D72 aliases.

Separate:
1. EXIT: holding thesis failed -> leave regardless of a better challenger.
2. REPLACEMENT: holding remains valid, but challenger is sufficiently better -> reallocate.
3. ADD: same holding gets new independent/legitimate strength evidence -> increase target if capital/risk permits.
4. REBALANCE: target changes mechanically because portfolio/G/cash changed -> not new alpha evidence.

Required causal tests:
- Exit exact/closest-reconstructable Run1 semantics vs current;
- replacement on/off;
- repeat-strength add on/off;
- ADDON candidate pool on/off;
- interaction tests only after standalone effects are known.

# W7 — integrated replay and evaluation

One shared wallet, shared cash, shared G/RED, no leverage, continuous fractional-equivalent research accounting, strict <=10 total human actions/day.

Primary ranking:
- full 2017-2025 same-chain compounded terminal wealth at central 10bps research convention.

Mandatory diagnostics:
- 5/10/25bps serious-survivor sensitivity;
- yearly returns 2018-2025 plus initialized 2017 convention;
- formal 0050 comparison;
- MDD;
- strongest-year-excluded geometric result;
- strongest-code contribution;
- concentration;
- G-state attribution;
- main-pool vs activation-pool contribution;
- activation days and capital;
- cash split: G-required / opportunity-required / avoidable;
- holdings distribution and dynamic-K state;
- Action10 distribution;
- Add-order reason attribution;
- Exit/replacement/add interaction counts;
- 2019/2020/2022/2023 weak-year diagnosis and 2021/2024/2025 positive controls.

Do not silently promote a candidate whose wealth is dominated by one year/code without maturity risk flagging.

## Baselines/references

Preserve and compare:
- fixed Job4 V4;
- prior strict DSM K1/K3/K5/K8/K10 controls;
- W2_K_RECENTDOWN5_WEAK2_CONTRACT;
- any matched Run1-compatible reconstruction;
- corrected I/M ownership bridge;
- serious integrated Dual-Pool/Dynamic-K survivors.

W2 finalist is evidence, not adopted baseline unless separately authorized.

# Completion gates

This task completes only when:
1. W1 exact Run1/D72/D57/ADDON semantic closure is evidence-backed; no fabricated equivalence.
2. W2 I/M ownership map is complete; revenue/fundamental evidence no longer semantically owned by I in the proposed architecture.
3. Behavior-preserving bridge is verified before dedup performance claims.
4. W3 every capital-increase event has an explicit cause taxonomy.
5. W4 Main-Signal vs No-Signal Activation pools are implemented/tested on the same wallet.
6. W5 K is dynamic/soft and Action10 is not treated as holdings cap.
7. W6 Exit/Replacement/Add/Rebalance are distinct and causally tested.
8. W7 integrated same-chain replay completes with deterministic guards.
9. Any material audit gap is repaired/tested autonomously before dependent work proceeds.
10. No 2026, no year identity live rule, no leverage, no silent G weakening, no user 1% ceiling.
11. Jev terminal triage only after deterministic filtering when available; deterministic fallback if unavailable.
12. At least one independent adversarial semantic review and one independent governance/data review.
13. Exact-SHA CI and terminal sync.
14. Stop before Freeze/production/Job5/6/2026.

Do not stop merely because one candidate/path fails. Continue through remaining lawful in-envelope work.
