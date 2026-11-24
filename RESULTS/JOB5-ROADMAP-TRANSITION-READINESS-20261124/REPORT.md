# Job 5 轉段就緒驗收

Job 5→Job 6 已接入既有 `transaction transition`。現行 Job 5 處置仍為 `EXTERNAL_WAIT_OR_DEPENDENCY`，遠端權限為 `JOB5 ACTIVE`、`job6_authorized=false`。原 G 及 V5 維持為研究對照，2026 封存。

## 轉段驗證

- 沿用原 Coordinator 的精確使用者原文與 SHA-256、遠端 main／INPUT／STATE、新 INPUT、同一 Writer、核准 checkout 及既有原子發布。兩份權限檔與 Job 6 第一份 INPUT、STATE、TASK 在同一個以遠端 main 為唯一父提交的 non-force 更新中發布。
- Job 5 的階段完成必須在既有權限檔記錄，且具名階段 TASK、階段報告、有效的終端 Jev 回執及 supervisor 證據須可核對至已結案的同一來源與精確 CI。正式傳輸要求送出前一 TASK 已完成並停寫。歷史接受條件與階段完成仍依原 supervisor 判定。
- 以隔離 Git 遠端驗證，合成完整證據可用精確批准發出單一提交。仍執行中的 TASK、只有 TASK 完成但階段 ACTIVE、錯誤或變更的證據、跳過 Jev、缺全窗審查、錯 Writer／STATE／INPUT／Job／用戶原文，以及 2026 封存均拒絕。重送遭遠端主線檢查拒絕，共用發布路徑仍有競爭寫入回歸。保留 Job 4.5→Job 5 原入口。現行權限唯讀檢查回覆一般發布的 `JOB_AUTHORITY_MISMATCH` 及轉段的 `JOB_TRANSITION_REQUIRES_COMPLETED_PREDECESSOR`。[驗收測試](../../tests/test_governance_cutover.py) · [派工契約](../../CENTRAL/DISPATCH_CONTRACT.md#job-5-to-job-6)

## 來源增量與剩餘缺口

| 證據範圍 | 可沿用或新核回 | 精確缺口 |
|---|---|---|
| 2017-03-14／3362 | 櫃買中心分價表在開盤標記價 NT$36.30 列 1,697 張全日成交，在 NT$35.80 列 75 張全日成交。盤後零股另有 4,677 股。42 個價位合計 18,518 張，日行情列 18,523 仟股，保留兩種原始口徑。 | 交易所表涵蓋多個交易時段和類別。開盤當刻的深度、順序及策略是否出單仍為 `UNKNOWN`，原 1% 盤後零股容量敏感度維持 46 股。 |
| 2017-12-29 決策／2018-01-02 空倉首盤 | 1,619 列留存資料、MAIN 為零，原連續帳有五筆動作。 | 需原候選生成者或封存維護者交雙 lane 全評估、版本及可用鐘、逐列發出／拒絕／抑制／明示已評估為零，以及 NT$100 萬空倉首盤的原委託意圖。 |
| 2017–2025 連續帳 | 原 V5 費後完整平倉勝率下限 41.53%、最大回撤 −38.04%、CAGR 44.34%。對 0050 整數再投入模型勝 7／9 年。0050 模型期末 4.7663 倍、CAGR 18.95%、MDD −33.83%。 | 原 V5、held250 與 0050 的共同正式盤前與執行完備性仍待核對，涵蓋原限價、可成交時鐘、分路量、公司權益與 T+2 買力。 |
| 2019 交接 | 沿用兩種 0050 口徑及費用、曝險和持股歸因。197 筆裁剪的當日可定價局部差異扣費後約 NT$1,375。 | 9 個拆價股日、3 件未明權益及競爭資金的完整合格機會與拒單紀錄。現有新增資料不足以構成可查配對。 |
| Jev 階段審查 | 既有回執為 `SKIPPED / NOT_ATTEMPTED`、0 次送出。本單有獨立內部核對。 | 對具名收件方、固定最小封包及一次請求的直接使用者授權，及之後實際外部審查回執。 |

[櫃買中心分價表](https://www.tpex.org.tw/zh-tw/mainboard/trading/info/volume-profile.html) · [精確查詢與材料性證據](EVIDENCE/source-readiness.json) · [獨立內部核對](EVIDENCE/review.json) · [原連續帳及 0050 對照](../JOB5-ROADMAP-LONGRUN-SPEC-20261123/REPORT.md) · [2019 交接](../JOB5-ROADMAP-LONGRUN-SPEC-20261123/EVIDENCE/job6-handoff.md)

**下一個正式動作**是從原生成者或封存維護者取得兩個首盤缺口的可核原件，優先取 2017-12-29 完整雙 lane 結果與 2018-01-02 空倉首盤委託，據此判定能否建立同狀態配對。盤前證據及具名 Jev 處置均進入原 Job 5 階段審查。階段正式完成後，Coordinator 才能以當時的 main、兩個現行 blob、擬發 INPUT、同一 Writer 和 checkout 請求精確轉段批准。
