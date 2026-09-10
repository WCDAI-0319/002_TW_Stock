status: TW_G_SOURCE_MATERIALIZATION_R2_READY_FOR_GPT_REVIEW
task_id: JOB1-TWG-SOURCE-MATERIALIZATION-R2-20260910-20
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 9bde1ab125534e188f8f32281a27d8a69c2aee0c
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `TW_G_SOURCE_MATERIALIZATION_R2_READY_FOR_GPT_REVIEW`

Purpose: materialize the GPT-pre-researched official/public TW-G source routes, re-run the existing 2017-2025 daily foundation, and return for GPT review.

Phase 0 requirement: consume all consolidated `DATA/Download/` ingress first and empty Download before substantive implementation.

Result: P3 reaches 65% valid-weight coverage and is operational on 1,942 dates from 2018-01-10 through 2025-12-31. Formal state counts are Green 976, Yellow 749, Orange 217, Red 0, and warm-up NA 252. P4.3 is materialized under the exact 70/30 closure. Deterministic replay matches.

Boundaries: source/data engineering only; no G threshold/cap tuning, Monster50 D23/Select, Rapid20, Job2, or 2026 strategy outcomes.
