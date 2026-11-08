---
name: validation
description: Use after changes to decision timing, execution, cash, settlements, tickets or input identity; validate only affected behavior with evidence.
---

# Validation

1. 讀 TASK 的改動／必要檢查與對应規則，核影響範圍。
2. 資金／交割驗應收應付與預留；盤前時序驗可用資訊；票數驗實際提交；NAV 驗成本／公司行動／缺價處理。
3. 新程式行為用有意義的合成案例；已有完整回放 receipt 可復用，文件修改不觸發全研究重跑。
4. 報告實際通過、失敗、略過及原因；重播檢查與策略績效分開，研究結果不能當實盤認證。

完成：任務必要行為有對應證據，未驗部分明列；修改者修正實際缺陷後核對結果。

002 的研究、模型及資料專屬要求依 [SPEC](../../CENTRAL/SPEC.md)、[Roadmap](../../CENTRAL/ROADMAP.md)、[模型架構](../../MODEL/ARCHITECTURE.md)及[資料可信度](../../DATA/PROJECT_DATA_TRUST_POLICY.md)。[原程序](https://github.com/WCDAI-0319/002_TW_Stock/blob/46f81bb6ceacd566afe91df58afd41fbdc1c38f5/SKILLS/validation/SKILL.md)供既有研究紀錄與專屬檢查查閱。

002 模型檢查依變更選用既有的版本、生命週期、引用與模組依賴稽核。候選定義、採用、定版、前身、有效依賴和交易證據分開核對。涉及 G、PIT、Job 5 操作或 2026 時，逐項驗對應研究權威與受影響行為。
