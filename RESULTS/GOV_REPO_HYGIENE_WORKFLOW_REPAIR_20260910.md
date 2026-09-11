# Governance Repo Hygiene And Workflow Repair

Status: `GOV_REPO_HYGIENE_WORKFLOW_READY_FOR_GPT_REVIEW`

## Outcome

The original lightweight workflow is preserved:

`GPT writes CENTRAL/CODEX_INPUT.md + matching CENTRAL/CODEX_JOB_STATE.md + optional DATA/Download payload -> user says do job -> Codex pulls/preflights -> Phase 0 consumes all Download ingress -> substantive task -> tests -> Rule Audit when required -> push -> STOP`

`CENTRAL/CODEX_INPUT.md` remains the sole human-readable formal dispatch inbox. The superseded `GOV-SINGLE-WRITER-DOWNLOAD-INTAKE-20260910-17` translation-layer design was not implemented. `DATA/Download/` remains temporary ingress only and is empty.

## Moves And Retentions

Moved with provenance preserved:

| From | To | Reason |
| --- | --- | --- |
| `CENTRAL/BOOTSTRAP_AUDIT.md` | `RESULTS/BOOTSTRAP_AUDIT.md` | completed audit evidence |
| `CENTRAL/DECISION_LOG.md` | `HISTORY/logs/DECISION_LOG.md` | historical decision stream |
| `CENTRAL/EXECUTION_LOG.md` | `HISTORY/logs/EXECUTION_LOG.md` | historical execution stream |
| `CENTRAL/JOB1_G_CONDITIONING_DELTA_20260910.md` | `HISTORY/decisions/JOB1_G_CONDITIONING_DELTA_20260910.md` | dated approval provenance, no longer parallel authority |
| `tools/run_monster50_ca_accounting_closure.py` | `CODE/monster50/run_ca_accounting_closure.py` | Monster50 research runner |
| `tools/run_monster50_data_foundation_audit.py` | `CODE/monster50/run_data_foundation_audit.py` | Monster50 research runner |
| `tools/run_monster50_research_proxy.py` | `CODE/monster50/run_research_proxy.py` | Monster50 research runner |
| `tools/run_monster50_tuning.py` | `CODE/monster50/run_tuning.py` | Monster50 research runner |
| `tools/run_rapid20_recovery.py` | `CODE/rapid20/run_recovery.py` | Rapid20 research runner |
| `DATA/Download/GPT_HANDOFF_20260910_1800_REPO_HYGIENE_WORKFLOW_REPAIR/` | `HISTORY/ingress/GPT_HANDOFF_20260910_1800_REPO_HYGIENE_WORKFLOW_REPAIR/` | consumed non-canonical ingress evidence |

The complete pre-change surface is recoverable at `HISTORY/backup/2026-09-10T18-45-00+08-00-gov-repo-hygiene-workflow-repair/`; its manifest records 28 files with byte counts and SHA256 values.

## Active Ownership

Final `CENTRAL/` inventory:

| File | Responsibility |
| --- | --- |
| `SPEC.md` | objective and global hard constraints |
| `ROADMAP.md` | approved Job sequence and gates |
| `CURRENT_STATUS.md` | current mainline state and blockers |
| `OPEN_PROBLEMS.md` | non-mainline backlog |
| `WORKSPACE_POLICY.md` | workflow, folder ownership, Git, backup, audit, ingress |
| `CODEX_INPUT.md` | sole human-readable dispatch inbox |
| `CODEX_JOB_STATE.md` | matching machine transaction state |
| `DISCUSSION_BRIEF.md` | concise current decision/recovery aid |

Final `tools/` inventory:

| File | Responsibility |
| --- | --- |
| `do_job_preflight.ps1` | branch/hash/dirty/Class-C dispatch protection |
| `watch_codex_input.ps1` | optional manual-inbox watcher |
| `repository_ownership_audit.py` | deterministic governed-folder inventory/violation check |
| `README.md` | tool ownership map |

All active references to the five former runner paths and the former CENTRAL G-delta path were repaired. Historical Run One references remain explicitly Run One evidence. The approved daily-G fingerprint, source/coverage fail-closed rules, daily-ledger fields, no-alpha-outcome rule, calendar-year prohibition, and Job 1/Job 2 boundary are now durable in `MODEL/MODULE_CONTRACTS.md`.

## Verification

- Initial ownership regression: 9 violations (four CENTRAL artifacts, five research runners); after repair: `PASS`, zero violations.
- Runner verification: all five relocated files compiled and imported successfully; no runner `main()` was executed and no research output was generated.
- Preflight regression: dispatch-only -> `A_DISPATCH_ONLY`; dispatch+ingress -> `B_DISPATCH_PLUS_INGRESS`; unrelated Class C -> STOP; branch mismatch -> STOP; dirty tree -> STOP. `tools/do_job_preflight.ps1` is byte-unchanged from backup (`SHA256 31fe0c51...`) and retains its explicit state-hash mismatch STOP condition.
- Complete suite: `python -m unittest discover -v` -> `Ran 90 tests` / `OK`.
- `CENTRAL/CODEX_INPUT.md` final blob matches `CENTRAL/CODEX_JOB_STATE.md`.
- `DATA/Download/` has zero files.
- Run One has no tracked-file change; its pre-existing untracked `tmp_out/` was untouched.
- 2026 boundaries and all model parameters are unchanged.

The final Rule Audit is recorded in `RESULTS/GOV_REPO_HYGIENE_WORKFLOW_RULE_AUDIT_20260910.md` with `PASS` and `Total Unresolved = 0`.

## Remaining Research Blocker

Outside this governance task, Job 1 still lacks official historical corporate-action entitlement terms for 111 affected events. Seventy trade paths and 250 label paths remain source-missing fail-closed. Whether CA-censored research may proceed remains a separate GPT/user decision. No follow-on is authorized here.
