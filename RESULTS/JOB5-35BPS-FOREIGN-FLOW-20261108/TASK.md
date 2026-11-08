task_id: JOB5-35BPS-FOREIGN-FLOW-20261108
input_blob_sha: 85b04c7b31bdd42f60a788d1ed51949aa0f65298
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 23ae7cab7d218966d76aa5e694f18e5de6a7a3eb
status: INTERRUPTED
writer_stopped: false
native_codex_started: true
accepted_at: 2026-11-08T12:58:32+00:00
activity_reason: 2018 evidence published at dbd3d362b302aa3ae8578744ffd713e240e932a4. Exact governance CI 42488090207 failed on existing current_task.execution_scope mismatch outside fixed INPUT scope. Standalone 0050 reproduced; paired 002 and 003 strategy and foreign-flow runs remain blocked by the evidence gaps in REPORT.

## 執行紀錄

| 步驟 | 依賴與範圍 | 執行與結果 |
| --- | --- | --- |
| 35 bps | 固定 V5／held250、保存成交及 0050 | 原 Writer 核對 2,194 日帳本。兩路徑 2017-03-14 首次現金不足；交共同現金區間與固定路徑機械重估。 |
| 外資時效 | 原 G 台帳、P3.8 來源及公開報表 | 原 Writer 核對來源和成交日差，交事前規則及資料缺口。沒有可採用的歷史配對基礎。 |
| 交付 | 固定 INPUT、原 Writer 與同一 TASK | [報告](REPORT.md)、[35 bps 核帳](EVIDENCE/fixed-path-35bps.json)及 [G 時效與外資血緣](EVIDENCE/foreign-flow-lineage.json)。成果 SHA、CI 與停寫回執由 TASK 終態欄位記錄。 |

依使用者確認的 2018-01-01 起算指示與續作授權，原 Writer 於 `c5771507` 恢復同一工單。2017 只作暖機、002／0050／003 同本金與空倉、單邊 35 bps，固定 INPUT 仍為本工單的寫入依據。[對應補充版本](https://github.com/WCDAI-0319/002_TW_Stock/blob/535d706e038c49a91160f2aaf47a8d9f45f19911/JOB5-35BPS-REPLAY-GATES.md)

| 步驟 | 依賴與範圍 | 執行與結果 |
| --- | --- | --- |
| 八年日曆及 002 輸入 | 原 Writer，保存日曆及標籤前候選 | 核 1,948 日、暖機及候選輸出。原 MAIN、可用性與因果 Exit 仍缺，未以舊成交剪接新帳。 |
| 0050 空倉起跑 | 原 Writer，兩種票、確認買力、現金帳與指數 | 兩票及 T+2、16 筆股息、一拆四與期末市值可重現。現金股息帳與指數再投入分別呈現。[0050 證據](EVIDENCE/0050-2018-cash-benchmark.json) |
| 003 與外資可比性 | 原 Writer，003 固定提交唯讀，沿用外資缺口 | 003 正式版與 160 研究版分列，均無本次同口徑全期結果。保留外資四組設計與時點缺口。[三方核對](EVIDENCE/2018-comparison-admission.json) |

