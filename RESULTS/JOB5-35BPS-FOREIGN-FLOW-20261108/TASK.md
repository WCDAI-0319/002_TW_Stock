task_id: JOB5-35BPS-FOREIGN-FLOW-20261108
input_blob_sha: 85b04c7b31bdd42f60a788d1ed51949aa0f65298
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 23ae7cab7d218966d76aa5e694f18e5de6a7a3eb
status: INTERRUPTED
writer_stopped: false
native_codex_started: true
accepted_at: 2026-11-08T12:58:32+00:00
activity_reason: Governance CI 42483692976 failed on source 865150028a9ae81a8309ad76205150d6e41a38bf. Existing JobScopedControllerTests reads missing current_task.execution_scope, reproduced at prior main fc5a1c62. Governance repair is outside fixed INPUT scope.

## 執行紀錄

| 步驟 | 依賴與範圍 | 執行與結果 |
| --- | --- | --- |
| 35 bps | 固定 V5／held250、保存成交及 0050 | 原 Writer 核對 2,194 日帳本。兩路徑 2017-03-14 首次現金不足；交共同現金區間與固定路徑機械重估。 |
| 外資時效 | 原 G 台帳、P3.8 來源及公開報表 | 原 Writer 核對來源和成交日差，交事前規則及資料缺口。沒有可採用的歷史配對基礎。 |
| 交付 | 固定 INPUT、原 Writer 與同一 TASK | [報告](REPORT.md)、[35 bps 核帳](EVIDENCE/fixed-path-35bps.json)及 [G 時效與外資血緣](EVIDENCE/foreign-flow-lineage.json)。成果 SHA、CI 與停寫回執由 TASK 終態欄位記錄。 |

