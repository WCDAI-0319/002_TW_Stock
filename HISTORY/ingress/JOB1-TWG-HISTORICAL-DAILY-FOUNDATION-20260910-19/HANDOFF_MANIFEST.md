# GPT Handoff Manifest

Status: `CONSUMED_AND_CANONICALIZED`
Task ID: `JOB1-TWG-HISTORICAL-DAILY-FOUNDATION-20260910-19`
Date: 2026-09-10

## Purpose

Single consolidated GPT -> Codex handoff for the Job 1 TW-G historical daily foundation.

This package supersedes and consolidates the prior pending Download checkpoints:
- `GPT_CHECKPOINT_20260910_1911_CA_CENSORED_RESEARCH_GATE`
- `GPT_CHECKPOINT_20260910_TWG_AUTHORITY_SOURCE_CLOSURE`

Those prior checkpoint files must not coexist after consolidation.

## Files

- `TWG_EXECUTION_SPEC.md` — authoritative execution instructions for this task.
- `ACCEPTANCE_MATRIX.md` — completion and fail-closed gates.

## Required Phase 0

Before substantive work Codex must:
1. run normal `do job` preflight for the matching READY pair;
2. inspect all `DATA/Download/` ingress;
3. validate this handoff against current canonical repo authority;
4. canonicalize the user-approved CA-censored research gate and the recovered TW-G authority merge into appropriate durable repo ownership;
5. treat this package as ingress, not source truth;
6. remove consumed Download ingress and verify `DATA/Download/` is empty before substantive implementation.

## Consumption Result

Consumed on 2026-09-10. The exact execution contract moved to `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`; this manifest and the acceptance matrix are historical dispatch evidence only. `DATA/Download/` was empty before implementation began.

## Boundaries

- Development/evaluation period: 2017-2025 only; pre-2017 warm-up allowed where required by PIT windows.
- 2026 strategy outcomes remain sealed.
- Run One evidence is read-only.
- No Monster50 D23/Select research or tuning.
- No Rapid20 research.
- No Job 2.
- No alpha-outcome feedback into TW-G.
- No automatic follow-on.
