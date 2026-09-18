# Latest Model

Status: `FUNCTIONAL_MODULE_VERSION_CUTOVER__NO_RELEASED_RUN_TWO_PORTFOLIO_MODEL`

## Module Version Composition

<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->
<!-- ARCHITECTURE_VERSION: ARCH-V1-RECOVERED-20260918 -->

`LATEST_MODEL` is the sole composition pointer for complete functional Module
Version snapshots. Each row has exactly `Module | Latest Version`; the target
snapshot contains required lanes, current Freeze/current-state representation,
managed Candidates, canonical effective dependency identities, and its completed
migration reconciliation. Legacy files below are provenance/detail/pins only and
cannot supersede a row or create another current Module owner.

| Module | Latest Version |
| --- | --- |
| Select | `MODEL/modules/Select/V1/MODULE_VERSION.json` |
| Entry | `MODEL/modules/Entry/V1/MODULE_VERSION.json` |
| Profit | `MODEL/modules/Profit/V1/MODULE_VERSION.json` |
| Exit | `MODEL/modules/Exit/V1/MODULE_VERSION.json` |
| G / Market Safety | `MODEL/modules/G_Market_Safety/V1/MODULE_VERSION.json` |
| Crash | `MODEL/modules/Crash/V1/MODULE_VERSION.json` |
| Recovery | `MODEL/modules/Recovery/V1/MODULE_VERSION.json` |
| Allocation / M | `MODEL/modules/Allocation_M/V1/MODULE_VERSION.json` |
| Sizing | `MODEL/modules/Sizing/V1/MODULE_VERSION.json` |
| Portfolio / Execution | `MODEL/modules/Portfolio_Execution/V1/MODULE_VERSION.json` |

## Current Boundary Pins

`MODEL/JOB1_RESEARCH_FREEZE.yaml` pins the unchanged frozen Job1 research
identities. `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` pins the unchanged Job2
G gate and stacking boundary. `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
owns detailed TW-G engine/source semantics. They are not parallel Module Version
registries or current-version owners.

The complete composition preserves `RESEARCH_ONLY`, `BLOCKED`, `SPEC_GAP`,
`NOT_ASSIGNED`, and `NOT_AUTHORIZED` states exactly. It does not authorize
allocation, sizing, portfolio/NAV, compounding, source/PIT promotion, release,
or access to 2026 strategy outcomes.
