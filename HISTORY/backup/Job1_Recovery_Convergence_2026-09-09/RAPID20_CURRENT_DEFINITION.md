# Rapid20 Current Definition

Status: `CURRENT_DEFINITION_RECOVERED__RESEARCH_PROXY_REJECTED`

## Core Objective

Generate short-horizon, raw-OHLCV based momentum events and manage them with a rapid profit/failure policy. The historical 30% within 10-trading-session outcome is evaluation-only; it is not a live signal or forced exit.

## Current Definition and Implementation

The current module is layered: D93-8 generated scanner from raw OHLCV plus prior-year thresholds; D32/D36 Strong/Weak Select/Entry; D46 Fast `D46-FAST-T30-10BD` Profit/Exit candidate. D93-8 requires `ret60`, `ret10`, `vol20`, `vol5_20`, and `rs20`, verifies prior threshold training end precedes each signal, excludes recovered event tables, and quarantines corporate-action-affected inputs.

## Diagnostic-Only Boundary

D32 computes future 10-day labels, searches technical clauses, and chooses Strong/Weak criteria using hit rates and future returns. Its archived clauses (`ret60 >= 0.542767555 AND vol5_20 >= 3.03436986`; `vol5_20 <= 2.42846134 AND rs20 >= 0.59395282`) are diagnostic only. D36 exclusions are likewise outcome-derived. `CODE/rapid20/outcome_safe_entry.py` now provides the unvalidated `R20-R2-D32STYLE-V1` prior-only reconstruction.

## Exit Ownership

D46 Fast is the current Profit/Exit candidate. D56/D58 quick-small-loss behavior is `UNRESOLVED`: D58/D63/Filler20 consume replay/result-derived paths and cannot be inherited into forward Rapid20 without independent decision-time evidence.

## Source/PIT State

Run One demonstrates a D93-8 reconstruction from legacy raw OHLCV packs and prior-year thresholds. Run Two now has a read-only OHLCV research proxy plus 2017-2025 official TWSE corporate-action events, quarantined for 60 trading sessions. The capacity-constrained prior-year D32-style proxy and D46 Fast replay were rejected on diagnostic results; D56/D58 remains unresolved. Formal PIT certification remains unavailable.
