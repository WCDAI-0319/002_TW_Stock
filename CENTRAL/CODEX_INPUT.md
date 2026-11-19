task_id: JOB5-BALANCED-CAGR50-WIN60-20261119
mainline_job: JOB5
task_kind: research
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261119-balanced-strategy-cagr-gt50-win-ge60-dispatch
scope_paths: CODE/job5/balanced_strategy_frontier.py, tests/test_balanced_strategy_frontier.py, RESULTS/JOB5-BALANCED-CAGR50-WIN60-20261119/REPORT.md, RESULTS/JOB5-BALANCED-CAGR50-WIN60-20261119/EVIDENCE
expected_deliverable: A reproducible comparison of the V5 baseline, its two-session routine cooldown, and material independent balanced-strategy candidates on matched 2017-2025 cost-adjusted accounts, including whether one candidate simultaneously meets CAGR >50% and verified net closed-holding win rate >=60%.
roadmap_alignment: Active Job5 J5.0 common controls and J5.1 architecture evidence. Reuse the completed V5 35 bps 2,194-session paired replay; isolate the known routine cooldown effect, then use trade-diagnostic evidence to test a different control or entry architecture on the same account. Complete this Job5 acceptance component with the performance frontier and the exact gap or verified qualification. No Job transition.

# Job5 | 中庸策略同帳比較

2026-11-19 使用者指示以 CAGR 嚴格大於 50%、費後完整持倉勝率至少 60% 為共同目標。依更新後 SPEC 與 ROADMAP；此單沿原 C_TWStock_13（01a1b917-f969-71b0-b767-72d2cc294418）單線執行。前案 JOB5-J50-NATIVE-V5-T2-MATERIAL-RECONCILIATION-20261110 已 COMPLETE，來源 355ffd37849e4289a055fa1d101eed9c61e7e839，CI 42813626628；保持前案資料、歷史 G 及原結果。

1. 固定同一 2017–2025、NT$1,000,000 連續帳戶，固定可重現的 G、資料時鐘、帳務、成交容量、買力、交割建模、單邊 35 bps 與主要比較口徑。用已驗 2,194 日 V5 原版結果作錨點，列位於同一摩擦口徑的差異。復用低成本過渡版以證明兩交易日一般調倉冷卻的精確行為，再作同一 35 bps 對照。強制退場與 G 訊號、原版基準／原有帳戶不得變動。0050 Total Return 和 held250 只用既有可比證據，缺正式同帳比較時一併完成可重現的部分並標明仍不明的部分。
2. 冷卻的歷史低成本差異很小，並非本單主要假說。先重用已存 J5.1／J5.2 N/P/G 與交易週期輸家證據，找可在下單前判別的低品質交易來源，預先限定 1–2 個有新證據的通用機制，例如以流動性與弱市有效風險縮減造成的損失分層，測一項「少做低期望值新倉」與一項「保留贏家但抑制反覆加倉」的交叉對照。先核復用和前視風險，只有有辨識度才跑交互，不用縮小分母或逐年補規則取巧；固定順序訓練／驗證切分、成本敏感與可信樣本。適用時沿既有研究路徑把高勝率結果和成交容量／曝險配對。
3. 交前緣表、費後 CAGR、期末倍率、MDD、每年對 0050、勝率下限／上限及 wins/completed/unknown、未平倉、單持倉中位數、Top 贏家依賴、換手及曝險。一次由零持有到完全平倉，含部分成交、費用與已驗公司權益，平手列分母，會影響正負的未明權益留未知。標明兩項門檻是否同一帳戶同時過關，除 SPEC 正式門檻外用回撤及穩健性決定取捨；若只有單項或未達，交最佳可覆核折衷及精確差距。2026 封存，無 Freeze、Champion、LIVE、付費或交易。
