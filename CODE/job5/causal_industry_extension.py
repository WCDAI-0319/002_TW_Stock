"""Restore the verified April 17 paired state and append only new causal sessions."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

import pandas as pd

from CODE.job5.causal_industry_sources import ROOT, BRANCH, REG, REG_SHA, previous_calendar
from CODE.job5.isolated_exit_clock import ExitClock, HeldClock
from CODE.job5.isolated_source_gate import KEY, M_SELECT, R_SELECT, check, common_rank, digest, exact_pin, rapid_archive
from CODE.job5.overall_baseline import cash_rate_agrees,disposition,event_rows,rows
from CODE.job5.overall_corporate_sources import decimal,dt,table
from CODE.job5.overall_market_sources import inspect
from CODE.job5.proxy_pair_audit import exact, funding
from CODE.job5.proxy_pair_replay import (
    ARMS, MODELS, FEATURE_FIELDS, QUOTES, ProxyBook,
)
from CODE.job5.proxy_pair_sources import TASK as PREVIOUS, anchor_table, selection
from CODE.job5.replay_v5_preopen_35bps import (
    DEFINITION, IDENTITY, SPEC, ExecutionPolicy, calendars, frames, markdown_contract, read, write,
)
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.job5.v5_preopen_execution import InputGap, valid_price
from CODE.research.job4_capital_auction import AuctionInfeasible
from CODE.research.job4_rotation_execution import close_lots


END_PREFIX = "2018-04-17"
BATCH_LAST = "2019-07-31"
D = Decimal
ZERO = D(0)
M_TIERS = dict(zip(M_SELECT,("MONSTER50_RADAR","MONSTER50_CORE"),strict=True))
TIER_ORDER = {t:i for i,t in enumerate(("MONSTER50_RADAR","RAPID20_RADAR","RAPID20_CORE",
                                        "RAPID20_HIGH_PRECISION","MONSTER50_CORE"))}
R_TIERS = {"RAPID_RADAR":"RAPID20_RADAR","RAPID_CORE":"RAPID20_CORE","RAPID_HIGH":"RAPID20_HIGH_PRECISION"}


def ranking(runtime,raw_root,*,rapid_overrides=None,ready_repairs=()):
    receipt = read(runtime/"causal-source.json")
    path = runtime/"causal-m50-selectors.csv.gz"
    check(receipt["candidate_sha256"]==digest(path), "causal candidate source drift")
    monster = pd.read_csv(path,dtype={"date":str,"code":str},usecols=["date","code","selector_id","ret20"])
    monster = monster.assign(lane="M50",tier=monster.selector_id.map(M_TIERS))
    rapid, _ = rapid_archive()
    tier_rows = []
    for name,f in zip(R_SELECT,rapid,strict=True):
        t = f[KEY+["ret20"]].copy()
        t["date"] = t.date.dt.strftime("%Y-%m-%d")
        t["tier"] = R_TIERS[{"D93_8_PARENT_UNCAPPED":"RAPID_RADAR",
                             "REFINE_S_R0.450_V2.500_D36_ON":"RAPID_CORE",
                             "REFINE_W_V2.100_R0.750_D36_ON":"RAPID_HIGH"}[name]]
        t["lane"]="R20"
        tier_rows.append(t)
    raw_rapid=pd.concat(tier_rows,ignore_index=True)
    _, prior_source=previous_calendar()
    rgrade={r[0]:r[-2] for r in prior_source["rows"]}
    ready={r[0] for r in receipt["daily"] if r[1] in {"EVALUATED_COHORT","MATH_WARMUP"}
           and rgrade.get(r[0]) not in {None,"MISSING_EVALUATION"}} | set(ready_repairs)
    branches = {}
    for name in ("retained","recovery_anchor"):
        r=raw_rapid
        if name=="recovery_anchor":
            only25=rapid[0].loc[rapid[0].date.dt.year.eq(2025)]
            _,alt=selection(only25.assign(pit_valid=True),anchor_table(raw_root/"00_Recovery_Anchor_CORE.zip"))
            alt["tier"]=alt.tier.map(R_TIERS)
            r=pd.concat([raw_rapid.loc[~raw_rapid.date.str.startswith("2025")],alt],ignore_index=True)
        if rapid_overrides:
            updated=rapid_overrides[name]
            if not updated.empty:
                years=updated.date.str[:4].unique()
                r=pd.concat([r.loc[~r.date.str[:4].isin(years)],updated],ignore_index=True)
        group=pd.concat([r,monster],ignore_index=True)
        ordinary=group.code.str.fullmatch(r"(?!00)\d{4}")
        ranked=common_rank(group.loc[ordinary & group.date.isin(ready)])
        branch=ranked.loc[ranked.select,["date","code","tier","rank","lane"]].copy()
        branch["priority"]=branch.tier.map(TIER_ORDER)
        check(branch.priority.notna().all(),"unknown candidate tier")
        branch=branch.sort_values(["date","code","priority"],kind="stable").drop_duplicates(KEY,keep="last")
        branches[name]=(ranked,branch)
    a,b=[x[1].loc[x[1].date.lt("2025-01-01"),KEY+["tier","rank"]].reset_index(drop=True) for x in branches.values()]
    pd.testing.assert_frame_equal(a,b)
    old=pd.read_csv(PREVIOUS/"EVIDENCE/proxy-prefix-select.csv",dtype={"date":str,"code":str})
    ranked=branches["retained"][0]
    pre=ranked.loc[ranked.date.lt(END_PREFIX)&ranked.select,["date","code","tier","rank"]].copy()
    pre["tier"]=pre.tier.map({v:k for k,v in R_TIERS.items()})
    old=old.loc[old.date.lt(END_PREFIX)]
    pd.testing.assert_frame_equal(pre.sort_values(["date","code","tier"]).reset_index(drop=True),
                                  old.sort_values(["date","code","tier"]).reset_index(drop=True),rtol=0,atol=1e-15)
    return branches,ready


def read_archive():
    evidence=PREVIOUS/"EVIDENCE"
    manifest=read(evidence/"paired-audit.json")
    old={}
    for key,receipt in manifest["case_audits"].items():
        path=evidence/receipt["artifact"]
        compressed=path.read_bytes()
        raw=gzip.decompress(compressed)
        check(sha256(compressed).hexdigest()==receipt["gzip_sha256"] and
              sha256(raw).hexdigest()==receipt["raw_sha256"], "published predecessor ledger changed")
        old[tuple(key.split("/"))]=json.loads(raw)
    return old


def close_input(frame,chosen):
    f=frame[FEATURE_FIELDS].copy()
    if set(chosen)-set(f.code):
        raise InputGap(f"selected causal symbols lack decision frame: {sorted(set(chosen)-set(f.code))}")
    f["tier_identity"]=f.code.map(chosen)
    f["main_entry_eligible"]=f.tier_identity.notna() & f.research_feature_eligible
    return f


def restore(book,archive,history,old_april16,old_select_digest):
    daily=archive["daily"]
    last, before = daily[-1], daily[-2]
    check(last["date"]==END_PREFIX and before["date"]=="2018-04-16" and not archive["rights"],
          "unsupported predecessor rights or checkpoint date")
    lots=archive["remaining_lots"]
    ids={l["lot_id"] for l in lots}
    check(ids==set(last["candidate_exit_pending"])==set(before["candidate_exit_pending"]) and
          last["holdings"]==before["holdings"] and
          not any(t.get("filled",0) for t in archive["tickets"] if t["date"]==END_PREFIX),
          "cannot recover final prior-close fact set from pending lots")
    buys=[(lot_id,t["date"],n) for t in archive["tickets"] if t["side"]=="BUY" and t.get("filled",0)>0
          for lot_id,n in t["lots"]]
    sequence=[int(k.rsplit("::",1)[-1]) for k,_,_ in buys]
    check(sequence==list(range(1,len(sequence)+1)),"lot sequence drift")
    book.wallet["fill_sequence"]=len(sequence)
    book.wallet["lots"]=lots
    book.bank=D(last["bank"])
    book.pending={k:tuple(map(D,v)) for k,v in archive["pending_at_end"].items()}
    book.wallet["cash"]=float(book.economic())
    book.known={l["accepted"]["identity"]:l["accepted"] for l in lots}
    check(all(l["accepted"]["origin_pool"]==l["current_pool"]=="ACTIVATION" for l in lots),
          "surviving promotion map not recoverable")
    # Derive only still-live lot clocks from prior filled lot anchors and causal closes;
    # no order generation, trade re-execution or portfolio replay for the saved prefix.
    closes={d:f.set_index("code") for d,f in history.items()}
    buys_by_id={lot_id:(day,n) for lot_id,day,n in buys}
    for l in lots:
        key,c=l["lot_id"],l["accepted"]["code"]
        day0,quantity=buys_by_id[key]
        check(day0==l["fill_date"],"remaining lot fill identity drift")
        clock=ExitClock(day0,quantity)
        sales=Counter()
        for t in archive["tickets"]:
            if t["side"]=="SELL" and t.get("filled",0)>0:
                sales[t["date"]]+=sum(n for k,n in t["lots"] if k==key)
        for row in daily:
            d=row["date"]
            if d<day0: continue
            clock=replace_clock(clock,sales[d])
            f=closes[d]
            observed=c in f.index and bool(f.at[c,"observed_tradability_proxy"])
            price=f.at[c,"close"] if observed else None
            clock=clock.close(day=d,close=D(str(price)) if valid_price(price) else None,
                comparable_basis=D(str(l["cost_basis"])),observed=observed,halted=False,stale=not observed,
                required_g=bool(f.G_state.eq("RED").all()))
            check(bool(clock.pending_since)==(key in row.get("candidate_exit_pending",[])),
                  f"saved Exit clock differs {key}/{d}")
        check(clock.lot_shares==l["quantity"],"saved lot quantity mismatch")
        book.exit_clocks[key]=clock
    for day,frame in history.items():
        if day==END_PREFIX: break
        book.mark(frame,day)
    check(all(book.mark_dates.get(c)=="2018-04-16" for c in book.shares()),
          "remaining checkpoint lot cannot reconstruct projected prior facts")
    prices={c:book.marks[c] for c in book.shares() if c in set(
        history["2018-04-16"].loc[history["2018-04-16"].observed_tradability_proxy,"code"])}
    projected=close_lots(book.wallet,sorted(ids),prices,cost_bps=35.)["wallet"]
    check(not projected["lots"],"checkpoint previous-facts exit projection differs")
    book.attach_new_signals(END_PREFIX,"2018-04-16",old_april16,old_select_digest)
    book.previous_facts=book.route(close_input(history["2018-04-16"],old_april16),"2018-04-16",END_PREFIX,
                                  projected,float(last["G_cap"]),facts_only=True)
    book.previous_cap=float(last["G_cap"])
    book.mark(history[END_PREFIX],END_PREFIX)
    check(book.shares()==last["holdings"],"restored inventory")
    exact(book.economic()+sum(D(str(book.marks[c]))*q for c,q in book.shares().items()),last["nav"],"restored NAV")
    if book.arm=="held250-rule":
        end=archive["held_clock"][-1]
        check(end["day"]==END_PREFIX and end["epoch"]==65,"held epoch checkpoint")
        book.held_clock=HeldClock(end["epoch"]+1,end["reset"])
    return dict(bank=str(book.bank),pending=book.pending,holdings=book.shares(),wallet_sequence=len(sequence),
                previous_cap=book.previous_cap,previous_facts_sha256=sha256(book.previous_facts.to_csv(index=False).encode()).hexdigest(),
                epoch=book.held_clock.epoch,reset=book.held_clock.reset,exit_count=len(book.exit_clocks),
                lot_clocks={k:{"filled":v.fill_day,"count":v.valid_closes,"pending":v.pending_since,"reason":v.reason}
                            for k,v in book.exit_clocks.items()})


def replace_clock(clock,sold):
    from dataclasses import replace
    check(0<=sold<clock.lot_shares,"remaining lot became negative or closed")
    return replace(clock,lot_shares=clock.lot_shares-sold)


def venue(runtime,dates):
    refs={}
    for name in ("route-extension","route-2019-january","route-2019-feb-jul"):
        refs.update(read(runtime/(name+".json")))
    actual, known, events=defaultdict(set),defaultdict(set),defaultdict(set)
    monthly_missing=set()
    for key,pin in refs.items():
        if "sha256" not in pin:
            if "-altered-" in key:
                monthly_missing.add(key[-10:])
                continue
            raise InputGap("missing venue report "+key)
        raw=(runtime/(key+".json")).read_bytes()
        check(sha256(raw).hexdigest()==pin["sha256"] and inspect(raw,key)==pin["rows"],f"venue evidence drift {key}")
        item=json.loads(raw)
        if "-events-" in key:
            for day,c,term in event_rows(item,key.startswith("otc")):
                events[day].add(c)
        elif "-disposal-" in key:
            for c,announcement,start,end in disposition(item,key.startswith("otc")):
                for signal,day in zip(dates,dates[1:]):
                    if start<=day<=end:
                        actual[day].add(c)
                        if announcement<=signal: known[day].add(c)
        else:
            for row in rows(item):
                code=row[0].strip()
                if re.fullmatch(r"\d{4}",code) and (key.startswith("twse") or
                    any(row[i].strip() in {"Y","\uFF39"} for i in (2,3,4,6))):
                    actual[key[-10:]].add(code)
    twse,_=market_actions(ROOT)
    for day,codes in twse.groupby("event_date").code.agg(set).items():
        events[day].update(codes)
    return known,actual,events,monthly_missing


def cash_terms(runtime):
    manifest=read(runtime/"rights-source-manifest.json")
    exchange={}
    old_routes=read(runtime/"route-extension.json")
    jan_routes=read(runtime/"route-2019-january.json")
    for name,otc,receipt in (
        ("otc-events-2018-tail",True,old_routes["otc-events-2018-tail"]),
        ("twse-events-2018",False,manifest["twse-events-2018"]),
        ("otc-events-2019",True,jan_routes["otc-events-2019"]),
        ("twse-events-2019",False,jan_routes["twse-events-2019"]),
    ):
        p=runtime/(name+".json")
        check(digest(p)==receipt["sha256"],f"ex-event source hash {name}")
        for day,code,term in event_rows(read(p),otc):
            exchange[day,code]=term | {"exchange_source_sha256":receipt["sha256"]}
    result=defaultdict(dict)
    conflicts=set()
    for name in ("sii","otc","sii-2019","otc-2019"):
        market=name.split("-")[0]
        pin=manifest[name]
        p=runtime/pin["path"]
        check(digest(p)==pin["sha256"],"issuer terms source drift")
        for row in table(p.read_bytes()):
            if len(row) not in (18,19) or not re.fullmatch(r"\d{4}",row[0]):
                continue
            code=row[0]
            ex, pay, known, ex_stock = (
                dt(row[i]) if re.fullmatch(r"\d{3}/\d{2}/\d{2}",row[i]) else None
                for i in (10,11,-3,6)
            )
            event=exchange.get((ex,code))
            if not (event and ex and pay and known and known<ex<=pay and event["kind"] in {"息","除息"}
                    and event["venue"]==("TWSE" if market=="sii" else "TPEx")):
                continue
            try:
                amount=decimal(row[7])+decimal(row[8])
                stocks=decimal(row[4])+decimal(row[5])
                offer=decimal(row[12]) or decimal(row[13])
            except ArithmeticError:
                continue
            if not amount or stocks or offer or ex_stock==ex or not cash_rate_agrees(amount,event["cash_rate"]):
                continue
            term=dict(symbol=code,ex_date=ex,payment_date=pay,gross_cash_per_share=str(amount),
                      floor_to_whole_ntd=True,announcement_date=known,announcement_time=row[-2],
                      filing_source_sha256=pin["sha256"],issuer_row=row,
                      exchange_source_sha256=event["exchange_source_sha256"])
            previous=result[ex].get(code)
            if previous and (previous["payment_date"],previous["gross_cash_per_share"])!=(pay,str(amount)):
                conflicts.add((ex,code))
            else:
                result[ex][code]=term
    for ex,c in conflicts:
        result[ex].pop(c,None)
    return result,exchange

def run(runtime,raw_root):
    check(exact_pin(REG,REG_SHA),"preregistration changed")
    branches,ready=ranking(runtime,raw_root)
    rank,selected=branches["retained"]
    winners={day:dict(zip(d.code,d.tier,strict=True)) for day,d in selected.groupby("date")}
    source=read(runtime/"causal-source.json")
    mgrade={r[0]:r[1] for r in source["daily"]}
    first=source["first_possible_rank_decision"]
    check(first>=END_PREFIX,"bounded cohort changes predecessor decision scope")
    _, prior_source=previous_calendar()
    rgrade={r[0]:r[-2] for r in prior_source["rows"]}
    dates,settle=calendars(ROOT)
    start=dates.index("2018-01-02")
    run_frames={}
    for day,frame in frames(ROOT,dates,first_index=start):
        if day>BATCH_LAST: break
        run_frames[day]=frame
    history={day:f for day,f in run_frames.items() if day<=END_PREFIX}
    meta=read(ROOT/DEFINITION)
    cell,=[r["cell"] for r in meta["protocol"]["cases"] if r["cost_bps"]==10 and r["cell"]["identity"]==IDENTITY]
    policy=ExecutionPolicy.from_spec(markdown_contract(ROOT/SPEC,"project-governance"),"JOB5")
    bindings={}
    for year in (2018,2019):
        path=f"DATA/derived/job4_capital_rotation_20261002/book_{year}.csv.gz"
        bindings[year]=(path,digest(ROOT/path))
    old=read_archive()
    books={(a,m):ProxyBook(m,a,cell,bindings,settle,policy) for a in ARMS for m in MODELS}
    old_select=PREVIOUS/"EVIDENCE/proxy-prefix-select.csv"
    old_select_digest=sha256(old_select.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
    checkpoint={}
    for key,book in books.items():
        checkpoint["/".join(key)]=restore(book,old[key],history,winners.get("2018-04-16",{}),old_select_digest)
    known,actual,events,route_gaps=venue(runtime,[d for d in dates if END_PREFIX<=d<=BATCH_LAST])
    terms,exchange=cash_terms(runtime)
    for day,code in exchange:
        events[day].add(code)
    used_terms={}
    input_sha=source["candidate_sha256"]
    signal=END_PREFIX
    stopped={}
    for day,frame in run_frames.items():
        if day<=END_PREFIX: continue
        active=[mode for mode in MODELS if mode not in stopped]
        if not active: break
        block={"day":day,"signal":signal}
        if signal not in ready:
            for mode in active:
                stopped[mode]=block|{"reason":"SOURCE_EVALUATION_GAP","M50":mgrade[signal],"R20":rgrade[signal]}
            break
        if day in route_gaps:
            for mode in active:
                stopped[mode]=block|{"reason":"ROUTE_REPORT_MISSING"}
            break
        check(run_frames[signal].source_cutoff.eq("DATE_CLOSE").all() and
              run_frames[signal].earliest_executable_date.eq(pd.Timestamp(day)).all(),"new close clock")
        for mode in active:
            pair={k:b for k,b in books.items() if k[1]==mode}
            held={"/".join(k):{c:q for c,q in b.shares().items() if c in events[day] and c not in terms.get(day,{})}
                  for k,b in pair.items()}
            if any(held.values()):
                stopped[mode]=block|{"reason":"UNRESOLVED_HELD_EVENT","shares":held,
                                     "exchange_terms":{c:exchange.get((day,c)) for positions in held.values() for c in positions}}
                continue
            intent_counts={k:len(b.intent_changes) for k,b in pair.items()}
            frozen={}
            failed_case=None
            try:
                signal_frame=close_input(run_frames[signal],winners.get(signal,{}))
                for k,b in pair.items():
                    failed_case="/".join(k)
                    frozen[k]=b.prepare(signal_frame,day,signal,winners.get(signal,{}),input_sha,known[day])
            except (InputGap,AuctionInfeasible) as exc:
                for k,b in pair.items():
                    del b.intent_changes[intent_counts[k]:]
                observed=set(run_frames[signal].loc[run_frames[signal].observed_tradability_proxy,"code"])
                positions={"/".join(k):{c:{"shares":n,"last_mark":b.marks.get(c),"mark_date":b.mark_dates.get(c),
                    "observed_on_signal":c in observed,"prior_route_restricted":c in known[day]}
                    for c,n in b.shares().items()} for k,b in pair.items()}
                stopped[mode]=block|{"reason":"EXECUTION_PREOPEN","detail":str(exc),"case":failed_case,
                    "G_cap":float(run_frames[signal].G_deployable_cap.iloc[0]),"holdings":positions}
                continue
            quotes=frame.set_index("code")[QUOTES].to_dict("index")
            for k,b in pair.items():
                eligible=[terms[day][c] for c in b.shares().keys() & terms.get(day,{}).keys()]
                for row in eligible:
                    used_terms[day,row["symbol"]]=row
                b.finish(frozen[k],frame,quotes,events[day],eligible,actual[day])
                b.daily[-1]["branch"]=BRANCH
        if len(stopped)<len(MODELS):
            signal=day
    for mode in MODELS:
        stopped.setdefault(mode,{"day":next(d for d in dates if d>BATCH_LAST),"signal":signal,"reason":"ROUTE_BATCH_CUTOFF"})
    last_by_mode={mode:books[(ARMS[0],mode)].daily[-1]["date"] if books[(ARMS[0],mode)].daily else END_PREFIX
                  for mode in MODELS}
    boundary=min(stopped.values(),key=lambda b:b["day"])
    cases={}
    for k,b in books.items():
        label="/".join(k)
        file="-".join(k)+"-extension.json"
        cases[label]={"file":file,"sha256":write(runtime/file,{"daily":b.daily,"tickets":b.tickets,
            "settlements":b.settlements,"held_clock":b.held_journal,"pending":b.pending,"remaining_lots":b.wallet["lots"],
            "rights":b.rights,"intent_changes":b.intent_changes})}
    impact={}
    for name,(r,sel) in branches.items():
        years={}
        for year in range(2018,2026):
            filter_=r.date.str.startswith(str(year))
            years[str(year)]={"eligible_decision_days":sum(d.startswith(str(year)) for d in ready),
                              "merged_rows":int(filter_.sum()),"select075_rows":int((filter_ & r.select).sum()),
                              "selected_symbols":int(sel.date.str.startswith(str(year)).sum())}
        impact[name]=years
    versions=[]
    for _, selected in branches.values():
        versions.append(selected.loc[selected.date.str.startswith("2025"),KEY+["tier","rank"]])
    changes=versions[0].merge(versions[1],on=KEY,how="outer",suffixes=("_retained","_anchor"),indicator=True)
    both=changes["_merge"].eq("both")
    tier_diff=both & changes.tier_retained.ne(changes.tier_anchor)
    rank_diff=both & changes.rank_retained.sub(changes.rank_anchor).abs().gt(1e-15)
    changed=~both | tier_diff | rank_diff
    sensitivity={"retained_only":int(changes["_merge"].eq("left_only").sum()),
                 "recovery_anchor_only":int(changes["_merge"].eq("right_only").sum()),
                 "shared_tier_changed":int(tier_diff.sum()),"shared_rank_changed":int(rank_diff.sum()),
                 "affected_dates":int(changes.loc[changed,"date"].nunique()),
                 "available_decision_dates":sum(d.startswith("2025") for d in ready)}
    write(runtime/"causal-extension.json",{"branch":BRANCH,"checkpoint":checkpoint,"cases":cases,"boundary":boundary,
         "last":max(last_by_mode.values()),"last_by_mode":last_by_mode,"common_last":min(last_by_mode.values()),
         "boundary_by_mode":stopped,"rank_impact":impact,"threshold_2025_sensitivity":sensitivity,
         "m50_first_possible_rank_decision":first,"source_sha256":digest(runtime/"causal-source.json"),
         "used_terms":list(used_terms.values()),"admitted_cash_terms":sum(map(len,terms.values())),
         "prior_prefix_replayed":False,"uses_2026_outcomes":False})
    print(json.dumps({"last":last_by_mode,"boundary":stopped}))


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--runtime",type=Path,required=True)
    p.add_argument("--raw-root",type=Path,required=True)
    a=p.parse_args()
    check(a.runtime.resolve().is_relative_to(ROOT/"DATA/local"),"runtime must be in DATA/local")
    run(a.runtime,a.raw_root)


if __name__=="__main__":
    main()
