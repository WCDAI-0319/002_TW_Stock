# Job3 General Solution — G × I/M Concentration

task_id: `JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927`
status: `COMPLETE — JOB3_GENERAL_SOLUTION_V1__AWAITING_USER_GATE`
research_status: `RESEARCH_PINNED_NOT_FROZEN`
execution_scope: `ROADMAP_JOB`
data window: 2017–2025 YEARLY_RESET; 2026 outcomes were not read.

## Decision

Pin `CURRENT_G__IM_POWER_STRONG_120` as the Job3 General Solution V1 research candidate: retain the frozen current G rule and Dynamic Trend20 lifecycle, and apply a bounded 1.2 power to the existing positive PIT-safe I×M score when normalizing same-timestamp full-cohort target weights. This is a research gate only—not a production Freeze, not permission to cross into Job3.5, and not a claim of matching 0050 in every year.

The candidate's mean annual return across invested years 2018–2025 is 22.75%, with mean formal-0050 excess of +1.13 percentage points and worst annual-reset MDD of −23.86%. The matched current-G/current-I×M reference is 21.91%, +0.29 pp mean excess, and the same worst MDD. The concentration benefit remains +0.68 pp mean excess after excluding the strongest year (2020), but mean excess in that seven-year subset remains −1.04 pp. In 2024 and 2025 the candidate returns are 15.83% and 6.63%, versus formal 0050 returns of 49.28% and 38.05%; the 2019 return is 18.05% versus 36.13%. Thus the candidate is a modest year-agnostic improvement, not a rescue witness for those benchmark years.

## Annual returns and formal-0050 excess

All figures are independent $1,000,000 YEARLY_RESET portfolios. The third column is the research-pinned candidate; no overlapping identities receive separate principal.

| Year | Current G × current I/M | Current G × score power 1.2 | Formal 0050 | Candidate excess |
|---:|---:|---:|---:|---:|
| 2017 | 0.00% | 0.00% | 17.97% | −17.97 pp |
| 2018 | 26.29% | 26.58% | −5.47% | +32.05 pp |
| 2019 | 17.63% | 18.05% | 36.13% | −18.08 pp |
| 2020 | 44.50% | 46.48% | 30.14% | +16.34 pp |
| 2021 | 41.00% | 42.64% | 19.91% | +22.73 pp |
| 2022 | −3.49% | −3.67% | −21.83% | +18.15 pp |
| 2023 | 28.33% | 29.48% | 26.77% | +2.71 pp |
| 2024 | 15.31% | 15.83% | 49.28% | −33.45 pp |
| 2025 | 5.72% | 6.63% | 38.05% | −31.42 pp |

2017 has no eligible carrier trades in this replay and is retained in the requested window, but excluded from invested-year averages and candidate selection metrics.

## G participation attribution

The matched current-I/M causal axis yields the following mean 2018–2025 effects versus current G × current I/M:

| G profile | Mean return | Mean excess vs 0050 | Worst MDD | Mean gross utilization | Interpretation |
|---|---:|---:|---:|---:|---|
| Current G | 21.91% | +0.29 pp | −23.86% | 72.66% | incumbent reference |
| YELLOW/ORANGE +0.05, RED fixed at 0 | 22.40% | +0.78 pp | −24.65% | 76.33% | small mean gain, weaker drawdown/control-year profile |
| YELLOW/ORANGE +0.10, RED fixed at 0 | 22.88% | +1.26 pp | −25.43% | 79.62% | larger mean gain but progressively worse drawdown and late control-year return |
| No-G-cap upper bound | 23.25% | +1.62 pp | −32.16% | 99.18% | diagnostic only; not promotable |

The bounded +0.05 G profile changes the annual return by −1.04 pp in 2018, +1.10 pp in 2019, +1.35 pp in 2020, −0.03 pp in 2021, −0.10 pp in 2022, +2.06 pp in 2023, +0.96 pp in 2024, and −0.41 pp in 2025. The gains therefore are not uniform across controls. In 2022, current G loses 3.49%, +0.05 loses 3.59%, +0.10 loses 3.69%, while the no-G upper bound loses 11.67%; the no-G bound also worsens worst MDD by 8.30 pp versus current G. This supports keeping current G in V1 and retaining the relaxed settings only as trade-off evidence.

Current-ledger 2018–2025 occupancy and open-time attribution are in `g_state_occupancy.csv` and each replay's `g_state_attribution.csv`. RED remains zero-cap for every promotable profile. 2022 contains 99 RED sessions; its longest contiguous RED episode is 53 sessions before recovery to YELLOW. The no-G comparison demonstrates that RED/YELLOW risk control carries useful control-year protection; state-sliced realized P&L is descriptive attribution, not an independent causal estimate.

## I/M concentration and causal decomposition

The 2×2 matrix holds the complete candidate carrier, entry, exit, G execution timing, corrected full-cohort target engine, and zero-cost assumptions fixed. Score power changes only positive same-timestamp I/M capital priority before cohort normalization.

| Matched cell | Mean return, 2018–2025 | Mean formal-0050 excess | Worst MDD |
|---|---:|---:|---:|
| Current G × current I/M | 21.91% | +0.29 pp | −23.86% |
| Current G × power 1.2 | 22.75% | +1.13 pp | −23.86% |
| G +0.05 × current I/M | 22.40% | +0.78 pp | −24.65% |
| G +0.05 × power 1.2 | 23.26% | +1.64 pp | −24.65% |

Mean marginal effects over 2018–2025 are +0.49 pp for G +0.05, +0.84 pp for score power 1.2, and +1.35 pp combined. The average interaction residual is only +0.023 pp; the combined result is close to additive, not evidence of a large G×I/M synergy. Per-year effects and residuals are in `causal_decomposition.csv`.

Against the current-G/current-I/M reference, power 0.8 yields 20.99% mean return and −0.63 pp mean excess; power 1.2 yields 22.75% and +1.13 pp. Under relaxed G, the corresponding means are 21.45%/−0.17 pp, 22.40%/+0.78 pp, and 23.26%/+1.64 pp for powers 0.8/1.0/1.2. The fixed 1.2 neighborhood point is the strongest of these bounded settings; it is retained as a compact candidate, not claimed as a globally optimized exponent.

At current G, power 1.2 lowers mean effective holdings from 503 to 429 (−14.8%), raises top-decile score capital-day share from 22.53% to 24.00%, and raises top-quartile share from 45.69% to 47.59%. In this frozen signal carrier, top-decile leader funded rate is essentially 100% (99.81% in 2022); top-quartile capture is also near 100%. The residual conversion issue is therefore not wholesale absence of leader funding: concentration changes relative exposure only modestly, and hindsight bottom-half code P&L drag remains −NT$1.41m summed across eight independent $1m years, versus −NT$1.32m for the reference. These realized leader/bottom-half labels are audit-only and never enter live scores.

The separate current-source ConvictionScore v2 candidate has 17.40% mean return and −4.22 pp mean excess at current G; its broader score smooths exposure but does not beat the current I/M baseline. Low-conviction down-weighting yields 22.15% mean return/+0.53 pp excess at current G, below the power-1.2 candidate. No low-conviction exclusion was run: fixed-direction decision-time separation is not consistent enough to justify a hard exclusion. Ret20 has diagnostic separation, but its direction reverses in multiple years. Full per-year AUCs and both fixed orientations are retained in `feature_separability_by_year.csv` and `fixed_direction_feature_auc.csv`; all realized-P&L labels are explicitly diagnostic only.

## Lifecycle interaction and robustness

Because power 1.2 materially changes effective holdings, a single bounded lifecycle interaction was tested: rebuild the incumbent Dynamic Trend20 extension from its frozen pre-extension exits, retaining the same 20-session/75th-percentile rule but requiring prior-close ret10 and ret20 each above +1%. With relaxed G × score power 1.2, it changes 2019 return from 19.19% to 19.20%, 2024 from 16.83% to 16.76%, and 2025 from 6.23% to 6.26%; mean 2018–2025 return falls from 23.26% to 23.21%. The effect is negligible and mixed, so Dynamic Trend20 remains the incumbent. No broad exit search or Add/Reduce/action-count optimization was run; those are outside Job3.

The strongest invested year in the candidate set is 2020. Excluding it, current-G × power 1.2 has 19.36% mean annual return and −1.04 pp mean 0050 excess, still +0.68 pp above the matched baseline's mean excess. Excluding 2019, 2024, or 2025 one at a time leaves the fixed candidate comparison intact; the complete exclusion and expanding/chronology windows are in `reuse_aware_validation_windows.csv`. These are reuse-aware sensitivity summaries on the same historical development window, not independent future/OOS validation.

Zero-cost replay is the baseline. A labeled one-sided turnover sensitivity at 5/10/25 bps reduces mean 2018–2025 candidate return from 22.75% to 21.07%/19.39%/14.35%; these are not observed execution fees. The matched baseline becomes 20.25%/18.60%/13.62%, so the ranking survives this mechanical sensitivity. The no-leverage, next-observable-open timing, G cap, per-code cap, and full-cohort target invariants pass. Maximum cap shortfall across all replays is 4.4e-9 of NAV; maximum reconstructed code-P&L reconciliation error is NT$1.83e-8.

## Evidence and provenance

All detailed annual outputs, state attribution, identity diagnostics, cost sensitivities, generated bounded G ledgers, and SHA lineage are retained under `DATA/derived/job3_general_solution_20260927/`. Input hashes are recorded in `input_manifest.json`; final task lineage and invariant checks are in `final_validation_manifest.json`. Market feature fields were recomputed from the point-in-time close-only feature snapshot and used for next-observable-open decisions. The external source archives are `PIT_PROXY_RESEARCH_ONLY`, not promoted to official source certification.

The portfolio engine preserved NAV X → G×X total exposure → normalized positive I×M targets across the complete valid active cohort. The runtime candidate-trade carrier SHA256 is `622ff10f690621eb81df6307f1ee328d0273169547ce052bfcb92e28b35af2cd`; the current G ledger SHA256 is `9cc899571ed4731ab3d1bdf198c1082d57cae11504d32c98ff51f3ac7b9bb8d5`. Candidate replay manifests record generated G profile hashes, cap invariants, and P&L reconciliation checks individually.

## Terminal gate

`JOB3_GENERAL_SOLUTION_V1__AWAITING_USER_GATE`. The research candidate is pinned, not Frozen. No Job3.5, Job4, Job5, or Job6 work is authorized by this result; 2026 remains sealed. A user decision is required before any cross-Job transition or production promotion.
