task_id: JOB5-35BPS-FOREIGN-FLOW-20261108
input_blob_sha: 85b04c7b31bdd42f60a788d1ed51949aa0f65298
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 23ae7cab7d218966d76aa5e694f18e5de6a7a3eb
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-08T12:58:32+00:00
activity_reason: Original Writer final source recovery check and bounded evidence delivery.
stop_evidence: native-writer-turn/01a1bb9a-b52a-7d31-b781-2b8fb3284a6e
completion_sha: fe5a923855200e209245f45b37f84ff8f66db360
source_ci_run: 42491411466

## 執行紀錄

| 步驟 | 依賴與範圍 | 執行與結果 |
| --- | --- | --- |
| 35 bps | 固定 V5／held250、保存成交及 0050 | 原 Writer 核對 2,194 日帳本。兩路徑 2017-03-14 首次現金不足；交共同現金區間與固定路徑機械重估。 |
| 外資時效 | 原 G 台帳、P3.8 來源及公開報表 | 原 Writer 核對來源和成交日差，交事前規則及資料缺口。沒有可採用的歷史配對基礎。 |
| 交付 | 固定 INPUT、原 Writer 與同一 TASK | [報告](REPORT.md)、[35 bps 核帳](EVIDENCE/fixed-path-35bps.json)及 [G 時效與外資血緣](EVIDENCE/foreign-flow-lineage.json)。成果 SHA、CI 與停寫回執由 TASK 終態欄位記錄。 |

依使用者確認的 2018-01-01 起算指示與續作授權，原 Writer 於 `c5771507` 恢復同一工單。2017 只作暖機、002／0050／003 同本金與空倉、單邊 35 bps，固定 INPUT 仍為本工單的寫入依據。[對應補充版本](https://github.com/WCDAI-0319/002_TW_Stock/blob/535d706e038c49a91160f2aaf47a8d9f45f19911/JOB5-35BPS-REPLAY-GATES.md)

| 步驟 | 依賴與範圍 | 執行與結果 |
| --- | --- | --- |
| 八年日曆及 002 輸入 | 原 Writer，保存日曆及標籤前候選 | 核 1,948 日、暖機及候選輸出。原 MAIN、可用性與因果 Exit 仍缺，未以舊成交剪接新帳。 |
| 0050 空倉起跑 | 原 Writer，兩種票、確認買力、現金帳與指數 | 兩票及 T+2、16 筆股息、一拆四與期末市值可重現。現金股息帳與指數再投入分別呈現。[0050 證據](EVIDENCE/0050-2018-cash-benchmark.json) |
| 003 與外資可比性 | 原 Writer，003 固定提交唯讀，沿用外資缺口 | 003 正式版與 160 研究版分列，均無本次同口徑全期結果。保留外資四組設計與時點缺口。[三方核對](EVIDENCE/2018-comparison-admission.json) |

原 Writer 於 `26fffc09` 再接續同一 INPUT，完成原規則能否空倉重建的判定。

| 步驟 | 依賴與範圍 | 執行與結果 |
| --- | --- | --- |
| 002 首日及原規則 | 原 Writer，保存決策表、Job79R、上游排名和原市場檔 | 原載體 496,969 列與上游一致，證實事後篩選會影響原 MAIN 覆蓋。首日 G 允許曝險且備援有候選，缺 MAIN 發出證明使原路徑在 2018-01-02 前即無法驗收。2017 暖機使 2018 年 1 月保存出場延伸 23/23 重現。[重建核對](EVIDENCE/2018-native-reconstruction-gate.json) |
| 獨立證據 | 原 Writer，0050 既有結果、003 唯讀、證交所歷史金額 | 0050 沿用。003 遠端版本相同，未有匹配帳。外資成交額三日雙來源相符，歷史首個有效版本仍缺。[外資樣本](EVIDENCE/foreign-flow-turnover-samples.json) |
| 治理 | 固定 INPUT、原驗收流程 | 兩次實作 CI 均因同一既有 `execution_scope` 缺欄失敗。本次僅提交來源核對與研究紀錄，成果仍依正式流程驗證。 |

原 Writer 於 `e06f7995` 接續三項封存複核。找回 Job3 原排序檔並按原母體重現 496,969 列。Job79R 最早保存候選的基礎 Exit 兩列重現。已查位置仍無 2017-12-29 的 MAIN 發出、抑制或明示零訊號紀錄。依固定 INPUT 的來源缺口交付條款，研究停在是否另立身分的決策點。正式成果提交、CI 與停寫位置由同一 TASK 終態記錄。[封存複核證據](EVIDENCE/original-source-archive-recovery.json)

