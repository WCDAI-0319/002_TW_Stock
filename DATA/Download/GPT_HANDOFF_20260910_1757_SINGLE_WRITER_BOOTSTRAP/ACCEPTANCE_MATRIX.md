# Acceptance Matrix — Single-Writer Download Intake

Task ID: `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17`

| Area | Required result |
| --- | --- |
| Writer architecture | Codex/local is sole canonical writer; GPT writes only `DATA/Download/**` by repo contract. |
| User operation | Future flow remains `GPT handoff -> user says do job -> Codex intake + execute + push`. No separate intake command. |
| GPT package authority | Every Download package is `NON_CANONICAL_INGRESS` until local validation/canonicalization. |
| Canonical control files | `CENTRAL/CODEX_INPUT.md` and `CENTRAL/CODEX_JOB_STATE.md` are locally materialized from validated intake; GPT no longer writes them in normal flow. |
| Package cardinality | Exactly one valid unconsumed package for automatic intake; zero or multiple packages STOP. |
| Invalid package | Malformed/missing/mismatched package STOPs with no partial canonical mutation. |
| Path boundary | New GPT ingress transaction touching any non-Download path is rejected/STOPped under the post-migration workflow. |
| Knowledge preservation | Every package file/decision receives `CANONICALIZED`, `EVIDENCE_PRESERVED`, `SUPERSEDED_WITH_REASON`, `REJECTED_WITH_REASON`, or `DEFERRED_WITH_POINTER`. |
| Download cleanup | Package is removed only after durable ingestion; successful checkpoint requires Download empty. |
| Backup | Governance/workflow files backed up before first migration mutation using repo Backup Skill. |
| Tests | New intake behavior is tested with real temp filesystem/git behavior; malformed/multiple/dirty/active-task/path-boundary cases covered. |
| Existing tests | Full relevant repo suite passes with fresh output. |
| Watcher | Either accurately updated/tested for new ingress or explicitly documented as legacy/compatibility only; no false claim that it detects GPT Download handoffs. |
| Current project state | Job 1 CA review state preserved; no D23/TW-G/Rapid20/Job2/2026 work. |
| Rule Audit | Mandatory final audit after all implementation/docs/state changes. `PASS` only with `Total Unresolved = 0`. |
| Final push | Contains migration report, knowledge-ingest audit, Rule Audit PASS report, and no remaining Download package. |
| Completion | Exactly `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_READY_FOR_GPT_REVIEW` or `GOV_SINGLE_WRITER_DOWNLOAD_INTAKE_BLOCKED`; no auto-follow-on. |

## Non-negotiable regression scenarios

1. Valid Download-only handoff after migration must work through one `do job`.
2. Valid package must not require GPT to edit canonical READY files.
3. Two pending handoffs must STOP rather than choose one.
4. Invalid handoff must not partially modify canonical state.
5. Active canonical task must block concurrent intake.
6. Useful research content not directly executed must still be preserved or explicitly deferred before Download deletion.
7. Final Rule Audit runs after the migration changes, not before them.
