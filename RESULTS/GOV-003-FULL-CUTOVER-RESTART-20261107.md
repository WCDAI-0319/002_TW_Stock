# 002 治理切換｜隔離驗證與舊單收尾

Task: GOV-003-FULL-CUTOVER-RESTART-20261107
Status: COMPLETE
terminal_status_sync_token: GOV003R21107
jev_checkpoint_manifest: RESULTS/GOV-003-FULL-CUTOVER-RESTART-20261107.json

本結果涵蓋重啟單的隔離驗證與舊入口收尾。整體切換仍為 ACTIVATION_PENDING。正式試跑要等舊單精確成果 CI、COMPLETE ACK 及退役讀回後才啟用。這些紀錄分別由 Git 與 CI 保管。

## 來源、責任與退役

003 唯讀來源 4925370d81b2a6f3b76d720f12fc0801a9aaa663，固定工單 0c2e4356d9185bcf15c1e5ccb0b966c89452faa7／83c8844e9b39d90a47e7b45326973b16756593cf，002 基線 4f1fe185c0b55dce34a6c72427300877b1bc80d0。候選程式逐檔對照已回退的基線與 003 固定來源。候選、來源 blob 和新驗證記錄見 RESULTS/GOV-003-FULL-CUTOVER-RESTART-20261107/ISOLATION.json。

| 領域 | 新入口與 002 責任 |
| --- | --- |
| 固定輸入、原生受理與單 Writer | tools/dispatch.py transaction 以主線兩個控制 blob 和精確父提交發布。tools/dispatch_transaction.py 保持同一 TASK、原生執行緒與 checkout，續作、有限重試、取消與停寫由同一 TASK 記錄。 |
| 原生分流與 Jev | tools/dispatch.py、中央設定與 Planner 固定同批映射及工作等級。核真實工具啟動與完成事件。Jev 按可用條件提供建議，L6 保持直接授權閘門。 |
| 002 研究權威 | tools/dispatch_002_authority.py 呼叫現行 Job 授權 owner，治理輸入受精確路徑限制。保留 SPEC、ROADMAP、G、PIT、資料、模型與 2026 責任。 |
| 成果來源與 CI | tools/verify_dispatch_package.py 驗固定控制與結果範圍。tools/run_dispatch_checks.py 選擇受影響檢查。切換提交走完整 Git checkout，以舊驗證器執行原單精確驗證。唯讀上游副本及 ingress 的來源雜湊由原生審查和本機證據封存。既有歷史 workflow 保留原稀疏 checkout，後續新單以 source SHA 驗收。Windows Python 採明確 UTF-8，工作中狀態隨原鎖同步。 |
| 舊入口 | do_job_preflight.ps1 在主線控制檔生效後停用。set_executor_status.ps1、finalize_dispatch.ps1、ack_dispatch.ps1 僅允許本單舊式收尾。正式試跑第一次發布讀回既有退役資料，往後新單只讀主線。舊回執仍可按原 Git SHA 追溯。 |

## 隔離驗證與回復

隔離候選 5c24f0b1675835e707da98e0aa7de53590f335cc。隔離 revert 38abe9826223b693231632dce019302df3e8a0ac 的 tree 與 002 基線逐字相同。隔離 Git 驗證涵蓋競爭發布、輸入不變、同 TASK 續作、取消停寫後接新案、未退役拒絕、錯誤 CI SHA 拒絕，以及退役後受理與完成。隔離 CI 與宿主使用 fixture，正式試跑另取實際證據。G、PIT、Job／2026 與派工回歸見機器證據。首次獨立審查發現的八項缺口已在隔離候選修補，涵蓋原生呼叫與回執、重複事件、取消授權、最新成果、Job 路徑保護、舊入口及 Skill 格式。再審追查的三項細節也完成修補，固定正式受理的 SHA 與控制 blob，穩定事件去重並按實際 DATA owner 執行 Job 保護。修補後 40 項聚焦回歸與唯讀桌面呼叫探針通過。首次精確遠端 CI 42392260938 在舊式夾具與 Windows 路徑別名檢查失敗。同鎖修正按真正新入口欄位辨認狀態，並以正規路徑比較；隔離重跑 58 項舊通用與 105 項新入口檢查皆通過。

Job 5 保留 0bcedf18cbbac8a3a63e439da11b9b9b322d27a7 的 CANCELLED 行政退場、研究未結案、無正式 ACK。遠端交接保有已逐檔驗證的 49 組封存記錄。本單未動原 checkout、Job 5 草稿或封存，沒有研究重跑、2026 開封、Job 5／6 啟動或正式模型變更。

## 正式試跑清單

1. 唯一 Writer 發布 CUTOVER_STAGED 候選，舊入口僅供原單終態，新入口發布仍封鎖。
2. 讀回原單成果精確 governance.yml CI，沿重啟鎖 700ded927e2eb05890c5ed285508474798a90040 發布 COMPLETE ACK，再驗 ingress 和活動計畫退役。
3. 綁本 Input、原生 Writer 與 GOV-003-CUTOVER-SMOKE-RESTART-20261107。用新入口發布、原生受理，派不同配置的唯讀原生子任務。保存實際受理提交與 INPUT／STATE blob、真實宿主工具及完成事件、原生唯讀範圍，以及重複拒絕。
4. 發布受控試跑報告，核該 source SHA 的實際 CI。用新入口在 STATE 與同 TASK 讀回 COMPLETE、來源 SHA、CI 與停寫，才完成整體驗收。
5. 正式試跑未通過時保留真實狀態和回執，停止新發布。按同 Writer、精確主線和已隔離驗證的 Git revert 路徑回復並核對 tree。
