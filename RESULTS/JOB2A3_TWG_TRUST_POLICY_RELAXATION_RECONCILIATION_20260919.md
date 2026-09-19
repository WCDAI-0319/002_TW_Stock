# JOB2A3 TW-G Trust Policy Relaxation Reconciliation

Task ID: `JOB2A3-TWG-TRUST-POLICY-RELAXATION-RECONCILIATION-20260919`

Status: `COMPLETE`

Completion: `JOB2A3_TRUST_POLICY_RECONCILED_AWAITING_USER_G_GATE_DECISION`

## Decision

**Governance drift confirmed and narrowly repaired.** JOB68R--72R changed a
source-specific prospective evidence discipline into a blanket requirement for
repeated multi-cycle immutable captures. That later requirement was stronger
than the approved intent: a source chain that already demonstrates exact
semantics, decision-time handling, immutable/provenanced input, deterministic
prospective reconstruction capability, and deterministic historical replay
does not need repeated captures merely to become forward-certifiable or to
support historical reconstruction.

The repair is deliberately limited. Repeated captures remain useful
strengthening evidence and are still required when a particular source cannot
otherwise establish effective availability, version/revision behavior, or
mutable-feed semantics. They are not inferred from cadence alone.

## Incremental provenance trace

| Evidence point | What it establishes |
| --- | --- |
| Pre-JOB68 baseline `977a19827d9be90757063f0c6eb6869c90da7986` | The frozen TW-G integrity/acceptance contracts already distinguished 34 `COMPLETE`, 1 `PARTIAL`, and 34 `PENDING` sensors, with valid intervals, source semantics, decision-time rules, provenance, and deterministic replay. |
| `ad7eb6d` (JOB68R) | Introduced the project-wide policy and the statement that repeated capture was required before any historical relaxation. |
| `9e4d261`, `a066a1f`, `1127796`, `16e203f` (JOB69R--72R) | Retained useful first captures and exact-route work, but their generic repeated-capture gate left every source pending even where pre-existing deterministic TW-G evidence was complete. |
| `4853944` (JOB83R) | Propagated the new blanket policy to `0/69` formal historical verification while preserving the 34/1/34 integrity fact and deterministic 2,194-row ledger. |
| JOB2A / JOB2A2 | Correctly refused to invent a G release predicate, but their zero-contributor conclusion inherited the blanket-policy result. Their dated evidence remains provenance; this task does not rewrite it. |

## Canonical policy repair

`DATA/PROJECT_DATA_TRUST_POLICY.md` now separates:

1. deterministic prospective reconstruction capability, which may establish
   `FORWARD_PIT_CERTIFIABLE` when all required provenance, semantic,
   decision-time, replay, revision, and missing-data controls are evidenced;
2. repeated multi-cycle captures, which strengthen confidence; and
3. a documented source-specific requirement for repetition when it is
   technically necessary to establish availability or revision behavior.

No data-state vocabulary, G formula, weight, threshold, cap, state taxonomy,
source semantics, source acquisition, or 2026 outcome was changed.

## Deterministic 69-sensor reconciliation

The machine-readable result is
`DATA/derived/job2_g_gate/job2a3_trust_reconciliation_20260919/sensor_reconciled_status.csv`.
It joins the integrity manifest, dependency manifest, source registry, valid
intervals, and existing deterministic coverage evidence exactly once per
sensor.

| Metric | Reconciled count |
| --- | ---: |
| Conceptual sensors | 69 |
| `FORWARD_PIT_CERTIFIABLE` | 34 |
| `HISTORICAL_VERIFIED_RECONSTRUCTION` | 34 |
| Formal-contributing eligible individual inputs | 34 |
| Research `PARTIAL`, still fail-closed | 1 |
| Research `PENDING`, still fail-closed | 34 |
| Remaining `HISTORICAL_FAIL` | 35 |
| Reconciled source records | 28 |

Eligible reconstructed inputs by pool are P1 `7/16`, P2 `7/7`, P3 `8/10`,
P4 `8/9`, P5 `0/9`, P6 `4/8`, and P7 `0/10`. P1.6 remains a certified
semantic-equivalent input; P2.3 and P6.7 remain certified proxy-allowed
inputs. The other 31 eligible inputs retain exact continuity. No sidecar,
partial, or pending sensor was promoted.

## 2017--2025 coverage recomputation

`DATA/derived/job2_g_gate/job2a3_trust_reconciliation_20260919/pool_year_formal_coverage.csv`
recomputes pool/year coverage from the existing daily research ledger and
integrity valid intervals. It is **coverage evidence only**: it is not a G
state ledger, row-release rule, interval release, or global release predicate.

The recovered truth preserves the material gaps: every pool is below 40% in
2017; P5 and P7 are zero in every year; and 2017 still has no usable G state.
By 2025, valid reconstructed coverage is P1 56%, P2 100%, P3 80%, P4 92.5%,
P5 0%, P6 50%, and P7 0%. The table records both 40% and 60% row counts so a
later user-selected gate can evaluate them without treating either threshold
as already canonical.

## JOB2A2 candidate implications (not a gate selection)

The A/B/C definitions remain unselected. The prior coverage arithmetic is now
backed by 34 admissible reconstructed contributors, rather than by the former
all-zero trust premise, but no candidate becomes released because its own
predicate has not been selected.

| Candidate | Corrected implication |
| --- | --- |
| A — strict broad pool | Still has zero structurally ready rows: P1 never reaches 60%, while P5/P7 remain zero. |
| B — balanced engine-aligned | Its 781 post-2022 row-shape observations are now individually trust-admissible where the 34 contributors cover them, but P5/P7 annual conditions still prevent a complete released year. |
| C — core-first degraded information | Its 1,700 post-2019 row-shape observations are now individually trust-admissible where covered; an initial 252-row shape exists, but every extension beyond two years still fails without P5/P7. |

These observations do not convert CoverageFactor, 40%, 60%, a research MVP,
or the candidate text into the missing formal release predicate.

## Boundaries and next gate

- `JOB2_G_GATE_BLOCKED` remains in force.
- Downstream stacking, Crash, Recovery, Allocation, Sizing, Portfolio/NAV,
  compounding, and G-conditioned alpha remain unauthorized.
- No alpha, PnL, return, future label, trade/NAV, or 2026 strategy outcome was
  read or used.
- The next action is a user selection or precise revision of a canonical formal
  G release gate covering admissible NA, required sensors/pools, row/pool/
  global readiness, 2017, P5/P7, and interval release.

## Verification

- Deterministic 69-sensor reconciliation and pool/year coverage render: PASS.
- Project data manifest/source-registry validator: PASS.
- Focused PIT/reconciliation/data-policy tests: PASS.
- Model-version governance/cutover audit: `CUTOVER`; candidate reference audit:
  `PASS`; repository ownership audit: `PASS`; `git diff --check`: `PASS`.
- Workspace hygiene: `OK` (tracked changes are this task's scoped authority,
  evidence, backup, and tests; retained raw forward snapshots are ignored).
- Rule audit: Semantic Conflicts 0; Logic Conflicts 0; AGENTS Conflicts 0;
  WORKSPACE_POLICY Conflicts 0; README Responsibility Violations 0;
  Rule/Authority Duplications 0; Responsibility Overlaps 0; Legacy Residues 0;
  Wrong-location Artifacts 0; Version/Generation Conflicts 0; Dead/Stale
  References 0; Missing Registrations/Documentation 0; Orphan/Redundant
  Artifacts 0; Unexpected Conflicts 0; Repairs Applied 1; User Decisions
  Required 1; Navigation/Signpost Violations 0; Total Unresolved 0;
  Status `PASS`.
- Exact-main-SHA governance CI: recorded at terminal finalization.
