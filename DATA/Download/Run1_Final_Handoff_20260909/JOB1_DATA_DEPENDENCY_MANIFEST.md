# Job 1 Data Dependency Manifest

Status: `HANDOFF_FAIL_CLOSED`

| Consumer | Required input | Run One source | Run Two state | PIT/action |
| --- | --- | --- | --- | --- |
| Rapid20 D93-8 | 2017-2025 OHLCV + 0050 rows | `HISTORY/legacy_sources/01_Raw_Market_2017_2021.zip`, `02_Raw_Market_2022_2025.zip` | Read-only proxy | `PIT_PROXY_RESEARCH_ONLY`; decision data before signal; formal source certification pending. |
| Rapid20 D93-8 | Yearly thresholds | `DATA/derived/S-M10-001/n100_rapid_only/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv` | Present in Run One, values copied to operational spec | Prior calendar years; proof SHA256 `465cfb...bf205`; copy remains evidence. |
| Rapid20 D36 | Eight-rule minimized file | Backup D35 path recovered | Controlled copy `low_growth_exclusion_minimized_rules_D35.csv` | Exact SHA256 `b7f10c...2b15b`; historical labels used in rule discovery, not forward authority. |
| Monster50 D31 | Dated industry intervals | `DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md`, diagnostic `DATA/derived/monster50_pit/` | Missing | Blocks original semantics; need code/industry/valid_from/valid_to/source/vintage/available_at. |
| Monster50 prices | Corporate action truth | Official event route plus legacy packs | Quarantine-only proxy | Not adjusted-price certified; blocks formal validation. |
| Monster50 revenue provenance | Publication/revision vintage | Fundamentals database monthly revenue | Amber/missing vintage | M+1/10 close then next open convention; no filing timestamps/revision proof. |
| TW-G P1-P7 | Sensor matrices | `DATA/TW_G_V01_MARKET_SAFETY_SPEC.md`, `TW_G_V02_P2_P7_CONTRACT.md`, derived matrices | Formula contract only | Source certification/PIT panel materialization required; commercial feeds may be required. |
| Crash/M10 | D5 inputs/D7 stage | Current D5/D7 architecture evidence | No new materialization | Current strong prior; no schedule replay. |

Run One remains read-only. Any unavailable field is `NA/SOURCE_MISSING`, never imputed from current classifications or outcomes.
