status: READY
task_id: GOV65R-REMOTE-CI-AND-FOUNDATION-SYNC-GUARDS-20260917
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c1adc8ec63479748d8aea1988fb0ea2d4d7b0f3f
dispatch_parent_commit: fe557e7fffd0b716d453e7350d0cd74399a6ac05
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV65R

required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- CENTRAL/WORKSPACE_POLICY.md
- CENTRAL/CURRENT_STATUS.md
- DATA/FOUNDATION_REFERENCE_MANIFEST.csv
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- MODEL/JOB1_RESEARCH_FREEZE.yaml
- MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml
- MODEL/LATEST_MODEL.md
- MODEL/MODULE_CONTRACTS.md
- MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md
- MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md
- MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md
- .github/workflows/governance.yml
- tools/do_job_preflight.ps1
- tools/ack_dispatch.ps1
- tools/foundation_integrity_audit.py
- tests/test_dispatch_payload_limits.py
- tests/test_foundation_integrity.py

fresh_remote_evidence:
- Exact main c1adc8ec63479748d8aea1988fb0ea2d4d7b0f3f GitHub governance run 35176473484 is FAILURE.
- Both tests fail remotely: test_managed_superseded_temporary_artifacts_do_not_block_preflight and test_managed_superseded_nested_temporary_artifacts_do_not_block_preflight_on_windows.
- Remote changed_paths are already normalized as TEMPORARY/replay.csv and TEMPORARY/nested/replay.csv. Therefore the prior single-backslash-normalization hypothesis is incomplete. Re-open root-cause investigation; do not patch by guess.

architecture_correction:
- Do NOT create another governance manifest, compatibility registry, promotion registry, authority document, or parallel truth layer.
- DATA/FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv is a GOV65R over-design. Absorb any necessary information back into existing canonical owners, remove it from active authority/validation/Workspace Policy/foundation registration, and retire/delete the active file if no unique canonical fact remains. Preserve incident/history evidence only through existing result/backup mechanisms; do not create a replacement compatibility file.
- DATA/FOUNDATION_REFERENCE_MANIFEST.csv remains only the machine-readable artifact/reference existence + path/hash/containment index. It is not a second owner of model/data compatibility semantics.
- DATA/DATA_CATALOG.md remains owner of data semantics, location/classification, and PIT/trust state. DATA/SOURCE_MANIFEST.md remains owner of source/provenance/hash facts. DATA/PROJECT_DATA_TRUST_POLICY.md remains owner of the trust/PIT taxonomy and minimum-grade meaning. Do not duplicate observed trust/source facts into model files.

model_reference_index_contract:
- Every authoritative current/frozen model-version contract that directly consumes data must end with a small machine-parseable `Reference Data Index` (native `reference_data_index:` for YAML contracts; a fixed `## Reference Data Index` structured block/table for Markdown contracts is acceptable). Pointer-only files may explicitly inherit from the named authoritative model contract instead of copying rows.
- Each direct reference entry must minimally declare: stable reference id, canonical repository-relative data path, dependency role (use existing project roles such as DECISION_TIME / EXECUTION_ACCOUNTING / EVALUATION_ONLY where applicable), required minimum trust/PIT class, and the canonical source/catalog reference needed to resolve provenance. Include a pinned hash/reference identity when the model contract requires immutable reproduction.
- The model file declares requirements and pointers only. Actual observed trust/PIT classification comes from DATA_CATALOG / project trust policy; actual source/provenance comes from SOURCE_MANIFEST. No duplicated observed-state truth.
- A newer model may intentionally reuse an older data artifact without changing the data generation. That is legal when the model's own Reference Data Index explicitly points to it and the validator proves the path/hash/source/trust requirement remains satisfied. No separate compatibility declaration file is needed.

formal_version_preconditions:
- Before a model/module may be promoted/frozen as a formal downstream-consumable version, every consumed reference must already be materialized at its correct canonical DATA location accepted by DATA_CATALOG/project policy. DATA/Download, TEMPORARY, machine-local absolute paths, conversation-only data, or external-only source identities are not substitutes for a consumed canonical data artifact.
- External source identities may remain provenance in SOURCE_MANIFEST, but any data artifact actually consumed by a formal model version must be materialized/registered in canonical DATA with reproducible provenance/hash as required by existing policy.
- The validator must resolve each model Reference Data Index row against DATA_CATALOG, SOURCE_MANIFEST, FOUNDATION_REFERENCE_MANIFEST where applicable, and PROJECT_DATA_TRUST_POLICY. Missing path, wrong canonical location, unregistered source, hash/provenance mismatch, unknown trust class, or actual trust below the model-declared minimum fails closed.
- Reuse the existing trust/PIT taxonomy and ordering; do not invent another classification system. For formal decision-time use, enforce the formal minimum defined by PROJECT_DATA_TRUST_POLICY (including PIT_CERTIFIED where that policy requires it). Research-only/frozen evidence below that threshold may remain explicitly research-only/blocked but must not be relabeled formal/released/deployable.
- Preserve current truth: Job1 remains RESEARCH_ONLY__NOT_PIT_CERTIFIED; TW-G remains JOB2_G_GATE_BLOCKED until its real source/PIT requirements are met. This task must not fabricate an upgrade.

required_work:
1. Backup before any new main mutation.
2. Instrument/reproduce Test-ManagedTemporaryRoot enough to identify which exact predicate/set comparison returns false on Windows CI. Use the exact remote evidence above; prove RED, implement the smallest root-cause repair, then prove both flat and nested fixtures GREEN without weakening unmanaged-dirty-tree blocking.
3. Remove the unnecessary compatibility-promotion layer and all active references to it. Do not leave dead validator branches, stale Workspace Policy wording, stale foundation rows, orphan tests, or duplicate authority.
4. Add the minimal Reference Data Index to the authoritative model/version contracts that directly consume data; avoid duplicating the same full index into pointer-only documents.
5. Extend foundation validation to cross-check those model indexes directly against existing DATA/SOURCE/TRUST owners and canonical DATA placement. Do not create a new machine-readable governance owner to do this.
6. Make formal model promotion/freeze fail closed when required reference data is not yet in the correct canonical DATA location or does not meet the model-declared minimum existing trust/PIT grade.
7. Keep the exact-final-main remote-CI rule. Local PASS alone never means COMPLETE.
8. Remote-auth handling must not create another governance artifact. If the local executor has read auth, verify exact final main SHA and ACK normally. If local read auth is unavailable after all main work is pushed, retain the same RUNNING lock and INTERRUPT with the exact candidate main SHA awaiting control-plane remote verification; ChatGPT/PGT may verify the exact GitHub Actions run and terminalize only if it is SUCCESS and main has not moved. Do not mark BLOCKED solely because a local GitHub token is absent.
9. No Job2 Block A acquisition, no model retuning, no allocation/sizing/NAV/release, no 2026 outcomes, no new agent/subagent/worker.

double_check_pass_A:
- Relevant full unit/regression suite GREEN, including both managed TEMPORARY Windows cases and unmanaged dirty-tree rejection.
- foundation_integrity_audit PASS.
- repository_ownership_audit PASS.
- git diff --check PASS.
- Every authoritative model/version data consumer has a valid Reference Data Index or an explicit non-consuming/pointer-only classification.
- Every indexed consumed artifact resolves to the correct canonical DATA location, catalog/source provenance, hash identity where required, and actual trust/PIT >= declared minimum for its allowed status.

double_check_pass_B_reverse:
- Search for any active reference to FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST or equivalent replacement layer; there must be no parallel compatibility authority.
- Search for model/version contracts consuming DATA without a Reference Data Index.
- Search indexes for DATA/Download, TEMPORARY, machine-local absolute paths, dead paths, unregistered data, missing source provenance, unknown/insufficient PIT/trust, and hash mismatch.
- Search DATA_CATALOG / SOURCE_MANIFEST / model current pointers for stale generations or contradictory currentness.
- Search for newer/promoted/current model artifacts whose required reference files were not materialized into canonical DATA before promotion.
- Verify research-only/non-PIT models were not accidentally promoted by this migration.
- Verify exact final main SHA GitHub governance workflow SUCCESS; an earlier green SHA does not count.
- Verify no main mutation after remote green before terminal ACK.
- Rule Audit: Total Unresolved = 0 for COMPLETE.

root_cause_output_required:
- Explain the exact Windows TEMPORARY predicate failure, not just path normalization.
- Explain the former data/version desynchronization edge in simple ownership terms: model promotion lacked a mandatory model-local reference index + pre-promotion canonical-data/trust gate.
- Explain why the removed compatibility manifest was redundant and how the simplified flow prevents a second synchronization problem.

success:
- Windows managed TEMPORARY behavior is correct on actual GitHub Windows CI.
- No parallel compatibility/promotion governance authority remains active.
- A model/version contract itself tells the reader exactly which canonical data it requires; validator proves location/provenance/trust/PIT from existing DATA owners.
- Formal promotion cannot occur before referenced data is materialized in correct canonical DATA and meets the declared existing trust/PIT threshold.
- Exact final main SHA is remotely green before COMPLETE, using executor verification or control-plane verification without inventing another governance document.
- Both double-check passes find no unhandled active drift.

completion: GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_COMPLETE | GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_BLOCKED | GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_FAILED
