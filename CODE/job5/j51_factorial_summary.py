"""Pair factor ledgers on observed dates and preserve the unsupported suffix."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D
from math import log
from pathlib import Path
import shutil

from CODE.job5.full_window_attribution import pinned_json
from CODE.job5.isolated_source_gate import check
from CODE.job5.j51_factorial import CELLS, REG_SHA, START, VERSIONS
from CODE.job5.replay_v5_preopen_35bps import read, write

ZERO = D(0)


def metrics(rows, tickets, dates, opening):
    selected = set(dates)
    orders = [t for t in tickets if t["date"] in selected]
    sales = Counter()
    blocked = Counter()
    gross = defaultdict(lambda: ZERO)
    for t in orders:
        if t["status"]!="FILLED":
            blocked[t["reason"]]+=1
        if not t["filled"]:
            continue
        gross[t["date"]]+=D(str(t["price"]))*t["filled"]
        if t["side"]=="SELL":
            kind="G_REQUIRED" if t["forced"] else t.get("intent_reason","UNKNOWN")
            sales[kind]+=1
    nav=prior=peak=opening
    mdd=fee=turnover=exposure=ZERO
    excess=0
    for r in rows:
        nav=D(r["nav"])
        peak=max(peak,nav)
        mdd=min(mdd,nav/peak-1)
        fee+=D(r["fees"])
        turnover+=gross[r["date"]]/prior
        stock=D(r["marked_holdings"])+D(r.get("nonspendable_stock_claim",0))
        exposure+=stock/nav
        excess+=stock>D(str(r["G_cap"]))*nav+D(".00001")
        prior=nav
    return dict(days=len(rows),through=dates[-1],nav=nav,return_=nav/opening-1,
                log_wealth=log(float(nav/opening)),mdd=mdd,fees=fee,turnover=turnover,
                mean_exposure=exposure/len(rows),g_excess_days=excess,positive_sells=dict(sales),
                blocked_ticket_reasons=dict(blocked))


def contrast(cells):
    baseline=cells["00"]
    effects={}
    for name in ("10","01","11"):
        challenger=cells[name]
        effects[name]={key:challenger[key]-baseline[key] for key in (
            "return_","log_wealth","mdd","fees","turnover","mean_exposure","g_excess_days")}
    return dict(effects=effects,log_wealth_interaction=(cells["11"]["log_wealth"]-cells["10"]["log_wealth"]
                -cells["01"]["log_wealth"]+baseline["log_wealth"]))


def paired_windows(ledgers):
    calendar=[r["date"] for r in ledgers["00"]["daily"]]
    check(len(calendar)==1948,"00 calendar length")
    common=min(len(value["daily"]) for value in ledgers.values())
    for cell,record in ledgers.items():
        check([d["date"] for d in record["daily"]]==calendar[:len(record["daily"])],
              f"{cell} calendar mismatch")
    windows={"common":calendar[:common]}
    years=defaultdict(list)
    for day in windows["common"]:
        years[day[:4]].append(day)
    windows.update(years)
    report={}
    for name,dates in windows.items():
        start=calendar.index(dates[0])
        stop=start+len(dates)
        cells={}
        for cell,record in ledgers.items():
            daily=record["daily"]
            opening=D(daily[start-1]["nav"]) if start else START
            cells[cell]=metrics(daily[start:stop],record["tickets"],dates,opening)
        report[name]=dict(cells=cells,contrasts=contrast(cells),complete=(
            len(dates)==len(calendar) if name=="common" else
            len(dates)==sum(d.startswith(name) for d in calendar)))
    report["full"]=report["common"] if common==len(calendar) else "UNKNOWN"
    return report


def decision_review(record, baseline, case):
    days={r["date"]:r for r in record["daily"]}
    trace=record["decisions"]
    rows={r["day"]:r for r in trace}
    orders=defaultdict(list)
    for t in record["tickets"]:
        orders[t["date"]].append(t)
    positive_tail=sum(t["filled"]>0 for t in record["tickets"] if t["date"]>"2025-06-11")
    first={}
    for k,field in (("target","transfers"),("order","order_diff"),("fill","fill_diff")):
        event=next((r for r in trace if r[field]),None)
        if event:
            day=event["day"]
            baseline_orders=[t for t in baseline["tickets"] if t["date"]==day]
            affected={code for x in event["transfers"] for code in (x["source"],x["recipient"])}
            first[k]=dict(decision=event,opening_holdings=days[event["signal"]]["holdings"],
                          closing_holdings=days[day]["holdings"],closing_nav=days[day]["nav"],
                          buying_power=days[day]["confirmed_preopen_buying_power"],
                          reserved=days[day]["reserved_buying_power"],
                          baseline_orders=baseline_orders,affected_orders=[t for t in orders[day]
                          if not affected or t["symbol"] in affected])
        else:
            first[k]=None
    partitions=defaultdict(Counter)
    for d in baseline["daily"]:
        day=d["date"]
        row=rows.get(day)
        if row is None:
            label="OPENING_SEED" if day==baseline["daily"][0]["date"] else "UNKNOWN_AFTER_BOUNDARY"
        elif row["state"]=="RISK_ONLY":
            label="UNOBSERVED_MERGED_SIGNAL"
        elif row["fill_diff"]:
            label="FILL_CHANGED"
        elif row["order_diff"]:
            label="ORDER_CHANGED_NO_FILL_DIFFERENCE"
        elif row["transfers"]:
            label="TARGET_CHANGED_ORDERS_EQUAL"
        elif row.get("missing_rank",0) and row["state"]=="SAME_TARGET":
            label="OBSERVABLE_EQUAL_WITH_MISSING_OR_RESTRICTED_INPUT"
        else:
            label="NO_OBSERVED_CHANGE"
        for key in ("all",day[:4],"tail" if day>"2025-06-11" else "prefix"):
            partitions[key][label]+=1
    tail=[r for r in record["daily"] if r["date"]>"2025-06-11"]
    return dict(first=first,coverage={k:dict(v) for k,v in partitions.items()},positive_tail_fills=positive_tail,
                first_tail_holdings=tail[0]["holdings"] if tail else None,
                last_tail_holdings=tail[-1]["holdings"] if tail else None,
                tail_opening_holdings=days["2025-06-11"]["holdings"] if "2025-06-11" in days else None,
                tail_account_days=sum(d>"2025-06-11" for d in days),
                tail_entry_lock_days=sum(d>"2025-06-11" and rows[d]["state"]=="NOT_ORDINARY_ROUTE"
                  and days[d].get("routing_phase")=="G_REQUIRED_EXIT_CARRY" for d in days if d in rows),
                full_window=case["full_window"])


def compile_study(runtime, out):
    out.mkdir(parents=True,exist_ok=True)
    accounts={}
    for f in sorted(runtime.glob("case-*.json")):
        batch=read(f)
        account=batch["account"]
        check(batch["fixed_pre_registration"]==REG_SHA and batch["baseline_parity"]=="PASS","00 receipt")
        check(len(batch["cases"])==8 and batch["observed_through"]=="2025-12-31","incomplete input receipt")
        result={}
        records_by_version={}
        stable=("daily","tickets","settlements","rights","deliveries","elections","residuals","held_clock","outage","checkpoint")
        for version in VERSIONS:
            records={}
            cases={}
            for cell in CELLS:
                item=batch["cases"][version+"/"+cell]
                artifact=item["artifact"]
                blob=runtime/artifact["file"]
                records[cell]=pinned_json(blob,artifact)
                if cell!="00":
                    shutil.copyfile(blob,out/blob.name)
                    cases[cell]=item
                else:
                    cases[cell]={k:v for k,v in item.items() if k!="artifact"} | {
                        "reproduced_local_artifact": artifact,
                        "published_archive": "JOB5-J50-REFERENCE-OUTAGE-BASELINE-CONTINUITY-20261109",
                        "published_parity_receipt": "zero-control-parity.json"}
            records_by_version[version]=records
            reviews={cell:decision_review(records[cell],records["00"],cases[cell]) for cell in CELLS}
            equality={pair:all(records[a][k]==records[b][k] for k in stable)
                      for pair,a,b in (("10_equals_00","10","00"),("01_equals_00","01","00"),
                                       ("11_equals_10","11","10"),("11_equals_01","11","01"))}
            result[version]=dict(windows=paired_windows(records),cases=cases,review=reviews,
                                 exact_archived_fields_equal=equality)
        result["threshold_account_parity"]={cell:all(records_by_version[VERSIONS[0]][cell][k]
                                                ==records_by_version[VERSIONS[1]][cell][k] for k in stable)
                                             for cell in CELLS}
        accounts[account]=result
    check(len(accounts)==4,"four account strata required")
    write(out/"factorial-summary.json",dict(accounts=accounts,preregistration_sha256=REG_SHA,
          baseline="00",factorial=["00","10","01","11"],uses_2026_outcomes=False,formal="UNKNOWN"))


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--runtime",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    compile_study(args.runtime,args.out)
