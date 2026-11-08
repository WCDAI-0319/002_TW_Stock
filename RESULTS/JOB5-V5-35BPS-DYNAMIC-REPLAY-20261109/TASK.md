task_id: JOB5-V5-35BPS-DYNAMIC-REPLAY-20261109
input_blob_sha: f98d88c6632ea9f1943f5acea2e96652877eb5c0
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: a3cc7512b8483c1752d14d01e7efe5723d7ce208
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T21:01:03+00:00
stop_evidence: native-writer-turn/01a1bcf6-3873-7463-9dff-85ac5be9ab85
completion_sha: f9dc90460aab1edc6d1088d1bc1a516325edbc5a
source_ci_run: 42523793139



## 執行紀錄

| 工作包 | 驗收 |
| --- | --- |
| 身分及原路徑 | 原 Writer／L3。以固定留存來源核對 10 bps 至 2017-03-31，共 57 日及 172 筆有序成交。 |
| 35 bps 動態重播 | 原 Writer／L3。原引擎連續重算 2,194 日，重建成交、部位差異及同日曆 0050 對照。 |
| T+2 分層對帳 | 原 Writer／L3。從舊成交核回逐日到期帳，分列盤前淨額及已交割現金下限。第一筆盤前輸入缺口留存，正式配對斷點沿用前證據。 |

- [研究報告](REPORT.md)
- [機讀摘要及完整輸出雜湊](EVIDENCE/dynamic-replay-summary.json)
