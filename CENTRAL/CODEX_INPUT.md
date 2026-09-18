status: COMPLETE
task_id: GOV68R-MODULE-VERSION-VALIDATION-GOVERNANCE-20260918
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: a6ee5a91c13919ec2c3d05d8644e80d6bbadc76c
dispatch_parent_commit: 0f5f35b4826418b70f76d5b059fc0039180f23c7
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV68R
supersedes_unexecuted_dispatch: GOV67R-DATA-PROMOTION-AND-CANDIDATE-LIFECYCLE-GOVERNANCE-20260917

required_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Restore the intended model-management architecture before Job2 research resumes. This task is governance/validation repair plus a migration map only; do not migrate all model contents in this task.

authority:
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/MODULE_CONTRACTS.md
- SKILLS/validation/SKILL.md
- MODEL/LATEST_MODEL.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- existing current/frozen MODEL files needed for an incremental mapping audit

canonical_architecture_to_establish:
- Module is the version-management unit.
- A Module Version is a complete canonical research-state snapshot for that module.
- Each version contains every applicable lane/submodel state for that module, including Freeze state and managed Candidates.
- Unchanged lanes are copied into the next version as a complete snapshot; do not require a long inheritance chain to reconstruct current truth.
- Candidate formation itself may justify a new Module Version. A candidate does not need to win or become Freeze first.
- LATEST_MODEL is the composition pointer: each module points to its exact latest Version. Job/phase status belongs elsewhere and must not replace this composition role.
- Job/phase freeze records may pin exact Module Versions, but must not become a second copy of module rules/parameters.
- Do not create a global Candidate Registry or a new parallel data registry.

candidate_formation_trigger:
- During any model research/optimization/comparison work, when an alternative has a clear purpose or a concrete benefit in any meaningful dimension, the executor must surface it to the user as a candidate-formation reminder before the research state is discarded or the phase is closed.
- The reminder is mandatory; promotion is not automatic.
- The user alone decides whether the alternative should become a managed Candidate.
- If the user declines, it remains Job/Result evidence only.
- If the user approves, invoke the Validation skill and carry the promotion through to completion.
- "Not final", "not the winner", or "research still ongoing" are not valid reasons to suppress the reminder.

validation_transaction:
Rewrite the Validation skill so candidate/freeze validation is an end-to-end promotion transaction, not only a checker.
For a user-approved Candidate:
1. identify the target Module and current latest Version;
2. capture candidate identity, purpose/benefit, exact reproducible definition/parameters, evidence, blockers/limitations, and effective reference dependencies;
3. validate structure, reproducibility, and reference completeness;
4. create the next complete Module Version snapshot;
5. preserve prior Freeze and still-valid Candidates plus unchanged lanes;
6. add the approved Candidate;
7. validate the completed new Version;
8. update LATEST_MODEL to the new Version;
9. reverse-check that only the intended research-state delta occurred;
10. run required audit/CI gates;
11. report COMPLETE only after Version and LATEST_MODEL are synchronized.

For a user-approved Freeze transition:
- run freeze validation;
- create the next complete Module Version snapshot;
- promote the selected Candidate/definition into Freeze while preserving lineage/disposition;
- copy unchanged lanes;
- update LATEST_MODEL;
- reverse-check and run required audit/CI gates;
- do not report success while any part of the transaction is unsynchronized.

reference_data_contract:
- MODEL/MODULE_CONTRACTS.md owns the semantic requirement: every managed Candidate and Freeze must declare its complete effective Reference Data dependency set using canonical dependency identities.
- MODEL must not duplicate provider URLs, hashes, provenance facts, or mutable trust state as competing truth.
- Existing DATA dependency/source/catalog/manifest/trust authorities remain authoritative for the underlying facts.
- SKILLS/validation/SKILL.md owns the procedure for checking the declared dependency set against actual effective dependencies and DATA authority.
- Validation must be bidirectional: declared references must resolve, and effective consumed dependencies must not be omitted from the Candidate/Freeze declaration.
- WORKSPACE_POLICY should contain only the workflow guard: Candidate/Freeze promotion cannot bypass Validation and direct MODEL/LATEST writes that skip reference-completeness checks are prohibited.

governance_gap_audit:
Incrementally inspect the current rules and implementation to classify:
- original rule present and enforced;
- original rule present but not machine-enforced;
- rule missing;
- later rule/representation that drifted from the intended Module -> Version -> Freeze/Candidates architecture.
Specifically inspect the existing "canonical owner" representation, hard-coded model discovery in reference validation, LATEST_MODEL's current role, and any rule that permits Job/package files to substitute for module version truth.

machine_enforcement_required:
- Remove hard-coded discovery as the future architecture mechanism. Validation/audits must derive active module versions from the canonical module-version/LATEST representation after cutover.
- Add checks that detect missing Version structure, dangling LATEST pointers, missing candidate/freeze reference dependencies, and bypass of the Validation promotion path.
- Do not force a full big-bang model migration inside this task. If current legacy structure cannot satisfy the new checks before migration, implement an explicit fail-closed migration gate rather than silently treating legacy representation as compliant.
- The repository must not resume ordinary model research under a state that allows newly approved Candidates to remain only in Job evidence without a reminder/promotion decision.

migration_map_required:
Produce a complete current-to-target mapping, without bulk migration, for at least:
- Select
- Entry
- Profit
- Exit
- G / Market Safety
- Crash
- Recovery
- Allocation / M
- Sizing
- Portfolio / Execution
and the Monster50/Rapid20 lanes where applicable.
For each current truth artifact classify its target role as Version Freeze, Candidate, evidence/history, compatibility pointer, or job/phase pin. Mark ambiguities/blockers rather than guessing.

safety_boundaries:
- Governance and validation behavior only; no alpha retuning, threshold/formula changes, new research conclusions, or data acquisition.
- Do not reclassify existing historical/research artifacts as managed Candidates without explicit user approval.
- Preserve all existing model semantics and current research conclusions.
- Preserve 2026 sealed outcomes.
- No new agent/subagent/worker.
- No bulk MODEL migration in this task.
- Backup before governance/authority/file-architecture mutation as required by the existing Backup skill.

verification:
- Rule Audit must end with Total Unresolved = 0 for the governance changes completed in this task.
- Verify the new candidate reminder rule is represented in workflow authority and cannot be silently skipped by normal research closure.
- Verify Validation skill text and executable checks agree on candidate/freeze transaction boundaries.
- Verify Reference Data responsibility is split correctly: semantic requirement in MODEL contract, procedure in Validation, underlying facts in DATA authority, bypass prevention in WORKSPACE_POLICY.
- Verify no parallel Candidate/Data/Version registry was introduced.
- Verify model semantics/parameters/results were not changed.
- git diff --check and relevant focused/full governance tests must pass.
- Exact final pushed main SHA must have successful governance CI before terminal COMPLETE.

result_required:
- One concise governance result explaining the recovered intended architecture, why the prior rules allowed drift, exact files changed, machine guards added, and unresolved migration work.
- One current-to-target migration map sufficient for a later one-module pilot.
- Explicit statement that GOV67R was superseded before execution and that this task did not perform bulk model migration.

completion: GOV68R_MODULE_VERSION_VALIDATION_GOVERNANCE_COMPLETE | GOV68R_MODULE_VERSION_VALIDATION_GOVERNANCE_BLOCKED | GOV68R_MODULE_VERSION_VALIDATION_GOVERNANCE_FAILED
