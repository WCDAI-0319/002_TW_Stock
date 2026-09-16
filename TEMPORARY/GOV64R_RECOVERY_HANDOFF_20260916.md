# GOV64R Recovery Handoff

status: ACTIVE_RECOVERY_HANDOFF
task_id: GOV64R-FOUNDATION-CANONICALIZATION-AND-GUARDS-20260916
original_running_main_base: f7a863bcfc54763f63d0765acae1803a5d8c7cbc
observed_main_head_after_incident: 9fffb9b2b633316da989bbaa905c000934662e8a
uses_2026_outcomes: false

## Incident

After the GOV64R RUNNING lock was acquired, ChatGPT/PGT incorrectly acted as the repository executor and wrote directly to `main`. Those post-base commits did not follow the required ChatGPT-control-plane -> Codex/local-executor implementation boundary.

Treat every `main` change after `f7a863bcfc54763f63d0765acae1803a5d8c7cbc` that belongs to GOV64R as **untrusted candidate work** until independently reconciled by the Codex/local executor. Do not assume correctness merely because the files or tests exist.

## Recovery rule

Resume the **same GOV64R RUNNING lock**. Do not create a second normal preflight lock and do not force-reset or rewrite Git history.

1. Fetch current `main` and inspect the complete diff from the original running base `f7a863bcfc54763f63d0765acae1803a5d8c7cbc` to current HEAD.
2. Preserve the incident trail. Create a recovery-scoped backup/checkpoint before any further canonical mutation, following `SKILLS/backup/SKILL.md`.
3. Re-evaluate the entire original `CENTRAL/CODEX_INPUT.md` objective from source authority. Existing post-base changes may be retained only after independent verification; repair or supersede anything incorrect/incomplete.
4. Explicitly verify model/reference-data canonicalization, repo-contained vs external-hashed dependency classification, stale generation/current wording, dead pointers, active absolute local paths, duplicate authority, and unregistered current artifacts.
5. Independently verify the proposed `Foundation Integrity Gate` design. It must fail closed without breaking legitimate dispatch lifecycle semantics or Windows checkout behavior.
6. Run the original required two verification passes plus repository rule audit and workspace hygiene. Do not accept a prior ChatGPT-created PASS claim as evidence.
7. Investigate root cause at workflow level and ensure the recurrence guard closes the actual boundary failure: ChatGPT/PGT may author only control-plane state; Codex/local executor owns `main` implementation.
8. Only after fresh verification is green may GOV64R publish a durable result and terminal COMPLETE. Otherwise publish evidence-backed BLOCKED/FAILED.

## Important known observations to re-check, not trust

- Canonical Job1 freeze should remain `MODEL/JOB1_RESEARCH_FREEZE.yaml` and Job2 ownership should remain `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml`.
- JOB80/JOB82/TW-G3/JOB83 artifacts exist in repo, but some historical source manifests contain machine-local paths and some source dependencies are genuinely external/not repo-contained.
- TW-G formal historical gate remains blocked; this governance recovery must not fabricate source/PIT completeness.
- Historical/cold evidence may retain historical absolute paths when clearly non-active; active authority/current reference manifests may not.
- Do not open 2026 strategy outcomes.
- Do not add agent/subagent/worker.

## Terminal expectation

A successful terminal result must state both:

- foundation canonicalization/integrity result; and
- recovery result confirming the unauthorized direct-main changes were independently audited/reconciled rather than silently accepted.
