# J5.0 — Common-ledger event batch

## Scope and receipts

This batch restores the two V5-derived accounts from the 165-session September 5 checkpoint pinned by `ae78d82bb25683ff65acf31f4ec0ed3a0936cd84`. All saved segments remain byte-for-byte intact. The runner consumes the serialized wallet, lots, prior ranking facts, marks, bank, fixed trade buckets, paid 4976 claims, pending 2049 distribution and accrued 6116 cash. It runs only the additional session.

The [batch policy](EVIDENCE/batch-policy.json) and [delivery policy](EVIDENCE/delivery-execution-policy.json) were hashed before the new session. The batch hash is `c3302bacfdf96c05ff42efcf8e606ea75745e41bb96e6be2feeb2470751d710b`. The delivery hash is `13e83064c6864c70d24d1de2d976671982e14cab8f4e6c5152d0991476b1ebca`. The latter fixes the cohort, instrument mapping, custody posting, first eligible preopen, exact lot attribution and 15-name constraint.

## Delivery and first affected decision

TDCC's historical date queries give an actual program delivery under code 4976 on September 6, categorized as paid subscription, and under 2049 on September 20, categorized as free stock distribution. The issuer confirms the September 6 certificate listing and identifies October 17 as a separate cure cohort. The 2017 TWSE B022 procedure covers payment-certificate listing and stock-count maintenance. The matching 4976 traded series and TDCC's exact security code together support a common-code research route for the paid certificates. Ordinary-share conversion and the broker's exact intraday posting time remain UNKNOWN. [TDCC source and captured rows](EVIDENCE/tdcc-delivery-receipts.json) · [Issuer notice](https://www.moneydj.com/KMDJ/news/newsviewer.aspx?a=db7d72d7-18fc-42fe-8c0e-528bf5cb74ba) · [TWSE procedure](https://www.twse.com.tw/staticFiles/news/event/event_download_201707181656_02.pdf)

Both September 6 plans use the September 5 close and existing funded inventory. The custody model credits the exact paid quantities after the close and considers their first admission for trading at the next preopen. Neither plan uses the day's certificate or any unconfirmed proceeds. The credited certificate is marked once in NAV, outside the 15-name tradable wallet and buying power. The portfolio has 16 distinct economic exposures after custody credit, of which 15 remain in the ordinary tradable wallet.

| September 6 and next boundary | Confirmed preopen | Settled cash |
|---|---:|---:|
| Preopen buying power (NT$) | 273,892.51 | 266,039.49 |
| Reservations (NT$) | 148,352.02 | 149,102.34 |
| Full / partial / unfilled submitted tickets | 9 / 1 / 5 | 8 / 1 / 6 |
| Bank after the known Sep 6 settlement (NT$) | 174,146.12 | 292,841.78 |
| 4976 custody quantity / Sep 6 mark (NT$) | 90 / 4,689.00 | 125 / 6,512.50 |
| Sep 7 opening names if custody is admitted | 16 | 16 |

The first affected decision is September 7 preopen with `PASSIVE_DELIVERY_HOLDING_CAP_UNRESOLVED:4976`. Both accounts still hold 15 other names after actual September 6 fills. The certificate remains in custody. A cap-compatible rule for passive delivery is required before the first September 7 order. There is no September 7 plan or fill in the extension. The September 7 and 8 trade buckets, including the new September 6 trades due on September 8, are preserved.

The standalone [opening accounting receipt](EVIDENCE/common-ledger-batch.json) also posts the previously fixed September 6 and 7 buckets in isolation. Its September 7 balances of NT$273,892.51 and NT$395,348.92 are the old-trade subledger only. The September 6 actual orders independently match the earlier unsubmitted shadow tickets.

## Matched supported comparison

| Path | Sep 6 return from Sep 5 close | 166-session NAV (NT$) | Jan 3–Sep 6 return | Max drawdown |
|---|---:|---:|---:|---:|
| V5-derived confirmed preopen | +0.11% | 1,153,634.94 | +15.36% | −11.44% |
| V5-derived settled cash | +1.19% | 1,164,546.11 | +16.45% | −12.75% |
| 0050 total return | −0.42% | 1,186,156.74 | +18.62% | −2.80% |

The 166-session comparison ends September 6. Neither research funding mode exceeds the matched 0050 series. The cash modes changed order over the new session. The preopen account led by NT$1,558.61 on September 5 and the settled-cash account led by NT$10,911.17 on September 6. This reflects the two independent holdings and fills, including separately marked claims. The comparison does not support an annual return or CAGR.

## Materiality and batch inventory

On the September 5 checkpoint, the 4976 paid claims were NT$4,608 and NT$6,400. Holding other prices and the benchmark fixed, the preregistered common-price proxy of NT$46.10–56.30 moves NAV by ±NT$459 and ±NT$637.50. The hypothetical whole-claim net sales span NT$4,134.48–5,049.27 and NT$5,742.33–7,012.87. These are conditional exposures only. An eligible September 7 sale would settle September 11 under T+2, and the passive cap stopped the decision before any sale. The September 5 mode spread remains positive in the proxy range and crosses at approximately NT$95.73 under this one-variable test. Neither strategy overtakes 0050 in that static sensitivity. The 4976 execution-price range, post-cap buy power and downstream performance are unbounded by the available evidence without an admissible policy and actual subsequent orders.

Each 2049 account still has five pending stock shares, marked NT$1,352.50 on September 6. The September 5 static proxy moves each NAV by ±NT$132.50 and does not change relative ranking. TDCC binds September 20 delivery, with modeled eligibility no earlier than September 21 under the registered rule if reached and supported. The fraction mark is NT$2.20 and NT$0.80. Whole-dollar flooring changes NAV by −NT$0.20 and −NT$0.80 in a sensitivity only. Actual remittance amount and date remain UNKNOWN. No pending item is buying power. The 6116 receivables remain NT$3,615.00 and NT$2,897.50, due September 12 under the prior cash rule.

The retained TWSE reference feed contains 9,002 rows across 2017–2025 and 8,293 rows from the boundary onward. None of the five September 6 reference-price events intersected the verified opening holdings or the frozen submitted tickets. Twenty-one later rows overlap September 5 names. They are screening leads because event-date holdings depend on extension. The [event register](EVIDENCE/event-register.json) groups paid certificates, stock and cash distributions, fractions, passive position-cap handling and formal data discontinuities. It captures independent source work for 2603 subscription and mixed distributions, and 2610 cash events, without treating frozen holdings as future entitlements. TWSE reference rows alone do not establish payment terms, credit dates or complete OTC coverage.

## Formal common-ledger readiness

| Control | Evidence and comparable span | Remaining requirement |
|---|---|---|
| V5-derived 35 bps | Jan 3–Sep 6, 2017. Two funded integer paths with prior-close sizing, existing board/odd-lot fill proxy, G priority and T+2 | Passive-delivery handling, remaining corporate actions and source coverage across the later span |
| Original V5 | Legacy 35 bps replays all 2,194 sessions in 2017–2025, with fractional fills and current-open-dependent sizing | Original causal signals and frozen preopen orders, integer ticket and funding accounting at the same clock |
| held250 | Retained 2,194-session legacy cost sensitivity at 5 and 25 bps, using the fixed V5 upstream and held-only 250 NAV bps / five-successful-epoch rule | Same-policy 35 bps integer preopen orders, confirmed and settled funding, and exact held250 epoch state driven by the new fills |
| 0050 | Canonical gross reinvested index aligns with the supported research sessions. Retained legacy benchmark covers 2017–2025 under its saved assumptions | Formal paired full-market price, universe and source clock, including the 2023-05-25 break |

The 2018 fresh-account opening still requires the original 2017-12-29 MAIN decisions and then-available Select075 ranking universe. The formal 2023-05-25 paired market row remains UNKNOWN. No formal V5/held250/0050 three-way result is available on the shared integer, 35 bps and T+2 basis. The remaining J5.0 work is to resolve the first passive-cap decision, verify later event treatments as holdings become known, and rebuild both native strategy controls under the same clock. [Original control identity audit](../JOB5-2018-CA-CONTROL-IDENTITY-20261109/REPORT.md) · [Held250 retained comparison](../JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r5-held-cost-comparison.json) · [Formal paired-market gap](../JOB5-2018-35BPS-COMMON-LEDGER-EXTENSION-20261109/REPORT.md)

## Reproduction

Run from 002 with the original ignored prefix ledgers and a fresh ignored output directory.

```powershell
python -X utf8 -B -m CODE.job5.common_ledger_batch --out DATA/local/job5-common-boundary-repro
python -X utf8 -B -m CODE.job5.common_ledger_extension --out DATA/local/job5-common-extension-repro
```

[Extension evidence](EVIDENCE/common-ledger-extension.json) includes exact ledger hashes and first stop. The local ledgers carry complete closing checkpoints. Independent verification reconciled submitted tickets, fees, T+2 cash, NAV, 4976 custody credit and the first cap stop in each account. A slot-available fixture demonstrated that an eligible credit transfers with no duplicate NAV or bank cash.
