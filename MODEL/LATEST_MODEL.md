# Latest Model

Status: `JOB1_RESEARCH_COMPLETE_FROZEN__NO_RELEASED_RUN_TWO_PORTFOLIO_MODEL`

The canonical Job1 research freeze is `MODEL/JOB1_RESEARCH_FREEZE.yaml`. Monster50 and Rapid20 selectors, tiers, retained exits, labels, and independent-trade accounting are frozen for research exactly as JOB80; the package remains `RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED` and is not a production/release promotion.

Job2 is the active mainline. Its entry/ownership contract is `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml`; causal cross-lane stacking belongs to Job2 and does not alter the frozen Job1 base. The current Market Safety/TW-G entry gate is `JOB2_G_GATE_BLOCKED`, so no Job2 allocation, sizing, portfolio/NAV, or compounded Run Two model is frozen yet.

Current model/reference-data closure is indexed by `DATA/FOUNDATION_REFERENCE_MANIFEST.csv`. That manifest distinguishes tracked frozen/reference artifacts from explicitly external hashed dependencies; it must pass `tools/foundation_integrity_audit.py` before normal task start and terminal COMPLETE.

Current cross-module contracts remain owned by `MODEL/MODULE_CONTRACTS.md`; mutable gate/status truth remains owned by `CENTRAL/CURRENT_STATUS.md`.
