# GPT Handoff — Token-Efficiency Governance

task_id: GOV-TOKEN-EFFICIENCY-20260911-28

## Authority
Read only as needed:
- `AGENTS.md`
- `CENTRAL/WORKSPACE_POLICY.md`
- `CENTRAL/CURRENT_STATUS.md`
- `CENTRAL/ROADMAP.md`
- root `HANDOFF.md`
- `tools/do_job_preflight.ps1`
- `tools/gpt_dispatch_write_scope.ps1`
- latest Job27 blocker result

## Delta
Implement a durable `STORE_ONCE_REFERENCE_EVERYWHERE` workflow without changing model/research truth.

1. **Document ownership / no duplication**
   - formulas/contracts live only in canonical MODEL/SPEC authority;
   - machine data/tables live in CSV/JSON/derived artifacts;
   - job conclusion lives in one primary RESULT;
   - current state lives in `CURRENT_STATUS`;
   - `ROADMAP` stays structural, not a copy of current blockers;
   - root `HANDOFF` contains only next-session pointers/delta;
   - `OPEN_PROBLEMS` owns backlog only.
   Other surfaces reference paths/SHAs instead of copying long content.

2. **Delta-only handoffs**
   Default handoff = authority paths + exact delta + boundaries + acceptance. Do not restate frozen formulas/tables/contracts already present in repo. Full replacement text is allowed only when most of a target document is intentionally being rewritten.

3. **Minimal dispatch pair**
   `CODEX_INPUT.md` should contain only READY/task/repo/branch/dispatch_base/ingress/boundary/completion pointers. `CODEX_JOB_STATE.md` should contain only READY/task/input blob/dispatch base/target. Scope details belong in the single Download handoff.

4. **Incremental Read**
   For normal `Read`: latest commits first -> compare last-known executor commit to HEAD -> inspect changed files/sections -> open only evidence needed to validate those changes. Full README/AGENTS/SPEC/ROADMAP bootstrap is for a new/unknown workspace, explicit reset, or when the incremental evidence is insufficient.

5. **Results and tables**
   Prefer one primary job report plus machine-readable CSV/JSON evidence. Do not duplicate large matrices/tables into Markdown; report path, rows/counts, hash and conclusion instead.

6. **Scoped verification**
   Governance-only/doc-only jobs run governance/preflight/ownership/diff checks, not the full model suite unless cross-cutting code changed. Focused model/data changes run focused tests; full suite is required for freeze/release/cross-cutting changes.

7. **Backup scope**
   Backup only affected files/surfaces while preserving required directory structure/history metadata.

8. **Frozen authority**
   If a contract/table has a frozen path+hash, consume it directly. Do not re-research/recover/restate it unless verification fails or user explicitly reopens it.

9. **Mechanical payload guard**
   Extend normal preflight with concise dispatch-size checks. Defaults: `CODEX_INPUT.md` <= 2500 bytes; `CODEX_JOB_STATE.md` <= 1200 bytes; single handoff <= 5000 bytes. A larger handoff is allowed only with an explicit `payload_exception_reason:` in that handoff. Keep the existing GPT write-scope guard intact.

## Acceptance
- Governance docs encode the rules above without duplicating large existing authority text.
- Normal Codex preflight enforces dispatch payload limits and existing GPT write-scope restrictions.
- Tests cover size pass/fail/exception plus existing write-scope behavior.
- Existing model/data/current Job1 truth is unchanged.
- One concise result records what changed and measured before/after dispatch byte sizes.
- `DATA/Download/` is empty after completion.

Completion: `TOKEN_EFFICIENCY_GOVERNANCE_COMPLETE` or `TOKEN_EFFICIENCY_GOVERNANCE_BLOCKED`.
