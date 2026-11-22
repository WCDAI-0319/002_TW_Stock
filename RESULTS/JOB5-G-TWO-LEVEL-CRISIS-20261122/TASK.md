task_id: JOB5-G-TWO-LEVEL-CRISIS-20261122
input_blob_sha: 60e90fd652d655f35f9c5a03136235df0c1bf715
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: fcaf96a726f84a402faf94a48f2674aa2e27c58b
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-22T13:18:25+00:00
stop_evidence: native-writer-turn/01a20367-95ae-7612-9a65-f24f9ed3ba1b
completion_sha: 561f469a0422be31051e41787735741be463f059
source_ci_run: 45028794911


# 002｜GIM 兩檔危機防禦

固定 INPUT 依原 Writer 受理於遠端 `6cc683b07c97275f00d1f611d23e7fa484e94d1c`。原生回合 `01a20367-95ae-7612-9a65-f24f9ed3ba1b`，實際觀測為 `gpt-6.2-sol/high`。主工作分類 L3，派工映射請求與宿主觀測分開留存。原工作樹在桌面 TW_Stock，僅向 002 發布。

同一工單的補驗要求將「平時不動」定義為常態 G 綠／黃互換不改曝險上限，原 I／M、選股、正常交易與硬紅沿用。原生疊加與凍結帳保留，另依同一觸發與解除時序凍結嚴格配對，研究上限分為常態 100% 及危機 50%。兩臂共同保留紅與缺訊號時的原生零上限。固定 INPUT、Writer 與本次受理沿用。

| 步驟及依賴 | 角色 | 範圍與驗收 | 路由及結果 |
|---|---|---|---|
| 原生疊加與嚴格配對；已驗歸檔及各自凍結規則 | 原 Writer | 沿用兩份 SHA-256 匹配歷史對照，重跑新增三條單帳並核原生買力、T+2、成本、權益、限額 | L3、單一計算者。每帳 2,194 日，逐筆對帳及上限檢查通過。[歷史對帳](EVIDENCE/historical-comparison.json) · [嚴格配對](EVIDENCE/strict-comparison.json) |
| 2026 兩段可知時序；前案與原時計 | 原 Writer、原生 L2 唯讀查核 `/root/event_clock_audit` | 只核公開行情、觸發證人及 T+2、費用範例，候選逐票持有及完整 G 保持 UNKNOWN | 獨立範圍並行查核，映射 `73020ed44cbd8bba73edb72e6633d6407bf209cb77cd2eb4742cdf5004e7ef8d`，請求 `TERRA_MEDIUM`，宿主觀測模型與 effort 為 `UNKNOWN`。已採用獨立時計及費用核對，完成事件 SHA-256 `b0ec90abbe72bb19c25700ccc58682d1372b8e8e9f269fd683a0c2bb3b916e59`。[原生完成回執](EVIDENCE/review.json) · [事件帳](EVIDENCE/event-scenarios.json) |
| 研究判定及驗收；沿原 Writer | 原 Writer | [研究報告](REPORT.md) 提供單帳、誤觸、費後避跌／錯漲和回補，獨立診斷不進入 2026 正式績效 | L3。4 項焦點測試及 14 項既有 G／V5 測試通過，三份事件結果重算的 SHA-256 逐一相同。遠端治理驗收以成果 SHA 驗證，同工單終態由正式流程寫回。 |

任務範圍涵蓋 J5.2 的危機曝險比較。完整 2026 逐票原件只阻擋正式事件成交認定。原策略與 2026 封存沿既有權限。

