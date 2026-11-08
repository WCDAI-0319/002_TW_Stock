task_id: GOV-002-003-DESKTOP-SMOKE-20261108
mainline_job: JOB4_5
task_kind: governance
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-request-20261108-desktop-acceptance-after-github-alignment
scope_paths: RESULTS/GOV-002-003-DESKTOP-SMOKE-20261108/REPORT.md

# 桌面 do job 正式驗收

沿 README → CURRENT_STATUS → 固定 INPUT／STATE／同 TASK，從乾淨的 002 checkout 同步遠端 main 後執行。保留桌面目前的主模型及推理配置，不要求使用者切換。用新入口受理並讀回 RUNNING。記錄原主配置、工作分類對應的模型、受理是否成功及是否曾換模型；未知值保留 UNKNOWN。主模型若恰好等於工單的配置，照實記錄，模型不符的拒絕回歸由本次治理提交的隔離測試覆蓋。

沿 003 的正式 Planner，把一個只讀、可核對的 L1 子工作交給真實宿主。例如請它讀一個 002 公開治理檔並回傳指定欄位。依目前宿主 schema 建同 TASK 的 packet，實際呼叫一次；核真實 tool 回傳與完成事件，核對內容後寫採納結果。必要回執由宿主實際結果取得，缺證據記 UNKNOWN，缺功能記 BLOCKED_NATIVE 並照實交代。禁止憑空填原生成功，也禁止為測試更換主模型或啟用付費功能。

只寫本工單的 REPORT 與既有 TASK 紀錄，走正式 source、精確 SHA CI 及 COMPLETE。結果須明列同步、受理、主配置是否保持、原生分流、回收和結案。驗收只涵蓋桌面入口；總管入口需另走正式路徑。Job 5 不啟用、不還原草稿、不跑回測。
