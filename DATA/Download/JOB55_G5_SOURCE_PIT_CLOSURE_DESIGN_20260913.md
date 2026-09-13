# JOB55 G5 Source/PIT Closure Design

## Objective
Close source/PIT eligibility for the exact 16 frozen JOB54 information-expansion concepts. This job certifies data eligibility only. It does not fit, tune, score, tournament, or promote G5.

## Architecture
Use one compact 16-row closure ledger as the working state. Preserve JOB54 candidate IDs exactly; no additions or replacements are allowed. Group candidates by shared source family so one source/archive/vintage investigation is reused across every consumer.

Follow the authoritative Reuse-First Agent Policy: resume useful same-domain workers with delta-only context; use at most two source/research lanes plus one coordinator (or equivalent). Do not broadly reread JOB39-JOB54. Open only the smallest exact artifact needed to support a source, semantic, PIT, or replay claim.

Shared evidence receives stable evidence IDs/hashes. Stage artifacts reference the ledger/evidence IDs instead of duplicating long narrative.

## Certification gate
A row is `CERTIFIED` only if all are closed:
1. exact source identity and evidence tier;
2. semantic non-redundancy plus canonical crosswalk;
3. auditable 2017-2025 archive coverage;
4. dated release/vintage chain;
5. causal decision-time `available_at` rule;
6. deterministic replay with path/hash;
7. no 2026 data.

Otherwise terminate the row as:
- `HARD_BLOCKED`: no authorized actionable route remains; record exact reason and reopen condition.
- `NEED_USER`: the only viable remaining route requires purchase, external/user authorization, credentialed access, vendor contact, or another prohibited action. Do not take that action.

Source policy remains `OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK`. Fail closed on uncertain identity, semantics, PIT/vintage, archive coverage, or replay.

## Continuous stages
- **Stage 0 — Inventory/route freeze:** recover the exact frozen JOB54 16-row inventory and build source-family route/consumer map. No replacement.
- **Stage 1 — Source/archive closure:** batch by source family and close source identity plus 2017-2025 archive coverage. Stop exploring a source family once all consumers are terminally classified for these gates.
- **Stage 2 — PIT/semantic/replay closure:** for surviving rows, close release/vintage, `available_at`, semantic crosswalk/non-redundancy, and deterministic replay.
- **Stage 3 — Terminal synthesis:** publish the compact ledger and one terminal recommendation. Stages are durable checkpoints, not approval gates; continue automatically under the same RUNNING lock unless genuinely blocked.

## Token-efficiency controls
- Reuse-first, delta-only agent context.
- Source-family batching; never investigate the same route independently per candidate.
- One central machine-readable ledger; stage reports are short hash/pointer summaries.
- No broad historical summaries or repo rescans.
- No replacement-candidate loop.
- Focused checks between stages; full rule audit, workspace hygiene, and Temporary Sweep only at terminal.
- No G5 model computation in this job.

## Terminal recommendation
Emit exactly one:
- `G5_SOURCE_CLOSURE_READY_FOR_RESEARCH`: at least one frozen concept is fully `CERTIFIED` with deterministic 2017-2025 replay.
- `G5_SOURCE_CLOSURE_NEEDS_USER_DECISION`: no row is certified and the only viable remaining route(s) require user/external authorization.
- `G5_SOURCE_CLOSURE_NO_CERTIFIED_SERIES`: no row is certified and no authorized actionable route remains.

Even if certified rows exist, JOB55 ends. A later user decision separately authorizes any G5 tournament.

## Hard boundaries
2026 remains sealed. No canonical TW-G3/RED/G4 behavior change; no G5 promotion; no Job2, allocation, sizing, NAV, PnL, Profit_Sum, release, or portfolio optimization; no purchase, vendor contact/inquiry, credentialed access, anti-bot bypass, or unrelated cleanup.
