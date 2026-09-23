# Job3 Third Revision — Run One Transfer Validation

Status: `COMPLETE__RUN1_TRANSFER_VALIDATION__NO_PARAMETER_PROMOTION`.

Basis: `CURRENT_JOB1_JOB2_FROZEN_OBSERVABLE_10D_BASELINE__COMPOSITION_027__LIGHT_SWITCH_015__PIT_PROXY_RESEARCH_ONLY`.

This report rebuilds Run One mechanisms with current frozen identities and
next-observable-open execution.  It is availability/PIT-proxy research only:
no 2026 outcome, future label, realized-outcome selection, G composition
change, or lifecycle Freeze is involved.

## H03 boundary before the transfer block

The stateful add-lot path is independently accounted and operates after the
existing G reduction step.  It requires an already-held code, an
I-confirmed repeat ignition, a next-observable open, residual global G cap,
cash, and a 10% opening-NAV per-code ceiling.  Original and add lots retain
separate lot identifiers, exits, G=0 locks, and first-tradable-open forced
exit treatment.

`NO_ADD` exactly reproduces frozen yearly returns.  The first bounded
second-ignition schedules are deliberately weak in 2019 and therefore do not
hold up the mandatory Run One transfer sequence:

| Candidate | Executed add lots | 2019 delta pp | 2024 delta pp | 2025 delta pp | YEARLY_RESET profit-sum delta | Open-cap invariants |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `ADD_25_SECOND_ONLY` | 253 | +0.012636 | +0.000026 | +0.011527 | +NT$1,040.15 | PASS |
| `ADD_50_SECOND_ONLY` | 238 | +0.038084 | +0.000052 | +0.011629 | +NT$2,081.93 | PASS |
| `ADD_100_SECOND_ONLY` | 227 | +0.054802 | +0.000103 | +0.011679 | +NT$3,851.83 | PASS |

These are bounded H03 screens, not a promotion.  Their schedule extension
work is retained as non-blocking evidence while R1--R6 proceeds.

## Transfer matrix

| Run One mechanism | Current reconstruction | Problem-year result | Full-period side effect | Disposition |
| --- | --- | --- | --- | --- |
| R1 D56 targeted coverage | Current `REFINE_S_R0.450_V2.500_D36_OFF` frontier, fixed `D46-MAX-T40-20BD`, then frozen OBS10 | 16 pre-liquidity restored identities / 9 codes, but **0** pass OBS10 | 2019 NAV delta 0.000000pp; formal 0050 gap recovery 0.000000pp | `REJECTED__TARGETED_RESTORATION_NOT_EXECUTABLE_UNDER_FROZEN_OBS10` |
| R2 D58 wide + conditional quick failure | Mandatory Select x next-open conditional failure-exit 2x2 | Conditional exit improves 2025 +3.892539pp; relaxed Select contributes only +0.008466pp beyond it and harms 2019 -0.045211pp | No interaction justification for relaxed discovery | `REJECT_RELAXED_DISCOVERY__RETAIN_CONDITIONAL_EXIT_FOR_R6` |
| R3 D62/D63 no follow-through | D1/D3 next-open failure overlay only on weak or I-unconfirmed non-HP frozen identities | Full-period F1/F2/F3 rule neighbourhood tested | F3 is positive but F2 is negative; no stable parameter promotion | `REJECTED_FOR_PROMOTION__NEIGHBOUR_UNSTABLE` |
| R4 D69 repeated weak/add-on pressure | Exact recovered weak state, 10-session same-code count; strong excluded | 109 exact D69 blocks; 2019 -0.047925pp standalone | -NT$95.80 standalone; R3 interaction +NT$579.98 but degrades 2019 vs R3 | `REJECTED__NEGATIVE_OR_IMMATERIAL_EFFECT` |
| R5 D72 weak-repeat proof tightening | Recovered weak-repeat state; D5-to-D3, next observable open; strong untouched | 253 pressure rows, 2 qualifying releases; 2019/2024/2025 all 0.000000pp | Zero standalone and zero R3 interaction | `REJECTED__NO_MARGINAL_EFFECT` |
| R6 integrated strength-aware lifecycle | R3, R3+R4, R3+R5, R3+R4+R5 in identical stateful NAV | R3+R4 has +NT$579.98 vs R3 but -0.040119pp in 2019; R5 has no marginal impact | All four cells replayed; no recoverable combination earns a robust promotion | `COMPLETE__NO_PARAMETER_PROMOTION` |

## R3 implementation evidence

`CODE/research/build_job3_run1_failure_exit.py` creates the candidate without
changing the frozen carrier schema.  The revenue availability join has an
explicit preserved source-row identity, preventing a code-sorted join from
writing an exit to another frozen identity.  The D62 adapter sees a local
`holding_bd` alias only at its boundary; the carrier remains
`holding_sessions`.

The applied rule observes D1/D3 after entry and releases no earlier than the
following observable open.  `HIGH_PRECISION` and I-confirmed rows are
controls; they do not inherit weak/no-follow-through tightening.

The local fixed-neighbour screen is directionally stable:

| Variant | Applied next-open exits | 2025 delta pp |
| --- | ---: | ---: |
| `D62-F1-D1-CLOSE-DOWN-NEXTOPEN` | 19,799 | +2.525744 |
| `D62-F2-D3-MFE4-NEXTOPEN` | 24,350 | +2.488321 |
| `D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN` | 27,567 | +3.892539 |

Durable result manifests and yearly NAV are:

- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f3_2025_pre_liquidity.csv.manifest.json`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f3_2025_nav_20260923/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f3_2025_nav_20260923/portfolio_nav_result.json`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f1_2025_pre_liquidity.csv.manifest.json`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f1_2025_nav_20260923/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f2_2025_pre_liquidity.csv.manifest.json`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f2_2025_nav_20260923/yearly_reset_portfolio_profit_sum.csv`

Next work is mandatory R3 F1/F2 neighbour validation, then R1/R2/R4/R5; R6
may only combine survivors.  Nothing here authorizes a model promotion or a
Job4 transition.

## R1 targeted-coverage identity screen

R1 does not use the broad no-filter or no-D36 path.  The exact current
adjacent Rapid selector `REFINE_S_R0.450_V2.500_D36_OFF` was screened against
the frozen Rapid identities for 2019 using only `(signal_date, code)` keys.
It has 42 selector identities against 34 frozen Rapid identities; the
targeted restoration slice is 16 identities across 9 codes and includes
`5259`.  The screen reads no labelled/outcome columns.

The required executable follow-through was then run: fixed current
`D46-MAX-T40-20BD` exits, locked G ledger, equal-score / uncapped sizing, and
frozen OBS10.  **None of the 16 reconstructed identities has ten consecutive
observable positive-volume sessions at decision time.**  Therefore no R1
lot enters the stateful NAV, which exactly reproduces the frozen 2019 return
of 14.801297%.  Formal 0050 total return was 36.130078%, so the 21.328781pp
baseline gap has 0.000000pp recovery.  R1 is rejected on executable
observability, not on a post-hoc outcome filter.

Evidence: `DATA/derived/job3_third_revision/r1_targeted_rapid_coverage_2019.json`,
`DATA/derived/job3_third_revision/r1_targeted_d46_obs10_nav_20260923/`.

## R2 mandatory 2×2

All four cells use the same current G / execution carrier.  Conditional exit
is the R3 `D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN` weak/unconfirmed scope; relaxed
Select is the already reconstructed adjacent M50 `B_RELAX_W0.5_S3.50` carrier.

| Select | Exit | 2019 return | 2025 return | 2025 delta vs frozen/frozen |
| --- | --- | ---: | ---: | ---: |
| frozen | frozen | 14.801297% | 6.019344% | 0.000000pp |
| relaxed | frozen | 14.756086% | 6.060311% | +0.040967pp |
| frozen | conditional | 14.801297% | 9.911882% | +3.892539pp |
| relaxed | conditional | 14.756086% | 9.920348% | +3.901005pp |

The interaction is +0.008466pp in 2025 beyond frozen Select + conditional
exit, while retaining the known 2019 degradation.  It does not rescue broad
discovery and is rejected.  The conditional-exit mechanism remains an R6
input candidate independently of relaxed Select.

## Superseded pre-recovery R4--R6 state-mapping record

The current frozen carrier exposes `MONSTER50/RADAR`, but not Run One's
discrete `WEAK_IGNITION` and `BALANCED_ADDON` states.  To avoid treating a
lifetime repeat ordinal as D69 evidence, R4 recomputed the exact available
analogue: prior same-code, same-lane entries within 10 sessions, with
Monster50/RADAR scope and I-confirmed rows excluded.  That still marks
159,885 rows (27,609 in 2019 and 19,193 in 2025).  This is orders of magnitude
larger than the four historical D69 blocks and would be a new mass Select
suppression, not a bounded transfer validation.  It is therefore rejected
before NAV rather than tuned against outcomes.

R5 requires that same unavailable weak/addon repeat state to decide when a
D3 proof window applies.  Generalizing it to all RADAR rows would repeat the
R4 scope error; using a future loss/no-follow-through label would violate
decision-time rules.  R5 consequently fails closed.

This pre-recovery record is retained only to show why a RADAR proxy was not
accepted.  It is superseded by the exact state reconstruction and full R6
matrix below.

## 2026-09-23 full recovery authority supersession — complete

`JOB3_THIRD_REVISION_RUN1_FULL_RECOVERY_VALIDATION_20260923` supersedes the
earlier R1/R4/R5/R6 fail-closed dispositions above.  The rows below are the
current recovery record; no lifecycle or model promotion follows from them.
All inputs remain 2017--2025 decision-time carrier evidence with 2026 sealed,
and all NAV remains `PIT_PROXY_RESEARCH_ONLY`.

### R1 — full D46 and execution-availability recovery

The former R1 builder loaded only 2018--2019 market rows.  It consequently
dropped eight valid December-2019 decisions whose D46 exits occur in 2020.
The repaired builder loads 2018--2020 and retains all 16 reconstructed
identities (nine codes) before the availability branch.  The YEARLY_RESET
engine was also regression-tested for a prior-calendar-year signal executing
at the current year's first observable open.

| availability branch | restored executable identities | 2019 return | marginal delta vs appropriate no-R1 control | R1 disposition |
| --- | ---: | ---: | ---: | --- |
| `NO_FILTER` | 16 | 14.699573% | -0.101724pp vs frozen OBS10 | no participation recovery |
| `OBSERVABLE_5D` | 9 | 14.786850% | -0.014447pp vs frozen OBS10 | no participation recovery |
| `OBSERVABLE_10D` | 3 | 14.801297% | 0.000000pp vs frozen OBS10 | no marginal contribution |
| `OBSERVABLE_20D` | 3 | 15.064700% | 0.000000pp vs matching OBS20 no-R1 control | no marginal contribution |

Every branch was replayed in the stateful NAV engine with fixed current G,
next-observable-open execution, no leverage, and open-cap invariants passing.
Thus the restored identities are neither an alpha recovery nor a
liquidity-suppressed alpha recovery.  The 0050 2019 gap is not recovered.

Evidence: `CODE/research/build_job3_r1_targeted_nav_input.py`,
`DATA/derived/job3_third_revision/r1_full_recovery_20260923/`, and the four
`nav_*` yearly-reset outputs under that directory.

### R4/R5 state recovery matrix

The missing M50D23-0006 weak clause was recovered from
`MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`:
`industry_rs20 >= 0.00873596277146 AND ret20 <= 0.795691408487`.
The recovered D31/D36 state panel is then joined only by exact frozen identity
keys and is available after signal-day close for T+1 execution.  It produces
8,910 `STRONG_IGNITION`, 432 `WEAK_IGNITION`, and 487,627 explicit
`OTHER_UNMAPPED` identities on the OBS10 carrier.  No `BALANCED_ADDON`
identity is invented: its archived accepted-path construction has no exact
current-carrier join and remains unmapped.

The exact D69 session convention is now implemented on the G decision
calendar, not a RADAR proxy or lifetime ordinal.  It finds 109 weak-state
blocks and 253 weak-repeat D72 pressure events.  Strong ignition is excluded
from both overlays.  State coverage is year-agnostic: weak counts are
8/48/115/84/68/27/46/36 in 2018--2025; 98.111911% of Monster50 identities
remain explicitly `OTHER_UNMAPPED`, rather than being silently treated as
weak.  Recovered strong/weak identities map across current CORE/RADAR as
3,198/5,712 and 158/274 respectively; `BALANCED_ADDON` remains explicitly
unmapped because no exact current decision-time construction was recovered.

Evidence: `CODE/research/build_job3_run1_state_ledger.py`,
`CODE/research/build_job3_run1_d72_weak_repeat_exit.py`, and
`DATA/derived/job3_third_revision/run1_full_recovery_20260923/`.

### R4/R5/R6 completed stateful checkpoints

The rebuilt R4 and R5 stateful NAVs use the same frozen OBS10 control and
current G cap.  R4's 109 exact recovered D69 weak-state blocks reduce 2019
by 0.047925pp and 2024 by 0.010670pp, for a -NT$95.80 full-period
profit-sum delta.  R4 is therefore `REJECTED__NEGATIVE_PROBLEM_YEAR_EFFECT`.

R5 reconstructs the D72 weak-only D3 guard.  Of 253 recovered weak-repeat
pressure identities, two qualified for a next-open D3 release in 2025; its
stateful NAV delta is exactly zero across 2019, 2024, 2025, and full-period
profit sum.  R5 is `REJECTED__NO_MARGINAL_PORTFOLIO_EFFECT`.

For R6, the initial 2025-only F3 screen is retained only as a screen.  The
promotion-relevant run applies the same `D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN`
rule to every 2017--2025 decision-year, while retaining each frozen trade's
original YEARLY_RESET eligibility date.  The latter pin prevents an
exit-only challenger from admitting a formerly cross-year identity.

| year | R6 F3 delta vs same-engine frozen OBS10 control |
| ---: | ---: |
| 2018 | +3.324445pp |
| 2019 | +2.724805pp |
| 2020 | -0.606750pp |
| 2021 | +6.735988pp |
| 2022 | -1.218126pp |
| 2023 | +4.201162pp |
| 2024 | +0.175932pp |
| 2025 | +3.892539pp |

The year-agnostic F3 candidate increases YEARLY_RESET profit sum by
NT$192,299.96.  It has no leverage or open-cap violation.  Its cost is
materially higher turnover and worsened MDD in 2018, 2019, 2021, 2022,
2023, and 2024; 2020 and 2025 MDD improve.  The required neighbouring-rule
and focal-year checks are completed below.

### R6 — full neighbouring-rule and focal-year validation

All three D62 rules were rebuilt across the full 2017--2025 carrier, with
the frozen identity's original YEARLY_RESET eligibility date pinned.  They
therefore compare exit semantics only: they cannot admit an identity merely
because an earlier counterfactual exit changes the calendar-year boundary.
Each uses next-observable-open fills, the frozen `LIGHT_SWITCH_015` outer
cap, no leverage, and passes every opening-cap invariant.

| rule | full-period profit-sum delta vs same-engine control | 2019 delta | 2024 delta | 2025 delta | result |
| --- | ---: | ---: | ---: | ---: | --- |
| `F1 D1 close-down` | +NT$135,120.96 | +1.248395pp | +0.356738pp | +2.525744pp | positive but less selective |
| `F2 D3 MFE4` | -NT$48,013.55 | +1.688579pp | +0.845299pp | +2.488321pp | negative full-period neighbour |
| `F3 D1 down OR D3 MFE4` | +NT$192,299.96 | +2.724805pp | +0.175932pp | +3.892539pp | best point result |

F3's positive result is not a single 2025 contribution: excluding each
non-zero contribution year in turn leaves a positive YEARLY_RESET delta.
The smallest retained delta is +NT$124,940.07 when 2021 is excluded; the
2019- and 2025-excluded values remain +NT$165,051.91 and +NT$153,374.57.
This passes focal-year dependence screening, but it does **not** pass a
conservative immediate-neighbour rule: F2 is -NT$48,013.55, with -7.273789pp
in 2018 and -9.992525pp in 2020.  The union rule F3 is consequently a
point-result, not a stable tuning neighbourhood.

| diagnostic | frozen control | F1 | F2 | F3 |
| --- | ---: | ---: | ---: | ---: |
| minimum daily drawdown | -26.384381% | -26.226225% | -30.186496% | -27.892912% |
| execution lots (entry + exit) | 544,108 | 687,224 | 707,004 | 769,786 |
| mean invested gross NAV | 60.411130% | 60.381386% | 60.318463% | 60.319646% |
| mean idle cash | 39.588870% | 39.618614% | 39.681537% | 39.680354% |

The stronger return does not arise from relaxing G, leverage, or additional
capital utilization; it comes with 41.5% more execution lots than the
control and a worse aggregate daily MDD.  The F1/F2/F3 set is therefore
durable causal evidence that current weak/unconfirmed failure exits have
material potential, but no specific R6 parameter is promoted.

### R6 — mandatory recovered-state integration matrix

The R6 matrix uses F3 only as the best R3 point-result input, then applies
the recovered R4/R5 mechanisms without changing Select, G/Crash, liquidity,
allocation, sizing, execution, or frozen YEARLY_RESET eligibility.  An R5
exit can replace an R3 exit only when its next-observable release is earlier;
this prevents a later proof event from undoing an already-effective R3 exit.
All four stateful replays pass opening-cap invariants, have no leverage, and
retain the same forced-exit / locked-exposure accounting convention.

| R6 cell | recovered change over R3 F3 | full-period delta vs frozen control | marginal delta vs R3 F3 | 2019 delta vs frozen control | 2024 | 2025 | result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `R3_ONLY` | F3 exit overlay | +NT$192,299.96 | -- | +2.724805pp | +0.175932pp | +3.892539pp | point-result only |
| `R3_PLUS_R4` | remove 109 exact D69 weak-repeat entries | +NT$192,879.94 | +NT$579.98 | +2.684686pp | +0.164820pp | +3.894074pp | immaterial; worsens 2019/2024 vs R3 |
| `R3_PLUS_R5` | earliest of R3/R5 exits | +NT$192,299.96 | NT$0.00 | +2.724805pp | +0.175932pp | +3.892539pp | R5 never precedes R3 |
| `R3_PLUS_R4_PLUS_R5` | both recovered overlays | +NT$192,879.94 | +NT$579.98 | +2.684686pp | +0.164820pp | +3.894074pp | same as R3+R4 |

R5 had two qualifying 2025 D3 releases, but neither was earlier than F3's
already-observable exit; its zero effect is a semantic result of the
conservative earliest-exit composition, not a missing-column or OBS10
shortcut.  R4's small full-period interaction is not sufficient to reverse
its standalone negative problem-year result, and it has no recovered
`BALANCED_ADDON` component.  The matrix completes the required current-model
analogue; it does not claim that the historical D73/D74 accepted path is a
deployable truth.

**R6 disposition:**
`REJECTED_FOR_PROMOTION__IMMEDIATE_NEIGHBOUR_UNSTABLE__RETAIN_CAUSAL_EVIDENCE_ONLY`.
R4 remains `REJECTED__NEGATIVE_OR_IMMATERIAL_EFFECT`; R5 remains
`REJECTED__NO_MARGINAL_EFFECT`.  Together these complete the Run One R4--R6
transfer-validation requirements without claiming a D69/D72 historical
package reconstruction or a live/PIT-certified performance result.

Primary evidence:

- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_f1_year_agnostic.csv.manifest.json`
- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_f2_year_agnostic.csv.manifest.json`
- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_f3_year_agnostic_nav/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_r4_nav/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_r5_nav/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/r6_r3_r4_r5_nav/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/run1_full_recovery_20260923/current_engine_frozen_obs10_control/yearly_reset_portfolio_profit_sum.csv`
