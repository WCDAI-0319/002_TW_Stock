# J5.0 | Original V5 material corporate-action reconciliation

The prior +0.9631 pp CAGR edge **survives in the consolidated modeled comparison**. After the sourced changes the T+2 CAGR difference is **+1.1858 pp**, the ending NAV difference is **NTD 1,945,525.04**, and the signed MDD difference is -1.9249 pp. Each pair uses the original V5, 35 bps per side, the same observed open and Exit clocks, the same G controls, a continuous NTD 1 million starting wallet and all 2,194 matched sessions through 2025-12-31. Ordinary buying-power clocks are the only arm-specific rule. Historical account spendability and fill outcomes remain unverified.

| Scenario | Original terminal NAV / multiple | T+2 terminal NAV / multiple | Original / T+2 CAGR | T+2 CAGR gap | Original / T+2 MDD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Archived custody | 25,423,518.94 / 25.423519x | 27,003,693.82 / 27.003694x | +43.2641% / +44.2271% | +0.9631 pp | -36.1132% / -38.0319% |
| 3071-only correction | 25,153,475.95 / 25.153476x | 27,003,693.82 / 27.003694x | +43.0942% / +44.2271% | +1.1330 pp | -36.1040% / -38.0319% |
| Consolidated correction | 25,243,958.69 / 25.243959x | 27,189,483.73 / 27.189484x | +43.1513% / +44.3371% | +1.1858 pp | -36.1128% / -38.0377% |

The separate original frozen as-run reference remains **24.611614x and 42.748358% CAGR**. The archived custody comparator is reused from its immutable ledger. [Archived report](../JOB5-J50-NATIVE-V5-T2-CUSTODY-FULLWINDOW-20261110/REPORT.md)

| Year | Archived original / T+2 | 3071-only original / T+2 | Consolidated original / T+2 | Consolidated T+2 gap |
| --- | ---: | ---: | ---: | ---: |
| 2017 | +35.3041% / +43.3643% | +34.3449% / +43.3643% | +34.3449% / +43.3643% | +9.0194 pp |
| 2018 | +15.4170% / +8.6236% | +15.3665% / +8.6236% | +15.3665% / +8.6236% | -6.7430 pp |
| 2019 | +9.5550% / +17.0944% | +9.5249% / +17.0944% | +9.5226% / +17.2007% | +7.6780 pp |
| 2020 | +192.6743% / +190.6388% | +192.0857% / +190.6388% | +192.7114% / +191.7914% | -0.9200 pp |
| 2021 | +88.9781% / +100.2220% | +88.8875% / +100.2220% | +89.0964% / +100.4946% | +11.3983 pp |
| 2022 | -11.9333% / -12.2644% | -11.9268% / -12.2644% | -11.9294% / -12.2720% | -0.3425 pp |
| 2023 | +42.2529% / +48.6089% | +42.2243% / +48.6089% | +42.2351% / +48.6557% | +6.4206 pp |
| 2024 | +39.2863% / +39.1534% | +39.2685% / +39.1534% | +39.2948% / +39.1795% | -0.1153 pp |
| 2025 | +53.9733% / +40.2627% | +53.9573% / +40.2627% | +53.9775% / +40.2928% | -13.6847 pp |

## First affected state and causal attribution

The exact 161-session 2017-08-30 checkpoint carried the two wallets, open claims, trade and settlement obligations, eligibility and decision state. The earlier 3071 delivery entry on 2017-08-30 had no held old lots in either arm. The 2049 fractional-cash convention was reapplied. Both new paths share 621 sessions through 2019-07-17, the session before the first additional stock entitlement. The archived ledger, positions, trades, rights, reservations and settlement rows match through the session before the 3071 resumption. [Source and timing policy](EVIDENCE/source-policy.json)

The 3071 stop began 2017-11-16 after the 11-15 eligible close, with no modeled halt trades. The original arm carried 3,425.634179 old shares and received 2,912 whole replacement shares before the 11-27 ordinary open. The 0.4056665 share remainder and NTD 5,132.29 gross refund are separate claims. The issuer announced 11-27 for the refund and TDCC corroborates stock conversion. Individual rounding and available cash remain unverified, so the modeled gross is NAV-only. The T+2 arm had no old-share position. [TPEx venue source](https://www.tpex.org.tw/zh-tw/announce/market/reduction/reference.html) · [TDCC delivery query](https://www.tdcc.com.tw/portal/zh/smWeb/QryPS.aspx)

| Attribution | Original funding | T+2 |
| --- | ---: | ---: |
| 3071 stock value change at the same 11-27 close, NTD | -13,457.22 | No old lots |
| 3071 gross refund NAV at the same close, NTD | 5,132.29 | No old lots |
| 3071 combined fixed-order accounting effect, NTD | -8,324.93 | No old lots |
| First account change vs archived | 2017-11-27 | 2018-11-09, numeric precision |
| First trade change vs archived | 2017-11-27 | 2018-11-09, numeric precision |
| 3071-only terminal change vs archived, NTD | -270,042.99 | 0.00 |
| First batch account change vs 3071-only | 2019-11-12 | 2019-09-12 |
| First batch trade change vs 3071-only | 2019-11-13 | 2019-09-16 |
| Batch terminal change vs 3071-only, NTD | 90,482.73 | 185,789.91 |

Terminal changes are full order-path reruns. They include downstream differences in buys, trims, corporate claims and fees. The fixed-order valuation comparison above holds the 11-27 replacement quote constant for both counts and includes only the priced refund reference.
Removing the unchanged 3071 gross refund reference from the 3071-only terminal difference leaves an original-arm path and induced-mark difference of NTD -275,175.27.
For T+2 the 3071-only run matches all 20,777 action identities and other nonnumeric fields against the archived arm. The largest numeric-field difference is below 0.000001. The first precision difference comes from recomputing 2027 lot allocations from the actual wallet.

The four added 5263, 2640, 6016 and 6441 stock-delivery clocks come from TDCC and match prior issuer and venue rates. Only entitled whole ordinary shares become available after the evidenced close and the existing holding-capacity check. Unverified fraction cash stays pending. The 2027 subscription was recomputed from each arm's actual cum-right lots. The original arm paid for 433 shares and the T+2 arm for 442. The 10-18 certificate credit and 11-08 close conversion remain fixed. Inherited Exit clocks and first possible ordinary fills are tracked for each lot. [Settlement and Exit witnesses](EVIDENCE/reconciliation.json)

## Remaining material uncertainty

The consolidated register holds **28 pending entries** across the actual new paths. The issuer-confirmed aggregate 6276 refund date does not establish an individual spendable credit. The 7734 cash payment and whole-stock entitlement remain separately identified, with no matched TDCC stock release by the cutoff. A blank or zero quantified component leaves unverified claims open.
The largest priced residuals by observed peak are the 7734 stock claim at NTD 231,660, the 6276 refund at NTD 6,606 and the 3071 gross refund reference at NTD 5,132.29.

Removing recorded restricted marks while keeping orders fixed gives a T+2 ending NAV gap of **NTD 2,139,644.33** and a CAGR gap of **+1.3088 pp**. This tests priced custody marks. It does not bound reallocation if uncertain rights, cash timing or required exit availability changes historical orders. The funding conclusion remains conditional on the recorded scenarios. [Prioritized exception register](EVIDENCE/exception-register.json)

## Independent acceptance

The 3071-only and consolidated ledgers each independently passed checks over 2,194 days. The consolidated check reconciled 43,097 native actions, 11,186 T+2 reservations and 2,014 settlement postings. It rebooks signed flows, shares, rights payments, fees, cash and bank buckets, order limits and NAV. Both paths preserve the eight year-boundary wallet carries with zero injected cash, a common G series, 15-name capacity and inherited Exit clocks. The original predecessor and the fork prefixes match exactly. Exact source CI is bound in the terminal TASK. [Consolidated accounting check](EVIDENCE/consolidated-accounting.json) · [3071-only accounting check](EVIDENCE/3071-only-accounting.json)

Reproduction commands use the pinned local V5 source data and PowerShell.

```powershell
$env:PYTHONPATH='.'
python -B -m CODE.job5.native_v5_t2_material_reconciliation shared
$fork = (Get-Content -Raw DATA/local/job5-native-v5-t2-material-reconciliation/shared/checkpoint-receipt.json | ConvertFrom-Json).checkpoint_sha256
python -B -m CODE.job5.native_v5_t2_material_reconciliation 3071-only --shared-sha $fork
python -B -m CODE.job5.native_v5_t2_material_reconciliation consolidated --shared-sha $fork
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-MATERIAL-RECONCILIATION-20261110/EVIDENCE/verify-reconciled-ledger.py DATA/local/job5-native-v5-t2-material-reconciliation/3071-only
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-MATERIAL-RECONCILIATION-20261110/EVIDENCE/verify-reconciled-ledger.py DATA/local/job5-native-v5-t2-material-reconciliation/consolidated
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-MATERIAL-RECONCILIATION-20261110/EVIDENCE/analyze-reconciliation.py DATA/local/job5-native-v5-t2-material-reconciliation
```

[Artifact hashes and comparison summaries](EVIDENCE/artifact-index.json)
