# Job3 T86 information-value test

task_id: JOB3-T86-INFORMATION-VALUE-TEST-20260925
status: COMPLETE
terminal_conclusion: T86_INCREMENTAL_SEPARABILITY_NO_NAV_VALUE
terminal_status_sync_token: JOB3T86VALUE
uses_2026_outcomes: false

## Decision

T86 has weak, exploratory conditional separability in the dealer-persistence
view, but neither the original trust-flow center nor the stronger diagnostic-led
dealer center improves portfolio NAV broadly over ret20. Retain ret20 as the
research reference. No promotion, Freeze, Rescue reopening or Job4 authorization
follows. The previous Rescue terminal result remains unchanged.

This is a bounded information test, **not an exhaustive proof that every possible
T86 formulation has no value**, and not statistically independent validation.

## Design, source and semantic gate

The original [predeclaration](../DATA/derived/job3_t86_information_value_20260925/PREDECLARATION.md)
selected trust20 signed-flow / absolute-flow strength before new diagnostics.
The small family contains trust, dealer and modern foreign 5/20-session signed
sum, normalized strength and mean-sign persistence. No native foreign/total
cross-regime stitching. Legacy comparable foreign stays NA. Missing code/session
observations remain NA; an observed all-zero window alone becomes zero strength.

All 2,194 manifest-selected 2017–2025 source files passed SHA256 checks. Only
existing strategy codes were retained; T86 ALL instruments never expanded the
universe. At signal-close 13:30 Taipei, scores use the latest report whose
**reconstructed next-session 09:00** availability has passed, never that day's
report. This remains HISTORICAL_VERIFIED_RECONSTRUCTION, not retroactive PIT
certification. Market/strategy inputs remain PIT_PROXY_RESEARCH_ONLY.

Both quarantine carriers reconcile one-to-one to 496,969 identities. They are
already OBS10-filtered: target-year decile leaders are 7,553 / 7,660 / 6,243,
not the earlier unfiltered 7,819 / 7,763 / 6,599 cohorts. No frozen labels were
rewritten. Leader return labels are diagnostic-only, never score inputs.
2017 has no strategy entries and no separability cohort; NAV is flat NT$1m.

Complete trust/dealer20 coverage is 38.65%–48.95% of identities by invested year.
Uncovered T86-only priorities are neutral; combined scores fall back to ret20.
Coverage is not interpreted as zero flow. Industry concentration cannot be
certified without a PIT taxonomy in the fixed carrier; lane and code concentration
are materialized instead, explicitly not substitutes for an industry claim.

Scores rank unique codes within signal dates, then use multiplier 0.5+percentile
and the incumbent cohort normalization. Universe, Select, Entry, Exit, G,
OBS10, sizing/add-reduce and execution are unchanged. One cash pool and original
fractional, zero-cost semantics apply. No active add/replacement orders were used.

## Separability and bounded follow-up

Trust center: conditional weighted AUC within ret20 deciles **0.49510**, positive
in 4/8 invested years. No trust-weight neighbourhood was run. Both mandated
trust NAV comparisons were nevertheless completed and retained.

The predeclared diagnostic family showed more consistent dealer20 persistence.
The [follow-up declaration](../DATA/derived/job3_t86_information_value_20260925/DEALER_FOLLOWUP_DECLARATION.md)
fixed this one interpretable score and weights before dealer NAV: pure T86,
combined center 0.5, and only 0.25/0.75 neighbours after its gate passed.
Dealer rank conditional AUC is **0.51870**, positive in 5/8 years. It is
diagnostic-selected, with overlapping identities and reused historical years;
there is no significance or out-of-sample claim. Dealer hedging/intermediation
is not automatically informed fundamental accumulation.

The combined dealer score's all-identity AUC is below ret20 in every invested
year. Thus conditional information does not imply a superior whole-book ranker.
Available-source-only comparisons are separated from all-identity comparisons;
paired coverage AUCs, equal-date controls, rank correlations, decile/quartile
capture/enrichment and lane/code concentration are in the machine package.

## Stateful yearly-reset results

Every year starts with NT$1,000,000; no carried PnL or capital. Returns below are
percent. Formal 0050 is the existing official-source total-return reconstruction
with ex-date-close dividend reinvestment and the 2025 split. Strategy execution
inherits price-based, zero-cost returns, not newly added dividend cash flows.

| Year | Ret20 | Trust-only | Ret20+trust | Dealer-only | Ret20+dealer center |
|---|---:|---:|---:|---:|---:|
| 2017 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2018 | 0.7061 | 0.2150 | 0.8734 | 0.0901 | 0.8142 |
| 2019 | 14.8561 | 14.8798 | 14.9061 | 14.8112 | 14.8713 |
| 2020 | 70.0928 | 62.9120 | 68.9639 | 63.8739 | 69.4618 |
| 2021 | 26.8547 | 27.3531 | 26.7469 | 28.1788 | 27.1539 |
| 2022 | -2.3825 | -1.9116 | -2.4735 | -1.7599 | -2.3961 |
| 2023 | 26.2009 | 25.3179 | 25.8797 | 25.8577 | 26.1438 |
| 2024 | 23.1541 | 21.3545 | 22.5349 | 22.4965 | 23.1084 |
| 2025 | 7.8057 | 6.2171 | 7.3890 | 5.8272 | 7.1951 |

The original IDs `T86_PRIORITY_ONLY_V1` / `RET20_X_T86_PRIORITY_V1` remain the
trust center. Dealer follow-up IDs are explicitly separate, not replacements
of those artifacts. Incumbent prior NAV is referenced by verified carrier,
events, daily NAV, registry and source hashes; six new full NAVs were run.

| Target | Formal 0050 | Dealer center | Excess (pp) | Increment vs ret20 (pp) | Frozen-gap closure |
|---|---:|---:|---:|---:|---:|
| 2019 | 36.1301% | 14.8713% | -21.2587 | +0.0153 | 0.3284% |
| 2024 | 49.2776% | 23.1084% | -26.1692 | -0.0457 | 4.8228% |
| 2025 | 38.0523% | 7.1951% | -30.8573 | -0.6106 | 3.6704% |

Gap closure = (candidate−frozen)/(formal0050−frozen), not percentage-point return.
All target gaps remain large. Dealer center's annual increment is positive in
only 3/8 invested years, mean **−0.11693 pp**, median **−0.02964 pp**. Controls
include damage in 2020 (−0.63104 pp), 2022 (−0.01359 pp), 2023 (−0.05703 pp),
and gains in 2018 (+0.10812 pp), 2021 (+0.29921 pp). No year is hidden.

| Fixed dealer T86 weight | Mean annual increment vs ret20 | Positive invested years |
|---|---:|---:|
| Weak 0.25 | −0.05745 pp | 3/8 |
| Center 0.50 | −0.11693 pp | 3/8 |
| Strong 0.75 | −0.17823 pp | 3/8 |

The neighbourhood consistently rejects broad NAV benefit; the weakest loss is
not relabeled a winning model. Dealer-only loses 0.98904 pp/year on average
versus ret20; trust+ret20 improves only 2/8 years. All alternatives remain
traceable rejected research evidence. Frozen-relative effects are also retained.

## Portfolio conversion and risk

Dealer-center decile-leader funding versus incumbent, in 2019 / 2024 / 2025:

- Funded rate: 48.06% / 52.48% / 60.00%, versus 47.49% / 52.40% / 60.00%.
- Funded-notional share: 9.25% / 8.47% / 10.07%, versus 9.37% / 8.55% / 10.28%.
- Leader capture in the top rank decile: 18.13% / 16.03% / 17.11%, versus
  18.43% / 16.16% / 17.17%.

Slightly more funded identities do not mean more leader exposure: leader capital
share falls in all three targets. Exact lot-order reconciliation honours the
frozen equal-M branch and excludes annual-ineligible identities; overlapping
identities never receive independent full portfolio capital. The machine table
includes decile/quartile leaders, same-date controls and both mean/median initial
fractions. `initial_funded_fraction` divides by that entry date's funded cohort;
`initial_nav_fraction` divides by opening portfolio NAV. Neither is a fill ratio
against requested allocation. Funded-rate counts can include fractional dust;
NT$1/NT$100 minimum-initial-notional rates are also reported.

Dealer-center target-year MDDs are −6.7241% / −17.5806% / −17.1148%; utilization
72.2342% / 72.6190% / 78.0635%; idle cash is the complement. Turnover notionals
are NT$21.4620m / 25.6364m / 24.9365m. These improvements/trade-offs do not
compensate for the failed incremental NAV test. All years, wealth, funded lots,
turnover and locked-exposure metrics are in `annual_comparison.csv`.

All seven evaluated/reference streams pass inherited G/open-cap and nonnegative
cash checks; maximum numerical voluntary-cap excess is 1.45e−8 NTD, below 1e−5
tolerance. Frozen sizing is **UNCAPPED_EQUAL_M**: its position cap follows G.
The engine's 10% parameter applies only to add/replacement, neither enabled here.
This result does **not** assert a hard 10% initial per-code cap. Involuntary G=0
locked exposure is separately retained, not erased from risk evidence.

## Reproduction, integrity and handoff

Primary machine package:
`DATA/derived/job3_t86_information_value_20260925/`.
See `input_manifest.json`, candidate JSONs, `annual_comparison.csv`,
`leader_conversion.csv`, `matched_controls.csv`, `cap_audit.csv`, diagnostic
tables and `local_artifact_manifest.csv`. Large inputs/features/lot evidence
remain durable locally under the manifested `DATA/cleaned/` task directory;
they are not cache and were not deleted. Quarantine remains read-only.

Run `python -m CODE.research.run_job3_t86_information_value` with stages
`build`, `diagnose`, `dealer`, then `nav --candidate <declared ID>` for each of
the six candidates, and `summarize`. Use research Python with numpy/pandas.
No new source retrieval is required. Source and reference hashes fail closed.

Focused TDD, independent Standards/Spec review, governed-folder ownership and
model dependency/reference checks are recorded in
[VERIFICATION.md](../DATA/derived/job3_t86_information_value_20260925/VERIFICATION.md).
The complete repository test suite is **not globally green**: historical
current-authority assertions and missing pytest imports are disclosed there.
Task-specific tests and the exact governance CI gate are separate checks.

User decision boundary: this evidence does not support adopting the tested T86
ranking. Any differently scoped information research, Rescue reopening, model
promotion/Freeze or Job4 launch requires its proper authority. 2026 stays sealed.
