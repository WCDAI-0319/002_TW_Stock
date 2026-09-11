# Codex Input

Status: READY

## Task
`JOB_1_COMPLETE_AFTER_INDUSTRY_SOURCE_CLOSURE_20260909`

## User Authorization
The user explicitly authorized completion of Job 1 and use of the versioned industry reconstruction package at:
`DATA/Download/Job1_Industry_Reconstruction_20260909/`

Stop at the Job 1 user gate. Do not start Job 2. Do not use 2026 strategy outcomes.

## Read Order
1. `README.md`
2. `AGENTS.md`
3. `CENTRAL/SPEC.md`
4. `CENTRAL/ROADMAP.md`
5. `HANDOFF.md`
6. `RESULTS/JOB_1_FINAL_COMPLETION_EXECUTION_CONTRACT_20260909.md`
7. `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`
8. `DATA/Download/Job1_Industry_Reconstruction_20260909/JOB1_INDUSTRY_INPUT_README.md`
9. only exact implementation/source files referenced by those authorities.

Do not broadly rescan Run One. Run One remains read only.

## Critical Source Update
The old blocker “no approved dated historical industry source” is superseded by the user's explicit authorization of this versioned reconstruction package.

Historical-date PE/category endpoint industry labels are NOT PIT industry truth. Follow the package README.

Required reconstruction:
`immutable 2025 Wayback MOPS anchor + audited dated change events + 448 listing segments -> industry_intervals_2017_2025`

Use approved raw OHLCV/universe to clip tradable presence. Required closure:
`missing_historical_tradable_security_date_industry = 0`

Preserve evidence grades. Do not relabel secondary-corroborated evidence as official-primary.

## Mandatory Job 1 Execution
1. Preflight authority/source/PIT reconciliation.
2. Materialize and test `industry_intervals_2017_2025` with `valid_from` / `valid_to`.
3. Verify no gaps, overlaps, or event-chain conflicts after documented label normalization.
4. Verify every raw-OHLCV tradable security-date needed by Monster50 has dated industry membership.
5. Run Monster50 from fresh source-generated semantics: `Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`.
6. Run required Stage A/B/C validation under the existing Job 1 contract.
7. Preserve Rapid20 as secondary/challenger and finish its authorized closure; do not force it to replace Monster50.
8. Create/update the integrated Job 1 conclusion package.
9. Run fresh-operator self-check with marker `SELF_CHECK_PASS__JOB1_FINAL_STATE_EVIDENCE_CONSISTENT`.
10. Execute `check and push`.
11. Stop at the Job 1 user gate. No Job 2.

## Hard Boundaries
- 2017-2025 only for development/validation.
- 2026 strategy outcomes sealed.
- No Job 2 portfolio/G/allocation/sizing optimization.
- No accepted-trade table as source truth.
- No future PnL/NAV/MFE/MAE/first-hit/future-return as contemporaneous inputs.
- No current/static industry backfill.
- No year-specific rescue rules.
- D73/D74/D75 remain regression/freeze evidence only.
- Do not change model generation/version ownership unless existing authority explicitly permits it.

## Allowed Final State
- `JOB_1_CORE_TRADE_MODEL_FREEZE_CANDIDATE__AWAITING_USER_DECISION`
- `JOB_1_PRIMARY_SOURCE_BLOCKED__AWAITING_USER_DECISION`
- `JOB_1_VALIDATION_FAILED__AWAITING_USER_DECISION`

Finish Job 1 honestly; do not force a freeze. If a new hard blocker remains after using the approved package, prove it precisely and fail closed.
