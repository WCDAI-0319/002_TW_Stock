status: COMPLETE
task_id: GOV-ROADMAP-V4-RETARGET-20261107
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 28b4c4ab2613d261cc41dd26484e7f9f08152766
dispatch_parent_commit: a2830fba371b07c7c83052aeeb90eff414ba6143
mainline_job: JOB4_5
reopen_job: JOB4_5
reopen_from_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: ROADMAPV41107
ingress: DATA/Download/GOV-ROADMAP-V4-RETARGET-20261107.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a12e71-e966-7071-8736-c33ea5c6da38
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock
execution_scope: ROADMAP_JOB
read_paths: CENTRAL/DISPATCH_CONTRACT.md, CENTRAL/ROADMAP.md, CENTRAL/SPEC.md, CENTRAL/WORKSPACE_POLICY.md, CENTRAL/SKILL_ROUTING_POLICY.json, CENTRAL/MAINLINE_AUTHORIZATION.json, CENTRAL/ACTIVE_JOB_CONTRACT.json, CENTRAL/CURRENT_STATUS.md, tools/job_authority.py, tools/job_controller.py, tools/do_job_preflight.ps1, tools/execution_readiness.py, tools/validate_terminal_current_status.ps1
input_path: CENTRAL/CODEX_INPUT.md

# Roadmap V4 migration, segment A

Pinned proposal: https://github.com/WCDAI-0319/002_TW_Stock/pull/2 at `07dda53b34eb86bda9231a5cd9c848ae244b3765`; `docs/002-ROADMAP-V4-PROPOSAL-20261107.md` blob `70c8b2ca672210fdb795d4cc5a911371b9c57fba`. Current direct user authorization covers segment A and the later, separate Job5 transition after verified A closure.

```execution-intent
{"goal": "Complete segment A of pinned PR #2: migrate the prospective 002 Roadmap and SPEC to V4, with coherent machine authority and Job5 execution-policy validation. Close the same-Job4.5 governance task before preparing the separate Job5 transition.", "priorities": ["Use exact PR #2 Git object 07dda53b34eb86bda9231a5cd9c848ae244b3765 with proposal blob 70c8b2ca672210fdb795d4cc5a911371b9c57fba as the approved WHAT; derive exact mutations in the original executor Planner.", "Roadmap owns ordered Job semantics: Job5 GIM architecture, Job6 2019 attribution and alpha, Job7 recursion at 65%, Job8 BSL shadow/paper, Job9 separately authorized OOS. Keep prior Jobs and completed evidence identities.", "SPEC owns the prospective common 2017–2025 chain, 70x and 9/9 strict 0050 gates, starting capital and 35 bps per side, no fixed holdings ceiling from Job5, real-ticket accounting and G-first observed bottleneck study.", "Use current source and Job ownership. Prefer existing execution seams or a narrowly scoped prospective Job5 adapter; bind versioned guards without changing archived historical carriers."], "hard_boundaries": ["Segment A only. Job4.5 stays scientifically complete. Start Job5 only after A exact-main CI PASS, matching COMPLETE ACK and transport retirement through the separate authorized transition.", "No historical result or archived contract rewrite, research replay in segment A, import of 003/004 data or model, 2026 outcome access, paid/credential permission, freeze, production, official champion promotion or G hard-guard relaxation.", "Retain single original Writer, exact Git identity and normal CI/ACK. Preserve existing frozen contracts and evidence under exact-base verification."], "acceptance": ["Prospective prose and machine contracts agree on Job4.5 through Job9, reject jumps and preserve old terminal verification. Job7 alone carries the 65% recursive floor. Job5 research completion stays distinct from Final and Freeze.", "The new evaluation tests require 70x, all nine strict matched annual wins and aggregate matched benchmark advantage; ranking counts strict wins before same-chain wealth/CAGR.", "Job5 through Job8 enforce sealed 2026, Job9 needs separate explicit opening evidence, and Job8 cannot grant live execution.", "35 bps only for new comparison, over-15 holdings permitted where applicable, count ETF, unfilled and round/odd-lot tickets correctly. Preserve G priority, distinguish cap bottlenecks from market unfillability, and make a genuine bottleneck enter bounded cap research.", "Normal exact-main CI PASS, matching COMPLETE ACK, execution-plan retirement and original lock release. Then prepare the already authorized Job5 transition on the accepted main."], "reserved_decisions": ["Opening 2026, G hard-limit relaxation or unresolved material defense/economic trade-off, Freeze, official champion, real trading, paid or credential access, Job6 transition, historical rewrite or unique-evidence deletion."], "authority_envelope": {"paths": ["CENTRAL/ROADMAP.md", "CENTRAL/SPEC.md", "CENTRAL/WORKSPACE_POLICY.md", "CENTRAL/SKILL_ROUTING_POLICY.json", "CENTRAL/MAINLINE_AUTHORIZATION.json", "CENTRAL/ACTIVE_JOB_CONTRACT.json", "CENTRAL/CURRENT_STATUS.md", "tools/job_authority.py", "tools/job_controller.py", "tools/do_job_preflight.ps1", "tools/execution_readiness.py", "tools/validate_terminal_current_status.ps1", "tests/test_govauto2_continuation.py", "tests/test_job_scoped_controller.py", "tests/test_preflight_governance_transition.py", "tests/test_preflight_governance_reopen.py", "tests/test_job5_*.py", "tests/test_roadmap_v4*.py", "CODE/research/job5_*.py", "CODE/job5/**", "RESULTS/GOV-ROADMAP-V4-RETARGET-20261107.json", "RESULTS/GOV-ROADMAP-V4-RETARGET-20261107.md"], "actions": ["GOVERNANCE_SEMANTICS"]}, "dynamic_branches": {}}
```
