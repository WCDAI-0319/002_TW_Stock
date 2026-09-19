# GOV78R workflow and skill integration v2

Task ID: `GOV78R-WORKFLOW-SKILL-INTEGRATION-V2-20260919`

Status: `COMPLETE`

Completion: `GOV78R_WORKFLOW_SKILL_INTEGRATION_V2_COMPLETE`

## Decision

Project-local TW_Stock skills are now the project-domain procedures. Global
methods remain supporting execution methods, and GPT/coordinator planning is
not auto-routed into a Codex HITL flow. No domain skill directory or task class
was added.

Candidate is one autonomous lifecycle concept inside an authorized active Job
Contract. Validation may validate a Candidate without user approval, but it
does not Freeze, Release, or make it current. Freeze, irreducible material
trade-offs, and cross-Job transitions remain user-owned.

## Lifecycle

The current workflow is:

`research/data -> optimize -> Candidate -> validation -> profit_sum/performance as applicable -> iterate optimize when evidence warrants -> finalist Candidate(s) -> GPT coordinator review -> user Freeze -> validation Freeze profile -> release`

`profit_sum` is the Job2 stacked portfolio/yearly-reset lens. Performance
evaluates a fixed Candidate/package without tuning. Validation owns structural,
reproducibility, Version, dependency, PIT, trust, reference, audit, and CI
integrity; it is not performance evaluation.

## Targeted repairs

- `optimize`: adds hypothesis/success-criteria/baseline and attributable-delta
  discipline while expressly allowing recursive Job2 B--G full-stack iteration.
  Job1 Select/Entry/Profit/Exit and Job4's cross-boundary ownership remain
  hard limits.
- `validation`: removes the old user-approved-Candidate prerequisite, retains
  strict explicit-user-approval Freeze validation, and preserves current/frozen
  truth when a latest snapshot contains Candidates.
- `performance`: evaluates a fixed Candidate/package without tuning, promotion,
  Freeze, or Release.
- `profit_sum`: makes Job2 `YEARLY_RESET` the primary 2017--2025 basis: each
  year begins at NT$1,000,000 and reports year-end value and yearly return;
  MDD, utilization, idle cash, turnover, opportunity loss, and crash/recovery
  diagnostics are secondary.
- `research`: hands evidence-backed hypotheses to optimize, not directly to
  validation, Freeze, or release. `data` and `release` required no change.
- Router v2 preserves legacy task-class identifiers but removes automatic
  `grill-with-docs`, `to-spec`, and `to-tickets` routing. Explicit project
  procedures resolve before global execution methods.
- Architecture and workspace policy now use the unified Candidate lifecycle
  without a special managed/user-gated Candidate state.

## Boundaries preserved

No functional module topology, Module Version composition, Job1 frozen rule,
G formula/state/source gate, Roadmap ownership, DATA trust state, or 2026 seal
changed. No strategy evaluation, PnL/NAV, source acquisition, or 2026 outcome
was used.

## Verification

- Focused workflow/skill and router/architecture-review regression tests: PASS.
- Candidate validation/freeze, fixed-performance, Job2 recursive-optimization,
  yearly-reset, no-duplicate-skill, and no-Codex-planning-flow regressions: PASS.
- Dispatch, terminal-workflow, and module-dependency regression suite: PASS.
- Module cutover, exact G / Market Safety dependency, model-reference, and
  repository-ownership audits: PASS.
- `git diff --check`: PASS.

## Rule audit

| Audit item | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues presented as current | 0 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 1 |
| User Decisions Required | 0 |
| Total Unresolved | 0 |

Status: `PASS`.

## Workspace hygiene

Status: `OK`. The task's tracked changes are limited to scoped skills,
workflow/router/architecture authority, tests, result, and backup evidence.
`DATA/Download/` contains no files; pre-existing empty ignored handoff
directories have no canonical ingress content and were not modified.
