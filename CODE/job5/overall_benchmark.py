"""Rebuild the 2017 starting 0050 purchase with its newly recovered odd-lot route."""

import argparse
import csv
from decimal import Decimal as D
import json
from pathlib import Path

from CODE.job5.overall_market_sources import LOCAL
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars, write


BENCH = Path("DATA/derived/job3_revision/0050_total_return_20260921")
PINS = {
    BENCH/"official_raw/stock_day/0050_201701.json":
        "c8b8284609dd4d051e1edf77af50e7c26cbe109c5f952ffff6e3c44f9f58a514",
    BENCH/"0050_distribution_twt49u_reconciliation.csv":
        "87f5d9c13c4a02bfa00809023ad29f12bedbcefcda2c8a208074bf2fec94e7b1",
    BENCH/"0050_total_return_daily_2017_2025.csv":
        "df6dc66a60ffb3e5dea39a921f197ce712455daca88565e05835c3de71a0f954",
    LOCAL/"twse-odd-20170103.json":
        "1a691f12722a2eb6e89252ff5e140acd5bd7c5b2883eeb80ee376242e6d7f159",
}
CAPITAL, COST, LIMIT = D(1000000), D(".0035"), D("78.95")


def stats(rows, through):
    levels = [(date, nav) for date, nav in rows if date <= through]
    peak, mdd, annual = CAPITAL, D(0), {}
    for date, nav in levels:
        peak = max(peak, nav)
        mdd = min(mdd, nav/peak-1)
        annual[date[:4]] = nav
    last, changes = CAPITAL, {}
    for year, nav in annual.items():
        changes[year] = nav/last-1
        last = nav
    return {"through":levels[-1][0],"sessions":len(levels),"nav":last,
            "max_drawdown":mdd,"annual_or_partial_return":changes,
            "cagr":float(last/CAPITAL)**(1/9)-1 if through == "2025-12-31" else None}


def get(repo, checkpoints):
    for path, sha in PINS.items():
        assert digest(repo/path) == sha, path
    opening = json.loads((repo/next(iter(PINS))).read_bytes())["data"][0]
    official = json.loads((repo/LOCAL/"twse-odd-20170103.json").read_bytes())
    assert official["date"] == "20170103" and opening[0]=="106/01/03"
    odd, = [r for r in official["data"] if r[0].strip()=="0050"]
    with (repo/BENCH/"0050_distribution_twt49u_reconciliation.csv").open(encoding="utf-8-sig") as s:
        dividends={r["ex_date"]: (r["payment_date"],D(r["cash_dividend"])) for r in csv.DictReader(s)}
    with (repo/BENCH/"0050_total_return_daily_2017_2025.csv").open(encoding="utf-8-sig") as s:
        quotes={r["date"]:r for r in csv.DictReader(s)}
    dates, calendar = calendars(repo)
    assert len(dividends)==18 and set(dividends) <= quotes.keys() and len(dates)==2194
    odd_reported = int(odd[2].replace(",",""))
    # Use aggregate less reported odd as a board-capacity proxy; queues still unknown.
    aggregate = int(opening[1].replace(",",""))
    board_proxy = ((aggregate-odd_reported)//100)//1000*1000
    reserve_shares = int(CAPITAL/(LIMIT*(1+COST)))
    assert board_proxy >= 12000 and reserve_shares==12622
    assert calendar[2]=="2017-01-05" and dates[0]==calendar[0]
    odd_qty = min(reserve_shares % 1000, odd_reported//100)
    final = {}
    for odd_fill in (0,odd_qty):
        shares = 12000+odd_fill
        notional = D(opening[3])*12000 + D(odd[5])*odd_fill
        due = notional*(1+COST)
        bank, payable, carried = CAPITAL, due, None
        receivables, model = {}, []
        for d in dates:
            q = quotes.get(d)
            if d=="2017-01-05":
                bank-=payable
                payable=D(0)
            if q:
                shares*=int(D(q["split_ratio"]))
                carried=D(q["close"])
            if d in dividends:
                p,rate=dividends[d]
                assert p in dates and p>d
                receivables[p]=shares*rate
            bank += receivables.pop(d,D(0))
            assert bank>=0 and carried is not None
            model.append((d,bank-payable+sum(receivables.values())+shares*carried))
        assert shares == (12000+odd_fill)*4 and len(dates)-len(quotes)==5 and not receivables
        final[str(odd_fill)]={"opening_due":due,"fee":notional*COST,"last_shares":shares,
             "last_bank":bank,"checkpoints":{c:stats(model,c) for c in checkpoints}}
    return {"assumptions":"One preopen limit; ordinary open price; after-hours single print; 1% per reported odd route; gross dated dividend entitlement, payment-date cash; no reinvestment or terminal sale. Proxy board capacity and broker queue remain unverified.",
            "odd_source":"https://www.twse.com.tw/rwd/zh/afterTrading/TWT53U?date=20170103&selectType=ALL&response=json",
            "opening_row":opening,"odd_row":odd,"official_odd_capacity_at_1pct":odd_qty,
            "board_capacity_proxy":board_proxy,"opening_limit":LIMIT,"reserve":reserve_shares*LIMIT*(1+COST),
            "inputs_sha256":{p.as_posix():sha for p,sha in PINS.items()},"results":final}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--through", nargs="*", default=[])
    a=p.parse_args()
    print(write(a.out,get(Path.cwd(),sorted(set(a.through+["2021-09-03","2025-12-31"])))))
