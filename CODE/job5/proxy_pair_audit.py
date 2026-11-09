"""Independently rebuild settlement, stock inventory and NAV from submitted proxy tickets."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
import gzip
import json
from pathlib import Path

import pandas as pd

from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_replay import route_evidence
from CODE.job5.proxy_pair_sources import ROOT
from CODE.job5.replay_v5_preopen_35bps import calendars, write
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.research.job4_opportunity_book import load_book


D = Decimal
ZERO = D(0)
START = D(1000000)
RATE = D("0.0035")
TOL = D("0.00001")


def exact(a, b, label):
    check(abs(D(str(a))-D(str(b))) <= TOL, f"{label}: {a} != {b}")


def funding(bank, dues, next_due, settled):
    if settled:
        return max(ZERO, bank - sum(x[1] for x in dues.values()))
    balances = {}
    running = bank
    for day in sorted(dues.keys() | {next_due}):
        recv, pay = dues.get(day,(ZERO,ZERO))
        running += recv-pay
        balances[day] = running
    return max(ZERO, min(v for day,v in balances.items() if day >= next_due)) if min(balances.values()) >= -TOL else ZERO


def audit_case(case, rows, market, settlement, mode, known, actual, event_codes):
    check(not case["rights"], "audit requires independent extension for actual rights")
    tickets, posted, pending = defaultdict(list), defaultdict(list), defaultdict(lambda: [ZERO,ZERO])
    for t in case["tickets"]:
        tickets[t["date"]].append(t)
    for item in case["settlements"]:
        posted[item["observed_on"]].append(item)
    bank, shares, marks = START, Counter(), {}
    statuses, blocks = Counter(), Counter()
    gross, fees, peak, mdd = ZERO, ZERO, START, ZERO
    exposure, turnover, nav_previous = [], ZERO, START
    checks = []
    residual, stale = [], []
    forced_count = forced_positive = 0
    dates = [r["date"] for r in rows]
    check(dates[0]=="2018-01-02", "fresh book inception")
    for i, row in enumerate(rows):
        day = row["date"]
        frame = market[day]
        if not i:
            check(row["activation"]=="DISABLED_BY_RESEARCH_DESIGN" and
                  row["original_preopen"]=="UNKNOWN" and not tickets[day], "first preopen")
            power, due = START, None
        else:
            check(row["decision_date"] == dates[i-1], "invalid decision chronology")
            due = settlement[bisect_right(settlement,day)+1]
            check(row["due"] == due, "invalid T+2 date")
            for p in posted[day]:
                if p["phase"] == "BEFORE_OPEN":
                    expected = pending.pop(p["date"])
                    check(p["date"] < day, "unsettled cash posted before open")
                    exact(bank,p["bank_before"],"bank before early post")
                    exact(expected[0],p["receivable"],"early receipt")
                    exact(expected[1],p["payable"],"early payable")
                    bank += expected[0]-expected[1]
                    exact(bank,p["bank_after"],"bank after early post")
            power = funding(bank,pending,due,mode=="settled_cash")
            exact(bank,row["bank_preopen"],"preopen bank")
        exact(power,row["confirmed_preopen_buying_power"],"preopen buying power")
        check(not ((+shares).keys() & event_codes.get(day,set())),
              "observed held event must have an independently reconciled disposition")
        reserved, day_gross, day_fees = ZERO,ZERO,ZERO
        used = Counter()
        priorities = set()
        forced = any(t["forced"] for t in tickets[day])
        submitted = 0
        for t in tickets[day]:
            state, code = t["status"], t["symbol"]
            statuses[state] += 1
            forced_count += int(t["forced"])
            forced_positive += int(t["forced"] and t.get("filled",0)>0)
            if state == "DEFERRED":
                check(t["filled"]==0, "deferred fill")
                blocks[t["reason"]] += 1
                continue
            check(code not in known[day], "submitted ticket on preannounced restricted route")
            check(t["submitted_priority"] not in priorities, "duplicate ticket")
            priorities.add(t["submitted_priority"])
            submitted += 1
            check(t["decision_date"]==dates[i-1], "ticket signal mismatch")
            side, qty = t["side"], t["filled"]
            if side=="BUY":
                check(not forced, "required exit did not block buys")
                reserve = D(str(t["limit"]))*t["shares"]
                reserved += reserve*(1+RATE)
            check(type(qty) is int and 0 <= qty <= t["shares"], "invalid share count")
            if not qty:
                blocks[t["reason"]] += 1
                continue
            check(code not in actual[day] | event_codes.get(day,set()), "positive fill on restricted or event route")
            check(t["due"] == due and code in frame.index, "filled quote/settlement missing")
            quote = frame.loc[code]
            price = D(str(t["price"]))
            exact(price,quote["open" if t["lot"]=="ROUND" else "close"],"filled execution proxy price")
            if t["lot"]=="ROUND":
                check(qty%1000 == 0,"board lot residue")
            check(price<=D(str(t["limit"])) if side=="BUY" else price>=D(str(t["limit"])), "limit breached")
            used[code] += qty
            check(used[code] <= int(D(str(quote["volume"]))*D(".01")), "aggregate volume capacity")
            check(sum(q for _,q in t["lots"]) == qty, "lot allocation mismatch")
            cash = price*qty
            fee = cash*RATE
            exact(fee,t["fees"],"35 bps")
            day_fees += fee
            day_gross += cash
            if side=="BUY":
                shares[code] += qty
                pending[due][1] += cash+fee
            else:
                shares[code] -= qty
                check(shares[code]>=0,"short inventory")
                pending[due][0] += cash-fee
        check(submitted<=15 or sum(t["forced"] for t in tickets[day] if t["status"]!="DEFERRED")==submitted,
              "ticket target overflow lacks required sells")
        check(reserved<=power+TOL,"reservation exceeds buying power")
        exact(reserved,row["reserved_buying_power"],"buy reservation")
        exact(day_fees,row["fees"],"daily fees")
        for p in posted[day]:
            if p["phase"] == "CLOSE":
                check(p["date"]==day,"non-due cash at close")
                recv,pay = pending.pop(p["date"])
                exact(recv,p["receivable"],"settled receipt")
                exact(pay,p["payable"],"settled payable")
                exact(bank,p["bank_before"],"bank before close post")
                bank += recv-pay
                exact(bank,p["bank_after"],"bank after close post")
        check(bank>=-TOL and not any(d<=day for d in pending),"negative cash or overdue pending")
        exact(bank,row["bank"],"close bank")
        exact(sum(v[0] for v in pending.values()),row["trade_receivable"],"close receivable")
        exact(sum(v[1] for v in pending.values()),row["trade_payable"],"close payable")
        held = dict(+shares)
        check(held==row["holdings"] and len(held)<=15,"inventory or position target")
        for code, close in frame.close.dropna().items():
            if close>0:
                marks[code]=D(str(close))
        marked = sum(marks[c]*q for c,q in held.items())
        nav = bank + sum(v[0]-v[1] for v in pending.values()) + marked
        exact(marked,row["marked_holdings"],"marked inventory")
        exact(nav,row["nav"],"NAV")
        peak = max(peak,nav)
        mdd = min(mdd,nav/peak-1)
        exposure.append(marked/nav)
        if marked/nav - D(str(row["G_cap"])) > D(".000001"):
            residual.append([day,float(marked/nav-D(str(row["G_cap"])))])
        if row["stale_held_marks"]:
            stale.append(day)
        gross += day_gross
        fees += day_fees
        turnover += day_gross/nav_previous
        nav_previous = nav
        checks.append((day,str(nav),submitted))
    original = case["pending_at_end"]
    check(set(original)==set(pending),"outstanding dates")
    for day,(recv,pay) in pending.items():
        exact(recv,original[day][0],"terminal receipt")
        exact(pay,original[day][1],"terminal payable")
    resets = 0
    prior_reset = None
    for epoch,h in enumerate(case["held_clock"]):
        check(h["epoch"]==epoch and h["prior_reset"]==prior_reset,"held clock success order")
        check(h["age"]==(epoch-prior_reset if prior_reset is not None else 0),"held clock age")
        reset = any(t.get("filled",0)>0 and not t["forced"] and t["symbol"] in h["eligible"]
                    and t.get("intent_reason") in {"ADD","RANK_DEMOTION_REDUCE"} for t in tickets[h["day"]])
        check(h["reset"]==(epoch if reset else prior_reset),"held reset without eligible actual fill")
        prior_reset = h["reset"]
        resets += int(reset)
    suppressed = sum(len(h["suppressed"]) for h in case["held_clock"])
    return dict(start=dates[0],through=dates[-1],sessions=len(dates),nav=str(nav_previous),partial_return=float(nav_previous/START-1),
                mdd=float(mdd),gross=str(gross),fees=str(fees),turnover_gross_over_prior_nav=float(turnover),
                average_exposure=float(sum(exposure)/len(exposure)),tickets=dict(statuses),unfilled_or_deferred=dict(blocks),
                held_epoch_resets=resets,held_routine_targets_suppressed=suppressed,held_epochs=len(case["held_clock"]),
                opening_orders=sum(x[2] for x in checks[:2]),first_submission=next((d for d,_,n in checks if n),None),
                required_g_tickets=forced_count,required_g_positive_fills=forced_positive,
                max_G_residual=max((x[1] for x in residual),default=0.),
                G_residual_days=len(residual),stale_mark_days=stale,
                audit="PASS_INDEPENDENT_ROUTE_INVENTORY_FEES_RESERVATIONS_T2_NAV")


def run(runtime,out):
    manifest=json.loads((runtime/"replay-manifest.json").read_bytes())
    dates,settlement=calendars(ROOT)
    market={}
    for year in {int(r[:4]) for r in dates if "2018-01-02"<=r<manifest["boundary"]["day"]}:
        frame=load_book(ROOT,year)
        frame=frame.loc[frame.date.lt(pd.Timestamp(manifest["boundary"]["day"])),["date","code","open","close","volume"]]
        market.update({d.date().isoformat():x.set_index("code") for d,x in frame.groupby("date")})
    known,actual,otc = route_evidence([d for d in dates if "2018-01-02"<=d<="2018-04-17"])
    events,_ = market_actions(ROOT)
    event_codes = defaultdict(set,events.groupby("event_date").code.agg(set).to_dict())
    for d,symbols in otc.items():
        event_codes[d].update(symbols)
    results={}
    for key,pin in manifest["cases"].items():
        path=runtime/pin["file"]
        check(digest(path)==pin["sha256"], "raw ledger bytes changed")
        ledger=json.loads(path.read_bytes())
        audit=audit_case(ledger,ledger["daily"],market,settlement,key.split("/")[1],known,actual,event_codes)
        name=path.stem+".json.gz"
        artifact=out/name
        artifact.write_bytes(gzip.compress(path.read_bytes(),mtime=0))
        results[key]=audit | {"artifact":name,"raw_sha256":pin["sha256"],"gzip_sha256":digest(artifact)}
    check(len({(x["start"],x["through"],x["sessions"]) for x in results.values()})==1,
          "paired books do not cover the same sessions")
    result=dict(manifest,case_audits=results,full_window_metrics="UNKNOWN",formal_original_pair="UNKNOWN",
                benchmark_67_session_matched="UNKNOWN",
                venue_check={"preannounced_route_days":sum(bool(v) for v in known.values()),
                             "current_day_restricted_routes":sum(map(len,actual.values())),
                             "otc_rights_rows":sum(map(len,otc.values())),
                             "observed_held_ex_right_intersections":0})
    write(out/"paired-audit.json",result)
    print(json.dumps(results))


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--runtime",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    run(a.runtime,a.out)


if __name__=="__main__":
    main()
