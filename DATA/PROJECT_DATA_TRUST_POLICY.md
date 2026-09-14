# Project Data Trust Policy

Status: `ACTIVE`

## Purpose

This is the sole project-wide source-tier authority for every current/frozen data dependency. Model-specific contracts may impose stricter requirements but may not relax this policy. The governing principle is: prove a free prospective source chain first, then assess historical reconstruction under the same semantics.

## Scope And Roles

All current canonical dependencies are inventoried, including current Monster50, Rapid20, all 69 TW-G sensors, frozen Crash/Recovery inputs, execution/accounting, and evaluation/benchmark inputs actually used. Deprecated, legacy-only, archived, and roadmap-only inputs are excluded.

| Role | Timing requirement |
| --- | --- |
| `DECISION_TIME` | Must be available by the declared decision cutoff; it can change a signal, rank, state, entry, exit, or permission. |
| `EXECUTION_ACCOUNTING` | Must be available by the point at which a fill, lifecycle, entitlement, or realized-accounting rule uses it. |
| `EVALUATION_ONLY` | Must be reproducible and isolated from decisions; it cannot feed feature construction, selection, or parameter choice. |

## Forward PIT States

- `FORWARD_PIT_CERTIFIABLE`
- `FORWARD_PIT_CAPABLE_PENDING_EVIDENCE`
- `FORWARD_PIT_NOT_CAPABLE`
- `PAID_ONLY_OR_EXTERNAL_DEPENDENCY`
- `NOT_REQUIRED`

Forward certification requires a free route with exact source identity, immutable retained raw artifact, retrieval timestamp, publication/available-at semantics, schema/version evidence, hash, revision/overwrite behavior, missing/outage rule, and frequency-appropriate evidence that the capture procedure actually works. A reachable URL or one successful fetch is insufficient.

`FORWARD_PIT_CAPABLE_PENDING_EVIDENCE` means a plausible free route lacks sufficient repeated evidence. It cannot support current formal use or historical relaxation. `PAID_ONLY_OR_EXTERNAL_DEPENDENCY` is blocked under free-only policy.

## Historical States And Operational Consequence

- `HISTORICAL_VERIFIED`
- `HISTORICAL_VERIFIED_RECONSTRUCTION`
- `HISTORICAL_FAIL`
- `NOT_APPLICABLE`

Only FORWARD_PIT_CERTIFIABLE may unlock historical relaxation.

Historical reconstruction is never retroactive `PIT_CERTIFIED`. It needs independently verifiable coverage, schema/units, deterministic replay, retained hash/provenance, future-field isolation, semantic continuity, conservative timing, revision treatment, and explicit gaps/censoring. A forward-certified dependency with `HISTORICAL_FAIL` is `FORWARD_ONLY_SHADOW`: collect prospectively for a future version only, never use it for 2017-2025 selection, tuning, or current-model claims.

For low-revision-risk daily close-derived data, exact old publication timestamps may be unavailable when the conservative rule `t close -> earliest use at t+1` removes lookahead and historical/forward semantics remain aligned. Corporate-action entitlement terms, dated universe/industry state, and other high-semantic-risk inputs remain strict and fail closed when missing.

## Free-Only, Anti-Leakage, And 2026 Seal

Free-only is binding: the project must not purchase, subscribe, seek a paid quote, create a paid account, accept paid terms, or use paid-only data as a formal route.

Decision-time construction must not use future labels/outcomes, future returns, MFE/MAE, realized PnL/NAV, accepted trades, censor flags, or calendar-year identity. Missing corporate-action terms, historical universe/industry state, and source truth must not be inferred from outcomes.

2026 strategy outcomes remain sealed. This audit may inspect source availability, schema, raw snapshots, retrieval/publication timestamps, and provenance only; it must not inspect or use 2026 strategy outcomes, trades, hit labels, MFE/MAE, PnL/NAV, or performance. `LIVE_FORWARD_CAPABILITY` is distinct from `2026_HOLDOUT_PIT_COVERAGE`; a source captured today cannot certify an earlier 2026 interval.

## Required Records

`DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` owns dependency role/lineage/verdict records. `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv` owns source evidence and exact blockers. Derived audit matrices are evidence, not parallel policy. Every G69 sensor is explicit even when it is not a direct current F1 input.
