"""Continue funded research accounts with explicit unresolved RED exit obligations."""

import argparse
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import subprocess

import pandas as pd

from CODE.job5.common_ledger_batch import PRIOR, PRIOR_SHA, restore
from CODE.job5.execution import Order, plan_tickets
from CODE.job5.mixed_rights_continuation import (
    AUGUST_SHA, POLICY_SHA as MIXED_SHA, ROOT as MIXED_ROOT, SEPTEMBER_SHA, MixedBook, official_tape,
)
from CODE.job5.passive_delivery_continuation import (
    CASH_2018, CASH_2018_SHA, POLICY as PASSIVE_POLICY, POLICY_SHA as PASSIVE_SHA, PREVIOUS, SCENARIOS,
    admitted_inputs, load_saved, pack,
)
from CODE.job5.replay_v5_2049_distribution_continuation import read_exact
from CODE.job5.replay_v5_4976_rights_continuation import require, session
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import MODELS, frames, metrics, write
from CODE.job5.v5_preopen_execution import InputGap, LOT, ZERO, limit_at_close, money
from CODE.research.job4_rotation_metrics import _benchmark


ROOT = Path("RESULTS/JOB5-V5-T2-REQUIRED-EXIT-COMMON-LEDGER-20261109/EVIDENCE")
PASSIVE_FINAL = MIXED_ROOT.parent.with_name("JOB5-V5-T2-PASSIVE-DELIVERY-COMMON-LEDGER-20261109") / "EVIDENCE"
CASH_CARRIER = Path("DATA/local/job5-v5-t2-passive-delivery-cash")
MIXED_CARRIER = Path("DATA/local/job5-v5-t2-mixed-rights-september")
OUT = Path("DATA/local/job5-v5-t2-required-exit")
FIRST, AS_OF = "2019-05-13", "2019-05-10"
POLICY_SHA = "e9ccb387e6248f38edf80ec29e9bd537d2fb8e5521364cf41f43dea18ddbcc3d"
OPENING_CODE = "3219"
LIQUIDITY_SHA = "bc06733e9457a84b5cb02960d8c616680bced099f16abe2628fac0ca1f03f993"
SUSPENSION_SHA = "48a9407ef3d9ac9e9b36fa691291573c92c544fb19b39c8510412e37b72ccce8"


def board_capacity(volume):
    return int(money(volume)*Decimal(".01"))//LOT*LOT


def required_order(code, shares, mark, reason):
    return Order(code, "SELL", shares, limit_at_close(mark, "SELL") if reason is None else None,
                 LOT, forced=True, preopen_block_reason=reason)


def tpex_months(evidence):
    rows = {}
    for month in evidence["months"]:
        for roc, volume, _, open_, high, low, close, *_ in month["rows"]:
            year, m, d = roc.split("/")
            rows[f"{int(year)+1911}-{m}-{d}"] = dict(
                volume=int(volume.replace(",", ""))*1000,
                close=None if close=="--" else money(close),
                open=None if open_=="--" else money(open_),
            )
    return rows


class RequiredExitBook(MixedBook):
    def __init__(self, *args, tpex, allow_rounded_volume=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.tpex = tpex
        self.allow_rounded_volume = allow_rounded_volume
        self.exit_opened = {}
        self.exit_events = []

    def required_inventory(self):
        inventory = self.shares()
        for code, row in self.credited.items():
            if code in self.exit_only:
                if code in inventory:
                    raise ValueError("CUSTODY_DUPLICATES_REQUIRED_ORDINARY_POSITION")
                inventory[code] = row["shares"]
        return inventory

    def preopen(self, frame, signal, day):
        return self.required_preopen(frame, signal, day)

    def required_preopen(self, frame, signal, day, *, carry_other_inventory=False):
        cap = float(frame.G_deployable_cap.iloc[0])
        red = str(frame.G_state.iloc[0]) == "RED" and cap == 0
        if not red and not self.exit_opened:
            return super().preopen(frame, signal, day)
        inventory = self.required_inventory()
        if red:
            for code in inventory:
                self.exit_opened.setdefault(code, day)
        intended = {c:inventory[c] for c in self.exit_opened if c in inventory}
        require(red or carry_other_inventory or not (inventory.keys() - intended.keys()),
                "NEW_INVENTORY_OUTSIDE_REQUIRED_EXIT_CARRY")
        before_open, due, bank, power = self.preopen_funding(day)
        self.wallet["cash"] = float(self.economic())
        fresh = {c:self.marks[c] for c, flag in zip(frame.code,frame.observed_tradability_proxy,strict=True)
                 if flag and self.mark_dates.get(c)==signal and c not in self.halts.get(day,set())}
        facts = self.route(frame,signal,day,self.wallet,cap,facts_only=True)
        reasons, orders, intent = {}, [], {}
        for code, shares in sorted(intended.items()):
            dated = self.mark_dates.get(code)
            if code in self.halts.get(day,set()):
                blocked = "DOCUMENTED_SUSPENSION"
            elif code in fresh:
                blocked = None
            elif code==OPENING_CODE and signal in self.tpex and self.tpex[signal]["close"] is None:
                blocked = "OFFICIAL_PREVIOUS_SESSION_NO_EXECUTABLE_CLOSE"
            else:
                blocked = "STALE_PRIOR_CLOSE" if dated!=signal else "PRIOR_CLOSE_ROUTE_NOT_ELIGIBLE"
            reasons[code] = "PASSIVE_CUSTODY_EXIT" if code in self.credited else "G_REQUIRED_EXIT_CARRY"
            orders.append(required_order(code,shares,fresh.get(code),blocked))
            intent[code] = dict(required_shares=shares,opened=self.exit_opened[code],mark=self.marks[code],
                                mark_date=dated,order_reference_date=signal if blocked is None else None,
                                order_reference=fresh.get(code),preopen_block=blocked)
        plan = plan_tickets(self.policy,orders,power)
        return dict(signal=signal,day=day,due=due,power=power,cap=cap,allocation_cap=self.allocation_cap(cap),
                    plan=plan,accepted={},released=self.released_lots(day),choices={},facts=facts,
                    reasons=reasons,pools={},promotion_codes=set(),routing="RED_REQUIRED_EXIT_CARRY",
                    bank_before=bank,before_open=before_open,required_intent=intent,
                    prior_marks={c:fresh[c] for c in intended if c in fresh})

    def validate_close(self, frame):
        close = super().validate_close(frame)
        day = frame.date.iloc[0].date().isoformat()
        if OPENING_CODE in self.exit_opened and day in self.tpex:
            official = self.tpex[day]
            got = frame.loc[frame.code.eq(OPENING_CODE)]
            if official["close"] is None:
                require(got.empty or not got.observed_tradability_proxy.any(),"3219_OFFICIAL_NO_TRADE_CONFLICT")
            else:
                require(not got.empty,"3219_OBSERVED_CLOSE_NOT_IN_CARRIER")
                q=got.iloc[0]
                same_price=all(money(q[k])==official[k] for k in ("open","close"))
                retained,venue=int(q["volume"]),official["volume"]
                stable=(self.allow_rounded_volume and self.required_inventory().get(OPENING_CODE,0)%LOT==0
                        and board_capacity(min(retained,venue))==board_capacity(max(retained,venue)+999))
                require(same_price and (retained==venue or stable),"3219_TPEX_PRICE_VOLUME_BASIS_CONFLICT")
        return close

    def volume_witness(self,code,day,frame):
        if code!=OPENING_CODE or not self.allow_rounded_volume or day not in self.tpex:
            return None
        row=frame.loc[frame.code.eq(code)]
        retained=int(row.iloc[0]["volume"]) if not row.empty else None
        venue=self.tpex[day]["volume"]
        if retained is None or retained==venue:
            return None
        return dict(retained=retained,official_monthly_thousand_share_basis=venue,
                    board_capacity=board_capacity(retained))

    def close(self, ready, frame, fees, checks, cash_actions):
        super().close(ready,frame,fees,checks,cash_actions)
        day=ready["day"]
        if "required_intent" not in ready:
            return
        residual=self.required_inventory()
        output={}
        for code,before in ready["required_intent"].items():
            tickets=[r for r in self.tickets if r["date"]==day and r["symbol"]==code]
            sent=[r for r in tickets if r["status"]!="DEFERRED"]
            shares=sum(r["filled"] for r in sent)
            left=before["required_shares"]-shares
            if left!=residual.get(code,0):
                raise ValueError("REQUIRED_EXIT_SHARE_ROLL_FORWARD_MISMATCH")
            mark=money(self.marks[code])
            start=before["opened"]
            output[code]=before | dict(
                required_tickets=len(tickets),submitted_tickets=len(sent),filled_tickets=sum(r["filled"]>0 for r in sent),
                unsent_shares=sum(r["shares"] for r in tickets if r["status"]=="DEFERRED"),
                submitted_shares=sum(r["shares"] for r in sent),filled_shares=shares,remaining_shares=left,
                market_unfilled_shares=sum(r["shares"]-r["filled"] for r in sent),
                venue_rows=[{k:r.get(k) for k in ("lot","shares","limit","filled","price","status","reason","due")}
                            for r in tickets],
                close_mark=mark,close_mark_date=self.mark_dates[code],close_residual_value=mark*left,
                required_age_sessions=self.calendar.index(day)-self.calendar.index(start)+1)
            witness=self.volume_witness(code,day,frame)
            if witness:
                output[code]["tpex_volume_basis"]=witness
            if not left:
                del self.exit_opened[code]
        self.exit_events.append(dict(date=day,signal=ready["signal"],current_G_cap=ready["cap"],original_exit_target=0,
                                     rights_nontradable_value=self.rights_value(),symbols=output))
        self.daily[-1]["RED_exit_open"]=self.exit_opened.copy()


def source_context(repo, extras):
    passive=read_exact(repo/PASSIVE_POLICY,PASSIVE_SHA,"PASSIVE_HASH",normalize=True)
    pre166=read_exact(repo/PREVIOUS,passive["source_receipt_sha256"],"PREVIOUS_166_HASH",normalize=True)
    rights=read_exact(repo/PRIOR,PRIOR_SHA,"PREVIOUS_RIGHTS_HASH",normalize=True)
    cash_2018=read_exact(repo/CASH_2018,CASH_2018_SHA,"CASH_2018_HASH",normalize=True)
    p=read_exact(repo/MIXED_ROOT/"preregistered-joint-policy.json",MIXED_SHA,"MIXED_POLICY_HASH",normalize=True)
    tape=read_exact(repo/MIXED_ROOT/"2027-delivery-and-tape.json",p["market_evidence_sha256"],"MIXED_TAPE_HASH",normalize=True)
    aug=read_exact(repo/MIXED_ROOT/"august-rights-supplement.json",AUGUST_SHA,"AUGUST_HASH",normalize=True)
    sep=read_exact(repo/MIXED_ROOT/"september-rights-supplement.json",SEPTEMBER_SHA,"SEPTEMBER_HASH",normalize=True)
    args=admitted_inputs(repo,passive,pre166,rights,cash_2018["events"]+aug["cash"]+sep["cash"]+extras)
    terms={t["code"]:t for t in p["events"]+aug["mixed"]}
    terms["2027"]["delivery_source_sha256"]=p["market_evidence_sha256"]
    terms["1718"]["delivery_source_sha256"]=AUGUST_SHA
    return args,pre166,rights,dict(terms=terms,tape={"2027":official_tape(tape),"1718":official_tape(aug["mixed"][0])},
                                 halts={"2018-10-02":{"2027"}})


def restore_books(repo, receipt, pre166, rights, args, kwargs, config, *, book_type=RequiredExitBook):
    accounts,histories,inputs={},{},{}
    for name in MODELS:
        h,_,_,basis=load_saved(repo,name,pre166["modes"][name],rights["modes"][name])
        for scenario in SCENARIOS:
            key="-".join((scenario,name))
            r=receipt["paths"][key]
            mixed=MIXED_CARRIER/(key+".json")
            previous=read_exact(repo/mixed,r["ledger_sha256"],"SAVED_574_SHA:"+key)
            cash=CASH_CARRIER/(key+".json")
            bound=r["inputs_sha256"] | {mixed.as_posix():r["ledger_sha256"]}
            h403=h+read_exact(repo/cash,bound[cash.as_posix()],"SAVED_403_SHA:"+key)["daily"]
            require(len(h403)==403 and len(previous["daily"])==171 and previous["daily"][-1]==r["last"],
                    "PREFIX_574_CLOCK:"+key)
            for path,sha in bound.items():
                require(digest(repo/path)==sha,"PREFIX_HASH:"+path)
            book=book_type(name,*args,**kwargs,basis=basis,scenario=scenario,**config)
            checkpoint=previous["checkpoint"]
            money_fields=("cash","fraction","option_fraction","paid_mark","free_mark","option_mark","fraction_mark")
            book.joint={c:row | {f:money(row[f]) for f in money_fields}
                        for c,row in checkpoint["joint_rights"].items()}
            restore(book,checkpoint,r,cursor=(AS_OF,FIRST))
            book.credited={c:row | {"mark":money(row["mark"])} for c,row in checkpoint["custody"].items()}
            book.released,book.exit_only=set(checkpoint["released_deliveries"]),set(checkpoint["exit_only"])
            require(book.shares().get(OPENING_CODE)==2000 and book.mark_dates[OPENING_CODE]=="2019-05-07",
                    "REQUIRED_EXIT_OPENING_POSITION:"+key)
            accounts[key],histories[key],inputs[key]=book,h403+previous["daily"],bound
    return accounts,histories,inputs


def restore_progress(repo, books, inputs, stage, location):
    cursors={}
    for key,b in books.items():
        r=stage["paths"][key]
        path=location/(key+".json")
        prior=read_exact(repo/path,r["ledger_sha256"],"REQUIRED_EXIT_BATCH_LEDGER_HASH:"+key)
        checkpoint=prior["checkpoint"]
        cursor=(r["last"]["date"],r["gap"]["date"])
        fields=("cash","fraction","option_fraction","paid_mark","free_mark","option_mark","fraction_mark")
        b.joint={c:row | {f:money(row[f]) for f in fields} for c,row in checkpoint["joint_rights"].items()}
        restore(b,checkpoint,r,cursor=cursor)
        b.credited={c:row | {"mark":money(row["mark"])} for c,row in checkpoint["custody"].items()}
        b.released,b.exit_only=set(checkpoint["released_deliveries"]),set(checkpoint["exit_only"])
        b.exit_opened=checkpoint["exit_opened"]
        for a,k in (("daily","daily"),("tickets","tickets"),("settlements","settlements"),("rights","cash_rights"),
                    ("delivery_events","deliveries"),("rights_journal","rights_journal"),("exit_events","exit_events")):
            setattr(b,a,prior[k])
        inputs[key][path.as_posix()]=r["ledger_sha256"]
        cursors[key]=cursor
    return cursors


def run(repo,out,*,liquidity=False,suspension=False):
    require(out.is_relative_to(repo/"DATA/local") and not out.exists(),"FRESH_IGNORED_OUTPUT_REQUIRED")
    policy=read_exact(repo/ROOT/"preregistered-required-exit-policy.json",POLICY_SHA,"REQUIRED_EXIT_POLICY_HASH",normalize=True)
    for p,expected in policy["authority_blobs"].items():
        actual=subprocess.check_output(["git","rev-parse",policy["prior_source"]+":"+p],cwd=repo,text=True).strip()
        require(actual==expected,"PINNED_POLICY_AUTHORITY:"+p)
    require(digest(repo/MIXED_ROOT/"decision-and-boundary.json",normalize=True)==policy["previous_boundary_sha256"],
            "PRIOR_BOUNDARY_HASH_MISMATCH")
    evidence=read_exact(repo/ROOT/"3219-tpex-liquidity.json",policy["tpex_market_sha256"],"TPEX_INPUT_HASH",normalize=True)
    tpex=tpex_months(evidence)
    require(tpex[AS_OF]["close"] is None and tpex[FIRST]["close"]==Decimal("26"),"3219_START_TAPE_MISMATCH")
    receipt=read_exact(repo/MIXED_ROOT/"mixed-rights-summary.json",policy["previous_574_summary_sha256"],
                       "PRIOR_574_RECEIPT_HASH",normalize=True)
    context,pre166,rights,extra=source_context(repo,[])
    dates,event_days,cash,book_args,book_kwargs=context
    supplemental=(read_exact(repo/ROOT/"liquidity-and-otc-supplement.json",LIQUIDITY_SHA,
                             "REQUIRED_LIQUIDITY_SUPPLEMENT_HASH",normalize=True) if liquidity else None)
    halt_evidence=(read_exact(repo/ROOT/"2020-suspension-supplement.json",SUSPENSION_SHA,
                              "REQUIRED_SUSPENSION_SUPPLEMENT_HASH",normalize=True) if suspension else None)
    if halt_evidence:
        notice=halt_evidence["suspension"]
        tpex.update(tpex_months(halt_evidence))
        for day in dates:
            if notice["effective"]<=day<=notice["through"]:
                require(day not in tpex or tpex[day]["close"] is None,"TPEx_HALT_CONFLICT")
                extra["halts"].setdefault(day,set()).add(notice["symbol"])
    books,history,inputs=restore_books(repo,receipt,pre166,rights,book_args,book_kwargs|extra,
                                      dict(tpex=tpex,allow_rounded_volume=liquidity))
    otc={}
    if supplemental:
        location=OUT.with_name(OUT.name+"-liquidity") if halt_evidence else OUT
        new_evidence=halt_evidence or supplemental
        for addition in (supplemental,halt_evidence):
            if addition:
                for row in addition["tpex_rights_rows"]:
                    otc.setdefault(row["date"],set()).add(row["symbol"])
        stage=read_exact(repo/location/"required-exit-summary.json",new_evidence["opening_summary_sha256"],
                         "REQUIRED_EXIT_STAGE_RECEIPT")
        cursors=restore_progress(repo,books,inputs,stage,location)
        if not halt_evidence:
            for key,b in books.items():
                last=history[key][-1]
                for row in b.daily:
                    require(not (last["holdings"].keys() & otc.get(row["date"],set())),
                            "NEW_TPEX_EVENT_IN_PRESERVED_INCREMENT")
                    last=row
    else:
        cursors={k:(AS_OF,FIRST) for k in books}
    first_close=min(x[0] for x in cursors.values())
    source=frames(repo,dates,first_index=dates.index(first_close))
    start,previous=next(source)
    require(start==first_close and all(dates[dates.index(a)+1]==b for a,b in cursors.values()),
            "REQUIRED_EXIT_SOURCE_CLOCK")
    stops={}
    for day,frame in source:
        signal=previous.date.iloc[0].date().isoformat()
        for key,book in books.items():
            if key in stops or day<cursors[key][1]:
                continue
            fields=("wallet","joint","bank","claim","stock_units","stock_mark","credited","released","exit_only","exit_opened")
            before={f:deepcopy(getattr(book,f)) for f in fields}
            sizes=len(book.rights_journal),len(book.delivery_events)
            known=set(book.known)
            try:
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(),"REQUIRED_EXIT_PRIOR_CLOCK")
                if halt_evidence:
                    require(day<notice["resume"],"3219_CHANGED_VENUE_PRECOLLECTION_UNVERIFIED")
                    if notice["symbol"] in book.halts.get(day,set()):
                        halted=frame.loc[frame.code.eq(notice["symbol"])]
                        require(not halted.observed_tradability_proxy.any(),"CARRIER_TRADE_DURING_TPEx_HALT")
                if supplemental:
                    require(day<=new_evidence["coverage_through"],"TPEx_RIGHTS_COVERAGE_END")
                actions=event_days.get(day,set())|otc.get(day,set())
                cash_terms=cash.get(day,{})
                unknown=((book.shares().keys()|book.credited.keys())&actions)-cash_terms.keys()
                require(not unknown,"HELD_CORPORATE_ACTION_TERMS:"+",".join(sorted(unknown)))
                book.release_to_wallet(signal,day)
                session(book,previous,frame,day,actions,cash_terms)
            except InputGap as exc:
                for f,value in before.items():
                    setattr(book,f,value)
                del book.rights_journal[sizes[0]:]
                del book.delivery_events[sizes[1]:]
                for added in set(book.known)-known:
                    del book.known[added]
                stops[key]=dict(date=day,field=str(exc),holdings=book.shares(),open_required_exits=book.exit_opened,
                                after_boundary_buying_power="UNKNOWN")
        if len(stops)==len(books):
            break
        previous=frame
    benchmark=_benchmark(repo,dates)
    common=min(len(b.daily) for b in books.values())
    result=dict(preserved_sessions=574,common_extension_sessions=common,policy_sha256=POLICY_SHA,
                market_sha256=policy["tpex_market_sha256"],uses_2026_outcomes=False,paths={})
    if supplemental:
        result["liquidity_supplement_sha256"]=LIQUIDITY_SHA
    if halt_evidence:
        result["suspension_supplement_sha256"]=SUSPENSION_SHA
    out.mkdir(parents=True)
    for key,book in books.items():
        for path,sha in inputs[key].items():
            require(digest(repo/path)==sha,"PRESERVED_PREFIX_CHANGED:"+path)
        last=book.daily[-1] if book.daily else history[key][-1]
        gap=stops.get(key)
        checkpoint=pack(book,last,gap["date"] if gap else None) | dict(joint_rights=book.joint,exit_opened=book.exit_opened)
        if halt_evidence:
            execution_index={day:i for i,day in enumerate(dates)}
            for event in book.exit_events:
                for row in event["symbols"].values():
                    row["settlement_calendar_age_sessions"]=row["required_age_sessions"]
                    row["required_age_sessions"]=execution_index[event["date"]]-execution_index[row["opened"]]+1
        ledger=dict(checkpoint=checkpoint,daily=book.daily,tickets=book.tickets,settlements=book.settlements,
                    cash_rights=book.rights,deliveries=book.delivery_events,rights_journal=book.rights_journal,
                    exit_events=book.exit_events)
        result["paths"][key]=dict(
            new_sessions=len(book.daily),ledger_sha256=write(out/(key+".json"),ledger),inputs_sha256=inputs[key],
            first=book.daily[0] if book.daily else None,last=last,gap=gap,first_exit=book.exit_events[0] if book.exit_events else None,
            matched=metrics(history[key]+book.daily[:common],benchmark),
            supported=metrics(history[key]+book.daily,benchmark),ending_pending_trade=book.pending)
    print(write(out/"required-exit-summary.json",result),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=OUT)
    parser.add_argument("--liquidity",action="store_true")
    parser.add_argument("--suspension",action="store_true")
    args=parser.parse_args()
    repo=Path.cwd()
    try:
        run(repo,(repo/args.out).resolve(),liquidity=args.liquidity or args.suspension,suspension=args.suspension)
    except InputGap as exc:
        print(f"STOP {exc}")
        raise SystemExit(2)
