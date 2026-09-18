# Rapid20 Current Definition

Status: `CURRENT_DEFINITION_RECOVERED__RESEARCH_PROXY_CANDIDATE_ONLY`

The formal current Job1 research freeze is `MODEL/JOB1_RESEARCH_FREEZE.yaml`. This recovered definition remains explanatory/source-contract detail and may not reopen frozen Job1 selectors, tiers, exits, labels, or accounting semantics.

## Core Objective

Generate short-horizon, raw-OHLCV based momentum events and manage them with a rapid profit/failure policy. The historical 30% within 10-trading-session outcome is evaluation-only; it is not a live signal or forced exit.

## Current Definition and Implementation

The current module is layered: D93-8 generated scanner from raw OHLCV plus prior-year thresholds; D32/D36 Strong/Weak Select/Entry; D46 Fast, Max, and Balanced downstream Profit/Exit candidates. D93-8 requires `ret60`, `ret10`, `vol20`, `vol5_20`, and `rs20`, verifies prior threshold training end precedes each signal, excludes recovered event tables, and quarantines corporate-action-affected inputs.

## Diagnostic-Only Boundary

D32 computes future 10-day labels, searches technical clauses, and chooses Strong/Weak criteria using hit rates and future returns. Its archived clauses (`ret60 >= 0.542767555 AND vol5_20 >= 3.03436986`; `vol5_20 <= 2.42846134 AND rs20 >= 0.59395282`) are diagnostic only. D36 exclusions are likewise outcome-derived. `CODE/rapid20/outcome_safe_entry.py` now provides the unvalidated `R20-R2-D32STYLE-V1` prior-only reconstruction.

## Exit Ownership

The provisional research Profit/Exit candidate is D46 Max `D46-MAX-T40-20BD`: it is strongest in the 2018-2025 quarantined proxy but has deeper loss tails. D62 was rebuilt with next-open execution and failed its incremental test. D56 exclusions and D58/D63/Filler20 paths remain historical-only because they are outcome-selected or result-derived composites.

## Source/PIT State

Run One demonstrates a D93-8 reconstruction from legacy raw OHLCV packs and prior-year thresholds. Run Two has a read-only OHLCV research proxy plus 2017-2025 official TWSE corporate-action events, quarantined for 60 trading sessions. The capacity-constrained prior-year proxy materially favors D46 Max over Fast and Balanced, but remains `PIT_PROXY_RESEARCH_ONLY`; formal PIT certification remains unavailable.

`JOB1-RAPID20-PIT-SOURCE-CERTIFICATION-20260911-25` added tested fail-closed official-source primitives, but ended `RAPID20_PIT_SOURCE_CERTIFICATION_BLOCKED`: complete 2017-2025 official TWSE/TPEx raw caches, independent lifecycle/transfer evidence, full discontinuity-event ledgers, and a materialized official 0050 continuity history were not present. The source status must not be promoted until the blocker package is closed.

`DATA/PROJECT_DATA_TRUST_POLICY.md` supplies the shared forward-PIT classification; it does not relax Rapid20's separately blocked formal source certification.

## Lifecycle Record

Canonical functional Version ownership is the `MODEL/LATEST_MODEL.md` composition; `MODEL/JOB1_RESEARCH_FREEZE.yaml` pins the frozen Job1 identities. This document owns only recovered detail and disposition.

- `D46-MAX-T40-20BD` is `SUPERSEDED_BY_THIS_FREEZE_AS_A_CANDIDATE` and `FROZEN_JOB1_RESEARCH_COMPONENT`; it is not an active challenger.
- `R20-R2-D32STYLE-V1` is `RETAINED_RESEARCH_ARTIFACT__NOT_MANAGED_CANDIDATE` because its formal source/PIT certification remains blocked.
- D62 is `REJECTED_INCREMENTAL_TEST`; D56, D58, D63, and Filler20 are `HISTORICAL_ONLY` or diagnostic. None is an active managed candidate.

Accordingly, Rapid20 has no active managed candidate. A later authorized candidate must be recorded here exactly once with its contract/parameters, evidence, indexed data references, source/PIT state, blockers, and disposition before it can be validated as a candidate.

## Reference Data Index

- id: `JOB80-RESEARCH-CONTRACT` path: `DATA/derived/job1_final/job80r_final_research_contract_20260915/job1_research_contract.csv` role: frozen research comparison contract minimum_trust: `PIT_PROXY_RESEARCH_ONLY` catalog_source: `DATA/DATA_CATALOG.md` / `DATA/SOURCE_MANIFEST.md`.
- id: `M50-CA-ACCOUNTING-CLOSURE-20260910` path: `DATA/derived/monster50_job1/ca_accounting_closure_20260910/` role: shared event-quarantine constraint minimum_trust: `PIT_PROXY_RESEARCH_ONLY` catalog_source: `DATA/DATA_CATALOG.md` / `DATA/SOURCE_MANIFEST.md`.

This is a research-only current-definition index, not a formal-freeze declaration.
