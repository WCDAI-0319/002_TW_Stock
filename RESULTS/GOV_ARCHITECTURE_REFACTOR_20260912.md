# GOV Architecture Refactor — 2026-09-12

Task: `GOV-ARCHITECTURE-REFRACTOR-20260912`
Terminal status: `GOV_ARCHITECTURE_REFACTOR_COMPLETE`

## Delivered architecture

- `CURRENT_STATUS` is the sole human-readable mutable project-state owner. `HANDOFF` and `DISCUSSION_BRIEF` are explicitly recovery/discussion aids; `LATEST_MODEL` identifies only frozen-model status and points mutable progress back to `CURRENT_STATUS`.
- `WORKSPACE_POLICY` now gives one owner for each mutable category: current state, dispatch instruction, dispatch execution state, model rules, data semantics/PIT, source provenance, terminal results, and durable history.
- `origin/gpt-dispatch` is authoritative only for its input pair, `DATA/Download/**`, and `TEMPORARY/**`; its inherited repository snapshot is non-authoritative. Main never checks out or merges the dispatch branch.
- `do job` is now `READY → durable RUNNING lock → continuous task execution → durable main checkpoint → terminal ACK`. It validates the exact base only at task start, rejects a second executor while RUNNING without rewriting controls, and does not self-stale after legal task-owned commits.
- Payload-size bureaucracy and mandatory feasibility were removed. Integrity, starting-base, declared-path, required-skill, and write-scope checks remain. A declared feasibility proof is still validated when supplied.
- ACK now requires a matching RUNNING state and writes matching COMPLETE, BLOCKED, or FAILED control state without a UTF-8 BOM. BLOCKED/FAILED need task-bound evidence committed on main; replay cannot ACK again.
- Normal inbound lifecycle is `Download → TEMPORARY if needed → canonical location or delete`. New consumed transport is not sent to `HISTORY/ingress`.

## Legacy ingress classification

| Existing path class | Count | Classification | Disposition |
| --- | ---: | --- | --- |
| Named historical governance/research handoff directories (`GOV-*`, `GPT_HANDOFF_*`, `JOB1-*`) | 16 directories / 20 files | `KEEP_LEGACY_TRANSPORT_RECORD` | Retained: they are dated recovery/decision records and their independent deletion safety is not proven by this maintenance task. They are not a future workflow lane. |
| `HISTORY/ingress/tw_g_gpt_handoff_20260910/` | 30 files | `KEEP_ACTIVE_LEGACY_EVIDENCE` | Retained byte-for-byte because the active TW-G foundation code and regression test resolve this package. |

No uncertain or unique evidence was deleted. `HISTORY/ingress` is therefore a classified legacy archive, not a required normal-flow destination.

## Boundaries preserved

Run One remains read-only. Job34 raw cache/evidence and non-canonical blocked checkpoint remain unchanged. No Job2 work, 2026 outcome access, research retuning, allocation, sizing, NAV, performance, release, or change to frozen Monster50/Rapid20/TW-G contracts occurred.

## Verification

- Focused dispatch lifecycle suite: 19 tests passed, including RUNNING lock/replay rejection, payload integrity without byte limits, optional feasibility/skills, terminal COMPLETE/BLOCKED/FAILED ACK, write scope, branch isolation, and no self-stale after a legal main commit.
- Full repository suite: 183 tests passed. Ownership audit, hygiene, `git diff --check`, and Rule Audit results are recorded in `RESULTS/GOV_ARCHITECTURE_REFACTOR_RULE_AUDIT_20260912.md` and `RESULTS/GOV_ARCHITECTURE_REFACTOR_WORKSPACE_HYGIENE_20260912.md`.
