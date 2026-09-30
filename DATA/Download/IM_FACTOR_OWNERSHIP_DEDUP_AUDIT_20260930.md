# TW_Stock｜I／M 因子歸屬、同源加權與加碼路徑稽核

日期：2026-09-30
audit_id: IM_FACTOR_OWNERSHIP_DEDUP_AUDIT_20260930
scope: SCORE_LINEAGE_AND_ADD_PATH_AUDIT_ONLY
audit_status: SOURCE_REVIEW_AND_ALGEBRA_CHECK_COMPLETE
implementation_status: NOT_IMPLEMENTED
canonical_owner_sync: PENDING
source_main_commit: c87a71af9b955f1a5f62422f56062c540e8f1207
control_pair_action: NONE
2026_outcomes_used: false

## 一、使用者定義與本次範圍

使用者明確定義：
- I＝資訊面：消息、事件、新資訊及其可信度、時效性。
- M＝Momentum：基本面＋動能。營收／獲利／財務品質與趨勢／相對強弱／價量／點火都屬 M 的不同子項。
- 可以有其他決策層，但不得把同一份資訊改名後反覆加分。
- 本次只釐清現行公式、歸屬與重複使用；不移除倍率、不修改訊號／Exit、不改寫回測結果、不重派工。

本文件是可供後續同步的分析 ingress，不是已修改的 MODEL／SPEC／ACTIVE_JOB_CONTRACT。
上述語義取代先前分析中「M 不含技術動能」或「營收確認就代表完整資訊面 I」的解釋；歷史程式欄位保留原名供追溯。

## 二、現行分數的完整展開

核對路徑：DSM main → priority_scores(select, I_X_TIER, DIMINISHING_050_025)；
select 來自 V3 的 RET20_GREEN＋MIDDLE130，再要求 ret20_percentile ≥0.75。[S1–S7]

令 p 為訊號時點 ret20_percentile，t 為 tier：
- B＝營收基礎倍率：confirmed 1.4；available-but-unconfirmed 0.5；missing 1。
- R(p)＝1＋(p−0.5)。
- A(t)＝Allocation-034 類別權重。
- D(t)＝RADAR 0.5，其他 1。
- H(p,G)＝GREEN 時 ((1＋1.5(p−0.5))/(1＋(p−0.5)))^1.2，其他 1。
- C＝第二次營收倍率：confirmed 1.25；available-but-unconfirmed 0.75；missing 1。
- T(t)＝HIGH_PRECISION 1.25、CORE 1、RADAR 0.75。
- U＝符合營收確認的同 lane 重複點火，首次重複 1.5、之後 1.25；其他 1。

現行來源公式：

    legacy_score = (B × R(p) × A(t))^1.3 × D(t) × H(p,G) × C × T(t) × U

重要：make_scores 會重新由基本欄位建立 score，不能把傳入資料的舊 m_score 再算一次。
各層明確相乘不代表程式意外執行了兩次；問題是同源權重的語義、所有權與總影響必須透明。

### 可核對的同源總倍率

| 同一營收狀態 | B^1.3 × C |
|---|---:|
| 已確認 | 1.935871 |
| 有資料但未確認 | 0.304595 |
| 無資料 | 1.000000 |

其他因素相同且不加 repeat 時，已確認／有資料未確認的分數比約 6.355565。
這是來源公式的代數結果，不是報酬倍數，也不是建議移除其中某一倍率。
「無資料＝1」高於「已知未確認＝0.304595」是目前缺值政策；是否合意需要獨立檢查，不應把缺資料當額外利多。

## 三、因子歸屬與重複使用分類

| 因素 | 現在使用位置 | 正確歸屬／角色 | 稽核結論 |
|---|---|---|---|
| positive_yoy＋accelerating_yoy／營收確認 | information_i 基礎倍率、capital priority 第二倍率、repeat 資格、持有證明 | M 基本面；持有／加碼可用作 guard | 確認同源多次加權，應列成同一因子的有效函數，不稱多份資訊 |
| ret20_percentile | 基礎動能、Select075、GREEN tilt | M 動能；Select 是資格過濾 | 有門檻與非線性再加權，不能把每處都說成独立 alpha；也不能把合法 gate 一律刪除 |
| tier_identity | Allocation-034、RADAR 折扣、native tier 倍率 | 動能／訊號分類與策略配置 prior | 相同分類來源疊加，應合併展示有效 prior，檢驗而非盲目刪除 |
| score^1.3 | MIDDLE 集中化 | 排名／配置變換，不是新證據 | 單獨對正分數為單調變換；會改變權重比與後續倍率的作用，不應冒充額外 I/M 因子 |
| 新的同 lane 重複點火 | U、positive-repeat、STRONG／持有判斷 | M 動能更新及 M 基本面×動能交互 | 新事件可能有增量資訊；需事件 identity／時間戳，不能天天重播同一筆加成 |
| G | 總曝險、GREEN tilt、G×DSM policy | 市場風險與條件化策略 | GREEN tilt 是既有 G-conditioned M；不是一個新資訊來源，也不是無條件把 G 再乘入排名 |
| 新聞／事件增量 | 本次追到的 scored chain 未見獨立輸入 | I 資訊面 | 未見不等於全 repo 不存在；不可把營收旗標改名後宣稱 I 已完整建成 |
| allocation_power／target normalization | 最終目標資金 | Sizing／配置 | 和品質分數分離記錄；不因多一層配置就聲稱多一份訊號 |
| Exit／replacement／Action10 | 篩除、換股、排單 | 決策與執行約束 | 可引用 I/M 證據但不是重新加分；Action10 管全部人工操作，不限制持倉檔數 |

D72、ADDON 與双池候選生成仍沿用前一分析包的待核對事項；本次沒有重新驗證它們，也沒有把它們改成新 I/M 因子。

## 四、加碼路徑：有機制，但必須分出原因

S6 的 TARGET_INCREASE 支援 prior_quantity＋added_quantity，並更新平均成本：
不是只有新進場；current_before>0 的正向增持可識別既有持股加碼。

但目前事件沒有完整的互斥加碼原因：
- 新的強訊號／I 或 M 新證據所促成的增持。
- G 容量恢復／釋出現金後補足既有目標。
- 其他股票變動導致的相對權重再平衡。
- 初次進場。

repeat_priority_bonus 是相對 score 提升，不是保證買入 50%／25% 股數。
K1 用滿 G 容量時，分數提高也不會創造現金。
本次核對程式存在與欄位可用性，沒有讀取全量事件重算各原因次數，不宣稱哪種加碼已帶来獨立報酬增益。

建議後續 audit 欄位：
event_id、evidence_id、observed_at、effective_at、code、current_before、
raw_I、M_fundamental、M_momentum、legacy_score、target_before、target_after、
reason_tags、primary_reason、actual_notional。
多因共存可有多個 reason_tags；若要分配績效，必須用匹配對照，不能僅靠主原因標籤作因果結論。

## 五、修正次序：先解釋得清楚，再決定改行為

### A. 語義／血緣對帳（本次完成）
保留原程式名作 legacy 欄位，把 I／M 語義、每個原始 evidence 與加權位置列清。
未在 canonical owners 同步前，不可宣稱 MODEL 定義已變更。

### B. 等價整理（尚未實作）
把同源因子整理成可解釋的有效函數，保留原行為：

    fundamentals_effective = B^1.3 × C
    momentum_effective = R(p)^1.3 × H(p,G)
    strategy_prior_effective = A(t)^1.3 × D(t) × T(t)
    repeat_interaction = U

四者乘積代數上等於 legacy_score。此處把同源權重合併展示，不表示刪除舊權重。
可將屬於基本面／動能的效應納入清楚的 M 子項；strategy prior／Sizing 要明示，不假稱新增市場證據。
若該條路徑尚無獨立 I 輸入，I=1 僅能用於重現舊分數的中性占位，並標示資訊面未接入；不是自行替整個專案決定 I 永久中性。

等價重構必須核對分數、排序／tie-break、資格、目標權重、訂單、現金與 NAV；
浮點乘法次序會改變最後幾位，臨界值及同分排序須保持舊語義。不能只證明公式等價就聲稱回測位元組相同。

### C. 真正去重／權重簡化（尚未授權執行回測）
先查 retained evidence，保留現行版作對照。分別檢查：
1. 營收單一有效函數 vs 現行多位置加權。
2. tier prior 合併／減法，而非把三個來源當三份獨立證據。
3. ret20 的入場 gate、強度曲線與 G-conditioned tilt 的匹配交互。
4. repeat 新證據 vs 僅補目標／再平衡；檢查是否重複加成。
每次只補受影響格與依賴，不重跑已關閉 generic research。
品質是否更好，只能看同成本、同資金與同守衛的匹配回測，不能由「更簡單」直接推定。

## 六、驗證與限制

本次執行的是代數核對，不是 repo regression suite 或 full NAV replay：
- 4 個 p 值（0.75／0.80／0.90／1.00）
- 3 種營收狀態
- 5 種 tier
- GREEN／非 GREEN
- 無重複／首次重複／後續重複
共 360 組分步公式與合併公式比較；最大相對誤差 5.644459488780941e-16，容差 1e-12。

未修改任何 multiplier、程式、主訊號、Exit、持倉或回測結果。
未執行 preflight，未取得 RUNNING lock，未重設 READY，未宣稱 Jev 已呼叫。
未做經濟去重 A/B；未證明收益改善；不 Freeze、不採用新 baseline、不讀 2026。
分析採單線；後續沿用既有排名／資金智慧體，由 coordinator 統整，不為因子各自新建 agent。

## 七、固定版本來源

所有來源固定於 WCDAI-0319/002_TW_Stock@c87a71af9b955f1a5f62422f56062c540e8f1207。

- [S1] `CODE/research/run_job4_im_addreduce_lifecycle.py`；blob `932b9154f8fc31b9cfd8695f3b88d2d7e4f3a686`；核對 `build_im_scores, ALLOCATION_034_WEIGHTS`。

- [S2] `CODE/research/run_job3_loser_dilution_three_stage.py`；blob `25fb5f2ebd088663c1f5b5dc5508c44ab1e26f89`；核對 `make_scores`。

- [S3] `CODE/research/run_job3_general_solution_gxm.py`；blob `04905d6d79efe49f62fb80d65b6da07c8649eb45`；核對 `concentration_scores`。

- [S4] `CODE/research/run_job4_baseline_v2_salvage.py`；blob `a26c4467f1abbc5855e3f3aaeee2b507d38a0bb6`；核對 `transformed`。

- [S5] `CODE/research/run_job4_capital_priority.py`；blob `1eb103b1827c5e5dfc01b94898535def30277f50`；核對 `load_carrier, priority_scores`。

- [S6] `CODE/research/run_job4_target_weight_portfolio.py`；blob `f5d42f20c0c419209f690b26a2603044f7ef037c`；核對 `compress_daily_admissions, dynamic_slot_transition, replay_year_target_weight`。

- [S7] `CODE/research/run_job45_dynamic_state_machine.py`；blob `b58162ac8fd12e67680a597e95c7527ae9cef234`；核對 `main`。

後續 executor 只需讀本文件及上述 exact symbols，不必重掃 Run1／全 repo。
