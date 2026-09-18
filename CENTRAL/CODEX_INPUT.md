status: COMPLETE
task_id: GOV69R-MODULE-BOUNDARY-REFERENCE-COMPLETENESS-REPAIR-20260918
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: b9ad34141427820b17afd26fd715c2fca27794cb
dispatch_parent_commit: 300820b7b9cee24ad46ac4c79470e4cfb9d04f7b
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV69R

required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Repair five concrete GOV68R acceptance gaps discovered by independent GPT review. Do not redo GOV68R, do not bulk-migrate MODEL, and do not change model semantics/research results.

review_basis:
- GOV68R exact main SHA b9ad34141427820b17afd26fd715c2fca27794cb has successful governance CI, but implementation acceptance is incomplete.
- The five defects below are authoritative repair targets for this task.

defect_1_module_boundary:
The target model-management unit is functional Module, not lane/model family.
Required target modules include at least:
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
Monster50 and Rapid20 are lanes/submodels inside applicable functional modules, not top-level Version units.

Example required shape:
Select Vn
  Monster50: Freeze + Candidates + References
  Rapid20: Freeze + Candidates + References
Select Vn+1 copies both lanes as a complete snapshot even if only one lane changed.

Repair the GOV68R migration map, architecture examples, tests/schema assumptions, and future LATEST composition semantics so they cannot drift toward Monster50-Version / Rapid20-Version as the top-level unit.
No actual module snapshot migration in this task.

defect_2_legacy_owner_demotion:
The target architecture must not use "canonical owner" as an independent model-management concept.
A Module Version snapshot is the target authority for its module state.
Current Job1 freeze/current-definition/TW-G files are legacy migration inputs, compatibility pins, evidence/history, or job/phase pins only.
Move any legacy owner table/wording out of the target lifecycle section or label it unambiguously as LEGACY_MIGRATION_ONLY so it cannot be interpreted as a parallel target authority.
Do not delete needed legacy evidence.

defect_3_candidate_reminder_workflow:
CENTRAL/WORKSPACE_POLICY.md must explicitly own the workflow trigger:
- during any model research/optimization/comparison, if an alternative has a clear purpose OR a concrete benefit in any meaningful dimension, the executor must remind the user before that research state can be discarded or the phase can close;
- user alone decides whether to promote it as a managed Candidate;
- "not final", "not winner", or "research ongoing" cannot suppress the reminder;
- approved Candidate must invoke Validation through the complete promotion transaction;
- declined alternative remains Job/Result evidence.
This rule must not exist only in MODEL/MODULE_CONTRACTS.md.
Add focused machine/test coverage sufficient to detect accidental removal/bypass of the workflow rule where practical.

defect_4_reference_completeness_machine_enforcement:
Current model_reference_audit mainly validates declared references. That is insufficient.
Implement a real set-equality/completeness guard:
EXPECTED_EFFECTIVE_DEPENDENCIES == DECLARED_REFERENCE_DEPENDENCIES
for each managed Candidate/Freeze scope after cutover.
An omitted effective dependency must fail even when all declared references resolve.

Use existing DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv as the canonical dependency inventory; do not create another dependency registry.
If the current manifest lacks enough consumer-scope metadata for deterministic module/lane resolution, extend THIS EXISTING MANIFEST with the smallest explicit consumer-scope field(s) needed, e.g. functional Module + lane consumer scopes. Preserve existing dependency_id/module/component/source/trust semantics.
Shared dependencies may map to multiple functional module/lane consumers.
Do not infer completeness from performance or from model-declared references themselves.

At minimum establish deterministic current mappings for:
- M50 Universe/Select/Entry dependencies -> Select:Monster50 and/or Entry:Monster50 as actually applicable.
- M50 Profit/Exit dependency -> Profit:Monster50 and Exit:Monster50 as applicable.
- Rapid20 generator/select/entry dependencies -> Select:Rapid20 and/or Entry:Rapid20 as applicable.
- Rapid20 Profit/Exit dependency -> Profit:Rapid20 and Exit:Rapid20 as applicable.
- TW_G sensor/state-engine dependencies -> G / Market Safety.
- Crash dependencies -> Crash.
- Recovery dependencies -> Recovery.
- Execution dependencies -> Portfolio / Execution where applicable.
- Evaluation-only dependencies are not silently treated as model Candidate/Freeze dependencies.
Mark any genuinely ambiguous scope explicitly and fail closed rather than guess.

defect_5_architecture_contract_unification:
Rename the unified authority to MODEL/ARCHITECTURE.md. MODEL/ARCHITECTURE.md is the single authority for BOTH Model Architecture and Module Contracts. Do not create a parallel MODEL/Architecture/ directory or retain MODULE_CONTRACTS.md as a competing active authority.

Required structure/semantics:
- Rename/migrate the active contents of MODEL/MODULE_CONTRACTS.md into MODEL/ARCHITECTURE.md, then update every active canonical reference, validation rule, test, README/authority map, roadmap/status pointer, code/tool reference, and dependency-manifest authority path that still points to MODEL/MODULE_CONTRACTS.md. Preserve historical references only where they are explicitly historical/provenance. Do not leave two active truths.
- Add an explicit Architecture Version (start from the current recovered architecture as the first canonical version for this unified authority; choose a deterministic version label and document its basis).
- The architecture section must define the full model topology and functional Module boundaries, including which lanes/submodels live inside each module (e.g. Monster50/Rapid20 inside Select/Entry/Profit/Exit where applicable).
- Define the high-level data/control flow among Universe, Select, Entry, Profit/Exit, G/Market Safety, Crash, Recovery, Allocation/M, Sizing, Portfolio/Execution.
- Define cross-module interaction boundaries and prohibited upstream/downstream feedback at architecture level; retain detailed module-specific contracts below in the same file.
- Architecture Version increments only when architecture/topology/module-boundary/interaction structure changes. Ordinary Module Version changes, Candidate additions, Freeze changes, parameter changes, or research-state progress do NOT increment Architecture Version.
- MODEL/LATEST_MODEL.md composes latest Module Versions under the current Architecture Version declared by MODEL/ARCHITECTURE.md; it must not become a second architecture authority.
- Validation/model-version audit must verify that Module Version/LATEST composition conforms to the current Architecture Version's declared functional modules and lane structure.
- Avoid duplicated architecture truth elsewhere. Existing legacy architecture/owner wording should become compatibility/history or be reconciled into MODEL/ARCHITECTURE.md. MODEL/MODULE_CONTRACTS.md must be retired from active authority after all active references are migrated; if a compatibility stub is retained temporarily, it must be explicitly non-authoritative and fail to serve as model truth.

machine_tests_required:
Add focused tests proving at least:
1. a synthetic Select Version with Monster50 and Rapid20 lanes passes only when both lanes are represented as part of the same Select Version snapshot;
2. a missing required dependency from one Candidate/Freeze causes FAIL even though every declared reference resolves;
3. an extra/unknown declared dependency causes FAIL or explicit reconciliation failure;
4. a shared dependency can satisfy multiple declared consumer scopes without duplicate data authority;
5. LATEST composition expects functional Modules, not Monster50/Rapid20 top-level Version rows;
6. candidate reminder workflow guard is present/enforced;
7. migration-gate mode remains fail-closed for ordinary research until a later authorized pilot.

validation_skill_alignment:
Keep exactly candidate and freeze profiles.
Validation remains an end-to-end transaction through new Version creation + LATEST update + reverse check + required CI.
Update Validation HOW to use the machine-derived expected dependency set from PROJECT_DATA_DEPENDENCY_MANIFEST rather than trusting the Version declaration as the source of completeness truth.

migration_map_repair:
Rewrite GOV68R migration map so current artifacts map into functional Modules with Monster50/Rapid20 lanes:
- Select -> Monster50 + Rapid20
- Entry -> Monster50 + Rapid20
- Profit -> Monster50 + Rapid20
- Exit -> Monster50 + Rapid20
- G, Crash, Recovery, Allocation/M, Sizing, Portfolio/Execution as functional modules.
Keep ambiguity explicit; do not invent unavailable current Freeze/Candidate truth.

boundaries:
- No bulk MODEL migration and no first pilot snapshot in this task.
- No alpha/model formula/threshold/selector/exit changes.
- No new Candidate formation or reclassification of historical artifacts.
- No Job2 Block A data acquisition.
- No data trust/PIT promotion.
- No 2026 outcomes.
- No new agent/subagent/worker.
- Backup before governance/file-schema mutation per Backup skill.
- Do not create Candidate Registry, Version Registry, Data Registry, or another dependency manifest.

verification:
- Incremental reads only.
- Focused tests plus full relevant governance tests.
- model_version_audit governance mode must remain valid and cutover mode must remain fail-closed under migration gate.
- reference completeness tests must demonstrate omission detection from DATA authority, not merely malformed-declaration detection.
- Rule Audit Total Unresolved = 0.
- repository ownership/hygiene checks and git diff --check pass.
- exact final pushed main SHA governance.yml SUCCESS before COMPLETE.
- no main mutation after exact-SHA remote green before terminal ACK.

result_required:
- concise GOV69R result listing the five repaired defects and machine guards;
- repaired current-to-target migration map;
- explicit explanation of how EXPECTED dependency sets are derived from the existing dependency manifest;
- explicit statement that no bulk migration/model research/data trust change occurred.

completion: GOV69R_MODULE_BOUNDARY_REFERENCE_COMPLETENESS_REPAIR_COMPLETE | GOV69R_MODULE_BOUNDARY_REFERENCE_COMPLETENESS_REPAIR_BLOCKED | GOV69R_MODULE_BOUNDARY_REFERENCE_COMPLETENESS_REPAIR_FAILED
