# Monster50 Current Incumbent Specification

Status: `RECOVERED_DIAGNOSTIC_ONLY_NOT_DEPLOYABLE`

## Identity

The recovered incumbent is `D31/D36`, not the fresh Run Two generator. It consumes the two historical D23 pools `M50D23-0001` and `M50D23-0006`, emits Strong/Weak ignition tiers, then applies the three Monster50 D36 exclusions. It is reconstructed in `CODE/monster50/incumbent_reconstruction.py` and intentionally always returns `diagnostic_only=true` and `eligible_for_deployment=false`.

## Recovered Lineage

| Stage | Recovered role | Current status |
| --- | --- | --- |
| D21b | Creates 20/40-session next-open to future-high research labels and joins technical plus as-of revenue fields. | Historical diagnostic only: labels are future outcomes. |
| D23 | Builds/ranks candidate pools, including `candidate_fundamental_raw_score` / `legacy_fundamental_signal`, by 20-day hit rate. | Non-PIT diagnostic selection; cannot select a live pool. |
| D30 | Searches technical clauses and scores them with future hit rates/returns. | Non-PIT diagnostic optimization. |
| D31 | Fixed Strong/Weak clauses below for D23-0001 and D23-0006. | Formula recovered, but its pool and thresholds were outcome-selected. |
| D36 | Applies the accepted low-growth exclusions after Strong-first de-duplication. | Formula recovered; exclusion discovery used future MFE/hit labels. |

## D31 Ignition Clauses

| D23 pool | Tier | Clause |
| --- | --- | --- |
| `M50D23-0001` | Strong | `industry_rs20 <= 0.0959404266919 AND vol20 <= 0.0492100778763` |
| `M50D23-0001` | Weak | `stock_vs_ind20 <= 0.851934897703 AND ret60 <= 1.11507936508` |
| `M50D23-0006` | Strong | `industry_rs20 <= 0.103831121521 AND vol5_20 >= 3.34539545426` |
| `M50D23-0006` | Weak | `industry_rs20 >= 0.00873596277146 AND ret20 <= 0.795691408487` |

For an overlapping signal, retain Strong before Weak. Then de-duplicate by `date, code`; this is the D35 implementation order.

## D36 Monster50 Exclusions

| D23 pool | Exclude when |
| --- | --- |
| `M50D23-0001` | `industry_rs20 >= 0.110943047988 AND vol20 <= 0.0553190516271` |
| `M50D23-0006` | `stock_vs_ind20 >= 0.873432522172 AND ret60 <= 1.01309189875` |
| `M50D23-0006` | `ret60 <= 0.856507936508 AND ret20 >= 0.891455634079` |

The five Rapid20 D36 exclusions are intentionally outside this Monster50 specification.

## Feature and Source Contract

`industry_rs20`, `stock_vs_ind20`, `vol20`, `ret60`, `vol5_20`, and `ret20` are required. The historic builder derives returns/volatility from OHLCV, uses 0050 for relative-strength context, and needs dated industry membership for industry features. Revenue fields appeared in D21b/D23 pool selection but D31 explicitly blocked them from Entry clauses.

Recovered legacy OHLCV packages cover 2017-2025 and have fixed outer-package hashes, but remain `PENDING_PROVENANCE` and `PIT_UNVERIFIED`. Full-period 0050, dated industry membership, and a corporate-action convention remain unresolved. See `DATA/SOURCE_MANIFEST.md`.

## Deployment Boundary

This reconstruction rejects future-outcome columns and 2026 rows, but that guard cannot repair the historical D23/D30 outcome-selection used to choose its candidate pools and thresholds. It is valid for archival reproduction only. D42/D43, D44, D69, and D72 remain downstream priors; no Exit rule is changed here.
