task_id: JOB5-ROADMAP-LONGRUN-SPEC-20261123
input_blob_sha: d762a569a43fe1b916071eb745774f94d7c1ff59
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 25c6ff526e92d43df90d9b56b2111f39381855f6
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-22T16:41:20+00:00
stop_evidence: native-writer-turn/01a20421-b229-75c2-8272-8e08acc98535
completion_sha: 53b974d7dd8ab9aecc1f622d576b77b26a5782d6
source_ci_run: 45046550207


# Job 5 長期工單執行紀錄

原 C_TWStock_13 受理遠端 `4e8f78d9da93a91f3c88a113a7c433fce49bb277`，固定 INPUT `d762a569a43fe1b916071eb745774f94d7c1ff59`。原生回合 `01a20421-b229-75c2-8272-8e08acc98535`，主工作 L3，宿主實際觀測 `gpt-6.2-sol/high`。L2／L3 路由計畫 `ef22106ea4b6a58397af2e3a624839bf13af48fd4f312834562c332dae854f5a`。

| 階段及依賴 | 角色／配置 | 交付與實際處置 |
|---|---|---|
| 鎖 0050 資料與原承接規格，補發放日後的可執行假設 | 原 Writer，L3 | [凍結規則](EVIDENCE/benchmark-policy.json) SHA-256（正規 LF）`8dfe06a3a5c77ba267d39eb06c5be4c8e1af7af424d17610a0c51d2d29567bea`。108 個月的 TWSE 個股資料及起算前收、18 次配息、19 個盤後零股資料日及五日拆分停牌。2,194 日，既有不再投入帳重建精確相等。提交 35 bps／T+2 模型、七臂、逐日及逐票證據。 |
| 盤前來源／轉段唯讀交叉核對 | 原 Writer、原生覆核 `/root/event_clock_audit`，L2 | 相同請求配置復用，有本單真實 FINAL_ANSWER，observed model／effort 皆 `UNKNOWN`。採納盤前尚缺與轉段邊界。本機另實測兩個拒絕函式。完成事件 SHA-256 `c174f82f957fcf18870f9982cf99a78b29c43cbd7819036021a70385d2e4dc28`。[回執](EVIDENCE/review.json) |
| 盤前材料性、歷史接受與下一階段交接 | 原 Writer，L3 | 13 本帳復用，6 本的持倉分母與集中度重建，補新 venue 資料核 3362 整零股容量。候選按原 SPEC 處置。真實跨 Job 缺口、Jev 既有回執與需要的原件留 [REPORT](REPORT.md) 與 [Job 6 交接](EVIDENCE/job6-handoff.md)。 |

本機 46 項既有測試通過。另以獨立日帳對帳驗證 15,358 日列與 119 張票的預留、成交、買力、T+2、權益與 NAV，以及兩項 Job 6 拒絕。六份輸出重建後 SHA-256 各自相同。重現依序執行 `benchmark_wallet.py`、`audit_materiality.py`、`verify_longrun.py`，入口同在 EVIDENCE。
