status: USER_AUTHORIZED_REOPEN
task_id: GOV-EXECUTION-HANDOFF-RECOVERY-GUARDS-20261001
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 47616e9e8837c3e867f4a49a1c023bdae8e535df
dispatch_parent_commit: b73b50b2587ff53bf1ce975840bc83eb16cff20e
mainline_job: JOB4_5
reopen_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOVRECOVERYGUARDS
ingress: DATA/Download/GOV-EXECUTION-HANDOFF-RECOVERY-GUARDS-20261001.md
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock

# Bounded execution, handoff and recovery guard repair

authority:
The user requested autonomous diagnosis, corrective instructions, safe blocker removal and recurrence prevention in original TW_9. The coordinator expressly authorized the six concrete R1-R6 deltas from the published independent NG/HOLD audit after its matching CI/ACK and writer closure. This is a separate same-Job4.5 governance repair, preserving previous completed tasks and evidence.

target:
Correct all six approved findings with minimal fail-closed guards, scoped backup and targeted regressions. Prioritize false EXECUTE after a rejected RUNNING push. Original TW_9 remains the only canonical writer; effective runtime for this task is requested gpt-6.1-sol/xhigh with actual metadata verification.

delta:
R1 binds normalized actual execution checkout and read-only readiness before READY/launch. R2 adds finalizer handoff readiness with task-owned artifact classification/preservation. R3 implements allowlisted provenance/uniqueness/row and full source-destination-rollback inventory/hash validation for safe relocation. R4 checks native Git failures and exact durable RUNNING ownership before EXECUTE. R5 verifies original UUID, native current-turn/writer state, consumed delivery/runtime/tool evidence and genuine same-lock transport wait without added privileges. R6 rejects missing/mismatched task or stale host-turn identity. Full acceptance cases and source pointers are in the task ingress.

boundaries:
No broader framework redesign, new integration, daemon, persistent access, permission/sandbox/credential change, lock stealing, second writer, unknown/user-file deletion, gitignore/add workaround, or weakening of STOP/guard checks. Preserve canonical ownership, historical evidence, runtime routing/user gates and every strategy/Candidate/KPI/Job/G/15-holdings/2026/Freeze/production rule. No strategy replay, new research, cross-Job transition or CapitalRotation. Changes are limited to scoped operational tooling/validator/tests, exact workflow owner synchronization and necessary evidence/lifecycle metadata.

completion:
Reproduced FAIL and missing prevention cases become executable negative and positive regressions. Record exact R1-R6 implementation, backup/inventory/hash proofs, current host evidence and unsupported limits. Verify relevant governance/projection/ownership/model-lifecycle/rule audits, exact pushed-main-SHA CI and matching COMPLETE ACK through the existing workflow. Repair completion does not clear research HOLD: a fresh independent postcheck follows. Unsupported secure host observation must produce HOLD, never invented activation/ownership authority.

recovery:
Use only original TW_9 and C:/Users/User/Desktop/OPEN_AI/TW_Stock. First harmless cwd/git status, actual runtime and fresh task/input/base/target checks, then NORMAL do job/preflight for this new READY. Its current happy-path lock must be separately read back and matched before canonical mutation because R4 is not yet repaired. STOP or failed durable-lock verification fails closed; report exact evidence without a bypass. Coordinator only prepares dispatch and supervises.

## Exact audited sources

- Audit base/main: 47616e9e8837c3e867f4a49a1c023bdae8e535df; successful exact CI 36806218850; COMPLETE ACK b73b50b2587ff53bf1ce975840bc83eb16cff20e, token GOVAIDOT61CHECK.
- RESULTS/GOV-AI-DOT61-POSTCHECK-20261001.md and DATA/derived/gov_ai_dot61_postcheck_20261001/postcheck_manifest.json: NG/HOLD, six unresolved findings. Eight case classifications are in prevention_cases.json.
- Existing negative evidence/reproducers: operational_fixture_checks.py and operational_fixture_raw_results.json, reviewer_negative_cases.py and reviewer_negative_results.json, review_record.json, procedural_fixtures.json and movement_verification.json in that same derived evidence directory. Treat historical artifacts as immutable source evidence, not shipping implementation.
- Historical audited runtime/terminal identity and the original migration report remain unchanged. Preserve the original legacy prior_terminal_reference anchor; a new rollback pointer is separate and must not replace it. Prior audit's first failed CI was a package anchor error, corrected without tests/schema changes.

## R1-R6 bounded implementation and acceptance

R1 - tools/do_job_preflight.ps1:16-17,129-138 and current READY preparation boundary. Resolve the declared execution_checkout literally/securely, bind it to the actual execution work path and approved repo/base identity, reject missing/mismatched/stale target where required, and reuse the existing read-only hygiene semantics before READY and launch. Full normal preflight remains the post-READY RUNNING acquisition; never acquire a lock to perform a pre-READY read-only check. Allow valid explicitly bound isolated work paths only under the same existing permissions; do not silently substitute a clean staging repo for a dirty actual target.

R2 - tools/finalize_dispatch.ps1:39-43,93-126 and tools/validate_terminal_evidence.ps1:9-83. Before final evidence staging/push/ACK, observe the actual target handoff readiness. Known task-owned generated artifacts may be classified/preserved under existing guarded procedures; unrelated, unknown or unique live evidence stops cleanup and cannot be deleted, ignored or automatically staged. Managed runtime/TEMPORARY treatment follows current policy; do not broaden an allowlist. A correct remote commit/CI never proves local readiness by itself.

R3 - SKILLS/cleanup/SKILL.md:10-14, SKILLS/backup/SKILL.md:16-21 and exact workflow-owner sections. Implement a narrow reusable validation seam for allowlisted relocation rows: current explicit authorization, canonical owner, source provenance, live-reference/uniqueness checks, literal bounded paths, full source/destination/rollback inventory and byte hashes, restore reachability. Unknown provenance or unique live dependency is STOP_ROW; independent authorized safe rows may continue. Default to assessment/validation, not arbitrary movement. No shipping validator grants movement authority. Pre-lock/aborted snapshots can be externally inventoried within existing scope; canonical post-lock backups retain current ownership, preservation and terminal inclusion. This task does not move existing preserved evidence again or alter canonical backup ownership.

R4 - tools/do_job_preflight.ps1:81-105,407-412. Check every relevant native Git exit including fetch, worktree creation, add, commit and push; never rely on PowerShell try/catch to catch native nonzero status. Non-force push/CAS rejection or stale remote identity must stop EXECUTE. After publication, fresh-read remote RUNNING and assert exact task/input/base/executor-thread ownership and expected lock transaction. Do not overwrite a moved remote ref or erase failure evidence. Keep failure cleanup constrained to owned disposable/runtime paths and preserve recovery evidence.

R5 - tools/job_controller.py:262-278 and a small supported local host-observation/queue seam, without a new service/integration. Distinguish current active turn, idle session-held writer and released writer using securely observable current evidence; a zero-byte lock file, empty queue or CLI exit alone is insufficient. Only documented same-thread routing may address original TW_9. Verify queue receipt consumption, original UUID/current turn, requested versus runtime-observed model/effort and local tool activity before claiming execution. Persist genuine unsupported/unavailable transport wait on the same lock and HOLD when secure observation is unavailable. Do not add transport privileges, install software, edit app databases, kill processes, steal locks, fork or launch a hidden executor. Use the already verified supported codex queue path with explicit gpt-6.1-sol/xhigh and unchanged sandbox/approval policy.

R6 - tools/job_controller.py:173-177 and host adapter boundary. Require meaningful exact task identity, reject an expected_task_id mismatch and stale host-turn/control evidence. Preserve exact base/input and canonical active-task/RUNNING protection. Supplying a boolean recovery_verified alone must not stand in for R5 evidence. Preserve vendor independence at the deterministic permission layer; runtime-specific observation remains outside canonical permission authority.

## Required targeted regressions

1. Dirty actual target plus clean staging rejects before READY/launch and does not create RUNNING; valid exact clean target passes. Missing/wrong checkout/repo/base fails closed.
2. Task-owned orphan backup and unrelated/unknown dirtiness cannot pass final handoff; evidence remains intact. Valid committed scoped backup plus permitted managed runtime passes.
3. Unknown provenance/unique live reference stops its relocation row; independent explicitly authorized safe row remains eligible. No row validation confers cleanup permission.
4. Tampered/missing/extra inventory, size/hash or rollback mismatch rejects movement/success claim. The exact 25-file historical proof remains a preserved separate fact.
5. Safe disposable recovery permits one exact normal RUNNING lock; second acquisition rejects. Fetch/worktree/add/commit/push failures, rejected hook and changed-ref race all produce STOP/non-EXECUTE and no false durable ownership.
6. Active existing writer rejects a new executor; idle writer uses only original-UUID documented queue. Consumed receipt plus persisted original prompt/current runtime/tool evidence may establish execution; delivery alone cannot.
7. Unconsumed receipt, wrong UUID/turn/model/effort, stale evidence or unsupported host observation cannot claim execution/resume. Genuine external wait persists same-lock INTERRUPTED; verified lawful continuation resumes that lock.
8. Missing/changed task, stale base/input/control, conflicting active host turn, unmanaged TEMPORARY and unrelated dirtiness retain fail-closed behavior.

Use disposable fixtures for all negative transactions and relocation cases; never deliberately dirty or deny a push on the live repo. Preserve existing tests and assert actual guards; do not rewrite failures into permissive assertions. Distinguish synthetic capability checks from actual host activation evidence. Record all relevant fresh results and honest limits.

## Procedure and next gate

Repository-owned workspace-hygiene/rule_audit/backup chain governs classification, scoped backup, implementation and terminal validation. Add only necessary deterministic tests/CI wiring and current-owner synchronization. Independent read-only review should challenge the corrected failure cases before terminal publication where applicable; no automatic Astra/Pro is authorized. Keep old reports, backups and model/research Git objects unchanged, apart from the thin backup index and current task lifecycle metadata.

Following exact-SHA CI and matching repair ACK, hold for a separately dispatched fresh independent postcheck of these guards in original TW_9. Do not clear CapitalRotation or publish research READY from this repair task. Any remaining unsupported observation or irreducible design boundary is a concrete HOLD finding, not authority to expand scope.
