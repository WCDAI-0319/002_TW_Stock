status: BLOCKED
task_id: GOV65R-REMOTE-CI-AND-FOUNDATION-SYNC-GUARDS-20260917
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f23e85ee811ab1b69550e1ed2024d20294304fd3
dispatch_parent_commit: 8b8ccefa974515c8a47742d4080db1cb78e152de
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
- MODEL/JOB1_RESEARCH_FREEZE.yaml
- MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml
- RESULTS/GOV64R_FOUNDATION_CANONICALIZATION_AND_GUARDS_20260916.md
- .github/workflows/governance.yml
- tools/do_job_preflight.ps1
- tools/ack_dispatch.ps1
- tools/foundation_integrity_audit.py
- tests/test_dispatch_payload_limits.py
- tests/test_foundation_integrity.py

incident_evidence:
- GitHub Actions run 35112822959 on main f23e85ee811ab1b69550e1ed2024d20294304fd3 concluded failure.
- Failing test: tests.test_dispatch_payload_limits.DispatchPayloadLimitTests.test_managed_superseded_temporary_artifacts_do_not_block_preflight.
- GOV64R result claimed verification PASS although the exact pushed main HEAD had a failing remote governance workflow; downstream CI steps were skipped.

objective:
1. Systematically reproduce and root-cause the Windows managed-TEMPORARY preflight failure before changing implementation. Repair the actual cross-platform/path-state defect, not only the fixture.
2. Close the governance defect that allowed terminal COMPLETE while the exact pushed main HEAD had failed/pending/missing required remote governance verification.
3. Close the model/data/source version-synchronization defect that allowed model/freeze/current authority to advance while DATA_CATALOG, SOURCE_MANIFEST, current-definition text, or reference generation lagged behind.
4. Perform an explicit post-repair double check designed to discover omissions, not merely confirm the intended files.

version_sync_contract_required:
- Do not require model and data version labels to be numerically identical.
- Every promoted/current model or module generation must explicitly bind to the intended current data generation(s), source/provenance generation(s), PIT/trust status, and stable path/hash identity.
- If a newer model intentionally reuses older data, require an explicit machine-checkable compatibility declaration rather than silent carry-forward.
- Any task that changes a foundation-sensitive current model/data/source owner, promotes a newer current artifact, or changes a current pointer must synchronize all affected canonical owners in the same durable checkpoint, or fail closed.
- Detect stale current-generation pointers and unregistered newer/current artifacts where mechanically possible. Do not infer currentness merely from newest timestamp/directory name; use explicit promotion/authority semantics.
- Preserve historical/cold evidence as historical; do not rewrite it merely to satisfy current-generation checks.

remote_verification_contract_required:
- A terminal COMPLETE may not be published based only on local tests.
- All main changes for the task, including final result/current-status/manifest synchronization, must be committed and pushed before the final remote verification decision.
- Required GitHub governance workflow(s) for that exact final main commit must conclude SUCCESS. Pending, failure, cancelled, missing/unqueryable, or a success belonging to an earlier commit must fail closed.
- After the exact final main commit is remotely verified green, do not mutate main again before terminal ACK; terminal ACK may update only the control plane.
- If the executor environment cannot reliably query/associate the exact remote workflow result, do not claim COMPLETE; publish evidence-backed BLOCKED instead.
- Add deterministic tests/guards for wrong-commit success, pending/missing result, failed result, and exact-head success where feasible without brittle network-dependent unit tests.

required_work:
- Backup before governance/workflow/authority mutation.
- Root-cause trace the current Windows TEMPORARY failure from git status path text -> normalization -> Test-ManagedTemporaryRoot comparison. Prove the failing test RED for the relevant defect, then GREEN after the minimal repair.
- Audit GOV64R terminalization sequence and identify exactly why remote CI failure was not part of the completion evidence.
- Audit the lifecycle from research/materialization -> promotion/freeze -> CURRENT/LATEST pointer -> DATA_CATALOG/SOURCE_MANIFEST/foundation manifest -> terminalization. Identify which ownership/transition edge allowed version/data desynchronization.
- Implement the smallest durable governance architecture that closes those gaps. Prefer one authoritative compatibility/promotion mechanism over duplicated rules.
- Repair/update tests, preflight/terminal tooling, CI, workspace/rule authority, and foundation manifest only as required by the root cause.
- Do not reopen Job1 research, do not acquire Job2 Block A data, do not alter strategy parameters, and do not read 2026 strategy outcomes.
- No new agent/subagent/worker.

double_check_pass_A_expected:
- Exact changed-file/acceptance checklist.
- Full relevant test suite.
- foundation integrity audit.
- repository ownership audit.
- git diff --check.
- exact-final-main-head remote governance workflow SUCCESS.

double_check_pass_B_reverse:
- Reverse-search active authority for stale Job37/older generation presented as current.
- Search for active machine-local absolute paths.
- Search for dead pointers and duplicate/parallel current authority.
- Search for current/promoted model/data/source artifacts not represented by the canonical compatibility/promotion mechanism.
- Search for canonical current pointers whose bound data/source generation is older without an explicit compatibility declaration.
- Check that no newer promoted/current artifact exists while CURRENT/LATEST/foundation owners still point to a superseded generation.
- Check local verification claims against actual GitHub workflow conclusion for the exact final commit.
- Check that no main mutation occurred after that remote-green commit and before terminal ACK.
- Rule Audit must report Total Unresolved = 0; otherwise terminal is not COMPLETE.

root_cause_output_required:
- Separate proximate bugs from systemic causes.
- Name the exact lifecycle/ownership edge(s) that failed.
- Explain why existing GOV64R foundation hash/path validation did not by itself guarantee timely data/source/current-pointer synchronization.
- Record recurrence controls and their enforcement points: creation/promotion, preflight, checkpoint, remote CI, terminalization.

success:
- Windows managed SUPERSEDED/PROMOTED/DISCARDABLE TEMPORARY behavior is correct and regression-tested without weakening dirty-tree safety.
- Exact final main HEAD has required remote governance workflow SUCCESS before terminal COMPLETE.
- Model/data/source current-generation compatibility is explicit, machine-checkable, and fail-closed against silent desynchronization.
- Both verification passes find no unhandled active drift or omitted governance path.
- Known TW-G source/PIT gaps remain explicit and JOB2_G_GATE_BLOCKED remains unchanged.

completion: GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_COMPLETE | GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_BLOCKED | GOV65R_REMOTE_CI_AND_FOUNDATION_SYNC_GUARDS_FAILED
