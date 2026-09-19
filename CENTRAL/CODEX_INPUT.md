status: COMPLETE
task_id: JOB2-DECISION-ENVELOPE-PREFLIGHT-20260919
task_class: documentation
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 95c43b41fc9085f237911e0c098d327828bb6e8e
dispatch_parent_commit: 508f21eb3f6c75cbb1070e70220fcb21b53495cc
mainline_job: JOB2
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: JOB2PREFLIGHT
additional_skills: global:wayfinder,global:grill-with-docs,global:to-questionnaire,global:to-spec

objective:
Expand the current narrow Job2 Decision Envelope into a full Roadmap-Job2 launch envelope so Job2 can run autonomously across its major internal blocks with minimal user interruption. This task is the first real use of the approved Job-launch planning flow.

flow:
1. Use wayfinder breadth-first to confirm Job2 destination, KPI/success criteria, major internal blocks, frozen boundaries, and classes of foreseeable decisions.
2. Use grill-with-docs to surface only material unresolved decision principles that could otherwise interrupt execution later.
3. Use to-questionnaire to batch ALL foreseeable user decisions into one concise questionnaire.
4. PENDING exactly once for that questionnaire.
5. After the user answers, Continue the SAME RUNNING task.
6. Apply the answers with to-spec to update CENTRAL/ACTIVE_JOB_CONTRACT.json into the full Job2 Contract / Decision Envelope.
7. Verify the contract supports autonomous Job2 execution and terminalize COMPLETE.

critical_adaptation:
- Do NOT use Matt's one-ticket-per-session cadence.
- Do NOT ask questions one-by-one.
- The first run must produce one consolidated questionnaire for the user.
- Do NOT ask questions whose answers are already explicit in ROADMAP, WORKSPACE_POLICY, CURRENT_STATUS, JOB1 freeze, JOB2A3 trust reconciliation, or existing user-approved governance decisions.
- Ask only decisions that would materially alter Job2 direction and cannot be resolved from existing authority.
- Every question should include: the decision, why it matters, 2-4 concrete options where appropriate, the recommended default if evidence supports one, and what future behavior the answer authorizes.
- Prefer policy-level questions that resolve whole classes of future cases over narrow one-off cases.

Job2 intended autonomous scope:
After the expanded envelope is approved, Job2 should be able to continue through the Roadmap-defined chain as far as evidence and authority allow:
Market Safety / G -> causal stacking / cross-lane confirmation -> Crash -> Recovery -> Allocation / M -> Sizing -> Portfolio / daily NAV -> 2017-2025 evaluation package.
Internal execution tasks may remain fine-grained for traceability, but they must not become automatic human gates.

questionnaire_focus:
Surface foreseeable unresolved principles in areas such as:
- formal G release philosophy / degraded-information tolerance / core-vs-breadth requirements;
- source/PIT fallback and proxy/reconstruction boundaries not already decided;
- candidate elimination and promotion principles;
- Crash/Recovery interaction and strong-prior handling where ROADMAP leaves discretion;
- allocation/sizing risk-vs-return tradeoff principles;
- acceptable autonomous tuning/search boundaries versus decisions reserved for user;
- when a structural architecture change is significant enough to interrupt rather than repair autonomously;
- any other Job2-wide fork that existing authority cannot resolve.

Do NOT ask about:
- decisions already frozen in Job1;
- 2026 outcomes (sealed);
- ordinary implementation details;
- bug fixes, tests, refactors, source substitutions already authorized by policy;
- routine code-review findings;
- cadence architecture review;
- matters that can be decided by existing objective/KPI/authority without user preference.

first_run_expected_behavior:
- Read incrementally: README -> CURRENT_STATUS -> ROADMAP Job2 -> ACTIVE_JOB_CONTRACT -> WORKSPACE_POLICY -> exact pointers needed to avoid duplicate questions.
- Produce the consolidated questionnaire in the user-facing PENDING response and record the exact decision request with set_executor_status.ps1 -Action PENDING.
- Do not mutate model/data/research truth on the first run.
- Do not prematurely update ACTIVE_JOB_CONTRACT before user answers.
- Do not terminalize COMPLETE before the questionnaire answers are incorporated.

resume_behavior_after_user_answers:
On Continue, treat the supplied answers as authoritative for this Job2 launch.
- Use to-spec to synthesize the full pointer-based Job2 Contract / Decision Envelope.
- Keep the contract concise; point to canonical model/data authorities instead of copying them.
- Preserve six-Job ROADMAP ownership.
- Make reserved-user decisions only those the user explicitly chooses to retain.
- Define hard interrupts only for decisions outside the approved envelope, external dependencies, or existing lifecycle exceptions.
- Define major soft-check boundaries across the Job2 chain without creating user gates.
- Do not start substantive Job2 research/model work inside this planning task.
- Finish with a compact summary of what Job2 is now authorized to do autonomously and the exact next internal execution task.

guardrails:
- Planning/contract expansion only.
- No selection/canonization of G A/B/C unless the user's questionnaire answer explicitly decides it.
- No model/data/source/research mutation other than ACTIVE_JOB_CONTRACT after user answers.
- No 2026 outcome access.
- No new agents/subagents/workers.
- Preserve exact-SHA governance and existing terminal safety.

output:
RESULTS/JOB2_DECISION_ENVELOPE_PREFLIGHT_20260919.md

completion:
JOB2_DECISION_ENVELOPE_PREFLIGHT_COMPLETE
JOB2_DECISION_ENVELOPE_PREFLIGHT_BLOCKED
JOB2_DECISION_ENVELOPE_PREFLIGHT_FAILED

interruption_rule:
The expected first-run user yield is a single PENDING questionnaire. After Continue, do not stop again for questions already answered or for in-envelope implementation choices. Only a genuinely new outside-envelope decision, unavailable external dependency/result, unavoidable session ending, or recoverable blocker may interrupt.
