"""Independently post the incremental common-ledger fills, rights, cash and NAV."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

from CODE.job5.audit_trading_resumption import buying_power, index, pay, read, settle
from CODE.job5.overall_baseline import Market, PREFIX_LEDGER, PREFIX
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars, write


ZERO, FEE = D(0), D(".0035")


def by_day(items):
    return index((r | {"date":r.get("date",r.get("credit_date"))} for r in items),"date")


def audit(name, new, reference, market, dates, cash, initial_stock, dated_stock):
    stock=initial_stock.copy()
    old = read(PREFIX_LEDGER/(name+".json"))["checkpoint"]
    bank, marks = D(old["bank"]), {c:D(str(p)) for c,p in old["marks"].items()}
    pending = {d:tuple(map(D, entries)) for d,entries in old["pending_trade"].items()}
    dividends = {(r["payment_date"],r["symbol"]):D(r["amount"]) for r in old["dividends"]}
    lots = {r["lot_id"]:[r["accepted"]["code"],r["quantity"]] for r in old["wallet"]["lots"]}
    claims = {c:r.copy() for c,r in old["custody"].items()}
    trade = by_day(new["tickets"])
    rights = by_day(new["rights_journal"])
    custody = by_day(new["deliveries"])
    settle_rows = index(new["settlements"],"observed_on")
    ex_cash = by_day(r for r in new["cash_rights"] if r["kind"]=="EX_DATE_RECEIVABLE")
    pay_cash = index((r for r in new["cash_rights"] if r["kind"]=="DIVIDEND_PAYMENT"),"observed_on")
    fixed_assets = D(old["rights_4976"]["mark"]) + sum(
        D(old["distribution_2049"][k]) for k in ("stock_mark","fraction_cash_proxy"))
    totals = Counter()
    for row in new["daily"]:
        d = row["date"]
        due = dates[bisect_right(dates,d)+1]
        assert row["due"] == due and row["decision_date"] < d
        q, _ = market.quotes(d)
        before_positions = Counter()
        for c,n in lots.values():
            before_positions[c] += n
        for e in rights[d]:
            if e["event"] == "CAPITAL_REDUCTION":
                c=e["code"]
                rule, = [r for r in market.reductions if r["resumes"]==d and r["code"]==c]
                relevant={key:v for key,v in lots.items() if v[0]==c}
                old = sum(v[1] for v in relevant.values())
                ratio=D(rule["share_ratio"])
                assert old == e["old"] and int(old*ratio) == e["new"]
                assert old*ratio%1 == D(e["fraction"]) and D(e["bank_credit"]) == ZERO
                assert {key for key,_ in e["allocations"]} == relevant.keys()
                assert sum(qty for _,qty in e["allocations"]) == e["new"]
                for key,qty in e["allocations"]:
                    exact = lots[key][1]*ratio
                    assert qty in (int(exact),int(exact)+1)
                    if qty:
                        lots[key][1]=qty
                    else:
                        del lots[key]
                before_positions[c]=e["new"]
                upper = D(int((old*ratio%1)*D(rule["fraction_face"])))
                assert upper == D(e["fraction_cash_upper"])
                if upper:
                    dividends["9999-12-31",c] = upper
                totals["capital_reductions"]+=1
            if e["event"] == "PAID_AT_ELECTION_PREOPEN":
                expected = D(stock[e["code"]]["strike"]) * e["shares"]
                assert expected == D(e["cash_debit"])
                bank -= expected
                totals["subscription_debits"] += 1
            if e["event"] == "UNROUTABLE_CERTIFICATE_CUSTODY":
                assert e["ordinary_orderable"] is False and e["code"] not in claims
        for e in custody[d]:
            c = e["code"]
            if e["event"] == "ORDER_ELIGIBLE_PREOPEN":
                saved = claims.pop(c)
                assert e["shares"] == saved["shares"] and e["credit_date"] < d
                assert D(e["nav_before"]) == D(e["nav_after"]) and D(e["buying_power"]) == ZERO
                suffix = "paid" if e["component"]=="paid" else "free"
                ident = f"JOINT_RIGHTS::{c}::{stock[c]['ex']}::{suffix}::{name.split('-')[-1]}"
                assert ident not in lots
                lots[ident] = [c,e["shares"]]
                before_positions[c] += e["shares"]
                totals["custody_releases"] += 1
        bank = settle(pending,bank,(e for e in settle_rows[d] if e["phase"]=="BEFORE_OPEN"))
        bank = pay(dividends,bank,(e for e in pay_cash[d] if e["date"]<d))
        assert bank == D(row["bank_preopen"]), (name,d)
        power = buying_power(bank,pending,due,settled=name.endswith("settled_cash"))
        assert power == D(row["confirmed_preopen_buying_power"])
        reserved, fees, spent = ZERO,ZERO,ZERO
        used, passive = Counter(),Counter()
        sent = sorted((e for e in trade[d] if e["status"]!="DEFERRED"),key=lambda e:e["submitted_priority"])
        assert [e["forced"] for e in sent] == sorted((e["forced"] for e in sent),reverse=True)
        assert not any(e["forced"] and e["reason"]=="TICKET_TARGET" for e in trade[d])
        for t in sent:
            c,n = t["symbol"],t["filled"]
            assert c not in market.special[d]
            if t["side"]=="BUY":
                reserved += t["shares"]*D(t["limit"])*(1+FEE)
            if not n:
                assert t["due"] is None
                continue
            assert 0 < n <= t["shares"] and type(n) is int
            assert n%1000==0 if t["lot"]=="ROUND" else n<1000
            price = q[c]["open" if t["lot"]=="ROUND" else "close"]
            assert D(t["price"])==price and t["due"]==due and sum(a for _,a in t["lots"])==n
            used[c] += n
            assert used[c] <= q[c]["volume"]//100
            notional, fee = price*n,price*n*FEE
            assert fee == D(t["fees"])
            fees += fee
            credit,debit = pending.get(due,(ZERO,ZERO))
            if t["side"]=="BUY":
                debit += notional+fee
                spent += notional+fee
                for key,a in t["lots"]:
                    assert a>0
                    entry=lots.setdefault(key,[c,0])
                    assert entry[0]==c
                    entry[1]+=a
            else:
                credit += notional-fee
                for key,a in t["lots"]:
                    if key not in lots:
                        assert key.startswith("JOINT_RIGHTS::") and c in claims and a>0
                        passive[c]+=a
                        continue
                    entry=lots[key]
                    assert entry[0]==c and 0<a<=entry[1]
                    entry[1]-=a
                    if not entry[1]:
                        del lots[key]
            pending[due]=credit,debit
            totals["filled_tickets"]+=1
        assert spent <= reserved == D(row["reserved_buying_power"]) <= power
        assert fees == D(row["fees"])
        for e in custody[d]:
            c=e["code"]
            if e["event"]=="PASSIVE_SALE_FILL":
                assert claims[c]["shares"]-passive[c]==e["residual"] and e["shares"]==passive[c] and e["due"]==due
                if e["residual"]:
                    claims[c]["shares"]=e["residual"]
                else:
                    del claims[c]
            if e["event"]=="CREDITED_TO_CUSTODY":
                assert c not in claims and D(e["buying_power"])==ZERO and e["credit_date"]==d
                claims[c]=e.copy()
                totals["custody_credits"]+=1
        after=Counter()
        for c,n in lots.values():
            after[c]+=n
        assert dict(after)==row["holdings"], (name,d)
        assert {c:r["shares"] for c,r in claims.items()} == {c:r["shares"] for c,r in row["custody"].items()}
        for c,value in q.items():
            if value:
                marks[c]=value["close"]
        marked=sum((marks[c]*n for c,n in after.items()),ZERO)
        assert marked==D(row["marked_holdings"])
        bank=settle(pending,bank,(e for e in settle_rows[d] if e["phase"]=="CLOSE"))
        for e in ex_cash[d]:
            rule=cash[d,e["symbol"]]
            amount=D(int(D(rule["gross_cash_per_share"])*before_positions[e["symbol"]]))
            key=rule["payment_date"],e["symbol"]
            assert key not in dividends and D(e["amount"])==amount and e["shares"]==before_positions[e["symbol"]]
            dividends[key]=amount
            totals["cash_entitlements"]+=1
        for e in rights[d]:
            if e["event"]!="JOINT_ENTITLEMENT":
                continue
            c=e["code"]
            t=dated_stock[d,c]
            stock[c]=t
            n=before_positions[c]
            units=D(t["stock_ratio"])*n
            subscription=D(t["subscribe_ratio"])*n
            amount=D(t["dividend"])*n
            assert e["shares"]==n and sum(q for _,q in e["eligible_lots"])==n
            assert (int(units),units%1,int(subscription),subscription%1,amount)==(
                e["free_shares"],D(e["stock_fraction"]),e["subscription_units"],D(e["subscription_fraction"]),D(e["gross_cash"])), (name,d,c)
            if amount:
                key=t["cash_pay"],c
                assert key not in dividends
                dividends[key]=amount
            totals["joint_entitlements"]+=1
        bank=pay(dividends,bank,(e for e in pay_cash[d] if e["date"]==d))
        credit=sum((x[0] for x in pending.values()),ZERO)
        debit=sum((x[1] for x in pending.values()),ZERO)
        income=sum(dividends.values(),ZERO)
        assert (bank,credit,debit,income)==tuple(D(row[k]) for k in
            ("bank","trade_receivable","trade_payable","dividend_receivable"))
        rights_value=sum((D(a[k]) for a in row["joint_rights"].values()
                          for k in ("free_mark","paid_mark","fraction_mark","option_mark")),ZERO)
        economic=bank+credit-debit+income+fixed_assets+rights_value
        assert (economic,economic+marked)==(D(row["economic_cash"]),D(row["nav"]))
        totals["account_sessions"]+=1
    assert len(new["daily"])==reference["new_sessions"]
    return dict(totals)


class AuditMarket(Market):
    """Cache only audited symbols; read each immutable venue pair once."""
    def __init__(self, repo, source, dates, needed, altered):
        super().__init__(repo,source,dates,altered)
        self.needed, self.cache = needed,{}

    def quotes(self, day):
        if day not in self.cache:
            q, otc = super().quotes(day)
            self.cache[day] = {c:q[c] for c in self.needed[day] if c in q},otc & self.needed[day]
        return self.cache[day]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--market",type=Path,required=True)
    p.add_argument("--terms",type=Path,required=True)
    p.add_argument("--altered",type=Path)
    p.add_argument("--ledger",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    day_list, settled=calendars(Path.cwd())
    current=read(a.terms)
    opening=read(PREFIX/"late-august-september-held-terms.json")["free_stock"]
    initial=read(PREFIX/"august-source-matrix.json")["free_stock"]
    stock={t["code"]:t for t in [initial,*opening,*[t for t in current["joint"] if t["ex"]<"2021-09-06"]]}
    dated_stock={(t["ex"],t["code"]):t for t in current["joint"]}
    cash={(r["ex_date"],r["symbol"]):r for r in current["cash"]}
    receipt=a.ledger/"overall-summary.json"
    summary=read(receipt)
    result={"source_summary_sha256":digest(receipt),"paths":{}}
    ledgers, needed = {}, defaultdict(set)
    for name,ref in summary["paths"].items():
        file=a.ledger/(name+".json")
        assert digest(file)==ref["ledger_sha256"]
        assert all(digest(Path(path))==sha for path,sha in ref["inputs_sha256"].items())
        ledgers[name]=read(file)
        for row in ledgers[name]["daily"]:
            needed[row["date"]].update(row["holdings"])
        for t in ledgers[name]["tickets"]:
            needed[t["date"]].add(t["symbol"])
    market=AuditMarket(Path.cwd(),read(a.market),day_list,needed,a.altered)
    market.reductions=current.get("reductions",[])
    for name,ref in summary["paths"].items():
        result["paths"][name]=audit(name,ledgers[name],ref,market,settled,cash,stock,dated_stock)
        print("audited",name,result["paths"][name],flush=True)
    print(write(a.out,result))


if __name__=="__main__":
    main()
