status: CANCELLED
task_id: GOV-003-FULL-CUTOVER-20261107
task_class: governance_repair
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: 0032025b5e511073c1b74c1c039797368af56f42
dispatch_parent_commit: 0bcedf18cbbac8a3a63e439da11b9b9b322d27a7
mainline_job: JOB4_5
reopen_job: JOB4_5
reopen_from_job: JOB4_5
authority_mode: GOVERNANCE_REOPEN
job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV0031107
ingress: DATA/Download/GOV-003-FULL-CUTOVER-20261107.md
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

# 002 完整移植 003 治理

固定派工工單為 002 PR #3 的指定 commit 與 blob。這張單是治理切換，成果依原受理身分與精確基線確認。

```execution-intent
{"goal":"完整移植固定 003 治理到 002，讓新任務從發布、原生受理、執行與分流到驗證、交付和取消都走 003 實際流程。","priorities":["使用 002 草案 PR #3 固定 head 0c2e4356d9185bcf15c1e5ccb0b966c89452faa7、工單 blob 83c8844e9b39d90a47e7b45326973b16756593cf。003 唯讀參照 4925370d81b2a6f3b76d720f12fc0801a9aaa663。","實際接通固定 INPUT、同 TASK、單 Writer、原生子任務、限定重試、停寫取消、精確成果 SHA CI 與材料性範圍驗證。","將必要 002 研究判定移至其 owner，停用新任務的舊 dispatch 鎖、ACK、watcher 和重複台帳。舊入口僅供本單收尾與歷史驗證。","先驗舊收尾與新啟用的切換順序，使用乾淨隔離工作目錄保護原 Job 5 未提交草稿和封存。"],"hard_boundaries":["只寫 002。保留 002 的 SPEC、ROADMAP、GIM、G 防守、PIT、成本與帳務、正式模型、2026 封存及 Job 授權。禁止匯入 003 的研究資料、策略、模型、結果、憑證及帳號授權。","Job 5 保留 CANCELLED 行政退場及研究未結案，保存原遠端交接、歷史、49 組封存與草稿，不重跑回測。","不得強推、刪唯一證據、偽造 ACK、發布假原生回執、同範圍雙寫、啟動 Job 5／6 或升 Champion／Freeze／LIVE。","改動僅限治理來源、程式、驗證、CI、測試與工單結果。資料治理文件只對齊工作流與三級證據用途，原判定及研究資料維持原身分。"],"acceptance":["交付 003 來源與 002 活躍入口的檔案和執行鏈對照，說明移植、002 差異及退役。實走單 Writer、不可改已發布 INPUT、競爭發布拒絕、原生受理、續作、取消後接新案及舊入口退役。","實走配置不同的可隔離原生子任務，主 Agent 固定，真實呼叫與完成事件可查。驗復用、依賴順序、寫入衝突、L6 封印、重複回執及 BLOCKED_NATIVE／UNKNOWN。","核精確成果 SHA CI、原 Job 5 封存、G／PIT／Job／2026 正負例及相容性回歸。將舊 Job 4／4.5 寫死測試改驗真實授權關係。","完成單次切換及精確 Git 回復驗證。保留歷史可讀，無永久雙軌。以新流程跑一次無研究資料的受控任務，再停在治理交付。"],"reserved_decisions":["研究重啟、跨 Job、2026 開封、正式模型升級或實盤","新付費來源、憑證、帳號權限、L6 及唯一證據刪除","若原機、必要 CI 或宿主實證不可得，僅記實況及精確缺口，不以合成證據代替"],"authority_envelope":{"paths":["AGENTS.md","README.md","CENTRAL/DISPATCH_CONTRACT.md","CENTRAL/WORKSPACE_POLICY.md","CENTRAL/AI_RUNTIME_LEVELS.json","CENTRAL/SKILL_ROUTING_POLICY.json","CENTRAL/CODEX_INPUT.md","CENTRAL/CODEX_JOB_STATE.md","CENTRAL/CURRENT_STATUS.md","CENTRAL/ACTIVE_JOB_CONTRACT.json","CENTRAL/MAINLINE_AUTHORIZATION.json","CENTRAL/ARCHITECTURE_REVIEW_STATE.json","DATA/PROJECT_DATA_TRUST_POLICY.md","SKILLS/**","tools/**","tests/**",".github/workflows/**","RESULTS/RESEARCH_INDEX.md","RESULTS/GOV-003-FULL-CUTOVER-20261107.md","RESULTS/GOV-003-FULL-CUTOVER-20261107.json","RESULTS/GOV-003-FULL-CUTOVER-20261107/**"],"actions":["GOVERNANCE_SEMANTICS"]},"dynamic_branches":{}}
```
