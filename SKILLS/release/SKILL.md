---
name: release
description: Use when packaging, freezing or publishing an authorized version or delivery; preserve old identities and verify the actual artifact.
---

# Release

1. 讀 TASK 授權範圍，確認交付、必要檢查與未驗限制已明列。
2. 新策略版本另存規則與輸入身分；凍結後不改舊 bytes，LATEST_MODEL 保持 002 模組版本組成及各自採用狀態。
3. 只對 002 提交／發布，不攜金鑰、原始行情、本機路徑或快取。
4. 核實際 commit／遠端／適用 CI，保存一次發布紀錄；API 不可用時如實說明驗證範圍。

完成：已授權交付可取得、版本一致，研究／工具認證界線清楚；Job、Freeze、LIVE 各依 002 授權。

002 的研究、模型及資料專屬要求依 [SPEC](../../CENTRAL/SPEC.md)、[Roadmap](../../CENTRAL/ROADMAP.md)、[模型架構](../../MODEL/ARCHITECTURE.md)及[資料可信度](../../DATA/PROJECT_DATA_TRUST_POLICY.md)。[原程序](https://github.com/WCDAI-0319/002_TW_Stock/blob/46f81bb6ceacd566afe91df58afd41fbdc1c38f5/SKILLS/release/SKILL.md)供既有研究紀錄與專屬檢查查閱。

002 的 MODEL 權威保留既有歷史 Freeze 和完整模組快照。只有對應使用者決策及適用驗證具備時才採納或發布定版。
