task_id: JOB5-NET-SWITCH-EDGE-20261120
mainline_job: JOB5
task_kind: research
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261120-dispatch-three-research
scope_paths: CODE/job5/net_switch_edge_research.py, tests/test_net_switch_edge_research.py, RESULTS/JOB5-NET-SWITCH-EDGE-20261120/REPORT.md, RESULTS/JOB5-NET-SWITCH-EDGE-20261120/EVIDENCE
expected_deliverable: 交付 2017–2025 連續同帳、V5 與換股成本／排序對照及淨換股優勢試驗，附 CAGR、費後逐筆勝率、終值倍率、最大回撤、換手、成本、曝險與逐年差額，以及保留或淘汰證據。
roadmap_alignment: Job 5／J5.2 連續完整帳成本與進場品質，直接檢驗前案揭露的換手成本能否透過有正淨優勢的換股改善，對照 CAGR >50% 與費後勝率 ≥60%；沿用既有 0050 基準，不進 Job 6。

# Job 5｜淨換股優勢

研究問題是「今天留著原持倉，還是值得付兩筆交易成本換股」。固定 V5 的 G、目標曝險、強制退出、排序母體、連續帳、單邊 35 bps 與 T+2，重用既有 0050 帳和相關已驗證成果。區分新現金進場、正常補位和賣一買一的換股，保留強制退出。前次單一殘差排序／量門檻的負結果留作證據，不再跑同樣的門檻掃描。前案 [換手與基準差距歸因](../JOB5-V5-BENCHMARK-GAP-ATTRIBUTION-20261120/REPORT.md)。

先在 2017–2021 定義且凍結一個可解釋的淨優勢估計：以當時盤前可得訊號與可用買力，按同一持有期／金額衡量持有現股與換入新股的預期報酬差，扣增量賣出與買入費用並保留未成交與交割影響。用因果、可重播的原排序對照，依當期目標曝險與預先凍結的預期換手配額匹配，列事後實現差；禁止用全期結果反配。2022–2025 為已知歷史的鎖定檢驗。對照 V5、同曝險／換手的原排序、淨優勢策略；若可公允復用先前最佳組合亦併列，成本單項消融可在同單釐清。2020 贏家保留和 2022 防禦分開檢查。

直接做到 2017–2025 連續帳、分期和逐年比較、費稅／成交／買力核帳、CAGR、已完整平倉費後勝率及樣本數、終值、最大回撤、訂單與實現換手、總曝險和現金。報告淨優勢相對換手對照是否有獨立貢獻及與雙目標的差距。可復原錯誤及負結果照做完；受阻僅隔離影響，保留前案策略。原 C13 先同步、受理固定 INPUT，沿同 TASK 完成來源 SHA、測試、對應 CI、真實模型與停止回執。2026 封存，不調整正式環境。
