task_id: JOB5-G-DEFENSE-CASH-COMPARISON-20261122
mainline_job: JOB5
task_kind: research
uses_2026_outcomes: false
work_class: L3
user_authority: direct-user-20261122-dispatch-002-and-004-next-research
scope_paths: RESULTS/JOB5-G-DEFENSE-CASH-COMPARISON-20261122/REPORT.md, RESULTS/JOB5-G-DEFENSE-CASH-COMPARISON-20261122/EVIDENCE
expected_deliverable: 用固定 G 降檔日及同額資金，完成純 003 ADD、轉入 002 只調 G 帳及保留現金的點時防守對照，交費後 CAGR、回撤、實際切換覆蓋及 002 防守角色的取捨。
roadmap_alignment: 002 Job 5／J5.2 的 GIM 曝險與費後風險取捨。只調 G 改善兩窗回撤但未達單策略 CAGR >50% 及完整平倉費後勝率 ≥60%；本單量化該 G 防守收益能否比同時點留現金更有用，保留正式雙 KPI 的原口徑。

# Job 5｜G 降檔時的防守增量與現金對照

只調 G 帳已驗 2017–2025 年化 35.76%、費後完整平倉勝率下限 48.95%、最大回撤 −38.61%。前案在跌勢換新倉順位沒有通過兩窗，故本單以 [只調 G 已驗帳](../JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121/REPORT.md) 的實際曝險去判斷 002 是否有防守用途。上一輪固定配重試算中，2022–2025 的 002 混入版與現金版年化 37.84%／37.95%，最大回撤為 −23.87%／−24.83%。這次只對照前一日已能知道 G 降檔的時段。

## 固定來源與工作範圍

- 002 復用 `RESULTS/JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121/EVIDENCE/risk_cap_only-ledger.json.gz`，SHA-256 `023e9639f462bdad882fe414502bd085e579616088176c0c1e6a5f0f69921811`。G 訊號沿[凍結規則](../JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121/EVIDENCE/frozen-rules.json)及同帳已記錄的觸發／解除時點。核對開盤生效的事件可由前個已完成 G 收盤狀態重現，沿原 G 權限及 UNKNOWN 語義。
- 003 只唯讀引用已完成 ADD／011 的日期與日終 NAV 做攻擊帳績效對照。已驗檔為 003 `DATA/local/tw-b0-return-verification-and-improvement-20261121/ADD_011_full/daily_account.csv`，SHA-256 `ff65d9b8dfc50b1654cd033345a83d8028b5be3f5a849c480a38b00a12def7f8`，[指紋](https://github.com/WCDAI-0319/003_AI_Stock/blob/54ab89544576c7d746fae89a04a924eafad52c5a/RESULTS/tw-b0-return-verification-and-improvement-20261121/CANDIDATE_AUDIT.json)。兩份基礎模型、持倉、帳務與來源各自獨立保存；只在成果目錄用淨值序列做配置研究，不匯入對方策略、下單、GIM 或原始資料。不得以缺日補零、混用 003 盤中補買新帳或重跑 003。
- 2017–2025 同交易日等額起跑，2022–2025 沿同一帳戶承接。保留 `SAME_CHAIN_CAGR > 50%`、`CLOSED_HOLDING_WIN_RATE >= 60%` 作 002 原完整帳差距，勿以組合日收益冒充持倉勝率。2026 封存。

## 配對與驗收

用相同訊號和時點比較三條獨立淨值：全持有原 ADD 路徑、G 降檔窗口內挪固定 25% 至 002、同時點同目標比例轉現金；G 恢復則回原 ADD。於狀態切換時調整，窗口內沿各腿漂移。只拿上一日完成後的 G 作決策；使用現成日終淨值時，在下一交易日收盤後結算分配，再從該點計入之後的收益，不倒算當天隔夜或盤中收益。按實際遷移金額計列額外交易摩擦，用 002 既有 35 bps 作每個股票交易端的研究情境，現金腿不收股票交易費，內含歷史費用不重扣。分列兩腿的轉換費用及會翻轉結論的差距。這是同資本分配樣本；共享買力、成交與真券商資金調配不參與。

交 2017–2025、2022–2025、2018／2022 與完整 G 降檔事件的起訖、覆蓋、最大回撤、最差窗口、回復、年化、終值、下行波動、切換成本與損益貢獻。以因果 G 窗口為主要對照，年底才知道的弱年只作事後分組。說清兩臂的實際風險差及單一事件主導程度。若只有一窗或一段回撤受益，或費後優勢無法重現，交防守用途的收束結論和可核負結果。資料缺口只阻擋受影響比較，先交可核的 002 窗口風險與收益歸因。

沿原 C_TWStock_13 執行到上述全期驗收。保存固定來源與輸入 SHA、適用驗證及真實原生受理／模型／停止證據。範圍限本工單研究，2026、Job 轉段、正式模型、帳本、排程、券商、下單、付費及其他 repo 寫入均不在範圍內。
