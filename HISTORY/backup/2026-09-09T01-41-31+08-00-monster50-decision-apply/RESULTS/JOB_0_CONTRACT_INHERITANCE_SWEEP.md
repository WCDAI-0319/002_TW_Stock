# Job 0 Contract Inheritance Sweep

Status: IN_PROGRESS

## Scope

This sweep classifies material Run One contracts for Run Two inheritance. It is evidence intake only.

No model tuning, formal strategy backtest, 2026 outcome use, or Run One mutation was performed.

## Classification Legend

- `MUST_PRESERVE_CONTRACT`: validated rule/invariant inherited unless explicitly reopened.
- `STRONG_PRIOR_REBUILD`: valuable incumbent logic, but source/PIT/reproducibility chain must be rebuilt.
- `CHALLENGEABLE_INCUMBENT`: must be included as champion/baseline and may be replaced only by robust evidence.
- `DIAGNOSTIC_ONLY`: useful for regression, attribution, or failure analysis, not formal input/truth.
- `SUPERSEDED_BY_USER`: historically relevant but replaced by later user decision.

## Sweep Table

| Area | Classification | Run Two inheritance | Evidence | Gaps / notes |
| --- | --- | --- | --- | --- |
| User authority and gates | `MUST_PRESERVE_CONTRACT` | User approval is required for job transitions, release/promotion, and global architecture changes. | Run Two active `CENTRAL/ROADMAP.md`; Run One `AGENTS.md` | No gap. |
| 2026 holdout | `MUST_PRESERVE_CONTRACT` | Do not use 2026 historical data/outcomes for Jobs 0-4 fitting, validation, ranking, or rule design. | Run Two `CENTRAL/SPEC.md`; Run One `AGENTS.md`; Run One D93-8 and TW-G guardrails | No gap. |
| Future-label prohibition | `MUST_PRESERVE_CONTRACT` | Realized PnL, NAV, route_return, MFE, MAE, first-hit labels, loss tags, false-stop labels, and completed-path labels may not feed Select/Entry/ranking. | Run Two `DATA/DATA_CATALOG.md`; Run One `AGENTS.md`; Run One Entry/Exit/Execution module files | Needs guard tests in Run Two when CODE exists. |
| Run One source boundary | `MUST_PRESERVE_CONTRACT` | `C:\Users\User\Desktop\OPEN_AI\飆股` is read-only evidence; do not mutate it. | Run Two `CENTRAL/WORKSPACE_POLICY.md`; user instruction | No gap. |
| Whole-model architecture | `STRONG_PRIOR_REBUILD` | Preserve source-generated downstream ordering: source data -> signals/candidates -> entry -> profit/exit -> overlays -> G/M/I/crash/sizing -> execution/ledger. | Run One `MODEL/Architecture/Architecture_V0.0.1.md` | Rebuild cleanly in Run Two; do not inherit accepted-path implementation debt. |
| Benchmark | `MUST_PRESERVE_CONTRACT` | Formal benchmark is `0050 Total Return` with dividend/corporate-action/calendar/year-end conventions defined before formal claims. | Run Two `CENTRAL/SPEC.md`; Run One protected constraints | Need source/convention certification. |
| Data/PIT timing | `MUST_PRESERVE_CONTRACT` | Use only decision-time available data; close-derived values earliest next executable time; monthly revenue uses conservative M+1/10 close -> next tradable open unless stronger timestamp processing is approved. | Run Two `DATA/DATA_CATALOG.md`; Run One `DATA/DATA_PIT_CERTIFICATION_FINAL.md` | Need Run Two tests and source manifests before model work. |
| Missing data behavior | `MUST_PRESERVE_CONTRACT` | Uncertified/unavailable/unresolved fields emit `NA` and fail closed where needed. | Run Two `DATA/DATA_CATALOG.md`; Run One module files | No gap. |
| Historical taxonomy | `MUST_PRESERVE_CONTRACT` | Historical decisions must use taxonomy valid on signal date; no current/static industry backfill. | Run Two `DATA/DATA_CATALOG.md`; Run One Monster50 closure | Major blocker for Monster50. |
| G / Market Safety taxonomy | `MUST_PRESERVE_CONTRACT` | Run Two G states are exactly `GREEN`, `YELLOW`, `ORANGE`, `RED`; conflicting older taxonomy is superseded. | Run Two `MODEL/MODULE_CONTRACTS.md` | Run One old G remains diagnostic only. |
| TW-G v0.2 design | `STRONG_PRIOR_REBUILD` | Preserve P1-P7 pools/sensors, budgets, CoverageFactor-adjusted StressBreadth, Red evidence terminology, and source/PIT-gated external indicators as strong prior. | Run One `DATA/TW_G_V02_P2_P7_CONTRACT.md`; `MODEL/Market_Safety/Market_Safety_V0.0.1.md` | Formula design is closed, but source certification and 2017-2025 robustness validation remain. |
| G forward readiness | `STRONG_PRIOR_REBUILD` with blocker | G cannot be used as certified generated forward contract until G1/G2/G4/G5 sources, weights/action bands, and missing-value policy are certified/frozen. | Run One `DATA/D93_G_M10_FORWARD_CLOSURE.md` | Current forward-generation blocker is G, not M10. |
| G candidate ranking boundary | `MUST_PRESERVE_CONTRACT` | G controls outer exposure cap/risk tightening and must not rank candidates. | Run Two `MODEL/MODULE_CONTRACTS.md`; Run One Allocation and G/M10 closure | No gap. |
| M / Allocation | `MUST_PRESERVE_CONTRACT` | `candidate_score = M`; M owns candidate ranking/allocation quality under neutral I. | Run One `MODEL/Allocation/Allocation_V0.0.1.md` | D79 performance remains diagnostic. |
| I / Information | `MUST_PRESERVE_CONTRACT` | `I = 1.00` fixed neutral until a PIT-safe non-neutral feed exists, passes validation, and is approved. | Run One `MODEL/Information/Information_V0.0.1.md`; Run One `DATA/DATA_PIT_CERTIFICATION_FINAL.md` | Future non-neutral I is not defined. |
| Sizing | `MUST_PRESERVE_CONTRACT` | `sized_exposure <= Market Safety cap`; crash permission may reduce but not expand exposure. | Run One `MODEL/Sizing/Sizing_V0.0.1.md` | No official NAV/performance claim inherited. |
| Execution | `MUST_PRESERVE_CONTRACT` | Execution outputs ledger/NAV/evaluation downstream only and cannot feed upstream ranking. | Run One `MODEL/Execution/Execution_V0.0.1.md` | Release-grade execution still needs full portfolio replay, PIT tests, daily MTM NAV, MDD, manifest, diff, commit/tag, user approval. |
| Crash State / M10 | `STRONG_PRIOR_REBUILD` | Preserve generated D5 -> D7 crash-state contract from raw market inputs; finite schedules are comparison-only. | Run One `MODEL/Crash_State/Crash_State_V0.0.1.md`; Run One `DATA/D93_G_M10_FORWARD_CLOSURE.md` | M10 repaired but remains `PIT_AMBER` pending official corporate-action adjusted price conventions. |
| Crash Permission | `CHALLENGEABLE_INCUMBENT` | D68-C4 incumbent: RED blocks all new entries; BROAD_STRESS blocks weak/addon only; strong entries remain eligible. | Run One `MODEL/Crash_Permission/Crash_Permission_V0.0.1.md` | Must be compared under Run Two G framework. |
| Rapid20 source generator | `STRONG_PRIOR_REBUILD` | Use D93-8 raw-OHLCV generated scanner as strong prior; recovered Rapid20 events are comparison-only. | Run One `DATA/D93_8_RAPID20_LIVE_SCANNER_RECONSTRUCTION.md`; Run One `MODEL/Rapid20/Rapid20_V0.0.1.md` | Do not fit to generated-only or legacy-only comparison differences. |
| Rapid20 D56/D58 quick-exit ownership | `CHALLENGEABLE_INCUMBENT` with unresolved decision | Keep D46 Fast as current candidate unless D56/D58 semantics are explicitly resolved. | Run One `MODEL/Rapid20/Rapid20_V0.0.1.md`; `MODEL/Profit/Profit_V0.0.1.md` | Requires user/coordinator decision package before formal freeze. |
| Monster50 forward source | `DIAGNOSTIC_ONLY` for old values; `STRONG_PRIOR_REBUILD` for behavioral hypotheses | Preserve Monster50 lineage as historical diagnostic and behavioral prior, but do not feed forward Selection/Entry until PIT-valid source/taxonomy/multiplier/corporate-action inputs exist or user approves new taxonomy/multiplier definition. | Run One `DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md`; Run One `MODEL/Monster50/Monster50_V0.0.1.md` | Current closure says Monster50 is `HISTORICAL_ONLY`; Run Two Mission treats behavioral contract as worth preserving but source chain must be rebuilt. |
| Monster50 D42/D43/D44/D69/D72 behaviors | `CHALLENGEABLE_INCUMBENT` | Preserve as incumbent/evidence: hold/profit, early failure, repeated-loss permission, weak-only company memory. | Run One `MODEL/Monster50/Monster50_V0.0.1.md`; `MODEL/Exit/Exit_V0.0.1.md` | Must separate behavioral contract from invalid source chain. |
| Entry | `MUST_PRESERVE_CONTRACT` | Entry consumes lane policies using decision-time inputs and rejects post-hoc fields before overlays/portfolio controls. | Run One `MODEL/Entry/Entry_V0.0.1.md` | Unified cross-lane score is not defined. |
| Profit | `CHALLENGEABLE_INCUMBENT` | Profit is lane-owned; Monster50 D42/D43 and Rapid20 D46 Fast are incumbents/evidence. | Run One `MODEL/Profit/Profit_V0.0.1.md` | Formal generated replay required before promotion. |
| Exit | `CHALLENGEABLE_INCUMBENT` plus protected downstream boundary | Exit composition includes D44, D42/D43, D69, D72, and Rapid20 D46 Fast; route_return/realized PnL remain evaluation-only. | Run One `MODEL/Exit/Exit_V0.0.1.md` | D56/D58 unresolved for Rapid20. |
| Accepted-path replay | `DIAGNOSTIC_ONLY` | Accepted-path ledgers/replays are regression/history only, not fresh generation starting point or formal performance truth. | Run One `CENTRAL/CURRENT_STATUS.md`; Run One Execution; Run Two `CENTRAL/ROADMAP.md` | No formal strategy backtest should start from accepted trades. |
| Canonical top-level Run One YAML | `DIAGNOSTIC_ONLY` | Frozen Run One canonical files may be evidence only; Run Two will not promote them as authority. | Run One `AGENTS.md`; `MODEL/LATEST_MODEL.md` | Read only if targeted evidence requires. |
| Repo-local skills | `PENDING_AUDIT` | Candidate skills must be audited before copying into Run Two. | Run Two `CENTRAL/ROADMAP.md`; Run One `SKILLS/*/SKILL.md` list observed | Skill inheritance audit still pending. |

## Initial Blockers And Decisions

- G source/PIT/freeze remains a major forward-generation blocker.
- Monster50 is historical-only until separate source/taxonomy/multiplier/corporate-action repair or explicit user-approved replacement definition.
- Rapid20 is the strongest repaired generated source lane found so far.
- Rapid20 D56/D58 quick-exit ownership remains unresolved.
- Run Two needs guard tests for future-label/upstream contamination when implementation begins.

## Next Job 0 Work

1. Build Data Meaningfulness Audit from Run One `DATA/` and source manifests.
2. Build Skill Inheritance Audit from Run One `SKILLS/*/SKILL.md`.
3. Convert blockers into a source/PIT gap map.
4. Draft Run Two architecture recommendation and alternatives.
