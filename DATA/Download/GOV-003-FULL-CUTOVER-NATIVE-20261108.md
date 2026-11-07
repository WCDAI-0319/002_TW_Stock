task_id: GOV-003-FULL-CUTOVER-NATIVE-20261108
mainline_job: JOB4_5
reopen_job: JOB4_5
reopen_from_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
uses_2026_outcomes: false
execution_scope: ROADMAP_JOB
status: USER_AUTHORIZED_REOPEN

# Direct user authorization

接續 002 完整移植 003 治理。從目前 main（ccecaa26）開乾淨隔離環境，沿用已封存的移植成果，以 003 4925370 為準。先在同一台 Windows 主機實跑一次原生唯讀子任務，用 003 的規則核對當回合保存的派工參數、真實工具回傳和完成事件，移除 002 額外要求從加密桌面日誌讀回明文參數的檢查。隔離驗證通過後，依既定切換程序直接完成 003 全套治理上線與舊入口退役，再用新入口正式試跑，讀回精確 SHA 的 CI 和結案回執。正式試跑通過才標記移植完成。若仍卡住，只回報實際錯誤及缺少的證據。Job 5 封存留待移植驗收後接續，本輪不重跑。

# Verified same-host probe

- Source 4925370d81b2a6f3b76d720f12fc0801a9aaa663
- Native child 01a1b848-b639-71c0-ae41-73a7a3daf928
- Native turn 01a1b848-b737-7243-b3a1-eb4289771268
- Prepared call SHA-256 0103d570ed3adff5ed15f591abbb7018a9a1c8d1840c95ccf14492cfe00dfd6b
- Completion event SHA-256 9cd59026e35c3fc8dbaa08aaf5256360b99a309c2076dc21bff388c39900ee79
- Exact evidence SHA-256 6e222e1a32f1299b2c43ff95474cd8b3ba366465e2695adb83e8dc692958922e
