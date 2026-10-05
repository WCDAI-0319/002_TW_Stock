# Latest Model

Status: `JOB4_EXACT_W14_RESEARCH_BASELINE_V5__JOB4_CLOSED__JOB45_ACTIVE__PIT_PROXY_ONLY`

## Module Version Composition

<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->
<!-- ARCHITECTURE_VERSION: ARCH-V1-RECOVERED-20260918 -->

`LATEST_MODEL` is the sole composition pointer for complete functional Module
Version snapshots. Each row has exactly `Module | Latest Version`; the target
snapshot contains required lanes, current Freeze/current-state representation,
managed Candidates, canonical effective dependency identities, and its completed
migration reconciliation. Legacy files below are provenance/detail/pins only and
cannot supersede a row or create another current Module owner.

| Module | Latest Version |
| --- | --- |
| Select | `MODEL/modules/Select/V17/MODULE_VERSION.json` |
| Entry | `MODEL/modules/Entry/V20/MODULE_VERSION.json` |
| Profit | `MODEL/modules/Profit/V2/MODULE_VERSION.json` |
| Exit | `MODEL/modules/Exit/V25/MODULE_VERSION.json` |
| G / Market Safety | `MODEL/modules/G_Market_Safety/V5/MODULE_VERSION.json` |
| Crash | `MODEL/modules/Crash/V2/MODULE_VERSION.json` |
| Recovery | `MODEL/modules/Recovery/V2/MODULE_VERSION.json` |
| Allocation / M | `MODEL/modules/Allocation_M/V34/MODULE_VERSION.json` |
| Sizing | `MODEL/modules/Sizing/V23/MODULE_VERSION.json` |
| Portfolio / Execution | `MODEL/modules/Portfolio_Execution/V42/MODULE_VERSION.json` |

## Current Boundary Pins

`MODEL/JOB1_RESEARCH_FREEZE.yaml` pins the unchanged frozen Job1 research
identities. `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` pins the unchanged Job2
G gate and stacking boundary. `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
owns detailed TW-G engine/source semantics. They are not parallel Module Version
registries or current-version owners.

`MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml` pins the original V2 composition (not the latest research composition above) and
its final Job2 selection: `COMPOSITION_027` + `LIGHT_SWITCH_015` +
`EQUAL_SCORE_BASELINE` + `UNCAPPED_EQUAL_M_BASELINE` + `OBSERVABLE_10D` +
`FIRST_TRADABLE_OPEN_FORCED_EXIT`. This is a lifecycle/model decision Freeze;
the inherited market panel remains `PIT_PROXY_RESEARCH_ONLY`, so it is not a
formal PIT-certified live-performance release. 2026 strategy outcomes remain
sealed; this historical pin does not authorize another Job transition.

## Current Research State (not Freeze)

Canonical research baseline is `JOB4_RESEARCH_BASELINE_V5`: `BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1::HYBRID_M70_I_B25_V2::G_FEASIBLE_V3` (alias `HYBRIDM70I_B25GFEASIBLE`). The user authorized adoption of this unchanged W14 definition in `RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/job4-closure.json`; Portfolio / Execution V38 owns it and five complete downstream successors reference it. Prior V4 remains immutable historical baseline evidence.

Later execution Pareto, routine A10, strict DSM, W2 conditional-K, integrated K1/K3 and Soft-K are research Candidates/disposition history, not baseline adoptions.

The Job2 Freeze and all frozen lane definitions are unchanged. Crash and Recovery stay V2 because no new functional Candidate was formed there. G-conditioned downstream actions are not new G definitions. The pre-lock Job4.5 STOPs create no version. Actual ancestry includes Job4 -> Job3 -> Job4 -> Job4.5.

Reconciliation evidence: `RESULTS/GOV-MODEL-LIFECYCLE-RECONCILE-JOB3-JOB4-JOB45-20260930.md`; timeline `DATA/derived/gov_model_lifecycle_reconcile_20260930/reconciliation_timeline.json`. These are audit evidence, not a second registry.

The 2026-09-30 reference-ownership successors were representation-only. Historical hash, fingerprint, source and commit detail removed from their current representation remains recoverable through `DATA/derived/gov_model_reference_ownership_slim_20260930/reference_provenance_manifest.json` and each immutable predecessor snapshot. Candidate identities, definitions, dependencies, Freeze and the V4 research baseline were unchanged at that historical transaction.

The planned W4 Capital Auction numerical component is registered as a research Candidate in Allocation V24, with canonical downstream references in Sizing V11 and Portfolio Execution V26. It has fixture validation and no economic replay or baseline adoption. Transaction evidence: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w4-auction-model-transaction.json`.

W5 adds five matched concentration research Candidates in complete Sizing V12, referenced by Portfolio Execution V27. Existing current/Freeze definitions and the V4 baseline are preserved. Family fixture diagnostics are not economic performance evidence. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w5-concentration-model-transaction.json`.

W6-W8 add matched Main refill/rerank/hybrid/hysteresis research Candidates owned in Allocation V25 and true Main-empty Activation Candidates owned in Select V8; Entry V11, Sizing V13 and Portfolio Execution V28 retain canonical references and complete prior state. Economic comparisons remain pending W13. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w6-w8-routing-model-transaction.json`.

W9-W11 generic quantity/accepted-lot execution is a research Candidate owned in Portfolio Execution V29, with Exit V16 / Sizing V14 canonical references. Source-bound continuous replay remains pending; original Run1 D72 exact source is retained but unmatched accepted identities prevent NAV transfer. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w9-w11-execution-model-transaction.json`.

W12 registers 33 source-bound research cells in Portfolio Execution V30 with one exact definition per cell and five downstream module references. V4, historical Candidates, lanes and Freeze remain unchanged. Full economic replay remains W13. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w12-integrated-model-transaction.json`.

W13 source-clock correction retains the fixed33 research identities and records33 explicit definition-change events. Portfolio Execution V31 owns the conservative native Exit close-release definition; five downstream successors reference it. The initial lookahead-affected partial replay is stopped and cannot certify NAV. Full corrected same-chain replay remains pending. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w13-causal-native-exit-correction.json`.

W13 separately forms post-native-Exit Main seed/refill in Allocation V28 and36 initial matched routing/Activation/hysteresis/band cells in Portfolio Execution V32. Other module occurrences reference those unique definitions. The literal V1 refill,all prior Candidates/lanes/Freeze/dependencies and V4 baseline remain unchanged. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w13-main-routing-model-transaction.json`. Economic evidence remains pending.

W13 separately forms the G-feasible routine-band execution component and12 integrated cells in Portfolio Execution V33,with canonical module references. Twelve prior nominal band Candidates retain exact definitions and receive source-evidenced fail-closed dispositions. All other prior truth/Freeze/dependencies and V4 baseline remain unchanged. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w13-feasible-band-model-transaction.json`. Full new5/10/25bps evidence remains pending.

W13 local band-parameter neighborhoods form12 new identities in PortfolioExecutionV34 with canonical downstream refs. Canonical G-feasible component remains originalV33 reference; every inherited Candidate/Freeze/lane/dependency and V4 baseline unchanged. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w13-band-neighborhood-model-transaction.json`. Full5/10/25bps replay pending.

W13 exactH35 integration forms2identities in PortfolioExecutionV35 with canonical downstream refs. Generic fullmarket/0.35 component remains originalAllocationV25 reference; every inherited Candidate/Freeze/lane/dependency and V4 baseline unchanged. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w13-h35-model-transaction.json`. Full5/10/25bps replay pending.

W14 economic evidence updates83integrated Candidate dispositions/evidence,with all exact numerical definitions/prior Candidates/Freeze/dependencies preserved. The five downstream snapshots point to the same transaction primary PortfolioExecutionV36 for those83identities. Original12nominal-band guard-failed dispositions remain intact. No baseline adoption,source certification,Job completion or Freeze. Transaction: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w14-economic-candidate-disposition-transaction.json`. Independent review remains required.

W14 F1 adds one cost-evidence disposition event for unchanged BOOK_I20_R1_CONCENTRATED_HURDLE_ONLY_V1. Complete six adjacent successors retain all83 numerical definitions,other Candidates,prior Freeze and dependencies; all415 downstream ownership references align to primary PortfolioExecutionV37. Original257metrics/239events/55snapshots/first-pass review remain immutable. Evidence: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w14-f1-candidate-disposition-transaction.json`; same-reviewer recheck and final lifecycle remain pending. No adoption or Job completion.

Historical W14 F2 checkpoint: the exact consumed user grant JOB4_W14_F2_RECONCILIATION_JEV_FALLBACK_20261004 authorizes genuine all83 reviewed disposition/evidence updates in the six F1 snapshots named in the historical W14 composition evidence. All numerical definitions,source qualification,old evidence,Freeze and V4 baseline remain unchanged. Existing full source/formation and sequential-lineage component checks cover322events61Task snapshots with zero unbound Candidate deltas. Prior one-event/F2-open paragraphs are historical checkpoint observations. Full terminal lifecycle,original reviewer final recheck,selected Skill checks and exact terminal CI/ACK remain required. Canonical composition evidence: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w14-model-composition.json`; final lifecycle owner: `RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w14-final-model-lifecycle-checkpoint.json`. No adoption,Freeze,production,source certification,Job5/6 or2026 access.

Current independently accepted Job4 closure: the sealed W14 final Task, exact successful CI and COMPLETE ACK, fresh independent scientific/control review, and normal10bps CAGR61.15358151573478% meet the Job4 closure predicate. Exact MDD is -31.517852350681375%; actions22229 and5/10/25bps evidence remain research-only. Six complete successors record the single authorized baseline adoption without changing numerical definitions, prior Candidates, lanes, Freeze or dependency truth. The full83-definition frontier and disclosed PIT/source/cost/downside/fill limitations remain in the sealed W14 package. Job4.5 execution-efficiency research is now active under the same outer task; no Job5/6 or promotion is authorized. Evidence: `RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/job4-closure.json`.

Job4.5 bounded portfolio-wide batching preregisters four material execution architecture Candidates in complete Portfolio / Execution V39, with all221 prior Candidates, lanes, Freeze and effective dependencies unchanged. V5 remains the unchanged authorized research baseline anchored at V38. New numerical evidence and independent source/model acceptance remain pending; this composition pointer records complete research state and grants no adoption or Job transition. Evidence: `RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r4-architecture-model.json`.

Complete Portfolio / ExecutionV40 preserves the V38 baseline and221 original Candidates, records four accepted R4 dispositions without definition changes, and preregisters only nearby current-gross200/350bps,maxwait5. No adoption or Job transition. Evidence: `RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r4-nearby-budget-model.json`.

Complete Portfolio / ExecutionV41 preserves all227 priorCandidates and adds exact alreadymeasured MIN150/cooldown2 serious research definitions. Fixedcost5/25 and actual2344 removal preregistered; no parameter/adoption/Freeze or Job transition. Evidence: `RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r5-serious-survivor-model.json`.

Complete Portfolio / ExecutionV42 preserves all229 prior Candidates and the V5 baseline, adding one fixed held-routine250NAVbps/maxwait5 architecture with an explicit held-only actual-order clock. Source review and normal10 measurement pending; no adoption or Job transition. Evidence: `RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r5-held-routine-model.json`.
