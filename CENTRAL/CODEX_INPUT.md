status: READY
task_id: GOV66R-MODEL-VERSION-GOVERNANCE-CLOSURE-20260917
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 977b70048c4ac02d4c9433345da45570ad869fd0
dispatch_parent_commit: f7db61853e4cfc146917e6478907cad0efff0977
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV66R

required_skills: SKILLS/backup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Close the remaining MODEL governance gap before Job2 Block A. Governance/authority reconciliation only; no model research.

mandatory_incremental_audit_first:
- Incrementally read existing canonical MODEL authorities and exact pointers only; no full-repo rescan.
- Determine and document the actual current representation of model Version, frozen/incumbent state, candidate/challenger state, candidate disposition, and CURRENT/LATEST pointers.
- Trace recent representative Job1/TW-G model-management history only as needed to explain how candidates were actually recorded and promoted/frozen.
- Do not assume or invent a new registry/schema before this audit.

questions_to_close:
1. What is the canonical Version owner today for each managed model/module?
2. Where/how are active candidates/challengers recorded under that Version?
3. What exact evidence makes research output a managed candidate rather than temporary research?
4. How is retained/rejected/superseded candidate disposition recorded?
5. What transition makes a candidate/incumbent frozen/current?
6. How do CURRENT/LATEST pointers relate to Version ownership, and can they drift?
7. Does SKILLS/validation/SKILL.md candidate/freeze fully cover the discovered representation without parallel authority?
8. Do all managed candidate/frozen data consumers have adequate Reference Data Index coverage?

minimal_repair_rule:
- Preserve existing Version/Candidate representation if coherent.
- If rules are implicit/scattered, consolidate only the minimum missing lifecycle contract into existing canonical MODEL owner(s) and Validation skill.
- Do not create Candidate Registry, Version Registry, Foundation/compatibility/promotion manifest, or one-file-per-candidate architecture unless existing authority already requires it.
- Skill owns HOW; MODEL owner owns candidate/frozen truth.
- Lifecycle promotion levels remain CANDIDATE and FROZEN/current. Rejected/superseded is disposition/history, not another tier.
- Candidate may explicitly use research-only/non-PIT references; freeze must enforce canonical DATA/source/provenance/hash and required PIT/trust threshold.

required_reconciliation:
- Inventory active candidates/challengers that should survive as managed candidates; distinguish historical/diagnostic/rejected research artifacts.
- Ensure each surviving managed candidate is represented exactly once under canonical Version ownership with reproducible exact contract/parameters, validation/evidence status, Reference Data Index coverage, PIT/source status, blockers, and disposition as required by Validation candidate.
- Ensure frozen/current model truth is represented exactly once and points to correct references.
- Reconcile CURRENT/LATEST pointers; repair stale/contradictory active wording only where evidence proves drift.
- Do not reopen Job1 frozen selector/threshold/exit decisions and do not promote candidates in this governance task.

validation_skill_review:
- Review SKILLS/validation/SKILL.md against discovered real representation.
- Keep exactly two profiles: candidate and freeze.
- Repair only as necessary so candidate formation/retention/disposition, freeze transition, Reference Data Index and pointer synchronization are unambiguous/fail-closed.
- Validation must not become a truth registry.

double_check_A:
- Exact acceptance checklist for every canonical MODEL owner/pointer touched.
- Validate surviving managed candidates and frozen/current entries against applicable Validation profile without changing research conclusions.
- Resolve Reference Data Index against DATA_CATALOG, SOURCE_MANIFEST, PROJECT_DATA_TRUST_POLICY and actual canonical paths.
- Relevant tests/audits GREEN; repository ownership audit and git diff --check PASS.

double_check_B_reverse:
- Search orphan active candidates/challengers outside canonical Version ownership.
- Search duplicate candidate/frozen/current authority.
- Search stale CURRENT/LATEST pointers and contradictory active wording.
- Search managed candidate/frozen consumers missing Reference Data Index or using dead/wrong/noncanonical paths.
- Search candidate records whose exact parameters/evidence/disposition are insufficient to reproduce the comparison.
- Search historical/diagnostic/rejected artifacts accidentally presented as active candidates.
- Search any reintroduced Foundation/compatibility/candidate/version registry parallel authority.
- Rule Audit Total Unresolved = 0 for COMPLETE.

remote_terminal_gate:
- Push all final main evidence/status changes before final verification.
- Exact final main SHA governance.yml must conclude SUCCESS before COMPLETE.
- If local Actions-read auth is unavailable, retain same RUNNING lock and INTERRUPT with exact candidate SHA for GPT control-plane verification; do not mark BLOCKED solely for missing token.
- No main mutation after remote green before terminal ACK.

boundaries:
- No Job2 Block A acquisition.
- No model retuning/new candidate generation.
- No allocation/sizing/NAV/release.
- No 2026 outcomes.
- No new agent/subagent/worker.

success:
- Existing Model Version/Candidate/Frozen governance is explicitly understood and minimally closed.
- Every surviving managed candidate and frozen/current model has one canonical owner and reproducible reference/evidence linkage.
- Validation candidate/freeze matches actual repository representation.
- CURRENT/LATEST cannot silently contradict canonical Version truth under enforced workflow.
- Both forward/reverse checks find no unresolved active governance drift.
- Exact final main SHA remotely green before COMPLETE.

completion: GOV66R_MODEL_VERSION_GOVERNANCE_CLOSURE_COMPLETE | GOV66R_MODEL_VERSION_GOVERNANCE_CLOSURE_BLOCKED | GOV66R_MODEL_VERSION_GOVERNANCE_CLOSURE_FAILED
