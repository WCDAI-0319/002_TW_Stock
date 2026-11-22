"""Independently reconcile the saved benchmark and the task's bound evidence."""

from collections import defaultdict
from decimal import Decimal as D
import re

from benchmark_wallet import HERE, ROOT, START, FIRST, LAST, csv_read, json_read, board_price, cap_limit
from CODE.job5.replay_v5_preopen_35bps import calendars
from tools.dispatch import integrate_subtask


def ticket_debits():
    _, settlement = calendars(ROOT)
    due_by_day = dict(zip(settlement[:-2],settlement[2:],strict=True))
    buckets = defaultdict(list)
    for t in csv_read(HERE / "benchmark-tickets.csv"):
        filled, desired = int(t["shares"]), int(t["requested"])
        assert 0 <= filled <= min(desired, int(t["capacity"]))
        assert t["lane"] in ("ROUND","ODD")
        assert int(t["shares"]) % 1000 == 0 if t["lane"] == "ROUND" else desired < 1000
        assert t["settle_date"] == due_by_day[t["date"]]
        assert D(t["gross_ntd"]) * D(".0035") == D(t["fee_ntd"])
        assert (filled == 0 and not t["modeled_price"]) or (
            filled > 0 and D(t["modeled_price"]) <= D(t["limit"]) and
            filled * D(t["modeled_price"]) == D(t["gross_ntd"]))
        expected = "UNFILLED" if filled == 0 else "FILLED" if filled == desired else "PARTIAL"
        assert t["state"] == expected
        buckets[t["arm"],t["date"]].append(t)
    assert sum(map(len,buckets.values())) == 119
    return buckets


def reconcile_daily():
    tickets = ticket_debits()
    summary = json_read(HERE/"benchmark-comparison.json")
    pending, dividends = defaultdict(dict), defaultdict(dict)
    previous, counts = {}, defaultdict(int)
    units = defaultdict(int)
    known_payment = {row["ex_date"]:(row["payment_date"],D(row["cash_dividend"]))
                     for row in summary["dividends"]}
    for row in csv_read(HERE/"benchmark-daily.csv"):
        arm,date = row["arm"],row["date"]
        trades = tickets.pop((arm,date),[])
        bank = previous.get(arm,START)
        carry = pending[arm]
        cash_rights = dividends[arm]
        assert D(row["pre_open_bank"]) == bank
        disbursement = carry.pop(date,D(0))
        budget = bank - disbursement - sum(carry.values(),D(0))
        assert disbursement == D(row["settled_purchase_debit"])
        assert budget == D(row["available_to_plan"]) >= D(row["reserved"])
        prior_units = units[arm]
        if date in known_payment:
            paid,rate = known_payment[date]
            claim = rate * prior_units
            assert D(row["ex_date_claim"]) == claim and paid not in cash_rights
            cash_rights[paid] = claim
        else:
            assert D(row["ex_date_claim"]) == 0
        due = sum((D(t["gross_ntd"])+D(t["fee_ntd"]) for t in trades),D(0))
        reserved = sum((D(t["limit"])*int(t["requested"])*(1+D(".0035"))
                        for t in trades),D(0))
        assert len(trades)<=2 and reserved==D(row["reserved"]) and D(row["posted_t2_debit"])==due
        if due:
            carry[trades[0]["settle_date"]] = due
        payout = cash_rights.pop(date,D(0))
        assert payout == D(row["credited_dividend"])
        previous[arm] = bank - disbursement + payout
        units[arm] = prior_units * int(row["split_ratio"]) + sum(int(t["shares"]) for t in trades)
        assert units[arm] == int(row["stock_units"])
        assert D(row["bank_close"]) == previous[arm]
        payable = sum(carry.values(),D(0))
        receivable = sum(cash_rights.values(),D(0))
        assert payable == D(row["unsettled_debit"]) and receivable == D(row["outstanding_dividend_claim"])
        stock_value = D(row["valuation_mark"]) * units[arm]
        assert D(row["stock_value"]) == stock_value
        assert previous[arm] - payable + receivable + stock_value == D(row["nav"])
        if row["quote_available"]=="False":
            assert not trades and date in summary["suspensions"]
        if counts[arm] == 0:
            assert date == FIRST
        counts[arm] += 1
        if date == LAST:
            assert not carry and not cash_rights
            assert D(row["nav"]) == D(summary["accounts"][arm]["terminal_nav"])
    assert not tickets and len(counts)==7 and set(counts.values())=={2194}


def verify_stops_and_review():
    report = json_read(HERE/"preopen-materiality.json")
    a=report["first_action"]
    assert D(a["auction_volume"])==4677 and D(a["auction_price"])==D("35.80")
    assert a["sensitivity"]["0.01"]["integer_odd_quantity"] == 46
    assert a["definitive_intent_and_fill"] == report["bounded_2018_opening"]["original_empty_wallet_intent"] == "UNKNOWN"
    r=json_read(HERE/"review.json")
    receipt=integrate_subtask(r["packet"],r["receipt"],native_call=r["call"])
    assert receipt==r["integrated"] and receipt["completion_verified"]
    t=json_read(HERE/"transition-check.json")
    assert t["ordinary_guard"]=="JOB_AUTHORITY_MISMATCH"
    assert t["transition_owner_guard"]=="JOB_TRANSITION_NOT_ALLOWED"
    assert t["job6_authorized"] is False and t["prior_jev"]["requests"]==0
    b=json_read(HERE/"benchmark-comparison.json")
    for r in b["relative"].values():
        assert len(r["modeled_cash_reinvestment"]["years"])==9
        assert r["modeled_cash_reinvestment"]["strict_wins"]<9
    assert not b["uses_2026_outcomes"] and len(json_read(HERE/"robustness.json"))==6
    for file in (HERE.parent/"REPORT.md",HERE/"job6-handoff.md",HERE.parent/"TASK.md"):
        for url in re.findall(r"\]\(([^)]+)\)",file.read_text(encoding="utf-8")):
            assert url.startswith("https://") or (file.parent/url).is_file(), (file,url)


if __name__=="__main__":
    q=dict(open=D("73"), high=D("74"), low=D("72"), close=D("73"))
    for order in (("high","low","close"),("low","high","close")):
        assert board_price(q,D("72"),order) is None
        assert board_price(q,D("72.5"),order)==D("72.5")
        assert board_price(q,D("73.5"),order)==D("73")
    assert cap_limit(D("71.80"))==D("78.95")
    reconcile_daily()
    verify_stops_and_review()
    print("PASS 15,358 daily rows and 119 tickets independently reconciled; both Job 6 refusals and all local evidence links verified.")
