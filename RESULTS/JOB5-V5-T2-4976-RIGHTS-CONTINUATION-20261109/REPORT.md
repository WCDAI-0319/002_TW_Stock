# J5.0 — 4976 rights and funded continuation

## Saved starting point

The fixed input continued the V5-derived 35 bps and T+2 proxy in `c421e67b7659a4b137f64aeba7ad8d4c4a8805b9`. The original ledger files remain byte-for-byte identical, including all 148 sessions through 2017-08-11. The continuation verifies the saved ledger and source hashes. It restores bank balances, surviving lots, the buy fill sequence, pending trade buckets and 1617 dividends, using the August 11 close for held marks. The saved routing phase proves neither account acquired a MAIN promotion. The prior ranking facts are recovered from the retained August 10 decision observations. The continuation executes only new sessions.

| Opening state after Aug 11 | Confirmed preopen | Settled cash |
|---|---:|---:|
| Bank (NT$) | 82,252.643685 | 162,400.816060 |
| 4976 common shares | 1,194 | 1,653 |
| Aug 14 trade receivable / payable (NT$) | 211,690.630475 / 30,628.475775 | 215,592.97430 / 16,060.71645 |
| Aug 15 trade receivable / payable (NT$) | 209,041.933475 / 197,316.1980 | 217,739.33565 / 73,103.9715 |
| Aug 25 dividend receivable (NT$) | 2,758.79993103 | 2,756.39993109 |

## Terms and preregistered treatment

The August 14 exchange event precedes the August 15 last transfer and August 20 record date. The issuer gave existing holders 75.9323 new shares per thousand, at NT$30 per share. Regular payment was due August 22–28. Holders could combine fractions through the transfer agent. This research account does not combine with outside holders and floors each account’s entitlement once. The issuer could reallocate uncombined fractions to designated subscribers. The later issuer notice identifies September 6 as the first exchange trading date of the paid subscription certificate. The holder-specific certificate credit clock and ordinary-share conversion date remain UNKNOWN. The October 17 date concerns holders who paid during the cure period. [Issuer notice reproduction](https://news.cnyes.com/news/id/3886613) · [Underwriter terms](https://fsmarket.fbs.com.tw/ECADMIN_Market/Bonus/NBbonus/images/GoodsImages/ResearchFile/20170823082801374.pdf) · [Issuer listing notice reproduction](https://www.moneydj.com/KMDJ/news/newsviewer.aspx?a=db7d72d7-18fc-42fe-8c0e-528bf5cb74ba)

The [preregistered policy](EVIDENCE/preregistered-rights-policy.json) was hashed before extension outcomes. Its SHA-256 is `2159b0d7dbeb5b4d135d2b1866073792f7081bf9e2f39b3d46fb33494b40db25`. Unpaid rights use observed common-share intrinsic value at the close, with zero time premium. Paid claims would use common-share price as a one-share exposure proxy. Neither mark is executable certificate pricing. Election requires an in-the-money prior close and settled bank funds net of confirmed trade debits, without using pending sale credits. The issuer debit would precede discretionary reservations. Claim assets contribute zero buying power throughout. The rule halts if valuation is missing or a required credit and tradability boundary is unsupported.

## 4976 and the actual account changes

| Actual ledger event | Confirmed preopen | Settled cash |
|---|---:|---:|
| Gross eligible new shares | 90.6631662 | 125.5160919 |
| Whole rights accrued | 90 | 125 |
| Aug 14 right mark at NT$38.20 common close | NT$738 | NT$1,025 |
| Aug 15 right mark at NT$40.20 common close | NT$918 | NT$1,275 |
| Conditional whole-share cost at NT$30 | NT$2,700 | NT$3,750 |

On August 14 both accounts submitted 4976 sell tickets. The existing ex-date rule prevented any fill. After the prior-close plan froze, each book marked its rights and posted the August 14 trade bucket. The confirmed account reserved NT$0 under required G priority, and the settled account reserved NT$37,588.60125. On August 15 both sold all old 4976 common shares. Each sold 1,000 at the modeled NT$39.20 open and its odd lot at NT$40.20. Selling the old shares left the rights in the original account. The sale proceeds were booked to August 17 and did not increase August 15 buying power. Both books also posted the opening August 15 trade bucket at that day's close.

The replay stopped before the August 22 election window. It recorded no election, debit, paid certificate, share credit or eligible sale of the certificate. The nominal costs above are conditional. Synthetic checks demonstrated that an unfunded election defers despite unsettled receivables, and a funded payment debits bank and replaces the intrinsic right with the paid claim without duplicating NAV.

## Matched results

| Path | Aug 14–15 return from Aug 11 close | Jan 3–Aug 15 terminal wealth (NT$) | Jan 3–Aug 15 return | Max drawdown |
|---|---:|---:|---:|---:|
| Confirmed preopen | −1.55% | 1,014,499.12 | +1.45% | −11.44% |
| Settled cash | −1.87% | 1,013,248.73 | +1.32% | −12.75% |
| Matched 0050 | +0.06% | 1,167,488.41 | +16.75% | −2.80% |

Both paths complete 150 sessions, including two new sessions. The existing 0050 reinvested series is indexed to NT$1 million at the same start date. This is a V5-derived research proxy, with no full-year return or CAGR. Formal 2018 fresh-account opening remains blocked and the formal 2023-05-25 paired path remains UNKNOWN. The 2026 seal applies.

## First further unsupported event

Both paths stop before 2017-08-16 with `HELD_CORPORATE_ACTION_TERMS:2049`. At the preceding close, the confirmed and settled accounts held 261 and 254 shares of HIWIN (2049). The retained exchange row gives the previous close of NT$263.00 and a combined reference of NT$256.27. HIWIN confirms a distribution of NT$1.60 in cash and NT$0.20 in stock dividend per existing share, expressed at par. The mixed event needs a bound cash date, fractional-share disposition, stock-credit clock and pending stock-dividend valuation before either account can continue under an exact rule. The retained event file gives price references, and the 4976 policy covers subscription rights. Both accounts carry their August 16/17 trade buckets and their 4976 right values at the stop. [HIWIN shareholder minutes](https://www.hiwin.tw/stock/annual_report/2017_%E8%AD%B0%E4%BA%8B%E9%8C%84.pdf)

## Reproduction

From 002 with the preserved prefix files in `DATA/local/job5-v5-35bps-t2-preopen-four-rights`, run into a fresh ignored output directory.

```powershell
python -X utf8 -B -m CODE.job5.replay_v5_4976_rights_continuation --out DATA/local/job5-v5-t2-4976-rights-reproduction
```

[Machine evidence](EVIDENCE/continuation-summary.json) gives the source, prefix and extension hashes, bank and pending buckets, marked entitlements, supported dates and first stop. Extension files remain separate from the saved prefix. An independent reconstruction checks both new sessions against the frozen plans, fees, T+2 postings, positions and rights-inclusive NAV.
