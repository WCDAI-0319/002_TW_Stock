status: READY
task_id: GOV-ROADMAP-JOB45-BENCHMARK-CAPTURE-REPHASE-20260927
task_class: architecture_review
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: b14955b51254336d09dacebf4dccc9b0b5d230c8
dispatch_parent_commit: 474fbaedb3a43efe66a95c474a94b9e41eee1fa2
mainline_job: JOB3
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: TASK
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVJOB45
ingress: DATA/Download/GOV_ROADMAP_JOB45_BENCHMARK_CAPTURE_REPHASE_20260927.md

runtime_recommendation:
gpt_coordinator_model_class: Sol
gpt_reasoning_level: high
codex_execution_profile: Sol/high for roadmap semantics, authority synchronization, and benchmark-capture architecture interaction
mechanical_downgrade_allowed: Luna for exact stale-pointer scans, hash checks, fixtures, and repetitive tests only
jev_checkpoints: TASK_START_CONTEXT, INTERACTION_REVIEW, TERMINAL_UNRESOLVED_RISK, NEXT_RUNTIME_RECOMMENDATION
escalation_condition: conflicting roadmap ownership, Job4/Job4.5 boundary ambiguity, unexpected stale authority, failed governance test, or any temptation to alter completed Job3 evidence
rationale: this task changes cross-job ownership and Freeze prerequisites and must preserve causal separation between architecture and execution optimization

objective:
Apply the user-authorized roadmap rephase exactly as defined in the ingress: remove Job3.5, move its full execution/Add-Reduce scope to Job4.5 after Job4, redefine Job4 as pre-execution alpha/exposure integration and robustness, and make residual 2019/2024/2025 benchmark-capture attribution a mandatory Job4 block.

authority:
The ingress is the detailed authorized delta. Current Job3 remains COMPLETE at JOB3FBM. Preserve completed Job3 evidence and all Job1/Job2 frozen history. This governance task does not itself authorize execution of Job4 or Job4.5.

boundaries:
No Job4 or Job4.5 execution in this transaction. No Freeze/promotion. No 2026 outcomes. No quarantine/archive deletion. Do not use calendar-year identity as a live feature. Do not silently retain stale Job3.5 ownership wording.

completion:
Synchronize roadmap/architecture/authority owners and affected tests; verify no stale active Job3.5 semantics remain; preserve JOB3FBM as the current user gate; run required governance validations; finalize through the legal terminal path; require exact pushed-SHA governance CI success; ACK this same governance task COMPLETE; STOP without publishing a Job4 READY.
