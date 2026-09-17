status: READY
task_id: GOV67R-DATA-PROMOTION-AND-CANDIDATE-LIFECYCLE-GOVERNANCE-20260917
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: a6ee5a91c13919ec2c3d05d8644e80d6bbadc76c
dispatch_parent_commit: e9bdb61151e1c415edd047d3e2e059c97eec6d8c
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV67R

required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Close Model Governance layers 2 and 3 before Job2 research resumes:
A. Data-to-model promotion governance.
B. Candidate generation / comparison / disposition governance.
This task operationalizes governance only. Do not create new model candidates, retune models, acquire Job2 Block A data, or use 2026 outcomes.

canonical_principles:
- Reuse existing ownership from GOV65R/GOV66R. Do not create Data Promotion Registry, Candidate Registry, Version Registry, Foundation/compatibility/promotion manifest, or parallel authority.
- DATA_CATALOG owns canonical data identity/location/actual trust state.
- SOURCE_MANIFEST owns provenance/source/hash identity.
- PROJECT_DATA_TRUST_POLICY owns trust/PIT taxonomy and ordering.
- MODEL canonical owner owns model version/candidate/frozen truth and Reference Data Index requirements.
- SKILLS/data owns HOW for data handling/promotion procedure; SKILLS/validation owns HOW for exactly two profiles: candidate and freeze.
- Rejected/superseded/retained-for-history are dispositions, not lifecycle promotion tiers.

incremental_audit_first:
- Incrementally read current DATA_CATALOG, SOURCE_MANIFEST, PROJECT_DATA_TRUST_POLICY, SKILLS/data, SKILLS/validation, MODULE_CONTRACTS, JOB1_RESEARCH_FREEZE, JOB2_ENTRY_OWNERSHIP_CONTRACT, TW-G contract, current definitions, LATEST_MODEL, CURRENT_STATUS, and focused tests/tools that enforce these owners.
- Determine existing real promotion semantics and candidate lifecycle mechanics before changing anything.
- Record gaps first. Do not redesign by preference.

A_data_to_model_promotion_governance:
Define and enforce one explicit promotion path using existing taxonomy and owners. At minimum distinguish:
1. research ingress / temporary evidence: DATA/Download, TEMPORARY, external-only, conversation-only, machine-local => never canonical consumed data.
2. canonical materialization in correct DATA location with stable identity.
3. DATA_CATALOG registration with semantics/location/actual trust-PIT state.
4. SOURCE_MANIFEST provenance/source/hash linkage.
5. model Reference Data Index declaration of dependency role and minimum required trust/PIT.
6. candidate eligibility: allowed only when Validation candidate permits actual trust/source state; research-only/non-PIT may be permitted if explicit and reproducible.
7. freeze eligibility: actual canonical trust/PIT must meet or exceed model-declared minimum; wrong location, missing provenance, hash mismatch, unknown trust, external-only identity, or insufficient PIT fails closed.

promotion_rules:
- Promotion must never be inferred from model performance, downstream PnL, source convenience, or presence in a model file.
- Historical reconstruction cannot become PIT_CERTIFIED merely because it is complete/reproducible; use existing trust policy.
- Copying a file into DATA is not sufficient. Canonical path + catalog + source/provenance/hash + trust/PIT state must reconcile.
- Do not duplicate data truth into model files; MODEL stores requirements/pointers only.
- Define exact mutation order and rollback/failure behavior so partial promotion cannot leave model/data state desynchronized.
- Where an existing transition is already correct, preserve it and add only missing guards/tests.

B_candidate_generation_governance:
Operationalize GOV66R's managed-candidate definition without adding a third Validation profile.
A research alternative becomes a managed CANDIDATE only through an explicit canonical-owner formation event that records, according to the existing Version representation:
- candidate identity within the owning version/module;
- exact reproducible contract/parameters/semantics;
- research/evidence references and comparison basis;
- complete Reference Data Index for consumed data;
- actual source/PIT state and declared minimum requirements;
- known blockers/limitations;
- disposition = ACTIVE_CANDIDATE (or equivalent existing wording consistent with canonical representation).
Anything missing these requirements remains research artifact/history and must not be implicitly treated as a candidate.

candidate_comparison_governance:
- Define how multiple managed candidates under the same existing Version representation are compared without inventing one-file-per-candidate storage.
- Comparison dimensions must be explicit and reproducible; no 2026 outcomes, no downstream source cherry-picking, no hidden change to frozen thresholds/formulas.
- Comparison evidence must identify dataset/reference identities and evaluation period.
- A candidate cannot silently overwrite incumbent/frozen truth.
- Candidate selection does not itself equal freeze. Freeze requires the existing Validation freeze gate and explicit canonical-owner transition.

candidate_disposition_governance:
- ACTIVE_CANDIDATE may become FROZEN/current only through explicit freeze validation and pointer synchronization.
- Non-selected candidates must receive an explicit disposition such as REJECTED, SUPERSEDED, or RETAINED_RESEARCH_HISTORY using existing representation; they must no longer appear as active candidates.
- Historical/diagnostic/proxy outputs must not be mistaken for active candidates.
- Preserve evidence needed to explain why a candidate was rejected/superseded, without making historical artifacts active authority.

transactional_sync_requirement:
Design/enforce fail-closed ordering for promotion and candidate lifecycle so a crash/interruption cannot leave split-brain truth. The workflow must specify/check:
- pre-mutation validation and backup;
- canonical DATA/source/trust updates before any freeze-eligible model declaration;
- model candidate formation only after references resolve at candidate gate;
- freeze transition only after freeze gate passes;
- CURRENT/LATEST summary pointers updated after canonical owner truth, never before;
- reverse validation after mutation;
- on failure, no partial state may be presented as candidate/frozen/current.

required_tests_or_machine_checks:
Implement focused tests/validators using existing tools where possible; do not create a new truth registry.
Cover at least:
- Download/TEMPORARY/local/external-only data cannot satisfy freeze.
- canonical file without catalog/source/trust registration cannot satisfy candidate/freeze where required.
- hash/provenance mismatch fails closed.
- actual trust/PIT below model minimum fails freeze.
- candidate research-only/non-PIT reference can pass candidate only when explicitly allowed and reproducible.
- incomplete research artifact cannot become managed candidate.
- two candidates can coexist inside the existing canonical Version representation without duplicate authority.
- rejected/superseded candidate is not active.
- active candidate cannot silently become current/frozen.
- freeze requires explicit candidate/frozen record + Validation freeze + pointer sync.
- CURRENT/LATEST disagreement fails closed to canonical owner and is detectable.

current_truth_preservation:
- Do not change Job1 frozen selectors/thresholds/exits or research conclusions.
- Job1 remains RESEARCH_ONLY__NOT_PIT_CERTIFIED unless existing evidence already says otherwise; governance must not promote it.
- TW-G remains Job2 G gate blocked; do not acquire missing panels here.
- GOV66R found zero active managed candidates. Preserve zero unless this task uncovers a pre-existing active candidate that GOV66R demonstrably misclassified; if so, STOP/BLOCK rather than silently reclassify research truth.

verification_pass_A_forward:
- Walk at least one representative existing research-only data consumer through the candidate gate without promoting it.
- Walk at least one representative freeze attempt through fail-closed rejection for insufficient PIT/trust.
- Validate canonical owner/reference/data/source/trust linkage.
- Focused tests GREEN; repository ownership audit PASS; git diff --check PASS.

verification_pass_B_reverse:
- Search for canonical model consumers whose references bypass DATA_CATALOG/SOURCE_MANIFEST/TRUST policy.
- Search canonical DATA records missing source/provenance/hash or trust classification.
- Search model candidates/frozen records whose Reference Data Index minimum does not reconcile with actual trust/PIT.
- Search research artifacts implicitly presented as active candidate.
- Search active candidate without explicit canonical-owner record or reproducible parameters/evidence.
- Search rejected/superseded candidates still treated as active.
- Search candidate promoted to frozen/current without freeze validation/pointer sync.
- Search CURRENT/LATEST pointer drift.
- Search any newly introduced promotion/candidate/version registry or equivalent parallel authority.
- Rule Audit Total Unresolved must be 0 for COMPLETE.

result_required:
- Explicit lifecycle diagram/table in the GOV67R result showing Data ingress -> canonical materialization -> candidate eligibility -> managed candidate -> disposition/freeze, with owner for every transition.
- Exact list of files/owners changed and why.
- Exact machine-enforced invariants and tests.
- Explicit statement that no new model candidate/research result was created and no 2026 outcome was used.

remote_terminal_gate:
- Push all final main evidence/status changes before final verification.
- Exact final main SHA governance.yml must conclude SUCCESS before COMPLETE.
- If local Actions-read auth unavailable, retain same RUNNING lock and INTERRUPT with exact candidate SHA for GPT control-plane verification; do not mark BLOCKED solely for missing token.
- No main mutation after remote green before terminal ACK.

boundaries:
- No Job2 Block A data acquisition.
- No model research/retuning/new candidate generation.
- No allocation/sizing/NAV/release work.
- No 2026 outcomes.
- No new agent/subagent/worker.

success:
- Data promotion from research evidence to model-consumable canonical references is explicit, transactional, owner-correct and fail-closed.
- Candidate formation/comparison/disposition is explicit, reproducible and cannot silently alter incumbent/frozen truth.
- Existing two-profile Validation model remains intact.
- No parallel registry/authority is created.
- Forward and reverse checks find no unresolved active governance drift.
- Exact final main SHA remotely green before COMPLETE.

completion: GOV67R_DATA_PROMOTION_AND_CANDIDATE_LIFECYCLE_GOVERNANCE_COMPLETE | GOV67R_DATA_PROMOTION_AND_CANDIDATE_LIFECYCLE_GOVERNANCE_BLOCKED | GOV67R_DATA_PROMOTION_AND_CANDIDATE_LIFECYCLE_GOVERNANCE_FAILED
