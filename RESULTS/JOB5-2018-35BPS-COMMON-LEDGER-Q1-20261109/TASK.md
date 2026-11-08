task_id: JOB5-2018-35BPS-COMMON-LEDGER-Q1-20261109
input_blob_sha: 9b723d8fd86e2d3e801ce9b917de62cd62859cfb
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 734948c04c4998ea6ff65da9a68bab9e053e869e
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T17:33:07+00:00
stop_evidence: native-writer-turn/01a1bc37-cf27-7b80-92e6-e4531dc8f203
completion_sha: 9197f0ae61e63e2a857fc7cd7be0eb15d25f3b6f
source_ci_run: 42506178066



## 執行紀錄

| 工作包 | 執行與驗收 |
| --- | --- |
| 前綴與共同帳 | 原 Writer／L3。核對前單輸出雜湊，逐項確認新帳至 2/22 收盤一致，連續重播至 5/7。 |
| 訊號與未結 | 原 Writer／L3。新增 26 日、98 筆候選，分列送單、成交及期末未完退出。前單兩筆軸外訊號留現金。 |
| 容量與下一窗 | 原 Writer／L3。以逐票與每日 NAV 勾稽差額，核定剩餘 2018 可覆蓋訊號窗，沿用來源斷點。 |

六個主帳合計 2,174 張票、480 筆日帳，21 項相關測試通過。

- [報告](REPORT.md)
- [摘要與雜湊](EVIDENCE/q1-summary.json)
- [主帳](EVIDENCE/primary-ledgers.json)
- [容量歸因](EVIDENCE/capacity-attribution.json)
- [訊號執行](EVIDENCE/signal-execution.json)
- [期末未結](EVIDENCE/pending-at-cutoff.json)
