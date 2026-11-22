"""Historical 0050 benchmark with integer tickets and the existing 002 funding rules."""

from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from CODE.job5.execution import ExecutionPolicy, Order, observe_tickets, plan_tickets
from CODE.job5.overall_benchmark import BENCH, PINS
from CODE.job5.replay_v5_preopen_35bps import calendars
from CODE.research.job4_rotation_metrics import _benchmark
from tools.job_authority import markdown_contract

ARCHIVED_CASH = ROOT / "RESULTS/JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109/EVIDENCE/benchmark-2017.json"
STRATEGIES = ROOT / "RESULTS/JOB5-J52-WIN-DRAWDOWN-HANDOFF-20261122/EVIDENCE/comparison.json"
PAYOUTS = BENCH / "0050_distribution_twt49u_reconciliation.csv"
TOTAL_RETURN = BENCH / "0050_total_return_daily_2017_2025.csv"
POLICY = HERE / "benchmark-policy.json"
ODD_REPORTS = HERE / "odd-auction-witness.json"
FUND = "0050"
FIRST, LAST = "2017-01-03", "2025-12-31"
START, ZERO = D(1000000), D(0)


def raw_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_read(path):
    return json.loads(path.read_bytes())


def csv_read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def canonical_text_sha(path):
    return hashlib.sha256(path.read_text(encoding="utf-8-sig").encode()).hexdigest()


def write_json(path, payload):
    path.write_text(json.dumps(payload, default=str, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def write_csv(path, data):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def market_number(value):
    return D(value.replace(",", "").strip())


def roc_day(text):
    year, month, day = text.split("/")
    return f"{int(year) + 1911:04d}-{int(month):02d}-{int(day):02d}"


def source_market():
    result = {}
    pins = {}
    for entry in csv_read(ROOT / BENCH / "official_source_provenance.csv"):
        path = ROOT / BENCH / entry["path"]
        actual = raw_sha(path)
        assert actual == entry["sha256"], (path, actual, entry["sha256"])
        pins[path.relative_to(ROOT).as_posix()] = actual
        if entry["source_kind"] != "TWSE_STOCK_DAY":
            continue
        official = json_read(path)
        assert official["stat"] == "OK"
        for row in official["data"]:
            columns = dict(zip(official["fields"][:9], row[:9], strict=True))
            date = roc_day(columns["日期"])
            levels = tuple(market_number(columns[n]) for n in ("開盤價", "最高價", "最低價", "收盤價"))
            open_, high, low, close = levels
            assert date not in result and FIRST <= date <= LAST
            assert 0 < low <= open_ <= high and low <= close <= high
            result[date] = dict(zip(("open", "high", "low", "close"), levels),
                                volume=int(market_number(columns["成交股數"])))
    assert len(result) == 2189
    return result, pins


def auction_inputs(sessions, payouts):
    orders = [sessions[0], *(sessions[bisect_right(sessions, pay)] for pay, _ in payouts.values())]
    official = json_read(ODD_REPORTS)
    assert set(official) == set(orders)
    old = json_read(ARCHIVED_CASH)
    first = official[FIRST]
    assert first["row"] == old["odd_row"] and first["raw_sha256"] == PINS[next(
        path for path in PINS if path.name == "twse-odd-20170103.json")]
    facts = {}
    for day, archive in official.items():
        if archive["state"] not in ("OBSERVED", "NO_REPORTED_PRINT"):
            facts[day] = None
            continue
        assert archive["response_date"] == day.replace("-", "")
        row = archive["row"]
        if row is None:
            facts[day] = (0, None)
            continue
        assert row[0].strip() == FUND and "股數" in archive["public_fields"][2]
        facts[day] = (int(market_number(row[2])), market_number(row[5]))
        assert facts[day][0] > 0 and facts[day][1] > 0
    return set(orders), facts


def cap_limit(previous):
    high = previous * D("1.10")
    tick = D(".01") if high < 50 else D(".05")
    return int(high / tick) * tick


def board_price(quote, price_limit, sequence):
    if quote["open"] <= price_limit:
        return quote["open"]
    # A touch alone gives no fill at a chosen price. There is one resting buy,
    # so the first strictly lower ordinary print is sufficient for this model.
    for key in sequence:
        if quote[key] < price_limit:
            return price_limit
    return None


def tickets(policy, cash, price_limit, quote, odd, fraction, sequence, allow_odd):
    quantity = int(cash / (price_limit + policy.fee(price_limit)))
    if quantity < 1:
        return ZERO, [], ZERO, 0
    plan = plan_tickets(policy, [Order(FUND, "BUY", quantity, price_limit, 1000)], cash)
    assert not plan.deferred
    odd_volume, odd_price = odd if odd is not None else (0, None)
    board_volume = quote["volume"] - odd_volume
    assert board_volume >= 0
    fill_rows = []
    for ticket in plan.tickets:
        price = board_price(quote, price_limit, sequence) if ticket.lot == "ROUND" else odd_price
        capacity = (int(board_volume * fraction) // 1000 * 1000
                    if ticket.lot == "ROUND" else int(odd_volume * fraction) if allow_odd else 0)
        filled = min(ticket.shares, capacity) if price is not None and price <= price_limit else 0
        gross = price * filled if filled else ZERO
        fill_rows.append(dict(lane=ticket.lot, limit=price_limit, requested=ticket.shares, capacity=capacity,
                     modeled_price=price if filled else None, shares=filled, gross_ntd=gross,
                     fee_ntd=policy.fee(gross), state="FILLED" if filled == ticket.shares else "PARTIAL" if filled else
                     "ODD_INPUT_UNKNOWN" if odd is None and ticket.lot == "ODD" else "UNFILLED"))
    observed = observe_tickets(plan, {i: row["shares"] for i, row in enumerate(fill_rows)})
    assert len(fill_rows) <= policy.daily_ticket_target and observed["required_g_tickets"] == 0
    due = sum((x["gross_ntd"] + x["fee_ntd"] for x in fill_rows), ZERO)
    assert ZERO <= due <= plan.reserved_buying_power <= cash
    return due, fill_rows, plan.reserved_buying_power, sum(x["shares"] for x in fill_rows)


def replay(name, policy, days, maturity, market, payouts, splits, orders, odd, fraction, sequence,
           *, reinvest, allow_odd, strict_odd):
    bank, mark, units = START, None, 0
    debt, claims = defaultdict(D), defaultdict(D)
    daily, fills = [], []
    stop = None
    for day in days:
        before = bank
        matured = debt.pop(day, ZERO)
        bank -= matured
        split = splits.get(day, 1)
        units_before_split = units
        units *= split
        cash_before_order = bank - sum(debt.values(), ZERO)
        assert cash_before_order >= 0

        entitlement = ZERO
        if day in payouts:
            pay, rate = payouts[day]
            entitlement = units * rate
            assert pay > day
            claims[pay] += entitlement

        quote = market.get(day)
        reserved = posted = ZERO
        traded = 0
        if day in orders and (day == FIRST or reinvest):
            assert quote and day not in splits and day not in payouts
            if strict_odd and odd[day] is None:
                stop = dict(date=day, reason="OFFICIAL_ODD_AUCTION_SOURCE_UNVERIFIED")
                break
            limit = D("78.95") if day == FIRST else cap_limit(mark)
            posted, fill, reserved, traded = tickets(policy, cash_before_order, limit, quote, odd[day],
                                                    fraction, sequence, allow_odd)
            if posted:
                debt[maturity[day]] += posted
            fills.extend(dict(date=day, settle_date=maturity[day], cash_before_order=cash_before_order,
                              prior_close=mark, **line) for line in fill)

        units += traded
        payment = claims.pop(day, ZERO)
        bank += payment
        previous_mark = mark
        mark = quote["close"] if quote else previous_mark
        assert bank >= 0 and mark is not None and units >= 0
        pending, future = sum(debt.values(), ZERO), sum(claims.values(), ZERO)
        nav = bank - pending + future + units * mark
        daily.append(dict(arm=name, date=day, quote_available=quote is not None,
                     valuation_mark=mark, pre_open_bank=before, settled_purchase_debit=matured,
                     available_to_plan=cash_before_order, reserved=reserved, posted_t2_debit=posted,
                     credited_dividend=payment, ex_date_claim=entitlement, bank_close=bank,
                     unsettled_debit=pending, outstanding_dividend_claim=future,
                     prior_split_units=units_before_split, split_ratio=split, filled_units=traded,
                     stock_units=units, stock_value=units * mark, nav=nav))
    if stop is None:
        assert not debt and not claims
    return daily, fills, stop


def stats(rows, *, start=START):
    result, annual, peak, trough = {}, {}, start, 0
    max_depth, prior, peak_day, drop_peak = ZERO, start, rows[0]["date"], rows[0]["date"]
    for idx, row in enumerate(rows):
        nav = row["nav"]
        if nav > peak:
            peak, peak_day = nav, row["date"]
        depth = nav / peak - 1
        if depth < max_depth:
            max_depth, trough, drop_peak = depth, idx, peak_day
            drop_peak_nav = peak
        annual[row["date"][:4]] = nav
    changes = {}
    for y, mark in annual.items():
        changes[y] = mark / prior - 1
        prior = mark
    recovered = next((i for i in range(trough+1,len(rows)) if rows[i]["nav"] >= drop_peak_nav), None) if max_depth else None
    result.update(terminal_nav=rows[-1]["nav"], terminal_multiple=rows[-1]["nav"]/start,
        cagr=float(rows[-1]["nav"]/start) ** (1 / len(annual)) - 1 if rows[-1]["date"] == LAST else None,
        mdd=max_depth, peak=drop_peak, trough=rows[trough]["date"],
        recovered=rows[recovered]["date"] if recovered is not None else None,
        sessions_from_trough=recovered-trough if recovered is not None else len(rows)-1-trough,
        annual_returns=changes, sessions=len(rows), first=rows[0]["date"], last=rows[-1]["date"])
    return result


def comparison(bench_stats, index, archived):
    result = {}
    for arm, record in archived["accounts"].items():
        groups = {}
        for label, series in (("gross_total_return", index["annual_returns"]),
                              ("modeled_cash_reinvestment", bench_stats["annual_returns"])):
            wins = 0
            rows = {}
            for year, value in record["annual"].items():
                if year not in series or (label == "modeled_cash_reinvestment" and
                                          bench_stats["last"][:4] == year and bench_stats["last"] != value["last"]):
                    continue
                observed = D(str(value["return_fraction"]))
                relative = observed - series[year]
                rows[year] = dict(strategy=observed, benchmark=series[year], gap_pp=relative*100)
                wins += relative > 0
            groups[label] = dict(years=rows, strict_wins=wins)
        result[arm] = groups
    return result


def main():
    rule = json_read(POLICY)
    assert (rule["cash_start_ntd"], rule["side_fee_bps"], rule["settlement_sessions"]) == (1000000, 35, 2)
    policy = ExecutionPolicy.from_spec(markdown_contract(ROOT / "CENTRAL/SPEC.md", "project-governance"), "JOB5")
    assert (policy.friction_bps_per_side, policy.settlement_sessions, policy.daily_ticket_target) == (35, 2, 15)
    starting_ref = json_read(HERE / "starting-reference.json")
    assert starting_ref["date"] == "2016-12-30" and starting_ref["row"][0] == "105/12/30"
    assert starting_ref["fields"][6] == "收盤價"
    assert cap_limit(market_number(starting_ref["row"][6])) == D(rule["first_order_limit_ntd"])
    assert canonical_text_sha(POLICY) == "8dfe06a3a5c77ba267d39eb06c5be4c8e1af7af424d17610a0c51d2d29567bea"
    market, source_pins = source_market()
    payout_rows = csv_read(ROOT/PAYOUTS)
    for file in (PAYOUTS, TOTAL_RETURN):
        source_pins[file.as_posix()] = raw_sha(ROOT/file)
        assert source_pins[file.as_posix()] == PINS[file]
    payouts = {row["ex_date"]: (row["payment_date"], D(row["cash_dividend"])) for row in payout_rows}
    splits = {row["date"]: int(D(row["split_ratio"])) for row in csv_read(ROOT/TOTAL_RETURN)
              if D(row["split_ratio"]) != 1}
    assert splits == {"2025-06-18": 4} and len(payouts) == 18
    days, settlement = calendars(ROOT)
    maturity = dict(zip(settlement[:-2], settlement[2:], strict=True))
    assert maturity[FIRST] == "2017-01-05" and days[-1] == LAST
    holds = [d for d in days if d not in market]
    assert holds == ["2025-06-11", "2025-06-12", "2025-06-13", "2025-06-16", "2025-06-17"]
    assert all(pay in days for pay, _ in payouts.values()) and set(payouts) <= market.keys()
    daily_index = _benchmark(ROOT, days)
    assert sum(daily_index.is_suspension_carry) == 5
    total_return = stats([dict(date=d, nav=START*D(str(n)))
                          for d, n in zip(days, daily_index.normalized_nav, strict=True)])
    orders, odd = auction_inputs(days, payouts)

    # Both barrier orders produce the same outcome for a single, resting buy.
    studies = (
        ("initial_1pct_cash_only", D(".01"), ("high", "low", "close"), False, True, True),
        ("initial_1pct_round_only", D(".01"), ("high", "low", "close"), False, False, True),
        ("reinvest_1pct_ohlc", D(".01"), ("high", "low", "close"), True, True, True),
        ("reinvest_1pct_olhc", D(".01"), ("low", "high", "close"), True, True, True),
        ("reinvest_half_pct", D(".005"), ("high", "low", "close"), True, True, True),
        ("reinvest_2pct", D(".02"), ("high", "low", "close"), True, True, True),
        ("reinvest_1pct_no_odd", D(".01"), ("high", "low", "close"), True, False, False),
    )
    result, detail, trade_rows, modeled = {}, [], [], {}
    for name, cap, sequence, reinvest, allow_odd, strict_odd in studies:
        ledger, trades, stop = replay(name, policy, days, maturity, market, payouts, splits, orders, odd,
                                     cap, sequence, reinvest=reinvest, allow_odd=allow_odd, strict_odd=strict_odd)
        review = stats(ledger)
        review.update(stop=stop, submitted=len(trades), ticket_states=Counter(x["state"] for x in trades),
                      units=ledger[-1]["stock_units"], cash=ledger[-1]["bank_close"],
                      dividend_cash_ntd=sum((x["credited_dividend"] for x in ledger), ZERO),
                      gross_ntd=sum((x["gross_ntd"] for x in trades), ZERO),
                      fees_ntd=sum((x["fee_ntd"] for x in trades), ZERO))
        result[name] = review
        detail.extend(ledger)
        trade_rows.extend(dict(arm=name, **t) for t in trades)
        modeled[name] = [row["nav"] for row in ledger]
    assert modeled["reinvest_1pct_ohlc"] == modeled["reinvest_1pct_olhc"]
    old = json_read(ARCHIVED_CASH)["results"]
    for name, odd_quantity in (("initial_1pct_cash_only","64"), ("initial_1pct_round_only","0")):
        reference = old[odd_quantity]["checkpoints"][LAST]
        assert result[name]["terminal_nav"] == D(reference["nav"])
        assert result[name]["mdd"] == D(reference["max_drawdown"])
        assert result[name]["annual_returns"] == {y:D(n) for y,n in reference["annual_or_partial_return"].items()}

    prior = json_read(STRATEGIES)
    assert prior["sessions"] == len(days) and prior["uses_2026_outcomes"] is False and prior["side_fee_bps"] == 35
    assert len(prior["accounts"]) == 13
    summary = dict(history=[FIRST,LAST], source_pins=source_pins,
                  policy_sha256_utf8_lf=canonical_text_sha(POLICY), settlements_through=settlement[-1],
                  auction_witness_sha256_utf8_lf=canonical_text_sha(ODD_REPORTS),
                  starting_reference_sha256_utf8_lf=canonical_text_sha(HERE / "starting-reference.json"),
                  prior_accounts_sha256_utf8_lf=canonical_text_sha(STRATEGIES), suspensions=holds,
                  dividends=payout_rows, split=splits, gross_index=total_return, accounts=result,
                  relative=comparison(result["reinvest_1pct_ohlc"],total_return,prior),
                  official_broker_execution="UNKNOWN", uses_2026_outcomes=False)
    write_json(HERE/"benchmark-comparison.json", summary)
    write_csv(HERE/"benchmark-daily.csv", detail)
    write_csv(HERE/"benchmark-tickets.csv", trade_rows)
    print("Checked",len(days),"sessions;",len(orders),"auction observations;",len(detail),
          "daily model rows;",len(trade_rows),"ticket rows.",flush=True)


if __name__=="__main__":
    main()
