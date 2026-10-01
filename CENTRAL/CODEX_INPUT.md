status: COMPLETE
task_id: GOV-BOUNDED-AUTO-RETRY-ROOTCAUSE-20261001
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: db7a66de0de5116eef1da47def23b4403773bd04
dispatch_parent_commit: 69494a273111dd8c12fe99beb00c0c5bd54a854f
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVRETRYBUDGET2
ingress: DATA/Download/GOV-BOUNDED-AUTO-RETRY-ROOTCAUSE-20261001.md
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: governance_repair complexity; advisory only
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md

# Bounded automatic retry by work/root-cause/path

authority:
The user explicitly authorizes this one governance repair. For the same work unit, same normalized failure/root cause, and same retry path, allow at most two automatic retries after the initial failure. After retry #2 fails, retry #3 on that same path is forbidden. The user also explicitly authorizes SOL_HIGH as sufficient to bootstrap and execute this repair; an XHigh recommendation is not an execution-permission gate.

target:
Implement the attached ingress exactly. Make the retry budget durable across Continue/resume/restart and shared across equivalent executor/supervisor/work-unit callers. After exhaustion, either use a genuinely different already-authorized in-envelope path or report an evidence-backed blocker containing cause, all attempts/results, and available options. Prevent cosmetic relabeling, wrapper changes, agent/thread changes, or A->B->A cycling from resetting an exhausted same-root path. Also simplify automatic runtime routing so SOL_XHIGH is a recommendation/automatic escalation rather than a user/preflight gate, and perform the bounded adjacent single-owner governance audit defined in ingress.

boundaries:
Governance only. No research/model/baseline/KPI/G/holdings/2026/Freeze/production/Job transition change. Do not create a new generic orchestration framework or follow-on governance READY. Jev is advisory only and cannot bypass the deterministic retry ceiling. A materially changed root cause, genuinely different mechanism/path, new causal evidence/input, or explicit user reopen may establish a new retry tuple.

completion:
Update canonical policy plus the smallest necessary machine projection/runtime guard and focused tests. Verify initial + two retries allowed; third same-path retry rejected; persistence across resume/restart; no alias/rename bypass; A->B->A exhaustion persistence; lawful new-root/new-path progress; complete blocker reporting; SOL_HIGH execution is not rejected solely because governance_repair recommends XHigh; policy -> projection -> runtime has no conflicting manually maintained duplicate owner in the touched chain; relevant existing regression suites; exactly one independent terminal review; exact-main CI and matching COMPLETE ACK. Preserve Job4.5/V4 and all protected research boundaries.

recovery:
Use incremental read and exact current authority. This dispatch-level SOL_HIGH selection is an explicit user-authorized bootstrap override for this task and must not be rejected merely because the current policy floor recommends SOL_XHIGH. If a genuine reserved user decision is encountered, report it without broadening scope. Critical defects in this retry/runtime-routing guard may be repaired within the same task; noncritical or unrelated duplication/hardening/capability findings remain BACKLOG/EVIDENCE_ONLY and do not spawn another governance task.
