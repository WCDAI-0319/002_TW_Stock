# Source Manifest

This file owns stable source identity, canonical source path, provenance/hash references, PIT class, and source-specific limitations. It does not own current execution counts, blocker status, or task authorization.

## Initial source packages

The user-supplied annual packages and Run One evidence bundle are bootstrap provenance. Their file hashes remain the identity key; formal use still requires the applicable data/PIT contract.

| Source | Canonical local family | Provenance |
| --- | --- | --- |
| annual 2017-2025 packages | `DATA/Initials/Initial_Files/yearly_<year>.zip` when present | user-supplied immutable package; retain original SHA256 in acquisition metadata |
| Run One evidence bundle | `DATA/Initials/Initial_Files/飆股.zip` when present | user-supplied read-only evidence bundle; not authority by itself |

## Canonical source registry

| ID | Source identity | Canonical path | PIT/provenance class | Stable limitation |
| --- | --- | --- | --- | --- |
| `M50-INDUSTRY-RECONSTRUCTION-20260909` | user-approved dated industry reconstruction package | `DATA/derived/monster50_job1/industry_reconstruction_20260909/` | versioned PIT reconstruction input | historical intervals only; no static current mapping substitute |
| `M50-D35-CONTROLLED-COPY` | controlled historical D35 evidence | `DATA/derived/D35_LOW_GROWTH_EXCLUSION_MINIMIZATION/low_growth_exclusion_minimized_rules_D35.csv` | diagnostic evidence | not a live inference input |
| `TW-G-GPT-HANDOFF-20260910` | consumed Run One/TW-G reference package | `HISTORY/ingress/tw_g_gpt_handoff_20260910/` | reference-only; per-file evidence manifest | not new Run Two model truth and not a materialized daily ledger |
| `TW-G-HISTORICAL-DAILY-FOUNDATION-20260910` | official/certified source panels plus deterministic TW-G materialization | `DATA/derived/tw_g_job1/historical_daily_foundation_20260910/` | governed by `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` | uncertified/missing intervals remain NA and add no formal coverage |
| `M50-CA-ACCOUNTING-CLOSURE-20260910` | official TWSE corporate-action reference snapshots | `DATA/derived/monster50_job1/ca_accounting_closure_20260910/official_source_snapshots/` | PIT proxy research only | reference-price events do not uniquely reconstruct entitlement economics |
| `M50-INDUSTRY-SEED-TWSE-20170103` | official TWSE dated category snapshot | `DATA/raw/monster50_pit/TWSE/2017-01-03-expanded-categories/` when present | PIT amber | single dated seed; not a full interval chain |
| `M50-0050-TWSE-202501` | TWSE historical 0050 route probe | `DATA/raw/monster50_pit/TWSE/0050/2025-01/` when present | PIT amber | route probe only; not full-period certification |
| `M50-LEGACY-OHLCV-2017-2025` | recovered Run One daily OHLCV packages | read-only Run One evidence path | PIT proxy research only | vendor/vintage/CA treatment not fully certified |
| `M50-MARKET-TWSE-20170103` | official TWSE all-market dated response | `DATA/raw/monster50_pit/TWSE/market/2017-01-03/` when present | PIT amber | one-date evidence, not full-period scanner source |
| `TWSE-TWT49U-EXRIGHT-2017-2025` | TWSE ex-right/ex-dividend reference-price endpoint | `DATA/raw/monster50_pit/TWSE/ex_right/<year>/` when present | PIT proxy research only | quarantine/reference evidence, not an adjusted-price ledger |

Exact raw-response hashes, retrieval metadata, and per-file evidence belong with the source's local manifest/evidence manifest so this registry stays stable and does not become a changing execution ledger.