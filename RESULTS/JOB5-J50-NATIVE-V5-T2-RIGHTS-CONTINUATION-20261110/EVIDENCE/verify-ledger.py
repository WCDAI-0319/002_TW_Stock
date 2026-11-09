from collections import defaultdict
from decimal import Decimal as D, getcontext
import json
from math import isclose
from pathlib import Path

from CODE.job5.audit_2018_v5_funding import buying_power
from CODE.job5.replay_v5_preopen_35bps import calendars, write

getcontext().prec = 60
root = Path("DATA/local/job5-native-v5-t2-continuation/run")
bundle = json.loads((root/"reconciled.json").read_bytes())
daily = bundle["daily"]
all_dates, settle = calendars(Path.cwd())
assert [r["date"] for r in daily] == all_dates[:len(daily)]
assert bundle["summary"]["excluded_sessions"] == len(all_dates) - len(daily)
orders, actions, postings = [defaultdict(list) for _ in range(3)]
for target, source, key in ((orders,"orders","date"), (actions,"actions","execution_date"),
                             (postings,"settlement_postings","date")):
    for row in bundle[source]:
        target[row[key]].append(row)
bank, rounding, pending = D(1000000), D(0), {}
positions = defaultdict(float)
checked_buys = 0
max_position_delta = 0.
for row, pos, native in zip(daily,bundle["positions"],bundle["native_daily"],strict=True):
    day = row["date"]
    due = settle[settle.index(day)+2]
    assert day == pos["date"] == native["date"] and due == row["due"]
    earlier = sorted(d for d in pending if d < day)
    expected_posting_dates = earlier + ([day] if day in pending else [])
    assert [p["due"] for p in postings[day]] == expected_posting_dates
    for p in postings[day]:
        if p["phase"] == "BEFORE_OPEN":
            pair = pending.pop(p["due"])
            assert pair == (D(p["receivable"]), D(p["payable"]))
            assert bank == D(p["bank_before"])
            bank += pair[0] - pair[1]
            assert bank >= 0 and bank == D(p["bank_after"])
    assert bank == D(row["bank_preopen"])
    assert pending == {k:tuple(map(D,v)) for k,v in row["preopen_pending"].items()}
    cash_power = buying_power(bank, pending, due)
    assert cash_power == D(row["confirmed_power"])
    reserved = D(0)
    actual_buys = iter([a for a in actions[day] if a.get("direction")=="BUY"])
    for ticket in orders[day]:
        assert ticket["due"] == due and D(ticket["before"]) == cash_power-reserved
        cost = D(str(ticket["filled_gross"])) + D(str(ticket["fee"]))
        assert cost == D(ticket["reserved"])
        assert 0 <= ticket["filled_qty"] <= ticket["planned_qty"]
        reserved += cost
        assert cash_power-reserved == D(ticket["after"]) >= 0
        if ticket["filled_qty"]:
            action = next(actual_buys)
            assert (action["code"],action["price"],action["delta_quantity"],action["notional"]) == (
                ticket["code"],ticket["price"],ticket["filled_qty"],ticket["filled_gross"])
            checked_buys += 1
    assert next(actual_buys,None) is None
    assert reserved == D(row["reserved"]) <= cash_power
    credit, debit, fees = D(0), D(0), D(0)
    for t in actions[day]:
        gross, fee = D(str(t["notional"])), D(str(t["fees"]))
        assert abs(fee-gross*D(".0035")) < D(".0000001")
        fees += fee
        if t.get("direction")=="BUY":
            debit += gross + fee
            positions[t["code"]] += t["delta_quantity"]
        else:
            credit += gross - fee
            positions[t["code"]] += t["delta_quantity"] if "delta_quantity" in t else -t["quantity"]
    assert abs(fees-D(str(native["fees"]))) < D(".000001")
    assert credit == D(row["sell_credit"]) and debit == D(row["buy_debit"]) == reserved
    if credit or debit:
        p = pending.get(due, (D(0),D(0)))
        pending[due] = p[0]+credit,p[1]+debit
    for p in postings[day]:
        if p["phase"]=="CLOSE":
            assert p["due"] == day
            pair = pending.pop(day)
            assert pair == (D(p["receivable"]), D(p["payable"]))
            assert bank == D(p["bank_before"])
            bank += pair[0] - pair[1]
            assert bank >= 0 and bank == D(p["bank_after"])
    assert bank == D(row["bank_close"])
    assert pending == {k:tuple(map(D,v)) for k,v in row["closing_pending"].items()}
    recv = sum((r for r,_ in pending.values()), D(0))
    pay = sum((p for _,p in pending.values()), D(0))
    assert recv == D(row["receivable"]) and pay == D(row["payable"])
    rounding += D(row["rounding_delta"])
    assert rounding == D(row["rounding_total"])
    cash = bank + recv - pay + rounding
    assert cash == D(row["economic_cash"]) == D(str(native["cash"]))
    assert isclose(float(cash) + row["stocks"], native["nav"], rel_tol=1e-12, abs_tol=1e-6)
    for code in positions.keys() | pos["positions"].keys():
        difference = abs(positions[code]-pos["positions"].get(code,0.))
        assert difference <= 1e-7, (day,code,difference)
        max_position_delta = max(max_position_delta,difference)
    assert row["G_cap"] == row["reference_G_cap"]
assert pending == {k:tuple(map(D,v)) for k,v in bundle["summary"]["terminal_pending"].items()}
out = dict(status="PASS",dates=len(daily),through=daily[-1]["date"],all_native_actions=sum(map(len,actions.values())),
           executed_buys=checked_buys,settlement_postings=sum(map(len,postings.values())),
           max_position_absolute_difference=max_position_delta,
           max_native_cash_rounding=max(abs(D(r["rounding_delta"])) for r in daily),
           terminal_pending=pending,terminal_bank=str(bank))
write(root/"independent-accounting-check.json",out)
print(out)
