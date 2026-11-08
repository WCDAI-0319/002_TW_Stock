task_id: GOV-JOB5-CI-CONTRACT-REGRESSION-20261108
input_blob_sha: c36716588eba2b89fbcec13f1b769824cb35d9f3
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 948a25bbf25d19e5ae65bcf17b79dc7be6aa9e8c
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T14:59:42+00:00
stop_evidence: native-writer-turn/01a1bbab-3385-73c0-92b4-6024a950f279
completion_sha: b925939807db1d52603b2169c0e9112c39bb6332
source_ci_run: 42492653110

## 執行與驗收紀錄

Issue #4 候選 `225bbd7f086f9dbd0bdce53f1d80bac9f2710f32` 的測試檔已採用。原測試在精簡指標讀取 `current_task.execution_scope` 時報 `KeyError`。候選透過正式組合授權讀取器與工作政策投影，核對 Job 內部續作、單一 Writer，以及 Task 完成與 Job 完成的區別。原 `ROADMAP_JOB`／`TASK` 行為測試與派工驗收流程照原規則執行。

| 驗收 | 命令與結果 |
| --- | --- |
| Windows governance `native_source` | `python -B tools/run_dispatch_checks.py --repo .`。成果差異選入 `tests.test_job_scoped_controller`。本 TASK 終態的 `completion_sha` 與 `source_ci_run` 對應已通過的成果及其 Windows 執行。 |
| 原失敗案例 | `python -B -m unittest -v tests.test_job_scoped_controller.JobScopedControllerTests.test_active_authorities_define_job_scoped_continuation_without_a_daemon`。候選測試回傳 `ok`、`Ran 1 test`、`OK`，未跳過。以成果 SHA 重新核收的詳細回執存於本機忽略目錄 `DATA/local/GOV-JOB5-CI-CONTRACT-REGRESSION-20261108`。 |

CI 可由本 TASK 終態記錄的 run ID 在工作流程查閱。[Governance 工作流程](https://github.com/WCDAI-0319/002_TW_Stock/actions/workflows/governance.yml)

前一研究工單已完成來源缺口交付。2017-12-29 MAIN 及排名的歷史首次可用時間仍缺，原策略空倉帳未驗收。[研究結案](https://github.com/WCDAI-0319/002_TW_Stock/blob/948a25bbf25d19e5ae65bcf17b79dc7be6aa9e8c/RESULTS/JOB5-35BPS-FOREIGN-FLOW-20261108/TASK.md)

