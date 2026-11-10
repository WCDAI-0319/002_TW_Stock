# J5.0 | V5 35 bps paired funding replay

## Supported result

One original FeasibleBandChain per arm, starting with NT$1,000,000 on 2017-01-03. Both arms use the original prices, candidate and ranking data, opening marks, G and Exit rules, modeled fractional fills and 35 bps per trade side. They use the same evidenced company-action rules. The treatment restricts ordinary buys to prior-confirmed T+2 capacity. The control keeps the original immediate ordinary-trade funding behavior.

**161 of 2,194 matched closes, through 2017-08-30.** The 2,033 remaining fully reconciled closes and all full-window comparative performance, including nine-year CAGR, remain **UNKNOWN**. The result is a model-internal research comparison.

| Matched period | End NAV (NT$) | Multiple | 2017 return through cutoff | MDD | Fees (NT$) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Common rights + original funding | 1,088,050.27 | 1.088050x | +8.8050% | −12.5817% | 93,231.12 |
| Common rights + T+2 funding | 1,196,879.58 | 1.196880x | +19.6880% | −9.0137% | 86,849.20 |
| T+2 minus original funding | +108,829.31 | +0.108829x | +10.8829 pp | +3.5680 pp | −6,381.92 |

At the first arm trade difference, 2017-03-15, both books made the same four sells. T+2 capacity did not fund the control's buys in 4976, 6426 and 8034. The [independent account audit](EVIDENCE/independent-accounting-check.json) reconciles 2,618 actions, 871 T+2 orders (491 filled at plan, 98 capped, 282 skipped), 116 settlement postings, close positions, fees, bank, cash flows and NAV. Both paths preserve the same G cap sequence and stay within the 15-symbol tradable-wallet limit. Dated settlement receipts, open funding, cash versus receivables and stock custody, positions and lot/Exit/rank state are in the [ledger and trusted restart artifacts](EVIDENCE/artifact-index.json).

## Bridge to the frozen carrier

The original V5 tape remains the as-run reference, 24.611614x and 42.748358% CAGR over its whole window. Its cutoff-matched NAV was NT$1,026,221.56. The change from that NAV to the common-rights control is an accounting bridge with endogenous holdings, separate from the funding comparison above.

109 sessions through 2017-06-19 match the original control and predecessor T+2 daily and position records. The frozen control's action tape also matches in that prefix. 8279 first changes accounting on 2017-06-20. The revised control recognizes NT$663 cash payable on 2017-07-19. The T+2 arm has no eligible 8279 position. The revised control then receives NT$3,005 for its eligible 1906 position on 2017-07-20, while T+2 has zero eligible 1906 shares. The first revised versus frozen control trade difference is 2017-07-20. The earlier 135-session checkpoint through 2017-07-25 remains a historical diagnostic. The new pair was rebuilt once from the original start because the common-rights change precedes that checkpoint. [Predecessor pins](EVIDENCE/predecessor-binding.json)

## Rights and first unresolved close

- **8404 resolved for this simulation.** Filing available 2017-06-23. Eligible holdings on the modeled ex-date cut were 1,247.821255 and 1,203.205782 in the control and T+2 respectively. Ordinary cash NT$249/240, face-value cash-in-lieu NT$8/2 and 99/96 whole shares were recognized. Issuer cash/distribution and the stock-specific TDCC record confirm 2017-08-25. Cash posts at the documented close under the common model. Stock is confirmed in custody at that close, then enters the active wallet only if the original 15-symbol rule permits. The T+2 arm released 96 shares at close and they could first enter next-session decisions on 2017-08-28. The control retained 99 in custody through the supported cutoff. Intraday broker-credit time was not observed. [Issuer handbook, printed p. 5](https://kypaiho.com/images/investors/2017handbook.pdf) · [Issuer annual report, p. 51](https://kypaiho.com/images/investors/2017_Annual.pdf) · [TDCC distribution lookup](https://www.tdcc.com.tw/portal/zh/smWeb/QryPS.aspx)
- **4976 ordinary window reconciled.** The two arms recognized 119/39 units. Neither made the NT$3,570/1,170 payment before the regular cutoff. The 08-29 09:06 announcement first makes the grace period eligible for modeled preopen elections on 08-30. The grace payment condition preserves the prior-close value and cash net of commitments in both arms. Neither paid by the matched cutoff. Terms and dates for the two cohorts are separately pinned. [Grace evidence](EVIDENCE/4976-grace.json)
- **2049 cash-in-lieu is the first unresolved ledger clock.** The 2017 AGM minutes specify whole-dollar floor at face value. The modeled books have four whole shares each and NT$0/9 cash-in-lieu. The dated issuer notice and MOPS identify the 08-31 ordinary cash payment. The annual report's distribution statement and the TDCC 09-20 stock-credit row do not give a separate remittance date for the residual. The August and September issuer announcement tables, meeting materials, annual filing and TDCC event were checked. Raw-source hashes, per-event terms and filing timestamps are pinned. [AGM minutes, p. 2](https://www.hiwin.tw/stock/annual_report/2017_%E8%AD%B0%E4%BA%8B%E9%8C%84.pdf) · [Annual report, printed p. 45](https://www.hiwin.tw/stock/annual_report/2017_%E4%B8%AD%E6%96%87%E5%B9%B4%E5%A0%B1.pdf) · [TDCC](https://www.tdcc.com.tw/portal/zh/smWeb/QryPS.aspx) · [Source manifest](EVIDENCE/source-coverage.json)

The 08-31 opening trades and close NAV coincide across the two tested cash-timing alternatives. The closing economic cash does not, so 08-30 remains the last **fully reconciled** close. A diagnostic from that serialized state applied the same common rules, with residual cash posted at either the 08-31 dividend close or the 09-20 stock-credit close. Neither alternative is admitted as the actual date. On 09-01 the treatment has NT$19,801.31 versus NT$19,792.31 confirmed preopen buying power. The 3071 buy changes from 1,025.051845 to 1,024.585943 modeled shares. The resulting book also changes same-day sell quantities. The original funding arm is identical in both diagnostic runs because its residual is zero. These paths were followed only through 09-20 to test materiality. [Sensitivity and first changed fills](EVIDENCE/2049-cash-sensitivity.json)

The decision required to extend the admitted comparison is to obtain an issuer or transfer-agent record identifying the fractional cash remittance date. Choosing a modeled date requires a separate decision to accept and label a proxy that changes the trade path. The batch screened both venues across 2017–2025, with 10,653 cash, seven cash/stock and one pre-credit subscription term admitted where corroborated. That source batch prepares further exposure screening. It does not establish later holdings, returns or completeness of later company actions for this pair.

## Reproduction

From the 002 checkout with the retained research data and Python research environment, run:

```powershell
$env:PYTHONPATH='.'
python -B -m CODE.job5.native_v5_t2_paired_fullwindow --out DATA/local/job5-native-v5-t2-paired-fullwindow/final
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110/EVIDENCE/verify-paired.py
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110/EVIDENCE/verify-restart.py
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110/EVIDENCE/2049-sensitivity.py
python -S -B -m unittest discover -s tests -p test_native_v5_t2_paired_fullwindow.py
python -S -B tools/run_dispatch_checks.py --repo .
```

The main runner validates the retained source pins, event batch hash and earlier checkpoint and ledger before running. The source builder is included for environments with the hashed public raw files. The packed event batch is sufficient for replay with the original retained engine data. Only unpickle the repository-bound checkpoint after verifying its trusted SHA-256. Source CI and the source SHA are recorded by the terminal TASK transaction.
