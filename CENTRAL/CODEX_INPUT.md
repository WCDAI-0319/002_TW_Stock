status: COMPLETE
task_id: GOV-003-FULL-CUTOVER-NATIVE-20261108
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: ccecaa26e2404ec3515a766a215cb7323f896947
dispatch_parent_commit: e53a2f8ada12e2ac80d3fd8ffe06fd970ea8a751
mainline_job: JOB4_5
reopen_job: JOB4_5
reopen_from_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV003N1108
ingress: DATA/Download/GOV-003-FULL-CUTOVER-NATIVE-20261108.md
intent_schema: EXECUTION_INTENT_V1
recommended_level: LEVEL_4
recommended_runtime_display: GPT-6.1 Sol / XHigh
recommended_profile: SOL_XHIGH
execution_profile: SOL_XHIGH
runtime_model: gpt-6.1-sol
runtime_reasoning_effort: xhigh
executor_thread_id: 01a1b5d3-f1d0-7ca3-b783-211ef8016b86
execution_checkout: C:/Users/User/Desktop/OPEN_AI/TW_Stock_002_Gov
execution_scope: ROADMAP_JOB
read_paths: AGENTS.md, README.md, CENTRAL/DISPATCH_CONTRACT.md, CENTRAL/WORKSPACE_POLICY.md, CENTRAL/MAINLINE_AUTHORIZATION.json, CENTRAL/ACTIVE_JOB_CONTRACT.json, CENTRAL/AI_RUNTIME_LEVELS.json, CENTRAL/SKILL_ROUTING_POLICY.json, CENTRAL/SPEC.md, CENTRAL/ROADMAP.md, DATA/PROJECT_DATA_TRUST_POLICY.md
input_path: CENTRAL/CODEX_INPUT.md

# 002 完整移植 003 治理｜原生回執相容

```execution-intent
{"goal":"在已驗證回復的 002 主線完整移植固定 003 的實際治理流程。先採用已通過同一 Windows 主機探針的 003 原生回執規則，再依隔離驗證、舊入口退役、正式新入口試跑的順序完成上線。","priorities":["以 003 commit 4925370d81b2a6f3b76d720f12fc0801a9aaa663 為唯讀實作基準。工單 PR #3 commit 0c2e4356d9185bcf15c1e5ccb0b966c89452faa7、blob 83c8844e9b39d90a47e7b45326973b16756593cf 提供完整範圍；切換順序以本單為準。","完整移植固定 INPUT、同 TASK、單 Writer、原生受理與分流、有限重試、取消與停寫、精確成果 SHA CI、材料性範圍驗證。停用新任務使用的舊獨立 dispatch、鎖、ACK、watcher 與重複台帳；必要 002 研究判定保留在各自 owner。","以已通過精確 SHA CI 的前次候選 687eee1770724a6b9702ca582662952d2b52d54e 與封存成果為比對來源。依實際基線及來源雜湊重用可用部分，更新本次任務、舊端終態與正式試跑身分。","先讀已實跑的 003 同主機唯讀探針，路徑 tools/.runtime/codex/gov003-native-20261108-probe.json，SHA-256 6e222e1a32f1299b2c43ff95474cd8b3ba366465e2695adb83e8dc692958922e。候選用 003 4925370 的規則核對當回合保存的精確派工參數、真實工具回傳與完成事件。只移除 002 額外要求從加密桌面日誌讀回明文參數的檢查，保留原生宿主身分、實際工具回傳、完成事件、任務及來源綁定、去重與精確 SHA CI。隔離測試驗證錯配與重複回執會被拒絕。","第一階段只在乾淨隔離工作目錄建候選，驗證單次啟用、切換順序、回復及新流程完整隔離試跑。既有治理封存僅供候選來源和證據比對，按實際基線及來源雜湊核可重用差異，舊已消費 Grant／鎖／回執不能作新授權或新驗收。","首次封存執行計畫前，明列一個獨立原生唯讀終態審查單元，範圍含候選全部成果、測試、治理工具與必要權威輸入。舊盤點審查不能代替。等最終變更清單與雜湊固定後才執行，實際來源集合與單元宣告、PASS 輸出及宿主回執一一對齊。變更後只重審受影響部分並重建有效的完整終態證據；不把 Jev 憑證作前置。","第二階段完成受限舊單收尾並讀回退役，保留精確成果 SHA CI 與舊終態依賴，驗證結果如實記錄。舊單終態只採第一階段隔離試跑與本階段證據，絕不依賴第三階段的實地試跑。啟用前不得有雙 Writer 或同時可發布的新舊入口。停用新任務的舊入口，舊紀錄依原 SHA 唯讀可查。","舊單 ACK 和退役讀回後，以新主線流程完成已授權的 GOV-003-CUTOVER-SMOKE-NATIVE-20261108。這是整體移植的最終驗收，無研究資料。實走發布、原生受理與分流、成果 SHA 的 CI 和完成；競爭發布拒絕、續作、取消與停止後接新案用隔離場景驗證。一個任務只留下自身真實終態。第三階段未通過，整體移植維持未完成，依已驗證 Git 回復路徑處置。"],"hard_boundaries":["只寫 002。保留 002 的 SPEC、ROADMAP、GIM、G 防守、PIT、成本與帳務、正式模型、2026 封存及 Job 授權。禁止匯入 003 的研究資料、策略、模型、結果、憑證及帳號授權。","Job 5 保留 CANCELLED 行政退場及研究未結案，保存原遠端交接、歷史、49 組封存與草稿，不重跑回測。","不得強推、刪唯一證據、偽造 ACK、發布假原生回執、同範圍雙寫、啟動 Job 5／6 或升 Champion／Freeze／LIVE。","改動僅限治理來源、程式、驗證、CI、測試與工單結果。資料治理文件只對齊工作流與三級證據用途，原判定及研究資料維持原身分。","階段一／二完成只代表切換與舊流程收尾。整體完成需階段三正式實證。分開記錄兩種狀態，不新增永久雙流程、維護台帳或額外例行審批。上次治理單的 CANCELLED、revert 和兩份 Downloads 封存照原記錄保存。"],"acceptance":["階段一、二的舊單收尾證據：來源／入口／退役映射，候選隔離試跑、精確 Git 回復測試、G／PIT／Job／2026 回歸，獨立原生終態審查覆蓋所有受影響來源，來源雜湊、實際原生回執及計畫入帳一致。此階段以隔離資料和隔離 ref，正式試跑不在此階段。","舊入口退出前核原單成果 SHA 的 CI；退役及啟用按已驗證順序切換，同時只有一條活躍發布線。禁止把新流程正式試跑列為舊單 ACK 的前置。保留歷史與 Job 5 封存，研究仍未結案。","提交新入口正式試跑的操作與驗收清單，綁定本單和受控試跑 ID。此項交付是清單與可實作的切換順序；不要求舊單終態時已有第三階段實跑回執。","正式切換前的隔離驗收確認 003 同回合保存參數與真實宿主工具回傳、唯讀子任務完成事件可採納，錯配和重複均拒絕，002 的明文桌面日誌參數前置已移除。正式試跑的回執仍在舊入口退役後另取。"],"reserved_decisions":["研究重啟、跨 Job、2026 開封、正式模型升級或實盤","新付費來源、憑證、帳號權限、L6 及唯一證據刪除","若原機、必要 CI 或宿主實證不可得，僅記實況及精確缺口，不以合成證據代替"],"authority_envelope":{"paths":["AGENTS.md","README.md","CENTRAL/DISPATCH_CONTRACT.md","CENTRAL/WORKSPACE_POLICY.md","CENTRAL/AI_RUNTIME_LEVELS.json","CENTRAL/SKILL_ROUTING_POLICY.json","CENTRAL/CODEX_INPUT.md","CENTRAL/CODEX_JOB_STATE.md","CENTRAL/CURRENT_STATUS.md","CENTRAL/ACTIVE_JOB_CONTRACT.json","CENTRAL/MAINLINE_AUTHORIZATION.json","CENTRAL/ARCHITECTURE_REVIEW_STATE.json","DATA/PROJECT_DATA_TRUST_POLICY.md","SKILLS/**","tools/**","tests/**",".github/workflows/**","RESULTS/RESEARCH_INDEX.md","RESULTS/GOV-003-FULL-CUTOVER-NATIVE-20261108.md","RESULTS/GOV-003-FULL-CUTOVER-NATIVE-20261108.json","RESULTS/GOV-003-FULL-CUTOVER-NATIVE-20261108/**","RESULTS/GOV-003-CUTOVER-SMOKE-NATIVE-20261108/**"],"actions":["GOVERNANCE_SEMANTICS"]},"dynamic_branches":{}}
```
