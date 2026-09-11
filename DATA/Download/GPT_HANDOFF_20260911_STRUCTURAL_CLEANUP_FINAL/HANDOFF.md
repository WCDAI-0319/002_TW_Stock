# Job40 Structural Cleanup — Final Verification

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Main base: `6abe80c219e5057625508447a9e84eb1cd7df38f`

## Starting truth
- This is the same Job40. Do not create a new job.
- Durable BLOCKED result: `RESULTS/GOV_STRUCTURAL_CLEANUP_BLOCKED_20260912.md`.
- All structural cleanup work is already durable: evidence/request/docs migration, runtime path migration, branch retirement, tests/audits, and remote branch convergence.
- Sole blocker was physical local `.codex-watcher/` residue. User has removed it manually.
- Job34 research truth/raw cache and Job37 `FREE_ONLY HOLD` must remain unchanged.

## Execute
1. Preflight against this main base.
2. Verify `Test-Path .codex-watcher` is `False`. If it still exists, do not bypass policy; publish a durable BLOCKED result and stop.
3. If absent, remove only stale tracked references/warnings that describe `.codex-watcher` as retained residue (for example its temporary `.gitignore` compatibility entry), and update Job40 governance/result status from BLOCKED to COMPLETE. Do not redo completed migrations.
4. Run fresh final verification: relevant governance/workspace tests, full repo tests, ownership/rule/workspace audits, stale-path grep, `git diff --check`, and remote branch check (`main` + `gpt-dispatch` only). Ordinary successful checks are not stop points; continue automatically.
5. Produce durable COMPLETE evidence and finish through `tools/finalize_dispatch.ps1`. Do not print COMPLETE before main push, dispatch ACK, and remote verification succeed.

## COMPLETE
- `.codex-watcher/` is physically absent.
- No active tracked reference treats it as current runtime; runtime is `tools/.runtime/codex/`.
- Previous Job40 structural results remain intact.
- Remote branches remain exactly `main` + `gpt-dispatch`.
- Fresh tests/audits/diff checks pass.
- Job40 is remotely ACKed COMPLETE.
