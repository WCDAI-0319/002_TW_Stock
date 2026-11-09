"""Run the preregistered J5.1 factorial on the original bounded execution engine."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from decimal import Decimal
import gzip
from hashlib import sha256
import json
from math import log
from pathlib import Path

import pandas as pd

from CODE.job5.bounded_checkpoint import PAIR_END
from CODE.job5.bounded_continuity import context
from CODE.job5.bounded_market import cash_and_stock, precision_quotes, read_market
from CODE.job5.bounded_source_repair import MISSING
from CODE.job5.causal_industry_extension import BRANCH, END_PREFIX, cash_terms, close_input, venue
from CODE.job5.full_window_attribution import archive_cases, group
from CODE.job5.isolated_source_gate import check, digest, exact_pin
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.proxy_pair_replay import OPEN, QUOTES, TASK as EARLY_TASK, route_evidence, winner
from CODE.job5.reference_outage import OutageBook, fingerprint
from CODE.job5.reference_outage_source import REG as OUTAGE_REG, ROOT, rebuild_sources
from CODE.job5.replay_v5_preopen_35bps import frames, read, write
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.job5.v5_preopen_execution import InputGap, PreopenBook
from CODE.research.job4_capital_auction import AuctionInfeasible, DEFAULT_PARAMETERS
from CODE.research.job4_rotation_execution import wallet_value

TASK = ROOT / "RESULTS/JOB5-J51-BOUNDED-MECHANISM-FACTORIAL-20261109"
REG = TASK / "EVIDENCE/preregistered-factorial.json"
REG_SHA = "86364d0d3dcb85c1a9d449d4ae89f609d8deee4a024268b89229379cbfaafd65"
SPLICE = "2025-06-11"
START = Decimal(1000000)
ZERO = Decimal(0)
EPS = 1e-10
VERSIONS = ("retained", "recovery_anchor")
CELLS = ("00", "10", "01", "11")
FLOOR = DEFAULT_PARAMETERS["minimum_target_weight"]


class MechanismBook(OutageBook):
    def __init__(self, factor, *args):
        super().__init__(*args)
        self.factor = factor
        self.carrier = "early"
        self.witness = {}

    def preopen(self, frame, signal, day):
        self.witness = dict(state="NOT_ORDINARY_ROUTE", transfers=[])
        if self.carrier in {"early", "middle"}:
            return PreopenBook.preopen(self, frame, signal, day)
        return super().preopen(frame, signal, day)

    def close(self, ready, frame, fees, checks, cash_actions):
        if self.carrier in {"early", "middle"}:
            PreopenBook.close(self, ready, frame, fees, checks, cash_actions)
            field = ("activation", "ELIGIBLE_AFTER_FIRST_EVALUATED_CLOSE") if self.carrier=="early" else ("branch", BRANCH)
            self.daily[-1][field[0]] = field[1]
        else:
            super().close(ready, frame, fees, checks, cash_actions)

    def record_funding_clip(self, day, code, requested, count, limit, cash_before_buy):
        recorder = super().record_funding_clip if day > SPLICE else super(OutageBook, self).record_funding_clip
        recorder(day, code, requested, count, limit, cash_before_buy)

    def adjust_ordinary_targets(self, result, frame, signal, day, projected, cap):
        targets = result["targets"]
        if not (frame.G_state.eq("GREEN").all() and result["routing_phase"].startswith("MAIN_")):
            return result
        actual = wallet_value(self.wallet, self.marks)
        if self.released_lots(day) or self.required or targets.reason.isin({"EXIT", "G_REDUCTION"}).any() or (
                actual["stocks"] > cap * actual["nav"] + 1e-6):
            self.witness["state"] = "PROTECTED_EXIT_OR_G"
            return result

        ranks = frame.set_index("code").ret20_percentile
        t = targets.loc[targets.tradable & targets.legal & targets.target_pool.eq("MAIN") &
                        targets.target_weight.ge(FLOOR)].copy()
        t["percentile"] = t.code.map(ranks)
        if t.empty:
            self.witness["state"] = "NO_ROUTINE_ROWS"
            return result
        valid = t.percentile.notna() & ~t.code.isin(self.prior_route_blocks)
        t = t.loc[valid]
        costs = defaultdict(list)
        for lot in self.wallet["lots"]:
            costs[lot["accepted"]["code"]].append(lot["cost_basis"])
        rows = {r.Index:r for r in t.itertuples()}
        reductions = [i for i,r in rows.items() if r.reason=="RANK_DEMOTION_REDUCE"
                      and r.current_pool=="MAIN" and r.code in costs]
        increases = [i for i,r in rows.items() if r.reason in {"ADD","NEW_ENTRY"}
                     and r.target_weight-r.current_weight > EPS]
        wins = [i for i in reductions if rows[i].percentile>.5
                and self.marks[rows[i].code]>max(costs[rows[i].code])]
        weak = [i for i in reductions if rows[i].percentile<.5
                and self.marks[rows[i].code]<min(costs[rows[i].code])]
        self.witness.update(state="SAME_TARGET", winner_candidates=len(wins), weak_candidates=len(weak),
                            increase_candidates=len(increases), missing_rank=int((~valid).sum()))
        targets = targets.copy()
        used = set()

        def transfer(source, recipient, delta, mechanism):
            if delta <= EPS:
                return
            a, b = rows[source], rows[recipient]
            targets.loc[source, "target_weight"] -= delta
            targets.loc[recipient, "target_weight"] += delta
            used.update((source,recipient))
            self.witness["transfers"].append(dict(mechanism=mechanism, source=a.code, recipient=b.code,
                source_weight=a.target_weight, recipient_weight=b.target_weight, delta=delta,
                source_rank=a.percentile, recipient_rank=b.percentile))

        if self.factor[0]=="1" and wins and increases:
            i = min(wins, key=lambda k:(-rows[k].percentile,rows[k].code))
            j = min(increases,key=lambda k:(rows[k].percentile,rows[k].code))
            a,b=rows[i],rows[j]
            transfer(j,i,min(.0025,(a.current_weight-a.target_weight)/2,
                             (b.target_weight-b.current_weight)/2,b.target_weight-FLOOR),"winner")
        donors=[i for i in weak if i not in used]
        buyers=[i for i in increases if i not in used and rows[i].percentile>.5]
        if self.factor[1]=="1" and donors and buyers:
            i=min(donors,key=lambda k:(rows[k].percentile,rows[k].code))
            j=min(buyers,key=lambda k:(-rows[k].percentile,rows[k].code))
            transfer(i,j,min(.0025,rows[i].target_weight-FLOOR),"weak")

        if used:
            targets["delta"] = targets.target_weight-targets.current_weight
            base = result["targets"]
            check(abs(targets.target_weight.sum()-base.target_weight.sum())<EPS and
                  targets.target_weight.sum()<=cap+EPS and
                  targets.target_weight.gt(0).equals(base.target_weight.gt(0)),
                  "treatment changed envelope or membership")
            check(all(targets.at[i,"delta"]*base.at[i,"delta"]>0 for i in used), "treatment changed direction")
            self.witness["state"]="TARGET_CHANGED"
            return result | {"targets":targets}
        return result


def input_context(runtime, old, overall, raw_root):
    cell, policy, dates, settle, bindings = context()
    w, ready, _ = rebuild_sources(raw_root,runtime)
    repaired = read(runtime/"causal-source.json")["candidate_sha256"]
    original = read(old/"causal-source.json")["candidate_sha256"]
    select = EARLY_TASK / "EVIDENCE/proxy-prefix-select.csv"
    old_sha = "bf26fe47f821c87a66df688b7a45614cc12fcd5943f720ddcc84bb14ab93dc75"
    check(exact_pin(select,old_sha),"early archived decision input")
    early = {day:winner(rows) for day,rows in pd.read_csv(select,dtype={"code":str,"date":str}).groupby("date")}
    prefix_dates = [d for d in dates if OPEN<=d<=END_PREFIX]
    early_known, early_actual, early_events = route_evidence(prefix_dates)
    twse,_ = market_actions(ROOT)
    for day,codes in twse.groupby("event_date").code.agg(set).items():
        early_events[day].update(codes)
    middle_known,middle_actual,middle_events,missing = venue(old,[d for d in dates if END_PREFIX<=d<="2019-07-31"])
    middle_cash,exchange = cash_terms(old)
    for day,code in exchange:
        middle_events[day].add(code)
    known,actual,events,checked,_ = read_market(runtime,old,overall,dates)
    cash,joint = cash_and_stock(runtime,old,overall,events)
    outage=set(read(OUTAGE_REG)["suspended_closes"])
    return dict(cell=cell,policy=policy,dates=dates,settle=settle,bindings=bindings,w=w,ready=ready,early=early,
                old_sha=old_sha,original=original,repaired=repaired,outage=outage,
                early_environment=(early_known,early_actual,early_events,{},{}),
                middle_environment=(middle_known,middle_actual,middle_events,middle_cash,{}),middle_missing=missing,
                environment=(known,actual,events,cash,joint),checked=checked)


def session(c,mode,version,day,signal):
    if day<=END_PREFIX:
        return "early",c["early"].get(signal,{}),c["old_sha"],c["early_environment"],None
    if day<=PAIR_END[mode]:
        gap = "ROUTE_REPORT_MISSING" if day in c["middle_missing"] else None
        return "middle",c["w"][version].get(signal,{}),c["original"],c["middle_environment"],gap
    chosen=c["w"][version].get(signal,{})
    sha = (fingerprint({"signal":signal,"selected":chosen}) if day>SPLICE else
           c["repaired"] if signal>=min(MISSING.values()) else c["original"])
    gap = None
    if signal not in c["ready"] and signal not in c["outage"]:
        gap = "SOURCE_EVALUATION_GAP"
    if not all((day,v) in c["checked"] for v in ("TWSE","TPEx")):
        gap = "ROUTE_REPORT_MISSING"
    return "late",chosen,sha,c["environment"],gap


def append_day(book, phase, signal_frame, day, signal, current, quotes, chosen, sha, environment, outage):
    known,actual,events,cash,joint=environment
    actions=cash.get(day,{})
    deliveries=joint.get(day,{})
    missing=book.shares().keys() & events[day].keys() if isinstance(events[day],dict) else book.shares().keys() & events[day]
    missing = missing - (actions.keys() | deliveries.keys())
    if missing:
        return dict(reason="HELD_RIGHTS_NOT_ADMITTED", positions={c:book.shares()[c] for c in sorted(missing)},
                    evidence={c:events[day].get(c) for c in sorted(missing)} if isinstance(events[day],dict) else None)
    book.carrier=phase
    if phase=="middle":
        actions={code:a for code,a in actions.items() if code in book.shares()}
    try:
        book.validate_day(day,current,deliveries)
        if outage:
            book.witness=dict(state="RISK_ONLY",transfers=[])
            plan=book.prepare_outage(signal_frame,day,signal,known[day])
        else:
            plan=book.prepare(signal_frame,day,signal,chosen,sha,known[day])
        book.finish_session(plan,current,quotes,set(events[day]),list(actions.values()),deliveries,actual[day])
    except (InputGap,AuctionInfeasible) as exc:
        return dict(reason="PREOPEN_OR_CLAIM_BOUNDARY",detail=str(exc),holdings=book.shares())
    return None



def canonical(value):
    def encode(obj):
        return str(obj) if isinstance(obj,Decimal) else obj.item()
    return json.loads(json.dumps(value,default=encode,allow_nan=False))


def compare_day(book, old, old_tickets, old_clocks, key, day, before):
    new=canonical(book.daily[-1])
    numeric={"nav","economic_cash","fees","bank","bank_preopen","marked_holdings","confirmed_preopen_buying_power",
             "reserved_buying_power","stock_fraction","trade_receivable","trade_payable","dividend_receivable",
             "nonspendable_stock_claim","nonspendable_fraction_claim"}
    for field,value in old.items():
        check(field in new, f"{key}/{day} missing {field}")
        if field in numeric:
            exact(new[field],value,f"{key}/{day} {field}")
        else:
            check(new[field]==value, f"{key}/{day} field {field}: {new[field]} vs {value}")
    fresh=canonical(book.tickets[before:])
    expected=old_tickets[day]
    check(len(fresh)==len(expected),f"{key}/{day} ticket count {len(fresh)} vs {len(expected)}")
    for actual,prior in zip(fresh,expected,strict=True):
        check(actual==prior,f"{key}/{day} ticket {actual} vs {prior}")
    if day in old_clocks:
        check(canonical(book.held_journal[-1])==old_clocks[day],f"{key}/{day} held epoch")


def audit_summary(book, base, block, trace):
    prior=START
    peak=START
    drawdown=ZERO
    annual={}
    fee=turnover=exposure=ZERO
    exits=Counter()
    tickets=group(book.tickets,"date")
    settlements=group(book.settlements,"observed_on")
    rights=defaultdict(list)
    for action in book.rights:
        rights[action.get("observed_on",action["date"])].append(action)
    elections=group(book.elections,"day")
    deliveries=group(book.deliveries,"day")
    last_bank=START
    last_recv=last_pay=last_claim=ZERO
    holdings=Counter()
    for r in book.daily:
        day=r["date"]
        nav=Decimal(str(r["nav"]))
        s=annual.setdefault(day[:4],dict(start=prior,end=nav,peak=prior,mdd=ZERO,fees=ZERO,turnover=ZERO,
                                         exposure_sum=ZERO,days=0,g_excess_days=0,positive_buys=0,positive_sells=0))
        gross=ZERO
        amounts={"SELL":ZERO,"BUY":ZERO}
        fees_side={"SELL":ZERO,"BUY":ZERO}
        reserve=ZERO
        for t in tickets[day]:
            if t["side"]=="BUY" and t["status"]!="DEFERRED":
                reserve+=t["shares"]*Decimal(str(t["limit"]))*Decimal("1.0035")
            if t["filled"]:
                value=t["filled"]*Decimal(str(t["price"]))
                exact(t["fees"],value*Decimal(".0035"),"independent execution fee")
                amounts[t["side"]]+=value
                fees_side[t["side"]]+=Decimal(str(t["fees"]))
                holdings[t["symbol"]]+=t["filled"]*(1 if t["side"]=="BUY" else -1)
                gross+=value
                if t["side"]=="SELL":
                    label="G_REQUIRED" if t["forced"] else t.get("intent_reason","UNKNOWN")
                    exits[label]+=1
                    s["positive_sells"]+=1
                else:
                    s["positive_buys"]+=1
        for event in deliveries[day]:
            if event["kind"]=="RELEASE_AFTER_CLOSE":
                holdings[event["code"]]+=event["whole"]
        check(dict(+holdings)==r["holdings"] and min(holdings.values(),default=0)>=0,f"{day} stock lots")
        receipts=sum((Decimal(str(x["receivable"])) for x in settlements[day]),ZERO)
        payments=sum((Decimal(str(x["payable"])) for x in settlements[day]),ZERO)
        earned=sum((Decimal(str(x["amount"])) for x in rights[day] if x["kind"]=="EX_DATE_RECEIVABLE"),ZERO)
        paid=sum((Decimal(str(x["amount"])) for x in rights[day] if x["kind"]=="DIVIDEND_PAYMENT"),ZERO)
        election=sum((Decimal(str(x["cost"])) for x in elections[day] if x["result"]=="ELECT"),ZERO)
        bank,recv,pay,claim=(Decimal(str(r[k])) for k in ("bank","trade_receivable","trade_payable","dividend_receivable"))
        exact(bank-last_bank,receipts-payments+paid-election,f"{day} bank movement")
        exact(recv-last_recv,amounts["SELL"]-fees_side["SELL"]-receipts,f"{day} receivable")
        exact(pay-last_pay,amounts["BUY"]+fees_side["BUY"]-payments,f"{day} payable")
        exact(claim-last_claim,earned-paid,f"{day} dividends")
        last_bank,last_recv,last_pay,last_claim=bank,recv,pay,claim
        exact(reserve,r["reserved_buying_power"],f"{day} reserve witness")
        exact(r["fees"],gross*Decimal(".0035"),f"{day} daily fees")
        fees=Decimal(str(r["fees"]))
        stock=Decimal(str(r["marked_holdings"]))+Decimal(str(r.get("nonspendable_stock_claim",0)))
        claims=Decimal(str(r.get("nonspendable_fraction_claim",0)))
        trade_cash=Decimal(str(r["bank"]))+Decimal(str(r["trade_receivable"]))-Decimal(str(r["trade_payable"]))
        exact(nav,trade_cash+Decimal(str(r["dividend_receivable"]))+stock+claims,f"{day} accounting identity")
        check(Decimal(str(r["reserved_buying_power"]))<=Decimal(str(r["confirmed_preopen_buying_power"])),
              f"{day} reservations exceed power")
        s["end"]=nav
        s["days"]+=1
        s["peak"]=max(s["peak"],nav)
        s["mdd"]=min(s["mdd"],nav/s["peak"]-1)
        s["fees"]+=fees
        s["turnover"]+=gross/prior
        s["exposure_sum"]+=stock/nav
        s["g_excess_days"]+=stock > Decimal(str(r["G_cap"]))*nav+Decimal(".00001")
        fee+=fees
        turnover+=gross/prior
        exposure+=stock/nav
        peak=max(peak,nav)
        drawdown=min(drawdown,nav/peak-1)
        prior=nav
    for s in annual.values():
        s["return"]=s["end"]/s["start"]-1
        s["log_wealth"]=log(float(s["end"]/s["start"]))
        s["mean_exposure"]=s["exposure_sum"]/s["days"]
    flags=Counter(r["state"] for r in trace)
    for year,row in annual.items():
        yearly=[r for r in trace if r["day"].startswith(year)]
        row["decision_coverage"]=dict(Counter(r["state"] for r in yearly))
        row["order_divergence_days"]=sum(r["order_diff"] for r in yearly)
        row["fill_divergence_days"]=sum(r["fill_diff"] for r in yearly)
    through=book.daily[-1]["date"]
    unresolved=len(base["daily"])-len(book.daily) if block else 0
    summary=dict(days=len(book.daily),through=through,nav=prior,return_=prior/START-1,
                 log_wealth=log(float(prior/START)),mdd=drawdown,fees=fee,turnover=turnover,
                 mean_exposure=exposure/len(book.daily),annual=annual,exits=dict(exits),decision_coverage=dict(flags),
                 first_target=next((r for r in trace if r["transfers"]),None),
                 first_order=next((r for r in trace if r["order_diff"]),None),
                 first_fill=next((r for r in trace if r["fill_diff"]),None),
                 boundary=block, unknown_after_boundary_days=unresolved,
                 full_window="UNKNOWN" if block else "EVALUATED")
    return summary


def pack(out,name,value):
    path=out/(name+".json")
    raw=write(path,value)
    packed=path.with_suffix(".json.gz")
    packed.write_bytes(gzip.compress(path.read_bytes(),mtime=0))
    return dict(file=packed.name,raw_sha256=raw,gzip_sha256=digest(packed))


def run(c,out,account,baseline_only=False,last=None):
    cases,tails,receipts,_=archive_cases()
    original=cases[account]
    arm,mode=account.split("/")
    prior_days={r["date"]:r for r in original["daily"]}
    prior_tickets=group(original["tickets"],"date")
    prior_clocks={r["day"]:r for r in original["held_clock"]}
    cutoff=last or c["dates"][-1]
    factors=("00",) if baseline_only else CELLS
    books={("retained",f):MechanismBook(f,mode,arm,c["cell"],c["bindings"],c["settle"],c["policy"]) for f in factors}
    stops={}
    traces=defaultdict(list)
    fork=min(d for d in c["w"]["retained"].keys() | c["w"]["recovery_anchor"].keys()
             if c["w"]["retained"].get(d,{})!=c["w"]["recovery_anchor"].get(d,{}))
    previous=signal=None
    for day,frame in frames(ROOT,c["dates"],first_index=c["dates"].index(OPEN)):
        if day>cutoff:
            break
        if day==OPEN:
            for book in books.values():
                book.initialize(frame,day)
                book.daily[-1].update(activation="DISABLED_BY_RESEARCH_DESIGN",original_preopen="UNKNOWN")
                compare_day(book,prior_days[day],prior_tickets,prior_clocks,account,day,0)
            previous,signal=frame,day
            continue
        check(previous.source_cutoff.eq("DATE_CLOSE").all() and
              previous.earliest_executable_date.eq(pd.Timestamp(day)).all(),f"clock {day}")
        if signal==fork:
            for f in factors:
                source=("retained",f)
                target=("recovery_anchor",f)
                books[target]=deepcopy(books[source])
                traces[target]=deepcopy(traces[source])
                if source in stops:
                    stops[target]=deepcopy(stops[source])
        quotes=frame.set_index("code")[QUOTES].to_dict("index")
        if day>PAIR_END[mode]:
            quotes=precision_quotes(day,quotes)
        for version in tuple(dict.fromkeys(k[0] for k in books)):
            phase,chosen,sha,environment,gap=session(c,mode,version,day,signal)
            source=close_input(previous,chosen)
            for f in factors:
                key=version,f
                if key in stops:
                    continue
                book=books[key]
                before=len(book.tickets)
                prior_inventory_equal=book.shares()==prior_days[signal]["holdings"]
                blocked=dict(reason=gap) if gap else append_day(book,phase,source,day,signal,frame,quotes,chosen,
                                                              sha,environment,signal in c["outage"])
                if blocked:
                    if f=="00":
                        raise ValueError(f"baseline {account}/{day}: {blocked}")
                    stops[key]=dict(day=day,signal=signal,**blocked)
                    print(account,key,"boundary",stops[key],flush=True)
                    continue
                if f=="00":
                    compare_day(book,prior_days[day],prior_tickets,prior_clocks,account,day,before)
                fresh=canonical(book.tickets[before:])
                old=prior_tickets[day]
                order=lambda ts:[(t["symbol"],t["side"],t["lot"],t["shares"],t["limit"],t["status"]=="DEFERRED") for t in ts]
                fill=lambda ts:[(t["symbol"],t["side"],t["lot"],t["filled"],t["price"]) for t in ts if t["filled"]]
                order_diff,fill_diff=order(fresh)!=order(old),fill(fresh)!=fill(old)
                traces[key].append(dict(day=day,signal=signal,**book.witness,
                                        same_opening_holdings=prior_inventory_equal,
                                        inherited_path_after_prior_fill_difference=any(r["fill_diff"] for r in traces[key]),
                                        order_diff=order_diff,fill_diff=fill_diff,
                                        changed_order_rows=order(fresh) if order_diff and not any(r["order_diff"] for r in traces[key]) else None,
                                        changed_fill_rows=fill(fresh) if fill_diff and not any(r["fill_diff"] for r in traces[key]) else None))
        if day in (END_PREFIX,PAIR_END[mode],SPLICE,cutoff) or day.endswith("-12-31"):
            print(account,day,"verified baseline",flush=True)
        previous,signal=frame,day
    if ("recovery_anchor","00") not in books:
        for f in factors:
            k=("retained",f); q=("recovery_anchor",f)
            books[q]=books[k]
            traces[q]=traces[k]
            if k in stops:
                stops[q]=stops[k]
    output={}
    for key,book in books.items():
        version,f=key
        if cutoff==c["dates"][-1] and f=="00":
            expected=tails[account][version]
            check(canonical(book.checkpoint())==expected["checkpoint"],f"{account}/{version} terminal state parity")
            exact(book.daily[-1]["nav"],receipts[account][version]["common"]["nav"],"00 terminal NAV")
            for field in ("settlements","rights","deliveries","elections","residuals","outage"):
                check(canonical(getattr(book,field))==original[field],f"{account}/{version} {field} parity")
            check(canonical(book.held_journal)==original["held_clock"],f"{account}/{version} complete epoch parity")
        item=audit_summary(book,original,stops.get(key),traces[key])
        item["artifact"]=pack(out,version+"-"+f+"-"+account.replace("/","-"),dict(
            account=account,version=version,cell=f,daily=book.daily,tickets=book.tickets,settlements=book.settlements,
            rights=book.rights,deliveries=book.deliveries,elections=book.elections,
            residuals=book.residuals,held_clock=book.held_journal,outage=book.outage,decisions=traces[key],
            checkpoint=book.checkpoint(),boundary=stops.get(key)))
        output["/".join(key)]=item
    write(out/("case-"+account.replace("/","-")+".json"),dict(account=account,cases=output,
          baseline_parity="PASS",fixed_pre_registration=REG_SHA,branch_at_close=fork,shared_versions_before_fork=True,
          observed_through=cutoff,uses_2026_outcomes=False))
    return output


def main():
    p=ArgumentParser(description=__doc__)
    for name in ("out","runtime","old","overall","raw-root"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--account",required=True)
    p.add_argument("--baseline-only",action="store_true")
    p.add_argument("--last")
    a=p.parse_args()
    check(exact_pin(REG,REG_SHA),"preregistered factorial drift")
    check(a.out.resolve().is_relative_to(ROOT/"DATA/local"),"local path required")
    a.out.mkdir(parents=True,exist_ok=True)
    run(input_context(a.runtime,a.old,a.overall,a.raw_root),a.out,a.account,a.baseline_only,a.last)


if __name__=="__main__":
    main()
