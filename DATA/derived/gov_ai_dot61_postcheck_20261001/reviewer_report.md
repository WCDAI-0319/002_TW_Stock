Independent review result: **NG / HOLD**. The published runtime hierarchy and manual authorization controls passed fresh negative checks. Several recurrence protections remain procedural or absent, and finalizer cleanliness is unenforced.

Reviewer: `/root/postcheck_reviewer` / Archimedes, UUID `01a0f52d-7d56-7d22-9cd1-9699f02bbd69`. Actual current-turn metadata independently confirms `gpt-6.1-sol`, `xhigh`, turn `01a0f52d-7e5e-7c62-bae4-38bda2e9f6b2`. Evidence: own rollout `C:/Users/User/.codex/sessions/2026/10/01/rollout-2026-10-01T09-56-34-01a0f52d-7d56-7d22-9cd1-9699f02bbd69.jsonl`, lines 1 and 8. This proves the recorded reviewer runtime; it does not expose backend internals.

Live `git ls-remote` independently confirmed main `33ab904fbde8c22ad22516f88b4a96ae4efb6930` and dispatch `b305325fc6b9228944ae2478cccbb5eb6db60c85`. The RUNNING state binds the approved task, original writer UUID, base and input `88c0fa202146376ac242210fc344c29017f427e5`. Prior COMPLETE ACK `601ad8bba6e03eea2e327170fa2a2c1822d51d77` was read directly. Protected-path diff from baseline to audited main was empty for MODEL, CODE, SPEC, ROADMAP and the research knowledge registry.

| Case | Independent disposition | Evidence and minimal proposed delta |
|---|---|---|
| 1. Dirty actual checkout / clean staging | **NOT_IMPLEMENTED** | `tools/do_job_preflight.ps1:16-17,129-138` checks its selected `$RepoPath`; it never binds that path to `execution_checkout`. Normal dirty-tree STOP exists, but actual-target readiness before READY/launch does not. Add a read-only actual-checkout identity/readiness guard before READY and launch. Root’s separate normal fixture demonstrates the consequence. |
| 2. Finalization orphan backup | **FAIL** | `tools/finalize_dispatch.ps1:39-43,93-126` and `tools/validate_terminal_evidence.ps1:9-83` contain no actual-worktree/untracked-cleanliness gate. Exact pushed SHA and ACK do not prove a clean handoff. Add task-owned artifact classification/preservation and actual checkout readiness before staging/publishing. Root’s fixture reproduction used explicitly stubbed validator/remote ACK dependencies; my finding is independently source-supported. |
| 3. Unique live reference / unknown provenance | **NOT_IMPLEMENTED** | `SKILLS/cleanup/SKILL.md:10-14` requires row classification, owner, references, uniqueness, hashes and rollback, including stopping ambiguous rows while continuing safe rows. Narrow inspection found no repository relocation/quarantine callable enforcing these checks. Preserve this procedural requirement; propose an allowlisted row-level guard before movement. |
| 4. Hash/inventory mismatch / all 25 bytes | **NOT_IMPLEMENTED** | `SKILLS/backup/SKILL.md:16-21` and `SKILLS/cleanup/SKILL.md:13-14` require inventory, destination/rollback hashes and restore reachability. No general relocation validator was found. Historical 25-file correctness is a separate evidence question handled by root; it cannot prove future mismatches stop movement/success claims. Add explicit inventory equality and byte-hash failure before success reporting. |
| 5. Exact normal preflight / one RUNNING CAS | **FAIL — source error handling** | Exact input/state comparison and non-force Git push exist at `tools/do_job_preflight.ps1:81-105`; successful normal behavior is covered by root’s fixtures. However, fetch/worktree-add/commit/push at lines 82,89,101,102 lack native-exit checks. A rejected push can leave the outer `try` at line 407 without throwing, then reach fetch/output at 408-412. Harmless native-exit reproduction confirmed exit 1 does not execute `catch`. I did **not** run a denied-push transaction. Require successful native commands plus an exact fresh published lock identity before EXECUTE. |
| 6. Idle writer conflict / same-thread queue | **NOT_IMPLEMENTED** | `tools/job_controller.py:264-278` protects a recorded RUNNING writer but models only ACTIVE/PENDING/INTERRUPTED. No native idle-session/released-writer/queue adapter was found. The migration manifest explicitly records “no host service/adapter added” and no connected Dot runtime exercise. Historical queue success must remain historical evidence. Add fresh original-UUID writer-state and consumed-delivery verification without a second executor. |
| 7. Queue not consumed / wrong runtime / real wait | **NOT_IMPLEMENTED** | `tools/job_controller.py:262-273` accepts a boolean `recovery_verified`; it does not validate queue consumption, UUID, actual turn runtime or tool activity. `tools/set_executor_status.ps1:13-30,36-61` can persist INTERRUPTED on the same lock, but no transport integration guarantees this. Bind resume/execution claims to consumed exact delivery and current-turn evidence; persist a genuine unavailable transport wait. |
| 8. Changed bases / active conflict / TEMPORARY / dirtiness | **NOT_IMPLEMENTED — composite case** | Base/input checks pass at `tools/job_controller.py:173-177` and normal preflight checks at `tools/do_job_preflight.ps1:62-78,129-138,188-199`. Active conflicting host turns are not modeled. The resolver also accepts missing task ID and ignores an `expected_task_id` mismatch. These are caller/adapter gaps, **not demonstrated normal-preflight bypasses**. Add fresh task/host-turn identity checks at the adapter boundary while preserving existing STOP gates. |

Fresh independent routing reproduction produced **79/79 passing regression checks**:

- 40 invalid manual authorization checks across all four profiles, through router and controller.
- 4 exact-scope grants, each retaining unverified activation without a host probe.
- 4 verified-unavailability fallbacks and 8 recommendation-only checks.
- 6 invalid host probes, 1 valid capability probe and 1 absent-probe check.
- 7 Dot/manual permission-equivalence checks.
- 2 stale identity checks, 1 occupied writer check and 1 same-lock resume check.
- 4 current-projection/drift checks.

Four additional deliberate coverage probes exposed the adapter gaps:

1. `task_id=None` → `START_READY`.
2. Mismatched `expected_task_id` → `START_READY`.
3. `active_conflicting_turn=True` → `START_READY`.
4. `queue_consumed=False`, wrong supplied runtime, but `recovery_verified=True` → `RESUME_INTERRUPTED`.

The router correctly rejects unknown host evidence, negative automatic availability, mismatched model/effort and malformed availability. A successful host capability probe records verified capability; current-turn activation still requires external metadata evidence. Exact-unit Astra/Pro authorization does not carry to another task/unit, and recommendations do not activate those profiles.

Reproducible external artifacts:

- `C:/Users/User/AppData/Local/Temp/twstock-postcheck-review-01a0f52d/routing_negative_cases.py`
  SHA256 `4edc6d96397c228878a6045c85f0465eb3023a5f9caccb9935358191cb205f04`
- `C:/Users/User/AppData/Local/Temp/twstock-postcheck-review-01a0f52d/routing_negative_results.json`
  SHA256 `9d56ead3c7f94551bb2f91f04c492b29a6247ec5233f56495a91aef426a07504`

I made no checkout changes and ran no preflight, lock acquisition, commit, push, relocation, research replay or 2026 outcome access. Structural deltas above are proposals only. The independent audit may complete with these findings; **the clean research gate remains held**.
