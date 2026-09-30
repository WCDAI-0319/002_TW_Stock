status: USER_AUTHORIZED_REOPEN
task_id: GOV-MODEL-REFERENCE-OWNERSHIP-SLIM-20260930
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
dispatch_base_commit: f7735895759a1b23a17da52ed07650a6acb29b70

# Authorized objective

Repair MODEL reference ownership after the historical lifecycle reconciliation. Current Candidate/Version identities and dependency declarations are largely correct, but current latest snapshots duplicate hashes, provenance, replay fingerprints and historical/local source-path details that belong to DATA/evidence authority rather than MODEL.

This task is a representation/authority-ownership repair only. Do not change strategy semantics, Candidate status, V4 research baseline, performance conclusions, Job2 Freeze, I/M semantics, or any research decision.

## W0 — precheck and exact inventory

Starting from current MODEL/LATEST_MODEL.md, inspect all ten latest Module snapshots and their Candidate definitions.

Inventory and classify every embedded reference/detail into:
1. MODEL_OWNED — candidate identity, exact model parameters/rules, lifecycle/disposition, blocker/maturity/source-PIT state labels, canonical dependency IDs, stable evidence pointer(s).
2. DATA_OWNED — SHA256/hash sets, raw/source fingerprints, provider/source provenance, replay fingerprints, byte mappings, retrieval/source details, trust/provenance facts.
3. CODE_POINTER — implementation path/name needed for reproducibility; detailed commit/blob/hash provenance remains DATA-owned.
4. RESULT_POINTER — report/evaluation pointer only.
5. HISTORICAL_POINTER — historical-only path used to explain exact prior byte identity; preserve via DATA provenance manifest, not as current canonical MODEL authority.
6. INVALID_TRANSIENT — DATA/Download, TEMPORARY, unmanaged machine-local absolute paths, or dangling refs.

Before mutation prove whether any reference/provenance fact exists only in MODEL. Unique evidence must be extracted losslessly to DATA before MODEL slimming.

## W1 — canonical reference provenance manifest

Create one DATA-owned machine-readable manifest under:
DATA/derived/gov_model_reference_ownership_slim_20260930/

It must preserve, for every affected candidate/version:
- candidate_id / module / source event id,
- source catalog/evidence pointer,
- historical task/commit/timestamp/ancestry provenance when needed,
- source implementation commit/blob/hash metadata,
- replay/input fingerprints and source hashes,
- historical backup/raw-byte match details,
- any inherited raw-source/local-path keys exactly as historical evidence,
- source/PIT/trust facts by pointer/identity,
- before-snapshot path and hashes needed for rollback/audit.

Do not duplicate mutable provider/source truth that is already canonically owned by DATA_CATALOG, SOURCE_MANIFEST, PROJECT_DATA_DEPENDENCY_MANIFEST or PROJECT_DATA_TRUST_POLICY; in that case record only canonical identity/pointer.

The manifest is evidence/provenance authority for the slim migration, not a parallel Candidate registry.

## W2 — successor snapshot slim migration

Do NOT rewrite any existing historical Module Version snapshot created by the prior reconciliation.

For every latest Module whose current snapshot contains non-MODEL-owned reference/provenance detail, create exactly one next complete successor snapshot as a representation-only migration.

Each slim successor must:
- preserve exact current/frozen lane semantics and Freeze identity,
- preserve the exact Candidate set and each Candidate's lifecycle/disposition/research role,
- preserve exact model parameters/rules sufficient to define the Candidate,
- preserve complete effective reference dependency IDs,
- preserve concise source/PIT maturity and blockers,
- preserve stable evidence pointer(s),
- replace duplicated provenance/hash/fingerprint/source-detail structures with a pointer to the DATA-owned provenance manifest entry,
- replace machine-local/history-byte paths in current MODEL truth with DATA manifest pointers,
- retain no provider URLs, raw source hashes, git blob hashes, replay fingerprint payloads, machine-local absolute paths, DATA/Download or TEMPORARY paths,
- record that this is REPRESENTATION_SLIM_ONLY with no research replay and no semantic/candidate/adoption change.

Modules with no current ownership violation need no successor snapshot.

## W3 — LATEST_MODEL synchronization

Update MODEL/LATEST_MODEL.md only to the new slim successor snapshots that were created.

Preserve:
- Job2 Freeze unchanged,
- JOB4_RESEARCH_BASELINE_V4 as the canonical PIT-proxy research baseline,
- later K1/K3/Soft-K/repeat/A10/DSM/W2 alternatives as research Candidates/disposition history only,
- Profit/Crash/Recovery or other unchanged modules at their prior latest version unless a slim successor is genuinely required.

Do not use this task to perform the separately pending I/M semantic restore. The current mathematical/research semantics remain exactly as before this task.

## W4 — authority ownership guard

Add deterministic regression enforcement for current/latest Module snapshots:

Fail closed if a latest Candidate/Version embeds DATA-owned material such as:
- raw/source/provider hashes or fingerprint payloads,
- git_blob/source_hashes/replay source-hash maps,
- provider/retrieval provenance,
- unmanaged local absolute paths,
- DATA/Download or TEMPORARY refs,
- mutable trust/provenance facts duplicated from DATA authority.

Allow:
- exact model parameters and rules,
- candidate/event identity,
- lifecycle/disposition,
- canonical dependency IDs,
- concise PIT/maturity/blocker labels,
- stable MODEL/CODE/DATA/RESULTS evidence pointers,
- DATA provenance-manifest pointer / event key.

The checker must not falsely reject legacy/historical snapshots that are no longer LATEST; immutable historical bytes remain preserved. It must validate current composition and new successor snapshots.

Add negative tests for forbidden hash/provenance/local-path duplication and positive tests for allowed slim pointers.

## W5 — reference compliance audit

For every latest Module after repair:
- exact declared/effective dependency set equals DATA/PROJECT_DATA_DEPENDENCY_MANIFEST consumer scope, including REFERENCE_DEPENDENCY_CORRECTIONS where applicable;
- every Candidate dependency ID resolves;
- no current MODEL pointer targets DATA/Download or TEMPORARY;
- stable evidence/code/result pointers resolve or are explicitly historical-at-commit via DATA manifest;
- MODEL contains no duplicated provider URL/hash/provenance authority;
- DATA remains sole provenance/trust/source authority;
- no Candidate/Version from Job3/Job4/Job4.5 disappears.

Explicitly verify important identities remain represented:
FRONT_MIDDLE_BACK,
JOB4_RESEARCH_BASELINE_V4 / TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT,
V3_SELECT075_REPLACEMENT,
A10_Q90_D10_ADV25,
DSM_K1,
W2_K_RECENTDOWN5_WEAK2_CONTRACT,
BRIDGE_K1_MAIN,
BRIDGE_K1_V3_MAIN,
BRIDGE_K3_MAIN,
BRIDGE_SOFT_SAFE_MAIN,
BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY,
NO_REPEAT_K1_MAIN.

## W6 — validation and terminal evidence

Run:
- model version audit,
- module dependency audit,
- model reference audit candidate profile,
- new reference-ownership guard/tests,
- rule_audit,
- workspace-hygiene,
- repository ownership checks,
- reverse Candidate completeness checks from the prior lifecycle repair.

No strategy replay.

Produce:
- one human report,
- one machine manifest including before/after latest composition, extracted provenance coverage, zero-loss proof, exact Candidate-count/identity parity, dependency parity, and forbidden-field counts before/after.

Require exact pushed-SHA governance CI and matching COMPLETE ACK.

## Scenario inventory

1. Reference/provenance classification — PREAUTHORIZED_WITH_GUARDS.
   Actor: Codex.
   Scope: classify current MODEL latest snapshot fields by canonical owner.
   Guard: no strategy semantic changes.
2. Unique reference extraction to DATA — PREAUTHORIZED_WITH_GUARDS.
   Scope: preserve any unique provenance/hash/fingerprint detail before slimming.
   Guard: byte/hash inventory and rollback evidence.
3. Successor Module Version representation migration — PREAUTHORIZED_WITH_GUARDS.
   Scope: new complete slim snapshots only; never rewrite historical snapshots.
   Guard: exact candidate/freeze/parameter/dependency parity.
4. LATEST_MODEL pointer update — PREAUTHORIZED_WITH_GUARDS.
   Scope: point only to validated slim successor snapshots.
5. Deterministic authority-ownership guard — PREAUTHORIZED_WITH_GUARDS.
   Scope: prevent current MODEL snapshots from duplicating DATA-owned provenance.
6. I/M semantic restore — OUT_OF_SCOPE. Do not perform in this task.
7. New research-baseline adoption, Freeze/production, Job5/6, 2026 outcomes, hard-guard relaxation, unique evidence deletion, new paid source/credential — RESERVED_USER_DECISION.

## Boundaries

- No strategy research, replay, optimization or parameter change.
- No Candidate addition/removal/reclassification.
- No V4 adoption change.
- No I/M semantic change in this task.
- No deletion of unique evidence.
- No historical snapshot rewrite.
- No Job5/6 or 2026 outcomes.
- No Freeze/production promotion.
- Do not create a parallel Candidate registry.

## Completion

The task is complete only when current LATEST_MODEL snapshots are authority-clean, Candidate identity/count and model-parameter parity are exact, every provenance/hash detail removed from current MODEL is durably recoverable through DATA authority, all reference dependency checks pass, regression tests reject future ownership drift, exact-SHA CI passes, and the dispatch ACK is COMPLETE.
