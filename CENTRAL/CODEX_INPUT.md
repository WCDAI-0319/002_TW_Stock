status: READY
task_id: GOV-STRUCTURAL-CLEANUP-20260911-40
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 27f4ab68ca8d38c20e9100ad82b7ab456b88947c
dispatch_parent_commit: 508c690aae10efe4fc73b728c1cc5f27b50b884b
rearm_reason: Same Job40 residual closure after branch retirement; prior run stopped because DATA/evidence remains a live TW-G foundation input.
ingress: DATA/Download/GPT_HANDOFF_20260911_STRUCTURAL_CLEANUP/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_STRUCTURAL_CLEANUP_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: original Job40 scope + verified residual dependency in CODE/tw_g/run_historical_foundation.py + prior remote branch retirement.
target: finish the same Job40 by migrating live DATA/evidence safely, closing remaining structural cleanup, and reaching remote terminal state.
delta: move DATA/evidence/tw_g_gpt_handoff_20260910 to HISTORY/ingress with byte/hash-preserving reference repair; validate TW-G path/hash behavior; finish REQUESTS/runtime/docs/tools cleanup; remove stray __do_not_create__; finalize remotely.
boundaries: no strategy/model/research-truth changes; no Job37 re-arm/source review; no 2026, Job2, allocation, sizing, NAV, optimization, performance, or release; preserve Job34 raw cache and Job37 FREE_ONLY HOLD; never commit large raw bytes.
completion: GOV_STRUCTURAL_CLEANUP_COMPLETE | GOV_STRUCTURAL_CLEANUP_BLOCKED
