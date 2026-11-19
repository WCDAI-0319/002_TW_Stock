task_id: JOB5-WINRATE-LOSS-ATTRIBUTION-20261119
input_blob_sha: b59ee3cab3fbd1e90194bb20dcf12d64fdeb7f5e
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: fbcd205f77393a471a915b208bbbed5f816b274f
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-19T12:11:58+00:00
stop_evidence: native-writer-turn/01a1f3b7-3faf-77e1-8043-610d159555f3
completion_sha: 5eb37df20dfc71533a1b07856151b581d6c3db13
source_ci_run: 44526286422

## 執行紀錄

- 固定 INPUT、原 Writer。以 2017–2021 已平倉作開發選擇，2022–2025 固定檢驗，跨年未平倉另列。三套既有帳和公司權益沿前案雜湊重建。
- 主 Writer 負責歸因、量能候選與預算對照，走 L3。依固定訓練規則選出 5／20 日均量比，依原 35 bps、確認式 T+2、G 與強制退出重跑。
- 原生唯讀子工作按 L2 分別檢查等價先例、訊號時點、持倉歸因與預算控制，實際配置維持 UNKNOWN。第二次回執已完成綁定。第一次報告已核閱，工具參數的單一標點差異使原始 packet 綁定未驗證。 [回執](EVIDENCE/review-evidence.json)
- 帳務驗收和研究處置見 [報告](REPORT.md) 與 [證據索引](EVIDENCE/artifact-index.json)。2026 封存未使用。
