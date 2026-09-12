status: COMPLETE
task_id: GOV-ARCHITECTURE-REFRACTOR-20260912
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 82216c32cd82ea4f87454257b4f49db13017b1b4
dispatch_parent_commit: 8c59c86fb41c2b5c81ff058fb7ededaf76b22a16
ingress: DATA/Download/GPT_HANDOFF_20260912_GOV_ARCHITECTURE_REFACTOR/HANDOFF.md
use_skills: SKILLS/backup/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/workspace-hygiene/SKILL.md
feasibility_status: FEASIBLE
feasibility_ref: TEMPORARY/GOV_ARCHITECTURE_REFACTOR_FEASIBILITY_20260912.md
mainline_job: JOB1
uses_2026_outcomes: false

authority: explicit user approval after line-by-line governance review; full implementation contract is the declared DATA/Download handoff.
target: perform one coherent governance/workflow refactor without changing research truth; first main mutation must be the scoped backup required by the handoff.
workflow: keep CODEX_INPUT and CODEX_JOB_STATE distinct; implement a real durable RUNNING lock, then execute continuously. Ordinary checks do not push or stop. Only genuine terminal COMPLETE/BLOCKED/FAILED creates checkpoint + remote publish + stop.
data_flow: keep DATA/Download as GPT→Codex inbox and TEMPORARY as execution scratch. Retire HISTORY/ingress from normal flow; after backup, canonicalize durable unique content, delete pure transport duplicates, keep uncertain items.
boundaries: no Job37 execution, no Job2, no 2026 outcomes, no model/research retuning; preserve Run One read-only, PIT/source rules, Job34 raw cache/evidence, and Monster50/Rapid20/TW-G contracts.
completion: GOV_ARCHITECTURE_REFACTOR_COMPLETE | GOV_ARCHITECTURE_REFACTOR_BLOCKED | GOV_ARCHITECTURE_REFACTOR_FAILED
