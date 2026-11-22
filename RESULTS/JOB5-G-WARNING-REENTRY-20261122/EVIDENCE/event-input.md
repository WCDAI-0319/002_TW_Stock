# 11 月獨立事件推論入口

本工單歷史驗收只用 2017–2025。協調端可用本入口輸出 2026-11-02 至 11-20 的原 G、只調 G 與候選時鐘，事件資料及輸出留 002 的 `DATA/local`。該段績效、走勢與實際回補分析由協調端另作診斷。

## 凍結來源與暖機

- `infer_g.py historical` 使用 [原引擎](../../../CODE/tw_g/engine.py) 與 [來源物化](../../../CODE/tw_g/materialize.py)，核對 [G 重建來源指紋](../../../DATA/derived/job4_corrective_gcond_jev_20260927/g_closure_lineage.csv)。權重與各池預算按 `G_COMPOSITION_STAGE_LOCK.json`，燈號用原 `LIGHT_SWITCH_015` 與其 Yellow 速度 75 的現行重播版本。分段候選只改股票上限控制。
- 日、週、月、季百分位窗分別為 1260／260／60／20 筆，最低 252／52／24／16 筆有效觀測。滿窗前用原擴張分位。各源原始衍生特徵另需自身歷史，例如 MA200、52 週高低，涵蓋後才填值。池速度由 5／20 交易日風險變化及既有分位組成，完整歷史餵入原引擎與回補狀態機。
- 原可用時點為 Asia/Taipei 交易日 09:00 backward as-of 且含等時點。可得時間取實際發布和供應端可用時鐘、來源最低延遲及合成最晚組件的限制。時間餵入 D 的 G，研究帳以 D 為決策日，從 D 的下一個合法交易開盤執行。開盤後發布的原件不得回填到當日 09:00。輸出外部交易日曆的下一個市場開盤供核對，單一標的的可成交日仍須核停牌、交割與可成交報價。

## 事件輸入

以帶欄名的 CSV 傳入觀察資料。逐筆摘要存下列欄位，原始發布檔、轉換公式、時點佐證與 SHA-256 原件由協調端保存在外部事件包。

```text
sensor_id,source_id,source_path_or_url,series_id,formula_id,vintage,observation_date,released_at,available_at,valid_to,lineage_kind,raw_artifact_sha256,raw_value,value
```

- `released_at`、`available_at`、`valid_to` 帶時區。有效期用原來源發布／有效規則，版本用當時可見的原檔和修訂。每筆事件原件不得晚於 11-20 09:00 可得。歷史輸入按原有效期驗證 2017–2025，未附新鮮度證據的歷史舊值不延用到 2026。
- 原始層輸入以現有轉換程式生成 `value`，向上惡化的 0–100 分位。原槽 `ORIGINAL` 需對得上凍結來源指紋表的 `actual_series_id`、`actual_source_id`、`formula_id`。凍結內已採納的 P5R.1／P7R.1 等替代採 `FROZEN_REPLACEMENT`，沿原槽權重和原公式。未證明等價或屬研究代理的原件標 `PROXY`，只輸出旁證；不進原版或候選。
- 日曆 CSV 欄名 `date`，依官方交易曆依序給 2026-01 至 11-20 的全部交易日，另附一個下一市場開盤日以便落地末日訊號。事件資料同樣從 2026 年開始連續提供，涵蓋所需發布歷史。2025 年底後到事件間的缺口保留 UNKNOWN，禁止以 11 月收盤事後補回。
- 缺原件使用空缺、過期值失效、同槽同可用時點衝突拒絕。輸出七池有效覆蓋、狀態、上限，原 015 與現行 Yellow75 分列。可從 `phase`／`warning`／`original_overlay_cap`／`candidate_cap` 逐日查首警與各階段。`event-clock.json` 提列首個仍早於原上限退讓的預警、下一市場開盤、各級回補以及截止未結。未有可核警報時保留 UNKNOWN。停牌、缺後續開盤或仍未回補的成本留未結。

```powershell
$evidence = 'RESULTS/JOB5-G-WARNING-REENTRY-20261122/EVIDENCE'
python -B "$evidence/infer_g.py" historical --out DATA/local/job5-g-warning-reentry/inference
python -B "$evidence/infer_g.py" event --supplement $eventReleaseCsv --calendar $twTradingDaysCsv --out DATA/local/job5-g-warning-reentry/november-event
```

上例第二行事件命令限協調端獨立診斷。此入口不讀帳戶 NAV、未來報酬、策略成交或 2026 走勢。歷史 [逐日輸出](historical-signals.csv.gz) 和 [核對結果](inference-check.json) 供比對發布欄位及原版時序。
