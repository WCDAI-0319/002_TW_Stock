# Job4 Baseline V2 adoption, Yellow75 interaction and legacy salvage

task_id: JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928
status: COMPLETE
terminal_gate: JOB4_BASELINE_V2_YELLOW75_SALVAGE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5
terminal_status_sync_token: JOB4BSL2
jev_checkpoint_manifest: DATA/derived/job4_baseline_v2_yellow75_interaction_20260928/jev_lifecycle_checkpoints.json

## Decision and authority

The user-adopted canonical Job4 research baseline is `ROBUST_SELECT110_SEL070` with Current G, identified as `JOB4_RESEARCH_BASELINE_V2 / PRE_EXECUTION_RESEARCH_BASELINE / PIT_PROXY_RESEARCH_ONLY / NOT_FROZEN`. `FRONT_MIDDLE_BACK` (FMB) remains prior incumbent/champion evidence. This is a research baseline selection, not production Freeze, formal PIT certification, or Job4.5 authorization. Yellow75 is assessed as a separate G variant; the adopted Current-G baseline is not silently overwritten.

The primary objective is long-horizon geometric return. For the fixed 2018–2025 invested-year `YEARLY_RESET` vector, the reported chained-equivalent annual value is `exp(mean(log(1 + yearly_return)))-1`. This is a diagnostic of eight resets, **not** a continuous funded full-window NAV. Local adverse years and modest MDD tradeoffs are allowed, but cap/leverage, chronology, PIT, RED-risk and source/engine guards remain hard constraints. No 2026 outcome was read or used.

## Matched corrected-carrier 2×2

| Cell | Strategy and G | Arithmetic mean | Geometric annual equivalent | 2022 return | 2022 MDD | Worst annual MDD | Mean utilization |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | FMB + Current G | 25.2189% | 23.9524% | −3.9776% | −9.9785% | −23.8636% | 72.6551% |
| B | FMB + Yellow75 | 26.1248% | 24.7316% | −4.3294% | −10.3083% | −23.8636% | 73.2808% |
| C | Baseline V2 + Current G | 27.6657% | 26.2829% | −3.1673% | −10.7358% | −22.0742% | 69.3926% |
| D | Baseline V2 + Yellow75 | 28.8248% | 27.2015% | −3.8050% | −11.3236% | −22.0744% | 70.1590% |

All four cells use the same corrected replay engine, current sourced G architecture, frozen carrier/cohort and next-open/no-leverage portfolio semantics. C reuses the prior exact corrected replay after input/frame hash and eight-year checks; A and B replay exactly to the inherited current-G FMB and Yellow75 standalone annual metrics. D is a new full replay. All cap invariants pass. Per-year returns, formal 0050 excess, MDD, idle cash, leader capital-day share, effective holdings and turnover are in `DATA/derived/job4_baseline_v2_yellow75_interaction_20260928/yellow75_baseline_v2_interaction_annual.csv`; the source hashes and exact 2×2 identity are in `interaction_decision_metrics.json` there.

The mean Current-G strategy effect C−A is +2.4468 percentage points. Yellow75's mean G effect rises from +0.9059 pp on FMB to +1.1591 pp on Baseline V2; the pair interaction is +0.2532 pp. On Baseline V2, D−C geometric return is +0.9185 pp and remains +0.3596 pp after excluding the strongest year (2020) from each annual vector. The 2022 return and MDD deteriorate by 0.6377 and 0.5878 pp, respectively; worst annual MDD is effectively unchanged. Thus Yellow75 adds measured long-horizon value on the adopted baseline, not just FMB. It is the preferred G *research variant* under the user-accepted local tradeoff, while C remains the canonical research baseline.

Jev was invoked live after the deterministic 2×2: its typed choices favored `BASELINE_V2_YELLOW75` and `SAME_QUALITATIVE_DOWNSIDE_REGIME`. Probabilities, confidence, model and safe service metadata are preserved in `jev_interaction_tradeoff.json`. This advice did not set a guard, change user authority, or substitute for exact replay.

## Reuse-first salvage and objective correction

The inventory covers durable rejected claims, ten prior Job4 rejection-ledger rows, and fourteen already-measured corrected-carrier non-adopted candidates. These are **38 records**, with historical overlap, not a count of unique strategies. Deterministic Stage A kept 19 records invalid, classified nine as dominated, reclassified ten as local-tradeoff (seven active for comparison), adopted zero into the already user-fixed Baseline V2, and left zero unclassified. The per-record taxonomy is in `legacy_candidate_salvage_registry.csv` and `objective_function_reclassification_summary.json`. Proven false causal claims, unreconciled engine semantics, leakage/PIT failures and non-executable paths were not sent to Jev for revival. A change of objective cannot make them valid.

Stage B sent only lawful measured local-tradeoff choices to live Jev typed triage. Jev ordered the three missing compatible Baseline V2 projections: global Ret20 tilt, GREEN-only Ret20 tilt, and Middle1.3. All are pre-existing definitions, not new thresholds or module families. Existing exact alternative-selector/ceiling replays were reused. Jev's ordering did not permit an invalid path to run. The full new-vs-inherited comparison, including arithmetic/geometric returns, strongest-increment-year exclusion, 2019/2024/2025, 2022 return/MDD, worst MDD, utilization, 0050 excess and turnover, is `salvage_candidate_long_horizon_comparison.csv`. Previously measured 5/10/25-bps sensitivity for the selected Baseline V2 is inherited in `DATA/derived/job4_corrective_gcond_jev_20260927/matched_finalist_cost_sensitivity.csv`; the new factor combinations do not have fresh calibrated-friction replays, so execution robustness is not inferred from turnover alone.

The two largest inherited geometric alternatives, `SELECT075__GLOBAL` (+0.9425 pp) and `ROBUST_SELECT070_NOCAP` (+0.5778 pp), lose their incremental advantage when their single largest-gain year is removed (−0.2620 and −0.6760 pp). This is not a rule requiring every year to win; it is the stated exceptional-year-dependence hard guard. Their old evidence remains visible rather than being rewritten as leakage or erased. The new compatible projections are: GREEN-only Ret20 tilt +0.3994 pp geometric (+0.2840 pp excluding its largest-gain year), Middle1.3 +0.2618 pp (+0.2407 pp), and global Ret20 tilt +0.0381 pp (+0.0030 pp). GREEN-only tilt and Middle1.3 are distinct executable dimensions selected for the bounded same-engine combination; global tilt is the weaker, overlapping ret20 scope and is not combined with GREEN-only tilt. Existing `ROBUST_SELECT110_CAP0125` and `COMPOSITE_SELECT_110` show smaller positive geometric effects with local risk/threshold tradeoffs and remain alternatives, not automatic baseline replacements.

The exact three-axis cube (`RET20_GREEN`, `MIDDLE130`, Yellow75 G) contains all eight matched cells and seven non-empty Möbius effects per year, with annual full-stack reconciliation. The full combination under Yellow75 has the highest measured cube geometric equivalent, 27.8795%, versus 26.2829% for canonical C (+1.5966 pp) and 27.2015% for Yellow75-only D (+0.6780 pp). Its arithmetic mean is 29.5267%. Its largest incremental year is 2020; excluding that year from both vectors still leaves +1.0611 pp geometric. It loses 0.5189 pp in 2019, gains 0.9053 pp in 2024 and 2.5675 pp in 2025 versus C. Its 2022 return is −3.6135% and MDD −11.1905%, worse than C but somewhat better than Yellow75-only D; worst annual MDD is −22.0921%, close to C's −22.0742%. This is a measured, nonredundant historical research alternative, **not** automatic replacement of the user-adopted Baseline V2. The annual effect table and full cell source hashes are `salvage_composite_ablation.csv` and `salvage_composite_cell_summary.csv`; gains from prior engines are not summed into this cube.

After the exact cube, live Jev chose `ADOPT_COMPOSITE_RET20_GREEN_MIDDLE130` with probability 0.55 and confidence 0.49, versus `KEEP_BASELINE_V2` at 0.22; its remaining probabilities and safe call metadata are in `jev_survivor_ranking.json`. The moderate confidence and historical adaptive selection prevent treating this as production or user authorization. The Job4 user gate may consider the composite and Yellow75 variant, but the current canonical research baseline remains C until separately changed by the user.

## Readiness, lineage and terminal boundary

The research rule and local replay are defined, and the same-engine comparisons are traceable through `exact_lineage_source_manifest.csv`. This does not establish clean-clone external archive restoration, complete decision-time source coverage, actual friction calibration or untouched out-of-sample durability. Formal PIT/production readiness remains blocked. Model readiness and data readiness are assessed separately in `jev_lifecycle_checkpoints.json`; the next-runtime recommendation there is advisory only and cannot authorize a new READY.

`CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json` retains all prior conclusions, distinguishes broad G-conditioned full-strategy specialization from localized G-conditioned sizing/risk value, and adds this exact interaction and salvage result with durable rejection taxonomy. `research_package_verification.json`, independent semantic review and `terminal_manifest.json` bind the evidence. Exact pushed-SHA governance CI and remote terminal ACK are required for terminal synchronization, not inferred from local tests.

The task stops at `JOB4_BASELINE_V2_YELLOW75_SALVAGE_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5`. No Job4.5 READY was created or executed. Job5/6, Freeze, production promotion, quarantine/archive deletion and 2026 outcomes remain unauthorized.
