# Latest Model

Status: `FUNCTIONAL_MODULE_VERSION_CUTOVER__JOB2_LIFECYCLE_FROZEN__PIT_PROXY_RESEARCH_ONLY__NOT_PIT_CERTIFIED`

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
| Select | `MODEL/modules/Select/V2/MODULE_VERSION.json` |
| Entry | `MODEL/modules/Entry/V2/MODULE_VERSION.json` |
| Profit | `MODEL/modules/Profit/V2/MODULE_VERSION.json` |
| Exit | `MODEL/modules/Exit/V2/MODULE_VERSION.json` |
| G / Market Safety | `MODEL/modules/G_Market_Safety/V2/MODULE_VERSION.json` |
| Crash | `MODEL/modules/Crash/V2/MODULE_VERSION.json` |
| Recovery | `MODEL/modules/Recovery/V2/MODULE_VERSION.json` |
| Allocation / M | `MODEL/modules/Allocation_M/V2/MODULE_VERSION.json` |
| Sizing | `MODEL/modules/Sizing/V2/MODULE_VERSION.json` |
| Portfolio / Execution | `MODEL/modules/Portfolio_Execution/V2/MODULE_VERSION.json` |

## Current Boundary Pins

`MODEL/JOB1_RESEARCH_FREEZE.yaml` pins the unchanged frozen Job1 research
identities. `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` pins the unchanged Job2
G gate and stacking boundary. `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
owns detailed TW-G engine/source semantics. They are not parallel Module Version
registries or current-version owners.

`MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml` pins this exact V2 composition and
its final Job2 selection: `COMPOSITION_027` + `LIGHT_SWITCH_015` +
`EQUAL_SCORE_BASELINE` + `UNCAPPED_EQUAL_M_BASELINE` + `OBSERVABLE_10D` +
`FIRST_TRADABLE_OPEN_FORCED_EXIT`. This is a lifecycle/model decision Freeze;
the inherited market panel remains `PIT_PROXY_RESEARCH_ONLY`, so it is not a
formal PIT-certified live-performance release. 2026 strategy outcomes remain
sealed, and Job3 is not opened by this pointer update.
