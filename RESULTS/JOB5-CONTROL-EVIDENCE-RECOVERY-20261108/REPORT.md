# Job 5 原始控制組證據復原

**判定：部分可重建。** 原 V5／held250 定義、保留載體、Select075 已存百分位、
既有 Exit 時鐘、0050 評價基準及固定 G 診斷可定位；已查來源仍不足以驗收
完整的原始決策時母體。因此三個 35 bps 同口徑控制還不能正式啟跑。
Job 5 的原研究仍未結案。

## 原控制組的已知與缺口

| 項目 | 可復用證據 | 缺口與影響 |
| --- | --- | --- |
| V5／held250 定義 | [V5 模型指標](../../MODEL/LATEST_MODEL.md) 及 [held250 固定定義](../JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r5-held-cost-definition.json)，後者釘住相同 V5 parent、held-only 250 NAV bps、5 個成功 epoch 與時鐘重置條件。 | 舊成本及舊口徑結果保留原身分。缺完整決策載體時，定義與原結果可核對，無法驗收新 35 bps 公平對照。 |
| MAIN／Select075 | [Opportunity Book 生成器](../../CODE/research/job4_opportunity_book.py) 從本機留存的 C Dynamic Trend20 交易載體投影 date/code/lane/tier、已存 score 和 percentile；Select075 門檻為 `>= 0.75`。載體 SHA-256 與 [Git 追蹤清單](../../DATA/derived/job4_im_addreduce_lifecycle_20260926/runtime_artifact_manifest.csv) 及 ZIP 協議相符。上游 [runner](../../CODE/research/run_job4_im_addreduce_lifecycle.py) 對已有 entry/exit 的 `--trades` 做打分及生命週期處理，於 portfolio replay 前寫出 candidate CSV。 | 找不到可核來源證明已發出、抑制和截尾的完整 MAIN 母體，亦缺原 percentile 的逐日排序母體、輸入值、發布或觀測時刻及缺值／同分規則。Book 自算全觀測市場 rank 與讀入 native rank 分開。移除未來欄位無法補回缺列。 |
| 原生 Exit | [V5 source-close adapter](../../CODE/research/job4_rotation_exit_clock.py) 保存原載體列身分；已存 Exit 只在來源日收盤後的首個可觀察開盤釋放。 | 496,969 個載體列的日期順序可核為 signal < entry ≤ exit。這只證明日期順序與保留列的釋放規則；缺未成交、被抑制、缺價與被截尾訊號的原始生命週期事件或可再生成輸入。 |

在 002 現行 main、相關 Git 歷史（Opportunity Book 來源 `a2f16f95`、
載體提交 `5c435293`、獨立 registry `c944ede7`、Exit 時鐘 `3f50cf27`）、
Job 4／4.5 定義與來源清單，以及 Job 5 ZIP／原行政退場紀錄內盤點。
以 date/code 核得載體 **382,094** 個鍵，Job1 registry **491,668** 個鍵，
交集 **382,094**，registry 獨有 **109,574**，載體獨有 **0**。
兩者 2017 年均無列；2017 市場分區雖存在，[Book 驗收](../JOB4-CAPITAL-ROTATION-REOPEN-20261002/w2-opportunity-book.json)
也記載 MAIN 入場 **0**。這是不同來源範圍的覆蓋差異，沒有用來推定漏列是否應入場或估計偏差大小。
舊 signal-time ignition cache 的 [生成器](../../CODE/research/run_job4_capital_priority.py)
依同一既有 carrier index 建立，不能獨立證明母體完整。原行政退場 Git 證據 `0bcedf18`
記錄 `CANCELLED_NOT_FORMAL_TERMINAL`。

## 替代基線與可復用封存

ZIP 身分與既有逐檔核驗相符。四批共 **49 × 2,194** 日的帳務回執及獨立審查可
沿用於原研究假設，尤其是零股與資金敏感度、Value Queue 的同帳本負例，以及
G 優先退場票數見證。原封存的探索對照可定位並按固定來源追溯，但這次查出
一個會阻擋它成為新決策基線的欄位。

ZIP `working-draft/CODE/job5/sources.py:39–56` 以 `ca_admissible_by_tier`
選擇入場及 tier。該欄位沿 [Job80R registry](../../CODE/job1/job80r_final_contract.py)
與 [Job78R 來源](../../CODE/job1/run_job78r_tier_contract.py) 回溯，至少
Monster50 的旗標在訊號之後才判定，使用 entry 到 horizon end 是否跨過
缺權益條款事件的[事後評估規則](../../CODE/monster50/d31_d36_research_protocol.py)。
靜態核對整個 registry 有 **7,139** 個 date/code 在所有 lane 都沒有 `true`；
這是入場資料可被該旗標排除的範圍，實際持倉、NAV 或名次影響仍為 UNKNOWN。
[現行資料政策](../../DATA/PROJECT_DATA_TRUST_POLICY.md) 禁止把事後 censor flag 用於決策。
既有帳務 PASS 和歷史獨立審查保持原身分。此結果可作為舊實驗的診斷，
不能直接成為符合現行決策時政策的替代基線。

**替代路徑可定位，尚未驗收。** Repo 保留 Monster50 候選串流與 Rapid20
帶標籤的 selector 串流。後續若採替代路徑，應先驗各 lane 在標籤與截尾前
的決策時母體、2017–2025 覆蓋、當時可知的公司行動規則及因果 Exit，
固定新身分及來源；不要沿用現有 CA 旗標作入場條件。Rapid20 現存帶標籤檔
本身無法證明標籤前的完整性。替代研究若成立，仍是新基線。

## 0050、成交與 G

- **0050**：官方收盤、現金分配及拆股證據與五日停牌 carry 可沿用
  [既有基準定義](../JOB4-CAPITAL-ROTATION-REOPEN-20261002/w2-benchmark-definition.json)。
  ZIP 的 0050 是固定買入後按 gross total-return index 標記，初始 12,599 股含
  599 零股。正式對照仍需先固定同日曆、資金、每邊 35 bps 及可比較的下單、
  部分成交、零股、股息再投入與期末標記口徑。禁止把 no-odd 策略直接當作
  與原 ETF 結果同成交情境。
- **零股／買力**：保留 OHLC／OLHC、量能、零股不成交、僅用已交割現金的
  診斷。台股市場量價及 T+2 日帳可以支持研究假設；實際零股撮合、券商
  買力生效與容量仍未證。僅補對比較有重大影響的缺口。
- **G 必要退場**：封存同一天在兩個帳戶見到 27／31 張可成交的必要退場票；
  27／31 參考值下仍有位置 44／48 的見證。1% 成交量敏感度最高仍超過
  G 上限 **33.11 個百分點**。可沿用於區分超票與市場不成交，無法據此
  選共同票數或判定正式 G 防守等效。現行正式 G 來源門檻依 002 原契約。

## 停點

原 V5／held250 正式重建的最小補件，是來源方提供完整發出、抑制與截尾列，
連同同日排序母體、輸入可取得時點、原 generator 版本／雜湊與因果生命週期。
先對原輸出確認覆蓋與時序，再由另案決定走原身分或採新替代基線。
本單停在資料可用性判定，未啟用 Job 5、重跑回測、修改模型或讀取 2026 結果。
