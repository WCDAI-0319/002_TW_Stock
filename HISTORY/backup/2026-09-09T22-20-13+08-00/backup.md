# Backup Record

Timestamp: 2026-09-09T22:20:13+08:00

## Purpose

Replace the current Job 1 Codex dispatch with one rigorous, self-contained execution instruction that runs Job 1 through its final user gate without stacking additional dispatch files.

## Preserved Before Mutation

- `CENTRAL/CODEX_INPUT.md`
- `CENTRAL/CODEX_JOB_STATE.md`

Exact pre-change copies are stored under this timestamped backup folder preserving the `CENTRAL/` structure.

## Intended Change

| Target | Change |
|---|---|
| `CENTRAL/CODEX_INPUT.md` | Delete current dispatch, then recreate as the single authoritative Job 1 completion dispatch |
| `CENTRAL/CODEX_JOB_STATE.md` | Reconcile to the new single-dispatch execution state |

## Required Semantics in Replacement Dispatch

- 2017-2025 only; 2026 sealed.
- Run One read only.
- No Job 2 work.
- Use `DATA/Download/Job1_Industry_Reconstruction_20260909/` as the user-authorized industry reconstruction input package.
- Materialize `industry_intervals_2017_2025` first.
- Generate `industry_rs20` and `stock_vs_ind20` freshly from dated industry intervals plus approved raw OHLCV; no legacy precomputed feature table as source truth.
- Execute source-generated `Universe -> Select -> Entry -> Profit -> Exit -> Independent Trade Ledger`.
- Complete Monster50 Stage A/B/C validation and Rapid20 challenger closure.
- Produce final conclusion, fresh-operator self-check, `check and push`, then stop at the Job 1 user gate.

## Boundary

This backup/rewrite does not authorize Job 2, 2026 use, current/static industry backfill, accepted-trade source truth, or year-specific rescue rules.
