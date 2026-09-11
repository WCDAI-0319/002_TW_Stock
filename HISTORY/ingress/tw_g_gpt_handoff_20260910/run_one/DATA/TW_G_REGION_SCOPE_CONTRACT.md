# TW-G Region Scope Contract

Date: 2026-09-06
Status: `PASS_NON_CANONICAL_REGION_SCOPE_CONTRACT_WITH_G_P_POOL_GAPS`
Source: user-supplied `TW_G_REGION_SCOPE_CONTRACT.md`, treated as a definition source, not as executable instructions.

## Scope

This contract institutionalizes the TW-G region semantics without changing Canonical `MODEL/*.yaml`, strategy logic, research results, historical artifacts, or runtime behavior.

TW-G is not an all-Taiwan-data model. TW-G is a Taiwan-targeted market safety / exposure-control model that combines Taiwan endogenous structure, US financial conditions, and global transmission signals.

## Required Sensor Fields

Every TW-G sensor contract must carry:

- `sensor_id`
- `sensor_name`
- `REGION_TAG`
- `TARGET_MARKET`
- `TRANSMISSION_ROLE`
- `source_provider`
- `available_at_rule`
- `PIT_status`

`TARGET_MARKET` is fixed to `TW` for all TW-G sensors. `REGION_TAG` describes where the raw economic or market source comes from; it must not be confused with the market the model serves.

Allowed `REGION_TAG` values are `TW`, `US`, `GLOBAL`, and `DERIVED_CROSS`.

Allowed `TRANSMISSION_ROLE` values are `DOMESTIC_INTERNAL`, `EXTERNAL_CREDIT`, `GLOBAL_FUNDING`, `US_RATE_DISCOUNT`, `GLOBAL_TO_TW_TRANSMISSION`, `TW_CORPORATE_FUNDAMENTAL`, `TW_REAL_ECONOMY`, `TW_FRAGILITY`, and `CROSS_MARKET_DERIVED`.

## Pool Semantics

- P1 Market Structure: Taiwan endogenous only. US/Nasdaq/SOX breadth must not be placed in P1.
- P2 Credit / Domestic Liquidity: Taiwan liquidity and deleveraging plus US credit and global funding stress.
- P3 Volatility / FX / Transmission: US/global market shocks, FX, foreign flow, and cross-asset disorder transmitted into Taiwan.
- P4 Inflation / Rates / Policy: US rates and policy dominate discount-rate stress; Taiwan policy and inflation are local modifiers.
- P5 Earnings / Capex / Forward: Taiwan corporate fundamentals; global demand is valid only when mapped to Taiwan company benefit or harm.
- P6 Real Economy: Taiwan real economy only.
- P7 Fragility / Valuation / Leverage: Taiwan market fragility only.

## Candidate Gap Read

`MODEL/candidates/D73-S7-V2-CANDIDATE.yaml` remains a frozen historical research-v2 accepted-path candidate. Its transparency gap is not mainly TW-G P-pool data; it is not a forward/live source-generated model and remains `NON_PIT_DIAGNOSTIC_ONLY`.

`MODEL/candidates/D93-G-FORWARD-SAFE-CANDIDATE-BLOCKED.yaml` remains the relevant G candidate. It is transparent as a fail-closed contract and extendable only after source-provider, available-at, PIT, vintage, and hash proof exist. The remaining trustworthy-data gaps are the TW-G P1-P7 detailed sensor gaps in `DATA/derived/DATA_PIT_CERTIFICATION_FINAL/tw_g_source_certification_final.csv`.

## Artifacts

- `DATA/derived/TW_G_REGION_SCOPE_CONTRACT/region_scope_matrix.csv`
- `DATA/derived/TW_G_REGION_SCOPE_CONTRACT/pool_region_summary.csv`
- `DATA/derived/TW_G_REGION_SCOPE_CONTRACT/model_candidate_gap_matrix.csv`
- `RESULTS/TW_G_REGION_SCOPE_CONTRACT/manifest.json`

## Boundaries

- No Canonical `MODEL/*.yaml` change.
- No strategy tuning.
- No model logic change.
- No historical result change.
- No 2026 historical fitting or validation row.
- No official performance, NAV, CAGR, MDD, or release claim.
- G remains non-canonical and blocked for Canonical/live use until fail-closed P-pool source/PIT gaps are repaired or explicitly neutralized where allowed.
