# GOV71R Exit V1 Migration Pilot

Status: `PASS`

Exit V1 is the first complete functional Module Version snapshot. Architecture
Version remains `ARCH-V1-RECOVERED-20260918`; global
`MIGRATION_GATE_ACTIVE` remains unchanged.

| Old frozen truth | Exit V1 representation | Equivalence |
| --- | --- | --- |
| Monster50 `M50_TERMINAL_40BD` | `lanes.Monster50.frozen_exit_identity` | Exact identity; no clause/parameter change. |
| Rapid20 `D46-MAX-T40-20BD` | `lanes.Rapid20.frozen_exit_identity` | Exact 40% threshold / 20-business-day cap identity. |
| No managed Candidates | `candidates: []` | Exact. |
| Research-only, non-PIT-certified, 2026 sealed | `freeze.status` | Exact; no promotion. |
| Exit dependencies | M50 hold state / R20 D46 exit | Exact manifest-derived lane sets. |

`MODEL/LATEST_MODEL.md` now contains only one staged row, `Exit -> V1`.
It is authoritative only for Exit; Select, Entry, Profit, G / Market Safety,
Crash, Recovery, Allocation / M, Sizing, and Portfolio / Execution remain
pending legacy/migration-gate owners. No second registry was created.

Validator changes make governance mode validate any staged row under the
migration gate while preserving zero-row validity and cutover rejection.
Reference audit now reads staged JSON `reference_dependencies` directly while
continuing legacy-owner coverage for unmigrated modules. Validation skill
records migration reconciliation separately from Candidate/Freeze promotion.

Verification: model-version/reference/dependency focused tests (14) PASS;
governance audit accepts staged Exit; cutover mode returns the required
`MIGRATION_GATE_ACTIVE` block; exact Exit dependency audit PASS; `git diff
--check` PASS. No model/research/trust/PIT/2026 outcome or Job2 gate changed.

Rule Audit: Semantic 0; Logic 0; AGENTS 0; WORKSPACE_POLICY 0; README 0;
duplications 0; overlaps 0; legacy residues 0; wrong location 0; version
conflicts 0; dead references 0; missing registration 0; orphan artifacts 0;
unexpected 0; repairs 6; user decisions 0; total unresolved 0; Status PASS.
