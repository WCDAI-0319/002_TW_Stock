status: READY
task_id: JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: ea126d0472b1809e11e3648be121d70097956e7c
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY_FOR_MANUAL_CODEX_EXECUTION`

Active task: TW-G Historical Daily Foundation only.

Required order:
1. preflight exact READY pair;
2. Phase 0 consume/canonicalize all `DATA/Download` ingress first;
3. verify Download empty;
4. Backup Skill before affected canonical/code/data-authority mutation;
5. TDD source/PIT adapters and deterministic G state engine;
6. materialize 2017-2025 daily ledger with actual date-level coverage;
7. focused + full verification and deterministic rerun/hash check;
8. final Rule Audit if required by changed authority/governance surface;
9. reconcile current state/handoff, push, STOP.

Hard boundaries:
- no D23 or Monster50 tuning;
- no alpha/PnL-driven G tuning;
- no Rapid20;
- no Job 2;
- no 2026 outcomes;
- Run One read only;
- no automatic follow-on.

Completion:
- `TW_G_HISTORICAL_DAILY_FOUNDATION_READY_FOR_GPT_REVIEW`
- `TW_G_HISTORICAL_DAILY_FOUNDATION_BLOCKED`
