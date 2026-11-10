# Original V5 35 bps paired funding | modeled payment clocks

The two books matched **440 of 2,194 trading sessions**, from 2017-01-03 through **2018-10-17**. This adds 279 sessions to the evidence-only predecessor. Its first 161 sessions, actions, orders, rights and settlement journal rows match exactly. The successor is a **model-internal proxy scenario**. Full-window terminal wealth, annual results after the cutoff and nine-year CAGR remain **UNKNOWN**.

Both arms use the pinned V5 FeasibleBandChain, original prices, signal, rank, open, G and Exit rules, 35 bps per trade side and a single continuous NT$1,000,000 starting account. They share the same rights accounting. The T+2 arm limits ordinary buys to capacity from prior confirmed cash and obligations. The original funding arm retains immediate ordinary-trade funding.

| Matched window | Original funding | T+2 | T+2 minus original |
| --- | ---: | ---: | ---: |
| 2017 return | +35.3041% | +43.3643% | +8.0602 pp |
| 2018 return through 10-17 | +30.7128% | +23.4782% | −7.2346 pp |
| Ending NAV | NT$1,768,597.55 | NT$1,770,236.21 | +NT$1,638.65 |
| Ending multiple | 1.768598x | 1.770236x | +0.001639x |
| Maximum drawdown | −20.8431% | −23.4699% | −2.6267 pp |
| Executed fees | NT$401,397.00 | NT$396,031.62 | −NT$5,365.38 |

The independent account audit verifies 8,031 native actions, 393 T+2 settlement postings and 2,307 T+2 buy reservations, with 1,542 filled as planned, 187 capped and 578 skipped. The suffix independently reproduced the exact compressed ledger and boundary without replaying the inherited 161 sessions. The audit reconstructs signed cash flows, share releases, positions, NAV, preopen capacity and end-of-day settlement. Both arms use the same G caps. At the last supported close, the T+2 bank is NT$873,412.08, with NT$52,438.23 in open sale receivables and NT$28,702.00 in open buy obligations. The historical frozen 24.611614x and 42.748358% CAGR remain the as-run full-window reference. See [ledger, source evidence and checkpoints](EVIDENCE/artifact-index.json).

| Event | Modeled clock | Original / T+2 amounts |
| --- | --- | --- |
| 2049 stock-dividend residual | 2017-09-20 stock credit close | NT$0 / NT$9 |
| 8436 stock-dividend residual | 2018-09-14 stock credit close | NT$3 / NT$4 |
| 2027 stock-dividend residual | 2018-09-27 stock credit close | NT$4 / NT$2 |
| 1718 stock-dividend residual | 2018-10-03 stock credit close | NT$9 / NT$7 |
| 1262 cash dividend | 2018-10-01 close, the first session after a verified quarter-end payment bound | NT$272 / NT$275 |

Each timing proxy delays available cash until the stated close. Issuer and market records establish eligibility and rates. The equivalent stock cases use the disclosed whole-dollar par rule, actual stock credit dates and a separate clock for ordinary cash. On 2049 the ordinary cash clock is 2017-08-31, unchanged, and the 2017-09-20 close matches the previously computed late alternative exactly. The earlier alternative changed the 09-01 T+2 purchase of 3071 from 1,024.585943 to 1,025.051845 modeled shares. At the common 2018-10-17 cutoff the selected late alternative added NT$0.68 to T+2 ending NAV relative to the early diagnostic, with no change in the original funding arm. The issuer's reviewed Q3 cash flow for 1262 records NT$49.005m paid by Sunday, 2018-09-30, independently matching its annual statement. The selected next-session close is a conservative funding model. Actual remittance days remain unknown for these proxies. [Proxy policy](EVIDENCE/proxy-policy.json) · [Issuer and exchange source pins](EVIDENCE/additional-terms.json) · [Sensitivity](EVIDENCE/2049-sensitivity-through-cutoff.json)

The first unresolved session is **2018-10-18**, when 2027's paid subscription certificates were credited and listed. This is separate from its 09-27 free ordinary stock distribution. The original funding arm paid NT$18,396 on 09-06 for 438 units, and the T+2 arm paid NT$18,564 on 09-07 for 442 units. Both paid claims remained nonspendable and were marked at the original common close through 10-17. The 10-02 official trading halt used the prior observed close for the paid claim and there was no modeled 2027 trade on the halted day. The paid claims closed at NT$20,148 and NT$20,332, about 1.14% of their respective accounts.

The issuer documents 10-18 certificate listing and 11-08 ordinary conversion. TDCC corroborates paid credit on 10-18. The exchange's public all-market snapshots, odd-lot records, historical notices and monthly lookups across the permitted certificate suffixes did not establish the exact tradable identity, its quote or whether it could use the original common order book. The published common stock tape alone leaves that unresolved. This affects pricing and whether the units can participate in existing G/Exit decisions. A usable historical security record with quote and eligibility, or explicit proof of trading in the ordinary book, would resolve the gap. If that evidence cannot be obtained, continuing requires a separate decision on a custody-through-conversion and valuation convention. Cash-timing authority leaves that instrument decision open. [Boundary and source probes](EVIDENCE/2027-certificate-boundary.json) · [Halt evidence](EVIDENCE/paid-right-halts.json)

To reproduce from the verified predecessor checkout and retained research data:

```powershell
$env:PYTHONPATH='.'
python -B -m CODE.job5.native_v5_t2_proxy_fullwindow
python -B RESULTS/JOB5-J50-NATIVE-V5-T2-PROXY-FULLWINDOW-20261110/EVIDENCE/verify-proxy-ledger.py DATA/local/job5-native-v5-t2-proxy-fullwindow/run
python -S -B -m unittest tests.test_native_v5_t2_paired_fullwindow tests.test_native_v5_t2_proxy_fullwindow
```

The continuation uses a hash-verified saved account, so it performs no portfolio steps in the inherited 161 sessions. The evidence-only entry remains the default when run directly. Source CI is bound to the exact source commit in the terminal TASK.
