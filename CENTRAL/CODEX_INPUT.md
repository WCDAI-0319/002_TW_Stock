status: COMPLETE
task_id: GOV-READY-PREFLIGHT-MUTATION-BARRIER-20260911-38
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c4a5a540ee3fac26efc9cfea1d6be3f761b2e17d
dispatch_parent_commit: 82edff2cfcc898db6665beb49c64182b76c48ca6
ingress: DATA/Download/GPT_HANDOFF_20260911_READY_PREFLIGHT_BARRIER/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_READY_PREFLIGHT_MUTATION_BARRIER_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: Job36 governance + current do_job preflight/AGENTS/WORKSPACE_POLICY/tests + Job37 stale incident.
target: enforce a hard preflight-first mutation barrier so a READY dispatch cannot be invalidated by executor repairs or commits before preflight succeeds.
delta: make do-job preflight the absolute first execution gate; before EXECUTE allow only read/fetch/ff-pull/ignored runtime-copy actions, forbid tracked writes/backup/cleanup/auto-repair/commit; STOP states must remain read-only; add regression tests proving stale/dirty preflight leaves tracked state unchanged. Supersede the stale Job37 transaction only; preserve it for re-arm after this governance fix.
boundaries: governance/tooling/tests only; no TW-G/Monster50/Rapid20 research or data changes, no 2026, Job2, allocation, sizing, NAV, optimization, release; do not add watcher/ancestry complexity.
completion: GOV_READY_PREFLIGHT_MUTATION_BARRIER_COMPLETE | GOV_READY_PREFLIGHT_MUTATION_BARRIER_BLOCKED
