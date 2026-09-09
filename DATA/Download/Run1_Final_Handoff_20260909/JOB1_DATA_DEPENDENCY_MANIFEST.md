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
| Crash/M10 D5 | 0050 close/1D-3D returns/20D vol/close location; PIT advance/decline and up/down-volume ratios | T close, after close for T+1 | `DATA/REQUESTS/DATA-REQ-D5-M10-RAW-MARKET-FEATURES.md` | Generated only; missing input is `SOURCE_MISSING`, never a permission expansion | PIT_AMBER, corporate-action truth pending |
| Crash/M10 D7 | D5 fields; crash/recovery pressure, debt and RCR state | uses D5 `available_at`; generates next decision state | `CODE/n100_replay/m10_candidate_stage.py` | Generated replacement, archived schedule comparison-only | PIT_AMBER |
| D68 C4 | latest prior D7 stage/regime; decision-time weak/addon entry class | prior valid regime before entry | `DATA/GIM_CRASH_D68_SIDECAR.md` | RED all-block; BROAD_STRESS weak/addon only | historical diagnostic source status |
| TW-G P1 | PIT Taiwan prices, constituents, breadth, AD, leaders, limit/gap data | daily 1260/252 warm-up; actual close publication cutoff | `TW_G_V01_MARKET_SAFETY_SPEC.md` | each missing sensor is NA and valid weights renormalize | PIT-universe/taxonomy reconstruction |
| TW-G P2 | HY/Baa/funding/SLOOS/margin/interbank/default | source publication/release timestamp | `TW_G_V02_P2_P7_CONTRACT.md`, `sensor_contract_matrix.csv` | NA on unavailable series or uncertified funding splice | source/vintage certification |
| TW-G P3 | TAIEX/VIX/term/SOX/Nasdaq/FX/flow/TX OI/cross-asset inputs | latest eligible US session or exchange publication before Taiwan cutoff | `TW_G_V02_P2_P7_CONTRACT.md`, coverage matrix | NA if cutoff/required asset condition fails | source cutoff and OI/flow certification |
| TW-G P4 | inflation/yields/Fed/TW policy/FCI | actual release timestamp; no later revision/backfill | `TW_G_V02_P2_P7_CONTRACT.md`, coverage matrix | NA on absent release; no release is not zero | vintage and forward-policy/FCI certification |
| TW-G P5 | revenue/EPS/margin/guidance/export/semi/capex/FCF/customer data | release and PIT firm universe time | v0.2 contract and matrices | unavailable feeds remain `NA/SOURCE_MISSING` | PIT snapshots and structured disclosure feeds |
| TW-G P6 | IP/exports/retail/unemployment/payroll/consumer/delinquency/bankruptcy | official release timestamp | v0.2 contract and matrices | unavailable release remains NA | release vintage certification |
| TW-G P7 | valuation/ERP/concentration/margin/options/IPO/financial ownership data | PIT universe/financial release time | v0.2 contract and matrices | unavailable field remains NA | PIT taxonomy/universe and financial sources |
| M allocation / I | lane, tier, strength, prior same-key 10D, prior closed losses 60D; I=1 | decision-time labels and live memory ledger only | `CODE/n100_replay/gim_portfolio_governor_d79.py` | score-proportional target within G cap; MISSING fields score 0 | D73 labels/memory are historical diagnostic until generated |

Run One remains read-only. Any unavailable field is `NA/SOURCE_MISSING`, never imputed from current classifications or outcomes.
