task_id: JOB5-NOVEMBER-G-EVENT-SOURCES-20261122
input_blob_sha: f70ff92a002d874b79b997ac4b667c49abdac4bf
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 6555f898269e993466bd0739caa2a8c0add52203
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-22T12:26:09+00:00
stop_evidence: native-writer-turn/01a20337-f9f9-7600-8657-34c3597355ba
completion_sha: 1f39ef5ccfefc93228b8033930c533a8e4de97df
source_ci_run: 45023976238

# 002｜11 月七池訊號補件與回放

- 預計交付：重建 2026/11/02–11/20 七池原 G 與早警版逐日訊號、各池當時可用時間與覆蓋率、首次警報及首個可執行開盤。當時原件不齊交逐池缺口及可確定的局部判定，供協調端計費後避跌及回補。
- Roadmap 對應：Job 5／J5.2 倉位控制的獨立事件診斷。前單已凍結規則並結束歷史研究，完成報告留下 11 月事件當時可見來源與可交易時序缺口。此單交該事件的可執行時間線及判定，歷史 KPI 不取 2026。

## Roadmap Alignment PASS

前單已交歷史費後比較與凍結入口。本單直接驗證在當時可知資訊下能否於 11 月主跌前實際降低部位。現行 Job 5 歷史成績及採納口徑沿既定規則。

[固定 INPUT](../../CENTRAL/CODEX_INPUT.md) · [STATE](../../CENTRAL/CODEX_JOB_STATE.md) · [前案與事件契約](../JOB5-G-WARNING-REENTRY-20261122/REPORT.md)


## 原 Writer 執行紀錄

- 已沿原 Writer 在 002 桌面研究目錄受理，遠端 RUNNING `32ab1ebcc9868ef106ad920a8491f44aaf5cb327`，固定 INPUT `f70ff92a002d874b79b997ac4b667c49abdac4bf`。宿主觀測 `gpt-6.2-sol / high`，主工作分類 L3。來源位元與執行快照皆可追。
- 原 Writer 查證 TWSE 價量、公開市場開盤、央行、Cboe、Nasdaq 及凍結引擎；L2 同單唯讀審查 P2–P3 來源及時鐘。原 Writer 獨立擷取與整合其支持的原件。子工作實際模型與 effort 為 UNKNOWN。[原生回執](EVIDENCE/review.json)
- [逐日時間線](EVIDENCE/event-timeline.csv) 與 [逐池精確缺口](EVIDENCE/pool-source-gaps.csv) 保存 15 日原件可知時點、九日可證上限和 0050 公開開盤。完整訊號與實際減碼、回補維持 UNKNOWN。協調端用官方行情與該時序繼續評估跨帳 35 bps 與 T+2 費後事件。
- 本單交付獨立事件來源與可交易時序的局部判定；正式 Job 5 歷史績效、2026 正式 OOS 和原模型未進入本輪計算。
- 以同一批原件重現後，七份結果檔 SHA-256 逐一相同。驗證 15 日、195 筆可用時計、九個上限與 69 槽缺口，既有 G 測試 14 項、候選時鐘四項通過。
