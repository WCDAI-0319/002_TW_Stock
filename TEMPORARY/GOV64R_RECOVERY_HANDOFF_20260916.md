# GOV64R Recovery Handoff

status: ACTIVE_RECOVERY_HANDOFF
task_id: GOV64R-FOUNDATION-CANONICALIZATION-AND-GUARDS-20260916
original_running_main_base: f7a863bcfc54763f63d0765acae1803a5d8c7cbc
observed_main_head_after_incident: 9fffb9b2b633316da989bbaa905c000934662e8a
uses_2026_outcomes: false

## Incident

After the GOV64R RUNNING lock was acquired, ChatGPT/PGT incorrectly acted as the repository executor and wrote directly to `main`. Those post-base commits did not follow the required ChatGPT-control-plane -> Codex/local-executor implementation boundary.

All GOV64R-related `main` changes after `f7a863bcfc54763f63d0765acae1803a5d8c7cbc` are unauthorized candidate work. They MUST NOT be used as the starting implementation for the formal GOV64R execution.

## Mandatory two-stage recovery

Resume the **same GOV64R RUNNING lock**. Do not create a second normal preflight lock. Do not force-reset, rewrite, squash, or erase Git history.

### Stage 0 — Reconciliation rollback to a clean base

This stage is mandatory and must PASS before any GOV64R canonicalization work is evaluated or reused.

1. Fetch current `main` and inspect the complete diff from `f7a863bcfc54763f63d0765acae1803a5d8c7cbc` to current HEAD.
2. Classify every post-base change. Identify the unauthorized direct-main GOV64R mutations and distinguish them from any independently legitimate post-base change, if one exists.
3. Create a normal, traceable reconciliation/revert commit on `main` that removes the unauthorized GOV64R direct-main mutations. Do **not** force-reset or rewrite history.
4. Verify that the active GOV64R-relevant scope after reconciliation is semantically/content-equivalent to the original running base `f7a863bcfc54763f63d0765acae1803a5d8c7cbc`, except for any independently legitimate change that is explicitly documented and proven unrelated.
5. The equivalence check must cover at minimum all active authority/index/workflow/test/tool paths touched by the unauthorized commits, and must confirm that ChatGPT-created foundation manifest/validator/tests/guards are not being silently retained as implementation input.
6. Record the incident commit range and reconciliation commit as provenance. Git history itself preserves the incident; do not retain unauthorized implementation merely to preserve evidence.
7. If clean-base equivalence cannot be proven, stop with evidence-backed BLOCKED. **Do not proceed to Stage 1.**

### Stage 1 — Fresh GOV64R execution from the reconciled clean checkpoint

Only after Stage 0 PASS:

1. Create the required recovery/GOV64R scoped backup following `SKILLS/backup/SKILL.md`.
2. Re-read the original `origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md` objective and current canonical authority from the reconciled checkpoint.
3. Re-derive and implement foundation canonicalization independently. Do not copy or assume correctness from the reverted ChatGPT-created implementation; historical diff may be consulted only as incident evidence or a candidate idea that must be independently justified.
4. Canonicalize model/reference-data authority, repo-contained vs external-hashed dependencies, stale generation/current wording, dead pointers, active absolute local paths, duplicate authority, and unregistered current artifacts.
5. Independently design and implement the Foundation Integrity Gate. It must fail closed without breaking legitimate dispatch lifecycle semantics or Windows checkout behavior.
6. Perform two verification passes:
   - forward/expected-file closure check;
   - independent reverse search for stale-generation markers, active absolute paths, dead pointers, duplicate authority, unregistered current artifacts, and external dependencies incorrectly presented as repo-contained.
7. Run rule audit and workspace hygiene. PASS requires Total Unresolved = 0 for the GOV64R governance scope.
8. Produce root-cause analysis identifying the workflow gap that allowed model freeze/data-index drift and the boundary violation that allowed ChatGPT/PGT to mutate `main`.
9. Add enforceable recurrence guards so future authority/foundation transitions cannot COMPLETE while canonical owners or reference-data closure are stale.
10. Only after fresh verification is green may GOV64R publish a durable result and terminal COMPLETE. Otherwise publish evidence-backed BLOCKED/FAILED.

## Important constraints

- Canonical Job1 freeze must remain `MODEL/JOB1_RESEARCH_FREEZE.yaml`; Job2 ownership remains `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` unless existing authority proves otherwise.
- JOB80/JOB82/TW-G3/JOB83 artifacts are evidence to inspect from the clean checkpoint; do not infer source/PIT completeness from downstream performance.
- TW-G formal historical gate remains blocked unless source/PIT evidence independently changes it. This governance task must not fabricate source/PIT completeness.
- Historical/cold evidence may retain historical absolute paths when clearly non-active; active authority/current reference manifests may not.
- Do not open 2026 strategy outcomes.
- Do not start Job2 Block A source acquisition, allocation, sizing, portfolio/NAV, or model-parameter research.
- Do not add agent/subagent/worker.

## Terminal expectation

A successful terminal result must separately prove:

1. `STAGE0_RECONCILIATION_ROLLBACK_PASS` — unauthorized direct-main GOV64R mutations were removed by a traceable commit and clean-base equivalence was verified; and
2. `STAGE1_FRESH_GOV64R_PASS` — foundation canonicalization and recurrence guards were freshly implemented and independently double-checked from the reconciled clean checkpoint.

If either proof is absent, GOV64R must not terminalize as COMPLETE.
