---
name: backup
description: Use before changing unique local state that Git cannot restore, or when saving a durable executor handoff.
---

# Backup

1. 先判斷 Git／既有來源／結果 manifest 是否已可恢復；可恢復者保存指標，避免整樹複製。
2. 僅對唯一、無其他副本的本機狀態建立任務範圍內備份；不修改唯讀來源。
3. 核備份檔可讀與身分，指標記在 TASK；不要再寫完整研究敘事。

完成：必要狀態可恢復，路徑與身分明确；備份未成為第二套現行資料。

002 的研究、模型及資料專屬要求依 [SPEC](../../CENTRAL/SPEC.md)、[Roadmap](../../CENTRAL/ROADMAP.md)、[模型架構](../../MODEL/ARCHITECTURE.md)及[資料可信度](../../DATA/PROJECT_DATA_TRUST_POLICY.md)。[原程序](https://github.com/WCDAI-0319/002_TW_Stock/blob/46f81bb6ceacd566afe91df58afd41fbdc1c38f5/SKILLS/backup/SKILL.md)供既有研究紀錄與專屬檢查查閱。

002 若修訂牽涉 Git 無法恢復的唯一研究資料或凍結證據，先保留受影響原件與清單，實際驗雜湊與可還原性，再做已授權改動。
