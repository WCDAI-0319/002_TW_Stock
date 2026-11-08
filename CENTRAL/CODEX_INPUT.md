task_id: GOV-002-003-FIT-20261108
mainline_job: JOB4_5
task_kind: governance
uses_2026_outcomes: false
work_class: L4
user_authority: direct-user-request-20261108-adjust-002-governance-before-job5
scope_paths: AGENTS.md, CENTRAL/DISPATCH_CONTRACT.md, CENTRAL/WORKSPACE_POLICY.md, CENTRAL/CURRENT_STATUS.md, SKILLS/execution-planner/SKILL.md, tools/README.md, tools/dispatch.py, tools/dispatch_legacy_cutover.py, tools/dispatch_002_authority.py, tools/dispatch_transaction.py, tools/job_authority.py, tools/run_dispatch_checks.py, tools/verify_dispatch_package.py, tests/test_dispatch.py, tests/test_dispatch_002_authority.py, tests/test_dispatch_transaction.py, tests/test_governance_cutover.py, tests/test_native_receipts.py, RESULTS/GOV-002-003-FIT-20261108/REPORT.md

# 完成 002 的 003 治理適配

使用者指令「等等 都發現缺口跟限制 要先調整吧」。新入口走 main 的固定 INPUT／STATE／同一 TASK。準備基線 002 main `4dc9528724e43226890937e830418e25d507c195`，前案 COMPLETE、Writer 已停寫。003 以 `4925370d81b2a6f3b76d720f12fc0801a9aaa663` 的 active contract 和實作為準。發布前重讀遠端與兩個 blob。L4 因已定位的寫入驗證及轉段死鎖跨多個既有程式界面，沿用已驗過的 Sol／XHigh 主 Writer。

## 本單交付

1. **補現有新入口的跨 Job 轉段能力。** 現在 `authorize_input` 對 JOB5 回 `JOB_AUTHORITY_MISMATCH`，對已關閉的 JOB4_5 研究回 `JOB_IS_NOT_ACTIVE`，而正常 task scope 禁寫兩個權威指標。沿 002 現有 SPEC、ROADMAP、MAINLINE_AUTHORIZATION 與 ACTIVE_JOB_CONTRACT 的責任，在同一 main-only transaction 提供明示、可驗證的受限轉段；同一 Git 交易更新兩個權威指標，預期主線和輸入／狀態身分防競爭。已有取消流程對直接使用者授權的核對可參考。不得讓普通 task 藉 scope 或自由文字自行改權威，不另建控制面、鎖或 grant registry。正式 Job 5 啟用仍需後續直接授權，本單在隔離 ref 測合法 4.5→5、未授權、跨段、舊 SHA、重送和 2026 封印；主線保持 Job 4.5 COMPLETE。
2. **將正式 Writer 的證據規則對齊 003。** 比對 `verify_native_invocation` 的 Windows、PowerShell、codex.exe → ChatGPT.exe 程序鏈和歷史日誌明文格式依賴。保留原生受理、原 Writer／checkout／task／turn 身分、真實宿主證據、對應 scope 與 Git CAS；證明同等原生證據可替代平台和程序名稱條件。現有 Windows 路徑仍能通過。無法取得真實同等證據的宿主保留 BLOCKED_NATIVE，不能用呼叫者自填或合成記錄認證。用同機原生唯讀試跑與負例核過誤綁或假回執；非 Windows 如無實機證據照實列未驗。沿 003 的當回合回執做法，避免恢復加密日誌的明文要求。
3. **統一目前入口文件。** AGENTS、DISPATCH_CONTRACT、WORKSPACE_POLICY、Planner 和 tools 入口只給新任務一套有效指引。歷史命令及 CI 所需機器投影可明示唯讀保留並以固定 SHA 導航，移除舊指引在新任務被解讀為有效的矛盾。CURRENT_STATUS 從 ACTIVATION_PENDING 更新為實際已通過的切換，附新 STATE／TASK、精確成果 SHA 與 CI 指標；不將 Job 5 或本單未驗項目標完成。

驗收聚焦上述三項，保留 GIM、PIT、研究口徑、2026 封印、模型升級授權和 Job 5 封存。Jev 保持選用、L6 維持個案明示同意，不加購、不新增例行審批、回報表或全歷史回測。新舊控制競爭測試、Windows 原生驗收、受影響回歸和本單成果精確 SHA CI 通過後以新入口結案。原 Writer 單線完成，只有具實際驗收用途的獨立唯讀核對才依現行 003 路由處理。
