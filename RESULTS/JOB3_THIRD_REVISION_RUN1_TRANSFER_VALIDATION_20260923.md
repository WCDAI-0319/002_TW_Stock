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
| R1 D56 targeted coverage | Current adjacent Rapid frontier, targeted restoration only | Pending | Pending | `PENDING` |
| R2 D58 wide + conditional quick failure | Frozen/relaxed discovery x frozen/conditional exit 2x2 | Pending | Pending | `PENDING` |
| R3 D62/D63 no follow-through | `D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN`, only weak or I-unconfirmed non-HP frozen identities | 2025: **+3.892539pp** (6.019344% to 9.911882%); 27,567 next-open failure exits | Candidate changes only target-year 2025; 2017--2024 returns unchanged; YEARLY_RESET profit-sum +NT$38,925.39; all open-cap invariants pass | `ADVANCE_TO_NEIGHBOUR_AND_ADVERSARIAL_VALIDATION` |
| R4 D69 repeated weak/add-on pressure | Bounded current repeated-weak negative permission | Pending | Pending | `PENDING` |
| R5 D72 weak-repeat proof tightening | D3-style next-open proof only after repeated weak pressure | Pending | Pending | `PENDING` |
| R6 D73/D74 integrated lifecycle | Combine only validated R1--R5 mechanisms | Pending | Pending | `BLOCKED_ON_R1_R5_VALIDATION` |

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

Durable result manifests and yearly NAV are:

- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f3_2025_pre_liquidity.csv.manifest.json`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f3_2025_nav_20260923/yearly_reset_portfolio_profit_sum.csv`
- `DATA/derived/job3_third_revision/r3_weak_unconfirmed_d62f3_2025_nav_20260923/portfolio_nav_result.json`

Next work is mandatory R3 F1/F2 neighbour validation, then R1/R2/R4/R5; R6
may only combine survivors.  Nothing here authorizes a model promotion or a
Job4 transition.
