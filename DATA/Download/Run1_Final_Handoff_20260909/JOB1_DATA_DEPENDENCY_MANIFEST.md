# Job 1 Data Dependency Manifest

Status: `IMPLEMENTATION_LEVEL__FAIL_CLOSED`

| Consumer | Required items / range | Decision time / PIT | Run One path | Run Two / fallback | Blocker |
| --- | --- | --- | --- | --- | --- |
| Rapid20 D93-8 | `date,code,open,high,low,close,volume`; 2017-2025; 0050 | close before next-session signal; CA 60-session quarantine | legacy market packs `01...zip`, `02...zip` | Read-only proxy; no substitute | Formal certification |
| Rapid20 thresholds | `year,ret60,ret10,vol20,vol5_20,rs20,training_start,training_end,pit_valid,lane,source_hash_ref` | prior training ends before signal | `DATA/derived/S-M10-001/n100_rapid_only/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv` | Model spec values; proof `465cfb...bf205` | Source certification |
| D35/D36 | Eight exact clauses | historical labels only; forbidden live inference | Backup `.../low_growth_exclusion_minimized_rules_D35.csv` | Controlled copy; 1743 bytes, `b7f10c...2b15b` | Outcome-tainted forward rule |
| Monster50 D31 | code, industry, valid_from/to, vintage, available_at; 2017-2025 | valid on signal date; no current backfill | `DATA/D93_MONSTER50_SOURCE_TO_GENERATED_CLOSURE.md` | Missing; fallback forbidden | Original semantics |
| Monster50 price | OHLCV, 0050, CA/adjustment truth | event/release before decision | legacy packs + official event route | quarantine-only proxy | Formal certification |
| Monster50 revenue | values, filing timestamp, revision vintage | M+1/10 close then next open | fundamentals monthly revenue | Amber; no vintage fallback | Historical pool provenance |
| Crash/M10 | D5 market features/D7 stage | decision time only | current D5/D7 contracts | no schedule replay | Downstream only |
| TW-G P1 | PIT Taiwan prices, constituents, breadth, AD, leaders | daily 1260/252 warm-up | `TW_G_V01_MARKET_SAFETY_SPEC.md` | source reconstruction | Implementation |
| TW-G P2 | credit/funding/SLOOS/margin/interbank/default | release time | `TW_G_V02_P2_P7_CONTRACT.md` | certification pending | Implementation |
| TW-G P3 | vol, US indices, FX/JPY, flow/OI | prior external session cutoff | v0.2 contract | flow/OI missing | Implementation |
| TW-G P4 | inflation/yields/policy/FCI | release timestamp only | v0.2 contract | forward-policy source pending | Implementation |
| TW-G P5/P6/P7 | earnings/macro/valuation/leverage | release/PIT universe time | v0.2 contract | `SOURCE_MISSING` allowed only as NA | Implementation |
| M / I | `candidate_score=I*M`; I=1 | G not rank input | D79 evidence | M deferred; no fallback | Job 2 |

Run One remains read-only. Any unavailable field is `NA/SOURCE_MISSING`, never imputed from current classifications or outcomes.
