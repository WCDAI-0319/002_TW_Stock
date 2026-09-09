status: READY
watcher_execution: MANUAL
task_id: DATA_DOWNLOAD_CONSUMED_MIGRATION_20260909
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Input — Normalize Consumed DATA/Download

User authorizes this data-ingress cleanup only. Do not start Job 1/2.

Task:
1. Read `DATA/DATA_CATALOG.md`, `DATA/SOURCE_MANIFEST.md`, `CENTRAL/WORKSPACE_POLICY.md`, then audit `DATA/Download/` only for items already consumed/accepted by current work.
2. For each consumed+accepted item, PHYSICALLY MOVE it out of `DATA/Download/` into the correct existing canonical `DATA/...` location. Do not invent a parallel folder architecture.
3. Preserve hash/provenance/PIT/evidence-grade/source-origin; update `DATA_CATALOG` and `SOURCE_MANIFEST` where needed.
4. Update all live references from the old Download path to the canonical path.
5. Verify canonical content/hash and references. Only after verification, delete the old Download staging copy. Leave unused/unverified Download items untouched.
6. Keep the existing rule that `DATA/Download/**` is ignored/local staging for future ingress.
7. Do not change model logic, Job 1 parameters/results, or 2026 strategy data.
8. Follow backup policy for affected governance/file-architecture changes.
9. Run `rule_audit` on affected rules/references, fix conflicts if any, then normal `check and push`.
10. Finish by setting this dispatch/job state non-executable and stop.

Final report: moved items, old->new mapping, deleted staging copies, catalog/manifest/reference updates, verification, rule_audit, commit SHA.
