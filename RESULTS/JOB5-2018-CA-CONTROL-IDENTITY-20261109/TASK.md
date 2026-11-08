task_id: JOB5-2018-CA-CONTROL-IDENTITY-20261109
input_blob_sha: da2447962b14d2581bbd1d3e2b4a2a9937feeefe
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 56fd1a80f890d9931e13358b2b34b26265002e2b
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T20:28:03+00:00
stop_evidence: native-writer-turn/01a1bcd8-3d18-7283-b72c-08c7e4171731
completion_sha: d4ff669cf4b1d74a0b410e7b16db368c58f1f12d
source_ci_run: 42521233318

## Coordinator handoff | 2026-11-09

使用者確認 Job 5 優先序為「先重算現行 002 V5，再借鑑 003 機制」。本單沿固定 INPUT、原 C_TWStock_13 單 Writer 及既有寫入範圍，按下列順序推進。

1. 先核 V5 原決策輸入、原排名、進出場與持倉路徑，優先查能否用留存資料重跑原模型。以 2017 暖機、2018 空倉起算至 2025 年底為研究目標，單邊 35 bps 從送買單預留到實際成交均計入。按既有資料門檻與 2023-05-25 UNKNOWN 限定可交付的重播區間；若無法跑滿，交最長可核區段、首個缺口、受影響的決策與可執行補件。用留存輸入跑出的研究診斷須清楚標示來源限制。固定成交重扣費用的結果另列。held250 是次要對照。
2. 依 SPEC 驗證 T+2：按交割日登錄銀行現金、已成交應收與應付，先檢查較早到期的淨應付，只有在可證明及時可用時才計入應收款。同交割日已成交款項依可證淨額規則核對。盤前買單按限價及含費金額預留已確認買力，未成交賣單及當日尚未確認的賣款不計入。逐筆保留縮單、延後、拒單及部分成交原因，逐日驗買力與交割無短缺。主結果用盤前已確認買力，另列僅用已交割現金的對照。富邦公開資料未證實盤中賣出後額度更新時點，該假設不納入主結果。參考 https://www.fbs.com.tw/Beginner/Index 與 https://www.twse.com.tw/zh/products/system/trading.html 。
3. 有可核重播結果即交期末倍數、CAGR、最大回撤、逐年對 0050、成交與交割對帳。沿 INPUT 保留已知公司行動工作，優先處理確實影響 V5 的項目，Rapid20／003 補帳分列，不能作為 V5 的全域前置。2019 新訊號或全期延伸仍依固定 INPUT 的範圍管理，超出本單允許的新研究窗交下一張正式工單。
4. Roadmap 對齊項（供下一次具有 ROADMAP 寫入範圍的正式工單回寫）：J5.0 的首要交付為原 V5 35 bps＋T+2 可融資重跑，held250 次之，Rapid20／003 共同帳只供執行參照。J5.1 用同一個 V5 控制和交易口徑測 003 機制，分開測強勢持股加權、弱勢資金回收及兩者交互作用。J5.2 再判斷是否改架構。2018 起算研究窗與 SPEC 九年歷史驗收分列，2026 保持封存。


## 執行紀錄

| 工作包 | 驗收 |
| --- | --- |
| 原控制組與開局 | 原 Writer／L3。核回 1,619 筆開局來源，固定 V5／held250 身分及首次原 MAIN 缺口。 |
| 35 bps 與交割 | 原 Writer／L3。以已保存 FY 六帳驗 1,626 日帳、9,104 票及六個買力案例，含較早到期缺口反例。 |
| 實際持股權益 | 原 Writer／L3。逐筆對 31 項帳別事件與 3068 換股。可查來源、候選金額及未核項留機讀，尚未入帳。 |

- [報告](REPORT.md)
- [機讀核對](EVIDENCE/v5-funding-and-rights.json)
- [權益來源條件](EVIDENCE/rights-source-terms.json)
