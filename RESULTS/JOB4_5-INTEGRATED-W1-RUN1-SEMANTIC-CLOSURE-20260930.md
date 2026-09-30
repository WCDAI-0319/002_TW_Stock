# Integrated Job4.5 W1 — Run1 semantic closure

Task: `JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930`. Original Run1 checkout `C:/Users/User/Desktop/OPEN_AI/飆股` was read only. This is a semantic transfer audit, not a claim that Run1 summed-trade-return diagnostics are current portfolio NAV/CAGR.

Source pins: original Run1 HEAD `533badccb7b6cb35ad8544320dbd68302d0700c8`; `CODE/n100_replay/company_loss_memory_exit_d72.py` SHA256 `19762b55ecdff5b787fc90ec519671ff8900d80042b1c2a946511cb31deea435`; `CODE/n100_replay/monster50_high_return_coverage_d57.py` SHA256 `5731a18ff8eb9fd75cbb2e0835d5e1002529991d5b316e91ca03ce6477846f5d`. These are read-only source proofs, not imported current-engine bytes.

## D72 exact retained route and correction

The previous Run2 `DATA/derived/job45_dsm_reopen_20260929/run1_fidelity_audit.json` statement that no retained exact Monster50 base-WEAK D5 predicate exists is **superseded**. The original predicate is in Run1 `CODE/n100_replay/company_loss_memory_exit_d72.py` lines 247–260, and the retained C6 plan is lines 232–244. The original report `DATA/COMPANY_LOSS_MEMORY_EXIT_D72.md` names `D72-C6-WEAK-ONLY-REPEAT-D3-GUARDED` as the stack-test candidate.

| Route | Exact original accepted-trade predicate | Effect |
| --- | --- | --- |
| Base D5 | Monster50 WEAK or BALANCED_ADDON; D1 close return > −5%, D5 close return < 0, MFE5 < 8%, MAE5 ≤ −8%, and (D3 close return < 0 or MFE5 < 4%). | Stock-specific Exit overlay at D5, not Entry suppression. |
| C6 weak repeat D3 | Monster50 WEAK only; at least one previous accepted same `(code,lane,entry_tier)` entry in 10 calendar days; D3 close return < 0, MFE3 < 4%, MAE3 ≤ −5%, D3 close return > −10%. | Override Exit release to D3, even when base D5 predicate is false. STRONG and BALANCED_ADDON are not tightened. |
| BALANCED_ADDON | Eligible for base D5 only. | No weak repeat D3 tightening. |

Run1 `exit_loss_route_d71.py` lines 327–336 counts accepted entries by the three-part key in calendar days. Current Run2 `build_job3_run1_state_ledger.py` instead counts signal-time candidate state, uses a different state key/session convention, and cannot be equated to this original count. Current Run2 `build_job3_run1_d72_weak_repeat_exit.py` uses D1/D3 ≤ −3% and a D4-open route; it omits original MFE3, MAE3 and −10% guard. It is a separate reconstructed research guard, not exact D72. Neither original trade-level returns nor its C6 summed return can be compared with current NAV. D63/D65 reconstruction has zero exact frozen-identity joins (`RESULTS/JOB2_BLOCK_E_D63_D65_D72_RECONSTRUCTION_20260920.md`), and the current pooled-code wallet does not assign shares/cost basis to each accepted Run1 identity. Thus exact lot-level D72 Exit cannot be claimed from current carrier; the lawful current replay must label any weak-proof variant as proxy. This corrects the old missing-source claim without inventing a matched transfer.

## Retained composition and status

| Component | Retained Run1 meaning | Current authority disposition |
| --- | --- | --- |
| D31/D36 | Select/Entry strong/weak state clauses and D36 exclusions; dated industry-relative membership matters. | Strong/weak clauses partly recovered; zero mapped BALANCED_ADDON identities and unresolved D36 clauses prevent full transfer. |
| D42/D43 | Monster50 hold/profit state after +30% node, warning/reversal and trend-continuation conditions; no universal fixed take-profit. | Retained conceptual Exit prior; exact per-lot transfer unavailable in pooled-code wallet. |
| D44 | Early failure at D10 with insufficient MFE 15% or drawdown breach −15%. | Retained conceptual Exit prior; funded-entry lot age needed for exact transfer. |
| D68 | Crash/G permission, selected C4 RED/broad-stress distinction. | G outer risk permission; stock Exit is independent; original D68/D79 output is non-PIT diagnostic, not a new live rule. |
| D69 | Weak repeat admission cap 3, BALANCED_ADDON cap 2, 10-day key; STRONG exempt. | Weak analogue available only for mapped identities; ADDON side untestable. |
| D72 | C6 base D5 plus Monster50-WEAK-only repeat D3 Exit overlay. | Original source exact; current cohort/identity/cost accounting non-equivalent, so proxy only. |
| D73/D74 | D68 C4 + D69 + D72 C6 on D65-G2 accepted-trade path; D74 froze research-v2, not production/Canonical. | Regression/lesson evidence, no current exact NAV transfer or new Freeze authority. |

Source authority: `MODEL/RUN1_FINAL_SELF_CONTAINED_SPEC.yaml`, `RESULTS/RUN1_FINAL_AUTHORITY_RESOLUTION_DETAIL_20260909.md`, original Run1 `DATA/INTEGRATED_V2_STACK_D73.md`, `DATA/RESEARCH_V2_FREEZE_D74.md`, and current `RESULTS/JOB3_THIRD_REVISION_RUN1_TRANSFER_VALIDATION_20260923.md`. Later G/M/sizing diagnostics do not rewrite these frozen Run1 meanings.

## Five distinct ADDON concepts

| Concept | Candidate vs existing position | Identity recovery | Disposition |
| --- | --- | --- | --- |
| BALANCED_ADDON D50/Run1 tier | New candidate/new accepted identity | Zero exact mapped current Run2 identities | Historical tier authority, unavailable for current exact replay. |
| D57 E3 / Coverage Bridge | E3 `ret10 ≥ 0.45` and coverage candidate expansion with `ret60 ≤ 0.459518958037`, de-duplicated and clustered; new candidate, not a share add | Original diagnostic candidates only; no current PIT identity join proved | Retained challenger, PIT-unverified; do not synthesize from hindsight. |
| Same-code repeat confirmation | Promotes relative score and possibly target for an active code | Current signal-time repeat metadata available | Current V4 interaction; not BALANCED_ADDON. |
| Actual add-to-existing order | Increases shares of a funded code | Current `TARGET_INCREASE` is code-pooled, not lot-level | Must receive explicit reason before claiming alpha add. |
| Generic target rebalance | Increases target due to G/cash/relative scores | Current target/event ledger available | Not an ADDON or new evidence. |

Run1 D57 source: `CODE/n100_replay/monster50_high_return_coverage_d57.py` in read-only original checkout. Current score/event sources: `CODE/research/run_job4_capital_priority.py` and `CODE/research/run_job4_target_weight_portfolio.py`.

## Smallest lawful repair and replay boundary

1. Supersede only the false D5-missing-source claim; preserve all prior terminal evidence as history.
2. Retain original C6 predicates as exact source semantics, but keep the present Run2 weak-proof Exit as a named proxy until a matched `(code,lane,tier,accepted identity,entry time,funded lot)` sidecar exists. Zero identity joins and absent BALANCED_ADDON are measured missingness, not a reason to backfill hindsight identities.
3. Attribute all current capital increases by mutually exclusive reason before testing repeat Add/ADDON effects. Run1 candidate generation, score promotion and funded share Add remain separate causal switches.
4. Downstream matched replay may compare closest reconstructable current Exit proxy against current control, while reporting exact Run1 Exit as `NOT_PORTABLE_WITH_CURRENT_CARRIER`, not as a successful or failed NAV candidate.

No 2026 strategy outcomes, Freeze, production, Job5 or Job6 authority was used.
