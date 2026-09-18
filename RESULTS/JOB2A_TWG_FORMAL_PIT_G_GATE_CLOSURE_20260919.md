# JOB2A TW-G Formal PIT G-Gate Closure

Status: `JOB2_G_GATE_BLOCKED`
Base: `c7d12f2fc47f53396049568e2026b7ae974058a6`

## Decision

The formal Job2 TW-G gate is blocked before source acquisition or replay. The
canonical project trust policy defines when an individual historical input is
admissible, but existing authority does not define the formal row/pool/global
release predicate that would decide whether the frozen engine may support Job2.
This task did not invent a minimum count, coverage threshold, P5/P7 waiver, or
2017 exception.

## Phase 1 gate derivation

`DATA/JOB2A_TWG_FORMAL_G_GATE_CRITERIA_20260919.md` maps every required
acceptance question to its exact canonical owner. The explicit individual-input
rule is: only `HISTORICAL_VERIFIED` or
`HISTORICAL_VERIFIED_RECONSTRUCTION` can support a formal historical input;
`HISTORICAL_FAIL` is `FORWARD_ONLY_SHADOW` and is NA for 2017-2025. Missing is
never zero or a favourable fill.

Absent from authority are: a formal date-level readiness predicate, a per-pool
and global release predicate, the required sensor set, 2017 full-year release
condition, and formal P5/P7 conditions. Research engine CoverageFactor and
confidence semantics are not silently repurposed as release criteria.

## 69-sensor formal-state matrix

The full immutable snapshot is
`DATA/derived/job2_g_gate/job2a_formal_twg_20260919/sensor_formal_status.csv`.

| Metric | Before JOB2A | After JOB2A |
| --- | ---: | ---: |
| Conceptual sensor count | 69 | 69 |
| `HISTORICAL_VERIFIED` / reconstruction | 0 | 0 |
| `HISTORICAL_FAIL` | 69 | 69 |
| `FORWARD_PIT_CERTIFIABLE` | 0 | 0 |
| forward-capable pending evidence | 69 | 69 |
| formal contributing sensors | 0 | 0 |
| research integrity COMPLETE / PARTIAL / PENDING | 34 / 1 / 34 | 34 / 1 / 34 |

Pool counts are P1 16, P2 7, P3 10, P4 9, P5 9, P6 8, and P7 10. Every
matrix row is excluded from formal contribution by its existing
`HISTORICAL_FAIL` state; no state was promoted.

## Coverage, 2017, and P5/P7

No formal coverage-by-pool/year panel or formal daily ledger was built: doing
so would require the absent release predicate. Existing reconciliation remains
the relevant negative evidence: 2017 has no usable G state and P5/P7 each have
zero operational historical coverage. The prior research coverage table is not
a formal substitute.

## Source families and replay

No source family was reacquired, repaired, or certified. The dispatch requires
Phase 2 only after a complete deterministic formal gate; that precondition was
not met. Accordingly there is no formal replay, replay hash, or derived formal
ledger. `gate_evaluation.json` records the evidence identity, zero permitted
contributors, no source acquisition, no alpha/future fields, and no 2026
strategy outcomes.

## Verification

- The 69-row matrix exactly reconciles with G/V1 reference dependencies,
  `PROJECT_DATA_DEPENDENCY_MANIFEST`, and the TW-G integrity manifest.
- Current G/V1 module dependency audit, model-version governance/CUTOVER audit,
  candidate reference audit, and repository ownership audit pass.
- The compatible TW-G engine, JOB2A formal-gate, dispatch, governance, model,
  reference, dependency, and post-CUTOVER navigation tests pass. Four existing
  data-materialization modules (`test_tw_g_sources`, `test_tw_g_pit`,
  `test_tw_g_materialize`, and `test_tw_g_integrity`) cannot load in this
  environment because `pandas` is unavailable; no environment dependency or
  test was changed to mask that pre-existing limitation.

## Exact remaining blocker and next gate

User approval is required for one canonical formal Job2 G-release gate that
states: allowed historical trust for contributing inputs; permitted NA and
required sensor/pool set; date/pool/global readiness predicates; full-2017
requirement; and P5/P7 conditions. This decision must preserve the frozen
engine. Until then downstream Job2 Blocks B-G, allocation, sizing,
portfolio/NAV, compounding, and G-conditioned alpha remain unauthorized.

## Boundary confirmation

No G formula, parameter, threshold, state cap, sensor semantic, weight, Job1
freeze, Module Version, `LATEST_MODEL` composition, downstream Job2 block, or
2026 outcome changed. A navigation-only correction makes the frozen TW-G
detail contract point to `LATEST_MODEL` for current Version ownership; its
engine/source detail remains unchanged. Its scoped rollback backup is
`HISTORY/backup/2026-09-19T03-11-00+0800-job2a-twg-contract-navigation/`.

## Scoped rule audit counts

Semantic Conflicts: 0; Logic Conflicts: 0; AGENTS Conflicts: 0;
WORKSPACE_POLICY Conflicts: 0; README Responsibility Violations: 0;
Rule/Authority Duplications: 0; Responsibility Overlaps: 0; Legacy Residues: 0;
Wrong-location Artifacts: 0; Version/Generation Conflicts: 0; Dead/Stale
References: 0; Missing Registrations/Documentation: 0; Orphan/Redundant
Artifacts: 0; Unexpected Conflicts: 0; Repairs Applied: 1; User Decisions
Required: 1; Navigation/Signpost Violations: 0 unresolved (1 repaired);
Total Unresolved: 0; Status: `PASS`.
