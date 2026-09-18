status: COMPLETE
task_id: GOV73R-POST-CUTOVER-RULE-NAVIGATION-AUDIT-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c7cb9cd3f04952e4c320cb2bf5525f7b1514f266
dispatch_parent_commit: e9dd0acd4f19a664b63a7ee26077c2c98f74c673
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV73R

required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Perform a full post-CUTOVER project-wide Rule Audit and Navigation/Signpost Audit. Detect and repair stale settings, conflicting rules, wrong-location files, redundant layers, unclear responsibility, stale/incorrect/incomplete navigation pointers, ambiguous or bidirectional authority routing, circular recovery guidance, dead references, and any pre-CUTOVER wording still presented as current.

context:
- GOV72R completed full functional Module Version CUTOVER at main c7cb9cd3f04952e4c320cb2bf5525f7b1514f266.
- MODEL/LATEST_MODEL.md now composes exactly the 10 functional Modules.
- Legacy files are evidence/detail/pins only and must not remain competing current owners.
- This audit is specifically intended to verify the whole project after CUTOVER, not only MODEL files.

audit_mode:
- Explicit full repository architecture/navigation inventory is authorized.
- Inspect the repository as a system, not keyword-only.
- Scan actual files/folders and active pointer relationships.
- Large DATA/history trees may be structurally inventoried first; semantically read only when needed to resolve an active conflict.

durable_rule_audit_extension:
Compare SKILLS/rule_audit/SKILL.md against this task and add only missing durable checks. Preserve existing ownership semantics and add a Navigation/Signpost audit obligation covering:
1. Every active navigation pointer/path exists.
2. Human recovery flow is one-directional and unambiguous: entry/recovery summaries point toward canonical owners/evidence; canonical owners must not depend on summaries as competing truth.
3. No circular authority/recovery chain that makes a reader bounce between files to determine current truth.
4. No bidirectional "A owns B / B owns A" ambiguity.
5. Pointer/summary files may summarize but cannot silently become second truth.
6. README Start Here, Authority Map, Folder Map, CURRENT_STATUS evidence pointers, ROADMAP next gate, MODEL/LATEST_MODEL, ARCHITECTURE, DATA manifests, skills, tools, tests and CI must route consistently.
7. Current pointers must not target superseded/retired files as current authority.
8. A path may remain as historical evidence only when clearly labeled historical/non-authoritative.
9. Active signposts must be complete enough that a fresh executor can reach the exact current owner without guessing.
10. Post-CUTOVER language must not still instruct migration-gate workflows as current.
11. Navigation labels must match the actual role of the destination file.
12. Detect orphan signposts: referenced destination absent/untracked/retired.
13. Detect hidden current-truth dependencies that are not reachable from the declared navigation/authority map.
14. Detect duplicated navigation maps with inconsistent route/precedence.
15. Explicitly classify a signpost as CORRECT, STALE, INCOMPLETE, AMBIGUOUS, CIRCULAR, WRONG_DIRECTION, DEAD, or REDUNDANT where useful.
Add a report count for Navigation/Signpost Violations without removing existing mandatory Rule Audit counts.

required_scan_surface:
Inventory and inspect at minimum:
- root/config files: README.md, AGENTS.md, .gitignore, .gitattributes;
- .github/**;
- CENTRAL/** including SPEC, ROADMAP, CURRENT_STATUS, WORKSPACE_POLICY, OPEN_PROBLEMS, DISCUSSION_BRIEF and any recovery/handoff files;
- MODEL/** including ARCHITECTURE, LATEST_MODEL, all MODEL/modules/*/V*/MODULE_VERSION.json, legacy lane/detail/pin files, job ownership contracts;
- DATA/** governance/catalog/manifest/trust/foundation structures and top-level raw/derived organization;
- CODE/**;
- tools/**;
- SKILLS/**;
- tests/**;
- RESULTS/**;
- HISTORY/**;
- docs/**.
For each governed folder, classify unexpected files and current role.

specific_required_checks:
A. Post-CUTOVER truth:
- MODEL/ARCHITECTURE.md is sole architecture authority.
- MODEL/LATEST_MODEL.md is sole current Module Version composition pointer.
- Exactly 10 functional Modules are composed, no top-level Monster50/Rapid20 Version.
- Legacy migration-gate/future-version language must not remain active where CUTOVER already happened.
- No active legacy owner claims current Module Version ownership.

B. Current status / roadmap:
- CURRENT_STATUS must reflect GOV72 terminal completion, not exact-CI-pending.
- ROADMAP/next-gate language must reflect current Job2/G gate truth.
- No old GOV69/GOV70/GOV71/GOV72 pending wording remains in active authority.

C. README / recovery navigation:
- Start Here must be sufficient and one-directional.
- Authority Map must include every active top-level authority needed after CUTOVER, without duplicate ownership.
- Folder Map must describe current MODEL/modules state, not "future" state.
- Local Tooling wording must match current WORKSPACE_POLICY interruption semantics.
- No README wording should re-authorize migration-gate behavior now that CUTOVER is complete.

D. AGENTS / WORKSPACE_POLICY:
- No conflict on read order, authority routing, execution lifecycle, interruption semantics, backup, Rule Audit, cleanup, 2026 holdout, main/gpt-dispatch split, or Candidate/Validation workflow.
- Any duplicated detailed rule must have one clear owner and other files point to it.

E. MODEL navigation and ownership:
- Each MODULE_VERSION.json should be self-contained enough for current-state identity while relying on canonical DATA for mutable provenance/trust facts.
- Snapshot provenance pointers must not be circular or point to a legacy file as current owner.
- Job1 freeze / Job2 contracts / TW-G detailed contract must be pins/detail only, not competing Version owners.
- No stale "canonical owner: THIS_FILE" or similar owner wording contradicts CUTOVER.

F. DATA / CODE / tools / SKILLS / tests / CI:
- no duplicate data registry/manifests with unclear precedence;
- no tool that can rebuild/overwrite canonical truth through an obsolete path;
- no research runner under tools or operational tool under CODE without justified role;
- no skill copying model/data truth instead of HOW;
- no orphan validators/tests/CI checks for retired migration-gate behavior;
- no missing test/CI wiring for CUTOVER invariants;
- no stale path names or old architecture owner terminology.

G. RESULTS/HISTORY/docs:
- completed evidence/history must not act as active authority;
- dated plans/docs must be clearly non-authoritative;
- backups/history must not be normal recovery dependencies;
- no current signpost should route through cold RESULTS/HISTORY when a canonical owner exists, except for exact evidence-on-demand.

known_seed_findings_to_verify_not_assume:
These are suspected residues; verify them and repair only if confirmed:
- README currently appears to say a voluntary recoverable time/session boundary may use INTERRUPTED, potentially conflicting with the stricter WORKSPACE_POLICY rule.
- README MODEL folder description appears to say "future functional Module Version snapshots" despite completed CUTOVER.
- CENTRAL/CURRENT_STATUS appears to retain GOV72 exact-remote-CI-pending wording although control-plane terminal ACK is complete.
- MODEL/ARCHITECTURE.md may contain pre-CUTOVER/old-job wording such as migration-gate section naming or "Job 0 must recover..." that should be classified as current rule vs stale historical residue.
Do not treat these as findings without checking the exact current files.

navigation_graph:
Create a compact navigation/authority graph in the canonical audit result:
- Source signpost
- Destination
- Relation: owns | points_to | evidence_for | history_only | procedure_for | composes
- Direction valid? yes/no
- Current? yes/no
- Issue/disposition
The graph should focus on active/recovery-relevant routes, not every incidental hyperlink.
Explicitly detect cycles among active authority/recovery routes. Benign evidence backlinks may exist only if clearly non-authoritative and must not create ownership ambiguity.

repair_policy:
- SCAN -> CLASSIFY -> BACKUP before governance/authority/file-architecture repair -> REPAIR -> RE-SCAN.
- Safe, non-destructive, unambiguous governance/navigation/reference repairs are authorized.
- Do not change strategy/model parameters, research conclusions, Candidate/Freeze content, DATA trust/PIT classifications, Job2 G state, or 2026 holdout.
- Do not create new registries/authority layers/navigation registries merely to solve routing.
- Prefer one canonical owner + concise pointers.
- Do not broadly delete/move historical evidence or cleanup folders for neatness. If a move/delete/cleanup requires explicit approval, report it as User Decision Required with exact path and rationale.
- Small textual/current-pointer repairs and clearly necessary responsibility-map fixes are authorized after backup.

interruption_rule:
Follow current WORKSPACE_POLICY strictly. No voluntary INTERRUPTED for phase completion, backup, checkpoint, long duration, or context conservation. Continue through scan/backup/repair/re-scan/tests/push. Planned voluntary INTERRUPTED is allowed only for genuine external exact-SHA CI wait.

required_machine_checks:
- tools/repository_ownership_audit.py
- tools/model_version_audit.py --repo . --mode governance
- tools/model_version_audit.py --repo . --mode cutover
- tools/model_reference_audit.py --repo . --profile candidate
- module dependency checks for all current Module Version snapshots
- tools/foundation_integrity_audit.py if present/applicable
- focused tests for any repaired rule/tool/navigation guard
- full compatible governance test suite
- git diff --check
- active-path search for retired authority names / migration-gate wording / stale pending statuses
- verify all LATEST snapshot paths exist
- verify all active README/CURRENT_STATUS/ROADMAP authority pointers exist
- verify gpt-dispatch write scope remains control-plane only.

report:
Create:
RESULTS/GOV73R_POST_CUTOVER_RULE_NAVIGATION_AUDIT_20260919.md

Report must include:
- executive summary and PASS/NG;
- top-level/folder inventory summary;
- responsibility matrix for CENTRAL/MODEL/DATA/CODE/tools/SKILLS/RESULTS/HISTORY/docs/tests/.github;
- navigation/authority graph;
- all stale settings/defaults found;
- all semantic/logical conflicts;
- all wrong-location/questionable placement findings;
- all duplicate/redundant/stacked governance layers;
- all responsibility overlaps/unclear boundaries;
- all navigation/signpost findings including wrong/incomplete/non-one-way/circular/dead/redundant routes;
- safe repairs applied;
- cleanup/user decisions required;
- explicit confirmation of post-CUTOVER owner direction;
- mandatory Rule Audit counts plus:
  Navigation/Signpost Violations
- Total Unresolved and Status.

PASS only if Total Unresolved = 0. Do not hide unresolved navigation ambiguity as a harmless note.

current_status_sync:
Synchronize CENTRAL/CURRENT_STATUS.md if stale:
- GOV72 COMPLETE/CUTOVER accepted and exact remote CI passed;
- current mainline remains JOB2 with G gate blocked;
- current next gate accurately points to the next authorized Job2 step;
- no stale governance pending language.

terminal_gate:
- Backup required before governance/navigation mutation.
- Push final accepted main changes.
- exact final main SHA governance.yml SUCCESS required before terminal ACK.
- no main mutation after exact-SHA remote green.

completion:
GOV73R_POST_CUTOVER_RULE_NAVIGATION_AUDIT_COMPLETE
GOV73R_POST_CUTOVER_RULE_NAVIGATION_AUDIT_BLOCKED
GOV73R_POST_CUTOVER_RULE_NAVIGATION_AUDIT_FAILED
