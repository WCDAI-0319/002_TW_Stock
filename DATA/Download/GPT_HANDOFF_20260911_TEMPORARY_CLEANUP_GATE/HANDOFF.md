# Delta — Run One -> Run Two Skill Inheritance Closure

Task: `GOV-SKILL-INHERITANCE-CLOSURE-20260911-29`

## Authority
- Run Two `CENTRAL/ROADMAP.md` Job 0 requires Skill Inheritance Audit for 10 Run One skills.
- Run One skill authority is READ ONLY at `WCDAI-0319/001_stock-strategy@3eaf096651849d3e6dc683afe5a3330b492987de:SKILLS/**`.
- Run Two authority: `CENTRAL/WORKSPACE_POLICY.md`, `README.md`, `AGENTS.md`, existing `SKILLS/**`, dispatch/preflight tools and tests.

## 1. Close the 10-skill inheritance audit
Run One inventory:
`backup`, `cleanup-research-artifacts`, `data`, `optimize`, `performance`, `profit_sum`, `release`, `research`, `rule_audit`, `workspace-hygiene`.

Produce one compact inheritance matrix with: Run One skill, Run Two disposition, Run Two path, adaptation summary, dependency/Job ownership.

Existing Run Two skills:
- `backup`
- `data`
- `rule_audit`
- `workspace-hygiene`

For these four: compare against Run One and PRESERVE the Run Two-adapted version unless a concrete missing semantic is proven. Do not overwrite them with Run One text.

Missing Run Two skills to adapt and add:
- `cleanup-research-artifacts`
- `research`
- `optimize`
- `performance`
- `profit_sum`
- `release`

Do not verbatim-copy stale Run One paths/authority. Adapt to Run Two Job0-Job5 ownership, 2026 holdout, Run One read-only boundary, current MODEL/DATA/RESULTS/HISTORY ownership, explicit user gates, and Job28 token-efficient `store once, reference everywhere` rules.

Minimum dependency semantics to preserve:
- `workspace-hygiene -> cleanup-research-artifacts`
- `research -> optimize -> performance -> user approval -> release`
- `profit_sum` is comparison/attribution, not rule optimization; align yearly-reset behavior with Run Two Job 2 where applicable.
- Research/optimize/performance/release must not silently cross Run Two Job ownership or open 2026 early.

## 2. TEMPORARY research-artifact lane
Add root `TEMPORARY/` as GPT-generated intermediate research artifact preservation, distinct from `DATA/Download/`.
- GPT may write `TEMPORARY/**`; canonical/model/code/result/governance surfaces remain forbidden except existing dispatch controls.
- Codex does not read/scan TEMPORARY by default during ordinary `do job`.
- Maintain compact `TEMPORARY/MANIFEST.csv`: `path,created_at,topic,artifact_type,purpose,source_or_basis,status`.
- statuses: `TEMPORARY`, `PROMOTED`, `SUPERSEDED`, `DISCARDABLE`.
- Expand GPT write-scope guard/tests to allow `TEMPORARY/**`.

## 3. Mandatory Temporary Sweep
Trigger before:
- Job/phase freeze or close;
- next phase/job transition;
- major research milestone close, final handoff or checkpoint;
- explicit user stage-consolidation request;
- **Phase 2 execution of `cleanup-research-artifacts`**.

Sweep rules:
- read manifest first, not every artifact blindly;
- resolve each item to promote, archive/supersede with lineage, or discardable;
- never delete unique research evidence;
- repair canonical references after promotion;
- unresolved > 0 blocks phase close and cleanup execution.

Cleanup keeps the Run One two-phase approval model. Planning may occur before sweep closure; move/archive/delete/slim execution may not. Cleanup may not directly delete TEMPORARY without disposition/mapping.

## 4. Governance integration
- Update `workspace-hygiene` so ACTIONABLE cleanup points to the actual cleanup skill.
- Put rules in their single owning surfaces; README/AGENTS/HANDOFF should use concise pointers, not duplicate policy.
- Backup before governance/skill/architecture mutation.
- No model/data research truth changes in this Job.

## Verification
- 10/10 inheritance matrix has no unclassified skill.
- Six missing skills exist as Run Two adapters and pass path/ownership review.
- Four existing skills are not regressed by Run One overwrite.
- GPT guard accepts TEMPORARY and still rejects canonical paths.
- normal preflight ignores TEMPORARY unless active task explicitly references it.
- cleanup has Temporary Sweep hard pre-gate plus explicit user approval gate.
- `DATA/Download/` empty after ingress archival.

## Final hard gate — Rule Audit
After all Job29 changes and tests, execute `SKILLS/rule_audit/SKILL.md` over the resulting governance/skills/workflow/file architecture. Re-scan after repairs. `Total Unresolved` must equal `0`; otherwise Job29 is BLOCKED. Record the final rule-audit result in the single primary Job29 result.

## Completion
`SKILL_INHERITANCE_CLOSURE_COMPLETE` only if all verification passes and final Rule Audit PASSes with `Total Unresolved = 0`; otherwise `SKILL_INHERITANCE_CLOSURE_BLOCKED`.
