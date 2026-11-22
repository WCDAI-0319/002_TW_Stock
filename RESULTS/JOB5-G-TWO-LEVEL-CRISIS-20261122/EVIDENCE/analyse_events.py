"""Event-only 0050/cash what-ifs with documented open marks and T+2 settlement."""
from collections import defaultdict
import json
from math import fsum, isclose
import re

import pandas as pd

from prepare_events import LOCAL, NOV, OUT, UPSTREAM, WINDOWS, sha
from replay_crisis import Crisis, RULE, read, write
from CODE.tw_g.sources import _TableParser

FEE=RULE["side_fee_bps"]/10000
SEED=1_000_000.0


def roc(value):
    y,m,d=(int(i) for i in re.findall(r"\d+",value))
    return f"{y+1911:04d}-{m:02d}-{d:02d}"


def raw_month(path):
    response=json.loads(path.read_bytes())
    assert response["stat"]=="OK" and "0050" in response["title"]
    result={}
    for r in response["data"]:
        day=roc(r[0])
        prices=[float(v.replace(",","")) for v in r[3:7]]
        vol=int(r[1].replace(",",""))
        assert vol>0 and prices[2]<=min(prices[0],prices[-1])<=max(prices[0],prices[-1])<=prices[1]
        assert day not in result
        result[day]=dict(zip(("open","high","low","close","volume"),[*prices,vol],strict=True))
    return result


def dividends():
    # Read the publisher's column names: the ex-date is distinct from record date.
    parser=_TableParser()
    file=LOCAL/"0050-releases.html"
    parser.feed(file.read_text(encoding="utf-8",errors="replace"))
    table=next(rows for rows in parser.tables if rows and "除息交易日" in rows[0])
    result={}
    for row in table[1:]:
        if row[0]!="0050":
            continue
        x=dict(zip(table[0],row,strict=True))
        ex=roc(x["除息交易日"])
        if ex[:4]=="2026":
            result[ex]=dict(record=roc(x["收益分配基準日"]),
                           paid=roc(x["收益分配發放日"]),
                           per_share=float(x["收益分配金額 (每1受益權益單位)"]))
    assert result["2026-07-21"]=={"record":"2026-07-27","paid":"2026-08-10","per_share":.6}
    return result


def target_trade(stock,wallet,desired,spendable):
    delta=desired*wallet-stock
    if delta<0:
        sale=delta/(1-desired*FEE)
        return sale,sale
    wanted=delta/(1+desired*FEE)
    return min(wanted,spendable/(1+FEE)),wanted


def replay(dates, prices, maturity, dividends, start_weight, orders):
    shares=SEED*start_weight/prices["preclose"]
    bank=SEED*(1-start_weight)
    sales=defaultdict(float)
    claims=defaultdict(float)
    ledger=[]
    previous_close=prices["preclose"]
    last_close_nav=SEED
    for day in dates:
        op,cl=prices[day]["open"],prices[day]["close"]
        bank+=sales.pop(day,0)+claims.pop(day,0)
        held_before=shares
        dividend=shares*dividends[day]["per_share"] if day in dividends else 0
        if dividend:
            claims[dividends[day]["paid"]]+=dividend
        stock=shares*op
        before=bank+stock+sum(sales.values())+sum(claims.values())
        cash_before=bank
        go=orders.get(day)
        trading=attempted=fee=0.0
        due=None
        if go is not None:
            trading,attempted=target_trade(stock,before,go["target"],bank)
            fee=abs(trading)*FEE
            shares+=trading/op
            if trading<0:
                due=maturity[day]
                sales[due]+=-trading-fee
            elif trading>0:
                due=maturity[day]
                bank-=trading+fee
        open_nav=bank+shares*op+sum(sales.values())+sum(claims.values())
        nav=bank+shares*cl+sum(sales.values())+sum(claims.values())
        night=(op-previous_close)*held_before
        intraday=(cl-op)*shares
        assert bank>=-1e-8 and shares>=0
        assert isclose(open_nav,before-fee,abs_tol=1e-7)
        assert isclose(nav,last_close_nav+night+intraday+dividend-fee,abs_tol=1e-7)
        if go is not None and isclose(attempted,trading,abs_tol=1e-8):
            assert isclose(shares*op/open_nav,go["target"],abs_tol=1e-12)
        ledger.append(dict(date=day,open=op,close=cl,volume=prices[day]["volume"],
             opening_price_change=op-previous_close,intraday_price_change=cl-op,
             pretrade_nav=before,open_nav=open_nav,closing_nav=nav,fee=fee,
             intended_gross=attempted,actual_gross=trading,
             target=go["target"] if go else None,decision=go["signal"] if go else None,
             intent=go["intent"] if go else None,settlement_date=due,
             t2_sale_receivables=sum(sales.values()),unpaid_dividend=sum(claims.values()),
             dividend_entitled=dividend,settled_cash_before_trade=cash_before,settled_cash_close=bank,
             before_open_shares=held_before,after_open_shares=shares,post_open_stock_fraction=shares*op/open_nav,
             overnight_pnl=night,intraday_pnl=intraday))
        previous_close=cl
        last_close_nav=nav
    return ledger


def worst(ledger):
    peak=SEED
    result=0
    for r in ledger:
        for mark in (r["open_nav"],r["closing_nav"]):
            peak=max(peak,mark)
            result=min(result,mark/peak-1)
    return result


def branch_effect(ledger, hold):
    values=[]
    for r,h in zip(ledger,hold,strict=True):
        for event,move in (("overnight_pnl","opening_price_change"),("intraday_pnl","intraday_price_change")):
            values.append((r["date"],event,r[move],r[event]-h[event]))
    avoided=fsum(delta for _,_,move,delta in values if move<0 and delta>0)
    missed=fsum(delta for _,_,move,delta in values if move>0 and delta<0)
    other=fsum(delta for _,_,_,delta in values)-avoided-missed
    fees=fsum(r["fee"] for r in ledger)
    dividend=fsum(r["dividend_entitled"]-h["dividend_entitled"] for r,h in zip(ledger,hold,strict=True))
    net=ledger[-1]["closing_nav"]-hold[-1]["closing_nav"]
    assert isclose(net,avoided+missed+other+dividend-fees,abs_tol=1e-6)
    trades=[r for r in ledger if r["target"] is not None]
    return dict(terminal_nav=ledger[-1]["closing_nav"],net_vs_hold_ntd=net,
                nav_before_after_first_market_open_min=worst(ledger),
                avoided_negative_marks_ntd=avoided,missed_positive_marks_ntd=missed,
                other_price_difference_ntd=other,dividend_difference_ntd=dividend,fees_ntd=fees,
                trades=trades)


def partial_orders(frame, first, last, initial_weight, *, strict=False):
    model=Crisis()
    orders={}
    timeline=[]
    for r in frame.itertuples(index=False):
        state=r.g_state
        cap=float(r.native_cap) if pd.notna(r.native_cap) else None
        mode=model.step(state,cap)
        execution=r.next_exchange_open_date
        proof=bool(r.orange_route_c)
        assert not proof or (cap is not None and cap<=.5)
        if mode["transition"] in ("ARM","RELEASE") and first<=execution<=last:
            target=mode["binary_target"]
            if strict and mode["transition"]=="RELEASE":
                target=1.0
            orders[execution]=dict(target=min(initial_weight,target),
                                    signal=r.decision,intent=mode["transition"])
        timeline.append(dict(date=r.decision,partial_original_015=r.g_state_015,
                        partial_yellow75=state,partial_native_cap=cap,partial_binary=mode,
                        orange_proof=proof,native_target_ceiling=.5 if proof else None,
                        known_daysource="PARTIAL_13_SLOT_CLOCK",complete_G="UNKNOWN",
                        individual_sale_quantity="UNKNOWN",
                        next_market_open=execution))
    return orders,timeline


def main():
    frames=dict(jul_aug=pd.read_csv(LOCAL/"july-engine/g-signals.csv"),
                november=pd.read_csv(UPSTREAM/"partial-engine/g-signals.csv"))
    july_paths=[LOCAL/f"0050-{m}.json" for m in ("202607","202608")]
    nov_paths=[UPSTREAM/"public-raw"/f"0050-{m}.json" for m in ("202610","202611")]
    source_rows=read(NOV/"source-audit.json")["capture_index"]
    prior={r["file"]:r["sha256"] for r in source_rows if r["status"]==200}
    assert all(sha(p)==prior[p.name] for p in nov_paths)
    calendar=pd.read_csv(UPSTREAM/"calendar.csv").date.tolist()
    maturity=dict(zip(calendar,calendar[2:]))
    source=read(LOCAL/"event-clock-source.json")
    markets={k:{d:v for file in paths for d,v in raw_month(file).items()}
             for k,paths in (("jul_aug",july_paths),("november",nov_paths))}
    rights=dividends()
    # Independently retain the admitted slot rows that make Orange route C true.
    from infer_g import load_fixed
    from CODE.tw_g.materialize import SEMANTIC_FAIL_CLOSED_SENSOR_IDS
    _,_,_,_,engine,_=load_fixed()
    admitted=pd.read_csv(UPSTREAM/"admitted-supplement.csv")
    available=pd.to_datetime(admitted["available_at"],utc=True)
    expiry=pd.to_datetime(admitted["valid_to"],utc=True)
    observed=[]
    ledger_rows=[]
    result={}
    for name,scope in WINDOWS.items():
        dates=[d for d in calendar if scope["start"]<=d<=scope["end"]]
        rows=frames[name]
        assert rows.decision.tolist()==dates
        assert list(rows.loc[rows.orange_route_c,"decision"])[0]==scope["witness"]
        market=markets[name]
        slices={d:market[d] for d in dates}
        slices["preclose"]=market[scope["pre"]]["close"]
        first=scope["trade"]
        actual=maturity[first]
        deadline=dates[-1]
        # Demonstrate the quoted opportunity separately from the complete seven-pool release.
        rec=dict(scope=scope,first_0050_open=market[first]["open"],first_market_t2=actual,
                 previous_0050_close=market[scope["witness"]]["close"],
                 first_gap=market[first]["open"]/market[scope["witness"]]["close"]-1,
                 full_original_G="UNKNOWN",candidate_actual_sales="UNKNOWN",
                 actual_recovery="UNKNOWN",candidate_inventory="UNKNOWN",
                 lowest_close_after_first_open_vs_preceding_close_pct=100*(min(market[d]["close"] for d in dates if d>=first)/
                    market[scope["witness"]]["close"]-1),
                 dividends={k:v for k,v in rights.items() if dates[0]<=k<=dates[-1]},
                 arms={})
        for weight in (1.0,.8):
            arm={}
            partial,timeline=partial_orders(rows,dates[0],deadline,weight)
            strict_partial,_=partial_orders(rows,dates[0],deadline,weight,strict=True)
            first_order={first:dict(target=.5,signal=scope["witness"],intent="WITNESS_50")}
            late=dates[dates.index(first)+1]
            order_plans={"hold":{},"first_cut_no_refill":first_order,
                         "one_session_late_cut":{late:first_order[first]},
                         "overlay_partial_clock_reentry":partial,"strict_partial_clock_reentry":strict_partial}
            paths={label:replay(dates,slices,maturity,rights,weight,plan)
                   for label,plan in order_plans.items()}
            assert partial.get(first,{}).get("target")==.5
            for label,path in paths.items():
                arm[label]=branch_effect(path,paths["hold"])
                ledger_rows.extend(dict(window=name,initial_stock_fraction=weight,arm=label,**row) for row in path)
            rec["arms"][str(weight)]=arm
        result[name]=rec
        for row in timeline:
            tick=pd.Timestamp(row["date"]+"T09:00:00+08:00")
            at=admitted.loc[available.le(tick)&expiry.ge(tick)].sort_values("available_at")
            at=at.drop_duplicates("sensor_id",keep="last")
            at=at.loc[~at.sensor_id.isin(SEMANTIC_FAIL_CLOSED_SENSOR_IDS)].copy()
            at["pool"]=at.sensor_id.str.split(".").str[0]
            witnesses=[]
            for _,block in at.loc[at["pool"].isin(("P1","P2","P3"))].groupby("pool"):
                truly_extreme=block.loc[block["value"].ge(engine.orange_extreme_percentile)]
                tail=block.loc[block["value"].ge(engine.orange_secondary_percentile)]
                if len(truly_extreme):
                    evidence=truly_extreme
                elif len(tail)>=engine.orange_secondary_count:
                    evidence=tail
                else:
                    continue
                witnesses.extend(evidence[["sensor_id","observation_date","value","released_at",
                                           "available_at","raw_artifact_sha256"]].to_dict("records"))
            assert bool(witnesses)==row["orange_proof"]
            observed.append(dict(window=name,orange_witnesses=witnesses,**row))
    pd.DataFrame(ledger_rows).to_csv(OUT/"event-etf-books.csv",index=False,lineterminator="\n")
    write(OUT/"event-clock.json",dict(inputs=source,timeline=observed))
    write(OUT/"event-scenarios.json",dict(
        results=result,model="Fixed starting ETF weight and net cash NAV. Fractional ETF marks for economic isolation. Only changes on listed episode decision opens. Sells credit T+2, buys only settled cash. No full engine classification or execution.",
        source_files={p.name:sha(p) for p in [*july_paths,*nov_paths,LOCAL/"0050-releases.html"]},
        public_capture=read(LOCAL/"market-capture.json")))
    print("Event scenarios",[(k,v["first_0050_open"],v["first_market_t2"]) for k,v in result.items()])


if __name__=="__main__":
    main()
