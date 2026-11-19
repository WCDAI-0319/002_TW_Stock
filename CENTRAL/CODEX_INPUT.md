task_id: JOB5-ENTRY-CONFIRMATION-LONGRUN-20261120
mainline_job: JOB5
task_kind: research
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261120-next-plan-continuous-research
scope_paths: CODE/job5/balanced_entry_confirmation_longrun.py, tests/test_balanced_entry_confirmation_longrun.py, RESULTS/JOB5-ENTRY-CONFIRMATION-LONGRUN-20261120/REPORT.md, RESULTS/JOB5-ENTRY-CONFIRMATION-LONGRUN-20261120/EVIDENCE
expected_deliverable: Complete matched V5 accounts for post-entry response and delayed or staged first entry, with same-timing controls, winner retention, robustness and the measured frontier against CAGR >50% and net full-holding win rate >=60% on the same account.
roadmap_alignment: Active Job5 J5.0 and J5.1. The closed loss attribution found 24.71% versus 60.25% conditional win rates after the third close. Test implementable decisions, capital reallocation and adverse entry prices, then deliver the full-account decision in this task.

# Job 5｜中庸策略的第三日訊號與分段進場

使用者於 2026-11-20（台北時間）明示三線接續長時研究。原 Writer C_TWStock_13，thread 01a1b917-f969-71b0-b767-72d2cc294418。前案 JOB5-WINRATE-LOSS-ATTRIBUTION-20261119 已結案停寫；成果 5eb37df20dfc71533a1b07856151b581d6c3db13；本次發布基準 12d28ebb256ca6083d7b22ea252c8ba3c6d2d346。

1. 沿用前案 2017-01-03 至 2025-12-31、2,194 個交易日、台幣 100 萬連續帳、單邊 35 bps、T+2、原 G 曝險與強制退出、同一 0050 與既有核帳。精確復用 V5、46.25% 複利合併版、低量與贏家確認等已驗對照。先核既有研究，同等規則與資料用既存結果。以 2017–2021 建規則，將規則與程式快照鎖定後套用 2022–2025。後段已有觀測，據實標記為歷史再檢；2026 保持封存。
2. 把「首買至第三個有效收盤」寫成當時可觀察的事件。先重現後段 437 筆未漲與 405 筆已漲的來源及定義，列第三日前退出、價格或公司權益未知、進場延遲與跨年度的分母。建立原訊號日的影子機會帳，納入未買及已退出的原始提案；同股反覆提案須有可重現的歸組。第三個收盤才得知的方向最早在下一個可執行時點成交。
3. 同一工單完成兩種經濟機制。第一種用 V5 原入場，在持有三個收盤仍未漲時執行一次事前固定的減倉，比對同額或同曝險的非選擇性減倉。第二種保留對原入選股的紙面觀察，依第三個收盤確認後再首次買進或分段建立部位，與同延遲／同資金投入但不看方向的可成交對照配對。試單仍從首筆起併入同一完整持倉。指定一個事前定義的縮放幅度與確認條件，記錄放棄的後來贏家、回補、優先順位、費用及買力占用。不能藉延後認列首買、切碎虧損或縮小分母提高勝率。
4. 若早期信號只省虧損卻同步砍掉大贏家，接著用開發期的入場量能或事前市場狀態做一個有機制支持的交互；若屬於等待上漲後才買造成的價格劣勢，改作早期小部位＋確認後加碼與同額基準。先從 2017–2021 決定交互／替代及其條件，凍結後才統一檢驗後段。既有勝者加碼、兩日冷卻及低量過濾直接復用，避免換名字重算；等價時選下一個有差異的機制。每臂保持完整帳。若風險曝險仍不同，報差額，限定因果結論。
5. 交全期與後段 CAGR、期末倍率、MDD、完整費後勝率上下限與確切分母、期末未平、贏家收益保留、費用／換手、2019/2024 及各年相對 0050、拿掉最強年的結果。列出改善是否來自選對股票、避免損失或只縮曝險。按同一帳檢查 CAGR >50% 且完整持倉費後勝率 ≥60%，最大化達標候選 CAGR。無候選時交實際前緣、最接近的差額和阻礙，保留現行研究基準。

沿同一張工單執行到完整帳戶、交叉比較與可驗結論。取數、單一假說失敗、條件無作用、可修復的程式或核帳差異直接處理並接下一臂；已驗且等價的機制精確復用。同一區間的分支採事前固定條件，禁止看驗證成績後反覆調參。中間進度記在原 TASK，已完成步驟可斷點續跑。僅在必須改目標、股票名單、使用付費來源或新權限、採用正式版本，或所有獨立路徑都被具體外部條件擋住時提出決策。研究完成後照原流程測試、提交並核驗實際來源 SHA 與 CI。如只有 CI 延誤，據實記錄並完成其餘驗收。
