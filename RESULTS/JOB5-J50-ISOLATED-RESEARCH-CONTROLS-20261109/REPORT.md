# J5.0｜隔離共同帳：來源、出場與買力驗證

**2018–2025 隔離動態共同帳仍為 UNKNOWN。** 已核對授權窗的 1,948 個交易日，從 2018-01-02 盤前起可連續受理 **0 日**；整段不生成策略訂單、損益、年度勝負、回撤或資金與曝險歸因。2017 年的 246 日僅供暖機。正式九年原 V5／held250／0050 配對仍為 **UNKNOWN**，目前不能判定 held250 或其他調整能否改善基準。

[前單整體基準](../JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109/REPORT.md)的四條保守 35 bps 衍生帳各有 2,194 日，原樣沿用，未重跑。前單已另有 2018-01-02 空倉資金窗的單獨 0050 現金對照，採相同起始本金、單邊 35 bps、現金入帳與不再投入假設。它沒有本次成對策略帳可配對，不能推導三方勝負；本單未擴作 0050。

## 共同帳從哪裡斷開

| 依賴 | 可驗證 | 對比較的限制 |
|---|---|---|
| 第一個盤前 | 2018-01-02 的前一交易日是 2017-12-29；開市基準為台北 09:00。Monster50 當時不足 252 個先前特徵合格日，因為整個 2017 只有 246 個交易日。Rapid20 固定門檻表從 2018 年起，產生器按訊號年內連接，無 2017 對應列。相同合格特徵的測例在 2018-01-02 收盤可過門檻，盤前候選最早只能是 01-03，且以來源合格為前提。 | 暖機不足和缺門檻都是明確的規則／來源邊界。沒有可證的完整輸入、舊訊號或可承接為共同帳起始決策的零訊號回執。不能把缺項當零、把首單順延或繼承舊部位。 |
| Monster50 | JOB76R 在生成標籤及事後路徑篩選前落盤。重建產業區間涵蓋其代理資料清冊 3,766,335 筆；2,276 段是核准版本化重建輸入。留存 Radar 491,169、Core 144,841；驗 Core 是 Radar 子集、業別排名乘數與分數一致，Radar 首次留存是 2018-04-17。 | 原封存缺被拒母體、RET20 與當時可用時間。原始代理批次已補齊 RET20 和該代理的母體，但清冊內無缺漏不代表歷史母體完整。留存首日只在次一合格盤前才可能執行。 |
| Rapid20 | JOB77R 年度父流在建標籤前以落後報酬、滾動量價與事件後隔離生成。重合八年父流、留存父流及選擇器的日期／代碼：Radar 1,650、Core 820、High 133；Core／High 的強弱層可重算。Radar／Core 最早留存 2018-01-09，High 為 01-18。 | 已重建該代理的年度母體和輸出，仍無法證明當年母體完整、未列日有可受理的零訊號、報價與權益首次可用日或母體修訂史。來源差異見下。 |
| 共用排名與路由 | Monster50 先前日合併中位數門檻與歷史 CDF，等值納入 CDF；業別強度降序、同值代碼升序。Rapid20 的五項門檻等於也可過，必須同時滿足 PIT 標記、60 日隔離及 lane；Core／High 依既有強弱與 D36 條件。新共用 RET20 只以決策日、去重的 lane／tier 行排序，同值平均、缺值不入排名，Select ≥ 0.75。測例刪除、打亂或擾動標籤、後續報酬、已受理交易、成交、事後 censor 和未來權益欄，候選、層級、排名與 Exit 維持一致；改末日特徵和權益未改更早輸出。 | 共用 RET20 已在原始代理資料重建，不能升格為當時可用的正式排名；不使用保存分數、原成交名單或成交後排名補欄。G 規則固定，沒有可接共同盤前狀態。 |
| 較晚的獨立證據 | 前單有 2021-09-06 至 2025-12-31 的雙市場行情和路由報告，與本次日曆對齊為 1,051 日。權益與執行仍按前單證據等級和適用持倉處理。 | 交易所行情不能證明選股母體、當時可用時間或前段持股／買力；較晚沒有可獨立受理的動態共同帳。 |

[逐日來源與時鐘](EVIDENCE/source-clock.json)保留 2,194 個決策日、次一日曆交易日、兩個 lane 的狀態與每個選擇器的留存列數。沒有留存列的日以 null 表示；受理的已評估零訊號日為 **0**，意思是沒有可證的零訊號日。日曆下一日也不代替個別證券可下單或成交的證據。

[原始代理重建](EVIDENCE/proxy-rebuild.json)逐年讀取 2017–2025 的同一批唯讀行情來源；重現 Monster50 3,199,097 筆特徵與 Radar／Core 全部日期代碼、Rapid20 父流全部 1,650 筆，均無多列或少列。已補齊 Monster50 留存選擇器的 RET20。按預註冊口徑重建兩 lane 的共同排名，638,613 個帶層級列、1,937 日；160,846 列達 0.75，這是候選門檻診斷。可辨識 0 個 Monster50 及 1072 個 Rapid20 在既定代理生成器的零輸出日；仍為未受理。此路徑的原權益隔離輸入為 2017–2025 的 TWSE 事件資料，並未證明兩市權益當時可用或後續修訂已完整。

### Rapid20 2025 門檻的新版本證據

從既有唯讀 Recovery Anchor ZIP 只讀出一個門檻成員；1,322 bytes，SHA-256 為 `465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205`，與 002 程式內的來源引用相同。它與 002 固定值在 2018–2024 逐項一致，2025 的五個值全比 002 高。用相同日期、股票、隔離及五欄輸入驗證 2025 留存的 123 筆正向父候選，112 筆仍過，**11 筆不過**。這是留存子集的決策差異，沒有換用門檻重跑投組。另有衍生門檻表，其數值與 ZIP 一致，檔案雜湊不同。002 兩組 2025 數值之差已可重現；`a430de919b5f6150fc7dbdd626b0e80ebbad8a8a` 是 002 可追溯的寫入點，未提供該差異的原始修訂、訓練母體或生效證據。所有八個年度的當時可用時點仍 UNKNOWN；訓練截止日不能充作發布日。

## 因果出場、整數成交與 held250

預註冊 SHA-256 `867cac04132b4881d8894b4e3c921b75bb4f03249c0dd728739ac72f808acb83`，使用 `J50-ISOLATED-CLOSE40-OBS20-V1`，兩個隔離控制套用同一規格。它從實際成交後的可見收盤起算，含成交日收盤；達可比成交基礎的 140% 或第 20 個有效收盤才留下意圖，必要 G 優先。舊 D46 的日內高價／目標價成交及完整未來視窗要求不適用；原 V5 的留存 Exit 日期只能驗證知悉時鐘，趨勢延長也不能補出原始 Exit。已保留兩者的證據等級。

- **出場與交割。** 週五收盤觸發，週一無成交、週二前收過期、週三公司行動阻擋。持股 2,000、銀行現金 NT$10,000、交易應收零。週四按 1% 容量成交 1,000 股 × NT$100，35 bps 為 NT$350，NT$99,650 應收下週一 T+2 收盤入帳。交割日盤前仍只有 NT$10,000 已交割，次日盤前 NT$109,650。確認買力只在成交已知且按期限可用後才可計入；當日未成交賣款、較晚信用及較早應付缺口均已驗證。剩餘 1,000 股的退出意圖保留。缺報價／停牌不推進有效觀察；不明權益基礎不觸發價格條件，必要 G 意圖仍可留下但須有可行路由。
- **held250。** 249.99 bps、age 4 延後；250 bps 或 age 5 放行。整步成功才推進 epoch，只有已對帳的正數實際 held-routine 成交才重置。零成交、進場、替換或必要 G 不重置，失敗與過期預覽不提交。原 10 bps 載體唯讀驗到 2,193 個成功 epoch、1,320 次重置、307 個僅進場或替換的 epoch；本次新時鐘只有測例。原版在 Exit 成交後以當日開盤持股計算，隔離口徑只用盤前實際持有及先前可知的價格。新整數路由與原 held250 在整體帳上的等效性仍為 UNKNOWN，尚需把實際票與同一成功步驟核對後才提交狀態。

[預註冊](EVIDENCE/preregistered-contract.json) · [Exit／35 bps／T+2 與 held250 測例](EVIDENCE/exit-clock.json) · [原 held250 epoch 證據](EVIDENCE/held250-original-epoch-witness.json) · [獨立審查回收](EVIDENCE/native-review.json)。Core 名稱勘誤以原預標籤來源核定；原預註冊檔仍保持原始 bytes。獨立審查的不同出場定義未採用；本次重現的是原預註冊規則。

解除缺口須先從 2017-12-29 的決策開始，建立完整可版本化的逐日母體、被拒及零訊號記錄，含證券與路由生命週期、RET20、門檻原件與實際可用時點，以及當時已知的權益與 G；解釋 2025 門檻版本差異。再以同一條可證連續鏈接上新整數票、資金與兩方成功步驟對帳。未取得前不出策略排名，亦不變更原模型、G、防禦、2026 封存或正式身分。

## 重現

從 002 研究工作區執行：

```powershell
$task = 'RESULTS/JOB5-J50-ISOLATED-RESEARCH-CONTROLS-20261109'
$runOne = 'C:/Users/User/Desktop/OPEN_AI/飆股'
$out = 'DATA/local/job5-isolated-controls'
New-Item -ItemType Directory -Force $out | Out-Null
python -B -m CODE.job5.isolated_proxy_rebuild --raw-root "$runOne/HISTORY/legacy_sources" --out "$out/proxy-rebuild.json"
python -B -m CODE.job5.isolated_source_gate --threshold-anchor "$runOne/HISTORY/legacy_sources/00_Recovery_Anchor_CORE.zip" --threshold-lead "$runOne/DATA/derived/S-M10-001/n100_rapid_only/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv" --proxy-receipt "$out/proxy-rebuild.json" --out "$out/source-clock.json"
python -B -m CODE.job5.isolated_exit_clock --out "$out/exit-clock.json"
python -B -m CODE.job5.audit_held250_epoch_witness --out "$out/held250-original-epoch-witness.json"
python -B -m unittest tests.test_job45_held_routine_batch tests.test_job5_execution tests.test_job4_rotation_exit_clock tests.test_job4_im_addreduce_lifecycle tests.test_rapid20_pit_sources
Get-FileHash "$task/EVIDENCE/proxy-rebuild.json", "$out/proxy-rebuild.json", "$task/EVIDENCE/source-clock.json", "$out/source-clock.json", "$task/EVIDENCE/exit-clock.json", "$out/exit-clock.json"
```
