task_id: JOB5-G-WARNING-REENTRY-20261122
input_blob_sha: 2fbd4997b421ccd1efadc2e2fe75ed5061d9d738
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: d0af40606fcf67ec4b8a37ec07ad25d15003f136
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-22T10:03:10+00:00
stop_evidence: native-writer-turn/01a202b5-09e0-7763-9afe-bcd1cbbe0df8
completion_sha: c11d75862fa23f925a03ba7ca56b5ce6b307418c
source_ci_run: 45012280754

# 002｜七池早警與分段回補

- 預計交付：每次風險事件的退場與回補淨收益，完整費後帳及同曝險靜態比較。另交 11 月事件逐日重建所需的凍結入口與當時發布資料契約。
- Roadmap 對應：Job 5／J5.2 GIM 部位管理。已驗前單 G 轉 002 輸現金，直接檢驗避跌與錯過反彈的取捨。

## Roadmap Alignment PASS

使用者已同意本案，前單原 Writer 已停止。Job 5 與 11 月單獨診斷按固定 INPUT 分工。[固定 INPUT](../../CENTRAL/CODEX_INPUT.md) · [STATE](../../CENTRAL/CODEX_JOB_STATE.md) · [前案帳](../JOB5-G-DEFENSE-CASH-COMPARISON-20261122/REPORT.md)


## 原 Writer 執行紀錄

已由原 Writer 在原 002 桌面研究工作區受理，遠端 RUNNING `844f39749d91815dabe288415c400433c6c92d52`。固定 INPUT `2fbd4997b421ccd1efadc2e2fe75ed5061d9d738`。主工作 L3，宿主 turn 觀測 `gpt-6.2-sol / high`。同批外派只有唯讀來源審查，原 Writer 執行及寫入研究成果。

| 工作／依賴 | 角色與範圍 | 驗收與保存 |
| --- | --- | --- |
| 鎖定 2017–2021 的早警及分段回補 | 原 Writer，各原生上限、七池歷史及既有 002 帳 | [規則鎖](EVIDENCE/frozen.json) 先於後段執行凍結。讀取問題只修非成交紀錄辨識及 NA 格式。 |
| 七池來源、時點與事件輸入 | 復用 L2 唯讀 Agent，可獨立進行 | [原生回執](EVIDENCE/review.json) 保存配置快照、完成事件與採納。子模型實際觀測 UNKNOWN。原 Writer 另重建歷史、用合成輸入核對事件接口。 |
| 兩個新帳、靜態校準及逐事件驗收 | 原 Writer，2017–2025；舊帳直接復用 | [原生重跑](EVIDENCE/replay_warning.py)、[靜態校準](EVIDENCE/static-calibration.json)、[對帳與歸因](EVIDENCE/comparison.json)。 |
| 11 月獨立事件交接 | 原 Writer 提供固定入口；協調端另核輸入與事件 | [事件契約](EVIDENCE/event-input.md) 保存原版與候選欄位、暖機、發布與可用時點；2026 未進 Job 5 帳務與驗收。 |

逐筆既有審計、原控制測試 14 項、候選端四個固定時鐘測試已執行。驗收範圍是 J5.2 的這條防守／回補規則，正式雙 KPI 沿原定義。
