task_id: GOV-JOB5-CI-CONTRACT-REGRESSION-20261108
mainline_job: JOB5
task_kind: governance
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-issue4-single-test-governance-repair-20261108
scope_paths: tests/test_job_scoped_controller.py

# Job 5 組合授權回歸修復

- 對應 Issue #4。原 Writer C_TWStock_13 依正式入口同步、受理及交付。此為必修治理回歸，關係正式 CI 可用性。採用候選 225bbd7f086f9dbd0bdce53f1d80bac9f2710f32 的單檔差異，沿用現有主 Agent 配置，單線處理。
- 改驗現行組合 Job 授權、內部續作、單一 Writer、無背景控制器，以及 Task 完成與 Job 完成的區分。保留原 ROADMAP_JOB／TASK 行為測試及停寫、精確 CI 閘門。execution_scope 與 INPUT scope_paths 語義不同。
- 驗收只允許 tests/test_job_scoped_controller.py 的成果差異及本單既有 TASK 記錄。以 source 發布，讀回正式成果 SHA 的 Windows governance native_source PASS 與實際選測命令。確認 tests.test_job_scoped_controller 實際執行，並以同 SHA 的具名詳細測試回執確認原失敗案例 JobScopedControllerTests.test_active_authorities_define_job_scoped_continuation_without_a_daemon 執行通過、未跳過。於本 TASK 記錄命令、結果與 CI 連結，沿 complete 與真實停寫回執收尾。
- 前一研究工單 JOB5-35BPS-FOREIGN-FLOW-20261108 已在 948a25bbf25d19e5ae65bcf17b79dc7be6aa9e8c 完成缺口交付。保留 fe5a923855200e209245f45b37f84ff8f66db360 及原 TASK。2017-12-29 MAIN、排名歷史首次可用時間仍缺，原策略空倉帳未驗收，新研究身分待決策。維持研究、模型、資料、既有驗收規則與 2026 封存。
