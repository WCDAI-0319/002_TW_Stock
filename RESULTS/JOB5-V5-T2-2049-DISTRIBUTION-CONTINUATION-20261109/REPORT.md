# J5.0 — 2049 mixed distribution and funded continuation

## Saved account boundary

Both independent V5-derived accounts were restored at the 2017-08-15 close from the 148-session files and the separate two-session files pinned by `8b83dd0670d760920f04fe4d9f687add84c5f69d`. All four input files retained their exact SHA-256 and no saved strategy session was replayed. The restoration used closing bank, active lots, August 16/17 trade buckets, August 25 dividend receivables, last observed marks (including the August 14 mark for 3288), decision facts and the original 4976 rights. The new ledger exports a complete closing checkpoint with the next decision pointer.

## 2049 issuer terms and research treatment

The exchange ex-date is August 16, the last transfer day August 17 and the record date August 22. The issuer declared NT$1.60 ordinary cash per existing share payable August 31, with payment rounded down to whole NT dollars. The stock dividend is 20 new ordinary shares per thousand existing shares at NT$10 par. Uncombined fractions are paid in cash. The issue announcement describes book-entry delivery following registration. September 20 appears as a reported stock distribution date in secondary records, with account credit and earliest sellability still UNKNOWN. [Issuer disclosure](https://www.hiwin.tw/uploadfiles/file/important_info/1060731%20Announces%20the%20ex-dividend%20and%20ex-rights.pdf) · [Issuer notice reproduction](https://news.cnyes.com/news/id/3880991) · [Historical date lead](https://tw.stock.yahoo.com/quote/2049/dividend)

The [2049 policy](EVIDENCE/preregistered-distribution-policy.json) was fixed and hashed before viewing the extension. Its SHA-256 is `73c0d16e0a7a099d9bae41ba387553fb3f6aaf97e02a72093d34fadd84ec6586`. Pending whole shares are marked using the unadjusted observed common-share close. The fractional cash estimate is fraction times par, carried separately without assuming the actual remittance rounding or date. Regular cash posts after the payment session closes. Pending shares, fractions and cash receivables contribute zero buying power, and pending shares stay outside the sellable lot inventory.

| Account event | Confirmed preopen | Settled cash |
|---|---:|---:|
| Eligible shares at Aug 15 close | 261 | 254 |
| Gross ordinary cash (NT$) | 417.60 | 406.40 |
| Cash receivable and Aug 31 bank posting (NT$) | 417 | 406 |
| Gross / whole pending stock | 5.22 / 5 | 5.08 / 5 |
| Fraction cash proxy (NT$) | 2.20 | 0.80 |
| Pending stock mark at Aug 16 close (NT$) | 1,282.50 | 1,282.50 |
| Pending stock mark at Sep 5 close (NT$) | 1,342.50 | 1,342.50 |

The latest cum-right fills were 26 confirmed shares settling August 17 and five settled-account shares settling August 16. Both met the last transfer boundary. The August 16 prior-close plan sent 40 and 49 buy shares for 2049 respectively. Both remained unfilled under the existing ex-date exclusion. Both accounts sold all old 2049 shares on August 17 and retained the separately accrued distribution. The August 31 ordinary cash posting was first eligible for modeled buying power on September 1. Fraction remittance and stock delivery were not reached.

## 4976 election and cash

The unchanged 4976 policy evaluated the first eligible preopen on August 22. The prior common close was NT$42.60 and bank cash net of existing trade debits was NT$209,835.505760 and NT$207,024.650085. Both modes elected the full 90 and 125 shares and debited NT$2,700 and NT$3,750 before discretionary orders. The unpaid right was replaced by a paid pending claim with no duplicate NAV and no contribution to buying power. At September 5 close the paid claims marked NT$4,608 and NT$6,400, with neither claim credited as sellable shares.

The research replay also accrued 6116 cash at the August 21 ex-date under the existing cash-only rule. The filing transcription and broker history independently show NT$0.50 and September 12 payment. Outstanding 6116 receivables were NT$3,615 and NT$2,897.50 at the endpoint. The existing 1617 receivables posted at the August 25 close. [6116 filing transcription](https://toalpha.tw/stock/6116/filings) · [Broker payment cross-check](https://superpy.kgieworld.com.tw/kgipythonapi/stockInfo/finance/exDividend?stockCode=6116)

## Matched research results

| Path | Aug 16–Sep 5 return from Aug 15 close | Jan 3–Sep 5 terminal wealth (NT$) | Jan 3–Sep 5 return | Max drawdown |
|---|---:|---:|---:|---:|
| Confirmed preopen | +13.59% | 1,152,390.16 | +15.24% | −11.44% |
| Settled cash | +13.58% | 1,150,831.56 | +15.08% | −12.75% |
| Matched 0050 | +2.03% | 1,191,182.82 | +19.12% | −2.80% |

Both accounts have 165 sessions through September 5, including 15 new sessions. Both retained the independent funding modes, 35 bps per side, T+2, G priority and the existing execution proxy. Independent reconstruction verified each new session's ticket reservation, fees, holdings, election debit, settlement, and rights-inclusive NAV. This interval supports no full-year return or CAGR. The formal 2018 fresh-account opening and formal 2023-05-25 paired-path gaps remain outside the research proxy. The 2026 seal applies.

## Next exact boundary

Both accounts stop before the September 6 session with `4976_CERTIFICATE_CREDIT_AND_EXECUTABLE_PATH_UNKNOWN`. The issuer confirms the certificate listing date, and the TWSE all-securities tables returned the ordinary 4976 row without a matching suffixed row on September 6–8. The issue-specific code or proof of common-code execution, regular-subscriber credit clock and first sellable order window remain unverified. The October 17 credit notice refers to cure-period payments. Neither the common-share row nor that later cohort establishes a sale path for the modeled regular subscriptions. The separate paid claims and September 6/7 trade buckets remain on the closing checkpoints. [Boundary evidence](EVIDENCE/4976-certificate-boundary.json) · [Issuer notice reproduction](https://www.moneydj.com/KMDJ/news/newsviewer.aspx?a=db7d72d7-18fc-42fe-8c0e-528bf5cb74ba)

## Reproduction

Run from 002 with the preserved prefix and extension files in their original ignored locations. Choose a fresh ignored output directory.

```powershell
python -X utf8 -B -m CODE.job5.replay_v5_2049_distribution_continuation --out DATA/local/job5-v5-t2-2049-reproduction
```

[Machine evidence](EVIDENCE/distribution-continuation-summary.json) contains exact input and output fingerprints, both opening and closing receipts, new cash and entitlement events, and the stop. The saved local ledgers include the full extension and closing state.
