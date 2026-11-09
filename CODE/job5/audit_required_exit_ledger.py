"""Reconcile saved required-exit journals independently of the replay book."""

from bisect import bisect_right
from decimal import Decimal as D
from pathlib import Path
import json,sys
from CODE.job5.audit_2018_v5_funding import buying_power
from CODE.job5.required_exit_continuation import MIXED_CARRIER
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars

def read(p):
    return json.loads(p.read_bytes())

location=Path(sys.argv[1])
summary=read(location/"required-exit-summary.json")
execution_dates, settlement_dates = calendars(Path.cwd())
for mode,receipt in summary["paths"].items():
    p=location/(mode+".json")
    assert digest(p)==receipt["ledger_sha256"]
    for file,h in receipt["inputs_sha256"].items():
        assert digest(Path(file))==h
    original=read(MIXED_CARRIER/(mode+".json"))["checkpoint"]
    ledger=read(p)
    bank=D(original["bank"])
    pending={d:list(map(D,values)) for d,values in original["pending_trade"].items()}
    assert not original["dividends"] and not ledger["cash_rights"]
    rights=D(original["distribution_2049"]["fraction_cash_proxy"])+sum(
        D(r[k]) for r in original["joint_rights"].values() for k in ("free_mark","option_mark","paid_mark","fraction_mark"))
    shares={}
    for lot in original["wallet"]["lots"]:
        c=lot["accepted"]["code"]
        shares[c]=shares.get(c,0)+lot["quantity"]
    by_day={event["date"]:event for event in ledger["exit_events"]}
    for row in ledger["daily"]:
        day=row["date"]
        assert row["due"] == settlement_dates[bisect_right(settlement_dates, day) + 1]
        tx=[r for r in ledger["settlements"] if r["observed_on"]==day]
        before=shares.copy()
        for x in (r for r in tx if r["phase"]=="BEFORE_OPEN"):
            y=pending.pop(x["date"])
            assert y==[D(x["receivable"]),D(x["payable"])]
            bank+=y[0]-y[1]
            assert bank==D(x["bank_after"])
        assert bank==D(row["bank_preopen"])
        power=buying_power(bank,pending,row["due"],settled=mode.endswith("settled_cash"))
        assert power==D(row["confirmed_preopen_buying_power"])
        fees,reserved,spent=D(0),D(0),D(0)
        records=[r for r in ledger["tickets"] if r["date"]==day]
        for x in (a for a in records if a["status"]!="DEFERRED"):
            if x["side"]=="BUY":
                reserved+=D(x["limit"])*x["shares"]*D("1.0035")
            if not x["filled"]:
                assert x.get("due") is None
                continue
            assert x["due"]==row["due"] and sum(q for _,q in x["lots"])==x["filled"]
            n=D(x["price"])*x["filled"]
            f=n*D(".0035")
            assert f==D(x["fees"])
            fees+=f
            a=pending.setdefault(x["due"],[D(0),D(0)])
            c=x["symbol"]
            if x["side"]=="BUY":
                a[1]+=n+f
                spent+=n+f
                shares[c]=shares.get(c,0)+x["filled"]
            else:
                a[0]+=n-f
                shares[c]-=x["filled"]
        if day in by_day:
            assert all(x["forced"] and x["side"]=="SELL" for x in records)
            for c,r in by_day[day]["symbols"].items():
                assert before[c]==r["required_shares"]
                if "settlement_calendar_age_sessions" in r:
                    assert r["required_age_sessions"] == execution_dates.index(day) - execution_dates.index(r["opened"]) + 1
                if c == "3219":
                    assert not r["filled_shares"]
                    if r["preopen_block"] == "DOCUMENTED_SUSPENSION":
                        assert not r["submitted_shares"] and r["close_mark_date"] == "2020-02-19"
                assert r["required_shares"]==r["submitted_shares"]+r["unsent_shares"]
                assert r["submitted_shares"]==r["filled_shares"]+r["market_unfilled_shares"]
                assert r["required_shares"]-r["filled_shares"]==r["remaining_shares"]==shares.get(c,0)
                assert D(r["close_mark"])*r["remaining_shares"]==D(r["close_residual_value"])
        assert fees==D(row["fees"]) and spent<=reserved==D(row["reserved_buying_power"])<=power
        shares={c:q for c,q in shares.items() if q}
        assert shares==row["holdings"] and len(shares)<=15
        for x in (r for r in tx if r["phase"]=="CLOSE"):
            y=pending.pop(x["date"])
            assert y==[D(x["receivable"]),D(x["payable"])]
            bank+=y[0]-y[1]
            assert bank==D(x["bank_after"])
        assert bank==D(row["bank"])
        assert sum(x[0] for x in pending.values())==D(row["trade_receivable"])
        assert sum(x[1] for x in pending.values())==D(row["trade_payable"])
        economic=bank+sum(x[0]-x[1] for x in pending.values())+rights
        assert economic==D(row["economic_cash"]) and economic+D(row["marked_holdings"])==D(row["nav"])
    print(mode,len(ledger["daily"]),"account sessions reconciled")
