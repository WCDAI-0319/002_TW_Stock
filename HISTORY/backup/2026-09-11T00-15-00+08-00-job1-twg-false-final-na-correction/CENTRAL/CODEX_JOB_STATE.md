status: READY
task_id: JOB1-TWG-FALSE-FINAL-NA-CORRECTION-20260911-22
input_path: CENTRAL/CODEX_INPUT.md
input_hash_or_blob: 40df28b5195a65711f920aefdc57f474046b41fb
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main

# Codex Job State

Status: `READY`

Active task: correct false TW-G final-NAs and finish verified official historical materialization paths.

Phase 0: consume the single consolidated Download handoff, archive ingress, verify Download empty, then execute.

Key correction targets: index-only P1.1-P1.5/P1.16; P2.5; P3.3/P3.8; P4.1/P4.4a/P4.6/P4.7/P4.8; P5.5; P6.1-P6.5; P7.9. Exact source/formula/dependency rules are in the handoff.

Baseline remains the prior 2,194-date ledger: P1/P5/P6/P7 0 operational, P2 333, P3 1,942, P4 0; Green 890 / Yellow 804 / Orange 248 / Red 0 / NA 252.

Completion target: materially correct false source-unavailable classifications, materialize all feasible verified routes, preserve fail-closed genuine formula/dependency gaps, replay deterministically, test + Rule Audit, then STOP for GPT freeze review.

Boundaries: no G tuning/redesign, Monster50 tuning, Rapid20, Job2, or 2026 outcomes.
