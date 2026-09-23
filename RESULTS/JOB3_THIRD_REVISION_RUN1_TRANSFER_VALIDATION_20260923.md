# Job3 Third Revision — Run One Transfer Validation

Status: `IN_PROGRESS__R3_INITIAL_PROBLEM_YEAR_SURVIVOR__NOT_MODEL_PROMOTION`.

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
| R3 D62/D63 no follow-through | D1/D3 next-open failure overlay only on weak or I-unconfirmed non-HP frozen identities | 2025 neighbours F1 **+2.525744pp**, F2 **+2.488321pp**, F3 **+3.892539pp** | Each candidate changes only target-year 2025; 2017--2024 returns unchanged; all open-cap invariants pass | `SURVIVES_LOCAL_NEIGHBOUR_SCREEN__REQUIRES_R1_R5_AND_INTEGRATED_REVIEW` |
| R4 D69 repeated weak/add-on pressure | Exact 10-session prior same-code/lane count, Monster50 RADAR only, I-confirmed excluded | 159,885 would be blocked (2019 27,609; 2025 19,193), not a bounded analogue | No NAV: current carrier lacks discrete weak/addon state and would silently turn D69 into mass entry suppression | `FAIL_CLOSED__NO_FAITHFUL_CURRENT_STATE_MAPPING` |
| R5 D72 weak-repeat proof tightening | Requires the same D69 weak/addon repeat state before D3 proof can be applied | No faithful bounded trigger exists in current carrier | Applying it to RADAR rows would inherit the R4 mass-state error; applying it by realized outcomes is forbidden | `FAIL_CLOSED__DEPENDS_ON_UNAVAILABLE_R4_STATE` |
| R6 integrated strength-aware lifecycle | Combine only surviving current mechanisms | R3 next-open weak/unconfirmed failure exit survives; R1 and relaxed discovery rejected; R4/R5 fail closed | Integrated candidate is intentionally limited to R3 pending final robustness, without historical D69/D72 reconstruction claims | `R3_ONLY_INTEGRATION_CANDIDATE__NOT_D73_D74_RECONSTRUCTION` |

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

## R4--R6 state-mapping closure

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

R6 is completed as the only defensible current integration: frozen Select,
frozen G/Crash outer controls, and the R3 weak-or-I-unconfirmed non-HP
next-open failure exit.  It is explicitly **not** a reconstruction or claim
of the historical D73/D74 package, because R4/R5 have no faithful current
state mapping.  Its final robustness/adversarial comparison remains the
authorized next Job3 validation unit.
