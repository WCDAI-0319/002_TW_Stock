payload_exception_reason: User-approved one-pass governance refactor needs a complete durable implementation contract; CODEX_INPUT remains intentionally concise.
task_id: GOV-ARCHITECTURE-REFRACTOR-20260912
status: APPROVED_FOR_EXECUTION
main_base: 82216c32cd82ea4f87454257b4f49db13017b1b4
dispatch_parent: 8c59c86fb41c2b5c81ff058fb7ededaf76b22a16

# Governance Architecture Refactor — implementation contract

This is one maintenance task, not a numbered research Job and not a chain of micro-jobs. Execute end-to-end after `do job`. Do not pause for ordinary checks. Do not start Job37 or any research follow-on after this maintenance task.

## 0. First main mutation: backup
Before changing any target governance/tool/test/data-structure file on main, run the Backup Skill and create a scoped timestamped backup under `HISTORY/backup/` for every file/path expected to be affected. Preserve directory structure and write BACKUP.md with purpose, scope, source→backup mapping, pre-change main SHA, and pre-change gpt-dispatch SHA; update the backup history/index if the skill requires it. Because this is a broad governance refactor, do not substitute Git history as the only backup. Do not duplicate large ignored raw caches.

## 1. Preserve hard research/safety invariants
Do not alter Run One read-only status; Job2 explicit authorization; 2026 sealed holdout; PIT/source/fail-closed rules; frozen TW-G formulas/weights/thresholds/caps/NA semantics; Job34 retained raw cache/evidence; Monster50/Rapid20/TW-G research truth. No retuning, allocation, sizing, NAV, performance, release, or 2026 outcome work.

## 2. Artifact routing / single owner
Use existing governance files; do not create a family of new governance docs. Put a compact routing/lifecycle contract in the appropriate existing authority (normally WORKSPACE_POLICY): current project state→CURRENT_STATUS; dispatch instruction→CODEX_INPUT; dispatch execution state→CODEX_JOB_STATE; formal model rules→MODEL; data semantics/PIT→DATA_CATALOG; source/hash/provenance→SOURCE_MANIFEST; terminal job result→RESULTS; durable decisions/plans/requests→their HISTORY zones; incoming GPT/Codex attachments→DATA/Download; execution-only intermediate work→TEMPORARY; local runtime→tools/.runtime.

Hard rule: a mutable fact has one canonical owner. Other active docs may reference it but must not restate changing values. File responsibility, not human identity, determines who/what workflow may update it. User remains highest authority.

## 3. Keep the useful governance architecture; fix responsibility drift
KEEP README, AGENTS, SPEC, ROADMAP, CURRENT_STATUS, WORKSPACE_POLICY, HANDOFF, MODEL, DATA_CATALOG, SOURCE_MANIFEST, all existing repo Skills, Rule Audit, Workspace Hygiene, Backup capability, RESULTS and HISTORY.
Refine responsibilities without gratuitous merging/deletion: README navigation/start-here; AGENTS agent hard boundaries; SPEC global project constraints; ROADMAP job sequence/gates; CURRENT_STATUS sole human-readable current truth; WORKSPACE_POLICY workflow/routing/Git/file-management mechanics; HANDOFF recovery aid without becoming a second current-state registry; MODEL model contracts; DATA_CATALOG stable data semantics/PIT; SOURCE_MANIFEST concrete source/hash/provenance; Skills own HOW and point to global authorities rather than copying them.
DISCUSSION_BRIEF may remain as discussion/recovery aid but is not current authority. LATEST_MODEL should answer current frozen/adopted model identity and point to CURRENT_STATUS for mutable research progress. Review OPEN_PROBLEMS before changing it; do not remove a useful backlog mechanism merely because it is currently sparse.

## 4. gpt-dispatch control-plane authority
Keep the `main` / `gpt-dispatch` separation. Do not perform risky branch-tree surgery just to make gpt-dispatch physically minimal. Explicitly define authoritative gpt-dispatch paths as:
- `CENTRAL/CODEX_INPUT.md` — what to do
- `CENTRAL/CODEX_JOB_STATE.md` — READY/RUNNING/terminal execution state
- `DATA/Download/**` — GPT→Codex dispatch attachments / inbox, not canonical DATA
- `TEMPORARY/**` — execution/control scratch only when it has real recovery value
Inherited README/MODEL/DATA/etc. files on gpt-dispatch are non-authoritative and must not be used as project truth.

## 5. DATA/Download, TEMPORARY, HISTORY/ingress lifecycle
Keep `DATA/Download` as the dispatch attachment inbox. Keep `TEMPORARY` as execution-time intermediate workspace; do not split it into multiple concepts and do not require ceremony for every trivial scratch file.
Retire `HISTORY/ingress` as a normal workflow lane. After backup, perform a one-time classification of existing `HISTORY/ingress`: if content has genuine durable independent value, move/canonicalize it to the correct long-term owner (DATA/raw/cleaned/derived, MODEL, RESULTS, decision/history area, etc.); if it is only a consumed HANDOFF/CODEX_INPUT/dispatch/feasibility/transport duplicate already represented elsewhere, delete it; if uniqueness/value is uncertain, KEEP it and report it rather than delete. Future normal flow is `Download → TEMPORARY if needed → canonical location or delete`; do not automatically archive consumed transport into ingress.

## 6. Rebuild `do job` around one simple state machine
Required behavior:
`READY → do job/preflight → RUNNING (durably push once as lock) → execute as far as possible → ordinary checks only validate and continue, with no checkpoint/push/stop → solve repairable problems and continue → only when genuinely terminal produce COMPLETE, BLOCKED, or FAILED → create durable checkpoint/result → push main → publish terminal gpt-dispatch state → stop.`

Implement a real RUNNING lock. `CODEX_INPUT` and `CODEX_JOB_STATE` have different purposes and should not be merged merely for simplification. Once state is RUNNING, a second dispatch/re-arm must be rejected without modifying the active control pair until the current task reaches terminal state. Add a regression test that proves a second dispatch cannot overwrite/re-arm a RUNNING task.

Fix current workflow pathologies as part of this same refactor:
- validate dispatch base at task start; legal commits made by the same task must not self-stale the task;
- distinguish pre-existing unexpected dirty state from task-owned changes after execution begins;
- ordinary check/stage completion is not a stop and causes no push;
- no repeated user `Go`/re-arm for the same running task;
- durable checkpoint only when work actually stops or when a genuinely recovery-critical event requires it;
- all genuine exit paths converge on remote durable publish before terminal user-facing COMPLETE/BLOCKED/FAILED;
- if terminal remote publish fails, do not claim terminal completion;
- remove the current 2500/1200/5000 small payload limits as blockers; preserve sensible write-scope/file-existence integrity instead;
- feasibility capability may remain, but it must not be mandatory for every future READY dispatch. This dispatch's legacy FEASIBLE record exists only because the current pre-refactor runner requires it;
- optional skill references should not hard-block unless the skill is required for safety/correctness.

## 7. Backup / Skills / Audit
Keep Backup, Rule Audit and Workspace Hygiene. Do not create a new named two-level audit system. Audit scope should simply follow change scope: small changes inspect affected scope; broad architecture changes inspect broadly. Preserve destructive-data protection inside backup/safety behavior rather than creating another user-facing governance layer.
Keep all existing repo skills unless a separate evidence-backed reason proves one obsolete. Repair stale paths (including retired DATA structures), duplicated global-policy text, and unnecessary hard blockers; preserve skill-specific HOW and safety logic. Keep Performance vs Profit Sum semantics separate.

## 8. Context/token efficiency without deleting evidence
Normal recovery/read path should be minimal: `README → CURRENT_STATUS → active job/control → exact pointers needed for the task`. Prefer targeted section reads to whole-file/repo scans. Machine-verifiable hashes, row counts, schemas and deterministic replay should be checked by code and summarized PASS/FAIL for the model; only inspect full machine evidence when a check fails or forensic work requires it.
Do not delete research evidence, RESULTS, model history, or unique source material merely to reduce token use. Reduce default retrieval surface, not truth. Remove obsolete small byte-limit governance rather than replacing it with another hard context-size gate.

## 9. Confirmed legacy cleanup only
Remove confirmed watcher-era/runtime compatibility residue and stale active references where no active consumer remains. For any questionable legacy path/config (e.g. ignored bootstrap/backup lanes), verify active consumers first. If uncertain, keep and report rather than delete.
Update `.gitignore`, docs, Skills, tools, tests and CI only where required to prevent retired architecture from regrowing.

## 10. Tests / CI / acceptance
Update governance tests and CI to protect actual invariants rather than obsolete bureaucracy. At minimum verify:
- RUNNING state rejects second dispatch without changing control files;
- normal check path does not require checkpoint/push/stop;
- start-base validation does not self-stale after task-owned legal commits;
- terminal COMPLETE/BLOCKED/FAILED has durable remote truth before user-facing terminal output;
- DATA/Download and TEMPORARY roles remain distinct; HISTORY/ingress is no longer mandatory flow;
- active mutable truth does not have conflicting owners across governance docs;
- stale/retired active path references are caught;
- gpt-dispatch inherited repo snapshot is non-authoritative; control paths remain protected;
- Job2, 2026, Run One, PIT/source and research boundaries remain unchanged.
Run relevant tests, then full repo tests, semantic/structural governance checks, `git diff --check`, and remote-state verification.

## Terminal behavior
Do not stop for routine checks or intermediate stage completion. Continue until genuinely terminal.
On COMPLETE: publish main changes/result, verify origin/main, publish gpt-dispatch COMPLETE, verify remote state, then report concise COMPLETE + SHAs + major architecture changes + verification summary.
On BLOCKED/FAILED: first publish durable main checkpoint/result and terminal reason/state to remote, verify it, then report concise blocker/failure and required user decision. Do not auto-start Job37 or any research work.
