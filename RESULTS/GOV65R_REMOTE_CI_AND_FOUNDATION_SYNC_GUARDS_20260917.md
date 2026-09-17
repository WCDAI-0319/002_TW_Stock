# GOV65R — Remote CI and Model Reference Validation Guards

Task: `GOV65R-REMOTE-CI-AND-FOUNDATION-SYNC-GUARDS-20260917`
Status: `IMPLEMENTED__TERMINAL_EVIDENCE_SYNC_PENDING_REMOTE_CI`

## Final implementation truth

GOV65R preserves the existing model-version representation: `MODEL/JOB1_RESEARCH_FREEZE.yaml` remains the frozen Job1 research owner, while the module current-definition files and TW-G historical contract retain their own incumbent/candidate/current semantics. There was no canonical candidate registry, so none was introduced.

The missing guard was model-local Reference Data Index coverage and lifecycle procedure. `SKILLS/validation/SKILL.md` supplies exactly two profiles, `candidate` and `freeze`. Each existing managed model owner now contains its own Reference Data Index; `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, and `DATA/PROJECT_DATA_TRUST_POLICY.md` remain the sole owners of data semantics, provenance, and trust/PIT taxonomy.

The superseded Foundation reference and compatibility manifests, their validator, their tests, and their active policy/CI/pointer dependencies were retired after their facts were absorbed by these canonical owners. No replacement registry or parallel model authority was created.

## Windows managed TEMPORARY root cause and repair

The hosted Windows failure was not the slash form emitted by `git status`. Instrumentation showed `Test-ManagedTemporaryRoot` had the expected manifest set but produced an empty filesystem actual set, so both flat and nested listed artifacts were falsely reported missing. The predicate now compares each slash-normalized dirty `TEMPORARY/` path directly to the fully mapped terminal manifest membership, permitting only `TEMPORARY/MANIFEST.csv` and listed `PROMOTED`, `SUPERSEDED`, or `DISCARDABLE` artifacts. Flat and nested managed fixtures pass; unmanaged dirty input remains fail-closed.

## Verification and boundaries

- Local managed flat/nested and unmanaged-dirty preflight tests passed.
- Candidate-profile model reference audit and repository ownership audit passed; `git diff --check` passed before the implementation checkpoint.
- Job1 selectors, thresholds, and exits were not reopened. No Job2 Block A acquisition, allocation, sizing, portfolio/NAV, release, or 2026 outcome work occurred.
- Control plane independently verified that implementation SHA `5ac823ffc6475674d9d3d3617861169442529461` has governance run `35183178703` = `SUCCESS`.

This record and `CENTRAL/CURRENT_STATUS.md` are the required terminal-evidence synchronization after that verified implementation SHA. Their resulting new main SHA must itself receive an exact successful `governance.yml` run before any later COMPLETE ACK. No ACK is performed by this synchronization step.
