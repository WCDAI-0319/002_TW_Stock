# 002 正式派工規範

## 發布與接手

1. Coordinator 讀遠端 main、固定 INPUT、STATE 與同一 TASK。前單已完成並停寫，或已依授權取消並停寫後，才可發布新單。發布前須通過下方 Roadmap Alignment Gate，並以精確 main 與 INPUT／STATE blob 做條件更新。已發布的 INPUT 保持原樣。
2. 桌面 Codex 與總管派來的 Codex 走同一流程。先用 `transaction status` 查遠端，將乾淨工作目錄 `transaction sync` 到精確 main，再使用 `transaction admit`。普通工單使用原指派 Writer 的真實 thread 身分。絕對目錄、桌面程序及主模型配置不構成領單條件。
3. 受理把 RUNNING、固定 INPUT blob、Writer 和接手時間記在 STATE／同 TASK，單次正常推送。遠端讀回後才實質工作。改派須先確認原 Writer 已停寫，依原單狀態及明示決定處理。失敗先核遠端，避免重複受理。
4. 主 Agent 維持既有預設 L3 或上級指定配置。工單工作分類供路由，模型差異在子工作處理。缺宿主功能只記受影響子工作，已授權且獨立的工作可繼續。

### Roadmap Alignment Gate

Coordinator 在發布新單前，依現行 [Roadmap](ROADMAP.md)、[Spec](SPEC.md) 與已確認的階段證據核對 [INPUT 欄位](../tools/README.md)。轉段時核對已授權進入的階段。INPUT 須填以下兩欄。

- **預計交付**（`expected_deliverable`）寫本單完成時可驗收的成果或結論。
- **Roadmap 對應**（`roadmap_alignment`）寫當前階段與具體驗收項目，並說明本單會完成哪一部分。若交付是驗證或解除阻塞，引用已確認該阻塞的證據。

**PASS** 條件是本單直接完成該階段的一部分，或直接驗證、解除該階段已確認的阻塞。若驗證結果為負，仍可用可查證的證據交付結論，說明缺口及其對階段驗收的影響。依交付所需選研究方法與驗證規模。

**FAIL** 包括與當前階段無直接關聯的局部測試、只改善資料完整度／測試數／CI、把階段交付留到下一單、引用未確認的阻塞，或為通過檢查臨時改寫 Roadmap 階段。FAIL 時停止發布，先調整本單方向或補足交付，再依同一條件核對。

`publish` 和 `transition` 拒絕缺欄或空白欄位。內容是否符合 PASS 由原發布者在發布前判定。這項檢查從新發布起適用，既有工單沿固定 INPUT 繼續原生命週期。

## 接續、交付與故障

沿同一 TASK 記進度、回收及停止證據，復用相同範圍已驗證成果。續作核同一 Writer、INPUT 和 TASK，使用原接受的路由快照。階段紀錄留同 TASK，正常成果與終態才發布；重試同一原因合計三次，UNKNOWN 或拒絕先查證，不盲送。

`source` 核精確 main 父提交、INPUT／STATE、TASK 身分與寫入範圍。`complete` 核成果 SHA 的既有 CI、成果未被改動及 Writer 的真實停寫回執位置；回執位置由 Writer 依實際事件記錄，Git 工具不認證宿主。取消仍需對原工單的直接使用者授權，沿現行精確事件驗證。不可證實的授權或終態保留為阻擋。

使用者明確授權直接做派工維護時，可在前單終態、Writer 已停寫後提交。CI 驗既有 INPUT、STATE、TASK 原樣及派工維護路徑；這個驗證不授權寫入。正常工單和研究成果沿原有權限與 CI。Job 轉段、GIM、PIT、2026 封印與研究驗收沿 002 的原權威。

## Planner → routing → 原生執行 → 整合

按[execution-planner](../SKILLS/execution-planner/SKILL.md)完成復用、工作包及配置清單；不按步驟數硬拆。先按可驗收範圍切工作，給每項唯一work_class，從同批映射快照解析請求配置；工作可安全並行，OR子工作所需解析配置與當前主Agent已知請求快照不同，就由主Agent原生外派。不同所需配置有依賴則順序派，不強行並行。適任現存agent先復用；不另設「感覺不省所以全自己做」否決。不可隔離的寫入／權限／宿主阻擋明記並重切，不虛構外派。

同一TASK用一張小表保存步驟／依賴／角色與agent／精確範圍／交付驗收／選路理由／實際結果。`tools/dispatch.py --kind ... --work-class Lx --main-work-class Ly --main-reason ... --subtask-spec SAME_TASK_SPEC.json`把一個可驗收子任務接既有route，僅輸出packet，沒有新TASK／registry／自動執行。spec包含task_id/subtask_id、role、objective、read_scopes/write_scopes、dependencies、deliverable、completion_criteria、decomposition_reason、reuse與expected_wall_seconds/expected_tokens（可UNKNOWN）。另記parallel_independent、current_main_profile（當前請求配置來源，未認證effective不回填）、completed_dependencies及必要active_write_scopes／existing_agent。工具依OR算dispatch_required；未完成依賴記after_dependencies，同scope衝突記blocked_scope_conflict，不能當可並行。唯讀拒非空write scope；同級零碎工作批次一份packet，read_scopes去重，避免重讀。

主Agent取packet的requested model/effort及邊界，真的呼叫宿主`collaboration.spawn_agent`或`followup_task`，而不是以Python準備輸出代替外派。復用agent若不能調模型就記限制。保存真實tool／agent_id／packet身分／返回報告；`integrate_subtask`重新計算packet hash並核身分／完成回傳關聯（現行宿主適配見下節），主Agent仍逐項核交付，寫採納／拒絕／修正理由。accepted不是completed；running或已啟動後失敗保留started證據，不能用完成狀態覆蓋啟動事實；完成報告也不是自動PASS；失敗只重做必要差異。

route.execution_allowed只表示該runtime可自動請求，不代表任務權限、宿主啟動或模型已觀測。requested model/effort與observed model/effort及證據來源分開；缺宿主證據記UNKNOWN，根與helper token分列。packet／receipt由呼叫者提供，工具不認證宿主或提供OS唯讀sandbox；主Agent負責實際呼叫／範圍指令與回收證據。宿主無能力／拒絕則記BLOCKED_NATIVE，合成PASS不能冒充原生PASS。

## 現行宿主回執與完成事件

原生call必須由本回合真實JSON Schema序列化，固定task/subtask/packet/call hash、requested配置、原工具及完整arguments；工具不認證宿主或新增權限。spawn以真實response.task_name核Agent。followup以原call.arguments.target核同Agent；有回傳target／task_name則也須相符，但宿主空回傳原樣記null及其工具證據位置，不補造ACK或target，不因空回傳單獨宣稱受理。

當前`integrate_subtask(..., native_call=call)`只有status=completed、原生FINAL_ANSWER事件sender等於該Agent、payload等於非空report且有真實對話證據位置時，才標completion_verified=true。事件位置是呼叫者對實際對話的引用，不偽裝為宿主event ID；同Agent多次工作仍須依原call／完成先後關聯，不能把舊final當新結果。MESSAGE、accepted／running、報告文字或空followup本身都不是完成事件。

回收者將已整合completion_event_sha256留同TASK，下一次傳consumed_events（CLI為可重複的--consumed-native-event）拒絕重複；工具無跨呼叫隱藏registry，不認證呼叫者來源。原生完成不是主Agent自動採納，仍記交付檢查及採納／修正／拒絕理由。舊無native_call的receipt保持相容讀取但標LEGACY_UNBOUND、completion_verified=false，不升格為本次原生驗證；不重寫歷史證據。

## 唯一工作分類、治理優先級與主Agent建議

[AI_RUNTIME_LEVELS](AI_RUNTIME_LEVELS.json)是唯一映射；每工作明示一個work_class，kind只選Skills。L4為已定位且一般方法不足的深入技術debug，L5為模糊方向／新設計／衝突證據或重大取捨，兩者各記具體理由，不當能力直線排名。一次性debug／升級只限該子工作，結束回原配置；主Agent預設不變。混合責任先按可驗收邊界拆；無法拆依主要未解風險選一個class並說明。

治理每工作包附fix_priority（必修／順手修／暫不修）、fix_reason及governance_impact，與class/profile分列；依規則影響而非副檔名。format僅字面定位／整理與無語意變更，local為已核准一般局部落實，boundary含INPUT／狀態／授權／寫入及外派相容性；其餘對應見runtime policy。必修錯字可L1；AGENTS中的授權變更不能叫格式L1。暫不修只留理由，不啟動工作。

主Agent保持既有default L3／上級指定，不因child升級而調高整輪。每次準備派工以recommended_main_work_class、child work_class及原因為意圖；recommended_main_profile/model/effort是同一映射解析產物與快照；用--main-work-class／--main-reason，依主Agent親自負責的判斷選，不機械取子項最高。子target獨立；這不是主Agent熱切，requested與observed仍分開。舊receipt／profile保留原model/effort語意，相容讀取不暗轉新配置；legacy profiles不作常態自動eligible。新工作缺／衝突class即拒絕，不按research/code默認High；--deep只可和明示L4及理由共用。

L1～L5沿現行映射授權自動，L6為封印級別。要用L6，Codex先提出具體問題、已試方案及不足、預期交付、可得產品成本資訊，由user明示同意本次task/subtask/scope及當時解析的mapping digest、profile/model/effort，再由宿主在該範圍執行；映射改變後不繼承成新配置授權；工具保持automatic=false，沒有永久解封flag，Jev／override／helper或別次同意不能擴權。目前L5明確採SOL_MAX（Sol max），依具體工作理由可自動請求；其餘legacy／Pro項維持受限。L1 Luna medium、L2 Terra medium、L3 Sol high、L4 Sol xhigh的精確值只由單一映射解析；既有已接受快照不熱切換，宿主工具列出可選模型也不代表已啟動或已觀測。

復用須閒置／完成、前作已保存且上下文適用，核當時映射身份與完整requested_configuration（profile/model/reasoning）對得上；同L或profile字面不能補出未知配置。不同配置只能記requires_host_reconfiguration或new_agent_required，沒有宿主更配能力就不冒充。有效agent config優先序無宿主證據仍UNKNOWN；requested配置匹配不等於effective已認證。Agent數按可獨立驗收工作與宿主能力決定，不設固定第二審批或核對者硬上限；同級小工作批次、最小背景，不讓全history逐人fork。根／child的輸入（含重讀與可驗cache）、輸出／推理、回收／重試、牆鐘與產品費率／訂閱credit分開估計；缺數字記UNKNOWN，不拿API價當訂閱實付或虛稱省X%。

## 一批規劃與映射快照

同批已定義工作一次分類，同級零碎工作合成包；不為每個grep／檔案／小步驟重新問模型或Jev。只有工作性質改變、證據支持升降級或新任務採新映射才重分類並記原因，已發布INPUT保持原文。

`resolve_runtime_plan(task_id, levels, previous=...)`在同TASK保存一份runtime_snapshot／mapping_digest、各L解析結果及plan_digest；同task／同指紋／同級別批次可復用。新派工預設用現行單一來源，改映射使舊解析失效；route／prepare拒跨task或過期解析。這是task-local資料，不建全程序永久cache／服務；Python多讀JSON不是LLM Token節省證據。

接受快照續作由原Writer明示原task及accepted_mapping_digest，route沿原runtime_plan解析，不讀新映射改寫既有請求。CLI可用--runtime-plan及--accepted-mapping-digest接既有--subtask-spec；這兩個欄位只釘住版本，不是任務授權或L6解封。方法內需重新分類，沿原接受的runtime_snapshot產生同task新批次並記原因，保留原接受plan再具名保存新批次；另授權的新映射工作重新解析，原TASK／receipt／accepted INPUT原位保留。校驗碼只驗內容／關聯，不認證宿主或user同意。

主Agent當前配置與existing_agent的requested_configuration保留原解析快照；不能從最新L級重解舊agent。新舊指紋不同時核完整配置是否仍相符；配置已變而宿主不能更配就依原規範記限制，不冒充effective已更換。profile-only未知配置且無獨立並行條件時記blocked_current_configuration_unknown。配置差異仍觸發OR，有前置依賴先等待，單Writer／唯一計算者保持。

## Jev：runtime advisory與研究選優分開

[AI_RUNTIME_LEVELS](AI_RUNTIME_LEVELS.json)管模型下限／受限profile，[SKILL_ROUTING_POLICY](SKILL_ROUTING_POLICY.json)管Skills／可選Jev。Jev只從eligible runtime給可拒絕建議；已分類工作只有一個合法預設，所以通常UNIQUE_ROUTE略過且不讀憑證，不為展示重造多選項。不判斷agent數、可拆性、權限或主Agent模型熱切換。明示profile保留覆寫語意；普通read/status、唯一選項、既有精確結果略過。真正多eligible且有選路需求才可由正常入口最多一次、15秒、不重試；缺key／失敗保留原因並確定性fallback，不為展示重測。

key只由真正Jev呼叫時依既有loader從程序環境或gitignored本機設定唯讀載入，值留Adapter私有記憶體；普通guard／route／狀態不讀憑證檔。CI缺本機設定正常fallback，不購買、不放CI secrets，不輸出key/raw／完整帳戶。

`tools/dispatch.py`普通模式仍只列選路；新主task尚無published INPUT／TASK時才用原prepare參數。已發布task接續原TASK，外派子任務用同TASK packet，工具不啟動agent。能力矩陣分列確定性route、Jev API、外派決策、原生啟動、回收整合、實際模型觀測，分別以PASS／合成／UNKNOWN／BLOCKED交付。

## 情境分類與故障接續


使用目前可驗證的情境列判斷待做動作；每列記 id、scope.project/paths、allowedActions、actors、guards、evidence、rollback、escalation，沿用同 TASK，不另建 registry。分類僅為 PREAUTHORIZED（現有授權內低風險唯讀）、PREAUTHORIZED_WITH_GUARDS（原範圍可回復修復，須滿足逐項 guard）、RESERVED_USER_DECISION（超出 scope、權限、憑證／安全設定或服務重啟）。分類與 Skills 不新增 TASK、publisher 或宿主權限；缺情境證據只停止該動作並交接，其他獨立已授權工作繼續。

| id／scope／actor | actions／class | guards／evidence | rollback／escalation |
|---|---|---|---|
| inspect-reference；002／本 task 原 receipt；原已認證 Project Agent | 修正唯一錯誤 reference 後唯讀 status 一次；PREAUTHORIZED_WITH_GUARDS | 同 Agent/project、目前 invocation 有效；唯一可證原 request/thread 與原 receipt，不修改 payload 或跨 Agent/project | 保存原 reference／查詢結果；非唯一則不修正，交既有 ClawCommander／必要時使用者 |
| receipt-conflict；002／本 task 原 receipt；原已認證 Project Agent | 唯讀比對 requestId/payload、保存衝突；PREAUTHORIZED | 原 receipt 與本次輸入均可在 own scope 讀取；保留原值與判定證據 | 原 receipt 不變；交 Project Agent 診斷及既有 ClawCommander 協調，不覆寫或換 ID 繞過 |
| formal-publication；002／CENTRAL/CODEX_INPUT.md、CENTRAL/CODEX_JOB_STATE.md、RESULTS/<task>/TASK.md；Project Agent 診斷、既有 publisher 寫入 | 未發布診斷 PREAUTHORIZED；原已授權發布修復 PREAUTHORIZED_WITH_GUARDS | writer 已停止及現行 DISPATCH_CONTRACT 成立；記錄 before blob／缺檔／未受理證據；publisher 原 scope/grant 仍有效，修復後重驗 authority/admission | 未寫入維持原狀；已發布沿既有契約保存真實回執；缺 publisher 權限交既有 ClawCommander／使用者 |
| desktop-bridge；002／本 task 原 receipt 與固定已授權 host endpoints；原 Agent 診斷、既有宿主維護者修復 | 端點與 receipt 唯讀診斷 PREAUTHORIZED；憑證／存取設定／Gateway restart RESERVED_USER_DECISION | Desktop unavailable 與 actor denial 分別留證；僅用真實 actor、原 bridge；修復後先驗原 receipt status | 保留故障與修復回執；需 restart 或授權變更先列理由交使用者，不以新 actor/client 繞過 |

Project Agent 負責診斷與原範圍修復；交接列原因、已試方法、可查證據、精確缺口及最小解法。既有 ClawCommander 負責協調，超出權限的決策交使用者；不新增 supervisor、writer 或進度帳。原 task 已 COMPLETE／terminal 不重跑；下一個主線增量依原GO與已發布範圍判斷，不從COMPLETE推導無限授權；accepted/already_running 只觀察，unknown 或拒絕不重送。僅可證先前未受理且目前原授權有效時，沿既有 once/native receipt 路徑處理。

同 task／logical step／cause 的嘗試保留原 ledger，首次加 retry 共三次；request、session、model 或 plan 改名不歸零。reset 須由既有上層以原因已排除或可驗證的新方法背書並保留歷史；權限／資料／斷線缺口不藉模型升級解決，reset 不解封 unknown、terminal 或被拒絕的工作。

## 研究證據 Gate 與跨市場派工（不新設關卡）

依 [PROJECT_DATA_TRUST_POLICY](../DATA/PROJECT_DATA_TRUST_POLICY.md) 三級驗收。派工前先將缺口標為「只影響某候選／某正式 KPI／某紙上成交」或「確實違法、前視、關鍵資料不可信」，不得將局部來源不齊、歷史公司權益未全補、CI 未跑等直接當成整個研究停止。只讓受影響的成果保持 CANDIDATE／UNVERIFIED／BLOCKED_SCOPE，其他已授權工作可自主推進。新 Champion/FREEZE/LIVE 仍按既有正式授權與必要驗收，不暗降標準。

每批研究先核已存成果與錯誤根因、材料性（實際曝險／NAV／策略排序敏感度），只對明確有影響的差異派工；同一 Writer、同級合包、現存 Agent 優先、回執獨立驗。跨 Repo 只分享治理觀念，002 的 GIM 與研究權威仍由本專案管理。既有已接受 INPUT/TASK、原 runtime snapshot、舊失敗與已停工狀態不追溯改寫。

## Job 4.5 to Job 5

The Coordinator prepares the review package and immutable first Job 5 research
INPUT. `transaction transition` requires a completed Job 4.5 and a stopped,
COMPLETE predecessor TASK. Obtain the user's exact direct command in the native
Coordinator conversation after review:

```text
transition JOB4_5 JOB5 <main SHA> <current INPUT blob> <current STATE blob> <next INPUT blob> <next Writer UUID> <absolute checkout>
```

Pass the SHA-256 of that UTF-8 command as `--authority sha256:<digest>`. Supply
`--input`, `--writer`, `--checkout`, the three current Git expectations and
the live native call binding (`--native-task` is the next task ID). The transaction
writes the two Job owners and the first Job 5 INPUT, STATE and TASK together.
It validates the composed authority and the 2026 seal. Ordinary publish and
source retain their Job and protected-path gates. A changed proposal or remote
identity requires a fresh decision. The next Writer uses ordinary admission. The checkout in the signed-off
transition identifies the reviewed proposal and is not a future admission gate.

## Job 5 to Job 6

Use the same Coordinator approval and atomic transition transaction. Its
predecessor must be a stopped, COMPLETE native Job 5 TASK. The Job owners must
record Job 5 as COMPLETE with `job5_complete: true`. The TASK and stage each
have a separate completion record.

The Job pointer's `terminal_manifest` and the authorization owner's
`job5_completion_evidence` must name the same committed manifest. The pointer's
`terminal_evidence` names the stage report. The manifest binds the stage
`task_id`, `mainline_job`, `status`, `authorized_input_blob`, `base_commit`,
`executor_thread_id` and `terminal_evidence` to the stopped stage TASK. It
records `job_complete: true`, `uses_2026_outcomes: false`, the
`jev_review_receipt` path and `completion_review` evidence for the existing
supervisor Job gate. The report, manifest and invoked terminal Jev receipt must
be in the accepted stage scope, in the exact CI-verified stage source and
byte-identical on current main. The transaction checks the stopped TASK source
and its exact recorded CI and reassesses the archived Job 5 evidence under the
existing stage gate.

After those prerequisites are satisfied, the Coordinator obtains this exact
direct user command, with the preceding TASK's Writer and the reviewed
checkout:

```text
transition JOB5 JOB6 <main SHA> <current INPUT blob> <current STATE blob> <next INPUT blob> <same Writer UUID> <absolute checkout>
```

Use the same `--authority sha256:<digest>` and native call binding. The one
non-force update writes both owners, the fixed Job 6 INPUT, STATE and first
TASK. Job 6 starts with ordinary admission. The 2026 seal and the source and
ordinary publication gates remain in force.

## 歷史證據

已封存工單與帶 `execution_checkout` 的受控交易保留原驗證。新單的受理不使用該欄位；`native-probe` 回 `WRITER_MATCH` 只代表 Writer 身分符合。受控 Job 轉段沿前述專用證據與寫入範圍。舊 ACK 與 cutover 查閱
`git show c844c9acf75af55798b3a3138d73467b7ed69e20:CENTRAL/DISPATCH_CONTRACT.md`。
