status: COMPLETE
task_id: GOV-REPO-GITHUB-SLIMMING-20261002
task_class: repository_cleanup
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: ccd22f4375d3233f2261aa22a47f4a7837e0317e
dispatch_parent_commit: 3f845c361135b575c8613a2a1f0fee16e5240f40
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: REPOSLIM20261002
ingress: DATA/Download/TW_Stock_Repository_GitHub_Slimming_Plan_20261002.txt
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
recommended_profile_reason: destructive whole-repo cleanup plus Git history rewrite and cross-owner canonical-reference validation
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/data/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/cleanup/SKILL.md, SKILLS/validation/SKILL.md, SKILLS/data/SKILL.md
scope_paths: MODEL/**, CODE/**, DATA/**, HISTORY/**, RESULTS/**, docs/**, CENTRAL/**, SKILLS/**, tools/**, tests/**, .github/**, README.md, AGENTS.md

# Repository / GitHub Slimming — One Continuous Task

authority:
User explicitly authorizes the complete repository/GitHub slimming plan in the named ingress as ONE task. Do not split it into staged dispatches or stop at internal checkpoints.

target:
Execute the ingress in its exact order from pre-slim rollback protection through post-history-rewrite Validation Checkpoint 2 and terminal publication. Enforce one canonical physical repo copy per logical artifact; repair consumers to references rather than copy-as-dependency.

continuous_execution:
After acquiring the durable RUNNING lock, continue automatically through every internal step. Checkpoint 1 and Checkpoint 2 are validation gates inside this same task, not user gates or terminal boundaries. Repair task-owned findings and continue. Do not return progress-only, ask for Continue, or publish a follow-on cleanup READY.

history_rewrite_safety:
Git history slimming is authorized in this task. Perform destructive history analysis/rewrite in a fresh external mirror/clone, not in-place on the active control checkout. Preserve the gpt-dispatch RUNNING control pair and re-fetch/validate canonical remote main after publication. Record old->new commit/ref maps and before/after object/size evidence.

boundaries:
No research/model tuning. Current Roadmap authority remains JOB4_5. Do not reopen Job4 or run Capital Rotation. Preserve V4/current research truth, KPI/G semantics, <=15 holdings, 2026 seal, Freeze/production and Job5/6 gates. DATA/Download is ingress only, never cleanup trash. Use ignored temporary quarantine for deletion crash protection. Do not create a new checker; both model checkpoints must invoke existing SKILLS/validation/SKILL.md complete applicable checks.

completion:
Complete only when the final canonical remote repo has passed the ingress-required cleanup checks, Validation Checkpoint 1, Git/GitHub history slimming, remote re-fetch, Validation Checkpoint 2, rule/workspace/backup/cleanup/CI checks, and a matching terminal status sync/ACK. Terminal evidence must quantify tree/history reduction and prove no dangling canonical model/data/reference ownership. No automatic research READY.
