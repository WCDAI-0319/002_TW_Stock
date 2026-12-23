# 002 完整移植 003 治理

工單 `GOV-003-FULL-CUTOVER-20261107`。原 002 Coordinator 受理，原 002 Codex 為唯一正式 Writer。使用者指令為「派工 將上面討論過的003治理 fully copy到002」。本單只改 002。003 是唯讀治理來源。

| 固定參照 | SHA／狀態 |
| --- | --- |
| 002 main | `0032025b5e511073c1b74c1c039797368af56f42`，Roadmap V4 調整單已終結，正式 Job 指標仍為 JOB4_5 |
| 002 gpt-dispatch | `0bcedf18cbbac8a3a63e439da11b9b9b322d27a7`，Job 5 未結案行政退場、CANCELLED、原鎖解除、無正式 ACK |
| 003 main 治理來源 | `4925370d81b2a6f3b76d720f12fc0801a9aaa663` |

發布前重讀 002 兩個遠端 head。若基線、狀態或 Writer 已移動，先核清新事實。保留原 Windows checkout 的 Job 5 未提交草稿及已驗證的 49 組封存，用乾淨隔離 worktree 做準備與驗證。正式受理仍核對原生 Writer、實際 checkout 及舊入口相容性。這份草案供原 Coordinator 消費，正式 READY 及執行由原生入口證實。

## 目標與邊界

使新 002 任務由入口到結束都走 003 已有治理流程，包含實際執行程式、CI、相容測試及回復路徑。改 repo 名稱、路徑、真正存在的角色／工具綁定及 002 研究邊界。逐條對照 003 與 002 的實際入口和呼叫鏈，交付已移植、002 必要差異、已退役清單。剩餘活躍流程若異於 003，附具體原因、責任與測試。禁止用只改文件、舊機制外加一層或雙控制面代替切換。

保留 002 的 SPEC／ROADMAP、GIM、G 曝險與防守、PIT、資料及模型身分、0050／成本／帳務／交易口徑、Job 邊界、2026 封存與正式模型升級授權。若這些判定目前埋在舊控制器、CI 或測試中，先把判定移至對應 002 研究 owner，驗明新入口仍調用，再移除舊流程依賴。Job 5 仍未結案。不得重跑研究、啟動 Job 5／6、開封 2026、升 Champion／FREEZE／LIVE，或匯入 003 的策略、資料、結果、憑證、角色權限。歷史工單、CI、證據、原 Job 5 封存與收據保留原身分。

## 移植清單

| 領域 | 003 固定來源 | 002 交付與取代範圍 |
| --- | --- | --- |
| 入口與生命週期 | `AGENTS.md`、`README.md`、`CENTRAL/DISPATCH_CONTRACT.md`、`tools/dispatch.py` | 以主線固定 INPUT、初始 STATE 及同一 TASK 受理。條件發布核對前案停止與兩 blob，正式 Writer 做工前單次提交並讀回 RUNNING。中途同 TASK 保存，結尾在 STATE 與 TASK 記真實 COMPLETE／CANCELLED 和停寫證據。切換後停止使用獨立 gpt-dispatch、舊 READY／RUNNING 鎖、ACK／retirement、watcher 及額外授權鏈。區分發布、真受理、交付與停止。 |
| Planner／原生分流／Jev | `SKILLS/execution-planner/SKILL.md`、`CENTRAL/AI_RUNTIME_LEVELS.json`、`CENTRAL/SKILL_ROUTING_POLICY.json`、`tools/dispatch.py` 與其實際依賴 | 移植工作類別、同批映射快照、同級合包、既有適任 Agent 優先，安全並行 **或** 配置不同即派原生子任務，依賴未滿就順序派。主 Agent 保留既有或指定配置。接真實宿主 schema／啟動／完成事件，核重複、範圍及採納。分開 requested、observed、UNKNOWN；工具不足用 BLOCKED_NATIVE。沿 003 L1–L5 自動、L6 需本次明示授權，Jev 只輔助且唯一合法選路略過。舊 receipt 可原樣讀取。 |
| 驗證、CI、Git、保存 | `CENTRAL/WORKSPACE_POLICY.md`、003 實際 workflows 與受影響驗證入口 | 按影響範圍檢查，復用有效證據，CI 驗成果 source 的精確 SHA，純敘事收尾引用 source CI。複製節流與故障接續，保留應驗的程式、資料與正式模型檢查。Git 優先回復，唯一證據另外保護。TASK／REPORT 單一事實與索引導航，退役重複台帳與固定二次審批，歷史索引仍能查舊證據。 |
| 研究治理與故障 | `DATA/PROJECT_DATA_TRUST_POLICY.md`、Dispatch Contract 的情境與授權延續 | 對齊探索／定版／紙上與 LIVE 分層、材料性優先、局部阻擋、原工單有限重試與協調角色。前視、不合法、重大不可信來源、G 與正式判定照 002 owner 執行。舊 Job 4／4.5 寫死的回歸改成驗實際授權與 Job 關係，涵蓋合法 Job 5 及非法跨 Job，保留歷史測試意義。 |

## 執行與切換

1. 原 Coordinator 以現行 002 的受理方式準備這一張治理單。按 fresh main 綁 `governance_repair`、`GOVERNANCE_REOPEN`、`JOB4_5`、`uses_2026_outcomes=false` 與真實授權 ingress。以現行政策已存在的 `GOVERNANCE_SEMANTICS` 起草；若需要其他 action，從固定基線政策核對名稱再編譯。派工包明列文件、控制／路由／驗證工具、CI 與測試等實際需改的 owner，核對原 checkout 與 pre-READY 檢查。保留 Job 5 CANCELLED 及歷史祖先。
2. 原 Codex 在隔離 worktree 建完整候選。先記 003 活躍檔案、匯入依賴、CLI 和 workflow 觸發，以及 002 舊入口與研究約束所在位置；以 003 實作為準。盤點每個舊入口的移除或歷史唯讀定位。跑受影響測試及下列相容性驗證，將保留／差異／退役清單寫入同一工單結果。
3. 以一次正式啟用切換新任務的唯一入口。舊流程僅供這張遷移工單自身的收尾驗證，在舊基線固定最後的 CI／ACK／回復路徑；先以隔離測試證明切換順序不會使本工單自己的終態自鎖。若需要過渡接點，限本工單身分與終態，列明移除時點，切換後新工單不得走該入口。禁止先移除驗證器再假稱舊單已收尾，禁止雙寫與強推。回滾用精確 Git revert 與一致的唯一 Writer，保留雙側已保存紀錄。
4. 從乾淨 checkout 用 002 無研究資料的受控任務跑新入口。驗證生效後停在治理交付，下一張研究單由使用者另行授權。

## 完成驗收

- **派工實走**：兩個發布／受理嘗試競爭時只有一位 Writer；原 INPUT bytes 固定；RUNNING／未知前案拒絕覆蓋；合法取消及停寫可無正式研究成功 ACK 接新案；stale blob 或回執身分不符拒絕。測原生受理、續作、成果發布及正常退場。確認舊入口對新任務已失效。
- **原生分流實走**：主 Agent 固定，一個配置不同的可隔離子任務由真宿主啟動並完成，使用實際工具與完成事件核對。驗同配置復用、不同配置重派、依賴順序、共享寫入衝突、重複事件、子任務不可用、L6 封印。工具不足記 BLOCKED_NATIVE 或 UNKNOWN，繼續無依賴工作，原生未驗不得宣告通過。
- **CI／保護**：用精確成果 SHA 核 CI，分列文件收尾與成果 CI；無實際成功證據記未驗。對照 002 的 G、PIT、正式升級、跨 Job 與 2026 正負例，確認 Job 5 封存完整且研究狀態仍未結案。歷史舊工單可由原 SHA 追溯。
- **流程取代**：附固定 003 來源、改動／退役映射、真實受理／原生回執、CI、回滾驗證與剩餘差異。量測同類任務的推送、卡關與重讀次數，tokens 只報可觀測資料。新工作仍依賴舊 READY／鎖／ACK，或只完成文件對齊，則完整移植尚未完成。

由原 002 Codex 單線整合及切換。可隔離的唯讀核對依 003 路由按需要派出，所有正式修改由原 Writer 發布。
