status: COMPLETE
task_id: GOV-TERMINAL-FINALIZE-KNOWN-BLOCKER-20260911-39
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 31e1e369f39fc42064518a42a960a32abc0ce2ca
dispatch_parent_commit: d921d01a351e1b82143f55ad700f893563bdaaea
ingress: DATA/Download/GPT_HANDOFF_20260911_TERMINAL_FINALIZE/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_TERMINAL_FINALIZE_KNOWN_BLOCKER_FEASIBILITY_20260911.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: Job38 governance + current do_job_preflight/ack_dispatch + Job37 non-durable BLOCKED incident + explicit FREE_ONLY user policy.
target: make COMPLETE/BLOCKED impossible to present before durable main evidence, main push, dispatch ACK push, and remote verification; remember only confirmed exact-task blockers cheaply.
delta: add one deterministic terminal finalizer; require durable evidence for both terminal states; return NOT_TERMINAL on any finalize/push/ACK/remote-verify failure; add a tiny machine-readable exact-task known-blocker registry checked by preflight; mark current Job37 READY superseded/held for FREE_ONLY source review, not research BLOCKED.
boundaries: governance/tooling/tests only; no TW-G research, source replacement, model changes, 2026, Job2, allocation, sizing, NAV, optimization or release; no large source matrix or per-job verbose metadata.
completion: GOV_TERMINAL_FINALIZE_KNOWN_BLOCKER_COMPLETE | GOV_TERMINAL_FINALIZE_KNOWN_BLOCKER_BLOCKED
