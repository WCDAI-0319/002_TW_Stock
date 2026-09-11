# Data Catalog

This file owns stable data roles, timing/PIT semantics, formal-input classes, and canonical data locations. Current execution counts/blockers belong only in `CENTRAL/CURRENT_STATUS.md` and current evidence.

`DATA/SOURCE_MANIFEST.md` owns source identity, hashes/provenance, and source-specific limitations.

## Development boundary

- research/evaluation development window: 2017-2025
- 2026 strategy outcomes: sealed until the authorized Job 5 forward check

## PIT semantics

Only information available by the decision cutoff may feed upstream decisions. Preserve `event_time`, `publication_time`, `available_at`, `decision_time`, `earliest_executable_time`, and `PIT_status` where relevant.

- EOD-derived values are not usable before the next executable session unless an earlier defensible availability time is proven.
- Monthly revenue uses the conservative post-M+1/10-close -> next tradable open convention unless a validated contract supersedes it.
- Financial statements require actual filing/publication availability or a defensible conservative report-specific lag.
- Historical classifications must be dated; current taxonomy may not be backfilled into history.
- Corporate-action treatment must be source-defensible; unresolved cases fail closed.
- Missing/unverified values are `NA`, never favorable-state fill or zero unless a canonical contract explicitly defines zero.
- Downstream outcome/performance fields never reconstruct missing source, taxonomy, or decision-time truth.

## Formal input classes

`YES`, `NO`, `DIAGNOSTIC_ONLY`, `PENDING_PROVENANCE`, `PENDING_PIT_CHECK`.

## Canonical data families

| ID/family | Role | Canonical location | Stable status/constraint |
| --- | --- | --- | --- |
| Run One bootstrap packages | provenance/reference | `DATA/Initials/` when locally present | read-only reference; formal use requires source/PIT certification |
| Monster50 dated-industry reconstruction | dated classification evidence | `DATA/derived/monster50_job1/industry_reconstruction_20260909/` | versioned reconstruction input; no static current-industry backfill |
| Monster50 D35 controlled copy | diagnostic exclusion evidence | `DATA/derived/D35_LOW_GROWTH_EXCLUSION_MINIMIZATION/low_growth_exclusion_minimized_rules_D35.csv` | diagnostic only; outcome-tainted discovery is not live input |
| TW-G consumed handoff evidence | historical reference/provenance | `HISTORY/ingress/tw_g_gpt_handoff_20260910/` | reference only; not model authority or a daily state ledger |
| TW-G historical daily foundation | deterministic source/state foundation | `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` | unresolved source intervals remain explicit NA/fail-closed |
| Monster50 CA closure | corporate-action research evidence | `DATA/derived/monster50_job1/ca_accounting_closure_20260910/` | research/PIT proxy until entitlement/source contract is complete |
| Job34 retained raw cache | resumable raw acquisition cache | `DATA/raw/tw_g/acquisition_breaker_20260911/` when locally present | preserve; never overwrite/delete during governance cleanup |

Artifact row counts, sensor counts, pending counts, and current completion percentages do not belong in this catalog. Store immutable file-level hashes/provenance in the Source Manifest and current execution facts in CURRENT_STATUS/current evidence.