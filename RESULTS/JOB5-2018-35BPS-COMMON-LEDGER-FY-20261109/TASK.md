task_id: JOB5-2018-35BPS-COMMON-LEDGER-FY-20261109
input_blob_sha: 61e6b0746b682a67f33b88e63b0d3b4918937e9f
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 8e267c21d0667cf28964ae91473c8b7ba63d744b
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T17:52:47+00:00
stop_evidence: native-writer-turn/01a1bc49-8383-7860-a480-ef072822b9e9
completion_sha: a3d5b20911f63506a68cddf0b855b0f046779801
source_ci_run: 42508419109



## 執行紀錄

| 工作包 | 執行與驗收 |
| --- | --- |
| 前綴與訊號 | 原 Writer／L3。核對 Q1 發布雜湊，回歸 1,970 票及 348 筆日帳，逐筆驗 190 個新增訊號日、154 鍵。 |
| 年底及退出尾段 | 六帳共 9,104 票、1,626 筆日帳。核對跨年開市與交割、2018 年底及 2019-02-13 未結項目。Rapid20 與 003 在權益缺口後只保留作業代理。 |
| 敏感度與重跑 | 逐票、逐日核對 1%／不限量、OHLC／OLHC 及已結算買力。雙程序驗雜湊，完整帳留在本機忽略目錄。 |

- [報告](REPORT.md)
- [摘要與雜湊](EVIDENCE/fy-summary.json)
- [跨年來源](EVIDENCE/cross-year-sources.json)
- [截止對帳](EVIDENCE/year-end-and-tail.json)
- [訊號明細](EVIDENCE/signal-execution.json)
- [逐票與每日稽核樣本](EVIDENCE/fy-audit-sample.json)
