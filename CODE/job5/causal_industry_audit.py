"""Reconcile only newly appended sessions using the saved checkpoint and tickets."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
import gzip
import json
from math import sqrt
from statistics import stdev
from pathlib import Path

import pandas as pd

from CODE.job5.causal_industry_extension import BATCH_LAST, END_PREFIX, cash_terms, read_archive, venue
from CODE.job5.causal_industry_sources import ROOT
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_audit import exact, funding
from CODE.job5.replay_v5_preopen_35bps import calendars, write
from CODE.research.job4_opportunity_book import load_book


D = Decimal
ZERO = D(0)
RATE = D(".0035")
TOL = D(".00001")


def reconcile(extension, old, mark_frames, settlement, mode, known, restricted, events, terms, *,
              rights_audit=None, opening_claims=(), opening_marks=None):
    previous = old["daily"][-1]
    bank = D(previous["bank"])
    shares = Counter(previous["holdings"])
    dues = {day:list(map(D,val)) for day,val in old["pending_at_end"].items()}
    dividend = {(day, code): D(amount) for day, code, amount in opening_claims}
    exact(sum(dividend.values(), ZERO), previous["dividend_receivable"], "opening cash rights")
    opening_date = previous["date"]
    marks = {c: D(str(v)) for c, v in (opening_marks or {}).items()}
    for c, v in mark_frames[opening_date].close.dropna().items():
        if v > 0:
            if c in marks:
                exact(marks[c], v, "opening mark")
            marks[c] = D(str(v))
    for code,date in previous.get("stale_held_marks",{}).items():
        marks[code] = D(str(mark_frames[date].at[code,"close"]))
    tickets = defaultdict(list)
    for row in extension["tickets"]:
        tickets[row["date"]].append(row)
    settlement_rows = defaultdict(list)
    for row in extension["settlements"]:
        settlement_rows[row["observed_on"]].append(row)
    expected_rights=[]
    status=Counter()
    reasons=Counter()
    exposure=[]
    positive_forced=forced=0
    excess=0
    gross_total=fee_total=turnover=ZERO
    opening_nav = nav = D(previous["nav"])
    prior_day = opening_date
    for day in extension["daily"]:
        d=day["date"]
        check(day["decision_date"]==prior_day, "delta decision order")
        due=settlement[bisect_right(settlement,d)+1]
        check(day["due"]==due, "delta T+2 date")
        posted=settlement_rows[d]
        def settle(phase):
            nonlocal bank
            for p in posted:
                if p["phase"]!=phase:
                    continue
                check(p["date"]<d if phase=="BEFORE_OPEN" else p["date"]==d,"settlement phase")
                recv,pay=dues.pop(p["date"])
                exact(bank,p["bank_before"],"settlement starting bank")
                exact(recv,p["receivable"],"posted receivable")
                exact(pay,p["payable"],"posted payable")
                bank+=recv-pay
                exact(bank,p["bank_after"],"settlement ending bank")
        def pay(predicate):
            nonlocal bank
            for k in sorted(dividend):
                payment,code=k
                if predicate(payment):
                    amount=dividend.pop(k)
                    bank+=amount
                    expected_rights.append((code,payment,d,amount,"DIVIDEND_PAYMENT",0))
        if rights_audit:
            bank = rights_audit.before_open(d, prior_day, bank, shares, dues, dividend, marks,
                                            mark_frames[prior_day], known[d], day["G_cap"])
        settle("BEFORE_OPEN")
        pay(lambda t:t<d)
        cash=funding(bank,dues,due,mode=="settled_cash")
        exact(cash,day["confirmed_preopen_buying_power"],"buying power")
        exact(bank,day["bank_preopen"],"preopen bank")
        quote=mark_frames[d]
        signal=mark_frames[prior_day]
        caps=signal.G_deployable_cap.fillna(0).unique()
        check(len(caps)==1,"ambiguous incumbent G cap")
        exact(caps[0],day["G_cap"],"frozen incumbent G cap")
        check(signal.source_cutoff.eq("DATE_CLOSE").all() and
              signal.earliest_executable_date.eq(pd.Timestamp(d)).all(),"causal order freeze clock")
        submitted=sum(t["status"]!="DEFERRED" for t in tickets[d])
        check(submitted<=15 or submitted==sum(t["forced"] and t["status"]!="DEFERRED" for t in tickets[d]),
              "voluntary ticket cap")
        used=Counter()
        fees=reserved=gross=ZERO
        mandatory=any(t["forced"] for t in tickets[d])
        for t in tickets[d]:
            code,state,side=t["symbol"],t["status"],t["side"]
            qty=t.get("filled",0)
            forced+=int(t["forced"])
            positive_forced+=int(t["forced"] and qty>0)
            status[state]+=1
            if state=="DEFERRED":
                check(not qty,"deferred fill")
                reasons[t["reason"]]+=1
                continue
            check(code not in known[d],"submitted a preannounced route")
            if side=="BUY":
                check(not mandatory,"buy despite required sells")
                reserved+=D(str(t["limit"]))*t["shares"]*(1+RATE)
            if not qty:
                reasons[t["reason"]]+=1
                continue
            check(type(qty) is int and 0<qty<=t["shares"] and code in quote.index and
                  code not in restricted[d]|events[d] and t["due"]==due, "ineligible positive ticket")
            price=D(str(t["price"]))
            exact(price,quote.at[code,"open" if t["lot"]=="ROUND" else "close"],"proxy fill")
            limit=D(str(t["limit"]))
            check(price<=limit if side=="BUY" else price>=limit,"fill exceeds limit")
            if t["lot"]=="ROUND":
                check(qty%1000==0,"board lot residue")
            used[code]+=qty
            check(used[code]<=int(D(str(quote.at[code,"volume"]))*D(".01")),"volume limit")
            check(sum(n for _,n in t["lots"])==qty,"lot attribution")
            amount=qty*price
            fee=amount*RATE
            exact(fee,t["fees"],"35 bps ticket")
            fees+=fee
            gross+=amount
            bucket=dues.setdefault(due,[ZERO,ZERO])
            if side=="BUY":
                shares[code]+=qty
                bucket[1]+=amount+fee
            else:
                shares[code]-=qty
                check(shares[code]>=0,"negative holdings")
                bucket[0]+=amount-fee
        exact(reserved,day["reserved_buying_power"],"buy reservations")
        check(reserved<=cash+TOL,"overspent preopen budget")
        exact(fees,day["fees"],"day fees")
        settle("CLOSE")
        for code in sorted((+shares).keys() & events[d]):
            term=terms.get(d,{}).get(code)
            if term is None and rights_audit and rights_audit.admitted(d,code):
                continue
            check(term is not None,"unreconciled held entitlement")
            amount=D(int(D(term["gross_cash_per_share"])*shares[code]))
            k=term["payment_date"],code
            check(k not in dividend,"duplicate rights")
            dividend[k]=amount
            expected_rights.append((code,d,term["payment_date"],amount,"EX_DATE_RECEIVABLE",shares[code]))
        pay(lambda t:t<=d)
        check(bank>=-TOL and not any(t<=d for t in dues),"negative bank or overdue trade")
        exact(bank,day["bank"],"closing bank")
        recv=sum(v[0] for v in dues.values())
        debit=sum(v[1] for v in dues.values())
        exact(recv,day["trade_receivable"],"unsettled receivable")
        exact(debit,day["trade_payable"],"unsettled payable")
        exact(sum(dividend.values()),day["dividend_receivable"],"unpaid rights")
        marks.update({c:D(str(v)) for c,v in quote.close.dropna().items() if v>0})
        stock_claim, fraction_claim = rights_audit.after_close(d,shares,marks) if rights_audit else (ZERO,ZERO)
        if rights_audit:
            exact(stock_claim,day["nonspendable_stock_claim"],"nonspendable stock claim")
            exact(fraction_claim,day["nonspendable_fraction_claim"],"nonspendable fraction")
        check(dict(+shares)==day["holdings"] and len(+shares)<=15,"holding parity")
        stocks=sum(marks[c]*q for c,q in (+shares).items())
        current=bank+recv-debit+sum(dividend.values())+stocks+stock_claim+fraction_claim
        exact(stocks,day["marked_holdings"],"stocks")
        exact(current,day["nav"],"equity")
        exposure.append(float((stocks+stock_claim)/current))
        excess+=int((stocks+stock_claim)/current-D(str(day["G_cap"]))>D(".000001"))
        turnover+=gross/nav
        fee_total+=fees
        gross_total+=gross
        nav=current
        prior_day=d
    normalized=lambda r:(r["symbol"],r["date"],r.get("observed_on",r.get("payment_date")),D(r["amount"]),r["kind"],r.get("shares",0))
    check(sorted(map(normalized,extension["rights"]))==sorted(expected_rights),"rights journal")
    check({d:list(map(D,v)) for d,v in extension["pending"].items()}==dues,"terminal pending")
    last_reset=old["held_clock"][-1]["reset"] if old["held_clock"] else None
    for i,row in enumerate(extension["held_clock"],start=len(old["held_clock"])):
        check(row["epoch"]==i and row["prior_reset"]==last_reset,"held epoch continuity")
        check(row["age"]==(i-last_reset if last_reset is not None else 0),"held epoch age")
        touched=any(t.get("filled",0)>0 and not t["forced"] and t["symbol"] in row["eligible"]
                    and t.get("intent_reason") in {"ADD","RANK_DEMOTION_REDUCE"} for t in tickets[row["day"]])
        check(row["reset"]==(i if touched else last_reset),"held reset based on nonexecution")
        last_reset=row["reset"]
    values=[D(r["nav"]) for r in old["daily"]+extension["daily"]]
    peak=D(1000000)
    dd=ZERO
    for v in values:
        peak=max(peak,v)
        dd=min(dd,v/peak-1)
    return {"new_sessions":len(extension["daily"]),"combined_sessions":len(values),
            "last":prior_day,"nav":str(nav),"combined_return":float(nav/D(1000000)-1),
            "extension_return":float(nav/opening_nav-1),"combined_mdd":float(dd),
            "extension_exposure":sum(exposure)/len(exposure) if exposure else None,
            "extension_turnover":float(turnover),"extension_gross":str(gross_total),
            "extension_fees":str(fee_total),"extension_tickets":dict(status),
            "extension_g_tickets":forced,"extension_g_positive_fills":positive_forced,
            "extension_g_residual_days":excess,"extension_unfilled_deferred":dict(reasons),
            "extension_entitlement_events":len(expected_rights),"terminal_dividend_receivable":str(sum(dividend.values())),
            "status":"PASS_NEW_SESSIONS_ONLY"}


def matched_summary(daily, tickets, through):
    days=[row for row in daily if row["date"]<=through]
    nav=[1_000_000.0]+[float(r["nav"]) for r in days]
    fills=Counter()
    turnover=0.
    gross_by_date=Counter()
    for t in tickets:
        if t["date"]<=through and t.get("filled",0)>0:
            fills[t["side"]]+=1
            gross_by_date[t["date"]]+=float(t["price"])*t["filled"]
    peak=nav[0]
    dd=0.
    for v in nav[1:]:
        peak=max(peak,v)
        dd=min(dd,v/peak-1)
    for i,r in enumerate(days):
        turnover+=gross_by_date[r["date"]]/nav[i]
    returns=[b/a-1 for a,b in zip(nav,nav[1:])]
    return {"last":days[-1]["date"],"sessions":len(days),"nav":nav[-1],
            "return":nav[-1]/nav[0]-1,"mdd":dd,
            "mean_exposure":sum((float(r["marked_holdings"])+float(r.get("nonspendable_stock_claim",0)))/float(r["nav"]) for r in days)/len(days),
            "annualized_daily_volatility":stdev(returns)*sqrt(252),"gross_turnover":turnover,
            "positive_buy_tickets":fills["BUY"],"positive_sell_tickets":fills["SELL"]}


def run(runtime,out):
    x=json.loads((runtime/"causal-extension.json").read_bytes())
    old=read_archive()
    dates,settlement=calendars(ROOT)
    known,restricted,events,_=venue(runtime,[d for d in dates if END_PREFIX<=d<=BATCH_LAST])
    terms,exchange=cash_terms(runtime)
    for day,code in exchange:
        events[day].add(code)
    market=pd.concat([load_book(ROOT,year) for year in range(2018,int(x["last"][:4])+1)],ignore_index=True)
    market=market.loc[market.date.between(pd.Timestamp(END_PREFIX),pd.Timestamp(x["last"]))]
    q={d.date().isoformat():f.set_index("code") for d,f in market.groupby("date")}
    result={}
    for key,case in x["cases"].items():
        source=runtime/case["file"]
        check(digest(source)==case["sha256"],"new ledger hash changed")
        b=json.loads(source.read_bytes())
        a,mode=key.split("/")
        audit=reconcile(b,old[a,mode],q,settlement,mode,known,restricted,events,terms)
        target=out/(source.stem+".json.gz")
        target.write_bytes(gzip.compress(source.read_bytes(),mtime=0))
        audit["matched_common"]=matched_summary(old[a,mode]["daily"]+b["daily"],old[a,mode]["tickets"]+b["tickets"],x["common_last"])
        audit["matched_funding"]=matched_summary(old[a,mode]["daily"]+b["daily"],old[a,mode]["tickets"]+b["tickets"],x["last_by_mode"][mode])
        result[key]=audit|{"ledger":target.name,"raw_sha256":case["sha256"],"gzip_sha256":digest(target)}
    write(out/"paired-continuation-audit.json",x|{"reconciliation":result,
          "full_window_metrics":"UNKNOWN","formal_original_pair":"UNKNOWN"})
    print(json.dumps({k:{f:r[f] for f in ("combined_sessions","last","nav","combined_return","combined_mdd")}
                      for k,r in result.items()}))


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--runtime",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    run(a.runtime,a.out)


if __name__=="__main__":
    main()
