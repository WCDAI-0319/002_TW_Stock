# 資料可信度與研究假設

資料的實際期間／缺口由 [DATA_CATALOG](DATA_CATALOG.md) 管；檔案身分由 [SOURCE_MANIFEST.md](SOURCE_MANIFEST.md) 管。本檔只定義如何使用與描述來源，不複製清單或 hash。

- 使用財報／營收當時可取得版本與日期；現有訊號及評分的 PIT 語意必須保持，不能以最新值回填過去。
- 輸入更換時提供新 manifest，核日期、股號、target 與交割日曆對應；記錄實際截止，不替缺日捏造資料。
- 可觀察價格、來源代理、合成公司行動與缺价 carry 分別揭露，不以「可讀到檔案」冒稱實盤可成交。
- OHLC／OLHC、零股價格、交割日帳、未驗券商日內買力與容量遵循 SPEC 的研究抽象。缺逐筆／排隊等不是停止研究的條件。
- 舊來源、Run One、外部 Repo 及凍結研究保持唯讀；修正使用新工作副本／新結果。
- 2026 策略結果封存，資料可用性證據依 SPEC 範圍記錄。

## 研究／定版／實盤三級驗收（002 台股）

此處只管理**證據強度與卡關範圍**，保留 002 的 GIM、既有 Freeze、35bps 新研究口徑、0050 比較、原始資料與已完成回測。依同一任務先完成不受缺口影響的部分，不為研究全域補齊所有來源。

| 階段 | 允許與需揭露 | 何時阻擋 |
| --- | --- | --- |
| **研究中（Exploratory/Candidate）** | 允許已辨識來源且合法的代理價量、OHLC/OLHC、零股／成交抽象、有限股票池、未驗證公司行動情境；在結果明確標記 SOURCE_PROXY、PIT_UNKNOWN、RIGHTS_UNKNOWN、FILL_ASSUMPTION、COST_ASSUMPTION 等受影響欄位。負例與舊結果精確復用。 | 來源不合法、資料日期顛倒／明確前視作弊、錯誤足以使**該比較**無效，才阻擋該比較；其餘可研究。 |
| **新模型定版／正式績效認證（Freeze/Adoption）** | 固定策略程式、參數、資料／日期身份、成本、比較基準及驗證方法；對影響結果的資料、財報 PIT、公司行動、成交和帳務逐項驗證並做必要敏感度。未知不能當作零或真值，未解**重大影響**不得認證相應 KPI。 | 重大缺失導致核心盈虧、資金或公平比較不可證時阻擋**該定版／指標**，不停止其他獨立研究。 |
| **紙上執行／LIVE** | 紙上先明定模擬成交假設並逐票核帳；真實 LIVE 另驗券商實收費率、零股時段、真實買力、適用交割制度、公司權益及實際撮合，須另有授權。 | 沒有可信成交／帳務回執就不公布「已成交」收益；LIVE 權限、現金與交易安全未核不得實單。 |

### 缺口與驗收

- **缺口按實際影響排優先**：先查候選**實際持股／成交日期／曝險額**與缺口的交集，並用保守上下界或敏感度測量 NAV、年報酬與選優是否可能翻轉；高影響先補，無持有或影響可證很小者標示後移。不可用任意金額門檻取代證據，也不能假設缺失事件不存在。
- **公司行動不是全域前置**：歷史公司行動的整包補件不得阻塞不受其影響的研究。當比較確實依賴持股權益與精確現金日，才阻擋**該正式實股對帳**；可同步執行其它已授權研究。
- **現金／成交要交叉歸因**：未成委託、可用買力、交割時序、保留現金、換手成本與錯過機會須用同一帳戶分析；不得見現金多就當成全部可自由補買，也不得只靠提高成交率選策略。
- **少量有根據的候選**：先看已有負例／根因，才設假說；單機制有證據再測必要交互，不重跑同一資料／同一帳戶，不使用封存的 2026 策略結果。
- **驗證不綁死探索**：受影響本機測試先跑；CI 未啟動記 NOT_RUN，不冒稱 PASS、不因 CI 空跑卡住無關研究。正式採納須有該版本必要驗收與可核對回執。
- **資料及身份隔離**：002 僅用本專案核准的台股資料及帳務。其它 Repo 僅可唯讀參照**治理原則**，不承接其資料、任務、成本、回測或採納。

## 002 專屬來源與 G 防禦

保留資料可用時間、版本、日期／標的／交易曆、來源雜湊和可重現性證明。歷史可重建的資格由歷史證據獨立判斷，毋須先做與該歷史比較無關的前向資料認證。向前可用性另行判斷。新案歷史證據獨立通過而 forward 尚未具備時，由原資料／模型權威附證據裁定 `HISTORICAL_RESEARCH_ELIGIBLE`，其用途限所列歷史區間，不代表 forward 或 LIVE 可用。既有登錄欄位與裁定保留其原始證據範圍，較寬的程序不會自動重新認證來源或舊績效。

TW-G 正式 sensor、涵蓋率、時點、缺口和防禦資格依 [G 歷史資料契約](../MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md) 與 [SPEC](../CENTRAL/SPEC.md)。研究代理可依上表探索；缺乏必要 sensor 來源或已知時點只擋相關正式 G 使用與受影響結論。決策欄不得使用事後標籤、未來報酬、成交結果或 NAV。缺項保留 NA 或 UNKNOWN。

## Free-Only, Anti-Leakage, And 2026 Seal

Free-only is binding: the project must not purchase, subscribe, seek a paid quote, create a paid account, accept paid terms, or use paid-only data as a formal route.

Decision-time construction must not use future labels/outcomes, future returns, MFE/MAE, realized PnL/NAV, accepted trades, censor flags, or calendar-year identity. Missing corporate-action terms, historical universe/industry state, and source truth must not be inferred from outcomes.

2026 strategy outcomes remain sealed. This audit may inspect source availability, schema, raw snapshots, retrieval/publication timestamps, and provenance only; it must not inspect or use 2026 strategy outcomes, trades, hit labels, MFE/MAE, PnL/NAV, or performance. `LIVE_FORWARD_CAPABILITY` is distinct from `2026_HOLDOUT_PIT_COVERAGE`; a source captured today cannot certify an earlier 2026 interval.

## Required Records

`DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` owns dependency role/lineage/verdict records. `DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv` owns source evidence and exact blockers. Derived audit matrices are evidence, not parallel policy. Every G69 sensor is explicit even when it is not a direct current F1 input.
