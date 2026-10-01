status: COMPLETE
task_id: GOV-AUTONOMOUS-JOB-GOVERNANCE-V2-20260930
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: c5ff3aed2138df194506a8946adcc24493f3528a
dispatch_parent_commit: a215406f8f026818fb424a7e79df1c518248ebe1
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVAUTO2
ingress: DATA/Download/GOV-AUTONOMOUS-JOB-GOVERNANCE-V2-20260930.md
supersedes_task_id: GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md

authority:
User authorized the fully aligned governance migration. The prior GOVAUTO1 READY is superseded and must not execute.

target:
Implement the final SPEC/ROADMAP ownership, Job3-6 objectives/completion rules, slim ACTIVE_JOB_CONTRACT, G defense-equivalence gate, <=15 holdings rule, benchmark/finalization semantics, autonomous same-Job continuation, Jev next-task scheduling, and OpenClaw continuity contract exactly as defined by the ingress.

delta:
Consume the ingress as authoritative. Preserve compatible existing single-writer/PIT/provenance/backup/audit/model-lifecycle controls. Repair all listed repo conflicts. Do not run strategy replay inside this governance task. At terminal, re-evaluate the current Job4.5 next gate under the new rules; publish a next same-Job thin READY only if the deterministic resolver says no genuine reserved user gate remains.

boundaries:
No strategy replay inside this governance task, no Job5/6 transition, no 2026 outcomes, no Final/Freeze/production promotion, no paid credential/source, no unique-evidence deletion, no Primary KPI change beyond this exact authorization, no acceptance of unresolved annual benchmark deficits, no acceptance of Job4<30% or Job5<50%, no material G-defense trade-off acceptance, no ASTRA_XHIGH/MAX/PRO.

completion:
SPEC/ROADMAP/MAINLINE_AUTHORIZATION/slim ACTIVE_JOB_CONTRACT/WORKSPACE_POLICY/SKILL_ROUTING_POLICY are mutually consistent; old Action10 and fixed-architecture governance is superseded without deleting historical evidence; continuation/Jev/OpenClaw deterministic tests pass; architecture review due is handled; rule audit unresolved=0; exact-SHA CI and COMPLETE ACK required.
