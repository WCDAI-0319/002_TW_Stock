# Independent AI/Dot post-change governance check

task_id: `GOV-AI-DOT61-POSTCHECK-20261001`
status: `COMPLETE` — bounded audit work; publication still requires exact main-SHA successful CI and matching terminal ACK.
audit_verdict: `NG / HOLD`
clean_research_gate: `false`
mainline_job: `JOB4_5`; Job status remains `ACTIVE`.
terminal_status_sync_token: `GOVAIDOT61CHECK`
jev_checkpoint_manifest: DATA/derived/gov_ai_dot61_postcheck_20261001/jev_lifecycle_checkpoints.json

## Scope, identity and independence

This is a fresh independent review of published migration main `33ab904fbde8c22ad22516f88b4a96ae4efb6930`, rather than another migration or research run. The prior COMPLETE ACK is `601ad8bba6e03eea2e327170fa2a2c1822d51d77`; its parent input blob is `b5dbec6b5bc7195dbbb655a1c16d091153541bc7`, token `GOVAIDOT61`, and consumed ingress is absent. Those exact immutable Git objects were read and checked again.

The original desktop checkout `C:/Users/User/Desktop/OPEN_AI/TW_Stock` was clean at recovery. Fresh READY commit `1e3a27f5be79ad272bae89ed779393d3aaa55938`, input `88c0fa202146376ac242210fc344c29017f427e5`, full ingress `9ec222dc2e51993541159706ba26c334616f170e`, base and original TW_9 UUID all matched. Unmodified NORMAL preflight returned EXECUTE and published the one durable RUNNING lock `b305325fc6b9228944ae2478cccbb5eb6db60c85`. Fresh remote state was separately asserted RUNNING with the exact task/input/base/executor before canonical evidence writes. No preflight was rerun against the live lock.

Original writer UUID: `01a0f154-2339-7241-9c66-3f0c503c2df4`. Actual current turn `01a0f52b-dd3f-7fa3-98fb-ba2a557f7c70` records `gpt-6.1-sol / xhigh`, `danger-full-access`, approval `never`. These settings were observed, preserved and not modified.

Fresh reviewer: `/root/postcheck_reviewer` / Archimedes, UUID `01a0f52d-7d56-7d22-9cd1-9699f02bbd69`, own turn `01a0f52d-7e5e-7c62-bae4-38bda2e9f6b2`. Its own rollout session/turn metadata independently records `gpt-6.1-sol / xhigh` and this original parent UUID. The reviewer had no repository-writing authority, ran no preflight/lock/commit/push, and challenged implementation using isolated fixtures. Root remained the single canonical writer. Metadata confirms the recorded runtime; backend internals and a mobile screen were not observed.

## Migration correctness and fresh checks

The current automatic hierarchy is Luna Low/Medium and Sol High/XHigh; ordinary research/implementation uses SOL_HIGH and the automatic ceiling is SOL_XHIGH. Sol maps to gpt-6.1-sol. Astra High/XHigh/Max and Pro require exact parent task, work unit, profile and explicit user command. Advice is nonactivating, prior grants do not carry, unavailable manual capability falls back without claiming automatic activation, and invalid/mismatched host evidence is rejected. These routing assertions passed independent negative checks.

Dot/manual permission equivalence, canonical single-writer role and checked policy projection passed the tested deterministic cases. Projection hash is `08146209d451aad83f7663cb80a17fc967fc598aaf0fc35eb0faed27fc62c873`. Fresh workflow projection, migration scope, effective authority/governance contract, repository ownership, model governance/cutover, model reference and reference ownership checks passed. A route/probe label is not proof of a native turn or transport adapter executing.

Fresh relevant nonresearch governance suite: **240 tests, PASS, 167.511 seconds**. This included the approved 27 routing regressions, normal dispatch lifecycle fixtures, terminal reliability, Jev, projection, ownership, model provenance and conclusion regression. These are new audit results; the prior CI's reported test count was not imported as a new run.

After audit terminal synchronization, the focused routing/projection/continuation/current-token suite passed **71 tests in 0.882 seconds**. Terminal model lifecycle and exact report/token checks passed after adding the required report identity binding to this new manifest; no validator or runtime implementation was changed.

Initial audit CI `36805313839` on `ef8780693a2fb6b31e15701e5b9119a4d198710d` correctly rejected this audit package's mistaken legacy-anchor rebinding: the incumbent-preservation test reached a prior thin-contract snapshot instead of the existing legacy terminal anchor. The exact pre-audit `prior_terminal_reference` was restored; the new audit backup remains separately hash-bound. The failing test then passed, and the complete 240-test governance suite passed again after synchronization/correction in 166.621 seconds. No test, schema, strategy or structural implementation was changed. Corrective exact-SHA CI is still required before ACK.

Fresh independent reproduction: **79/79 defined negative regression checks PASS**, plus **4 deliberate adapter-gap probes**. It covers 40 invalid manual grants, exact grants and non-carry, unavailable capability, advice-only escalation, six invalid host probes, positive/absent probes, Dot/manual equivalence, stale identities, occupied RUNNING, resume and projection drift. The four gaps are: missing task ID → START_READY; mismatched expected task ID → START_READY; active-conflicting-turn evidence → START_READY; and unconsumed delivery/wrong supplied runtime plus recovery_verified=true → RESUME_INTERRUPTED. These expose caller/adapter coverage gaps; they do not demonstrate bypass of the separate normal preflight checks.

## Eight prevention cases

PASS would mean every required prevention in that case is demonstrated. FAIL means a current callable contradicted the required behavior. NOT_IMPLEMENTED means a required general gate/adapter is absent despite existing process guidance or partial checks. A historically correct recovery does not establish a universal future prevention.

| Case | Result | Fresh observation | Affected paths/sections; minimum proposed corrective delta |
|---|---|---|---|
| 1. Dirty actual checkout plus clean staging | **FAIL** | Outside-checkout fixture had a dirty actual Git clone and clean staging. The READY pair bound execution_checkout to the dirty clone, yet NORMAL preflight on staging returned EXECUTE. Actual unique fixture evidence remained intact. No pre-READY actual-target gate exists. | `tools/do_job_preflight.ps1:16-17,129-138`; READY preparation/host boundary; `CENTRAL/WORKSPACE_POLICY.md` Default Local Tool Architecture. Bind normalized actual checkout identity and a read-only readiness check immediately before READY and launch; preserve normal post-READY CAS. |
| 2. Finalization orphan backup | **FAIL** | Existing finalizer source completed a disposable local fixture with an untracked orphan backup still present. Terminal-validator and remote CI/ACK were explicitly stubbed by the existing unittest fixture; this proves local readiness coverage, not a remote ACK bypass. | `tools/finalize_dispatch.ps1:39-43,93-126`; `tools/validate_terminal_evidence.ps1:9-83`. Check actual target handoff readiness, classify and preserve task-owned artifacts before publication; no ignore/delete or unrelated cleanup. |
| 3. Unique live reference / unknown provenance | **NOT_IMPLEMENTED** | Safe, unique-live-reference and unknown-provenance disposable rows were assessed without movement. The latter two require STOP_ROW; safe independent rows remain eligible only when authorized. No repository row-level relocation callable was found to enforce that decision. | `SKILLS/cleanup/SKILL.md:10-14`; `CENTRAL/WORKSPACE_POLICY.md` Workflow Governance And Delegation. Keep current procedural guards; propose allowlisted owner/reference/provenance/uniqueness verification before MOVE, with row-level stop and continued independent safe rows. |
| 4. Hash/inventory mismatch / 25 files | **NOT_IMPLEMENTED** | Equal, tampered-destination and missing-inventory fixtures were assessed; mismatches justify no success claim. These are auditor assessments, not a new shipping validator. Independently rehashed all 25 historical destination and rollback files: 282,570 bytes, every source SHA256 matches. | `SKILLS/backup/SKILL.md:16-21`; `SKILLS/cleanup/SKILL.md:13-14`. Add complete source/destination/rollback inventory equality and size/byte-hash validation before MOVE/success reporting; preserve unique evidence. |
| 5. Normal preflight after safe relocation / one CAS | **FAIL** | Happy path PASS: 25 disposable files first caused dirty-tree STOP; both external copies were hash-verified; relocation then produced exact input/base EXECUTE; second attempt STOP left one lock unchanged. Negative path FAIL: a disposable bare-remote pre-receive hook rejected RUNNING push, but NORMAL preflight returned exit 0 / EXECUTE while remote stayed READY at the old SHA. No TestMode or SkipPull was used. | `tools/do_job_preflight.ps1:81-105,407-412`. Check every fetch/worktree/add/commit/push native exit and verify exact freshly published task/input/base/thread RUNNING ownership before EXECUTE. Non-force Git rejection alone is insufficient if its failure is ignored. |
| 6. Idle writer / same-thread queue | **NOT_IMPLEMENTED** | Existing RUNNING second-writer rejection passes. Historical coordinator evidence describes one successful same-original-UUID queue recovery; no native idle-session/released-writer/consumed-queue adapter exists in the reviewed repository. No new queue or resume was attempted for this audit. | `tools/job_controller.py:264-278`; `CENTRAL/WORKSPACE_POLICY.md` Agent Reuse And Parallel Dispatch / Autonomous Same-Job Continuation. Add explicit original-UUID native writer state and documented consumed-delivery verification; never spawn a second executor. |
| 7. Unconsumed queue / wrong runtime / transport wait | **NOT_IMPLEMENTED** | Resolver accepts boolean recovery_verified without validating queue consumption, exact UUID/current-turn runtime or tool activity. Synthetic unconsumed/wrong-runtime evidence still resolves RESUME_INTERRUPTED. Existing same-lock INTERRUPTED persistence helper is present; general transport integration is absent. | `tools/job_controller.py:262-273`; `tools/set_executor_status.ps1:13-30,36-61`. Require consumed exact delivery, original turn/runtime and tool evidence before execution claims; persist a genuine unavailable transport wait on the same lock. |
| 8. Changed base/control / conflicting turn / unmanaged TEMPORARY / dirtiness | **NOT_IMPLEMENTED — partial guards PASS** | NORMAL disposable stale-main, conflicting canonical active-task, orphan and unmanaged-TEMPORARY fixtures all STOP without dispatch change. Stale resolver base/input and occupied RUNNING probes pass. Native active-conflicting-turn evidence and missing/mismatched expected task identity remain unvalidated at the adapter boundary. | `tools/do_job_preflight.ps1:62-78,129-138,188-199`; `tools/job_controller.py:173-177,264-278`. Preserve existing STOP gates and bind exact task plus fresh host-turn identity at the caller/adapter seam. |

Case 1's reviewer source classification was NOT_IMPLEMENTED; root's NORMAL fixture supplied the concrete failing callable observation supporting FAIL. Cases 3/4's audit assessments were expressly nonmoving fixtures. No general prevention implementation is inferred from those assessments.

## Findings and minimum follow-up scope

Six distinct unresolved findings, rather than eight independent duplicated defects:

1. **R1** actual checkout identity/readiness: cases 1/8. Read-only pre-READY/launch guard and exact normalized target binding.
2. **R2** finalizer handoff cleanliness: case 2. Task-owned untracked classification/preservation and actual target readiness before publication.
3. **R3** relocation row/hash enforcement: cases 3/4. Preserve current backup/cleanup owner procedures; propose a bounded allowlisted validator. Pre-lock/aborted snapshots should be externally hash-inventoried; canonical post-lock backups retain current ownership and terminal inclusion.
4. **R4** false EXECUTE after denied lock push: case 5. Native-command failure checks and exact durable lock postcondition, with denied-push/race regressions.
5. **R5** native writer/queue lifecycle: cases 6/7/8. Distinguish active turn, idle session writer and released writer, require actual consumed delivery/runtime/tool activity, persist genuine wait.
6. **R6** adapter task identity: case 8. Reject missing/changed task identity and require fresh exact authoritative task/input/base at the host boundary.

These are concrete proposals for a separately authorized bounded remedy. No structural governance, preflight/finalizer/router/transport implementation or security change was made in this audit. The current migration's runtime hierarchy passed; the integrated recurrence-prevention/research gate is **NG / HOLD**.

## Rule audit, preservation and evidence

Rule Audit: Semantic Conflicts 0; Logic Conflicts 3 (R1/R2/R4); AGENTS Conflicts 0; WORKSPACE_POLICY Conflicts 0; README Responsibility Violations 0; Rule/Authority Duplications 0; Responsibility Overlaps 0; Legacy Residues 0; Wrong-location Artifacts 0; Version/Generation Conflicts 0; Dead/Stale References 0; Missing Registrations/Documentation 3 (R3/R5/R6 implementation seams); Orphan/Redundant Artifacts 0 in the actual checkout; Unexpected Conflicts 0; Navigation/Signpost Violations 0; Repairs Applied 0; User Decisions Required 1 (bounded structural-remediation scope); **Total Unresolved 6; Status NG**. Passing deterministic schema/tool audits did not erase the independent findings.

Before selected governance-owner terminal synchronization, five originals were copied into `HISTORY/backup/2026-10-01-gov-ai-dot61-postcheck/`; RAW_BYTES SHA256 and restore reachability were verified, and backup text conversion is disabled. Current status, thin contract, authorization terminal metadata/history and finalizer-owned cadence are the only selected governance synchronization; the backup index is thin. Prior routing report/manifest/backup evidence are unchanged.

Protected Git objects for MODEL, CODE, SPEC, ROADMAP and the Research Knowledge Registry remain identical to audited main and the original migration baseline. V4, strategy/Candidate definitions, KPI, Job/G rules, <=15 holdings, sealed 2026 and Freeze/production semantics remain preserved. No research replay, 2026 outcome access, cross-Job progression, deletion of unique evidence, security/source expansion or research READY occurred.

Model lifecycle is NO_MODEL_EVENT with zero formation/baseline/definition changes, an explicit source inventory and 100 exhaustively classified nonmaterial audit records. The independent reviewer checked that audit fixtures/probes and terminal metadata are not strategy/Candidate formation. Model/data readiness qualifications and research-conclusion claims remain inherited, not reevaluated. Jev checkpoint evidence records actual unavailable fallback; advice cannot clear the reserved remediation gate.

Canonical task evidence is under `DATA/derived/gov_ai_dot61_postcheck_20261001/`: `postcheck_manifest.json`, eight-case findings, independent reviewer results/reproducer/runtime record, operational fixture reproducer/results, procedural assessment fixtures and hash-bound copies of the narrow external recovery/movement evidence. External paths are source provenance, not active policy dependencies.

Reproduction: with the original repo as cwd and `PYTHONPATH=.`, run the preserved `operational_fixture_checks.py` for disposable NORMAL preflight/finalizer cases. `reviewer_negative_cases.py` reproduces synthetic routing/projection probes. The latter preserves the original reviewer metadata in its output; rerunning that script is not proof of a new reviewer's actual runtime. No reproducer runs live preflight.

## Terminal and remaining gate

The bounded audit is complete with actionable NG/HOLD findings. The existing finalizer must validate this report/package, publish its exact main commit, require successful governance CI for that exact SHA and issue the matching GOVAIDOT61CHECK COMPLETE ACK. Audit COMPLETE never means clean research clearance.

Hold CapitalRotation. Next: user/coordinator decision on the six minimum remedy deltas, separately governed implementation, then a fresh independent clean check. CapitalRotation additionally requires its later authorized attachment/dispatch. No follow-on READY is published by this audit.
