# Governance Semantic Cleanup

Task: `GOV-GOVERNANCE-SEMANTIC-CLEANUP-20260911-36`

## Goal
Close the residual governance contradictions left after Job35. This is a small cleanup, not a workflow redesign.

## Required changes
1. `SKILLS/backup/SKILL.md`: Backup owns only scoped snapshot, manifest, rollback note, and backup index. Remove post-change architecture/stale-pointer/duplicate-authority/dead-reference scanning; those belong to Rule Audit.
2. `SKILLS/rule_audit/SKILL.md`: make Rule Audit the sole owner of governance/workflow/authority/ownership conflicts. Remove stale main-side control/`DATA/Download` wording. Active controls, ingress, and temporary artifacts exist only on `gpt-dispatch`. Main-side instances are violations.
3. Slim Rule Audit report categories to: `Authority Conflicts`, `Ownership Conflicts`, `Workflow/Guard Conflicts`, `Stale/Legacy`, `Missing/Wrong-location`, `User Decisions`, `Repairs Applied`, `Total Unresolved`, `Status`. Do not retain the old overlapping 14-category taxonomy.
4. `SKILLS/workspace-hygiene/SKILL.md`: restrict to git/worktree status, untracked/ignored files, oversized/generated artifacts, and checkpoint cleanliness. Remove governance ownership, stale-rule, stale-HANDOFF, and wrong-authority judgments; hand those to Rule Audit.
5. Add/extend deterministic machine checks so a governance PASS is supported by explicit zero counts for: `backup_overlap_with_rule_audit`, `workspace_hygiene_overlap_with_rule_audit`, `main_control_files`, `main_temporary_lane`, `main_download_lane`, `watcher_refs`, `ancestry_requirements`, `stale_control_plane_refs`.
6. Machine checks must inspect current active authority/tooling/skills semantics, not historical backups/results as current rules. Historical evidence may contain old wording without failing unless presented as active authority.
7. Reconcile README/AGENTS/WORKSPACE_POLICY/tools/tests only if required by these exact semantic changes. Prefer deletion/shortening; do not add new guards.
8. Re-run focused governance tests, full tests, deterministic ownership/semantic checks, and `git diff --check`. Final Rule Audit must be backed by the machine checks and `Total Unresolved = 0`.

## Dispatch-lane consistency
`gpt-dispatch/TEMPORARY/MANIFEST.csv` still uses the pre-Job35 header. During terminal ACK/dispatch maintenance, migrate it to the policy schema `task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status`, preserving existing rows and lineage. This is dispatch-lane metadata only; do not recreate `main/TEMPORARY`.

## Boundaries
Governance/skills/tooling only. Preserve Job34 TW-G 29-materialized/40-pending checkpoint, Monster50, Rapid20, all model/data/research truth, Performance vs Profit Sum separation, 2026 holdout, and Job2 gate. No strategy/model changes.

## Completion
Return `GOV_GOVERNANCE_SEMANTIC_CLEANUP_COMPLETE` only when all eight machine checks are zero, focused/full tests pass, final Rule Audit has evidence-backed `Total Unresolved = 0`, and no duplicate governance responsibility remains. Otherwise return `GOV_GOVERNANCE_SEMANTIC_CLEANUP_BLOCKED` with committed blocker evidence.
