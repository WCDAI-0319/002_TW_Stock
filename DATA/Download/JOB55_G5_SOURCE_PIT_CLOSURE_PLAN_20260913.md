# JOB55 G5 Source/PIT Closure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close source/PIT eligibility for the exact 16 frozen JOB54 G5 information-expansion concepts and produce a deterministic terminal closure ledger for a later user decision.

**Architecture:** One compact 16-row closure ledger is the task state. Work is batched by source family, shared evidence is referenced once, and same-domain workers are reused with delta-only context. No G5 model fitting occurs.

**Tech Stack:** Existing repository Python/PowerShell research tooling, CSV/JSON/Markdown artifacts, Git.

**Spec:** `DATA/Download/JOB55_G5_SOURCE_PIT_CLOSURE_DESIGN_20260913.md`

## Global Constraints
- 2026 is sealed.
- Preserve exact JOB54 frozen candidate IDs; no additions or replacements.
- `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`; fail closed on unproven source/PIT/semantics.
- No purchase, vendor contact, credentialed access, or anti-bot bypass.
- No G5 fitting/tournament/promotion; no Job2 or portfolio work.
- Reuse-first/delta-only; source-family batching; no broad historical reread.

---

### Task 1: Freeze inventory and route map

**Produces:** Stage-0 compact inventory/route artifact and initialized 16-row closure ledger.

- [ ] Recover the exact 16 frozen JOB54 candidate rows using direct JOB54 pointers only.
- [ ] Assert stable IDs/count/families and no candidate replacement.
- [ ] Map each row to source-family route(s) and shared consumer evidence IDs.
- [ ] Record deterministic config/input hashes and 2026 rejection guard.
- [ ] Run focused inventory/freeze checks and persist Stage 0.

### Task 2: Batch source identity and archive closure

**Consumes:** Stage-0 frozen ledger/route map.

**Produces:** Stage-1 source/archive statuses and shared evidence records.

- [ ] Resume/reuse at most two source lanes plus coordinator where runtime supports it.
- [ ] Investigate each shared source route once and map findings to every consumer.
- [ ] Close source identity/tier and auditable 2017-2025 archive coverage for every row.
- [ ] Mark rows `HARD_BLOCKED` or `NEED_USER` immediately when the exact terminal condition is proven; do not replace them.
- [ ] Stop work on a source family when all its consumers are terminal for Stage-1 gates.
- [ ] Run focused closure consistency checks and persist Stage 1 as a compact hash-linked summary.

### Task 3: Certify PIT, semantics, and replay

**Consumes:** Only Stage-1 survivors.

**Produces:** Stage-2 terminal row classifications and replay evidence for any certified rows.

- [ ] Prove dated release/vintage chain and causal decision-time `available_at` for each survivor.
- [ ] Prove semantic non-redundancy and canonical crosswalk.
- [ ] Materialize deterministic 2017-2025 replay only for rows that pass preceding gates.
- [ ] Hash replay outputs and assert zero 2026 observations.
- [ ] Assign every one of the 16 rows exactly one terminal state: `CERTIFIED`, `HARD_BLOCKED`, or `NEED_USER`, with exact reason/reopen condition.
- [ ] Run focused PIT/replay checks and persist Stage 2.

### Task 4: Terminal synthesis and verification

**Produces:** Stage-3 terminal result, synchronized CURRENT_STATUS/Next Gate, terminal checkpoint and ACK.

- [ ] Validate ledger count/IDs, source-evidence reuse, deterministic hashes, no replacement, and no G5 model fitting.
- [ ] Emit exactly one terminal recommendation: `G5_SOURCE_CLOSURE_READY_FOR_RESEARCH`, `G5_SOURCE_CLOSURE_NEEDS_USER_DECISION`, or `G5_SOURCE_CLOSURE_NO_CERTIFIED_SERIES`.
- [ ] Make the next user gate explicit: any G5 tournament requires separate authorization even if rows are certified.
- [ ] Run terminal rule audit, workspace hygiene, Temporary Sweep, relevant tests, and diff checks.
- [ ] Synchronize `CENTRAL/CURRENT_STATUS.md` current truth and first Next Gate to JOB55.
- [ ] Push only the terminal main checkpoint and publish matching gpt-dispatch terminal ACK.
