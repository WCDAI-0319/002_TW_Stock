# Delta — TEMPORARY research asset lane + Run One cleanup skill port

Task: `GOV-TEMPORARY-CLEANUP-GATE-20260911-29`

## Authority
- Run One cleanup authority (READ ONLY): `WCDAI-0319/001_stock-strategy@3eaf096651849d3e6dc683afe5a3330b492987de:SKILLS/cleanup-research-artifacts/SKILL.md`
- Run Two: `CENTRAL/WORKSPACE_POLICY.md`, `AGENTS.md`, `README.md`, `SKILLS/workspace-hygiene/SKILL.md`, `tools/gpt_dispatch_write_scope.ps1`, `tools/do_job_preflight.ps1` and their tests.

## Delta
1. Port/adapt the existing Run One `cleanup-research-artifacts` skill into Run Two as `SKILLS/cleanup-research-artifacts/SKILL.md`. Preserve its core semantics: current-state sync, two-phase approval, classify, backup/archive rather than delete research evidence, repoint references, signposts, verification. Adapt only paths/ownership to Run Two.
2. Add root `TEMPORARY/` as GPT research-artifact preservation lane, distinct from `DATA/Download/`.
   - GPT may write generated intermediate research files here immediately.
   - Codex must NOT read/scan `TEMPORARY/**` by default during normal `do job`.
   - Keep a compact `TEMPORARY/MANIFEST.csv` with at least: `path,created_at,topic,artifact_type,purpose,source_or_basis,status`.
   - Status vocabulary: `TEMPORARY`, `PROMOTED`, `SUPERSEDED`, `DISCARDABLE`.
3. Expand GPT dispatch write allowlist to include `TEMPORARY/**` in addition to the existing control pair and `DATA/Download/**`; keep all canonical/model/result/code surfaces forbidden to GPT.
4. Define mandatory `Temporary Sweep` triggers:
   - Job/phase freeze or close;
   - transition to next phase/job;
   - major research milestone close / final handoff or checkpoint;
   - explicit user request to consolidate stage outputs;
   - **before execution of `cleanup-research-artifacts` skill**.
5. Temporary Sweep behavior:
   - Read `TEMPORARY/MANIFEST.csv` first; do not blindly open every file.
   - Classify each unresolved item as promote to canonical durable path, archive/supersede with lineage, or discardable.
   - Never delete unique research evidence.
   - Produce a compact promotion/archive mapping and ensure canonical references are repaired.
   - `unresolved > 0` blocks phase close and blocks cleanup execution.
6. Cleanup hard pre-gate:
   - cleanup skill may plan while unresolved Temporary items exist, but Phase 2 execution (move/archive/delete/slim) MUST NOT start until Temporary Sweep finishes with unresolved=0.
   - cleanup must not directly delete `TEMPORARY/**` without the sweep disposition/mapping.
7. Make `SKILLS/workspace-hygiene/SKILL.md` hand off actual cleanup to `SKILLS/cleanup-research-artifacts/SKILL.md`, matching Run One semantics.
8. Keep Job28 token-efficiency rules: store once/reference everywhere, delta-only handoffs, incremental reads, compact dispatch. Do not duplicate large policy text across docs; place ownership rules once and reference them.

## Verification
- Tests prove GPT guard accepts `TEMPORARY/**` and rejects canonical paths.
- Tests/inspection prove normal preflight does not ingest TEMPORARY by default.
- Cleanup skill contains explicit Temporary Sweep pre-gate and preserves its two-phase user approval gate.
- Workspace policy/README/AGENTS contain concise pointers only, with no contradictory ownership.
- `DATA/Download/` empty at completion; archive this ingress.

## Completion
`TEMPORARY_CLEANUP_GATE_COMPLETE` or `TEMPORARY_CLEANUP_GATE_BLOCKED`.
