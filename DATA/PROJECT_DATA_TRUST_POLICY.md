# Project Data Trust Policy

Status: `ACTIVE`

## Purpose

This is the sole project-wide source-tier authority for every current/frozen data dependency. Model-specific contracts may impose stricter requirements but may not relax this policy. The governing principle is: establish deterministic prospective reconstruction capability under the same semantics first, then assess historical reconstruction.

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

Forward certification requires a free route with exact source identity; deterministic capture, normalization, and replay; an immutable retained raw artifact and hash; retrieval timestamp; publication/available-at semantics; schema/version evidence; and a fail-closed revision/overwrite and missing/outage rule. The evidence must show that the same chain can reconstruct prospective daily decisions from 2026 onward without changing semantics or using future information. A reachable URL alone is insufficient.

Repeated multi-cycle immutable captures are strengthening evidence, **not a blanket prerequisite** for `FORWARD_PIT_CERTIFIABLE`. One complete deterministic reconstruction chain may establish forward certification when its source identity, semantics, decision-time rule, immutable artifact/provenance, deterministic replay, and fail-closed revision/missing treatment are already evidenced. Repeated capture remains required only where a source-specific contract cannot otherwise establish effective availability, version/revision behavior, or mutable-feed semantics; that stricter requirement must be recorded against that source rather than inferred from cadence alone.

`FORWARD_PIT_CAPABLE_PENDING_EVIDENCE` means the deterministic prospective chain itself is still incomplete or a documented source-specific stricter requirement is unmet. It cannot support current formal use or historical relaxation. `PAID_ONLY_OR_EXTERNAL_DEPENDENCY` is blocked under free-only policy.

## Historical States And Operational Consequence

- `HISTORICAL_VERIFIED`
- `HISTORICAL_VERIFIED_RECONSTRUCTION`
- `HISTORICAL_FAIL`
- `NOT_APPLICABLE`

Only FORWARD_PIT_CERTIFIABLE may unlock historical relaxation.

Historical reconstruction is never retroactive `PIT_CERTIFIED`. It needs independently verifiable coverage, schema/units, deterministic replay, retained hash/provenance, future-field isolation, semantic continuity, conservative timing, revision treatment, and explicit gaps/censoring. Once a source has a verified continuously reproducible forward chain, same-source historical bulk may support reconstruction without historical live-capture or repeated-capture formality; absence of those historical captures alone is not a blocker. This does not relax provenance, available-at treatment, semantic continuity, revision handling, or explicit `NA`/gap rules. A forward-certified dependency with `HISTORICAL_FAIL` is `FORWARD_ONLY_SHADOW`: collect prospectively for a future version only, never use it for 2017-2025 selection, tuning, or current-model claims.

For low-revision-risk daily close-derived data, exact old publication timestamps may be unavailable when the conservative rule `t close -> earliest use at t+1` removes lookahead and historical/forward semantics remain aligned. Corporate-action entitlement terms, dated universe/industry state, and other high-semantic-risk inputs remain strict and fail closed when missing.

## Free-Only, Anti-Leakage, And 2026 Seal

Free-only is binding: the project must not purchase, subscribe, seek a paid quote, create a paid account, accept paid terms, or use paid-only data as a formal route.

Decision-time construction must not use future labels/outcomes, future returns, MFE/MAE, realized PnL/NAV, accepted trades, censor flags, or calendar-year identity. Missing corporate-action terms, historical universe/industry state, and source truth must not be inferred from outcomes.

2026 strategy outcomes remain sealed. This audit may inspect source availability, schema, raw snapshots, retrieval/publication timestamps, and provenance only; it must not inspect or use 2026 strategy outcomes, trades, hit labels, MFE/MAE, PnL/NAV, or performance. `LIVE_FORWARD_CAPABILITY` is distinct from `2026_HOLDOUT_PIT_COVERAGE`; a source captured today cannot certify an earlier 2026 interval.

## Evidence Lanes And Scope-Limited Blocking

This section defines **evidence strength**, not another Source/PIT status, performance target, runtime or approval mechanism. Existing `FORWARD_PIT_*` and `HISTORICAL_*` dispositions above remain the sole formal source decisions. The SPEC Stage A/B/C validation funnel is separate from the three evidence-use lanes below.

| Evidence-use lane | What can proceed | What must stop |
| --- | --- | --- |
| **Exploratory / Candidate** | Lawful free, identified sources, incomplete historical universes, documented OHLC/execution proxies, synthetic corporate actions and bounded sensitivity scenarios may be used to screen hypotheses. Record `PIT_PROXY_RESEARCH_ONLY`, proxy assumptions, known gaps, applicable dates and actual affected candidate/Module. This is **not** a formal 2017–2025 PIT reconstruction, validated market-safety score, accepted model, or return claim. | Block the **affected experiment** on illegal/unlicensed access, definite look-ahead, nonreconstructible inputs, or errors that make its stated comparison meaningless. Other independent, authorized experiments continue. |
| **Formal adoption / Freeze** | Require the existing full forward-PIT → historical reconstruction chain for consumed decision-time inputs, matched ledger/cost/benchmark, source identity, material corporate actions, selected Skill validation, robustness and user-owned Freeze decisions. | A source classified only as proxy, unresolved **material** corporate action, unverified market-safety input or materially uncertain NAV/selection blocks the **dependent formal comparison/adoption**, not unrelated research. Existing stronger Module gates still control. |
| **Paper execution / LIVE** | Paper results must show the defined model fill/cash assumptions and uncertainty. LIVE additionally requires actual permissions, broker execution feasibility, settlement/buying-power and trade-specific safety checks. | A simulated touch/open price never proves queue priority or a brokerage fill; no actual trade without separate authority. |

### Materiality-First Source Work And Research Continuation

1. Before repairing or backfilling every historical source, identify the exact consumer (sensor, Module, Candidate, action, accounting line), dates, eligible universe and affected path. Prioritize by actual holdings/exposure or possible selection effects and by NAV, benchmark-rank, drawdown and G/crash-defense sensitivity. A missing **non-held** stock may still affect candidate selection or historical universe; do not label it immaterial without that assessment.
2. When supported, use transparent bounding/sensitivity cases and mark the affected metric `UNVERIFIED`. Do not invent missing values as zero, silently drop a security/sensor, infer entitlement terms from returns, or certify a source via an available URL alone. An unresolved high-impact source remains a blocker of its dependent formal claim.
3. Do not require all historical corporate-action originals, all 69 G sensor histories, an order book, or a completed unrelated CI run as a **global prerequisite for exploratory experiments that do not consume them**. For a Candidate that consumes one of these inputs, the respective PIT, causal, source and Module constraints still apply; incomplete full-G observations can be compared only as clearly named diagnostics, not the formal G.
4. Reuse exact negative findings, source slices and already-passing evidence; diagnose cash drag jointly with attempted fills, tradable buying power, settlement and turnover rather than attributing all idle cash to a single cause. Start with one supported mechanism, then test meaningful interactions and robustness, preserving original failed hypotheses and identities.
5. For an exploratory unit, run affected local checks. A pending/absent CI is reported as `NOT_RUN` and must not be represented as PASS; **terminal main publication still requires exact-main successful CI and ACK** under WORKSPACE_POLICY. Unrelated research may continue under the existing valid RUNNING task while a separate check awaits evidence, subject to the actual executor lifecycle.
6. Neither 003 nor 004 data, cost assumptions, holdings, source manifests, scientific results or Agent receipts transfer into 002. Reuse their documented **governance lessons only**. The G/I/M and functional Module architecture belong to 002 and are not imported from or forced onto another repo.

### Compatibility And Historical Identity

These rules apply to future experimental evidence and source triage, not retroactive relabeling: current `PIT_PROXY_RESEARCH_ONLY`, Job2 Freeze, research baselines, 2026 seal, Model/Module Version composition, SPEC targets, canonical source verdicts, existing task receipts and current Job authority remain unchanged. Any formal relaxation still requires the original prospective-certification and historical-reconstruction evidence above. Do not open a new governance workflow merely to restate a nonmaterial finding.

## Required Records

`DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` owns dependency role/lineage/verdict records. `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv` owns source evidence and exact blockers. Derived audit matrices are evidence, not parallel policy. Every G69 sensor is explicit even when it is not a direct current F1 input.
