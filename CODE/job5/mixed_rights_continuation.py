"""Advance saved Job 5 accounts through source-bound simultaneous corporate rights."""

import argparse
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

import pandas as pd

from CODE.job5.common_ledger_batch import PRIOR, PRIOR_SHA, restore
from CODE.job5.passive_delivery_continuation import (
    CASH_2018, CASH_2018_SHA, POLICY as PASSIVE_POLICY, POLICY_SHA as PASSIVE_SHA, PREVIOUS, PassiveBook,
    admitted_inputs, load_saved, pack,
)
from CODE.job5.replay_v5_2049_distribution_continuation import read_exact
from CODE.job5.replay_v5_4976_rights_continuation import require, session
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import MODELS
from CODE.job5.replay_v5_preopen_35bps import frames, metrics, write
from CODE.job5.passive_delivery_continuation import SCENARIOS
from CODE.job5.v5_preopen_execution import InputGap, ZERO, money
from CODE.research.job4_rotation_metrics import _benchmark
from CODE.research.job4_capital_auction import AuctionInfeasible


ROOT = Path("RESULTS/JOB5-V5-T2-MIXED-RIGHTS-COMMON-LEDGER-20261109/EVIDENCE")
PRIOR_TASK = ROOT.parent.with_name("JOB5-V5-T2-PASSIVE-DELIVERY-COMMON-LEDGER-20261109") / "EVIDENCE"
SAVED = Path("DATA/local/job5-v5-t2-passive-delivery-cash")
OUT = Path("DATA/local/job5-v5-t2-mixed-rights")
AS_OF, FIRST = "2018-08-23", "2018-08-24"
AUGUST_SHA = "cb673398d451e71ac7e243d26453c77301e7ba9a01640f626ca7ff7d9f240397"
SEPTEMBER_SHA = "0d63a67d790eaeb109ce0389dc99c7f9c2c5ab1874049b81cd8ca75d29d29875"
AUGUST_OUT = OUT.with_name(OUT.name+"-august")
POLICY_SHA = "2131975d4e5464453749c6db855ae0293c74907e8f8c55768d9918bcfb37069f"


def amounts(shares, terms):
    stock = shares * money(terms["stock_ratio"])
    rights = shares * money(terms["subscribe_ratio"])
    return dict(cash=shares * money(terms["dividend"]), free=int(stock), elect=int(rights),
                fraction=stock-int(stock), option_fraction=rights-int(rights))


def decision(spot, strike, settled_free, g_headroom, cost):
    if spot * Decimal(".9965") <= strike:
        return "NO_NET_PRIOR_CLOSE_SPREAD"
    if settled_free < cost:
        return "SETTLED_CASH_NET_OF_DEBITS"
    if g_headroom < cost:
        return "G_STOCK_HEADROOM"
    return "ELECT"


class MixedBook(PassiveBook):
    def __init__(self, *args, terms, tape, halts, **kwargs):
        super().__init__(*args, **kwargs)
        self.joint_terms = terms
        self.tape = tape
        self.halts = halts
        self.joint = {}
        self.rights_journal = []
        self.ex_lots = {}
        self.close_quotes = {}

    def rights_value(self):
        return sum((row["free_mark"] + row["option_mark"] + row["paid_mark"] + row["fraction_mark"]
                    for row in self.joint.values()), ZERO)

    def economic(self):
        return super().economic() + self.rights_value()

    def custody_value(self):
        # Joint deliverable claims remain on the rights book until sold or moved.
        ordinary = super().custody_value()
        overlap = sum(money(self.marks[c]) * row["shares"] for c,row in self.credited.items() if c in self.joint)
        return ordinary - overlap + self.rights_value()

    def allocation_cap(self, cap):
        if not self.credited and not self.rights_value():
            return cap
        ordinary = sum(money(self.marks[c]) * q for c,q in self.shares().items())
        return max(0., cap - float(self.custody_value() / (self.economic() + ordinary)))

    def prepare_election(self, day, previous):
        super().prepare_election(day, previous)
        signal = previous.date.iloc[0].date().isoformat()
        self.ex_lots = {}
        for code, terms in self.joint_terms.items():
            if day == terms["ex"] and self.shares().get(code):
                require(terms["terms_known"] <= signal, "MIXED_TERMS_NOT_KNOWN_PREOPEN:" + code)
                self.ex_lots[code] = [deepcopy(lot) for lot in self.wallet["lots"] if lot["accepted"]["code"] == code]
        for code, row in self.joint.items():
            t = self.joint_terms[code]
            if not row["elect"] or row["elected"] or row["expired"] or day < t["window_start"]:
                continue
            if day > t["window_end"]:
                row["expired"], row["option_mark"] = True, ZERO
                self.rights_journal.append(dict(code=code,date=day,event="WINDOW_EXPIRED_UNELECTED"))
                continue
            if code in (self.halts.get(day,set()) | self.halts.get(signal,set())):
                self.rights_journal.append(dict(code=code,date=day,event="ELECTION_GATE",decision_date=signal,
                                               result="HALTED_OR_NO_FRESH_PRIOR_QUOTE"))
                continue
            require(signal in self.tape[code] and self.mark_dates.get(code) == signal,
                    "ELECTION_PRIOR_MARK_MISSING:" + code)
            spot = self.tape[code][signal]["close"]
            strike = money(t["strike"])
            cost = strike * row["elect"]
            free = self.bank - sum(debit for _,debit in self.pending.values())
            ordinary = sum(money(self.marks[c]) * n for c,n in self.shares().items())
            nav = self.economic() + ordinary
            g_cap = money(previous.G_deployable_cap.iloc[0])
            g_room = g_cap * nav - ordinary - self.custody_value()
            result = decision(spot,strike,free,g_room,cost)
            self.rights_journal.append(dict(code=code,date=day,event="ELECTION_GATE",decision_date=signal,
                                           result=result,spot=spot,strike=strike,settled_free=free,
                                           g_headroom=g_room,whole=row["elect"],required_cash=cost))
            if result == "ELECT":
                economic_before = self.economic()
                self.bank -= cost
                row["elected"], row["paid"], row["option_mark"] = True, row["elect"], ZERO
                row["paid_mark"] = spot * row["paid"]
                if self.economic() != economic_before:
                    raise ValueError("ELECTION_RECLASSIFICATION_NAV_MISMATCH")
                self.rights_journal.append(dict(code=code,date=day,event="PAID_AT_ELECTION_PREOPEN",
                                               shares=row["paid"],cash_debit=cost,preopen_net_nav_effect=ZERO))

    def preopen(self, frame, signal, day):
        halted = self.halts.get(day,set())
        if halted:
            frame=frame.copy()
            frame.loc[frame.code.isin(halted),"observed_tradability_proxy"]=False
        try:
            return super().preopen(frame,signal,day)
        except AuctionInfeasible as exc:
            if str(exc)!="G_CAP_BLOCKED_BY_UNTRADABLE_HOLDINGS":
                raise
            fresh=set(frame.loc[frame.observed_tradability_proxy,"code"])
            blocked=sorted(c for c in self.shares() if c not in fresh or self.mark_dates.get(c)!=signal)
            raise InputGap(str(exc)+":"+(",".join(blocked) or "UNMAPPED")) from exc

    def validate_close(self, frame):
        old = super().validate_close(frame)
        day = frame.date.iloc[0].date().isoformat()
        self.close_quotes = {}
        for code in self.ex_lots.keys() | {c for c,r in self.joint.items()
                                          if r["free"] or r["paid"] or
                                          (r["fraction"] and day <= self.joint_terms[c]["free_credit"]) or
                                          (r["elect"] and not r["elected"] and not r["expired"])}:
            terms = self.joint_terms[code]
            component = {terms["free_credit"]:"free",terms["paid_credit"]:"paid"}.get(day)
            state = self.joint.get(code, {})
            if component and state.get(component):
                known = terms[component+"_evidence_known"]
                require(known <= day and code not in self.credited, "DELIVERY_CUSTODY_OR_TIMING_UNRESOLVED:" + code)
            if code in self.halts.get(day,set()):
                self.rights_journal.append(dict(code=code,date=day,event="VERIFIED_HALT_MARK_CARRY",
                                               mark_date=self.mark_dates[code],mark=self.marks[code]))
                continue
            quote = self.tape[code].get(day)
            require(quote is not None, "MIXED_RIGHTS_OFFICIAL_RAW_TAPE_MISSING:" + code)
            row = frame.loc[frame.code.eq(code)]
            if not row.empty:
                require(len(row)==1 and all(money(row.iloc[0][k])==v for k,v in quote.items()),
                        "MIXED_RIGHTS_RAW_TAPE_DISAGREEMENT:" + code)
            self.close_quotes[code] = quote
        return old

    def mark(self, frame, day):
        super().mark(frame.loc[~frame.code.isin(self.halts.get(day,set()))],day)
        for code, quote in self.close_quotes.items():
            self.marks[code],self.mark_dates[code] = float(quote["close"]),day

    def execute(self, ready, quotes, events):
        return super().execute(ready,quotes,events | self.halts.get(ready["day"],set()))

    def delivery_lot(self, code, row):
        if code not in self.joint:
            return super().delivery_lot(code,row)
        joint = self.joint[code]
        term = self.joint_terms[code]
        strike = money(term["strike"]) if row["component"]=="paid" else ZERO
        meta = dict(identity=f"JOINT_RIGHTS::{code}::{term['ex']}::{row['component']}",
                    code=code, signal_date=term["ex"], accepted_entry_date=row["credit_date"],
                    origin_pool="ACTIVATION", entry_tier="CORPORATE_DELIVERY_ONLY",
                    repeat_key=code+"::JOINT_RIGHTS", repeat_ordinal=0,
                    lifecycle_rule="PASSIVE_DELIVERY_ORIGINAL_RANK_RULE", native_tier=None,
                    source_path=(ROOT / ("2027-delivery-and-tape.json" if code=="2027" else
                                         "august-rights-supplement.json")).as_posix(),
                    source_sha256=term["delivery_source_sha256"])
        return dict(lot_id=f"{meta['identity']}::{self.name}", accepted=meta, fill_date=row["credit_date"],
                    quantity=row["shares"],cost_basis=float(strike or money(self.marks[code])),
                    acquisition_cash_per_share=strike,current_pool="ACTIVATION", lifecycle_state="OPEN",
                    delivered_instrument=row["kind"], eligible_source_lots=joint["eligible_lots"])

    def remove_claim(self, code):
        if code not in self.joint:
            return super().remove_claim(code)
        part = self.credited[code]["component"]
        self.joint[code][part],self.joint[code][part+"_mark"]=0,ZERO

    def set_remaining_claim(self, code, shares):
        if code not in self.joint:
            return super().set_remaining_claim(code,shares)
        part = self.credited[code]["component"]
        self.joint[code][part]=shares
        self.joint[code][part+"_mark"]=shares * money(self.marks[code])

    def close(self, ready, frame, fees, checks, cash_actions):
        day = ready["day"]
        for code, lots in self.ex_lots.items():
            terms = self.joint_terms[code]
            shares = sum(lot["quantity"] for lot in lots)
            a = amounts(shares,terms)
            prev = money(terms["cum_close"])
            spot = self.close_quotes[code]["close"]
            strike = money(terms["strike"])
            if money(self.marks[code]) != prev:
                raise ValueError("JOINT_CUM_PRICE_MISMATCH")
            row = self.joint[code] = a | dict(
                eligible=shares, eligible_lots=[[lot["lot_id"],lot["quantity"]] for lot in lots],
                elected=False,expired=False,paid=0,paid_mark=ZERO,
                free_mark=a["free"]*spot, option_mark=a["elect"]*max(spot-strike,ZERO),
                fraction_mark=a["fraction"]*spot)
            if a["cash"]:
                self.dividends[terms["cash_pay"],code]=a["cash"]
            before = shares * prev
            bridge = shares*spot + a["cash"] + row["free_mark"] + row["option_mark"] + row["fraction_mark"]
            self.rights_journal.append(dict(code=code,date=day,event="JOINT_ENTITLEMENT",shares=shares,
                                           eligible_lots=row["eligible_lots"],cum_close=prev,ex_close=spot,
                                           exchange_reference=money(terms["reference"]),prior_position=before,
                                           post_position_and_claims=bridge,observed_bridge_difference=bridge-before,
                                           gross_cash=a["cash"],free_shares=a["free"],subscription_units=a["elect"],
                                           stock_fraction=a["fraction"],subscription_fraction=a["option_fraction"]))
        for code, quote in self.close_quotes.items():
            if code not in self.joint:
                continue
            row,t = self.joint[code],self.joint_terms[code]
            spot=quote["close"]
            row["free_mark"]=row["free"]*spot
            row["paid_mark"]=row["paid"]*spot
            if day <= t["free_credit"]:
                row["fraction_mark"]=row["fraction"]*spot
            if not row["elected"] and not row["expired"]:
                row["option_mark"]=row["elect"]*max(spot-money(t["strike"]),ZERO)
        for code,row in self.joint.items():
            if day==self.joint_terms[code]["window_end"] and not row["elected"] and row["elect"]:
                row["expired"],row["option_mark"]=True,ZERO
                self.rights_journal.append(dict(code=code,date=day,event="WINDOW_EXPIRED_UNELECTED"))
        super().close(ready,frame,fees,checks,(r for r in cash_actions if r["symbol"] not in self.ex_lots))
        for code,row in self.joint.items():
            t=self.joint_terms[code]
            for part,kind in (("free","JOINT_FREE_STOCK"),("paid","JOINT_PAID_CERTIFICATE")):
                if day == t[part+"_credit"] and row[part]:
                    receipt=dict(code=code,credit_date=day,shares=row[part],mark=row[part+"_mark"],
                                 kind=kind,component=part,timing="MODELED_AFTER_CLOSE",buying_power=ZERO)
                    self.released.discard(code)
                    self.exit_only.discard(code)
                    self.credited[code]=receipt
                    self.delivery_events.append(receipt | {"event":"CREDITED_TO_CUSTODY"})
            if day == t["conversion"]:
                active=0
                for lot in self.wallet["lots"]:
                    if lot.get("delivered_instrument")=="JOINT_PAID_CERTIFICATE" and lot["accepted"]["code"]==code:
                        lot["delivered_instrument"]="JOINT_CONVERTED_ORDINARY"
                        active+=lot["quantity"]
                if code in self.credited and self.credited[code]["component"]=="paid":
                    self.credited[code]["kind"]="JOINT_CONVERTED_ORDINARY"
                self.rights_journal.append(dict(code=code,date=day,event="ORDINARY_CONVERSION_NO_NEW_CASH_OR_SHARES",
                                               ordinary_lot_shares=active,custody_shares=row["paid"]))
        last=self.daily[-1]
        exposed={c:money(self.marks[c])*q for c,q in self.shares().items()}
        for c,row in self.joint.items():
            marked=sum(row[k] for k in ("free_mark","paid_mark","option_mark","fraction_mark"))
            if marked:
                exposed[c]=exposed.get(c,ZERO)+marked
        total=sum(exposed.values(),ZERO)
        weights=sorted((v/total for v in exposed.values()),reverse=True) if total else []
        last.update(joint_rights=deepcopy(self.joint),custody=deepcopy(self.credited),
                    economic_names=len(exposed),economic_stock_fraction=total/last["nav"],
                    effective_holdings=1/sum(w*w for w in weights) if weights else ZERO,
                    top1_stock_weight=sum(weights[:1],ZERO),top3_stock_weight=sum(weights[:3],ZERO),
                    G_stock_residual=max(ZERO,total-money(ready["cap"])*last["nav"]))


def official_tape(evidence):
    result={}
    for month in evidence["twse_monthly"].values():
        for roc,*values in month["rows"]:
            if values == ["0", "--", "--", "--", "--"]:
                continue
            year,m,d=roc.split("/")
            result[f"{int(year)+1911}-{m}-{d}"]=dict(zip(
                ("volume","open","high","low","close"),[money(x.replace(",","")) for x in values],strict=True))
    return result


def restore_accounts(repo, config, args, kw, prior_rights, pre166, final):
    accounts,histories,inputs={}, {}, {}
    for mode in MODELS:
        h,_,_,basis=load_saved(repo,mode,pre166["modes"][mode],prior_rights["modes"][mode])
        histories[mode]=h
        for scenario in SCENARIOS:
            key=(scenario,mode)
            r=final["scenarios"][scenario][mode]
            path=SAVED/f"{scenario}-{mode}.json"
            p=read_exact(repo/path,r["ledger_sha256"],"SAVED_403_HASH:"+str(key))
            bound=r["preserved_inputs_sha256"] | {path.as_posix():r["ledger_sha256"]}
            for file,sha in bound.items():
                require(digest(repo/file)==sha,"PRESERVED_LEDGER_HASH:"+file)
            require(len(h)==166 and len(p["daily"])==237 and p["daily"][-1]==r["last"],
                    "SAVED_403_CLOCK:"+str(key))
            b=MixedBook(mode,*args,**kw,basis=basis,scenario=scenario,**config)
            restore(b,p["checkpoint"],r,cursor=(AS_OF,FIRST))
            b.credited=p["checkpoint"]["custody"]
            require(not b.credited,"UNEXPECTED_OPENING_PASSIVE_CUSTODY")
            b.released=set(p["checkpoint"]["released_deliveries"])
            b.exit_only=set(p["checkpoint"]["exit_only"])
            accounts[key]=b
            inputs[key]=bound
            histories[key]=h+p["daily"]
    return accounts,histories,inputs


def restore_in_batch(repo, accounts, inputs, summary, location):
    cursors = {}
    for key,book in accounts.items():
        name="-".join(key)
        receipt=summary["paths"][name]
        path=location/(name+".json")
        sha=receipt["ledger_sha256"]
        ledger=read_exact(repo/path,sha,"MIXED_IN_BATCH_LEDGER_HASH:"+name)
        cp=ledger["checkpoint"]
        cursors[key]=(receipt["last"]["date"],receipt["gap"]["date"])
        require(ledger["daily"][-1]==receipt["last"],"MIXED_IN_BATCH_CLOSE:"+name)
        fields=("cash","fraction","option_fraction","paid_mark","free_mark","option_mark","fraction_mark")
        book.joint={c: row | {k:money(row[k]) for k in fields} for c,row in cp["joint_rights"].items()}
        restore(book,cp,receipt,cursor=cursors[key])
        book.credited={c: row | {"mark":money(row["mark"])} for c,row in cp["custody"].items()}
        book.released,book.exit_only=set(cp["released_deliveries"]),set(cp["exit_only"])
        for a,k in (("daily","daily"),("tickets","tickets"),("settlements","settlements"),("rights","cash_rights"),
                    ("delivery_events","deliveries"),("rights_journal","rights_journal")):
            setattr(book,a,ledger[k])
        inputs[key][path.as_posix()]=sha
    return cursors


def run(repo,out,*,august=False,september=False):
    require(out.is_relative_to(repo/"DATA/local") and not out.exists(),"FRESH_IGNORED_OUTPUT_REQUIRED")
    policy=read_exact(repo/ROOT/"preregistered-joint-policy.json",POLICY_SHA,"MIXED_POLICY_HASH",normalize=True)
    evidence=read_exact(repo/ROOT/"2027-delivery-and-tape.json",policy["market_evidence_sha256"],"MIXED_TAPE_HASH",normalize=True)
    final=read_exact(repo/PRIOR_TASK/"passive-delivery-summary.json",policy["prior_summary_sha256"],
                     "SAVED_403_RECEIPT_HASH",normalize=True)
    passive=read_exact(repo/PASSIVE_POLICY,PASSIVE_SHA,"PASSIVE_POLICY_HASH",normalize=True)
    prior_rights=read_exact(repo/PRIOR,PRIOR_SHA,"PREVIOUS_RIGHTS_HASH",normalize=True)
    pre166=read_exact(repo/PREVIOUS,passive["source_receipt_sha256"],"PREVIOUS_166_HASH",normalize=True)
    cash_2018=read_exact(repo/CASH_2018,CASH_2018_SHA,"CASH_2018_HASH",normalize=True)
    terms={t["code"]:t for t in policy["events"]}
    terms["2027"]["delivery_source_sha256"]=policy["market_evidence_sha256"]
    tape={"2027":official_tape(evidence)}
    supplement=(read_exact(repo/ROOT/"august-rights-supplement.json",AUGUST_SHA,"AUGUST_SOURCE_HASH",normalize=True)
                if august or september else None)
    later=(read_exact(repo/ROOT/"september-rights-supplement.json",SEPTEMBER_SHA,"SEPTEMBER_SOURCE_HASH",normalize=True)
           if september else None)
    cash_rows=cash_2018["events"]+(supplement["cash"] if supplement else [])+(later["cash"] if later else [])
    halts={}
    for r in (later["halts"] if later else []):
        require(r["date"] not in tape[r["code"]] and r["next_resume"] in tape[r["code"]],
                "SUSPENSION_RAW_TAPE_MISMATCH")
        halts.setdefault(r["date"],set()).add(r["code"])
    dates,event_days,cash,args,kw=admitted_inputs(repo,passive,pre166,prior_rights,cash_rows)
    for t in terms.values():
        require(t["code"] in event_days[t["ex"]],"TWSE_MIXED_EVENT_MISMATCH")
        tdcc={query["query"]:query["rows"] for query in evidence["tdcc"]}
        for date,kind in ((t["free_credit"],"無償配股"),(t["paid_credit"],"有償認股")):
            require(any(row[0]==t["code"] and row[3]==kind for row in tdcc[date.replace("-","/")]),
                    "TDCC_JOINT_DELIVERY_MISMATCH")
        cash.setdefault(t["ex"],{})[t["code"]]=dict(symbol=t["code"],payment_date=t["cash_pay"],
                                                      gross_cash_per_share=t["dividend"])
    if supplement:
        for t in supplement["mixed"]:
            code=t["code"]
            require(code in event_days[t["ex"]] and any(row[0]==code and row[3]=="無償配股"
                    for row in t["tdcc"]["rows"]), "SUPPLEMENT_MIXED_SOURCE_MISMATCH")
            t["delivery_source_sha256"]=AUGUST_SHA
            terms[code],tape[code]=t,official_tape(t)
            cash.setdefault(t["ex"],{})[code]=dict(symbol=code,payment_date=t["cash_pay"],
                                                  gross_cash_per_share=t["dividend"])
    accounts,history,inputs=restore_accounts(repo,dict(terms=terms,tape=tape,halts=halts),args,kw,prior_rights,pre166,final)
    if supplement:
        preceding,location=(later,AUGUST_OUT) if later else (supplement,OUT)
        summary=read_exact(repo/location/"mixed-rights-summary.json",preceding["preceding_summary_sha256"],
                           "MIXED_IN_BATCH_SUMMARY_HASH")
        cursors=restore_in_batch(repo,accounts,inputs,summary,location)
    else:
        cursors={k:(AS_OF,FIRST) for k in accounts}
    first_close=min(a for a,_ in cursors.values())
    source=frames(repo,dates,first_index=dates.index(first_close))
    opening,previous=next(source)
    require(opening==first_close and all(dates[dates.index(a)+1]==b for a,b in cursors.values()),"MIXED_REPLAY_CLOCK")
    gaps={}
    for day,frame in source:
        signal=previous.date.iloc[0].date().isoformat()
        for key,book in accounts.items():
            if key in gaps or day<cursors[key][1]:
                continue
            fields=("wallet","joint","bank","claim","stock_units","stock_mark","credited","released","exit_only")
            before={name:deepcopy(getattr(book,name)) for name in fields}
            sizes=len(book.rights_journal),len(book.delivery_events)
            known=set(book.known)
            try:
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(),"PRIOR_CLOSE_CLOCK_MISMATCH")
                action=event_days.get(day,set())
                cash_terms=cash.get(day,{})
                risk=book.shares().keys() | book.credited.keys() | {c for c,r in book.joint.items()
                         if r["free"] or r["paid"] or (r["elect"] and not r["elected"] and not r["expired"])}
                unknown=((risk & action)-cash_terms.keys()) | (book.credited.keys() & action)
                require(not unknown,"HELD_CORPORATE_ACTION_TERMS:"+",".join(sorted(unknown)))
                book.release_to_wallet(signal,day)
                session(book,previous,frame,day,action,cash_terms)
            except InputGap as exc:
                for attr,value in before.items():
                    setattr(book,attr,value)
                for added in set(book.known)-known:
                    del book.known[added]
                del book.rights_journal[sizes[0]:]
                del book.delivery_events[sizes[1]:]
                gaps[key]=dict(date=day,field=str(exc),holdings=book.shares(),custody=book.credited,
                               after_boundary_buying_power="UNKNOWN")
        if len(gaps)==len(accounts):
            break
        previous=frame
    benchmark=_benchmark(repo,dates)
    common=min(len(b.daily) for b in accounts.values())
    result=dict(preserved_sessions=403,common_extension_sessions=common,policy_sha256=POLICY_SHA,
                market_evidence_sha256=policy["market_evidence_sha256"],uses_2026_outcomes=False,paths={})
    if supplement:
        result["august_supplement_sha256"]=AUGUST_SHA
        result["preceding_summary_sha256"]=(later or supplement)["preceding_summary_sha256"]
    if later:
        result["september_supplement_sha256"]=SEPTEMBER_SHA
    out.mkdir(parents=True)
    for key,b in accounts.items():
        for p,h in inputs[key].items():
            require(digest(repo/p)==h,"PRESERVED_PREFIX_CHANGED:"+p)
        last=b.daily[-1] if b.daily else history[key][-1]
        gap=gaps.get(key)
        cp=pack(b,last,gap["date"] if gap else None) | {"joint_rights":b.joint}
        ledger=dict(checkpoint=cp,daily=b.daily,tickets=b.tickets,settlements=b.settlements,
                    cash_rights=b.rights,deliveries=b.delivery_events,rights_journal=b.rights_journal)
        name="-".join(key)
        result["paths"][name]=dict(inputs_sha256=inputs[key],new_sessions=len(b.daily),
                                   ledger_sha256=write(out/(name+".json"),ledger),last=last,gap=gap,
                                   first=b.daily[0] if b.daily else None,
                                   first_tickets=[r for r in b.tickets if r["date"]==FIRST],
                                   rights_journal=b.rights_journal,deliveries=b.delivery_events,cash_rights=b.rights,
                                   matched=metrics(history[key]+b.daily[:common],benchmark),
                                   supported=metrics(history[key]+b.daily,benchmark))
    print(write(out/"mixed-rights-summary.json",result),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path.cwd())
    p.add_argument("--out",type=Path,default=OUT)
    batch=p.add_mutually_exclusive_group()
    batch.add_argument("--august",action="store_true")
    batch.add_argument("--september",action="store_true")
    a=p.parse_args()
    repo=a.repo.resolve()
    try:
        run(repo,(repo/a.out).resolve(),august=a.august,september=a.september)
    except InputGap as exc:
        print(f"STOP {exc}")
        raise SystemExit(2)


if __name__=="__main__":
    main()
