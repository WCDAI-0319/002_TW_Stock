task_id: JOB5-WINRATE-LOSS-ATTRIBUTION-20261119
mainline_job: JOB5
task_kind: research
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261119-dispatch-all-next
scope_paths: CODE/job5/balanced_winrate_loss_attribution.py, tests/test_balanced_winrate_loss_attribution.py, RESULTS/JOB5-WINRATE-LOSS-ATTRIBUTION-20261119/REPORT.md, RESULTS/JOB5-WINRATE-LOSS-ATTRIBUTION-20261119/EVIDENCE
expected_deliverable: Reproducible full-holding loss attribution and one evidence-backed candidate or a documented no-candidate conclusion, with matched 35 bps replay, verification-period effects and the remaining gaps to both SPEC thresholds.
roadmap_alignment: Active Job5 J5.0 matched accounting and J5.1 architecture comparison. Determine whether V5's low win rate comes from entry selection, adverse sizing/holding or turnover using the verified account, and test an independent response only when the evidence supports it. No Job6 promotion or 2019-specific refit.

# Job5｜V5 完整持倉虧損歸因與可驗證的勝率改善

使用者 2026-11-19 已授權派工 all next。沿 C_TWStock_13 原 Writer 01a1b917-f969-71b0-b767-72d2cc294418。前案 JOB5-BALANCED-CAGR50-WIN60-20261119 已結案且停寫。固定前案成果 3680213409883c5024e7132a10c88ad8a143f039。

1. 沿前案 2017–2025、2,194 個交易日、100 萬元連續帳戶、單邊 35 bps、G、T+2、同一 0050 序列及既有成交假設，讀回 V5 T+2、確認贏家後加倉、複利最高合併版的已核持倉週期與逐筆檔；先停用已證拖累的兩日冷卻作主候選。三個快照各維持獨立，重建可核時序；不用 2019 單年調參。公司權益未明繼續留未知，不縮分母。
2. 以 2017–2021 建可事前觀察的歸因，固定 2022–2025 檢驗。交叉看首次准入的分數/流動性/市場、前幾日方向與持有狀態，以及加減碼/換手/退出導致的損益變化。同步核各組的樣本、曝險、勝率下限、單週期 P&L、贏家留存及按年集中度；把持有後才知道的因子限在診斷，任何入場規則只能使用下單前資料。層級有可重複的差異才挑一項新機制，例如針對可驗的反覆小額虧損來源調整入場或持倉，做同帳、同現金/曝險對照。工具既測同機制時優先重用，直接查另一層。
3. 在同一完整帳戶交 2017–2025 和後段結果、CAGR、MDD、完整持倉費後勝率上下限與樣本、期末倍率、2019／2024 相對 0050 缺口及拿掉最強年後的敏感度。檢查通用機制是否在後段也改善勝率，並保留獲利尾巴及正常防禦。如果無可支持的機制，交可證瓶頸、排除的假說和實際邊界。正式門檻仍是同帳 CAGR >50%、費後完整持倉勝率 ≥60%；2026 保持封存。本單限研究，不調整 SPEC、現行策略或對外帳戶。
