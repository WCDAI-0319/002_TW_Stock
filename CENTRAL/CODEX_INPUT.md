task_id: JOB5-ROADMAP-TRANSITION-READINESS-20261124
mainline_job: JOB5
task_kind: governance
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261124-continue-roadmap-spec-autonomous
scope_paths: tools/dispatch_002_authority.py, tools/dispatch_legacy_cutover.py, tests/test_dispatch_002_authority.py, tests/test_dispatch_transaction.py, tests/test_governance_cutover.py, CENTRAL/DISPATCH_CONTRACT.md, tools/README.md, RESULTS/JOB5-ROADMAP-TRANSITION-READINESS-20261124/REPORT.md, RESULTS/JOB5-ROADMAP-TRANSITION-READINESS-20261124/EVIDENCE
expected_deliverable: 修復並驗證正式派工不支援 JOB5→JOB6 的技術缺口，交正向、拒絕、原子性及舊路徑相容證據；復用前案基準與 Job 5 驗收，累積可得盤前來源、判清仍缺的證據以及下一個可實際執行的轉段。
roadmap_alignment: Job 5 J5.2 到 Job 6 交接前置。JOB5-ROADMAP-LONGRUN-SPEC-20261123/EVIDENCE/transition-check.json 已實測 JOB_AUTHORITY_MISMATCH 與 JOB_TRANSITION_NOT_ALLOWED。本單修正式工具對合法下一段的支援，並核前案 Job 5 階段處置及共同正式盤前證據缺口。保留 Roadmap 既有關卡。

# 002｜續跑 Roadmap，修復 Job 5 → Job 6 入口及可補證據

原 C_TWStock_13 沿原執行緒接續，本單內可判的中間結果直接依 SPEC 選擇及續做。維持原 G、V5 研究基準、35 bps、T+2 及 2026 隔離。科學判定沿費後完整平倉勝率下限、低回撤、CAGR、配對基準及年度勝出等原 SPEC，不重新標定門檻。

- 修 002 官方 transition 對合法 JOB5→JOB6 的入口。實作應沿既有精確使用者事件、有效階段結案證據、停止的前置 TASK、同一 Writer、預期遠端 HEAD／INPUT／STATE／新 INPUT blob、封存、單次原子發佈及正常 non-force 路徑。沿用既有 owner 結構和命令，不引入第二套控制器；維持 Job 4.5→Job 5 回歸。補足能捕捉本回歸的測試，分別驗可滿足前置條件的合成正向和 active predecessor、偽成功／錯授權、錯 Job、錯指紋、封存、重複與衝突等實際拒絕。原資料和既有 owner 現值禁止為通過測試而改動。本工單可部署驗過的程式修正；現行 Job 尚無具名完成及轉段事實，本單非實際 stage 授權或完成證明。
- 同一 TASK 先復用前案 0050 模型、盤前來源與 2019 交接，查原 repo、已授權來源索引／歸檔與可查官方歷史原件，核已找到資料是否足以修共同母體、原候選狀態、買力／權益時鐘及原委託材料性。可按既有權限本地核或補證，缺口分辨找不到的原生成者資料與可由行情查證的部分。查現有 Jev 審查回執與可用性，無具名授權不得新增外部傳送，獨立內部審查與真正 Jev 回執分列。先做可解的來源核對及工具修復，不以其中一個卡點停止另一個。
- 交實際程式修正、精確 CI 與可驗測試、來源及缺口材料性表、唯一正式可接續動作。保留 Job 5 既有結果，過門檻後仍須走原本的正式轉段證據。所有例行取捨直接依 SPEC 作，真正外部依賴才上呈，不為形式重跑既有負結果。無 2026／正式採用／券商，無新付費服務或權限變更。核終態與停寫讀回。
