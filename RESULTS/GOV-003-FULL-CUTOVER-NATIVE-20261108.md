# 002 治理切換｜原生回執相容與舊入口收尾

Task: GOV-003-FULL-CUTOVER-NATIVE-20261108
Status: COMPLETE
terminal_status_sync_token: GOV003N1108
jev_checkpoint_manifest: RESULTS/GOV-003-FULL-CUTOVER-NATIVE-20261108.json

本單收尾範圍為隔離驗證與舊入口退出。整體切換狀態為 ACTIVATION_PENDING，正式新入口試跑須取得自身的原生回執、精確成果 CI 與 COMPLETE。

## 來源與入口

以 003 4925370d81b2a6f3b76d720f12fc0801a9aaa663 為唯讀來源，以 002 ccecaa26e2404ec3515a766a215cb7323f896947 為基線。工單與來源 blob 列在 RESULTS/GOV-003-FULL-CUTOVER-NATIVE-20261108/ISOLATION.json。前次候選 687eee1770724a6b9702ca582662952d2b52d54e 的程式經逐檔 Git 比對後重用。本單使用自身鎖、Input、回執與驗收。

| 領域 | 002 上線後的責任 |
| --- | --- |
| 固定 INPUT、單 Writer 與同 TASK | 主線兩個控制 blob 及精確父提交，由 tools/dispatch.py transaction 接收、受理、續作、有限重試及結案。 |
| 原生分流 | 003 同回合準備輸出固定精確參數及呼叫雜湊。正式驗證關聯原生呼叫 ID、真實工具回傳、同 Task 的 child lineage、完成事件與觀測 runtime。宿主日誌的加密訊息保持原樣。 |
| 精確 CI 與舊入口 | 切換提交採完整 checkout 走原有舊終態檢查，新入口獨立驗證成果 SHA。舊腳本只收尾本單或查核歷史，退役後正式派工只走主線。 |
| 研究責任 | 002 的 SPEC、ROADMAP、G／PIT、資料、成本、模型及 2026 邊界由原 owner 執行。此次只調整資料證據使用流程。 |

## 隔離證據

候選 9e8afaa0f3684f4b38021d4ede95b6c48f2153c8，隔離 revert f4466ae07a273203698a6c61255c89c916427685 的 Git tree 等於本單基線。舊通用檢查 58 項、新入口檢查 106 項、G／PIT 與執行保護 26 項通過。Git 隔離試跑涵蓋競爭、輸入不變、同任務續作、取消後接續、退役門檻及精確 SHA。

候選重新驗證本輪同機唯讀探針的實際準備工具輸出、原生派工、子任務完成及觀測配置，並拒絕四類錯配與重複採納。此證據綁定本輪探針與隔離驗證。Job 5 維持 CANCELLED 行政退場及研究未結案，49 組封存 ZIP 的 SHA-256 已重核。

獨立審查發現首次發布可能接受不完整的舊 ACK。隔離候選現要求舊 INPUT 只能由 READY 轉為 COMPLETE，且 ACK 差異精確包含 INPUT、STATE 及 ingress。隔離重跑拒絕了 INPUT 仍為 READY 與變更內文的兩種回執。

## 正式試跑清單

1. 在主線發布本單 CUTOVER_STAGED 成果，核對該精確 SHA 的治理 CI。
2. 沿原鎖 fd54d89745cc1ae17e2516691872c0f82a7c32cf 完成舊單 ACK，讀回 ingress、活動計畫與舊入口退役。
3. 以新入口發布與原生受理 GOV-003-CUTOVER-SMOKE-NATIVE-20261108，在同回合保存精確派工參數，以不同配置的唯讀子任務取得真實工具回傳與完成事件，核對 scope、親子身分、Task／INPUT／STATE 與去重。
4. 只發布正式試跑報告及同 TASK 的回執指標。核對成果 SHA 的實際 CI，讀回同 TASK COMPLETE、來源 SHA、CI 與停寫證據。
5. 正式試跑受阻時保留實況並執行已隔離驗證的 Git 回復，將整體狀態留在未完成。
