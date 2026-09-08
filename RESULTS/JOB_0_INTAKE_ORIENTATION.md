# Job 0 Intake Orientation

Status: IN_PROGRESS

## Scope

This is the first Job 0 orientation pass. It records where Run One evidence lives and the first contract skeleton recovered from active Run One authority files.

No model tuning, formal strategy backtest, 2026 outcome use, or Run One mutation was performed.

## Evidence Roots

- Run Two root: `C:\Users\User\Desktop\OPEN_AI\TW_Stock`, write allowed
- Run One evidence root: `C:\Users\User\Desktop\OPEN_AI\飆股`, read-only

## Run One Evidence Map

Run One top-level folders observed:

- `CENTRAL/`
- `MODEL/`
- `DATA/`
- `SKILLS/`
- `CODE/`
- `RESULTS/`
- `RESEARCH/`
- `tests/`
- `HISTORY/`

Run One core read findings:

- Run One `README.md` identifies the project as N100/M10/GMI investment strategy; legacy names include `妖股策略` and `飆股`.
- Run One `AGENTS.md` defines protected constraints: do not use 2026 historical data for fitting/validation, do not mutate protected source packs, and do not use downstream PnL/NAV/MFE/MAE/first-hit labels for Select/Entry/ranking.
- Run One `CENTRAL/SPEC.md` is staging-only, not current model truth.
- Run One `MODEL/LATEST_MODEL.md` is the current module-version pointer and the correct source for module navigation.

## Initial Contract Skeleton

| Area | First recovered contract | Initial Job 0 class | Evidence |
| --- | --- | --- | --- |
| Architecture | Source data flows through signals, selection, entries, profit/exit, overlays, targets, market-safety caps, allocation, neutral I, crash state, crash permission, sizing, execution, and ledger outputs. | `STRONG_PRIOR_REBUILD` | Run One `MODEL/Architecture/Architecture_V0.0.1.md` |
| Market Safety / G | TW-G v0.2 is the formal direction; P1-P7 sensors, Taiwan semantics, CoverageFactor-adjusted StressBreadth, fail-closed unresolved sensors. | `STRONG_PRIOR_REBUILD` | Run One `MODEL/Market_Safety/Market_Safety_V0.0.1.md` |
| Monster50 | Rebuilt D31/D36 Select/Entry plus D42/D43 hold/profit exit, D44 early failure exit, D69 repeated-loss overlay, D72 weak-only company-memory overlay. | `STRONG_PRIOR_REBUILD` | Run One `MODEL/Monster50/Monster50_V0.0.1.md` |
| Rapid20 | D93-8 raw-OHLCV generated scanner, D32/D36 Select/Entry lineage, D46 Fast profit/exit candidate, unresolved D56/D58 ownership. | `STRONG_PRIOR_REBUILD` with unresolved ownership | Run One `MODEL/Rapid20/Rapid20_V0.0.1.md` |
| Entry | Entry consumes lane policies and rejects post-hoc result fields before overlays and portfolio controls. | `MUST_PRESERVE_CONTRACT` | Run One `MODEL/Entry/Entry_V0.0.1.md` |
| Profit | Lane-owned profit policy; Monster50 D42/D43, Rapid20 D46 Fast, D56/D58 unresolved. | `CHALLENGEABLE_INCUMBENT` | Run One `MODEL/Profit/Profit_V0.0.1.md` |
| Exit | Exit composition includes D44, D42/D43, D69, D72, and Rapid20 D46 Fast; route_return/realized PnL remain evaluation-only. | `CHALLENGEABLE_INCUMBENT` plus `MUST_PRESERVE_CONTRACT` for forbidden upstream fields | Run One `MODEL/Exit/Exit_V0.0.1.md` |
| Crash State | Raw market inputs generate D5-style features into D7 candidate stage/permission/regime; finite lookup schedules are comparison-only. | `STRONG_PRIOR_REBUILD` | Run One `MODEL/Crash_State/Crash_State_V0.0.1.md` |
| Crash Permission | D68-C4 behavior: RED blocks all new entries; BROAD_STRESS blocks weak/addon entries only; strong entries remain eligible under BROAD_STRESS. | `CHALLENGEABLE_INCUMBENT` | Run One `MODEL/Crash_Permission/Crash_Permission_V0.0.1.md` |
| Allocation / M | Candidate score equals M; G caps exposure and must not rank; M10 must not rank. | `MUST_PRESERVE_CONTRACT` | Run One `MODEL/Allocation/Allocation_V0.0.1.md` |
| Information / I | I is fixed neutral at 1.00 until a PIT-safe implementation exists and is approved. | `MUST_PRESERVE_CONTRACT` | Run One `MODEL/Information/Information_V0.0.1.md` |
| Sizing | Sized exposure must stay within Market Safety cap; crash permission may reduce but not expand exposure. | `MUST_PRESERVE_CONTRACT` | Run One `MODEL/Sizing/Sizing_V0.0.1.md` |
| Execution | Ledger/NAV/evaluation outputs are downstream only and cannot feed Select/Entry/ranking. | `MUST_PRESERVE_CONTRACT` | Run One `MODEL/Execution/Execution_V0.0.1.md` |

## Immediate Next Audit Targets

1. Read Run One evidence files referenced by module traceability only where needed.
2. Build full Contract Inheritance Sweep with support/conflict/gap fields.
3. Build Data Meaningfulness Audit from Run One `DATA/` catalog, source manifest, and selected evidence files.
4. Read Run One repo-local `SKILLS/*/SKILL.md` files for skill inheritance audit.
5. Produce source/PIT gap map.

## Current Stop Rule

Job 0 must stop at `JOB_0_AWAITING_USER_DECISION` with a conclusion package before Job 1 can begin.
