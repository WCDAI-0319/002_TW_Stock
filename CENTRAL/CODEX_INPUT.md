status: READY
task_id: GOV-STRUCTURAL-CLEANUP-20260911-40
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 27f4ab68ca8d38c20e9100ad82b7ab456b88947c
dispatch_parent_commit: 4756f020e3140260e24a28d10db603c5f392f8b6
ingress: DATA/Download/GPT_HANDOFF_20260911_STRUCTURAL_CLEANUP/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_STRUCTURAL_CLEANUP_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: user-approved structural cleanup + current README/WORKSPACE_POLICY + Job39 terminal finalizer.
target: one consolidated structural cleanup covering stale branch retirement, DATA normalization, runtime relocation, docs archival, dead-tool audit, and reference repair.
delta: preserve unique evidence before deletion; converge active DATA to raw/cleaned/derived plus catalog/manifest semantics; move historical REQUESTS/evidence/docs into HISTORY; move runtime from .codex-watcher to tools/.runtime/codex; retire all safe non-main/non-gpt-dispatch branches; reconcile governance status and tests.
boundaries: no strategy/model/research truth changes; no Job37 re-arm or source review; no 2026, Job2, allocation, sizing, NAV, optimization, performance, or release; preserve Job34 raw cache and Job37 FREE_ONLY HOLD; never commit large local raw bytes.
completion: GOV_STRUCTURAL_CLEANUP_COMPLETE | GOV_STRUCTURAL_CLEANUP_BLOCKED
