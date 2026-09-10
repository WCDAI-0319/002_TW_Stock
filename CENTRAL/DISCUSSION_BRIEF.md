# Discussion Brief

Status: `CURRENT_RECOVERY_AID`

## Current Decision Surface

Monster50 censored research is user-approved on 3,028 `CA_NO_EVENT_PATH` trades and 9,047 CA-clean labels. Strict corporate-action ownership still leaves 70 trade paths and 250 label paths across 111 events fail-closed, blocking formal full-sample performance and final freeze.

The TW-G historical foundation now contains a deterministic 2,194-date replay, but only P2.1, P2.2, P4.2, and P4.5 are materialized. Maximum pool coverage is P2 30% and P4 25%; every formal G state/cap remains `NA`, so Job 1 G conditioning is blocked pending additional exact-source/PIT materialization.

## Approved Direction

Daily frozen TW-G conditioning remains the user-approved Job 1 direction only after the historical foundation passes source/coverage/PIT review. The exact foundation contract is in `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`; cross-module ownership remains in `MODEL/MODULE_CONTRACTS.md`.

Monster50 and Rapid20 remain independent alpha branches. Job 2 retains allocation, sizing, add/reduce, portfolio exposure, NAV, and compounding.

## Boundaries

- 2026 remains sealed until Job 5.
- Run One remains read only.
- No Job 2 work is authorized.
- The CA censored-research permission does not authorize formal full-sample performance or final freeze.
