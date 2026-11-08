# Job 5 替代基線因果驗證

**判定：現有替代基線尚不能啟動正式 35 bps 回測。** 兩個 lane 已找到標籤前
的候選產物，足以替換以事後 `ca_admissible_by_tier` 篩選入場的舊來源設計；
但完整 2017–2025 決策範圍、原資料可用時點與因果 Exit 尚未驗收。本單在
資料與規格判定處停止，原 V5、held250 及 49 組舊探索證據各保留其身分。

## 候選母體與時鐘

| Lane | 已驗證 | 尚未證明 |
| --- | --- | --- |
| Monster50 | [JOB76R](../../CODE/monster50/run_job76r_d20_refinement.py) 先寫 `candidate_streams.csv.zip`，之後才產生標籤與評估截尾。Radar `B_PARENT_REFERENCE` 有 **491,169** 個不重複 date/code；Core `B_SOFT_W0.5_S3.50` 有 **144,841**，全為 Radar 子集。兩者均有 `decision_time_only`、與標籤前 grid 筆數吻合，從 2018-04-17 到 2025-12-31。 | 輸出是入選列，沒有全日抑制與零訊號帳，也沒有逐列原行情／產業原始可用時間。前 252 個合格歷史 session 暖機屬既有生成規則。2017 保存日曆只有 246 日，零列與暖機一致；不能把無輸出當成全市場已完成 PIT 盤點。 |
| Rapid20 | 新定位 `selector_candidate_streams.csv.gz`，其鍵取自 [JOB77R selections](../../CODE/rapid20/run_job77r_select_entry.py)，並非從標籤命中或 CA admissible 反推。全檔 **23,052** 個 selector/date/code 鍵與帶標籤檔完全一致。從八年 annual parent 與合併 parent 重核 Radar **1,650**、Core **820**、High 對應的 `REFINE_W_V2.100_R0.750_D36_ON` **133** 個鍵，均與候選輸出相符。全 1,650 個 parent 的 `training_end < signal_date`。 | [Annual features](../../CODE/rapid20/run_job77r_year.py) 只寫 2018 起的 parent；2017 有日曆，沒有 parent 或該年的門檻。2018–2025 的候選鍵可復用，2017 不能用標籤表、後年門檻或整段零訊號補作原決策證據。歷史 High 名稱的無 `REFINE_` 版本在該輸出為零列，須在新身分明示綁定所用 selector，不能假設舊報表已包含這 133 列。 |

Rapid20 兩份 parent 的 date/code、訓練時點相同。CSV 轉存後有 41 個
特徵儲存格的浮點尾數不同，最大絕對差約 `4.44e-16`；在已指定的兩個
refinement 上，實際入選鍵完全一致。這是用已存特徵的篩選核對，未執行
候選生成、交易或績效回放。

Rapid20 的舊 generator 以 `signal_year` 找回凍結的 prior-year 門檻，
程式有檢查訓練截止早於訊號，仍缺各門檻版本首次可用的證據。新決策路徑須
核對明示生效與可用時點後按 as-of 選版本，不把曆年當成交易特徵或例外。

## 決策輸入、公司行動與 Exit

- **入場與 tier**：封存 `sources.py` 的 `ca_admissible_by_tier` 必須從新
  基線的入場與 tier 輸入排除。Monster50 的舊旗標看 entry 到 horizon end
  的缺條款事件；Rapid20 的 [evaluation flag](../../CODE/rapid20/job77r_select_entry.py)
  同時使用下一開盤與未來 10 日的 label eligibility。兩者都屬評估欄位。
  本次以獨立候選產物檢查選股鍵，全程沒有以該旗標決定入場或 tier。
- **當時可知的公司行動**：[CA quarantine](../../CODE/monster50/corporate_action_source.py)
  只從事件日向後標記，並把可用邊界設為事件日收盤、供後續交易日使用。
  [TWT49U 來源紀錄](../../DATA/SOURCE_MANIFEST.md) 明列為 2017–2025
  TWSE 代理證據，歷史端點不能證明當時版本，也不能補出 TPEx 權益條款。
  新決策路徑要有事件首次可用時點與 market/code 覆蓋，未知須可識別；
  不能用事後未來路徑補齊。Monster50 另須保留產業區間的起迄與來源等級，
  Rapid20 必須保持已知行情／0050 特徵與訓練截止的時序。
- **因果 Exit**：封存的前一觀察收盤決策、下一時段撮合、G 退場優先及
  T+2 日帳可作新規格與負例參考。該 Exit 是獨立 cohort 的診斷規則。
  舊 V5 的 source-close Exit 時鐘只能解釋既有載體的已存事件，不能替
  新候選補 future exit。新基線須先固定只讀已發布事件與先前價格的
  Exit 規則，驗缺價、停牌、未成交、必要 G 退場及 2025 期末的待處理狀態。

## 最小可行修復與停點

1. **先決定 2017 的處理。** 若要求兩個 lane 都有完整決策資格，取得
   經證明的前置行情、歷史產業與 Rapid20 2017 門檻／生成來源。若採新
   暖機定義，明示兩個 lane 的起始資格、2017 現金／其他 lane 規則，
   以及與 0050 對照的可比性。不能沿用封存的 Activation 自動補空做法來
   遮蔽 Rapid20 缺證據。
2. **釘住新來源身分與允許欄位。** 使用兩個標籤前候選來源，保留逐日
   明示零列與未評估差別。把每個 decision input 綁到可用時點、版本與
   市場／股號。執行前驗證任何移除或打亂評估旗標皆不改變決策鍵、分級、
   順序與 Exit；未確認的 CA、產業或行情修訂不得回填。
3. **先驗時鐘再凍結比較規格。** 用針對案例驗證同一事件在公開前、
   收盤後、隔日無報價與跨年底時的行為。之後再固定共同 2017–2025 日曆、
   NT$1,000,000、每邊 35 bps、相同 0050 零股／成交情境、G 優先、交割與
   期末標記。候選與 0050 必須以相同情境比較，既有指數可保留作基準來源。

本單核對依[現行 SPEC](../../CENTRAL/SPEC.md)、
[Job 5 Roadmap](../../CENTRAL/ROADMAP.md)與[資料可信度](../../DATA/PROJECT_DATA_TRUST_POLICY.md)。
[前單盤點](../JOB5-CONTROL-EVIDENCE-RECOVERY-20261108/REPORT.md)中的 49 組
仍用於重現原診斷。正式回測、基線採納與 2026 開封均未執行。
