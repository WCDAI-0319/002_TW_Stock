# 002｜11/02–11/20 七池來源與可交易時序

**本窗第一個有足夠原件證明的 G 上限，是 11/02 09:00 可知、11/03 開盤可套用的 50%。** 10/30 SOX 已在紐約收盤發布，按原式重建的 P3.4 下跌風險分位為 98.8492，高於原 015 與現行 Yellow75 共用的 98.5 橘燈門檻。11/03 為實際交易日，0050 公開開盤價 NT$102.50，按 T+2 為 11/05。七池完整燈號、候選首次早警、是否實際減碼與費後避跌仍為 `UNKNOWN`。當時持股、逐票價格與交易限制也尚未確認。[SOX 正式編製方法](https://indexes.nasdaq.com/docs/methodology_SOX.pdf) · [證交所 0050 日表](https://www.twse.com.tw/rwd/zh/afterTrading/STOCK_DAY?date=20261101&response=html&stockNo=0050)

## 已知的橘燈條件

- 凍結引擎的橘燈 C 路徑，只需一個核心池原訊號達 98.5，或同池三個原訊號達 95。已取得的 P1 覆蓋足以讓引擎可判讀。原入口的日資料未餵入回復波段，因此橘燈 C 成立時完整資料只可能維持橘燈 50% 或轉成更嚴的紅燈 0%。補齊其他原件不會消除這個已證條件。候選的額外上限也受原生上限限制。[凍結訊號入口](../JOB5-G-WARNING-REENTRY-20261122/EVIDENCE/event-input.md) · [逐筆門檻證據](EVIDENCE/event-bounds.json)
- 九個決策日有此可證上限，分別為 11/02、04、05、06、09、10、17、19、20。11/02 已能在 11/03 開盤依上限調整，早於 11/06 跳空與 11/16–20 下跌週。這是相對市場時鐘的先後關係。實際持股是否高於上限、能減多少、當天是否成交，需原帳錢包與限制逐票核對。
- 11/19 09:00 已有 P1.5 98.9762 的可證門檻，11/20 開盤可套用。11/20 09:00 再由 P1.5 99.3532 及 P3.3 98.6905 獨立支撐至多 50%，因此截至該次決策尚無回到完整曝險的證據。11/23 只作次一預定市場開盤，實際開盤及回補成本不在本窗，維持未結。

## 各池原槽覆蓋與缺口

覆蓋率用凍結權重除以原池預算，逐日皆依截至台北 09:00 可用且未過期的來源算。權重覆蓋 0 代表本次尚無通過准入的該池原槽，該池風險狀態維持缺值。13 個原槽在 15 個事件決策日都有輸入，共 195 筆，有逐筆日期、來源 SHA、可用時點及生效上限可查。[逐槽時鐘](EVIDENCE/event-sensor-clock.csv)

| 池 | 已准入覆蓋 | 可核資料或精確缺口 |
| --- | ---: | --- |
| P1 | 60.66% | P1.1–P1.6、P1.16 由證交所 TAIEX OHLC 依原式延伸。加權收盤與 FMTQIK 的 213 日逐日一致。P1.7–P1.15 的 TWSE／TPEx 股票廣度、限跌及點時權重仍缺 2026 連續原件。 |
| P2 | 0% | BAMLH0A0HYM2、BAA10Y 原 CSV 查詢逾時。11/02 聯準會 SLOOS 原件可證大型／中型及小型企業收緊淨百分比 1.7%／5.1%，台北 11/03 03:00 發布，原 ALFRED 首發季序列仍待組齊。CBC 隔夜拆款有完整觀測日，未證每日發布上界。MI_MARGN 已取 213 日 2026 當日初報值，2024-12-10 至 2025-12-31 之間的 256 個交易日仍缺原件，P2.5 排名保持未驗。FSC 本國銀行不良債權比首發序列未完備。OFR 資金壓力屬代理，官方發布落後兩個美國營業日。 |
| P3 | 44.76% | P3.1–P3.6 已核 FMTQIK、Cboe VIX／VIX3M、Nasdaq SOX／COMP、CBC 收盤匯率。Fed H.10 可核 11/16 紐約 16:15 發布的日圓原件，資料只到 11/13，凍結 FRED DEXJPUS 的逐次可得版本仍缺。P3.8 的 T86 同母體資金流、P3.9 原外資期貨與 P3.10 的日圓／美債完整同步鏈仍缺。 |
| P4 | 0% | DGS2、DFII10、T10Y2Y 及原 Fed／台灣利率、通膨與 NFCI 版本未組齊。 |
| P5 | 0% | 凍結 P5R.1 仍缺發行人 MOPS 營收首次申報與點時母體。財報及經濟部外銷訂單原版逐時資料尚未形成能跑原式的連續面板。 |
| P6 | 0% | 財政部 10 月進出口初步統計可證 11/09 16:00 發布，表 1 的新臺幣首發暖機、工業生產、零售、就業與實質薪資尚未組齊。 |
| P7 | 0% | P7R.1 與 P2.5 共用的 MI_MARGN 原始值已到 11/20，256 日暖機缺口仍影響排名。其餘證交所估值、持有結構、集中度、掛牌、衍生品及權益原件未齊。 |

原槽 69 項的系列 ID、權重、事件缺日與未准入原因見 [逐槽缺口](EVIDENCE/pool-source-gaps.csv)。P2 與 P3 的上述來源核對分別引用 [Fed SLOOS 正式發布信](https://www.federalreserve.gov/data/documents/sloos-202610.pdf)、[Fed SLOOS 表 1](https://www.federalreserve.gov/data/documents/sloos-202610-table-1.pdf)、[CBC 隔夜拆款](https://www.cbc.gov.tw/tw/lp-641-1.html)、[證交所融資融券發布及初報說明](https://www.twse.com.tw/exchangeReport/MI_MARGN?date=20261119&response=html&selectType=MS)、[OFR 資金壓力指數發布](https://www.financialresearch.gov/financial-stress-index/)、[Fed H.10 當週發布與時鐘](https://www.federalreserve.gov/releases/H10/)、[財政部發布預告](https://www.mof.gov.tw/singlehtml/384fb3077bb349ea973e7fc6f13b6974?cntId=856cf6c5ea4646208d3b8345b3bb46e2)。

## 發布時鐘與事件標記

- TAIEX 使用交易時段即時指數與官方月 OHLC 的原版定義，FMTQIK 用相同基準的收盤指數。以原交易日結束作保守發布上界，最早用於次一台北 09:00。這是由正式揭示時制支持的上界，精確檔案上線秒數未逐筆保留。Cboe 日值用紐約 16:16 保守上界，Nasdaq 日值用 17:16，上線後再轉台北時區。CBC 收盤匯率公告最遲 17:00。事件輸入檔同列可用和有效期，下載時間只留在來源清單。[證交所行情揭示](https://www.twse.com.tw/zh/about/company/service.html) · [Cboe VIX 時制](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf) · [Cboe VIX3M 時制](https://cdn.cboe.com/api/global/us_indices/governance/Volatility_Index_Methodology_Selected_SPX_Target_Expected_Volatility_Term_Indices.pdf) · [Nasdaq Composite 方法](https://indexes.nasdaq.com/docs/methodology_COMP.pdf) · [CBC 匯率時制](https://www.cbc.gov.tw/tw/lp-645-1-1-60.html)
- 逐日用原 `infer_g.py event` 得到 15 筆含 015、Yellow75、候選上限的**已准入子集**輸出，完整七池欄位每日另標 `UNKNOWN`。P1 過 60%，P3 為 44.76%，缺第二個過門檻的池，早警結果 15 日皆未知。子集的分段升級不能確證完整回補。歷史原版與現行引擎各 2,194 日的重建核對仍一致。13 個准入指標及 CBC 隔夜拆款的歷史重疊末季各 61–64 筆，分位最大差小於 0.000000001 點。
- 11/02 前一筆 10/30 TAIEX 收盤來自同一月度原件。11/06 指數開盤比前收低 6.40%，該日 0050 開盤 NT$89.95。11/16–20 指數由前週五收盤跌 17.50%，11/20 收 36,033.29，0050 當日開盤 NT$87.25。本次日曆端點回傳 116 年版，全年交易日以 2026 年兩張獨立官方交易日表對齊。週末後日期只列一般週期的預定值。35 bps、T+2 表欄交協調端沿原口徑套用，報價未充當成交或交割回執。[TAIEX 官方 OHLC](https://www.twse.com.tw/indicesReport/MI_5MINS_HIST?date=20261101&response=html) · [每日市場成交量](https://www.twse.com.tw/zh/trading/historical/fmtqik.html) · [證交所交易及交割說明](https://www.twse.com.tw/en/products/system/trading.html)

## 成果與重現

- [逐日燈號、開盤與模擬 T+2](EVIDENCE/event-timeline.csv) · [加權與 0050 未調整行情](EVIDENCE/twse-event-prices.csv) · [來源、雜湊與逐日暖機缺口](EVIDENCE/source-audit.json) · [原生受理與審查回執](EVIDENCE/review.json)
- 以 [原凍結入口](../JOB5-G-WARNING-REENTRY-20261122/EVIDENCE/event-input.md) 及下列命令，從證交所、Cboe、Nasdaq、央行原件與固定歷史暖機重現。擷取的原件與時間戳留在 `DATA/local/job5-november-g-event/public-raw`。重抓易變來源可能得到不同位元，原始檔以來源索引雜湊為準。原事件資料只服務本工單，正式 2026 策略成果、歷史 KPI、跨帳費後裁定均沿原分工。

```powershell
$e = 'RESULTS/JOB5-NOVEMBER-G-EVENT-SOURCES-20261122/EVIDENCE'
$l = 'DATA/local/job5-november-g-event'
$g = 'RESULTS/JOB5-G-WARNING-REENTRY-20261122/EVIDENCE'
python -B "$e/capture_public.py"
python -B "$e/capture_public.py" --margin-warmup
python -B "$e/materialize_subset.py"
python -B "$g/infer_g.py" event --supplement "$l/admitted-supplement.csv" --calendar "$l/calendar.csv" --out "$l/partial-engine"
python -B "$e/package_event.py"
```
