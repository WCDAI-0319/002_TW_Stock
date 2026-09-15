# JOB81R Job1 Alpha Strength Audit — 2026-09-16

**Task:** `JOB81R-JOB1-ALPHA-STRENGTH-AUDIT-AND-FREEZE-DECISION-20260916`
**Status:** `COMPLETE`
**Terminal recommendation:** `JOB81R_ALPHA_STRENGTH_INCONCLUSIVE`

## Scope and comparability

This is a read-only audit of the frozen JOB80 Job1 contract. It changed no selector, label, threshold, feature, policy, trade exit, PIT status, source, or 2026 seal. All count and lift calculations use the frozen JOB76/JOB77 membership and labels; cross-lane aggregate results retain the JOB78 materialized unique-participant weighting; return context is descriptive from the JOB80 retained ledger only.

The materialized denominator map is at `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/denominator_map.csv`.

| Comparison | Selected | Positives | Baseline status |
|---|---:|---:|---|
| M50 Radar vs CA-clean mother | 484,023 | 14,354 | exact +50%/20BD label, CA, evaluability universe |
| M50 Core vs Radar parent | 142,371 | 6,352 | exact nested parent |
| Rapid Radar vs global | 1,634 | 283 | global **positive-only** universe retained; global negatives not materialized |
| Rapid Core vs Radar parent | 808 | 163 | exact nested parent |
| Rapid HP vs Core parent | 133 | 39 | exact nested parent |

The Rapid companion file named `native_ca_positive_label_universe` contains 65,105 positives, not a full positive-and-negative population. Its lookup adds the 1,351 Radar negatives but still does not materialize the non-selected global negatives. Therefore Rapid Radar global prevalence, absolute/relative lift, odds ratio, selection rate, and information concentration are deliberately `NA`; its positive-universe recall is 0.4347%. This is an evidence limitation, not a reason to infer a denominator.

## Frozen-tier alpha evidence

| Frozen tier / comparison | Precision | Baseline prevalence | Absolute lift | Relative lift | Odds ratio | Positive recall |
|---|---:|---:|---:|---:|---:|---:|
| M50 Radar / mother | 2.9656% | 2.3938% | +0.5717 pp | 1.2388x | 1.2461x | 62.5474% |
| M50 Core / Radar | 4.4616% | 2.9656% | +1.4960 pp | 1.5045x | 1.5280x | 44.2525% |
| Rapid Radar / positive-only universe | 17.3195% | NA | NA | NA | NA | 0.4347% |
| Rapid Core / Radar | 20.1733% | 17.3195% | +2.8538 pp | 1.1648x | 1.2064x | 57.5972% |
| Rapid HP / Core | 29.3233% | 20.1733% | +9.1500 pp | 1.4536x | 1.6418x | 23.9264% |

The full precision, compression, recall, concentration, and odds calculation is in `alpha_strength_metrics.csv`. M50 has exact positive lift in all eight available years for both Radar and Core. Rapid Core has positive parent lift in 7/8 years; HP has positive parent lift in 6/8 years with only 39 total positives and two years with no positive HP event. Those latter constraints rule out treating HP stability as a broad global-alpha proof.

## Existing references and concentration

No candidate search or threshold comparison was run. `simple_baseline_comparison.csv` re-expresses only existing JOB74/JOB76 and JOB77 archived/current evidence. In particular, M50 Core’s 4.4616% precision exceeds the existing JOB76 P80 reference’s 4.3692%; Rapid Core’s 20.1733% exceeds the archived 19.7895% and current 18.1818% descriptive references, while Rapid HP’s 29.3233% is highest but sparse.

`positive_concentration.csv` reports positive-code and positive-year concentration for every frozen tier. It is descriptive only and does not change any membership. M50 industry concentration remains sourced from JOB76 rather than re-derived under a new taxonomy.

## Cross-lane evidence

`cross_lane_incremental_information.csv` retains every required pairing at exact, ±1, and ±3 sessions. It separately reports M50’s +50%/20BD outcome and Rapid’s +30%/10BD outcome, so no cross-lane label merger is implied.

At exact-session matching, M50 Core’s native precision rises from 4.4616% to 13.3197% with Rapid Radar (2.9854x), 14.2578% with Rapid Core (3.1957x), and 18.2927% with Rapid HP (4.1000x). M50 Radar with Rapid HP rises from 2.9656% to 18.3673% (6.1935x). The same co-signal sets do not show a reliable Rapid uplift: exact Rapid native changes range from -0.74 pp to -3.71 pp. This is asymmetric conditional evidence, not a stacking rule, portfolio, or new execution policy.

Aggregate counts and weighting are canonical JOB78 materialized values (for example, M50 Core × Rapid Radar: 998 exact, 2,954 at ±1, and 6,582 at ±3). `cross_lane_yearly_alpha_stability.csv` supplies native-label yearly descriptive checks; sparse years can be negative or undefined and do not override the aggregate caveat.

## Frozen-ledger return context

`trade_return_context.csv` is a descriptive grouping of the frozen JOB80 retained ledger and does not recompute exits. Mean realized return is 3.0469% for M50 Core (116,432 trades), 2.4379% for M50 Radar (396,247), 3.2236% for Rapid Core (756), 6.9778% for Rapid HP (127), and 1.5123% for Rapid Radar (1,526). These values are not portfolio returns and are not used to select a configuration.

## Answers and freeze decision

1. **Is M50 alpha demonstrated?** Yes, within its exact frozen mother/parent denominators: both frozen tiers lift precision in every available year, with M50 Core adding 1.4960 pp versus Radar.
2. **Is Rapid alpha demonstrated globally?** Not to the same evidentiary standard. Its frozen hierarchy improves conditionally (Core and HP versus their exact parents), but its global negative denominator was not retained.
3. **Does yearly evidence require reopening M50?** No. The exact M50 tests are positive in all eight available years.
4. **Does yearly evidence require reopening Rapid?** No specific selector is invalidated, but the global-comparability gap prevents a full lane-level alpha conclusion.
5. **Does cross-lane evidence justify stacking now?** No. The result is asymmetric and conditional; it supports, at most, a later separately governed stacking-research question.
6. **Do frozen-ledger returns resolve the evidence gap?** No. They are descriptive return context, not a replacement for a label-compatible global denominator.

Accordingly the only terminal recommendation is **`JOB81R_ALPHA_STRENGTH_INCONCLUSIVE`**. JOB80’s reproducibility evidence remains intact, but the Job1 freeze decision remains pending the user’s decision; JOB81R neither reopens a lane nor changes the frozen contract.

## Produced evidence

- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/denominator_map.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/alpha_strength_metrics.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/yearly_alpha_stability.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/simple_baseline_comparison.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/cross_lane_incremental_information.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/cross_lane_yearly_alpha_stability.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/trade_return_context.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/positive_concentration.csv`
- `DATA/derived/job1_alpha_audit/job81r_alpha_strength_audit_20260916/source_manifest.csv`
