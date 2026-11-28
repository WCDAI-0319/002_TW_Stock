task_id: JOB5-GIM-RECOVERY-SIGNAL-AAA-PK-20261129
mainline_job: JOB5
task_kind: research
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261129-dispatch-002-recovery-signal-performance-comparison
scope_paths: CODE/tw_g/job5_aaa_recovery_signal.py, tests/test_job5_aaa_recovery_signal.py, RESULTS/JOB5-GIM-RECOVERY-SIGNAL-AAA-PK-20261129/REPORT.md, RESULTS/JOB5-GIM-RECOVERY-SIGNAL-AAA-PK-20261129/EVIDENCE
expected_deliverable: 交 002 原 GIM 回補、AAA 單獨替代與 AAA 提前且 R2 後備的同帳績效及逐事件差異，完成 J5.2 對恢復延遲、錯失上漲、假回補代價與 G 防禦的可核結論。若有效期間無訊號或資料不可用，仍交確切覆蓋、逐日決策差及可重現的無增量或不可判定結論。
roadmap_alignment: Job 5 J5.2 GIM 架構結論與 SPEC Crash And Recovery Objectives、G Definition Modification Gate。直接驗恢復觸發相對既有 GIM 的增量、資金效率和防禦取捨，分離加碼幅度與時點。既有 JOB5-GIM-ENTRY-EXIT-SWITCH-20261120 固定原 G，只比較股票選入與退出；本單交其未回答的市場層回補比較。

# 002｜GIM 恢復進場訊號績效比較

使用者授權原 C_TWStock_13 沿原 thread 執行。以 002 既有可重現 V5／GIM 錢包、實際原 Recovery Wave 2 及同條件 0050 對照為基準。用 2017–2025 連續帳及既有承接窗。起始額、台股來源、單邊 35 bps、T+2 買力、成本、權益、曝險限制、原交易時鐘與 Hard Red 優先順序各組相同。保留原撤退、I／M、持股與交易規則。復用可查的前案控制帳並核身份；若原 R2 所在引擎與目前原 G 版本不同，先明列具體版本和判定來源，不以不同引擎代理冒充控制。

- G0 固定原 002 恢復觸發。G1 在原可回補窗以 AAA 觸發替代 R2 的回補信號。G2 在同一窗採 AAA 或 R2 先到先回補。三組同一原回補比例及後續增減碼、同一硬風險否決。只有可得資料完整且真的改變決策時才重算差異；完全相同可查逐日狀態及目標等價後復用完整帳。無可得 AAA 資料留 UNKNOWN，不能當成立。G1 及 G2 均保留既有安全否決；只評估研究候選，無正式採用。
- 分享候選為 S&P 500 現貨指數收盤乘 AAA 殖利率百分數值再除以 4000，連續兩個交易日小於或等於 1。Moody's DAAA 為可核代理，和 ICE AAA effective yield 各分列。先核資料授權、當期公告版本與美股收盤／殖利率可得時間對台股下一可成交時點，按台北／美東與休市對齊。合法可得時做原 ICE 口徑與發布延遲敏感度。只允許外部公開市場資料作本單的宏觀輸入；不匯入 003／004 策略或績效。規則參數先固定，禁止硬插 2009、利用年份標籤或未公布資料。分享中的 2009 SPY 約 +19 點只寫作固定同額的案外診斷，2009 的美股案例與 002 台股正式期間分列。分享內的 65% 帳後續持股路徑未核；不得採為 002 既有比較值。證據連結 https://chatgpt.com/share/6b0b287b-32c8-83ee-bd0b-85f4065a2b69
- 交每一有效訊號與被否決事件、訊號至成交交易日、實際回補曝險、後續 20／40 交易日報酬、錯失漲幅、假回補和再次減碼定義及結果。全期及逐年／承接分報費後 NAV、CAGR、MDD／回復、換手／費用、曝險、已平倉勝率下限、同條件 0050、樣本危機及來源覆蓋。已證早退／晚進只對可重播路徑歸因。依 SPEC 給 G_DEFENSE_EQUIVALENT_OR_BETTER、G_DEFENSE_TRADEOFF_REQUIRES_USER、G_DEFENSE_INFERIOR_REJECT 或證據不足的有根據處置；若無實際生效或資料不夠，要量化哪些結論可排除。
- 一次滿倉、40 日保護期及 15% 容忍為不同機制，不進本工單的主比較，也不放寬原風險硬規則。全程零費用資料、無 2026 行情結果、無券商實單、無 Freeze／正式採用／Job 轉段。沿原工單驗證、成果 SHA、必要 CI、停寫和遠端讀回。
