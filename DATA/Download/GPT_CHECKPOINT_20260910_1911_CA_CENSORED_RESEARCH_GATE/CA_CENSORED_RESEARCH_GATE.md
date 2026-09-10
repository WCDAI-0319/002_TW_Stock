# Monster50 CA-Censored Research Gate

Status: `USER_APPROVED_RESEARCH_GATE`
Date: 2026-09-10

## Decision

Monster50 research may continue under a censored-data convention while formal full-sample freeze remains blocked by unresolved corporate-action entitlement terms.

State label:

`CA_CENSORED_RESEARCH_ALLOWED__FORMAL_FREEZE_BLOCKED`

## Evidence Basis

Current corrected FEATURE_CA_SAFE population:
- 3,098 executable trades;
- 3,028 `CA_NO_EVENT_PATH` trades are economic-eligible;
- 70 strict entitlement-crossing trades are `CA_SOURCE_MISSING_FAIL_CLOSED`;
- 9,047 `CA_NO_EVENT_PATH` labels are eligible;
- 250 strict entitlement-crossing labels are `CA_SOURCE_MISSING_FAIL_CLOSED`;
- 111 affected historical events lack the official entitlement terms needed for unique shares-plus-cash reconstruction.

Trade censor rate = 70 / 3,098 = 2.2595%.
Label censor rate = 250 / 9,297 = 2.6890%.

Strict trade censoring is not concentrated in one year:

| Year | FEATURE_CA_SAFE trades | Economic-eligible trades | Censored | Censor rate |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 305 | 297 | 8 | 2.62% |
| 2019 | 390 | 380 | 10 | 2.56% |
| 2020 | 432 | 425 | 7 | 1.62% |
| 2021 | 397 | 389 | 8 | 2.02% |
| 2022 | 413 | 405 | 8 | 1.94% |
| 2023 | 386 | 378 | 8 | 2.07% |
| 2024 | 409 | 397 | 12 | 2.93% |
| 2025 | 366 | 357 | 9 | 2.46% |

This supports continuing research without waiting for complete entitlement reconstruction, but censoring remains a measurable source limitation rather than being treated as harmless.

## Research Rules

For all Monster50 research until the CA source blocker is closed:

1. `CA_SOURCE_MISSING_FAIL_CLOSED`, `CA_SOURCE_CONFLICT_FAIL_CLOSED`, and `CA_COMPLEX_EVENT_FAIL_CLOSED` rows may not contribute outcome labels, tuning objectives, candidate-quality metrics, or formal performance summaries.
2. Eligible supervised labels are limited to CA-clean/economic-valid paths whose declared future horizon is complete under the normal maturity rules.
3. CA status/censor status may not become a live Select/Entry feature or ranking input.
4. Every serious research comparison must report total population, eligible population, censor count/rate, and raw-vs-censored sensitivity where meaningful.
5. Before promoting a serious D23/Select candidate, audit censor concentration at minimum by year, industry, candidate tier/score region, and outcome class where observable without using censored outcome values.
6. If a candidate materially changes which rows are censored or becomes unusually concentrated in CA-affected securities/periods, treat that as a robustness warning and require GPT review.
7. Do not interpret improved metrics caused only by excluding fail-closed paths as alpha improvement.
8. Existing 111-event entitlement-source gap remains a required closure before formal full-sample PnL/final Job 1 freeze unless a later explicit user decision adopts a permanent censored formal convention.

## Scope Implication

This gate removes the CA source gap as a blocker to research-development work only. It does not certify full-sample PnL, close formal market/0050 source gates, authorize 2026 use, or authorize Job 2.

TW-G historical authority/source work is independent of these censored Monster50 outcomes and may proceed. Monster50 D23-replacement research may proceed only with eligible CA-clean labels and the rules above.

## Persistence / Canonicalization

This file is GPT-generated `NON_CANONICAL_INGRESS` placed in `DATA/Download` so the decision is not lost between conversations. On the next Codex `do job`, Phase 0 must validate and canonicalize this decision into the appropriate durable model/current-state authority, then remove the Download copy before substantive execution.
