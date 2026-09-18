# Monster50 Current Definition

Status: `CURRENT_DEFINITION_RECOVERED__FINAL_SOURCE_TRADEOFF`

The formal current Job1 research freeze is `MODEL/JOB1_RESEARCH_FREEZE.yaml`. This recovered definition remains explanatory/source-contract detail and may not reopen frozen Job1 selectors, tiers, exits, labels, or accounting semantics.

## Core Objective

Identify decision-time conditions associated with the historical mother population that subsequently achieved more than 50% from next tradable open within 20 trading sessions. The 20-session condition is an ex-post research label only. It is never a live entry signal, rank input, profit target, holding cap, or forced exit.

## Current Definition and Implementation

The latest Run One lineage is D31/D36 Select/Entry, D42/D43 Hold/Profit, D44 Early Failure, D69 repeated-loss permission, and D72 weak-only company memory. D31 has two D23 pools with Strong/Weak technical ignition tiers; D36 applies Strong-first de-duplication followed by three Monster50 exclusions. Exact historical clauses are preserved in `MONSTER50_CURRENT_INCUMBENT_SPEC.md`.

## Diagnostic-Only Boundary

D21b provides next-open future-high research labels. D23 selects pools with future hit-rate and fundamental-front evidence; D30 selects thresholds with future hit/return metrics. Therefore the exact D31/D36 implementation is recovered but non-deployable. D20 Type1/taxonomy/multiplier is `LEGACY_ONLY`.

## Run Two Reconstruction

`CODE/monster50/outcome_safe_incumbent.py` preserves the original Strong/Weak technical shapes while replacing D23/D30 pool and numeric-threshold selection with a declared, strictly-prior decision-time quantile protocol. It is `M50-R2-D31STYLE-V1`, an incumbent-style rebuild, not the archived incumbent and not a promoted model.

## Source/PIT State

Read-only 2017-2025 OHLCV, official corporate-action events, and the user-approved dated-industry reconstruction now support a quarantined research proxy replay. The reconstruction covers the protected ordinary-equity presence universe without static backfill. It remains a versioned reconstruction input rather than `PIT_CERTIFIED`; raw market/0050 provenance and adjusted-price convention are also not certified. `CODE/monster50/run_research_proxy.py` therefore produces research evidence only, never a formal Monster50 validation or freeze.

Project-wide forward-PIT status is governed by `DATA/PROJECT_DATA_TRUST_POLICY.md`; the existing Monster50 `PIT_CERTIFIED` formal-source gate remains controlling where stricter.

## Lifecycle Record

Canonical functional Version ownership is the `MODEL/LATEST_MODEL.md` composition; `MODEL/JOB1_RESEARCH_FREEZE.yaml` pins the frozen Job1 identities. This document owns only recovered detail and the following dispositions.

- `M50-R2-D31STYLE-V1` is `RETAINED_RESEARCH_ARTIFACT__NOT_MANAGED_CANDIDATE`: it is an outcome-safe incumbent-style rebuild, not a complete promoted/frozen version.
- `M50-R2-D31D36-RESEARCH-PROTOCOL-V1` is `RETAINED_RESEARCH_ARTIFACT__NOT_MANAGED_CANDIDATE`: its exact configuration, SHA-256, decision-time inputs, and evidence boundary are in `MONSTER50_D31_D36_RESEARCH_PROTOCOL.md`; it does not change the frozen Job1 selector.
- Recovered D31/D36 D23/D30/D36 clauses are `DIAGNOSTIC_ONLY`; they are not candidates because they are outcome-selected.

Accordingly, Monster50 has no active managed candidate. A later authorized candidate must be recorded here exactly once with its contract/parameters, evidence, indexed data references, source/PIT state, blockers, and disposition before it can be validated as a candidate.

## Reference Data Index

- id: `M50-INDUSTRY-RECONSTRUCTION-20260909` path: `DATA/derived/monster50_job1/industry_reconstruction_20260909/` role: dated-industry research input minimum_trust: `USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT` catalog_source: `DATA/DATA_CATALOG.md` / `DATA/SOURCE_MANIFEST.md`.
- id: `M50-CA-ACCOUNTING-CLOSURE-20260910` path: `DATA/derived/monster50_job1/ca_accounting_closure_20260910/` role: corporate-action quarantine evidence minimum_trust: `PIT_PROXY_RESEARCH_ONLY` catalog_source: `DATA/DATA_CATALOG.md` / `DATA/SOURCE_MANIFEST.md`.

This is a research-only current-definition index, not a formal-freeze declaration.
