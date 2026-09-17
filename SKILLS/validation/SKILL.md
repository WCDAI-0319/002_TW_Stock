---
name: validation
description: Validate managed model candidates and freezes using their existing model-local version owners and canonical DATA/SOURCE/TRUST authority.
---

# Validation Skill

This skill owns procedure only. `MODEL/` files own candidate, incumbent, current, and frozen truth; `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, and `DATA/PROJECT_DATA_TRUST_POLICY.md` remain the data, provenance, and trust authorities.

## Candidate profile

For a managed research candidate in its existing model-version owner, require exactly one owner record containing its identity, reproducible exact contract/parameters, evidence identity, a model-local Reference Data Index, explicit source/PIT status, known blockers, and one disposition (`RETAINED`, `REJECTED`, or `SUPERSEDED`). Research-only or non-PIT inputs are permitted only when explicit; candidate status is never a freeze or release. A diagnostic, legacy clause, source proposal, bounded protocol, or evidence family missing any required record is not an implicit managed candidate and must be labelled as history/diagnostic instead.

Run `tools/model_reference_audit.py --profile candidate` to fail closed on a missing/malformed index, noncanonical path, unresolved catalog/source relation, or unavailable project trust authority. The audit validates references; it does not create candidate truth or decide a disposition.

## Freeze profile

Before a candidate or incumbent becomes frozen/formal, run `tools/model_reference_audit.py --profile freeze`: every indexed reference must be under canonical `DATA/`, exist, resolve in catalog and source authority, meet its declared existing minimum trust/PIT class, and retain an immutable identity where the owner requires reproduction. Research-only, proxy, amber, blocked, temporary, or non-PIT references fail this profile. Require final contract, validation/reconciliation, explicit canonical-owner freeze record, current-pointer synchronization, and reverse checks. `DATA/Download`, `TEMPORARY`, local paths, conversation-only references, and external-only identities fail closed.

Do not create a parallel candidate registry. Add the Reference Data Index to the established model owner that already holds each version's semantics.
