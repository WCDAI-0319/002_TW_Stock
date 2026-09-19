# JOB2 autonomous continuation — A5 through G

Task ID: `JOB2-AUTONOMOUS-CONTINUATION-A5-THROUGH-G-20260919`

Status: `BLOCKED`

Completion: `JOB2_AUTONOMOUS_CONTINUATION_BLOCKED`

## Decision

Block A remains unreleased under the user-selected Balanced Engine-Aligned
Candidate B predicate.  Therefore Blocks B--G did not start.  This is not a
new user gate: the residual evidence requirements below are source/PIT
dependencies, and neither an availability simulation nor a current-source URL
was promoted into formal coverage.

The approved unified Candidate, recursive B--G, and execution/capital
autonomy decisions were synchronized to the active Job2 Contract.  `Freeze`,
an irreducible material trade-off, and a cross-Job/frozen-boundary change
remain reserved.

## A5 P5.1 exact-source recovery

`CODE/research/materialize_job2a5_monthly_revenue.py` deterministically
replays the official MOPS archived monthly-revenue response set.  It requires
all four source lanes (SII/OTC × reporting class 0/1) for every month and
fails closed on a missing lane or month.  The 2017 directory's legacy name is
handled explicitly, rather than silently dropping that year.  Issuer identity
is `(market, company_class, company_code)`; same numeric codes cannot collide
across the source lanes.

The resulting availability-only evidence is in
`DATA/derived/job2_g_gate/job2a5_p5_p7_source_closure_20260919/`:

| Item | Result |
| --- | ---: |
| Historical calendar interval | 2017-01 through 2025-12 |
| Official raw responses | 432 |
| Reporting months | 108 |
| Parsed issuer rows | 196,231 |
| P5.1 weight / P5 budget | 2.5 / 12.0 = 20.83% |
| Availability rule | `M+1/10_AFTER_CLOSE_THEN_NEXT_TW_OPEN` |

The output is explicitly labelled
`AVAILABILITY_ONLY_NON_FORMAL_NOT_PIT_CERTIFICATION_NOT_PERFORMANCE`.  It
does not alter a G formula, threshold, cap, sensor weight, source trust state,
or 2026 strategy result.

An append-only first forward capture of the exact four-lane MOPS source set
was retained at
`DATA/raw/forward_pit/SRC_TWG_P5_1_MOPS_CROSS_MARKET/20260919T070747_0000/`.
It covers the 2026-08 reporting month, records four HTTP-200 response hashes
and `Last-Modified` headers, and is marked
`NOT_PERMITTED_PENDING_FORWARD_CHAIN_CERTIFICATION`.  It is source
availability/provenance evidence only; no 2026 values or strategy outcomes
were read into any decision or evaluation.

P5.1 is not promoted: the current first capture does not yet prove the
continuous forward-chain revision/availability behaviour required by
`DATA/PROJECT_DATA_TRUST_POLICY.md` and the stricter TW-G source-acceptance
policy.  Historical MOPS files also need that forward-certified chain before
the continuous-forward-chain doctrine can relax historical live-capture
formality.

## Exact P5/P7 closure matrix

All rows below retain their canonical `PENDING` / `HISTORICAL_FAIL` state.
`N/A` means a frozen semantic break, not a favourable replacement.  The
formula and timing columns are the existing original contracts; this task did
not revise them.

| Sensor | Weight | Original semantic / formula | Required timing | A5 result |
| --- | ---: | --- | --- | --- |
| P5.1 | 2.5 | revenue breadth | M+1/10 then next TW open | 2017--2025 replay + first forward capture; pending forward certification |
| P5.2 | 2.0 | earnings momentum | filing release | N/A: sidecar semantic break |
| P5.3 | 1.5 | `NEG_SHARE_OPERATING_MARGIN_Q_OVER_Q_MINUS_1` | actual filing/publication | missing PIT filing timestamp, universe, taxonomy and forward chain |
| P5.4 | 1.5 | investment-breadth original slot | filing release | N/A: sidecar semantic break |
| P5.5 | 1.5 | `NEG_0.60_EXPORT_ORDERS_YOY_0.40_DELTA1M_YOY` | official release then next session | official dated attachment/revision chain remains unavailable; retained MOEA route was WAF-blocked |
| P5.6 | 1.0 | semiconductor demand/utilization | source release | N/A: sidecar semantic break |
| P5.7 | 1.0 | capex growth | actual filing/publication | N/A: sidecar semantic break |
| P5.8 | 1.0 | FCF/capex ROI mismatch | actual filing/publication | missing exact PIT filing values, universe, revision and forward chain |
| P5.9 | 0.5 | credit/receivables original slot | filing release | N/A: sidecar semantic break |
| P7.1 | 1.5 | `0.60_PCT_MARKET_PE_0.40_PCT_MARKET_PB` | exchange EOD then next TW open | sampled official historical export lacks complete cross-market, market-cap weighted, PIT universe/revision chain |
| P7.2 | 1.0 | equity-risk premium | aligned exchange/CBC availability | exact Taiwan 10Y series/frequency and timing alignment unresolved |
| P7.3 | 1.0 | TSMC/top-10 concentration | exchange EOD then next TW open | dated issued-share/lifecycle/universe chain unresolved |
| P7.4 | 0.5 | sector concentration | dated industry state | dated industry intervals and lifecycle join unresolved |
| P7.5 | 1.0 | margin balance / same-convention market cap | exchange EOD then next TW open | matched denominator, cross-market scope and PIT chain unresolved |
| P7.6 | 1.0 | options/warrant activity | source release | retained limitation/hedge contamination; frozen NA |
| P7.7 | 0.5 | listing + first-20D turnover | exchange EOD then next TW open | listing/delisting and first-20D chain unresolved |
| P7.8 | 0.5 | PIT profitability filings | actual filing/publication | filing timestamp, universe and taxonomy chain unresolved |
| P7.9 | 0.5 | foreign shareholding | exchange publication then next TW open | historical shareholding publication/vintage chain unresolved |
| P7.10 | 0.5 | funding mismatch original slot | filing release | N/A: sidecar semantic break |

P5 needs at least 4.8 valid weight (40% of 12) on the required share of each
complete year.  P5.1 alone could supply only 2.5.  Even P5.1 plus P5.5 would
supply 4.0 (33.33%), so an additional original P5.3 (1.5) or P5.8 (1.0) chain
would still be required.  P7 needs at least 3.2 valid weight (40% of 8); no
P7 original chain is currently admissible.  These are gate arithmetic facts,
not research-MVP thresholds or a proposed weakening of Candidate B.

## Candidate-B re-evaluation

The deterministic reconciliation was regenerated from the unchanged integrity
manifest, dependency manifest, and existing daily coverage ledger.  It still
has 34 eligible reconstructed sensors and 35 non-eligible sensors.  P5 and P7
have zero formal valid weight on all 2,194 decision dates.

| Check | Result |
| --- | ---: |
| Decision dates | 2,194 |
| Candidate-B row-ready dates | 781 |
| Longest row-ready run | 781 |
| 252-row interval exists | yes |
| P5 40%-coverage dates in every 2017--2025 year | 0 |
| P7 40%-coverage dates in every 2017--2025 year | 0 |
| Complete years released | 0 |
| Formal G release | no |

The machine outputs are `sensor_reconciled_status.csv`,
`pool_year_formal_coverage.csv`, `candidate_b_row_readiness.csv`,
`candidate_b_year_readiness.csv`, and `candidate_b_readiness.json` in the A5
derived folder.  No formal G ledger was created and no downstream stacking,
Crash, Recovery, Allocation, Sizing, Portfolio, NAV, alpha, PnL, future label,
or 2026 outcome was used.

## Smallest external evidence action

The first exact action is to retain and validate a distinct later MOPS monthly
publication for P5.1, including schema and revision comparison against the
2026-08 capture.  That alone cannot release Candidate B: a complete original
P5.3/P5.5/P5.8 chain and original P7 chains totaling at least 3.2 valid P7
weight, each with the required timing, revision, universe and deterministic
replay evidence, remain necessary.  Until those external source facts exist,
the correct state is `JOB2_G_GATE_BLOCKED`; B--G remain unauthorized.

## Verification

- P5.1 parser/materializer unit tests: PASS.
- Exact P5.1 four-lane forward-source URL test: PASS.
- Deterministic 69-sensor reconciliation: 34 eligible / 35 not eligible.
- Candidate-B readiness recomputation: blocked only by P5/P7 complete-year breadth.
- No DATA trust-state promotion was made.

## Incremental rule and workspace audit

The audit was limited to the changed governance, A5 evidence, active status,
top-level responsibility map, and referenced current authorities; it did not
re-scan historical artifacts as current authority.  The scoped pre-change
backup hashes all matched their manifest and `DATA/Download/` was empty.

| Audit item | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues presented as current | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 1 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |

Status: `PASS`.

`tools/model_version_audit.py --mode cutover`, the G / Market Safety exact
dependency audit, `tools/model_reference_audit.py --profile candidate`, and
`tools/repository_ownership_audit.py` all passed.  `git diff --check` passed.
