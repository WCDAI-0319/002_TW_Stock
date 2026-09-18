status: COMPLETE
task_id: GOV74R-TERMINAL-WORKFLOW-RELIABILITY-FIX-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c59cea840e61275a9c3a3ed5d0b79c8882065491
dispatch_parent_commit: 242d98bc2c7f48d89cd3a9c5d9e82b982d3d36f8
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV74R

required_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md

objective:
Fix the two terminal workflow defects exposed by JOB2A2 before JOB2A3 starts. Governance/tooling only; do not change model/data/research truth.

confirmed_defects:
1. Terminal evidence can reach main/remote CI before the exact task-id/status evidence contract is validated, causing a green exact-SHA workflow to become unusable when terminal evidence validation later fails.
2. tools/remote_governance_verification.py accepts only GITHUB_TOKEN/GH_TOKEN, causing REMOTE_AUTH_UNAVAILABLE even when Git can already authenticate to the private repository through the configured credential helper.

required_changes:
1. Establish one fail-closed pre-push terminal-evidence validation path. Before the final main push intended for terminal CI, validate that the selected committed/intended evidence contains the exact full task_id and required terminal status, and validate terminal CURRENT_STATUS token requirements where applicable.
2. Make the terminal flow ordering explicit and enforced:
   local terminal evidence/current-status validation -> final evidence commit/push -> exact-SHA governance.yml verification -> control-plane ACK.
   Do not allow remote-green verification to be treated as terminal evidence if a later local evidence check can still fail.
3. Update remote_governance_verification.py authentication discovery:
   - prefer GITHUB_TOKEN/GH_TOKEN;
   - otherwise use the configured Git credential helper for https://github.com when available;
   - never print/store/commit credential material;
   - fail closed if no credential can be resolved.
4. Keep exact-SHA rule unchanged: no main mutation after the successful remote-green check used for ACK.
5. Add/adjust focused tests reproducing both JOB2A2 failures and proving the corrected ordering/auth fallback.
6. Update only the minimal workflow authority/tooling/docs needed so future executors follow the corrected path.
7. Do not start or modify JOB2A3 trust reconciliation in this job.

guardrails:
- No model/data/trust/source/research changes.
- No 2026 outcomes.
- No agents/subagents/workers.
- No weakening of exact-SHA governance SUCCESS requirement.
- No credential values in logs, results, commits, tests, or terminal notes.
- Preserve main = canonical truth and gpt-dispatch = control plane.

verification:
- focused terminal lifecycle tests;
- credential-resolution tests with mocked helper output and no secret leakage;
- existing executor lifecycle tests;
- repository ownership audit;
- rule audit;
- git diff --check;
- workspace hygiene;
- exact final main SHA governance.yml SUCCESS before terminal ACK.

output:
RESULTS/GOV74R_TERMINAL_WORKFLOW_RELIABILITY_FIX_20260919.md

completion:
GOV74R_TERMINAL_WORKFLOW_RELIABILITY_FIX_COMPLETE
GOV74R_TERMINAL_WORKFLOW_RELIABILITY_FIX_BLOCKED
GOV74R_TERMINAL_WORKFLOW_RELIABILITY_FIX_FAILED

interruption_rule:
Continue through diagnosis, tests, fix, verification, commit/push, exact-SHA remote CI and terminal ACK. Do not stop for checkpoint/context conservation. Only genuine external dependency, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
