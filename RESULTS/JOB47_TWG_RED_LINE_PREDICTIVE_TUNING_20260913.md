# JOB47 — TW-G RED-line predictive tuning

Task: `JOB47-TWG-RED-LINE-PREDICTIVE-TUNING-20260913`
Completion: `JOB47_TWG_RED_LINE_PREDICTIVE_TUNING_BLOCKED`

## Terminal block

No RED challenger was tuned, evaluated, or promoted. The frozen event registry and supervised 5/20/60-day labels require a canonical broad-market close panel. The authority-pinned TW-G3 derived ledger has 2,194 decision dates but no close column. Its only direct market-drawdown sensor, P1.4, is `NEG_CLOSE_OVER_ROLLING_HIGH252_PLUS_1`; its transformed drawdown cannot reconstruct close. The source manifest records source hash `c2786b043bf43c65ae175c377439564321984686754059132b1ef3828381698e` and TWSE source identity but no local raw-panel path or close schema. Fabricating, reconstructing, or broad-searching for an unrecorded panel would violate the task's authority and PIT constraints.

Challenger C has an independent integrity block. The current integrity manifest has 34 `COMPLETE` observed slots, but the source-certification matrix classifies only P2.1, P2.2, P4.2, P4.3, and P4.5 as `PIT_CERTIFIED`/`PIT_CERTIFIED_MATERIALIZED`; the other 29 observed slots are `PIT_AMBER_EXPLICIT_GAP`. A 34-slot fully certified supervised feature claim is therefore unsupported.

## Executed evidence audit

- Event/label audit: canonical ledger is 2017-01-03 through 2025-12-31 with 2,194 decisions; P1.4 has 1,691 non-null transformed rows from 2019-01-15 through 2025-12-30, not close values.
- Champion audit: `CODE/tw_g/engine.py` was read only. Its current RED routes and ledger flags are available for a future isolated challenger; no engine diff was made.
- Sensor audit: 69,216 observation rows cover exactly the 34 observed sensor IDs, but availability must join on `available_at` and missing values remain explicit. No 2026 data was accessed.

## Reopen conditions

1. Supply or authority-point a canonical local TAIEX close panel with `observation_date`, positive `close`, `available_at`, source identity/path, vintage, schema, and hash; validate unique monotonic rows through 2025-12-31.
2. Explicitly authorize the feature-integrity policy for Challenger C: five strictly certified slots only, or an explicitly provisional 34-slot sensitivity that cannot support a canonical recommendation.

No model, source, data, code, replay, weights, thresholds, RED boundary, or 2026 outcome was changed or used.

Focused rule audit and workspace hygiene: `PASS` / `OK`. The ownership helper passed, no tracked `DATA/Download` path exists, and the only changes are this terminal record, `CENTRAL/CURRENT_STATUS.md`, and the scoped backup/index.
