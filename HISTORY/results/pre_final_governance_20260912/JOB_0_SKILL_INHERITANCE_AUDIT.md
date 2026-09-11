# Job 0 Skill Inheritance Audit

Status: IN_PROGRESS

## Scope

This audit classifies Run One repo-local skills for possible Run Two inheritance.

No skill was copied into `SKILLS/` by this audit. Copying or patching skills should be a separate scoped action after this audit is accepted or after Job 0 conclusion.

## Audit Table

| Run One skill | Initial classification | Run Two fit | Required patch before active inheritance |
| --- | --- | --- | --- |
| `backup` | `COPY_WITH_PATCH` | High. Run Two already requires backups before governance/workflow/file-architecture mutation. | Replace Run One naming, add Run Two paths, align manifest format with current `HISTORY/backup/`, include Genesis/standard-tool backup conventions. |
| `cleanup-research-artifacts` | `COPY_WITH_PATCH` | High later. Useful once Job 0 produces enough research artifacts or when slimming inherited evidence. | Remove Run One-specific references, preserve Run Two `DATA/Initials/` local-only rule, align active authority map. |
| `data` | `COPY_WITH_PATCH` | High. Strong fit for source manifests, PIT certification, available_at rules, and data requests. | Replace legacy project name, align development range and 2026 holdout, add Run Two annual zip packages and Run One read-only evidence boundary. |
| `optimize` | `COPY_WITH_PATCH` | Medium later. Useful for Job 1+ but must not run during Job 0. | Reframe around Run Two Job 1-4 roadmap, remove Canonical Run One assumptions, preserve no-2026/no-posthoc/no-accepted-path rules. |
| `performance` | `COPY_WITH_PATCH` | Medium later. Useful after frozen candidates exist. | Align with Run Two 0050 Total Return contract and Job 2/3/5 portfolio conventions; prohibit official claims before release gate. |
| `profit_sum` | `COPY_WITH_PATCH` | Medium later. Useful for yearly reset and attribution summaries. | Align with Run Two annual target, `0050 Total Return`, NT$1,000,000 yearly reset, and diagnostic-vs-formal labels. |
| `release` | `COPY_WITH_PATCH` | Low now, high later. Only after user-approved candidate promotion. | Replace Run One Canonical top-level YAML assumptions with Run Two release/version architecture once defined. |
| `research` | `COPY_WITH_PATCH` | Medium later. Useful for scoped diagnosis/candidates after Job 0. | Align module names and Run Two gates; prevent accidental broad optimization or 2026 use. |
| `rule_audit` | `COPY_WITH_PATCH` | High now. Needed after governance/architecture changes. | Update authority inputs to Run Two files and optionally provide/port deterministic helper if useful. |
| `workspace-hygiene` | `COPY_WITH_PATCH` | High now. Useful for checkpoint readiness and untracked/ignored inspection. | Update retired-location examples and Run Two folder roles; keep audit-only boundary. |

## Do Not Inherit As-Is

No Run One skill should be copied as-is during Job 0 because each contains at least one Run One-specific project name, Canonical architecture assumption, path convention, or phase boundary.

## Recommended Initial Inheritance Order

1. `backup`
2. `rule_audit`
3. `workspace-hygiene`
4. `data`

Defer `research`, `optimize`, `performance`, `profit_sum`, and `release` until the Run Two architecture proposal and Job 1-5 contracts are accepted.

## Current Decision Need

Job 0 should recommend patched Run Two local skills, but active copying should remain a user-approved follow-up unless a later task explicitly asks to install them.
