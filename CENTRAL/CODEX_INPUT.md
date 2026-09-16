status: COMPLETE
task_id: GOV64R-FOUNDATION-CANONICALIZATION-AND-GUARDS-20260916
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f7a863bcfc54763f63d0765acae1803a5d8c7cbc
dispatch_parent_commit: 4853944522e602ffa7b1f50c9e59c99536df20ca
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV64R

required_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- README.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/ROADMAP.md
- CENTRAL/WORKSPACE_POLICY.md
- MODEL/JOB1_RESEARCH_FREEZE.yaml
- MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml
- MODEL/LATEST_MODEL.md
- MODEL/MODULE_CONTRACTS.md
- DATA/DATA_CATALOG.md
- DATA/SOURCE_MANIFEST.md
- DATA/PROJECT_DATA_TRUST_POLICY.md
- DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv
- RESULTS/JOB83R_JOB1_FREEZE_AND_JOB2_ENTRY_GATE_20260916.md

objective:
- Canonicalize active model/reference-data authority so Job1 freeze, Job2 ownership, and TW-G3/JOB83R data generation are consistently represented.
- Preserve historical result artifacts; do not rewrite cold evidence merely to remove historical absolute paths.
- Create one active foundation reference manifest that maps current model/reference dependencies to repo-relative tracked artifacts or explicit external immutable references with hash/provenance and reconstruction status.
- Remove stale current-generation wording from active model/data authority files, including older Job37/TW-G counts and reopened Job1 research language.
- Add fail-closed foundation-integrity validation for missing canonical pointers, stale foundation generation, absolute local paths in active authority/reference manifests, and required frozen-artifact hash mismatches.
- Integrate the validator into preflight and terminal COMPLETE acknowledgement so future jobs cannot start or complete on a drifted foundation.
- Perform two verification passes: expected-file checklist and independent reverse search for stale-generation markers, active absolute paths, dead pointers, duplicate authority, and unregistered current artifacts.
- Produce root-cause analysis and prevention record.

scope:
- Active authority/index files only plus the new canonical foundation manifest, validator, tests, backup, result, and workflow hook changes.
- Historical derived job artifacts remain immutable evidence unless a canonical pointer itself is wrong.
- No model parameter research, no Job2 Block A source acquisition, no allocation/NAV, no 2026 strategy outcomes, no new agent/subagent/worker.

success:
- Current model and reference-data chain is unambiguous and fail-closed.
- Any non-repo-contained dependency is explicitly classified EXTERNAL_HASHED_NOT_REPO_CONTAINED rather than implied present.
- Double-check reports no unhandled active drift; known external/PIT gaps remain explicit blockers rather than false completeness.
- Root cause is tied to a concrete workflow gap and closed with an enforceable guard.

completion: GOV64R_FOUNDATION_CANONICALIZATION_AND_GUARDS_COMPLETE | GOV64R_FOUNDATION_CANONICALIZATION_AND_GUARDS_BLOCKED | GOV64R_FOUNDATION_CANONICALIZATION_AND_GUARDS_FAILED
