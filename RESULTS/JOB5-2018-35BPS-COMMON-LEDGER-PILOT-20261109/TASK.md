task_id: JOB5-2018-35BPS-COMMON-LEDGER-PILOT-20261109
input_blob_sha: 0071eb20582d39e961abc90d31f2db8626af4337
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 50b0dbcca6a2c7ca3d44dfbd6800c9eadb41b631
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T16:22:13+00:00
stop_evidence: native-writer-turn/01a1bbf7-2597-7721-b269-6b42d3303dd3
completion_sha: 4bb86b24f5feeffbb6ada820f0204bbf5639c10b
source_ci_run: 42500728532



## 執行紀錄

| 工作包 | 執行與驗收 |
| --- | --- |
| 同一逐票帳 | 原 Writer／L3。先復用 PREP 雜湊，再以共同資料、日曆與已定截斷依序驗 0050、Rapid20 及四個正式 003 profile。 |
| 差異與負例 | 原 Writer／L3。重建逐票與日帳，驗容量、價格路徑、買力、零股、權益及未知條款。 |
| 逐日覆蓋 | 原 Writer／L3。共用原始行情，年度分母逐日核 parent 鍵至第一個來源斷點，未啟動全期帳。 |

六個主帳的 186 個交易日日帳均勾稽。下一可擴訊號窗 2018-01-15 至 2018-02-21。代理來源通過至 2023-05-24；5 月 25 日缺 0050 等大量標的。Rapid20 保持候選；原 V5／held250 缺原始證據。21 項相關測試通過。

- [報告](REPORT.md)
- [摘要、控制與雜湊](EVIDENCE/pilot-summary.json)
- [主帳](EVIDENCE/primary-ledgers.json)
- [逐日覆蓋](EVIDENCE/rapid-coverage.json)
