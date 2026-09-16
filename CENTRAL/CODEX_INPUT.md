status: COMPLETE
task_id: GOV-JOB2-MAINLINE-AUTHORIZATION-SYNC-20260916
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f758e5a9d7c2f118cb10f471f0afeda0e62028d0
dispatch_parent_commit: 9e6769b7916c1cc64b8653e10e4e3eb3dfdd9ac7
mainline_job: JOB1
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV-JOB2-AUTH-SYNC

use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

authority:
- current explicit user instruction authorizing Job2 transition
- AGENTS.md
- CENTRAL/ROADMAP.md
- CENTRAL/CURRENT_STATUS.md
- CENTRAL/MAINLINE_AUTHORIZATION.json
- CENTRAL/WORKSPACE_POLICY.md

objective:
Synchronize canonical mainline authorization with the user's already-explicit Job2 transition decision so JOB83R can be safely re-armed.

required_delta:
1. Before mutation, use the backup skill for every canonical authority file changed by this governance patch.
2. Update CENTRAL/MAINLINE_AUTHORIZATION.json to exactly represent:
   - mainline_job = JOB2
   - job2_authorized = true
   - uses_2026_outcomes = false
   - authority text must cite the explicit user-approved Job1 -> Job2 transition, without weakening any later Job2 gates.
3. Update CENTRAL/CURRENT_STATUS.md only as needed to remove the stale claim that Job2 is unauthorized / user stacking direction is still pending. Keep it transitional and accurate:
   - Job1 research has been accepted by the user as complete, but formal canonical freeze remains pending JOB83R.
   - Job2 transition is authorized.
   - JOB83R remains the next execution gate for formal Job1 freeze + Job2 ownership/TW-G entry-gate audit.
   - Do not claim JOB83R work, TW-G gate classification, Job2 stacking contract, allocation, sizing, or NAV is complete.
4. Run the scoped rule-audit and workspace-hygiene checks required for the changed authority surface. Total unresolved governance conflicts must be 0 before terminal success.
5. Publish a compact governance result/checkpoint and terminal status. Report the resulting main commit SHA so gpt-dispatch can re-arm JOB83R against that exact base.

boundaries:
- This is authorization synchronization only; do not execute JOB83R substance in this task.
- Do not change Monster50 or Rapid20 selector/tier/entry/exit/accounting contracts.
- Do not change TW-G formulas, thresholds, source/PIT state, Crash, Recovery, Allocation/M, Sizing, or Portfolio/NAV.
- Do not open or inspect 2026 strategy outcomes.
- Do not create or dispatch any agent/subagent/worker.
- Do not perform cleanup/archive campaigns or release promotion.
- Preserve main as canonical project truth and gpt-dispatch as control plane.

next_gate_after_success:
- Re-arm JOB83R-JOB1-FREEZE-AND-JOB2-ENTRY-GATE-20260916 on gpt-dispatch using the new terminal main HEAD and mainline_job JOB2.

terminal_recommendation_exactly:
- GOV_JOB2_MAINLINE_AUTHORIZATION_SYNC_COMPLETE

completion: GOV_JOB2_MAINLINE_AUTHORIZATION_SYNC_COMPLETE | GOV_JOB2_MAINLINE_AUTHORIZATION_SYNC_BLOCKED | GOV_JOB2_MAINLINE_AUTHORIZATION_SYNC_FAILED