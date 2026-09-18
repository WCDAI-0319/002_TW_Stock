---
name: validation
description: Validate managed model candidates and freezes using their existing model-local version owners and canonical DATA/SOURCE/TRUST authority.
---

# Validation Skill

This skill owns procedure only. A module-local Version snapshot owns candidate/freeze truth; `MODEL/LATEST_MODEL.md` composes exact latest snapshots. `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` owns canonical dependency identities, while catalog, source manifest, and trust policy own underlying data/provenance/PIT facts.

## Candidate profile

For a user-approved Candidate, run one transaction: identify target Module/current latest Version; capture identity, purpose/benefit, exact reproducible definition/parameters, evidence, blockers, and complete effective dependency identities; validate structure/reproducibility/reference completeness; create the next complete Module Version snapshot with unchanged lanes, prior Freeze, and still-valid Candidates; add the Candidate; validate the completed snapshot; update `LATEST_MODEL`; reverse-check the intended delta; then run required audit/CI. Research-only or non-PIT inputs are allowed only when explicit; candidate status is never freeze/release. A non-approved alternative remains job/result evidence.

Run `tools/model_version_audit.py --mode cutover`, `tools/module_dependency_audit.py`, and `tools/model_reference_audit.py --profile candidate` to fail closed on missing Version structure, dangling LATEST, incomplete transaction, missing/malformed declared dependency, noncanonical path, unresolved catalog/source relation, or unavailable trust authority. `module_dependency_audit` derives expected dependencies from `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` consumer scopes and requires exact declared-set equality; either omission or extra/unknown declaration fails. The audit validates references; it does not create candidate truth or decide a disposition.

## Freeze profile

For a user-approved Freeze, run freeze validation; create the next complete Module Version; promote the selected Candidate/definition into Freeze while retaining lineage/disposition and unchanged lanes; validate declared/effective dependencies and freeze trust; update LATEST; then reverse-check and run audit/CI. Research-only, proxy, amber, blocked, temporary, or non-PIT references fail this profile. `DATA/Download`, `TEMPORARY`, local paths, conversation-only references, and external-only identities fail closed.

Do not create a parallel Candidate/Data/Version registry. A migration gate is fail-closed until the first authorized module snapshot; it is not permission to write Candidates or Freezes directly into legacy MODEL/LATEST files.

## Migration reconciliation

An explicitly authorized representation migration of an already-approved state
is neither a Candidate nor a Freeze promotion. Preserve the two profiles above;
record migration reconciliation separately with exact architecture/lanes,
dependency-set equality, semantic reverse-equivalence, no-Candidate creation,
and no trust/release/parameter delta.

For a full functional representation migration, use the durable order
PRE-CHECK -> rollback BACKUP checkpoint -> MIGRATE -> POST-CHECK -> ACCEPT or
ROLLBACK. A failed post-check may not leave partial migration truth current.
