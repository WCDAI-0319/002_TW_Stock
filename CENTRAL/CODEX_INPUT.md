status: BLOCKED
task_id: GOV-STRUCTURAL-CLEANUP-20260911-40
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: e645211d6ff49fbef4589baabcf2d15457bba3c9
dispatch_parent_commit: c33a71dc91b5f50ca162d53427eb576b0de62725
rearm_reason: Same Job40 resumes from committed partial checkpoint e645211d; prior stop was caused by its own uncommitted backup/branch-retirement outputs, now preserved on main.
ingress: DATA/Download/GPT_HANDOFF_20260911_STRUCTURAL_CLEANUP/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/cleanup-research-artifacts/SKILL.md, SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_STRUCTURAL_CLEANUP_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: original Job40 scope + committed Job40 checkpoint e645211d + verified live DATA/evidence dependency.
target: finish the same Job40 from the durable checkpoint without repeating completed backup/branch-retirement work.
delta: treat committed backup/branch-retirement records as completed progress; migrate DATA/evidence safely with reference repair; finish REQUESTS/runtime/docs/tools cleanup; remove stray __do_not_create__; verify and finalize remotely.
boundaries: no strategy/model/research-truth changes; no Job37 re-arm/source review; no 2026, Job2, allocation, sizing, NAV, optimization, performance, or release; preserve Job34 raw cache and Job37 FREE_ONLY HOLD; never commit large raw bytes.
completion: GOV_STRUCTURAL_CLEANUP_COMPLETE | GOV_STRUCTURAL_CLEANUP_BLOCKED
