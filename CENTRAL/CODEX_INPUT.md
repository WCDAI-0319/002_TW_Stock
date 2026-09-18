status: COMPLETE
task_id: GOV70R-PROJECT-WIDE-RULE-AUDIT-ARCHITECTURE-HYGIENE-20260918
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c4c99ca7d62624878e9985b154e35a6c2bb5bf7b
dispatch_parent_commit: ad805f576c450db4e9a898fb6e3f99e11646a459
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV70R

required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Perform a project-wide Rule Audit and repository architecture/hygiene audit after GOV69R. Detect and reconcile stale settings, conflicting rules, wrong-location files, duplicate/overlapping authority, redundant layers, unclear responsibility, dead references, legacy residue presented as current, and structural drift. This is a governance/system audit, not model research.

audit_mode:
- This task explicitly authorizes a full repository architecture inventory because the objective is project-wide governance and file/responsibility integrity.
- Inspect the repository as a system, not as keyword-only text search.
- Start from top-level inventory and drill into each governed area only as needed to classify every unexpected or ambiguous item.

rule_audit_skill_update:
Before the project-wide scan, compare the current Rule Audit skill against this task. Preserve existing rules and add only missing durable checks so future Rule Audits also cover:
- stale project settings/configuration and superseded active defaults;
- active architecture authority consistency with MODEL/ARCHITECTURE.md and LATEST_MODEL;
- duplicate/overlapping authority and second-source-of-truth risk;
- unclear responsibility boundaries among CENTRAL, MODEL, DATA, CODE, tools, SKILLS, RESULTS, HISTORY, docs, tests, .github;
- duplicated validators/checkers or overlapping tool/skill responsibilities;
- obsolete skills, obsolete tool entrypoints, orphan tests, orphan docs, and stale CI wiring;
- wrong-location files or truth artifacts;
- unnecessary scaffolding/placeholder directories and redundant governance layers;
- stale references to retired paths/names such as former MODEL/MODULE_CONTRACTS.md or other superseded authorities;
- files whose current role cannot be explained by README/WORKSPACE_POLICY/ARCHITECTURE.
Do not duplicate rules already owned elsewhere; Rule Audit should own the scan/check obligation, not copy detailed semantics from those authorities.

required_scan_surface:
Inventory and classify at minimum:
- root files and hidden/config files;
- .github/**;
- CENTRAL/**;
- MODEL/**;
- DATA/** at governance/catalog/manifest and top-level derived/raw structure level;
- CODE/**;
- tools/**;
- SKILLS/**;
- tests/**;
- RESULTS/**;
- HISTORY/**;
- docs/**.
For large data/evidence trees, inventory structure and ownership rather than semantically reading every large artifact unless a concrete conflict requires it.

specific_questions_to_answer:
1. Are there any old settings, defaults, or instructions still presented as active after GOV69R?
2. Are there any contradictory rules across README, AGENTS, WORKSPACE_POLICY, ARCHITECTURE, ROADMAP, CURRENT_STATUS, SKILLS, tools, CI, or tests?
3. Are there any files/directories in the wrong location according to current folder responsibilities?
4. Are there multiple files/tools/skills governing the same mutable fact or workflow step without a clear precedence?
5. Are there unnecessary layers, duplicate manifests, duplicate registries, duplicate current-definition files, redundant status/pointer files, or compatibility shims that now create confusion?
6. Are responsibility boundaries unclear between Rule Audit, Workspace Hygiene, Validation, Data, Backup, research code, operational tools, and CI?
7. Are there stale/dead path references, especially to retired MODEL/MODULE_CONTRACTS.md, old owner terminology, old architecture names, obsolete GOV artifacts, retired ingress lanes, or legacy workflow commands?
8. Are there active files that are actually history/evidence and should be classified as such?
9. Are there history/result/docs artifacts acting as current authority by accident?
10. Are there orphan tests/tools/docs/skills no longer connected to any active workflow?
11. Are there settings or code paths that can bypass current Candidate reminder, Validation transaction, Architecture topology, Reference Data completeness, dispatch lock, remote CI, or 2026 holdout?
12. Does README's authority/folder map accurately describe the real repository after GOV69R?
13. Does CURRENT_STATUS describe current truth without stale GOV68/GOV69 pending wording?
14. Does the repository still contain any active ambiguity about Monster50/Rapid20 lanes versus functional Module Versions?

repair_policy:
- SCAN -> CLASSIFY -> BACKUP before governance/file-architecture repair -> REPAIR -> RE-SCAN.
- Safe non-destructive governance/reference repairs are authorized where the canonical intended rule is already clear.
- Do not change model formulas, thresholds, selectors, research conclusions, data trust/PIT classifications, or Job2 research state.
- Do not reclassify historical research artifacts as Candidates or Freezes.
- Do not perform broad cleanup, file deletion, evidence deletion, directory removal, or large file moves solely for neatness. Those require explicit cleanup approval; report them as User Decision Required / cleanup candidates with exact rationale and target location.
- Small moves necessary to correct an unambiguous wrong-location governance artifact may be proposed, but if cleanup/move approval is required by current policy, do not execute it here.
- Do not create new registries or new authority layers to solve duplication.
- Prefer deleting duplicated rule text by pointer/authority reconciliation only when non-destructive and authorized; preserve history/provenance.

architecture_and_model_checks:
- MODEL/ARCHITECTURE.md remains the sole active Model Architecture + Module Contracts authority.
- MODEL/LATEST_MODEL.md remains composition/pointer, not architecture authority.
- MIGRATION_GATE_ACTIVE remains unless a separate authorized module-pilot task changes it.
- Monster50/Rapid20 remain lanes under Select/Entry/Profit/Exit, never top-level Version units.
- Check for legacy owner wording presented as current target architecture.
- Check all active references for retired MODEL/MODULE_CONTRACTS.md.
- Run model/version/reference/dependency audits as appropriate, but do not migrate model snapshots.

folder_and_responsibility_checks:
- CENTRAL: active authority/current recovery only.
- MODEL: architecture, migration inputs, and model/version truth only.
- DATA: data identity/provenance/trust and canonical raw/derived data only.
- CODE: model/research implementation and runners.
- tools: repository/operational tooling only.
- SKILLS: HOW/procedure only, not duplicated model/data truth.
- RESULTS: completed reports/evidence only, never mutable authority.
- HISTORY: archived/superseded/provenance/backup only.
- docs: classify purpose explicitly; if current repo has no declared docs role, identify whether docs should remain, be referenced, or become cleanup candidate.
- tests: active verification only; flag orphan tests of retired behavior.
- .github: active CI/workflow only; flag stale jobs or duplicate enforcement.

required_machine_checks:
- tools/repository_ownership_audit.py
- tools/model_version_audit.py --mode governance
- tools/model_reference_audit.py --profile candidate
- tools/foundation_integrity_audit.py if present/applicable
- relevant focused tests for any repaired rule/tool
- governance CI test suite
- git diff --check
- search for dead active references to retired authority paths/names
- verify gpt-dispatch write-scope remains untouched except control plane outside executor work.

report:
Create one canonical project-wide Rule Audit result under RESULTS with:
- executive summary: PASS/NG and the top issues;
- actual top-level and governed-folder inventory summary;
- every finding with category, path(s), current role, problem, canonical owner, severity, repair/disposition;
- explicit "safe repairs applied" versus "cleanup/user decision required";
- list of redundant layers/artifacts and whether they are active problem, harmless history, or cleanup candidate;
- responsibility matrix for CENTRAL/MODEL/DATA/CODE/tools/SKILLS/RESULTS/HISTORY/docs/tests/.github;
- explicit list of stale settings/commands/paths found;
- explicit list of files/dirs whose placement is questionable;
- explicit list of overlaps/duplications/ambiguous ownership found;
- all Rule Audit mandatory counts:
  Semantic Conflicts
  Logic Conflicts
  AGENTS Conflicts
  WORKSPACE_POLICY Conflicts
  README Responsibility Violations
  Rule/Authority Duplications
  Responsibility Overlaps
  Legacy Residues
  Wrong-location Artifacts
  Version/Generation Conflicts
  Dead/Stale References
  Missing Registrations/Documentation
  Orphan/Redundant Artifacts
  Unexpected Conflicts
  Repairs Applied
  User Decisions Required
  Total Unresolved
  Status
PASS only if Total Unresolved = 0. Items intentionally deferred solely because cleanup needs user approval count under User Decisions Required and therefore prevent PASS unless current Rule Audit semantics explicitly classify them as non-blocking WARN; do not hide them.

current_truth_preservation:
- Preserve GOV69R completed governance.
- Preserve Job1 frozen research truth and Job2 G gate.
- Preserve 2026 sealed boundary.
- No new Candidate, Freeze, module snapshot, or model migration.
- No new agent/subagent/worker.

terminal_gate:
- Backup required before any governance/authority/file-architecture mutation.
- Push final main evidence/status changes.
- Exact final main SHA governance.yml must conclude SUCCESS before COMPLETE.
- If remote CI verification requires GPT control-plane check, INTERRUPT with exact main SHA and do not mark COMPLETE until GPT verifies it.
- No main mutation after exact-SHA remote green before terminal ACK.

completion: GOV70R_PROJECT_WIDE_RULE_AUDIT_COMPLETE | GOV70R_PROJECT_WIDE_RULE_AUDIT_BLOCKED | GOV70R_PROJECT_WIDE_RULE_AUDIT_FAILED
