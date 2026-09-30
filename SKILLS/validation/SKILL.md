---
name: validation
description: Validate Candidate and Freeze integrity through their existing model-local Version owners and canonical DATA/SOURCE/TRUST authority.
---

# Validation Skill

This skill owns procedure only. A module-local Version snapshot owns candidate/freeze truth; `MODEL/LATEST_MODEL.md` composes exact latest snapshots. `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` owns canonical dependency identities, while catalog, source manifest, and trust policy own underlying data/provenance/PIT facts.

## Candidate profile

Any Candidate created within an authorized active Job Contract may run this profile; no separate user approval is required. Capture its identity, purpose/benefit, exact reproducible definition/parameters, evidence, blockers, and complete effective dependency identities. Validate structure, reproducibility, exact definition, Module Version transaction where applicable, dependency equality, PIT/trust/reference integrity, audits, and CI. Where a snapshot is required, create the next complete Module Version with unchanged lanes, the prior Freeze, and still-valid Candidates; add the Candidate, validate the completed snapshot, update `LATEST_MODEL`, and reverse-check the intended delta.

Candidate validation never implies Freeze, Release, or current adoption. `LATEST_MODEL` may point to a latest snapshot containing Candidates, but the snapshot must preserve an unambiguous current/frozen definition and Candidate disposition. Research-only or non-PIT inputs are allowed only when explicit.

### Terminal reverse completeness

Under the `MODEL_LIFECYCLE_COMPLETENESS: V1` policy, every new terminal package
(`COMPLETE`, `BLOCKED`, or `FAILED`, including governance work) declares
`model_lifecycle` in its existing terminal manifest. The exact active task scope
in `ACTIVE_JOB_CONTRACT` (including `governance_reopen`) anchors the complete
structured output source set in `model_lifecycle_evidence`. The manifest binds
that exact set with explicit `RAW_BYTES` or `UTF8_LF` hashes, enumerates every
source identity, and assigns each an evidenced material or nonmaterial disposition.
At least one typed formation-evidence inventory entry names a `materiality_key`
whose source-record value is a JSON boolean (CSV literal `true`/`false`), for
example `requires_model_version`. Every event must be covered by typed formation
evidence, and dispositions must agree with its checked source facts. Original
historical catalogs may omit this key and retain their exact bytes; they still
require exhaustive classification alongside the typed derived formation evidence.
A false diagnostic or no-Candidate assertion cannot hide a typed material event.
Include a separately hash-bound inventory with `role: FORMATION_COVERAGE`.
Its records bind each original untyped `(source_path, source_identity)` to exact
`expected_classification`, `expected_event_id`, and `expected_event_type` (the
last two are null for nonmaterial records), plus the typed materiality boolean.
Coverage records themselves receive matching terminal dispositions. Every event
must have a consistent expected type from this evidence; retaining a synthetic
event cannot excuse downgrading an original catalog row. `BASELINE_CHANGE` maps
only to `BASELINE_CHANGED`. Other historical research-baseline roles do not by
themselves constitute a new adoption.

A `BASELINE_CHANGED` event binds `baseline_authorization_evidence` with exact
path/hash/hash mode. Historical reconciliation requires matching owner Candidate
`historical_provenance` and snapshot `validation.historical_event`, plus that
decision path in the owner's definition source evidence. A new baseline change
requires the exact task scope's separate `research_baseline_authorizations`
entry (event ID, Candidate ID, `approved: true`, matching `decision_evidence`).
This does not authorize Freeze. Git-base comparison covers tracked changes and
untracked snapshots: new snapshots must belong to the current task and declare
events; pre-existing immutable snapshot bytes cannot be rewritten or deleted.
Candidate formation, baseline changes, and material definition/disposition changes
bind event IDs, Candidate IDs, shared transaction IDs and module snapshot hashes.
New snapshots declare `previous_version`, `validation.task_id`, and
`validation.event_ids`; historical event snapshots must remain reachable through
the sequential predecessor chain from LATEST. One primary owner holds the exact
Candidate definition; affected downstream modules reference it using
`canonical_candidate_snapshot`, never a duplicate independent definition.

A no-event package uses `NO_MODEL_EVENT`, an empty event list, an explicit
`no_candidate_assertion` with zero formation/baseline/definition-change counts,
and complete checked source dispositions. An unsupported empty assertion, omitted
source identity, missing transaction/snapshot, stale LATEST or false no-event claim
fails closed. Preserve prior Freeze and complete lanes; Candidate registration is
not Freeze approval. Preserve the exact terminal scope in
`model_lifecycle_terminal_scope` when a package will outlive its active contract.
CI also checks changed post-activation terminal packages and policy removal.
Deterministic coverage cannot infer arbitrary prose: terminal semantic review
must check that diagnostic/nonmaterial classifications agree with the report and
source definitions. Do not create another Candidate or transaction registry.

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
