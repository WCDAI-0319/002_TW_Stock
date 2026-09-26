# Job4 Target-Weight Semantic Repair

Task: `JOB4-TARGET-WEIGHT-SEMANTIC-REPAIR-20260926`

Status: `JOB4_TARGET_WEIGHT_BASELINE_REBUILT__AWAITING_ALGORITHM_TUNE`

Dispatch status: `COMPLETE`

Execution scope: `ROADMAP_JOB`

2026 outcomes: `SEALED_NOT_READ`

Freeze/promotion: **none**

## Decision

The old Block G residual-capacity implementation did not implement the canonical portfolio contract. A separately versioned engine now recomputes the complete active unique-code target cohort at each observable open, makes reductions before increases, and distributes `G × NAV` by positive `I × M` score. The strict lawful baseline is `I=1` and `M=1`; no source-valid non-neutral Run1 score exists, so inventing a Run1-intent comparator would violate authority.

The corrected 2017–2025 replay is complete. All executable cap invariants pass, with zero cap-shortfall sessions and maximum numerical residual `3.22e-8` NTD. This is a semantic repair baseline, not an optimized or promoted strategy. It materially changes NAV and invalidates the old causal interpretation that leaders were principally blocked because existing holdings permanently consumed G capacity.

## A. Semantic archaeology

Canonical ownership is recorded in [semantic_ownership_matrix.csv](../DATA/derived/job4_target_weight_repair_20260926/semantic_ownership_matrix.csv).

- `MODEL/ARCHITECTURE.md` defines neutral `I=1.00`, assigns candidate ranking/allocation to M, and states that G is only the outer exposure cap.
- Allocation/M V2 selects `EQUAL_SCORE_BASELINE`: `M=1` within each eligible daily cohort, normalized inside G.
- Sizing V2 selects `UNCAPPED_EQUAL_M_BASELINE`: no extra concentration ceiling beyond M and G.
- Job1 Run One was an independent-trade profit sum with no cash, overlap, cap, or execution accounting. Its retained evidence cannot validate portfolio weights.
- D79 precedence is explicitly noncanonical diagnostic evidence. It is not a lawful target-weight comparator.
- Job3 ret20, conviction, and revenue overlays remain research-only and were not used in this baseline.

Therefore the only exact reconstructible baseline is:

`target_notional(code, t) = G(t) × NAV(t) / count(unique valid investable codes at t)`

subject to explicit untradable locked exposure. Multiple live identities for the same code do not multiply its capital.

## B. Old versus intended engine

The full diff is in [old_vs_intended_engine_diff.csv](../DATA/derived/job4_target_weight_repair_20260926/old_vs_intended_engine_diff.csv). The decisive mismatch is:

- old: `residual = max(0, G×NAV − existing gross)`; only new entries share residual capital;
- corrected: all valid codes receive full-cohort targets, then current exposures are reduced or increased to those targets.

The new engine is [run_job4_target_weight_portfolio.py](../CODE/research/run_job4_target_weight_portfolio.py). It does not overwrite the historical Block G implementation or evidence. Frozen lifecycle validity dates remain fixed; invalidation produces target zero and execution occurs at the observable open. This can change the realized fill relative to the independent frozen trade ledger and is part of executable portfolio semantics, not a change to the upstream Profit/Exit rule.

## C. RED → GREEN semantic tests

The old-rule diagnostic regression proves that a new candidate receives zero residual when gross already equals `G×NAV`. The corrected implementation passes all mandatory contracts:

| Contract | Result |
|---|---:|
| Full deployment to `G×NAV` | PASS |
| Strong new candidate funded at full G | PASS; old rule fails by construction |
| Score change reduces A and increases B | PASS |
| Equal scores produce equal unique-code targets | PASS |
| G contraction and expansion | PASS |
| Overlapping identities aggregate by code | PASS |
| Lifecycle invalidation targets zero | PASS |
| Untradable reduction remains explicit locked exposure | PASS |
| Next-observable execution; no same-day signal lookahead | PASS |
| Input permutation invariance | PASS |
| Conservation subject to locked exposure | PASS |
| 2026 rejection | PASS |

The executable test file is [test_job4_target_weight_portfolio.py](../tests/test_job4_target_weight_portfolio.py).

## D. 2017–2025 clean replay

Fixed inputs: frozen Universe/Select, Entry, Profit/Exit validity, `COMPOSITION_027 / LIGHT_SWITCH_015`, OBS10, first-tradable execution, fractional zero-cost research accounting, and YEARLY_RESET. The only changed contract is portfolio target/rebalance semantics.

| Year | Old return | Corrected return | Effect vs old | 0050 return | Corrected excess | Corrected MDD | Utilization | Turnover NTD | Actions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2017 | 0.00% | 0.00% | +0.00 pp | 17.97% | -17.97 pp | 0.00% | 0.00% | 0 | 0 |
| 2018 | 0.23% | 16.22% | +15.99 pp | -5.47% | +21.69 pp | -23.86% | 69.24% | 35,853,478 | 141,964 |
| 2019 | 14.80% | 14.79% | -0.01 pp | 36.13% | -21.34 pp | -5.34% | 76.32% | 30,139,546 | 244,961 |
| 2020 | 62.66% | 32.93% | -29.74 pp | 30.14% | +2.78 pp | -15.01% | 78.61% | 37,041,066 | 206,160 |
| 2021 | 27.26% | 32.28% | +5.01 pp | 19.91% | +12.37 pp | -16.63% | 84.77% | 32,912,871 | 215,243 |
| 2022 | -1.67% | -3.00% | -1.33 pp | -21.83% | +18.82 pp | -8.60% | 38.58% | 23,481,335 | 146,568 |
| 2023 | 25.25% | 22.21% | -3.05 pp | 26.77% | -4.56 pp | -5.47% | 76.21% | 25,416,247 | 246,724 |
| 2024 | 21.78% | 11.65% | -10.13 pp | 49.28% | -37.62 pp | -8.54% | 76.91% | 35,131,709 | 255,501 |
| 2025 | 6.02% | 0.43% | -5.59 pp | 38.05% | -37.62 pp | -18.33% | 81.09% | 33,768,052 | 251,707 |

The exact table, including idle cash, gross/G utilization, old metrics, target increases/decreases, locked exposure, and redistribution, is [yearly_old_vs_target_weight_vs_0050.csv](../DATA/derived/job4_target_weight_repair_20260926/evidence/yearly_old_vs_target_weight_vs_0050.csv).

Across the replay, profit sum is `1,275,057.76` NTD and mean year-end value is `1,141,673.08` NTD. Corrected returns are not uniformly better: that is expected because this task repairs semantics rather than tunes alpha. Formal 0050 comparisons remain qualified because benchmark and strategy execution/accounting are not perfectly identical.

Locked exposure was never converted to fabricated proceeds. The largest locked exposure was `487,010.83` NTD (2023); the largest locked amount above G was `7,584.60` NTD (2019). All open-cap invariants pass in every year.

### 2019 / 2024 / 2025 leader code and exposure audit

Leader labels are hindsight-only audit labels: within-year realized-return rank `>0.90`, exactly matching the retained Job3 conversion cohort counts. They never enter target calculation. A code is counted as leader exposure only while at least one leader identity is lifecycle-valid; exposure held before the leader signal is not retroactively attributed.

| Year | Leader identities | Unique leader codes signaled | Ever held while valid | Hold rate | Mean daily leader exposure share | Leader portfolio weight avg / peak | Leader / nonleader capital-days NTD | New leader codes funded while prior G-cap | Reallocated NTD | Hold coverage |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2019 | 7,553 | 533 | 533 | 100.00% | 14.56% | 11.16% / 19.81% | 29,003,581 / 170,200,237 | 497 | 175,101 | 99.31% |
| 2024 | 7,660 | 486 | 485 | 99.79% | 11.85% | 9.13% / 15.67% | 24,397,491 / 182,894,292 | 446 | 182,839 | 98.81% |
| 2025 | 6,243 | 430 | 430 | 100.00% | 11.58% | 9.75% / 21.33% | 22,531,530 / 165,208,835 | 369 | 133,694 | 99.33% |

Median entry-session lag is zero in all three years; mean lag is `0.017`, `0.010`, and `0.002` sessions. The single 2024 leader code not held had no executable exposure during its valid episode. These code-level results directly disprove the identity-level inference that a leader was “not bought” merely because one overlapping signal identity received no separate lot.

Exit reasons remain overwhelmingly frozen `TERMINAL_40BD` (2019: 7,552/7,553; 2024: 7,620/7,660; 2025: 6,205/6,243). Hindsight-only continuation diagnostics, bounded within each calendar year, show mean returns 20 sessions after exit of `-0.69%`, `+1.74%`, and `+2.97%`, respectively. These outcomes are audit evidence only and are prohibited from live/promotable rules. Late-year episodes without same-year horizon data are excluded rather than reading 2026.

Exact outputs:

- [leader_code_exposure_summary.csv](../DATA/derived/job4_target_weight_repair_20260926/evidence/leader_code_exposure_summary.csv)
- [leader_daily_exposure.csv](../DATA/derived/job4_target_weight_repair_20260926/evidence/leader_daily_exposure.csv)
- [leader_code_episode_audit.csv](../DATA/derived/job4_target_weight_repair_20260926/evidence/leader_code_episode_audit.csv)
- [leader_exit_reason_counts.csv](../DATA/derived/job4_target_weight_repair_20260926/evidence/leader_exit_reason_counts.csv)

## E. Prior-conclusion impact

The exact classification is in [prior_conclusion_impact_matrix.csv](../DATA/derived/job4_target_weight_repair_20260926/prior_conclusion_impact_matrix.csv).

- **UNAFFECTED:** upstream Universe/Select/Entry, Profit/Exit validity, G states, OBS10 eligibility, and decision-time feature separability.
- **NEEDS_REPLAY:** Allocation, Sizing, Add/Reduce, Replacement, capital routing, integrated NAV, and any candidate comparison that used the old executor.
- **INVALIDATED:** identity-level funded-rate as proof that a leader code was not bought, and the causal claim that occupied G was irreducible capital unavailable to new candidates.

The mismatch survived earlier audits because Block E/F explicitly handed cash, overlap, rebalance, and NAV ownership to Block G; Block G tests emphasized cash/cap/timing rather than the full target-weight invariant; Run1 had no portfolio allocation semantics; and later Replacement/Add-Reduce work treated the resulting funding symptom as a feature problem rather than testing the base rebalance contract.

## F. Evidence inventory for the next algorithm

No add/reduce tuning was performed. [add_reduce_evidence_inventory.csv](../DATA/derived/job4_target_weight_repair_20260926/add_reduce_evidence_inventory.csv) inventories the available PIT status for score delta, ret10/ret20, trend/volatility quality, volume acceleration, revenue confirmation, repeat strengthening, current unrealized profit, relative profit, holding age, distance from target, warning state, and liquidity/turnover proxies.

[next_algorithm_interaction_matrix.csv](../DATA/derived/job4_target_weight_repair_20260926/next_algorithm_interaction_matrix.csv) records bounded next-task hypotheses. Any future algorithm must optimize execution/turnover around the target-weight objective; it may not replace `G × I × M`, confer permanent priority on incumbents, or use future return, future winner/MFE, benchmark leader identity, date/year identity, or 2026 outcomes.

## Exact lineage

- Reconstructed OBS10 frozen input: `496,969` identities; SHA256 `04d47238f0431624089e19f5aa34d550dad22407794802db745a4167f97e3999`.
- G ledger SHA256: `a59c744935c51e468dc5bbbbf786321d561857646495ff8397e0f627d8c0b20d`.
- 2017–2021 market archive SHA256: `1711dff8eed15fcc9493343d7cd0792ac856a3065d235746943bb57f020079ca`.
- 2022–2025 market archive SHA256: `b4aaa9258bc351569c023f6ee896802c6000718cec7b79ef618116474f58277a`.
- Corrected yearly table SHA256: `13c939225cca1a5c48b8c9eb1961fcb8eb99d0df8a807342ad6a8886b7c14d8e`.
- Engine SHA256: `d1a05bb5fd66fafac70ee2c40dd43f2f1161461a0865aa27e922e5b64bb05054`.
- Evidence builder SHA256: `0138c85343e9625d0406bdf88ef371f3a28a4dc231a9155616c231dd88820546`.
- Semantic test SHA256: `39254f494162348de56e8fbae1c6bf1d916e4a08db754eb1fcb86a9a6a027802`.
- Full machine lineage is in [portfolio_nav_result.json](../DATA/derived/job4_target_weight_repair_20260926/corrected_equal_im/portfolio_nav_result.json) and [evidence_manifest.json](../DATA/derived/job4_target_weight_repair_20260926/evidence/evidence_manifest.json).

## Rule and workspace audit

The terminal status change is backed up under `HISTORY/backup/2026-09-26T-job4-target-weight-semantic-repair/`; its restored content matches base Git blob `ae655737218e165dc60b792e7705f6cba76afe66`. Repository ownership audit, model cutover audit, model reference audit, terminal-evidence validation, and the current-status token check pass. `DATA/Download/` contains zero files.

| Audit class | Count |
|---|---:|
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 1 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |
| Status | PASS |

Workspace hygiene is `WARN` but not a checkpoint blocker: the reconstructed 31.9 MB input ledger and 72.2 MB detailed target-event/code-exposure replays are intentionally ignored local reproducibility artifacts; compact canonical summaries, code-level episodes, daily leader exposure, hashes, and rebuild code are tracked. No cleanup, deletion, or relocation was performed.

Terminal: `JOB4_TARGET_WEIGHT_BASELINE_REBUILT__AWAITING_ALGORITHM_TUNE`.
