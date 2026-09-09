# Job 1 Definition Inheritance Audit

Status: `PASS_CURRENT_DEFINITIONS_RECOVERED`

| Lane | Core objective | Current generated/upstream layer | Current Select/Entry | Current Profit/Failure | Diagnostic/legacy boundary |
| --- | --- | --- | --- | --- | --- |
| Monster50 | Research historical +50% within 20-session mother set, then capture major trends and cut failures. | Requires OHLCV, 0050, dated industry, corporate-action source chain. | D31/D36 Strong/Weak structure. | D42/D43, D44, D69, D72. | D21b/D23/D30/D31/D36 selection provenance is outcome-tainted; D20 is legacy-only. |
| Rapid20 | Raw-OHLCV short-horizon momentum event generation and rapid management. | D93-8 scanner with prior-year thresholds. | D32/D36 Strong/Weak structure. | D46 Fast; D56/D58 unresolved. | D32/D36 numerical choice uses future 10-day labels; D58/D63/Filler20 are replay/result-derived. |

## Decision

Both lanes retain their recovered core objectives. No historical formula or exit path is silently promoted. Monster50 now has an outcome-safe incumbent-style reconstruction candidate. Rapid20's D93-8 generator is preserved, but D32/D36 needs an equivalent outcome-safe Select/Entry reconstruction before any final comparison or Exit replay.

## Shared Gates

- Development is 2017-2025 only; 2026 remains sealed.
- Run One is evidence-only and read-only.
- Official price-route materialization is underway but remains `PIT_AMBER` pending historical availability, full coverage, benchmark, dated classifications where required, and corporate-action reconciliation.
- No Job 2 activity has started.
