# J5.0 — V5-derived preopen 35 bps and T+2 replay

## Scope and decision clock

This work uses the fixed V5 W13 control inputs and initial empty NT$1,000,000 account. It reuses the retained decision partitions, native MAIN identity and causal exit records, original score and routing configuration, incumbent G ledger, and the existing 002 settlement calendar. The input partition and event-file hashes are in [the machine summary](EVIDENCE/preopen-replay-summary.json). The 0050 series is the existing hash-checked reinvested benchmark, normalized to the same first session. The legacy 35 bps path is the archived control from `f9dc90460aab1edc6d1088d1bc1a516325edbc5a`. Its saved ledger hash is verified on reuse. T+2 policy reuses `d4ff669cf4b1d74a0b410e7b16db368c58f1f12d`.

Each account freezes orders from the preceding retained `DATE_CLOSE` snapshot and its own prior bank, holdings and confirmed trade settlement buckets. Prior-close marks set share targets and research bounds at ±10%, rounded inward to the equity tick. Buy reservations include 35 bps on limit notional. The confirmed mode nets only previously known trade receivables, subject to every earlier due obligation. The settled-cash mode subtracts unpaid buy obligations from cash and excludes pending sale credits. The two accounts have independent fills and positions. The same session's sales cannot fund its buys.

SPEC separates board and odd lots and places required G sell tickets ahead of buys. A planned G reduction defers buys even when the sell later fails to fill. For the prior-price preview only, the adapter retries with the routine band set to zero when that preview would retain more than 15 names. Actual fills always enforce the 15-name limit. Native released lots sell first, followed by integer proportional allocation for other reductions. Where a buy and sale would both be requested for the same instrument, the pending exit takes priority.

The execution phase uses observed open for board lots and ordinary observed close as a proxy for late odd-lot pricing. A fixed 1% shared daily volume cap limits fills, and the proxy rejects an adverse one-price bar at the bound. Daily volume is observed during execution evaluation and never sizes the preopen order. This convention does not simulate auction depth, queue position, or intraday path, and it can fill less than the historical legacy model. The adapter defers all tickets for an instrument on its observed corporate-action date because prior-close bounds have not been adjusted for the event. A held event requires admitted terms before the session can run.

Cash dividends accrue on the ex-date against entitled shares and enter modeled bank cash after the payment session closes. The next modeled preopen is the earliest buying-power use. Gross amounts exclude investor-specific deductions, broker posting time, and payout rounding. The manifest records which dates came directly from an issuer and which came from a contemporary announcement reproduction and cross-check. [Cash rights sources](EVIDENCE/admitted-cash-rights.json)

## March witnesses

- **2017-03-14 / 3362.** The prior mark is NT$35.30, from the 2017-03-13 close, with revenue available that day. The frozen buy limit is NT$38.80. Both paths fill 1,000 board shares at NT$36.30 and 887 odd shares at the modeled NT$36.00 close. The fees are NT$127.05 and NT$111.762. Total day reservations are NT$564,745.41495 and day payables are NT$453,591.6336, due 2017-03-16. Bank remains NT$1,000,000 until posting.
- **2017-03-15 / 3362.** The prior mark is NT$36.00 and the frozen limit is NT$39.60. Both paths buy 203 odd shares at NT$36.60 with NT$26.0043 fees, due 2017-03-17. Each path enters with NT$546,408.3664 buying power, reserves NT$338,213.55879 and ends with NT$704,386.25325 total pending trade payables and zero trade receivables. After the first payable posts on 2017-03-16, bank is NT$546,408.3664. The archived legacy lower-bound deficit was NT$18,389.34 on March 15 under its different orders.
- **First funding difference.** On 2017-03-17, buying power is NT$184,555.20495 confirmed versus NT$151,213.80970 settled, with no new buys because of required G priority. The first differing reservations and positions appear on 2017-03-20. The same NT$295,613.74675 preopen bank supports NT$351,820.32085 confirmed buying power versus NT$151,213.80970 settled. Reservations are NT$162,175.263705 versus NT$151,203.998205 and the resulting 8176 position is 3,366 versus 2,612 shares.

## Matched results

Both paths began on 2017-01-03. Benchmark wealth is indexed to NT$1 million. Fees are included in each modeled path's NAV. There is no supported full-year return or CAGR.

| Span | Path | Terminal wealth (NT$) | Return | Max drawdown |
|---|---|---:|---:|---:|
| Q1 · 57 sessions to Mar 31 | Confirmed preopen | 1,008,645.69 | +0.86% | -7.25% |
| Q1 · 57 sessions to Mar 31 | Settled cash | 1,008,069.21 | +0.81% | -7.21% |
| Q1 · 57 sessions to Mar 31 | Archived legacy 35 bps | 1,028,883.45 | +2.89% | -6.60% |
| Q1 · 57 sessions to Mar 31 | 0050 | 1,049,321.31 | +4.93% | -2.57% |
| Common · 148 sessions to Aug 11 | Confirmed preopen | 1,030,443.98 | +3.04% | -10.54% |
| Common · 148 sessions to Aug 11 | Settled cash | 1,032,553.59 | +3.26% | -10.07% |
| Common · 148 sessions to Aug 11 | Archived legacy 35 bps | 964,803.76 | -3.52% | -14.85% |
| Common · 148 sessions to Aug 11 | 0050 | 1,166,770.40 | +16.68% | -2.80% |

## Funding and corporate actions

| Through Aug 11 | Confirmed preopen | Settled cash |
|---|---:|---:|
| Full fills | 1,056 | 1,022 |
| Partial fills | 78 | 89 |
| Unfilled submitted | 287 | 205 |
| Deferred before submission | 472 | 263 |
| Buying-power reductions | 146 | 178 |
| Buying-power rejections | 123 | 337 |
| Settlement postings | 103 | 103 |
| Fillable required G tickets beyond 15 | 0 | 0 |
| Total fees (NT$) | 60,675.01 | 56,535.62 |

Both paths posted 2748 on July 19 and 2731 on August 3. Only settled cash owned 2421 at its ex-date and posted its NT$3,750 on July 20. Both held 1617 on July 31, with gross receivables of NT$2,758.79993103 and NT$2,756.39993109 due August 25. These balances remain outside buying power at the August 11 endpoint. The next two open trade buckets are due August 14 and August 15.

## Qualification and next J5.0 checkpoint

The saved results qualify only as a V5-derived research proxy. The partial comparison does not establish original V5 or held250 formal control performance, a broker fill model, or full-span SPEC acceptance. The 2018 fresh-account opening remains blocked by original MAIN and Select075 inputs at the 2017-12-29 decision close, and the formal paired path on 2023-05-25 remains UNKNOWN. 2026 outcomes were not used.

Both paths stop before 2017-08-14 with `HELD_CORPORATE_ACTION_TERMS`. At the 2017-08-11 close the confirmed path held 1,194 shares of 4976 and settled cash held 1,653. The archived TWSE event row shows NT$42.50 before the event and NT$41.41 as the reference price. The issuer's reproduced announcement describes a cash capital increase with 75.9323 eligible new shares per thousand existing shares. The underwriting notice gives a NT$30 subscription price. These terms do not define a model election or how its unexercised or pending entitlement enters NAV. The dividend-only adapter stops before posting August 14, including its trade-settlement bucket. [Issuer notice reproduction](https://news.cnyes.com/news/id/3886613) · [Underwriting notice](https://fsmarket.fbs.com.tw/ECADMIN_Market/Bonus/NBbonus/images/GoodsImages/ResearchFile/20170823082801374.pdf)

The next J5.0 checkpoint is to bind the historical subscription and delivery terms and an ex-ante election and valuation rule for the 4976 rights. Reconcile any subscription debit, the interim entitlement, fractional shares, and the share-credit date against both saved accounts before extending the replay. No zero-rights or automatic-subscription assumption was applied.

## Reproduction

Run from 002 with the retained V5 archives and the saved, hash-verified legacy 35 bps ledger in their existing local locations. The replay writes the account ledgers and the machine summary under the ignored output directory.

```powershell
python -X utf8 -B -m CODE.job5.replay_v5_preopen_35bps --out DATA/local/job5-v5-35bps-t2-preopen-four-rights
```

Summary SHA-256 is `030587bee063c6fe60a986ec38d69d20ef6c85593de8d4f8f79cbf2c9cc84bc4`. Full-ledger SHA-256 values, ticket counts, March snapshots, corporate-action receipts, and pending settlement buckets are in the published summary. An independent saved-ledger reconstruction checked each session's prior decision date, T+2 due date, available cash, limit-price reservation, 35 bps fee, integer holdings, cash and NAV. Both paths preserved the previously saved 118-session prefix.
