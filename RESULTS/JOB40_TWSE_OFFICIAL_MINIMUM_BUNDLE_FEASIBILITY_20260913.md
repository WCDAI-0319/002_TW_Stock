# JOB40 — TWSE/TPEx Official Minimum-Bundle Feasibility

Status: `RESEARCH_COMPLETE_QUOTE_REQUIRED`

Task: `JOB40-TWSE-OFFICIAL-MINIMUM-BUNDLE-FEASIBILITY-20260913`
Period assessed: 2017-01-01 through 2025-12-31
Decision scope: official-source feasibility only; no purchase, subscription, account creation, quote submission, model change, or PIT promotion occurred.

## Decision

The minimum currently identifiable official bundle is a low-cost daily-source family, not an expensive constituent, order-book, or prepared high/low product. Its current public internal-use list-price reference is NT$17,500/month, but no public source establishes the price of a 2017–2025 historical order. It is therefore `QUOTE_FIRST`, not a buy authorization.

The bundle can potentially supply the raw inputs for P1.7–P1.11, P1.15, P2.5, P3.8, P7.3–P7.5, P7.7, and part of P7.9. It cannot by itself cure P1.6 or P7.6 (frozen semantic restrictions), and no public E-Shop listing located in this bounded review proves a historical TWSE market P/E/P/B product for P7.1. Every potential reconstruction remains conditional on frozen semantics, decision-time availability, and the existing audited listing/lifecycle/industry chain.

## Baseline netted out

- Already materialized: P1.1–P1.5, P1.16, P2.5 through 2024-07-11, and P3.1. These are not purchase drivers.
- Semantically unavailable: P1.6 is fail-closed; P7.6 remains recorded with TXO/TX hedge-demand contamination. Neither may be repaired by a product substitution.
- Contract-deferred: P1.12–P1.14 are MVP NA/defer. Do not purchase a concentration/constituent product for them.
- Retained cache is incomplete: the scoped folders contain MI_INDEX, T86, margin, and P3.8 artifacts, but JOB39 certifies only seven schema-valid MI_INDEX objects, seven schema-valid T86 objects, and 1,784 schema-valid margin objects. Folder file counts are not coverage evidence. This does not establish full 2017–2025 source coverage.

## Official product facts

| Provider | Product / identifier | Public fields and usable period | Current internal list price | Decision relevance |
| --- | --- | --- | ---: | --- |
| TWSE | Daily Quotes / A05E | OHLC, volume, value, transactions, issued securities, P/E; daily since 1992-01-04 | 1,000/month | Reconstruct price-based breadth, AD, high/low, turnover paths. |
| TWSE | Up/Down Limit List / A18E (BFT50U) | date, code, limit up/down, reference price, issued/listed shares; daily since 2004-03-01 | 1,500/month | Limits plus point-in-time shares; replaces a need for a costly constituent product. |
| TWSE | Margin Transaction Summary / A03E | security-level margin-purchase and short-sale balances/flows; daily since 2004-03-01 | 1,000/month | Direct P2.5 input and part of P7.5. |
| TWSE | Daily Trading Details of Foreign and Institutional Investors / A23E | security-level foreign/institution buy, sell, net; daily since 2004-10-01 | 1,500/month | Direct P3.8 input. |
| TWSE | Summary of Invested Amount of Foreign Investors / A08E | shares issued, currently held, percentage held; monthly since 2004-03-01 | 1,500/month | TWSE component of P7.9. |
| TPEx | 上櫃股票基本資料 | daily individual-stock quotes, index/summary and T30/T48 files; relevant quote files since 2015-11-16 | 1,000/month | TPEx complement for price, listing and limit inputs. |
| TPEx | 上櫃股票統計資料 | STKOFI, STKPEYIPBR, STKDMARGIN, institutional detail/summary; relevant files since 2010 or 2015 | 10,000/month | TPEx complement for flow, valuation and margin inputs. |

The public product pages set per-month list prices and show historical ordering UX, but do not state the 2017–2025 historical total, whether archives are billed per calendar month, or whether a bulk discount/quote applies. TWSE states a single online order can contain up to five years; TPEx states historical data before the preceding month can be selected. These facts do not authorize multiplying the monthly list price by 108.

## Bundle comparison

| Bundle | Included products | Current internal list-price reference | Potential coverage | Recommendation |
| --- | --- | ---: | --- | --- |
| `MIN_COST_MAX_COVERAGE` | all seven products above | 17,500/month | all feasible price/flow/margin/holding paths; P7.1 and complete P7.9 remain conditional | `QUOTE_FIRST` |
| `MIN_COST_CORE_GAPS` | all except TWSE A08E | 16,000/month | P1 breadth paths, P2.5, P3.8, P7.5 and conditional reconstruction; omits foreign-holding crowding | `QUOTE_FIRST` |
| `NO_EXPENSIVE_REDUNDANCY` | same seven low-cost products; explicitly excludes prepared high/low, TPEx all-trades report, order-book data, and specialty index constituents | 17,500/month | same feasible coverage as maximum bundle | `QUOTE_FIRST`; each exclusion has its own decision below |

## Expensive-product reconstruction test

- Do not buy TWSE Record Highs and Lows (NT$3,000/month; [official product](https://eshop.twse.com.tw/en/product/detail/765ac8c59b6a44eb80d790e53ee92809)): A05E closes plus an audited contemporaneous universe can calculate the frozen rolling high/low construct. `DO_NOT_BUY_RECONSTRUCTABLE`.
- Do not buy the TPEx all-trades report (STKRPQSTK, NT$50,000/month; [official product](https://eshop.tpex.org.tw/zh/product/detail/E982FB3B7484B8AD66AF83E6F31F0CDB)) or TWSE Order Book Log (H1E, NT$10,000/month; [official product](https://eshop.twse.com.tw/en/product/detail/000000006795e6940167a13bd382003f)): neither is needed by an original TW-G3 consumer when end-of-day quote, balance, and institutional files suffice. `DO_NOT_BUY_NO_INCREMENTAL_VALUE`.
- Do not buy the TWSE Semiconductor Industry Index Constituents File (NT$30,000/month; [official product](https://eshop.twse.com.tw/en/product/detail/000000008a9d693c018b46021f860095)): it begins 2023-11-01, misses most of the period, and is a sector index rather than a full-market concentration source. `DO_NOT_BUY_NO_INCREMENTAL_VALUE`.
- Conditional reconstruction of P7.3/P7.4 uses daily price plus issued shares and the existing audited listing/lifecycle/industry intervals. It must fail closed unless the TPEx field dictionary and every decision-time join preserve original denominator, membership, taxonomy, and availability timing.

## User decision table

| Item | Status | Reason |
| --- | --- | --- |
| Seven-product official raw bundle | `QUOTE_FIRST` | Historical 2017–2025 order total, delivery, and field-version coverage are not publicly priced. |
| TWSE Record Highs and Lows | `DO_NOT_BUY_RECONSTRUCTABLE` | Daily quotes and the approved universe can reproduce the required rolling measures. |
| TPEx all-trades reports and TWSE order-book data | `DO_NOT_BUY_NO_INCREMENTAL_VALUE` | They exceed the frozen EOD input requirement. |
| TWSE semiconductor constituent file | `DO_NOT_BUY_NO_INCREMENTAL_VALUE` | Starts in 2023 and does not establish the full-market historical construct. |
| P1.6 / P7.6 | `DO_NOT_BUY_NO_INCREMENTAL_VALUE` | Contractual semantic restrictions, not an absent product. |
| Historical TWSE market P/E/P/B for P7.1 | `UNRESOLVED_NO_OFFICIAL_PRODUCT` | No matching public product was identified; ask the consolidated inquiry rather than infer a substitute. |

## Evidence

- [TWSE Daily Quotes](https://eshop.twse.com.tw/en/product/detail/ef7b7785e2cb4793baca3644c8a74d4e)
- [TWSE Up/Down Limit List](https://eshop.twse.com.tw/en/product/detail/ef0142bc23a14aa0b1543f0fb37c497d)
- [TWSE Margin Transaction Summary](https://eshop.twse.com.tw/en/product/detail/b97250fdaacf42a299612595781e0eea)
- [TWSE Daily Foreign/Institutional Trading](https://eshop.twse.com.tw/en/product/detail/6edec1b6e62345cb9f1244acbbcefae0)
- [TWSE Foreign Holdings Summary](https://eshop.twse.com.tw/en/product/detail/02ef8b0a9b884e4b8397fa4cb441fd94)
- [TPEx basic-stock product](https://eshop.tpex.org.tw/zh/product/detail/BCDDCDFD315841EC011ED99B91DD528E)
- [TPEx stock-statistics product](https://eshop.tpex.org.tw/zh/product/detail/703BD71401F177340A45B08188F82BAD)

Machine-readable matrix: `RESULTS/JOB40_TWSE_OFFICIAL_PRODUCT_FIELD_SENSOR_MATRIX_20260913.csv`
Machine-readable bundle comparison: `RESULTS/JOB40_TWSE_OFFICIAL_BUNDLE_COMPARISON_20260913.json`
Non-binding inquiry: `RESULTS/JOB40_TWSE_TPEX_CONSOLIDATED_INQUIRY_DRAFT_20260913.md`
