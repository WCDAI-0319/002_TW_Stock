"""Independently reconcile the saved matched ledgers from signed flows."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal as D, getcontext
from pathlib import Path
import gzip
import json

from CODE.job5.replay_v5_preopen_35bps import calendars, write

getcontext().prec = 60
parser = ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
root = parser.parse_args().root
predecessor = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110/EVIDENCE")
bundle = json.loads(gzip.decompress((root / "paired-ledger.json.gz").read_bytes()))
saved = json.loads(gzip.decompress((predecessor / "paired-ledger.json.gz").read_bytes()))
for name, date_key in (("ledger", "date"), ("positions", "date"), ("actions", "execution_date"), ("rights", "date")):
    for arm in ("legacy", "t2"):
        assert [row for row in bundle[name][arm] if row[date_key] <= "2017-08-30"] == saved[name][arm], (name, arm)
for name in ("orders", "postings"):
    assert [row for row in bundle[name] if row["date"] <= "2017-08-30"] == saved[name], name
for arm, amount in (("legacy", 0), ("t2", 9)):
    residual = [row for row in bundle["rights"][arm] if row.get("key") == "2017-08-16/2049"
                and row["kind"] == "FRACTION_CASH_CLOSE"]
    assert residual == ([dict(date="2017-09-20", key="2017-08-16/2049",
                             kind="FRACTION_CASH_CLOSE", cash=str(amount))] if amount else [])
dates, settle = calendars(Path.cwd())
due = dict(zip(settle, settle[2:]))
zero = D(0)
tolerance = D(".000001")
report = {}

def money(value):
    return D(str(value))

def group(rows, key):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row[key]].append(row)
    return grouped

def buckets(rows):
    return {day:tuple(map(D,pair)) for day,pair in rows.items()}

postings = group(bundle["postings"], "date")
orders = group(bundle["orders"], "date")
for arm, daily in bundle["ledger"].items():
    positions = defaultdict(float)
    cash = bank = D(1000000)
    pending = {}
    actions = group(bundle["actions"][arm], "execution_date")
    rights = group(bundle["rights"][arm], "date")
    counts = defaultdict(int)
    assert len(daily) == 2194 and [r["date"] for r in daily] == dates
    for row, position in zip(daily, bundle["positions"][arm], strict=True):
        day = row["date"]
        assert day == position["date"]
        credit = debit = fees = zero
        for event in rights[day]:
            if event["kind"] != "CAPITAL_CONVERSION_PREOPEN":
                continue
            code = event["code"]
            old = D(event["old_quantity"])
            assert abs(money(positions[code]) - old) < D(".0000001")
            assert abs(sum(money(a["old_qty"]) for a in event["allocations"]) - old) < tolerance
            whole = event["new_quantity"]
            assert abs(sum(money(a["new_qty"]) for a in event["allocations"]) - whole) < tolerance
            if event["ratio"] is not None:
                assert old * D(event["ratio"]) == whole + D(event["fraction"])
            else:
                assert whole == 0 and event["fraction"] is None
            positions[code] = float(whole)
        for action in actions[day]:
            gross, fee = money(action["notional"]), money(action["fees"])
            assert abs(fee - gross * D(".0035")) < tolerance
            if action.get("direction") == "BUY":
                debit += gross + fee
            else:
                credit += gross - fee
            fees += fee
            positions[action["code"]] += action["delta_quantity"] if "delta_quantity" in action else -action["quantity"]
        paid = sum((D(r["cash"]) for r in rights[day] if r["kind"] in ("CASH_CLOSE", "FRACTION_CASH_CLOSE")), zero)
        spent = sum((D(r["cost"]) for r in rights[day] if r["kind"] == "OPTION_PAID"), zero)
        released = defaultdict(int)
        for event in rights[day]:
            counts[event["kind"]] += 1
            if event["kind"] == "STOCK_RELEASE_CLOSE":
                released[event["key"].split("/")[1]] += event["whole"]
        assert paid == D(row["corporate_payment"]) and spent == D(row["subscription_debit"])
        assert released == row["stock_release"]
        for symbol, units in released.items():
            positions[symbol] += units
        actual = position["positions"]
        assert len(actual) <= 15
        assert all(abs(positions[symbol] - actual.get(symbol, 0)) < 1e-7 for symbol in positions.keys() | actual.keys())
        cash += credit - debit + paid - spent
        assert abs(cash - D(row["economic_cash"])) < tolerance
        assert abs(fees - money(row["fees"])) < tolerance
        nav = D(row["economic_cash"]) + money(row["stocks"]) + D(row["cash_claim"]) + D(row["stock_claim"])
        assert abs(nav - money(row["nav"])) < tolerance
        if arm != "t2":
            continue
        fund = row["funding"]
        assert fund["due"] == due[day]
        earlier = [p for p in postings[day] if p["phase"] == "BEFORE_OPEN"]
        closing = [p for p in postings[day] if p["phase"] == "CLOSE"]
        assert [p["due"] for p in earlier] == sorted(d for d in pending if d < day)
        for posting in earlier:
            before = bank
            recv, pay = pending.pop(posting["due"])
            bank += recv - pay
            assert bank >= 0 and (before, bank) == (D(posting["bank_before"]), D(posting["bank_after"]))
        bank -= spent
        assert bank == D(fund["bank_preopen"]) and pending == buckets(fund["preopen_pending"])
        balance = bank
        eligible = []
        for maturity in sorted(pending.keys() | {due[day]}):
            recv, pay = pending.get(maturity, (zero, zero))
            balance += recv - pay
            assert balance >= -D(".00001")
            if maturity >= due[day]:
                eligible.append(balance)
        power = max(zero, min(eligible))
        assert power == D(fund["confirmed_power"])
        remaining = power
        bought = iter(r for r in actions[day] if r.get("direction") == "BUY")
        for order in orders[day]:
            reserved = money(order["filled_gross"]) + money(order["fee"])
            assert order["due"] == due[day] and D(order["before"]) == remaining
            remaining -= reserved
            assert remaining >= 0 and D(order["after"]) == remaining and D(order["reserved"]) == reserved
            assert 0 <= order["filled_qty"] <= order["planned_qty"]
            if reserved:
                actual_buy = next(bought)
                assert (actual_buy["code"], actual_buy["delta_quantity"]) == (order["code"], order["filled_qty"])
        assert next(bought, None) is None
        assert power - remaining == debit == D(fund["reserved"]) and credit == D(fund["sell_credit"])
        if credit or debit:
            recv, pay = pending.get(due[day], (zero, zero))
            pending[due[day]] = recv + credit, pay + debit
        assert [p["due"] for p in closing] == ([day] if day in pending else [])
        for posting in closing:
            before = bank
            recv, pay = pending.pop(day)
            bank += recv - pay
            assert bank >= 0 and (before, bank) == (D(posting["bank_before"]), D(posting["bank_after"]))
        assert bank == D(fund["bank_close"]) and pending == buckets(fund["closing_pending"])
        assert abs(bank + sum((r-p for r,p in pending.values()), zero) + D(fund["rounding_total"]) -
                   D(fund["economic_cash"])) < tolerance
        bank += paid
    if arm == "t2":
        assert pending == buckets(bundle["terminal_trade_buckets"])
    report[arm] = dict(dates=len(daily), through=daily[-1]["date"], actions=sum(map(len,actions.values())),
                       rights_events=dict(counts), terminal_economic_cash=str(cash))
assert [r["g_cap"] for r in bundle["ledger"]["legacy"]] == [r["g_cap"] for r in bundle["ledger"]["t2"]]
write(root / "independent-accounting-check.json", dict(status="PASS", exact_predecessor_prefix_sessions=161, arms=report,
      t2_orders=len(bundle["orders"]), t2_settlement_postings=len(bundle["postings"]),
      terminal_t2_bank=str(bank), terminal_t2_trade_buckets=pending))
