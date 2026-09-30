status: COMPLETE
task_id: GOV-MODEL-REFERENCE-OWNERSHIP-SLIM-20260930
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f7735895759a1b23a17da52ed07650a6acb29b70
dispatch_parent_commit: fb92c71edf96028a7fda8f1c877e07b1878068ef
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVREF1
ingress: DATA/Download/GOV-MODEL-REFERENCE-OWNERSHIP-SLIM-20260930.md
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/validation/SKILL.md
required_skills: SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md, SKILLS/validation/SKILL.md

authority:
The user authorized repairing MODEL reference ownership after the completed lifecycle reconciliation. Preserve all model/candidate semantics and research decisions; move duplicated provenance/hash/fingerprint detail to DATA-owned evidence and create representation-only slim successor snapshots.

delta:
Consume the ingress as the detailed contract. Inventory current latest snapshots, losslessly extract non-MODEL-owned reference/provenance detail to DATA, create validated slim successor snapshots without rewriting history, update LATEST_MODEL, and add a deterministic current-snapshot ownership guard.

critical_boundaries:
No Candidate addition/removal/reclassification. No V4 change. No I/M semantic restore in this task. No research replay. No historical snapshot rewrite. No Freeze/production, Job5/6 or 2026.

completion:
Exact Candidate identity/count/parameter/dependency parity; zero-loss provenance migration; no current MODEL-owned raw hashes/replay fingerprints/provider provenance/machine-local paths/transient refs; audits/tests/CI PASS and matching COMPLETE ACK.
