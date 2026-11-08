---
name: execution-planner
description: Use for multi-step implementation, native subtask dispatch or resuming an existing task; reuse completed evidence and integrate only the needed difference.
---

# Execution Planner

1. **接手**：讀[DISPATCH_CONTRACT](../../CENTRAL/DISPATCH_CONTRACT.md)及固定INPUT／STATE／同TASK。列目標、必要差異、可精確復用成果及完成界線；原Writer按契約先同步一次接受回執。INPUT已發布保持原bytes，新增指示的優先序與排除範圍留TASK。
2. **工作包**：依可獨立驗收交付切分，列讀寫範圍、依賴、角色、驗收與共享資料負責者。比較單線／可行拆法的重讀、衝突、計算依賴、轉述整合、牆鐘／tokens；估計與實測分列，UNKNOWN不補數。單Writer／共享資料計算一次；同級零碎步驟合包，不逐grep／檔案重派。
   - **證據分級**：依 [PROJECT_DATA_TRUST_POLICY](../../DATA/PROJECT_DATA_TRUST_POLICY.md) 區分探索、定版與紙上／LIVE；先算現持股／候選績效材料性，再補來源。局部缺口只擋該比較或正式 KPI，不為舊公司行動／CI 沒跑停止不相依工作；研究結果須明確標記代理，不修改現行任務或定版身份。
3. **配置**：同批工作一次分類，固定同TASK runtime_plan／mapping_digest與解析請求快照；治理另記fix_priority／fix_reason／governance_impact。主Agent維持既有default／上級指定；升級只限具體子工作，按契約L4／L5差異與L6邊界辦理。只有範圍／難度實質改變才重判，接受快照續作不從新映射倒改舊請求。
4. **派出**：按契約的安全並行OR不同所需配置處理，依賴未滿則順序、scope衝突重切。先核適任既有Agent的完成／保存／上下文及完整requested配置；可復用才followup。無合適者才spawn，不能更配不假稱effective已變。把同TASK spec交prepare_subtask；packet不是宿主已啟動，Jev依唯一合法選項規則skip，不為展示呼叫。
5. **原生執行**：從原harness本回合取`{native_tool,evidence_ref,parameters}`真實Schema，呼叫prepare_native_call。主Agent親自執行原生工具完整arguments一次；spawn明示解析model／reasoning_effort／fork_turns=none，followup只用宿主真實target／message欄位。缺工具／配置能力記BLOCKED_NATIVE，未知／拒絕先保存查證，不改參數或nonce盲重送。必要raw回執存同TASK的DATA/local忽略目錄，公開證據剔除憑證／本機敏感資料。
6. **回收**：保留實際工具回傳及完成事件，依契約[回執適配](../../CENTRAL/DISPATCH_CONTRACT.md#現行宿主回執與完成事件)呼叫integrate_subtask；同TASK已採用事件digest傳consumed_events。核交付後寫採納／修正／拒絕理由。requested、observed及token各自有證據才填；host未提供維持UNKNOWN。原生final證明完成回傳，不代替內容驗證或OS唯讀認證。
7. **接續／交付**：階段進度、結果、卡點及下一步存同TASK，復用已完成項，只修必要差異。換Writer先保存、停止並核真受理。按影響做必要驗證、一次成果source與CI／終態發布，純敘事closure按原節流；不逐小checkpoint push。真正超界／權限或外部依賴交契約的既有回報角色，其他獨立已授權工作繼續。

| 步驟／依賴 | 角色／Agent | 精確輸入／讀寫範圍 | 交付／驗收 | 配置、拆工理由／估計 | 真實工具／結果／採納 |
|---|---|---|---|---|---|
| 同TASK填寫 | 現有適任者；新建須理由 | 固定diff／指定檔，共享資料負責者 | 可查結果，非handle | 主／子class；快照；UNKNOWN可保留 | agent_id、觀測／tokens、採納或拒絕 |

完成：必要交付與證據齊全，或具體BLOCKED及可直接接續位置。TASK是唯一執行紀錄；不另建Plan、工作registry、固定第二審批或新授權鏈。Skill不改runtime映射、任務權限或宿主配置。
