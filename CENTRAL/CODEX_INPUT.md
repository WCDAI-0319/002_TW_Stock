status: COMPLETE
task_id: GOV-WORKFLOW-GOVERNANCE-AI-SKILL-CONTEXT-OPTIMIZATION-20260930
task_class: architecture_decision
skill_route_override: documentation
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: b553cde29d851c0086452d87c8529601a021b6e1
dispatch_parent_commit: d1d0ba9147880e2c1df72793dd541066857a3d7c
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVWF1
ingress: DATA/Download/GOV-WORKFLOW-GOVERNANCE-AI-SKILL-CONTEXT-OPTIMIZATION-20260930.md
use_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md
required_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md, SKILLS/data/SKILL.md
gpt_coordinator_model_class: Astra
gpt_reasoning_level: high
codex_execution_profile: SOL_HIGH for ordinary semantic changes; SOL_XHIGH for difficult review; ASTRA_HIGH only for unresolved architecture/integration; LUNA_LOW or LUNA_MEDIUM for deterministic bounded units. These are logical profiles; record verified effective runtime IDs.
agent_plan: Single canonical writer for the coupled governance migration; reuse an available independent terminal reviewer with an exact diff/evidence baton. Do not split audit reads or spawn a new agent per file, skill, or checkpoint.

# Integrated governance dispatch

authority:
The user approved the consolidated workflow-governance design, scenario-first preauthorization, delegated Jev boundaries, and the corrected FIVE automatic runtime profiles. Execute the existing ingress W0-W9 as one governance-only same-Job4.5 transaction. This replaces the READY control bytes of the same task; it is not another task and does not authorize new research. Preserve the completed Job4.5 research decision, fixed V4 baseline, research evidence, 2026 seal and production boundaries.

routing_bootstrap:
Keep task_class=architecture_decision. Use the existing policy-supported skill_route_override=documentation solely for generic skill resolution while explicitly retaining the four verified project skills above. This does not reclassify the work as prose-only or waive audit/testing/backup. It avoids requiring an unverified global:improve-codebase-architecture installation before the governance migration can establish its proper project-local bundles. Do not require the missing cleanup skill before the lock; recover/adapt and verify it in W4 before cleanup. Ordinary preflight and required-path checks remain mandatory.

target:
Complete the detailed ingress W0-W9 end-to-end: one WORKSPACE_POLICY workflow authority, thin README/AGENTS, machine routing projection, explicit AI responsibilities, scenario/preauthorization/reserved gates, corrected skill ownership and composition, delegated Jev use, five-tier automatic runtime control, context and knowledge reuse, classified legacy cleanup, actual enforcement and terminal verification. No second workflow authority or master governance skill.

delta:
Carry the full ingress design into the responsible skills and their tool/CI consumers. The following acceptance refinements belong to those work units, not a parallel policy:
- W0/W2: materialize this task's authorization matrix before mutation from the approval already given. Each row binds scenario, permitted action/path scope, actor, guards, evidence/rollback and reserved escalation. Do not ask again for an already authorized class; unknown cases first test membership, but never extend authority silently. Future material tasks obtain one consolidated approval before READY; child units inherit rather than recreate planning gates.
- W3: establish a deterministically parseable routing block or equivalent single-source projection from WORKSPACE_POLICY. Keep the existing JSON path if practical, mark generated/projection ownership, bind a source fingerprint and test drift; two manually maintained policy copies are not acceptable. Preserve old consumer compatibility during cutover.
- W3/W5: reconcile ChatGPT and OpenClaw as alternative dispatch entrances to one control plane. Enforce single writer, exact task/input/base identity, compare-before-publish and durable RUNNING ownership. Neither actor may overwrite a running task, acquire a second lock, or blindly rebase stale authorization. Pre-lock executor STOP remains read-only; only an authorized control-plane repair may republish a matching READY. Checkpoints resume the same transaction.
- W4: workspace-hygiene observes; rule_audit classifies semantics and repairs governance; backup snapshots and verifies rollback coverage only; cleanup executes authorized dispositions; data owns data meaning/provenance/readiness. Remove backup's duplicated semantic-audit role. Repair stale HANDOFF/Run-era assumptions only when contradicted by current authority, not by blanket renaming of history. Metadata inventory includes ignored/quarantine/recovery locations within the governed workspace; it is not a full semantic reread or arbitrary host scan.
- W5: automatic profiles are exactly LUNA_LOW, LUNA_MEDIUM, SOL_HIGH, SOL_XHIGH, ASTRA_HIGH. ASTRA_XHIGH, ASTRA_MAX and every Pro mode require an explicit user command bound to the work unit; a generic Go, Jev advice, retry or child-agent fallback cannot authorize them. Correct any six-class wording to five automatic profiles. Choose the lowest sufficient profile directly, minimize context before escalation and downshift for later mechanical units. Verify installed capability and actual model/effort/mode rather than claiming a switch from a label; unavailable aliases are capability gaps, never invented IDs or silent unsafe downgrades.
- W5: Jev selects only typed, allowlisted actions inside delegated authority. DECIDE and DECIDE_WITH_GUARDS can resolve bounded choices without a duplicate large-model opinion; an executor still validates authorization and executes. ADVISE_ONLY cannot grant PASS, certify PIT/source, change authority, Freeze, cross Jobs or delete unique evidence. No universal confidence threshold. Batch/cached classification must use decision class plus evidence fingerprint; malformed/unavailable Jev uses explicit deterministic fallback. Attempt only existing authorized local credential sources; record presence/failure class without exposing values. Cover task-start, ambiguous governance/data/cleanup, readiness, terminal risk and next-runtime checkpoints when material.
- W5: unchanged hashes justify reuse only if trustworthy content or a sufficient semantic baton is actually available. A new/compacted session may read the minimal missing slice; hash identity alone is not memory. Use CURRENT_STATUS/knowledge registry before cold evidence, preserve registered reopening conditions, distinguish corrected/superseded evidence from unknown, and do not assert every instance of a tested mechanism is permanently solved. Carry deltas plus pointers; no full Codex-log replay into OpenClaw. Measure only real input/read/retry figures and never invent token savings.
- W6: classified, backed-up, reversible MOVE/MERGE/ARCHIVE/SLIM of governance artifacts is preauthorized. Unique/ambiguous evidence stays preserved; DELETE_CANDIDATE is not deletion permission. No MODEL logic, raw/replay evidence, PIT ratings or research verdict may change for housekeeping convenience. One disposition manifest serves hygiene/audit/backup/cleanup instead of repeated full inventories.
- W7: synchronize only the thin local OpenClaw policy/bootstrap if accessible, with local backup. Do not change auth tokens, firewall/antivirus exclusions, Tailscale or gateway services. Check the installed supervisor's real trigger/resume/notification capabilities; AGENTS text alone does not prove a running autonomous loop. Report separately policy applied, local adapter verified, and live scheduling/notification verified. Unavailable host access yields an exact sync payload and explicit NOT_VERIFIED/NOT_APPLIED status, not invented operational success.

acceptance_tests:
Use targeted regression fixtures before changing behavior and rerun after repair. Cover normal authorization, guarded action, reserved action and duplicate/retry paths. Required checks include: projection drift rejected; missing required skill rejected while restored bundles resolve; TASK rejected for GOVERNANCE_REOPEN and valid ROADMAP_JOB accepted; READY hash mismatch rejected; two entrances cannot both lock/write the same task; stale RUNNING cannot be silently stolen; internal checkpoints do not terminate the outer Job; missing/invalid Jev and cache invalidation; no Jev certification/destructive authority; all five permitted runtime profiles; Astra XHigh/Max/Pro rejected without scoped user command, including fallback/child paths; unavailable model mapping reported honestly; unchanged evidence reused and changed dependencies invalidate reuse; known research preserved; cleanup dry-run/move mapping and rollback verification; latest research baseline/gate and investment hard constraints unchanged. Do not use whole strategy replays as governance smoke tests.

boundaries:
No remote main modification by ChatGPT. Codex/local executor alone performs canonical changes after formal preflight RUNNING acquisition. No research, baseline adoption, Freeze/production, Job5/6, 2026 outcomes, new account/payment/credential, unique-evidence deletion, hard investment guard relaxation or automatic Astra XHigh/Max/Pro. The current research adoption gate remains reserved despite the new future preauthorization framework.

completion:
Complete the existing ingress W0-W9 under one ROADMAP_JOB lock; do not stop merely after an audit or skill edit. Reuse one compact result and machine evidence manifest with requirement-to-skill-to-test coverage, disposition/rollback, Jev decisions/skips, effective runtime and next-runtime recommendation. Preserve named external limitations rather than hiding them in PASS. Require scoped hygiene verification, rule_audit Total Unresolved=0 for repo-governance obligations, relevant regression tests, independent semantic review, exact pushed-main-SHA governance CI and matching COMPLETE ACK through the existing official finalizer. Restore/preserve the prior Job4.5 research decision gate; do not publish a research follow-on automatically.
