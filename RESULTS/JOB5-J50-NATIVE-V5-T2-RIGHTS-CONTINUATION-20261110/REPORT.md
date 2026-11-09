# 原 V5 35 bps＋T+2｜1906 續跑

**MODEL_INTERNAL_T2_ONLY。** 已解除 1906 的模型內阻塞，從同一帳續跑 19 日。共同支持窗延伸至 **2017-07-25，共 135 個交易日**。2017-07-26 的 8404 混合除權息是下一個有證據的持倉權益阻塞，其後 **2,059 日**留為 UNKNOWN。

| 路徑 | 同窗期末 NAV | 期末倍數 | 2017 截至 07-25 累計報酬 | 最大回撤 | 費用 |
|---|---:|---:|---:|---:|---:|
| 原 35 bps 封存同窗 | NT$1,043,768.33 | 1.043768× | +4.376833% | −8.784297% | NT$69,953.52 |
| 原 V5 35 bps＋T+2 | NT$1,084,753.16 | 1.084753× | +8.475316% | −9.691995% | NT$65,961.05 |

同窗累計報酬差 **+4.098484 個百分點**，處理臂回撤深 **0.907698 個百分點**。原封存九年為 **24.611614×、42.748358% CAGR**。處理臂的完整年度報酬、九年 CAGR、倍數及年化差均為 UNKNOWN。 [機讀績效](EVIDENCE/summary.json)

## 1906 接續與對帳

寶隆發行人資料確認每股 NT$1.50 現金股利、2017-06-29 除息、參考價 NT$26.10，沒有股票分配。106 年年報 PDF 第 35 頁確認 2017-07-20 以匯款或支票發放。發放日有發行人證據，歷史公告可用時刻及日內可動用時刻仍為 UNKNOWN。 [股利表](https://www.baolongintl.com/B3006.asp) · [發行人年報](https://www.baolongintl.com/uploadfile/Stock_all/%E5%AF%B6%E9%9A%86106%E5%B9%B4%E5%A0%B1.pdf) · [時序來源](EVIDENCE/chronological-terms.json)

在 2017-06-28 權益截止日，原帳持有 2,003.610527 股，處理臂零股。處理臂 1906 權益、股利入帳和買力影響均為零。原封存的除息日和發放日，現金變動皆可由原成交與費用解釋，沒有另列股利款。續跑沿用原成交價、收盤價及現金口徑。約 NT$3,005.42 的參考價差額保留為曝險診斷。 [1906 源證與前綴回執](EVIDENCE/checkpoint-receipt.json)

既有檔案保存帳本，故用同來源做一次有界重建取得執行狀態。原 116 日的逐日帳、持倉、動作、委託、入帳及年度延續紀錄全部逐值吻合。135 日完整窗獨立驗回 **935 筆動作、451 筆實際買入及 90 筆結算入帳**。買單有 377 筆原量、74 筆減量、208 筆跳過。開盤 G 上限每日相同，曝險有 90 日原始值不同，兩臂均無超額超過 10⁻⁸ 的交易日。處理臂記錄 73 筆原生 Exit。期末銀行 NT$83,416.54，應收 NT$152,149.06，應付 NT$96,697.27，經濟現金 NT$138,868.32。未到期桶保留在 NAV，尚未觀察到跨年。首個買力限制仍為 2017-03-15，首個後續委託差異仍為 03-16。 [帳本](EVIDENCE/reconciled.json.gz) · [獨立對帳](EVIDENCE/independent-accounting-check.json)

## 8404 的實際阻塞

2017-07-26 的 TWSE 除權息參考由 NT$59.00 降至 NT$54.44。兩臂在除權息前分別持有 **1,238.150787** 與 **1,203.205782** 股。發行人年報第 51 頁確認每股現金 NT$0.20、每股股票股利約 NT$0.80，兩者於 2017-08-25 發放。按 8% 毛配股率估算，兩臂權益約 **99.0521／96.2565 股**，現金毛額約 **NT$247.63／240.64**，均未入帳。當天同批上市除權息表與實際持股比對，8404 是唯一達到原曝險門檻的差異。 [發行人年報](https://kypaiho.com/images/investors/2017_Annual.pdf) · [批次事件與權益差額](EVIDENCE/8404-boundary.json)

原生 8404 開盤從事件前收盤 NT$59.00 接到 NT$54.70，封存持股可用原交易逐筆對上。兩臂都有配股權益，原帳沒有可比的配股認列規則。續跑需要發行人／集保的畸零股及現金替代規則、入帳與可賣時點，以及獲授權且兩臂一致的原生權益處理方式。現金或股票只補到其中一臂會改變比較口徑。2017 TPEx 完整事件覆蓋、原生 PIT 與正式盤前執行仍為 UNKNOWN。

## 續跑與驗收

```powershell
python -B -m CODE.job5.native_v5_t2_continuation
$evidence = 'RESULTS/JOB5-J50-NATIVE-V5-T2-RIGHTS-CONTINUATION-20261110/EVIDENCE'
$receipt = Get-Content "$evidence/checkpoint-receipt.json" -Raw | ConvertFrom-Json
python -B -m CODE.job5.native_v5_t2_continuation --resume "$evidence/continuation-checkpoint.pkl.gz" --resume-sha $receipt.sha256 --out DATA/local/job5-native-v5-t2-continuation/restart
python -S -B -m unittest tests.test_native_v5_t2_continuation
```

續跑檔保留實際錢包、批次、原生標記、排序前態、Exit 連結、交割桶與 prior frame 雜湊。只使用與已知 SHA 相符的可信續跑檔。原環境 Python 3.12.10、pandas 3.0.6、NumPy 2.5.3。實際重開後，狀態逐值一致、帳本位元組一致、停點一致，重開未重播已完成交易日。 [重開回執](EVIDENCE/checkpoint-restart-proof.json) · [證據索引](EVIDENCE/artifact-index.json)
