# Token-Efficiency Governance — 2026-09-11

Status: COMPLETE

The workspace now has one-owner authority rules, delta-only handoffs,
incremental recovery, scoped evidence/verification/backup guidance, and a
mechanical preflight payload guard. Existing GPT write-scope enforcement and
all model, data-source, and Job1 truth are unchanged.

| Dispatch surface | Before (bytes) | After (bytes) | Limit |
| --- | ---: | ---: | ---: |
| `CENTRAL/CODEX_INPUT.md` | 479 | 415 | 2500 |
| `CENTRAL/CODEX_JOB_STATE.md` | 279 | 275 | 1200 |
| single archived ingress handoff | 3649 | 3649 | 5000 |

Evidence: `CENTRAL/WORKSPACE_POLICY.md`, `HANDOFF.md`,
`tools/do_job_preflight.ps1`, and `tests/test_dispatch_payload_limits.py`.
