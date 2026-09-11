# Active Model Parameter Generation Audit

Status: `STALE_GENERATION_CONTAMINATION_FOUND`

Date: 2026-09-09

## Scope And Method

This audit covers every Run Two active model pointer, active authority rule, source/PIT gate, and executable Monster50 gate named in `CENTRAL/CODEX_INPUT.md`. Run One was read only. No data was acquired, no parameter was tuned, no model semantic was changed, and no 2026 strategy outcome was inspected.

Evidence precedence: latest explicit user direction, Run Two active authority, Run One `MODEL/LATEST_MODEL.md` plus pointed current module versions, then older source/reconstruction records. A legacy rule is not a current dependency unless the latest module explicitly retains it.

Classification: `CURRENT_REQUIRED` = current hard contract; `CURRENT_OPTIONAL` = current candidate/incumbent behavior; `LEGACY_ONLY` = historical lineage; `SUPERSEDED_BY_LATER_MODEL` = replaced by later model; `SUPERSEDED_BY_USER` = replaced by user authority; `DIAGNOSTIC_ONLY` = comparison/evaluation only; `UNRESOLVED` = latest source/formula/ownership evidence incomplete.

## Latest-Generation Evidence

Run One `MODEL/LATEST_MODEL.md` is the declared only current-version pointer. Its pointed Monster50 file identifies the rebuilt current generation as `D31/D36 + D42/D43 + D44 + D69 + D72`, and explicitly marks D20 Type1/taxonomy/multiplier lineage historical only. The same pointer owns Rapid20, G, M10, Crash Permission, M, I, Sizing, Execution, Profit, Exit, and Entry.

Run Two `CENTRAL/CODEX_INPUT.md` confirms that D20 Type1/taxonomy/multiplier lineage cannot be a hard dependency without direct evidence from the rebuilt generation.

## Parameter And Rule Inventory

| Module | Rule or dependency | Latest evidence | Classification | Audit read |
| --- | --- | --- | --- | --- |
| Global architecture | Resolve through `MODEL/LATEST_MODEL.md`; source-to-ledger ordering; downstream outputs never feed Select/Entry/ranking. | Run One `MODEL/LATEST_MODEL.md`, `Architecture_V0.0.1.md`; Run Two module contracts | `CURRENT_REQUIRED` | Valid current pointer and causal boundary. |
| Global governance | User job gates, no 2026 fitting, Run One read only. | Run Two spec, roadmap, workspace policy | `CURRENT_REQUIRED` | No stale dependency. |
| Monster50 | Rebuilt D31/D36 Select/Entry plus D42/D43, D44, D69, D72 composition. | Run One `Monster50_V0.0.1.md`, `Exit_V0.0.1.md` | `CURRENT_OPTIONAL` | Current candidate round, not formal core. |
| Monster50 | D20 Type1 taxonomy, semiconductor split, 1.10-to-1.01 multiplier, static-industry lineage. | Run One `Monster50_V0.0.1.md` | `LEGACY_ONLY` | Confirmed stale when used as current predicate. |
| Monster50 | Generic decision-time source stream, technical selection fields, entry ignition, and overlay states. | Run One `Monster50_V0.0.1.md` Inputs/Forward Readiness | `UNRESOLVED` | Current module does not define a certified Run Two source contract or quantitative D31/D36 formula. |
| Monster50 | No static/current industry backfill. | Run Two data catalog; Run One D93 closure | `CURRENT_REQUIRED` | Valid anti-contamination invariant; it does not establish D20 dependencies. |
| Monster50 code gate | `historical_industry_membership`, `semiconductor_type1_taxonomy`, `industry_multiplier_ledger`, `corporate_action_truth` all certified. | Run Two `CODE/monster50/prerequisite_gate.py` | `SUPERSEDED_BY_LATER_MODEL` | Type1 and multiplier predicates are D20-only; direct rebuilt-generation support is absent. |
| Monster50 authority | Roadmap, gap map, start gate, conclusion, catalog wording carry D20 Type1/multiplier as hard blockers. | Run Two central/results/data records | `SUPERSEDED_BY_LATER_MODEL` | Must be reconciled before they can block rebuilt-lane work. |
| Rapid20 | D93-8 raw-OHLCV scanner, D32/D36 policy, prior-year thresholds, decision-time-only inputs. | Run One `Rapid20_V0.0.1.md`, D93-8 closure | `CURRENT_OPTIONAL` | Current candidate-round source lineage; Run Two recertification remains needed. |
| Rapid20 | Recovered events and accepted ledgers as live signal input. | Run One D93-8; Run Two module contracts | `DIAGNOSTIC_ONLY` | Correctly excluded from live input. |
| Rapid20 Profit/Exit | D46 Fast `T30/10bd` pending D56/D58 ownership. | Run One Rapid20/Profit module versions | `UNRESOLVED` | D46 stays candidate; do not silently select D56/D58. |
| G / Market Safety | `GREEN`, `YELLOW`, `ORANGE`, `RED`; outer exposure cap; never rank candidates. | Run Two module contracts; Run One Market Safety | `CURRENT_REQUIRED` | Older conflicting taxonomy is not current. |
| G / Market Safety | TW-G v0.2 P1-P7, CoverageFactor-adjusted StressBreadth, fail-closed missing sensors. | Run One Market Safety, TW-G v0.2 contract | `CURRENT_OPTIONAL` | Source/PIT certification and final weights/action bands are unfrozen. |
| G / Market Safety | Old G/D93 schedules and uncertified controls. | Run One Market Safety, D93 G/M10 closure | `DIAGNOSTIC_ONLY` | No current blocker may rely on exact legacy schedule recovery. |
| Crash State / M10 | Generated `D5 features -> D7 stage/permission/regime`; no finite lookup schedule. | Run One Crash State, D93 G/M10 closure | `CURRENT_OPTIONAL` | Valid rebuild direction; adjusted-price convention remains amber. |
| Crash State / M10 | Finite historical lookup schedules. | Run One Crash State | `DIAGNOSTIC_ONLY` | Correctly not a forward dependency. |
| Crash Permission | D68-C4: RED blocks new entries; BROAD_STRESS allows strong entries only. | Run One Crash Permission | `CURRENT_OPTIONAL` | Must compose with four-state G. |
| Crash Permission | Old taxonomy conflicting with four-state G. | Run Two module contracts | `SUPERSEDED_BY_USER` | Explicitly superseded. |
| Recovery | First/second-wave participation, delay, missed upside, false-recovery cost. | Run Two spec/module contracts | `UNRESOLVED` | Requirement exists but no current formula/version pointer. |
| M / Allocation | `candidate_score = M`; G caps exposure; M10 does not rank; neutral I. | Run One Allocation; Run Two module contracts | `CURRENT_REQUIRED` | Current causal ownership clear. |
| M / Allocation | D79 performance/NAV conclusions. | Run One Allocation | `DIAGNOSTIC_ONLY` | Not a current performance claim or fit target. |
| I | `I = 1.00` neutral. | Run One Information; Run Two module contracts | `CURRENT_REQUIRED` | Explicit current numeric parameter. |
| I | Any non-neutral information score. | Run One Information | `UNRESOLVED` | Requires future PIT-safe implementation and approval. |
| Sizing | `sized_exposure <= Market_Safety cap`; Crash Permission may reduce, never expand. | Run One Sizing; Run Two module contracts | `CURRENT_REQUIRED` | Current invariant; no stale threshold. |
| Execution | Ledger/NAV/PnL/route return/MFE/MAE/first-hit are downstream only. | Run One Execution; Run Two data contract | `CURRENT_REQUIRED` | Current anti-leakage boundary. |
| Execution | Accepted-path replay as fresh signal/formal performance. | Run One Execution/Entry | `DIAGNOSTIC_ONLY` | Correctly excluded. |
| Select / Entry | Lane policy pass, decision-time availability, no forbidden post-hoc fields. | Run One Entry; Run Two data contract | `CURRENT_REQUIRED` | Unified cross-lane score is undefined. |
| Profit / Exit | Monster50 D42/D43, D44, D69, D72; Rapid20 D46 candidate. | Run One Profit/Exit | `CURRENT_OPTIONAL` | Incumbent behavior awaiting regenerated replay. |
| Profit / Exit | D72 alone as the exit module. | Run One Exit | `SUPERSEDED_BY_LATER_MODEL` | Current exit is a composition. |
| Benchmark | `0050 Total Return` matched dividend/corporate-action/calendar/year-end conventions. | Run Two spec | `CURRENT_REQUIRED` | Formal-claim contract. |
| Benchmark | Materialized formal benchmark source/convention. | Run Two source/PIT gap map | `UNRESOLVED` | Blocks formal relative-performance claims only. |
| Source/PIT | Decision-time availability, fail-closed behavior, provenance, no future labels, 2026 holdout. | Run Two data catalog/spec | `CURRENT_REQUIRED` | Genuine cross-model data constraints. |
| Source/PIT | Monthly revenue M+1/10-close next-tradable-open convention. | Run Two data catalog/Job 0 sweep | `CURRENT_OPTIONAL` | Source values/vintages still need direct current-lane evidence. |

## Confirmed Contamination

`STALE_GENERATION_CONTAMINATION_FOUND`, high severity, in the Monster50 source/PIT gate and active authority:

1. `CODE/monster50/prerequisite_gate.py` makes D20-only Type1 taxonomy and multiplier ledger universal current requirements.
2. The roadmap, gap map, Job 1 packages, source catalog, and current status repeat those D20-specific requirements as hard blockers.
3. `MODEL/MODULE_CONTRACTS.md` conflates the D20 historical source chain with the later rebuilt generation by calling it a “D20/current Monster50 contract.”

These are false blockers only insofar as they claim the unproven D20 dependency blocks the rebuilt D31/D36 + D42/D43 + D44 + D69 + D72 lane. They do not authorize a scanner, certify rebuilt-lane sources, or weaken provenance, anti-lookahead, or 2026 protections.

## Genuine Unknowns And Recommended Repairs

No contamination was found in I neutrality, G/M ownership, sizing cap, crash schedule prohibition, execution anti-leakage, benchmark convention, or the 2026 holdout.

The rebuilt Monster50 lane remains `UNRESOLVED`, not ready: its latest module file names a decision-time source stream but does not define its direct dependency manifest or quantitative D31/D36 formula in Run Two. This is narrower and correct compared with the inherited D20 Type1/multiplier gate. Rapid20 recertification, D56/D58 ownership, G source/freeze work, M10 price certification, Recovery definition, and benchmark materialization remain independently unresolved.

Recommended, not applied:

1. Replace the Monster50 prerequisite gate with a versioned direct-dependency manifest for the rebuilt D31/D36 generation; retain generic fail-closed PIT requirements.
2. Reclassify D20 Type1/taxonomy/multiplier records as `LEGACY_ONLY` in active authority and source reports without deleting traceability.
3. Replace the Job 1 conclusion’s D20 source-gate blocker with the unresolved rebuilt-lane direct-dependency manifest and source contract.
4. Keep all other source gaps with their owning modules; do not reopen G, Rapid20, M10, benchmark, or portfolio work during this audit gate.

## User-Facing Conclusion

`STALE_GENERATION_CONTAMINATION_FOUND`

Severity: high. Affected modules: Monster50 source/PIT gate, Job 1 authority/status records, and the Monster50 clause in module contracts. No model changed and no formal scanner is authorized. Stop for user review.
