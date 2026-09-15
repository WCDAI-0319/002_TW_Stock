# JOB82R Rapid20 Global Denominator and Causal Stacking Alpha Research

**Task:** `JOB82R-RAPID20-GLOBAL-DENOMINATOR-AND-CAUSAL-STACKING-ALPHA-RESEARCH-20260916`
**Status:** `COMPLETE`
**Terminal recommendation:** `JOB82R_STACKING_ALPHA_LAYER_RECOMMENDED`

## Phase 1 — exact Rapid global denominator

`rapid_global_native_evaluable_universe.csv.gz` materializes 3,275,423 feature-ready, CA-clean, next-open and +30%/10-session-evaluable Rapid20 rows for 2018–2025: 59,082 positives and 3,216,341 negatives. It uses the existing research-proxy raw market archive, frozen feature readiness (`ret60`, `ret10`, `vol20`, `vol5_20`, `rs20`), existing 60-session CA quarantine, and the native next-open label. It does not use 2026.

All 1,634 JOB77 D93 CA-admissible Radar rows map into this universe; unmapped rows are zero. The prior 65,105-row 2017–2025 file remains a positive-only diagnostic population and is not used as prevalence denominator.

| Tier | Precision | Global prevalence | Absolute lift | Relative lift | Odds ratio | Positive recall | Selection rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rapid Radar | 17.3195% | 1.8038% | +15.5157 pp | 9.6017x | 11.4035x | 0.4790% | 0.0499% |
| Rapid Core | 20.1733% | 1.8038% | +18.3695 pp | 11.1838x | 13.7574x | 0.2759% | 0.0247% |
| Rapid HP | 29.3233% | 1.8038% | +27.5195 pp | 16.2564x | 22.5862x | 0.0660% | 0.0041% |

The global denominator resolves JOB81’s missing-negative limitation. Rapid Core is a modest conditional improvement over Radar with major compression; HP is a genuine high-alpha pocket but sparse (133 rows, 39 positives). Full yearly values are in `rapid_global_yearly_stability.csv`.

## Phase 2 — causal stacking overlay

The complete pre-outcome grid is stored in `stacking_configuration_grid_pre_outcome.csv`: six frozen M50×Rapid tier pairs, SAME_DAY, M50-anchored recent 1/3, Rapid-anchored recent 1/3, and pair-completion 1/3 only. It uses frozen membership/date/code/session order only. No raw feature is merged into a combined score.

Every candidate records M50 and Rapid contributing dates, causal stack date, anchor orientation and session gap. Stack labels are newly calculated from the stack date’s next tradable open: M50 +50%/20 sessions and Rapid +30%/10 sessions remain separate. A future confirmation is forbidden for each anchor family; pair completion enters only after the second event.

The strongest non-tiny M50 result is `M50_RADAR_X_RAPID_HIGH_PRECISION__M50_ANCHORED_RAPID_RECENT__W3`: 289 evaluable candidates, 63 M50 positives, 21.7993% M50-native precision, 63 codes, eight supported years, and mean confirmation delay 1.29 sessions. This exceeds frozen M50 Core’s 4.4616% parent-conditional precision, but is an evidence-only overlay candidate, not a base-lineage replacement or an authorized execution rule.

Rapid-native stack outcomes do not display the same universal gain: the strongest Rapid-oriented cells are near the frozen Rapid HP standalone precision and must remain explicitly asymmetric. No cross-lane score, allocation, portfolio, release, or change to JOB80 was created.

## Economic context and decision

`stacking_trade_context.csv` records `NOT_POLICY_REPLAYED`: JOB82 did not create a new stack exit or silently reapply/re-tune frozen exits. Therefore stack evidence is label-strength evidence, not portfolio performance or a policy-performance claim.

Answers: Rapid Radar is globally strong (9.60x matched global prevalence); Core adds conditional enrichment with compression; HP is stronger but sparse. Causal M50-anchored Rapid-HP confirmation materially enriches M50-native outcomes with non-trivial multi-year support. The incremental information remains primarily M50-directional, not proof of a symmetric Rapid improvement.

The sole recommendation is `JOB82R_STACKING_ALPHA_LAYER_RECOMMENDED`: preserve the base Job1 lanes unchanged and take a later explicit user decision on whether to formalize a `STACKING_RESEARCH_ONLY` layer. No freeze, promotion, or rewrite occurs in JOB82.
