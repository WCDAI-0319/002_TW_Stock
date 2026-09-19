---
name: validation
description: Validate Candidate and Freeze integrity through their existing model-local Version owners and canonical DATA/SOURCE/TRUST authority.
---

# Validation Skill

This skill owns procedure only. A module-local Version snapshot owns candidate/freeze truth; `MODEL/LATEST_MODEL.md` composes exact latest snapshots. `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` owns canonical dependency identities, while catalog, source manifest, and trust policy own underlying data/provenance/PIT facts.

## Candidate profile

Any Candidate created within an authorized active Job Contract may run this profile; no separate user approval is required. Capture its identity, purpose/benefit, exact reproducible definition/parameters, evidence, blockers, and complete effective dependency identities. Validate structure, reproducibility, exact definition, Module Version transaction where applicable, dependency equality, PIT/trust/reference integrity, audits, and CI. Where a snapshot is required, create the next complete Module Version with unchanged lanes, the prior Freeze, and still-valid Candidates; add the Candidate, validate the completed snapshot, update `LATEST_MODEL`, and reverse-check the intended delta.

Candidate validation never implies Freeze, Release, or current adoption. `LATEST_MODEL` may point to a latest snapshot containing Candidates, but the snapshot must preserve an unambiguous current/frozen definition and Candidate disposition. Research-only or non-PIT inputs are allowed only when explicit.

Run `tools/model_version_audit.py --mode cutover`, `tools/module_dependency_audit.py`, and `tools/model_reference_audit.py --profile candidate` to fail closed on missing Version structure, dangling LATEST, incomplete transaction, missing/malformed declared dependency, noncanonical path, unresolved catalog/source relation, or unavailable trust authority. `module_dependency_audit` derives expected dependencies from `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` consumer scopes and requires exact declared-set equality; either omission or extra/unknown declaration fails. The audit validates references; it does not create candidate truth or decide a disposition.

## Freeze profile

Freeze requires explicit user approval. Validate the selected Candidate's strict trust, declared/effective dependencies, source manifests, regression evidence, and lineage; create the next complete Module Version, promote only that definition into Freeze, update LATEST, reverse-check, and run audit/CI. Research-only, proxy, amber, blocked, temporary, non-PIT, local, conversation-only, or external-only references fail closed.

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
