# Latest Model

Status: `MODULE_VERSION_MIGRATION_GATE_ACTIVE__NO_RELEASED_RUN_TWO_PORTFOLIO_MODEL`

## Module Version Composition

<!-- MODULE_VERSION_COMPOSITION: MIGRATION_GATE_ACTIVE -->
<!-- ARCHITECTURE_VERSION: ARCH-V1-RECOVERED-20260918 -->

`LATEST_MODEL` is the composition pointer for complete Module Version snapshots. A post-cutover row has exactly `Module | Latest Version`, where `Latest Version` is a module-local `MODEL/modules/<Module>/<Version>/MODULE_VERSION.json` snapshot. A snapshot contains complete lanes, Freeze, managed Candidates, canonical dependency identities, and the completed Validation transaction; it is the only future source of version truth.

The current repository has not been bulk-migrated. `MIGRATION_GATE_ACTIVE` is deliberate and fail-closed: ordinary model research, user-approved Candidate formation, and Freeze promotion cannot proceed until an authorized one-module pilot replaces this gate with a validated composition row. Governance-only mapping work is allowed.

Validated migrated rows may coexist with this global gate. They are authoritative
only for their named functional Module; every unlisted Module remains governed
by its explicit legacy migration input/pin. A staged row never implies CUTOVER.

| Module | Latest Version |
| --- | --- |
| Exit | `MODEL/modules/Exit/V1/MODULE_VERSION.json` |

<!-- LEGACY_REFERENCE_AUDIT_OWNERS
- `MODEL/JOB1_RESEARCH_FREEZE.yaml`
- `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`
- `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md`
- `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`
-->

The legacy list above is solely a temporary reference-audit input during the migration gate; it is not a Version registry or a claim that those paths satisfy the target architecture. After cutover, `tools/model_version_audit.py` derives active modules only from this composition.

## Legacy Compatibility Summary

The canonical Job1 research freeze remains `MODEL/JOB1_RESEARCH_FREEZE.yaml`. Monster50 and Rapid20 selectors, tiers, retained exits, labels, and independent-trade accounting remain frozen for research exactly as JOB80; the package remains `RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED` and is not a production/release promotion.

Job2 remains the active mainline, but `JOB2_G_GATE_BLOCKED` still prohibits allocation, sizing, portfolio/NAV, and compounding. `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` remains a job/phase pin and evidence boundary; it is not a Module Version.

`CENTRAL/CURRENT_STATUS.md` owns mutable job/gate status. DATA catalog, source manifest, and trust policy own mutable data facts. Any legacy pointer conflict fails closed to the named legacy owner until that module is migrated; it never authorizes a promotion.
