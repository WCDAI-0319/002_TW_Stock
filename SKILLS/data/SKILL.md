---
name: data
description: Use for input inventory, date/code alignment, point-in-time availability, calendars or incremental data updates.
---

# Data

1. 讀 DATA_CATALOG、SOURCE_MANIFEST 及 PROJECT_DATA_TRUST_POLICY；先用既有資料。
2. 按修改範圍核日期／股號／targets、可取得時間、來源 hash 及交割尾端日曆。
3. 新輸入／衍生檔寫 DATA/local 或任務指定新位置；舊來源遞迴唯讀，不能以新快照回填過去。
4. 更新實際截止、缺口與身份，報告揭露代理假設；不為逐筆／排隊資料中斷已授權研究。

完成：輸入可定位、PIT 使用方式與缺口明确，新增檔未覆寫原資料。

002 的研究、模型及資料專屬要求依 [SPEC](../../CENTRAL/SPEC.md)、[Roadmap](../../CENTRAL/ROADMAP.md)、[模型架構](../../MODEL/ARCHITECTURE.md)及[資料可信度](../../DATA/PROJECT_DATA_TRUST_POLICY.md)。[原程序](https://github.com/WCDAI-0319/002_TW_Stock/blob/46f81bb6ceacd566afe91df58afd41fbdc1c38f5/SKILLS/data/SKILL.md)供既有研究紀錄與專屬檢查查閱。
