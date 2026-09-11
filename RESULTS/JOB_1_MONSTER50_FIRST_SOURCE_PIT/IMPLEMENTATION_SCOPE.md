# Job 1 Monster50-First Source/PIT Implementation Scope

Status: `IN_PROGRESS`

## Core Lane

Monster50 is the sole primary/core Job 1 lane. Rapid20 is not part of this implementation step and remains a secondary challenger.

## First Implementation Slice

Implement a deterministic official-category seed adapter that:

- builds dated exchange category URLs;
- normalizes date-stamped category payloads into membership rows;
- reconciles the category union against the exchange `ALL` payload;
- emits `FAIL_RECONCILIATION` for missing, extra, or multiply-classified codes; and
- marks a successful seed only `PIT_AMBER`, never `PIT_CERTIFIED`.

## Explicit Non-Goals

- no Monster50 score calculation, selection, entry, profit, exit, backtest, trade ledger, or NAV;
- no multiplier coefficient selection or taxonomy inference;
- no portfolio, G, M10, allocation, sizing, or formal benchmark work;
- no use of 2026 outcomes or Run One accepted-trade/result labels.

## Promotion Conditions

The seed adapter is evidence capture only. Formal scanner use remains blocked until all five Job 1 prerequisite datasets in `DATA/REQUESTS/DATA-REQ-J1-MONSTER50-PIT-FOUNDATION.md` meet their stated gates.
