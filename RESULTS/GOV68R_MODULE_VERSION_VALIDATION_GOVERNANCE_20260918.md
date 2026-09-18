# GOV68R Module Version Validation Governance

Status: `IMPLEMENTED__EXACT_REMOTE_CI_PENDING`

## Recovered architecture and drift

The intended architecture is Module → complete Module Version snapshot → `LATEST_MODEL` composition. Candidate formation may create a Version before it wins; a freeze transition creates another complete Version. The previous representation made a Job1/package freeze and several current-definition files act as version truth, while `LATEST_MODEL` was narrative and `model_reference_audit.py` discovered four owners from code. That let a research alternative be retained as evidence without an explicit user formation decision or a complete module snapshot.

GOV68R does not rewrite model semantics. It makes the legacy condition explicit as `MIGRATION_GATE_ACTIVE`: current paths remain compatibility pins/history, not target-architecture compliance. The gate blocks ordinary model research, Candidate promotion, and Freeze promotion until a later authorized one-module pilot completes the Validation transaction.

## Changes and guards

- `MODEL/MODULE_CONTRACTS.md`: semantic architecture, user-facing candidate reminder, complete-snapshot requirements, and dependency-identity boundary.
- `MODEL/LATEST_MODEL.md`: future composition contract plus explicit legacy migration gate; job/phase state is no longer its composition role.
- `SKILLS/validation/SKILL.md`: candidate/freeze end-to-end promotion transaction, declared-versus-effective dependency check, and no-direct-write rule.
- `CENTRAL/WORKSPACE_POLICY.md`: workflow guard that promotion cannot bypass Validation.
- `tools/model_version_audit.py`: derives cutover modules from LATEST, catches absent/dangling/incomplete snapshots and absent validation transaction; governance mode verifies the explicit legacy gate.
- `tools/model_reference_audit.py`: no longer hard-codes active owners; during migration it reads the temporary legacy-audit owner list from LATEST, and after cutover consumes LATEST composition paths.
- `.github/workflows/governance.yml`: exercises the new audit and focused tests.

Reference responsibility is deliberately split: MODEL declares semantic complete dependency identities, Validation checks declared versus effective dependencies, and DATA dependency/source/catalog/trust files own mutable facts. No Candidate, Version, or Data registry was introduced.

## Verification

- New model-version audit tests: migration gate accepted for governance, rejected for cutover, missing composition rejected, dangling pointer rejected.
- Existing reference audit regression tests: passed.
- `model_version_audit --mode governance`: `MIGRATION_GATE_ACTIVE` (expected pass).
- `model_version_audit --mode cutover`: fail-closed `MIGRATION_GATE_ACTIVE:MODULE_VERSION_CUTOVER_REQUIRED` (expected).
- `model_reference_audit --profile candidate`: passed.

## Rule Audit

| Category | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 1 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |
| Status | PASS |

`GOV67R-DATA-PROMOTION-AND-CANDIDATE-LIFECYCLE-GOVERNANCE-20260917` was superseded before execution. GOV68R performed no bulk model migration.

Terminal condition: push the final evidence/status and wait for exact-SHA successful `governance.yml`; do not ACK before that verification.
