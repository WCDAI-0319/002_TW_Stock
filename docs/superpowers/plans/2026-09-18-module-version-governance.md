# Module Version Governance Implementation Plan

Status: `SUPERSEDED_BY_GOV69R__HISTORICAL_PLANNING_CONTEXT_ONLY`

This dated plan records the pre-GOV69R implementation intent. It is not an
active instruction or authority; `MODEL/ARCHITECTURE.md`,
`MODEL/LATEST_MODEL.md`, `CENTRAL/WORKSPACE_POLICY.md`, and the completed GOV68R/GOV69R results own current truth.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish the module-version architecture with a fail-closed legacy migration gate, without bulk model migration.

**Architecture:** `MODEL/ARCHITECTURE.md` defines the semantic architecture; `MODEL/LATEST_MODEL.md` is the future composition pointer. Until a module pilot creates complete snapshots, `LATEST_MODEL` deliberately declares a migration gate and a small audit tool rejects claims of cutover while allowing governance CI to confirm that the gate is present.

**Tech Stack:** Markdown/YAML authority, Python 3.12 standard library, unittest, GitHub Actions.

**Spec:** `origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md` for `GOV68R-MODULE-VERSION-VALIDATION-GOVERNANCE-20260918`.

## Global Constraints

- No bulk MODEL migration, research, formula/threshold change, data acquisition, or 2026 outcome use.
- No Candidate/Version/Data registry; Module Version snapshots live inside their module and LATEST is only composition.
- A user alone approves candidate formation and freeze promotion.
- Commit only after scoped backup and focused tests.

### Task 1: Define migration gate and promotion transaction

**Files:** Modify `MODEL/ARCHITECTURE.md`, `MODEL/LATEST_MODEL.md`, `SKILLS/validation/SKILL.md`, `CENTRAL/WORKSPACE_POLICY.md`.

- [ ] State Module → complete Version snapshot → LATEST composition semantics, candidate reminder, user approval, and direct-write prohibition.
- [ ] Declare the current legacy representation as `MIGRATION_GATE_ACTIVE`, not compliant cutover truth.
- [ ] Describe candidate/freeze validation as the required end-to-end transaction.

### Task 2: Add audit guard with test-first coverage

**Files:** Create `tests/test_model_version_audit.py`; create `tools/model_version_audit.py`; modify `.github/workflows/governance.yml`.

- [ ] Write tests proving legacy gate is reported as guarded, a missing LATEST composition fails, and a dangling target Version fails.
- [ ] Run tests and observe failures because the audit does not exist.
- [ ] Implement only the parser/checks needed for migration-gate and cutover representations; derive modules from LATEST, never a hard-coded owner list.
- [ ] Run tests green and add the gate-safe audit to governance CI.

### Task 3: Map, audit, and checkpoint

**Files:** Create GOV68R result and migration map under `RESULTS/`; modify `CENTRAL/CURRENT_STATUS.md`; update backup verification note.

- [ ] Map Select, Entry, Profit, Exit, G, Crash, Recovery, Allocation/M, Sizing, Portfolio/Execution, M50, and Rapid20 to Version Freeze/Candidate/evidence/pointer/job pin targets.
- [ ] Run forward/reverse checks, Rule Audit, hygiene, ownership audit, and diff check.
- [ ] Commit/push only the governance closure and interrupt on the exact candidate SHA for remote CI.
