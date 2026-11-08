task_id: JOB5-CAUSAL-BASELINE-VALIDATION-20261108
input_blob_sha: 0ab5617fe86b1ec9a616bcd6ba5bc79340f5aa2d
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 8081dfeb51c8c2f479d90f0240cdc8daf08a6209
status: COMPLETE
writer_stopped: true
native_codex_started: true
job_transition_from: JOB4_5
job_transition_authority: sha256:35c200550c3dfc69d5ef606c4cd50709f661724fd68060289f772bd813421418
accepted_at: 2026-11-08T12:39:31+00:00
stop_evidence: native-writer-turn/01a1bb2a-92b3-7d93-a1d0-c1077a373b0b
completion_sha: 4ff3c561c4eed350ee033cc0b74bebe86f821a19
source_ci_run: 42481680762

## 執行紀錄

Job 5 轉段與同一 Writer 的遠端 RUNNING 均已讀回。主配置維持 L3
（GPT-6.1 Sol / High）。沿用前單的 ZIP 核驗及原 V5／held250 證據。
依固定 INPUT 逐條核候選來源、標籤隔離、年度覆蓋、可用時點及 Exit；
只用封存欄位核候選鍵，未執行組合回測。

交付 [因果驗證判定](REPORT.md) 與 [資料核對明細](EVIDENCE/source-validation.json)。
正式成果 SHA、CI 與 Writer 停寫由本 TASK 終態欄位記錄。
