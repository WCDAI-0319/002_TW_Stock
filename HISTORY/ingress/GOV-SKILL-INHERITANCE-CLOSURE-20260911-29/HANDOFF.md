# Delta — Run One -> Run Two Skill Inheritance Closure

Task: `GOV-SKILL-INHERITANCE-CLOSURE-20260911-29`

## Authority
- Run Two `CENTRAL/ROADMAP.md` Job 0 requires Skill Inheritance Audit for 10 Run One skills.
- Run One skill authority is READ ONLY: `WCDAI-0319/001_stock-strategy@3eaf096651849d3e6dc683afe5a3330b492987de:SKILLS/**`.
- Run Two authority: `CENTRAL/WORKSPACE_POLICY.md`, `README.md`, `AGENTS.md`, existing `SKILLS/**`, dispatch/preflight tools/tests.

## 1. Close 10-skill inheritance
Run One inventory: `backup`, `cleanup-research-artifacts`, `data`, `optimize`, `performance`, `profit_sum`, `release`, `research`, `rule_audit`, `workspace-hygiene`.

Produce one compact matrix: Run One skill, Run Two disposition/path, adaptation summary, dependency/Job ownership.

Existing Run Two skills: `backup`, `data`, `rule_audit`, `workspace-hygiene`.
- Compare and PRESERVE Run Two-adapted versions unless a concrete missing semantic is proven. Do not overwrite with Run One text.

Missing Run Two skills to adapt/add:
- `cleanup-research-artifacts`
- `research`
- `optimize`
- `performance`
- `profit_sum`
- `release`

Adapt to Run Two Job0-Job5 ownership, 2026 holdout, Run One read-only, current MODEL/DATA/RESULTS/HISTORY ownership, explicit user gates, and Job28 token-efficiency rules. Do not copy stale Run One paths/authority.

Preserve dependency semantics:
- `workspace-hygiene -> cleanup-research-artifacts`
- `research -> optimize -> performance -> user approval -> release`
- `profit_sum` is comparison/attribution, not optimization; align YEARLY_RESET with Run Two Job2 where applicable.
- No skill may silently cross Job ownership or open 2026 early.

## 2. TEMPORARY research-artifact lane
Add root `TEMPORARY/`, distinct from `DATA/Download/`.
- GPT may write `TEMPORARY/**`; canonical/model/code/result/governance remain forbidden except existing dispatch controls.
- Codex does not scan TEMPORARY during ordinary `do job` unless the active task explicitly references it.
- Maintain `TEMPORARY/MANIFEST.csv`: `path,created_at,topic,artifact_type,purpose,source_or_basis,status`.
- statuses: `TEMPORARY`, `PROMOTED`, `SUPERSEDED`, `DISCARDABLE`.
- Expand GPT write-scope guard/tests to allow `TEMPORARY/**`.

## 3. Mandatory Temporary Sweep
Trigger before:
- Job/phase freeze or close;
- next phase/job transition;
- major milestone close, final handoff/checkpoint;
- explicit user stage-consolidation request;
- Phase 2 execution of `cleanup-research-artifacts`.

Sweep: read manifest first; resolve every item to promote, archive/supersede with lineage, or discardable; never delete unique evidence; repair references after promotion. `unresolved > 0` blocks phase close and cleanup execution.

Cleanup keeps Run One two-phase approval. Planning may occur before sweep closure; move/archive/delete/slim execution may not. Cleanup may not directly delete TEMPORARY without disposition/mapping.

## 4. Skill-First Dispatch Contract
Add one authoritative section to `CENTRAL/WORKSPACE_POLICY.md`:
- **Skill owns HOW; dispatch owns WHAT.**
- If an applicable skill exists, dispatch references it instead of repeating its SOP.
- Default dispatch fields: `task_id`, `use_skills`, `authority`, `target`, `delta`, `boundaries`, `completion`.
- `use_skills` is ordered execution intent; task-specific exceptions must be explicit via `skill_exception` + reason.
- Missing referenced skill = preflight hard stop (`STOP: referenced skill not found`).
- Omitted SOP text does not make a referenced skill optional.
- `AGENTS.md` gets only a concise pointer to this contract; README/HANDOFF do not duplicate it.
- Extend preflight/tests to validate declared `use_skills` paths. Preserve Job28 payload-size limits.

## 5. Governance integration
- `workspace-hygiene` ACTIONABLE cleanup points to actual cleanup skill.
- Put each rule in one owner surface; use pointers elsewhere.
- Backup before governance/skill/architecture mutation.
- No model/data research truth changes.

## Verification
- 10/10 inheritance matrix classified; six missing skills exist as Run Two adapters; four existing skills not regressed.
- GPT guard accepts TEMPORARY and rejects canonical paths.
- normal preflight ignores TEMPORARY unless referenced.
- cleanup has Temporary Sweep pre-gate + explicit approval gate.
- Skill-First contract/preflight tests pass, including missing-skill hard stop.
- `DATA/Download/` empty after ingress archival.

## Final hard gate — Rule Audit
After all Job29 changes/tests, execute `SKILLS/rule_audit/SKILL.md`; repair then re-scan. `Total Unresolved = 0` is required. Record it in the single primary Job29 result.

## Completion
`SKILL_INHERITANCE_CLOSURE_COMPLETE` only if all verification passes and final Rule Audit PASSes with `Total Unresolved = 0`; otherwise `SKILL_INHERITANCE_CLOSURE_BLOCKED`.
