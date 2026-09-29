# Job4.5 DSM W2 — 年度無關 G × DSM interaction 終局研究

task_id: JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929  
status: RESEARCH_EVIDENCE_COMPLETE; NO_BASELINE_ADOPTION; NO_FREEZE_OR_PRODUCTION  
uses_2026_outcomes: false

## 邊界與先決條件

W1 已完成原派工 15 項 material coverage 的 Audit → Repair → Verification：12 `COMPLETE`、3 `VERIFIED_INFEASIBLE`；20 個 W1 候選有 17 個九年守衛通過、3 個擴張組合因必須執行的 lifecycle 單日超過十筆而淘汰。基本 K8/K10 在 cap-first 下通過，舊的全面拒絕結論已被反證。[W1 closure](JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md) 為本研究不可跳過的依賴。

W1.5 先對 K1 的 2019/2020/2022 弱年與 2021/2024/2025 正控制年歸因：主因為弱檔選取在單一持股資本路由中放大；G 降檔與部分損失時點相關，但 G 本身不是充分原因。2020/2022 的同日「G 降檔且個股轉弱」交集為零；廣泛降風險會犧牲黃色狀態下的 2024/2025 贏家。[W1.5 attribution](JOB4_5-DSM-W15-K1-WEAK-YEAR-ROOT-CAUSE-20260929.md) 指向附帶個股證據的 bounded K/hold 交互，而非改寫 G 或依曆年調參。

兩版 W2 都使用同一固定 V4 scored frame SHA `dd8b1194b038d9bb449fa0236936ef9403795db0d46ae8cec6d5e2f0fe8d2f6e`、2017–2025 獨立 yearly-reset、初始 2017 零動作、10bps 主排名、連續可分數股研究會計、共用現金、總人工作單日最多 10 筆、原 G/RED 與 no-leverage。沒有 2026 結果、曆年 live rule、G 上限放寬或生產執行認證。

## Audit → Repair → Verification

初版 14 個 G×DSM / 固定 K 對照全部完成九年回放並通過 source pin、Action10、G、現金與代碼 P&L 守衛；4 個中斷後重啟留下的重複部分回放由 `w2_partial_replay_dispositions.json` 排除，未參與排名。初版引擎 SHA `5f7b8cd35abc19721027d939ed013f8685f23dd4d477825292adf796b0397faf` 已由後續 opt-in v2 改動反向重建為完全相同位元組；輔助策略及 runner 是明示的事後語義重建，沒有假稱事前備份。見 `w2_v1_source_snapshot/snapshot_manifest.json`。

初版的期望 K 只約束新進，不收縮條件過期後的既有非 STRONG 持倉；這會把短暫的 G 條件誤讀成永久加 K。因此在看到 v2 結果前封存 `w2_v2_preregistered_repair.json`，加入 opt-in 的非 STRONG 超額持倉收縮，保留 STRONG 贏家與獨立 G/RED 降曝險；另以既有五交易日 single-weak proof horizon 作 bounded G 降檔窗口，仍須當下個股虧損與分數惡化。v2 引擎 SHA `fe032cf95258c2f52df075321ff6bad4006efd627fb6255d31fef38d28c8cd9e`；K1 同版重跑精確重現 70.838978x。六個預先封存的 v2 對照全部九年守衛通過；5/25bps 勝出候選與 K1 同版成本格也全部通過。

## 九年主排名與同慣例參照

| 候選 / 角色 | 10bps 財富倍數 | 九年幾何年化 | 最差年 MDD | 嚴格總 Action10 |
|---|---:|---:|---:|---|
| `W2_K_RECENTDOWN5_WEAK2_CONTRACT` | **72.246382x** | **60.8922%** | **-50.06%** | PASS，單日最多 4 |
| `W2_EXPOSURE_DOWN_WEAK90` | 70.962869x | 60.5721% | -59.66% | PASS；僅兩日啟動 |
| `W2_K1_CONTROL` | 70.838978x | 60.5409% | -59.66% | PASS，單日最多 2 |
| `W2_INTEGRATED_RECENTDOWN5` | 67.253953x | 59.6172% | -50.06% | PASS；嚴持有門檻降低總複利 |
| `W2_K3_CONTROL` | 21.938790x | 40.9365% | -39.83% | PASS |
| `W2_K5_CONTROL` | 7.627577x | 25.3265% | -38.74% | PASS；同源 cap-first / Run1 entry-first 補跑 |
| 固定 V4 EXACT target | 6.145458x | 22.3537%* | -22.67% | **不可作嚴格 Action10 排名**，動作數過多 |
| 舊 A10_Q90_D10_ADV25 | 5.372056x | 20.5388%* | -20.65% | **不可作嚴格 Action10 排名**，當時為 routine-only |

* 2017 為零動作初始化，表中統一顯示九年幾何；固定 V4 原報告的投資中 2018–2025 八年幾何為 25.4785%。V4、A10 僅作同資料／成本的歷史參照，不因本表改寫其舊動作合約或正典研究基線。完整年表與口徑見 `w2_matched_reference_summary.csv`、`w2_matched_reference_annual.csv`。

## 年度效果、G 與持倉機制

| 年 | K1 | 近五日條件 K | 整合 K＋嚴持有 | 0050 正式參照 |
|---:|---:|---:|---:|---:|
| 2018 | +50.37% | +40.92% | +39.37% | -5.47% |
| 2019 | +7.63% | +11.49% | +11.49% | +36.13% |
| 2020 | -30.43% | -20.07% | -20.07% | +30.14% |
| 2021 | +543.62% | +543.62% | +543.62% | +19.91% |
| 2022 | -30.26% | -29.18% | -27.96% | -21.83% |
| 2023 | +33.64% | +25.28% | +25.28% | +26.77% |
| 2024 | +208.87% | +200.62% | +178.16% | +49.28% |
| 2025 | +239.55% | +235.15% | +235.15% | +38.05% |

近五日條件 K 改善 2019/2020/2022，仍未使 2020/2022 轉正，也未解決 2019/2020/2022 的 0050 落差。2018、2023–2025 相對 K1 減少，但 2021 贏家完全保留。它是單一全年通用、當時可觀察的五交易日 G 降檔窗口＋當前個股虧損與分數惡化規則；不是按弱年挑選的日曆規則。2,194 個匹配交易日中，K1 與勝出候選 G cap 完全相同（最大差異 0）。

勝出候選九年只有 **14** 個條件擴 K 日，並有 **1** 次非 STRONG 超額持倉收縮；但持股重建揭露 **200** 日實際兩檔、超過當日目標 K1。逐日狀態轉移證明這 200 日均有兩檔 PIT `STRONG` 贏家保護，因此是規則明示允許的後續持有，不是收縮漏執行，也不能將收益解釋成僅 14 天的短期曝險效果。最大實際持股 2，與每日最多 4 筆動作是不同量；沒有把 Action10 誤用成持股上限。

所測個股虧損／分數證據與 G 同日降檔只在 2019、2024 各一次：單純下調 10% 曝險的 70.962869x 小增益沒有觸及 2020/2022 弱年。廣泛 ORANGE 擴 K 的初版僅 10.027204x；加入正確收縮後仍僅 16.940342x，證明不能用 G 狀態本身取代個股與集中度診斷。

## 成本、強年／代碼、會計

| 成本 | K1 同版 | 勝出條件 K 同版 | 財富增量 | 幾何年化增量 |
|---:|---:|---:|---:|---:|
| 5bps | 79.496189x | 81.177275x | +1.681087x | +0.3785pp |
| 10bps | 70.838978x | 72.246382x | +1.407404x | +0.3513pp |
| 25bps | 50.112167x | 50.906682x | +0.794514x | +0.2703pp |

假設成本 5/10/25bps 均不反轉排名，但絕非實際滑價／成交成本校準。勝出候選去除最強 2021 年後，八年幾何僅 **35.2923%**（K1 34.9600%），不支持去掉強年仍達 50% 的主張。2021/2024/2025 的最大正向 gross P&L 代碼為 2609/8937/2344，占當年正向 gross P&L **64.94%／77.73%／62.59%**；沒有 PIT 行業 taxonomy，故不虛構群聚排除或把事後刪代碼當可交易反事實。

全部初版與 v2 完整回放零 G cap shortfall、零 2026 取用，通過現金／無槓桿與代碼 gross/net P&L 勾稽。v2 現金類別重算最大殘差 **4.66×10⁻¹⁰ NTD**。來源仍是 PIT 代理；連續可分數股、未校準成本、缺實際佇列／容量／成交／整股路由及未開封 2026 都限制研究成熟度。固定 V4 仍為正典研究基線；本研究只產生待使用者決定的研究候選，不授權 Freeze、生產、Job5/6 或新來源。

## 可核對資料

- `DATA/derived/job45_dsm_reopen_20260929/w2_candidate_catalog.csv`、`w2_research_guard_matrix.csv`、`w2_partial_replay_dispositions.json`：初版 14 格與排除項。
- `DATA/derived/job45_dsm_reopen_20260929/w2_v2_preregistered_repair.json`、`w2_v2_guard_matrix.csv`、`w2_v2_candidate_summary.csv`、`w2_v2_annual_returns.csv`：六格修補版。
- `DATA/derived/job45_dsm_reopen_20260929/w2_v2_policy_activation.csv`、`w2_v2_g_state_attribution.csv`、`w2_v2_top_code_attribution.csv`、`w2_v2_cash_reconciliation.csv`：決策時觸發、持股與風險歸因。
- `DATA/derived/job45_dsm_reopen_20260929/w2_final_cost_sensitivity.csv`、`w2_matched_reference_summary.csv`、`w2_v2_k5_guard.csv`：成本與同慣例參照。
- `CODE/research/run_job4_target_weight_portfolio.py`、`job45_g_dsm_interaction.py`、`run_job45_g_dsm_interaction.py` 與 `tests/test_job45_g_dsm_contraction.py`：可執行策略與守衛測試。
