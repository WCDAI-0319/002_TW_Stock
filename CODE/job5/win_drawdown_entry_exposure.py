"""Reconcile an entry filter and a causal whole-account exposure cap."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean
from unittest.mock import patch

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior
from CODE.job5 import exit_recovery_bound as recovery
from CODE.job5 import high_win_exit_gate as high

TASK = Path("RESULTS/JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121")
LOCAL = Path("DATA/local/job5-win-drawdown-entry")
BASE, ENTRY, CAP, JOINT, FIXED = "fixed_on_check", "entry_only", "risk_cap_only", "joint", "matched_fixed_cap"
FIRST = (BASE, ENTRY, CAP, JOINT)
TWO = frozenset({"MOMENTUM_STRENGTH_ADD","RANK_PROMOTION_ADD"})
RULE = dict(risk_scale=.8, stable_recovery_closes=3, refill_window=2, exposure_match_tolerance_pp=.5)
KNOWN = {"GREEN","YELLOW","ORANGE","RED"}
TINY = 1e-9


def exact_tags(text):
    return frozenset(text.split("|")) == TWO


def fast_reentry(index,last):
    return last is not None and 0 < index-last <= RULE["refill_window"]


class RiskState:
    def __init__(self):
        self.previous=None
        self.anchor=None
        self.stable=0

    def update(self,cap):
        if cap is None:
            self.previous=None
            self.anchor=None
            self.stable=0
            return False
        if self.previous is not None and cap<self.previous:
            self.anchor=max(self.anchor or 0.,self.previous)
            self.stable=0
        elif self.anchor is not None:
            self.stable=self.stable+1 if cap>0. else 0
            if cap>=self.anchor or (cap>0. and self.stable>=RULE["stable_recovery_closes"]):
                self.anchor=None
        self.previous=cap
        return self.anchor is not None and cap>0.


def digest():
    return sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


def exposure(row):
    return (row["stocks"]+float(row["stock_claim"]))/row["nav"]


def risk_clock(repo, dates):
    import csv

    from CODE.research.job4_rotation_replay import G_PATH

    with (repo/G_PATH).open(encoding="utf-8-sig",newline="") as f:
        raw={r["decision_date"]:r for r in csv.DictReader(f) if "2017-01-01"<=r["decision_date"]<"2026-01-01"}
    state=RiskState()
    output={}
    for signal, day in zip(dates,dates[1:]):
        row=raw[signal]
        cap=float(row["current_cap"]) if row["g_state"] in KNOWN and row["current_cap"] else None
        active=state.update(cap)
        output[day]=dict(date=day,decision=signal,cap=cap,active=active,state=row["g_state"])
    return output


def cap_vector(targets, cap, factor):
    """Reduce the whole stock budget and keep untradeable position weights exact."""
    locked=float(targets.loc[~targets.tradable,"current_weight"].sum())
    needed=min(cap,locked/(1-.007))
    new_cap=min(cap,max(cap*factor,needed))
    if new_cap>=cap-TINY:
        return targets,cap,locked
    old=targets.target_weight
    free=targets.tradable
    movable=float(old[free].sum())
    room=max(0.,new_cap-locked)
    if movable<=room:
        return targets,new_cap,locked
    adjusted=targets.copy()
    adjusted.loc[free,"target_weight"] *= room/movable
    smaller=free & adjusted.target_weight.lt(adjusted.current_weight-TINY)
    mandatory=adjusted.reason.isin({"EXIT","G_REDUCTION","RISK_EXIT"})
    adjusted.loc[smaller & ~mandatory,"reason"]="G_REDUCTION"
    return adjusted,new_cap,locked


class Policy(recovery.ProfitFadePolicy):
    def __init__(self,label,offsets,ca_dates,risk,fixed):
        super().__init__(offsets,ca_dates)
        self.variant=label
        self.risk=risk
        self.fixed=fixed
        self.last_fade={}

    def execute(self,chain,ranks,native,funding,wallet,targets,prices,**parameters):
        memo={}
        day=parameters["execution_date"].date().isoformat()
        k=self.offsets[day]
        risk=self.risk[day]
        cap=parameters["cap"]
        if risk["cap"] is not None:
            assert abs(risk["cap"]-cap)<TINY
        factor=(self.fixed if self.variant==FIXED else RULE["risk_scale"]
                if self.variant in (CAP,JOINT) and risk["active"] else 1.)
        candidates={}
        for r in targets.itertuples(index=False):
            code=str(r.code)
            if r.reason=="NEW_ENTRY" and r.current_weight<=0. and r.target_weight>0.:
                group="fast" if fast_reentry(k,self.last_fade.get(code)) else (
                    "same_open_mandatory_reentry" if code in chain.held_before_mandatory else
                    "two_only" if exact_tags(r.causal_facts) else "other")
                candidates[code]=dict(code=code,group=group,weight=r.target_weight,causes=r.causal_facts)

        def overlay(w,target,px,**p):
            lower=cap
            locked=0.
            if factor<1.:
                target,lower,locked=cap_vector(target,cap,factor)
            result=native(w,target,px,**{**p,"cap":lower})
            actual=result["stock_after"]/result["nav_after"]
            assert actual<=lower+TINY
            memo.update(targets=target,actual=actual,limit=lower,locked=locked)
            return result

        result, receipt=super().execute(chain,ranks,overlay,funding,wallet,targets,prices,**parameters)
        stops={str(r.code):float(r.target_weight) for r in memo["targets"].itertuples(index=False)}
        orders={r["code"]:r for r in funding.orders[funding.first_order:]}
        for row in candidates.values():
            tick=orders.get(row["code"])
            row.update(final_weight=stops[row["code"]],
                       order_status=tick["status"] if tick else "UNSUBMITTED",
                       funded_gross=tick["filled_gross"] if tick else 0.)
        return result,(receipt,list(candidates.values()),dict(
            signal=risk["decision"],g_state=risk["state"],risk_active=risk["active"],
            original_cap=cap,requested_cap=cap*factor,effective_cap=memo["limit"],open_exposure=memo["actual"],
            locked_weight=memo["locked"]),chain.research_entry)

    def commit(self,day,receipt,actions):
        inherited,proposals,limit,selection=receipt
        super().commit(day,inherited,actions)
        for a in actions:
            if a.get("routing_cause")==recovery.CAUSE:
                self.last_fade[a["code"]]=self.offsets[day]
        fields=dict(date=day,proposals=proposals,limit=limit,selection=selection)
        if self.records and self.records[-1]["date"]==day:
            self.records[-1].update(fields)
        else:
            self.records.append(fields)
        self.counts["screened_native_targets"]+=len(selection["screened"])
        self.counts["reranked_new_targets"]+=len(selection["replacements"])
        self.counts["smaller_cap_days"]+=limit["effective_cap"]<limit["original_cap"]-TINY


def native_entry_selection(chain, frame, parameters, choose, execution, released):
    from CODE.research.job4_rotation_execution import derive_add_facts

    original=choose(frame,**parameters)
    if chain.policy.variant not in (ENTRY,JOINT):
        chain.research_entry=dict(screened=[],replacements=[])
        return original
    fresh=frame.current_weight.le(0.) & frame.tradable & frame.legal
    facts=derive_add_facts(frame.loc[fresh],chain.previous_facts,
                            cap=parameters["cap"],previous_cap=chain.previous_cap,
                            released_capital=float(released))
    flags=facts.momentum_strength_changed & facts.rank_promoted & ~(
        facts.new_signal | facts.i_confirmation_changed | facts.g_recovered | facts.capital_released)
    now=chain.policy.offsets[execution]
    blocked={str(code) for code in facts.loc[flags,"code"]
             if str(code) not in chain.held_before_mandatory
             and not fast_reentry(now,chain.policy.last_fade.get(str(code)))}
    def planned(result):
        t=result["targets"]
        return {str(r.code):float(r.target_weight) for r in t.loc[
                t.target_weight.gt(0.) & t.current_weight.le(0.) & t.reason.eq("NEW_ENTRY")].itertuples()}
    initial=planned(original)
    screened=sorted(blocked & initial.keys())
    if not screened:
        chain.research_entry=dict(screened=[],replacements=[])
        return original
    eligible=frame.copy()
    eligible.loc[eligible.code.astype(str).isin(blocked),"legal"]=False
    result=choose(eligible,**parameters)
    replacement=planned(result)
    chain.research_entry=dict(screened=[dict(code=code,weight=initial[code]) for code in screened],
        replacements=[dict(code=code,weight=replacement[code]) for code in sorted(replacement.keys()-initial.keys())])
    return result


def replay(repo, output, labels):
    from CODE.job5.replay_v5_preopen_35bps import calendars
    from CODE.research import job4_rotation_replay as native
    from CODE.research import job4_rotation_feasible_band as feasibility

    dates,_=calendars(repo)
    offsets={day:i for i,day in enumerate(dates)}
    config=frontier.read(output/"frozen-rules.json")
    assert config["parameters"]==RULE and config["source_sha256"]==digest()
    risk=risk_clock(repo,dates)
    fixed=frontier.read(output/"fixed-cap-calibration.json")["factor"] if FIXED in labels else None
    ca_dates=defaultdict(set)
    source_inputs=frontier.source_inputs
    original_choose=native.integrated_targets
    pending=[]

    def inputs(root):
        all_inputs=source_inputs(root)
        events,capital,*_=all_inputs
        for day,codes in events.items():
            ca_dates[day].update(codes)
        for day,rows in capital.items():
            ca_dates[day].update(r["code"] for r in rows)
        return all_inputs

    class Chain(feasibility.FeasibleBandChain):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            pending.append(self)

        def step(self,decision_frame,execution_frame):
            execution=execution_frame.date.iloc[0].date().isoformat()
            before={r["lot_id"]:str(r["accepted"]["code"]) for r in self.wallet["lots"]}
            self.held_before_mandatory=set(before.values())
            def choose(frame,**parameters):
                remaining={r["lot_id"] for r in self.wallet["lots"]}
                return native_entry_selection(self,frame,parameters,original_choose,
                                               execution,bool(before.keys()-remaining))
            with patch.object(native,"integrated_targets",choose):
                return super().step(decision_frame,execution_frame)

    def new_policy(label):
        chain=pending.pop()
        chain.policy=Policy(label,offsets,ca_dates,risk,fixed)
        return chain.policy

    with patch.object(frontier,"LOCAL",LOCAL),patch.object(frontier,"source_inputs",inputs), \
            patch.object(feasibility,"FeasibleBandChain",Chain),patch.object(frontier,"ExecutionPolicy",new_policy), \
            patch.dict(frontier.ENTRY_CUTS,{label:frontier.ENTRY_CUTS[frontier.JOINT] for label in labels}):
        frontier.run(repo,labels)


def freeze(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import calendars,write

    baseline,_,pins=high.publication_source(repo)
    dates,_=calendars(repo)
    risk=risk_clock(repo,dates)
    development=[r for r in baseline["ledger"] if r["date"]<prior.SPLIT]
    active=[r for r in development if risk.get(r["date"],{}).get("active")]
    active_by_year=dict(Counter(r["date"][:4] for r in active))
    assert len(active_by_year)>=3 and len(active)>=30
    write(output/"frozen-rules.json",dict(parameters=RULE,source_sha256=digest(),prior_sha256=pins,
        close_signal="An observed G cap decline arms an 80% multiplier on the existing positive stock cap. Restore at recovered pre-drop cap or the third consecutive stable positive close after the last cut. Missing clocks use the original fail-closed path and reset history.",
        effective="Exact next open, after native mandatory lot exits; clamp with locked-price feasibility, never above original G cap. Native T+2, frozen fade, winner add, price eligibility and G reductions intact.",
        entry="Zero-held directional new entry only: exact two native observations with all other reasons false. Exclude positions held before mandatory exit and the past two actual trading sessions' fixed early-sale exits. Rerank legal original universe.",
        fixed_calibration="Estimate a constant multiplier using the pre-2022 reference exposure and achieved pre-2022 dynamic exposure; apply once and report realized full and later mismatches.",
        gate="Exact wins/completed strictly up and MDD shallower in both windows. Formal J5.2 separate.",
        development_through="2021-12-31",development_sessions=len(development),
        active_by_execution_year=active_by_year,
        reference_open_exposure_active=mean(r["open_stock_fraction"] for r in active),
        reference_close_exposure_active=mean(map(exposure,active)),
        input_blob="48e3aefc112e24582153295732060540ee262383"))
    print("Frozen",len(active),active_by_year,flush=True)


def calibrate(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import write

    base,_,_=high.publication_source(repo)
    target=prior.zipped(repo/LOCAL/CAP/"ledger.json.gz")
    baseline=[r for r in base["ledger"] if r["date"]<prior.SPLIT]
    calibrated=mean(exposure(r) for r in target["ledger"] if r["date"]<prior.SPLIT)
    def prediction(scale):
        return mean(min(exposure(r),scale*r["g_cap"]) for r in baseline)
    lo,hi=0.,1.
    for _ in range(55):
        mid=(lo+hi)/2
        if prediction(mid)<calibrated:
            lo=mid
        else:
            hi=mid
    factor=(lo+hi)/2
    write(output/"fixed-cap-calibration.json",dict(factor=factor,reference_closing_stock_exposure=mean(map(exposure,baseline)),
          target_dynamic_closing_stock_exposure=calibrated,proxy_matched_exposure=prediction(factor),
          calibration_through="2021-12-31"))
    print("Fixed comparison calibration",factor,calibrated,flush=True)


def episode_groups(rows, data, dates):
    offsets={d:i for i,d in enumerate(dates)}
    exits=defaultdict(list)
    for r in data["actions"]:
        if r.get("routing_cause")==recovery.CAUSE:
            exits[r["code"]].append(offsets[r["execution_date"]])
    answer=[]
    for r in rows:
        first=next((a for a in r.get("actions",[]) if a.get("direction")=="BUY"),None)
        if r["opening_source"]=="CORPORATE_STOCK" or first is None:
            label="passive"
        elif any(fast_reentry(offsets[r["first"]],d) for d in exits[r["code"]]):
            label="fast"
        elif first["reason"]=="NEW_ENTRY" and exact_tags(first["causal_facts"]):
            label="two_only"
        else:
            label="other"
        answer.append((r,label))
    return answer


def group_summary(carrier):
    groups=defaultdict(list)
    for row,label in carrier:
        groups[label].append(row)
    return {k:recovery.episode_metrics(g) for k,g in sorted(groups.items())}


def peak_trough(rows):
    peak=rows[0]
    worst=(0.,peak,peak)
    for r in rows:
        if r["nav"]>peak["nav"]:
            peak=r
        draw=r["nav"]/peak["nav"]-1.
        if draw<worst[0]:
            worst=draw,peak,r
    return dict(mdd=worst[0],peak=worst[1]["date"],trough=worst[2]["date"],
                peak_nav=worst[1]["nav"],trough_nav=worst[2]["nav"])


def stock_bridge(data, periods, dates, interval, risk):
    start,end=interval["peak"],interval["trough"]
    index={day:i for i,day in enumerate(dates)}
    episodes=defaultdict(list)
    groups=episode_groups([*periods.completed,*periods.active.values()],data,dates)
    for r,g in groups:
        episodes[r["code"]].append((r["first"],r["last"] or dates[-1],g))
    flows=defaultdict(lambda:defaultdict(float))
    for a in data["actions"]:
        day=a["execution_date"]
        if start<day<=end:
            flows[day][a["code"]]+=(-a["notional"]-a["fees"] if a.get("direction")=="BUY"
                                      else a["notional"]-a["fees"])

    def positions(r):
        return {code:qty*r["marks"][code] for code,qty in r["positions"].items()}

    classes=defaultdict(lambda:dict(total=0.,gross_loss=0.,risk_days_gross_loss=0.,rows=0))
    contribution=defaultdict(float)
    for i in range(index[start]+1,index[end]+1):
        day=dates[i]
        old,new=map(positions,data["positions"][i-1:i+1])
        for code in old.keys() | new.keys() | flows[day].keys():
            cash=flows[day][code]
            change=new.get(code,0.)-old.get(code,0.)+cash
            candidates=[(first,g) for first,last,g in episodes[code] if first<=day<=last]
            if len(candidates)!=1:
                label="mixed_or_unknown"
            else:
                first,g=candidates[0]
                label=("held_at_peak" if first<=start else "opened_in_drawdown")+" / "+g
            v=classes[label]
            v["total"]+=change
            v["gross_loss"]+=max(0.,-change)
            if risk.get(day,{}).get("active"):
                v["risk_days_gross_loss"]+=max(0.,-change)
            v["rows"]+=1
            contribution[code]+=change
    attributed=sum(v["total"] for v in classes.values())
    delta=interval["trough_nav"]-interval["peak_nav"]
    return dict(interval=interval,actual_nav_change=delta,stock_plus_net_trade_change=attributed,
                rights_other_residual=delta-attributed,cohorts=dict(classes),
                largest_negative_codes=sorted(contribution.items(),key=lambda v:v[1])[:10],
                method="Daily carried marks plus signed fee-adjusted cash flows. Residual includes rights and other accruals. Same-day ambiguities isolated. Path-specific diagnostic, not a replay.")


def proposal_summary(book, lo, hi):
    groups=defaultdict(Counter)
    risk_events=Counter()
    selected=Counter()
    for row in book["policy_records"]:
        day=row["date"]
        if day<lo or day>hi:
            continue
        limit=row["limit"]
        is_lower=limit["effective_cap"]<limit["original_cap"]-TINY
        risk_events["smaller_cap"]+=is_lower
        risk_events["requested_but_locked_floor"]+=limit["effective_cap"]>limit["requested_cap"]+TINY
        risk_events["risk_active"]+=bool(limit["risk_active"])
        grouped=Counter()
        for p in row["proposals"]:
            g=groups[p["group"]]
            g[p["order_status"]]+=1
            g["proposals"]+=1
            g["funded_gross"]+=p["funded_gross"]
            grouped[p["group"]]+=1
        for group,n in grouped.items():
            groups[group]["decision_days"]+=1
            groups[group]["multi_entry_days"]+=int(n>1)
        selected["original_targets_screened"]+=len(row["selection"]["screened"])
        selected["native_replacements_proposed"]+=len(row["selection"]["replacements"])
        bought={p["code"] for p in row["proposals"] if p["funded_gross"]>0.}
        selected["native_replacements_funded"]+=sum(p["code"] in bought for p in row["selection"]["replacements"])
    return dict(groups={n:dict(g) for n,g in groups.items()},exposure_events=dict(risk_events),selection=dict(selected))


def winner_attribution(base, candidate, ledger):
    before={(r["code"],r["first"]):r for r in base}
    after={(r["code"],r["first"]):r for r in candidate}
    misses=[]
    for key,r in before.items():
        if recovery.certified_status(r)!="winner":
            continue
        other=after.get(key)
        loss=r["net"]-other["net"] if other is not None else r["net"]
        if loss>recovery.EPS:
            misses.append(dict(code=key[0],first=key[1],baseline_net=r["net"],
                               candidate_net=other["net"] if other else None,
                               matched=other is not None,paired_shortfall=loss))
    screened={(item["code"],r["date"]) for r in ledger["policy_records"]
              for item in r["selection"]["screened"]}
    direct=[r for key,r in before.items() if key in screened and recovery.certified_status(r)=="winner"]
    return dict(winners_missing_exact_open=sum(not r["matched"] for r in misses),
                weaker_matched_winners=sum(r["matched"] for r in misses),
                worst=sorted(misses,key=lambda r:r["paired_shortfall"],reverse=True)[:15],
                screened_original_winners=len(direct),screened_original_winner_net=sum(r["net"] for r in direct))


def evaluate_gate(stats, reference):
    flags={}
    for w in ("full","verification"):
        a,b=stats[w],reference[w]
        A,B=a["episodes"],b["episodes"]
        flags[w]=dict(win_higher=Fraction(A["wins"],A["completed"])>Fraction(B["wins"],B["completed"]),
                      mdd_shallower=a["path"]["mdd"]>b["path"]["mdd"],
                      cagr_pp=(a["path"]["cagr"]-b["path"]["cagr"])*100,
                      mdd_pp=(a["path"]["mdd"]-b["path"]["mdd"])*100,
                      win_pp=(A["lower"]-B["lower"])*100)
    flags["passes_both_windows"]=all(row["win_higher"] and row["mdd_shallower"] for row in flags.values())
    return flags


def analyse(repo, output, labels):
    from CODE.job5.replay_v5_preopen_35bps import calendars,write
    from CODE.research.job4_rotation_metrics import _benchmark

    base,_,pins=high.publication_source(repo)
    dates,settlement=calendars(repo)
    maturity=dict(zip(settlement,settlement[2:]))
    bench=_benchmark(repo,dates)
    offset=next(i for i,d in enumerate(dates) if d>=prior.SPLIT)
    risk=risk_clock(repo,dates)
    paths={label:repo/LOCAL/label/"ledger.json.gz" for label in labels}
    ledgers={label:prior.zipped(path) for label,path in paths.items()}
    check=ledgers[BASE]
    keys=("ledger","positions","actions","rights","orders","postings","terminal_trade_buckets",
          "terminal_rights","terminal_options","carries")
    parity={k:base[k]==check[k] for k in keys}
    assert all(parity.values()),parity
    market_data=dict(positions=[dict(date=d,positions={}) for d in dates],rights=[])
    for book in ledgers.values():
        for row,native in zip(market_data["positions"],book["positions"],strict=True):
            assert row["date"]==native["date"]
            row["positions"].update(native["positions"])
        market_data["rights"].extend(book["rights"])
    market=recovery.quotes(repo,market_data,dates)
    stats,gates,winners,bridge={}, {},{},{}
    grouped={}
    baserows=None
    for label,book in ledgers.items():
        episodes,audit=recovery.trace(repo,book,dates,maturity,market)
        assert audit["audit"]=="PASS" and audit["cap_exceedance_at_open_days"]==0
        assert audit["maximum_held_names"]<=15
        assert [r["g_cap"] for r in book["ledger"]]==[r["g_cap"] for r in base["ledger"]]
        assert all(r["limit"]["open_exposure"]<=r["limit"]["effective_cap"]+TINY<=
                   r["limit"]["original_cap"]+2*TINY for r in book["policy_records"])
        row=high.account_detail(book,episodes,bench,audit,dates)
        row["drawdown"]=dict(full=peak_trough(book["ledger"]),verification=peak_trough(book["ledger"][offset-1:]))
        for w in ("full","verification"):
            assert abs(row["drawdown"][w]["mdd"]-row[w]["path"]["mdd"])<1e-10
        row["gross_trading_ntd"]={w:sum(a["notional"] for a in book["actions"] if w=="full"
                                       or a["execution_date"]>=prior.SPLIT) for w in ("full","verification")}
        row["realized_dev_exposure"]=mean(exposure(r) for r in book["ledger"][:offset])
        row["proposals_full"]=proposal_summary(book,dates[0],dates[-1])
        row["proposals_later"]=proposal_summary(book,prior.SPLIT,dates[-1])
        groups=episode_groups(episodes.completed,book,dates)
        grouped[label]=dict(full=group_summary(groups),later=group_summary(
            [(r,g) for r,g in groups if r["first"]>=prior.SPLIT]))
        if label==BASE:
            baserows=episodes.completed
            for w in ("full","verification"):
                bridge[w]=stock_bridge(book,episodes,dates,row["drawdown"][w],risk)
            assert (row["full"]["episodes"]["wins"],row["full"]["episodes"]["completed"])==(1312,2690)
            assert (grouped[label]["full"]["two_only"]["wins"],grouped[label]["full"]["two_only"]["completed"])==(108,290)
            assert (grouped[label]["later"]["two_only"]["wins"],grouped[label]["later"]["two_only"]["completed"])==(19,60)
            assert (grouped[label]["full"]["fast"]["wins"],grouped[label]["full"]["fast"]["completed"])==(155,291)
        else:
            gates[label]=evaluate_gate(row,stats[BASE])
            winners[label]=winner_attribution(baserows,episodes.completed,book)
        stats[label]=row
        ledger=output/(label+"-ledger.json.gz")
        ledger.write_bytes(paths[label].read_bytes())
        row["ledger_sha256"]=sha256(ledger.read_bytes()).hexdigest()
    interaction={}
    import math
    for w in ("full","verification"):
        b,a,c,j=[stats[k][w] for k in FIRST]
        interaction[w]=dict(log_wealth=(math.log(j["path"]["terminal_multiple"])+math.log(b["path"]["terminal_multiple"])
                           -math.log(a["path"]["terminal_multiple"])-math.log(c["path"]["terminal_multiple"])),
                        mdd_pp=100*(j["path"]["mdd"]+b["path"]["mdd"]-a["path"]["mdd"]-c["path"]["mdd"]),
                        win_pp=100*(j["episodes"]["lower"]+b["episodes"]["lower"]
                                     -a["episodes"]["lower"]-c["episodes"]["lower"]))
    fixed={}
    if FIXED in stats:
        x,y=stats[CAP],stats[FIXED]
        fixed=dict(development_exposure_error_pp=100*(y["realized_dev_exposure"]-x["realized_dev_exposure"]))
        for w in ("full","verification"):
            a,b=x[w],y[w]
            fixed[w]=dict(exposure_error_pp=100*(b["mean_exposure_nav"]-a["mean_exposure_nav"]),
                         dynamic_minus_fixed_cagr_pp=100*(a["path"]["cagr"]-b["path"]["cagr"]),
                         dynamic_minus_fixed_mdd_pp=100*(a["path"]["mdd"]-b["path"]["mdd"]),
                         dynamic_minus_fixed_win_pp=100*(a["episodes"]["lower"]-b["episodes"]["lower"]))
    ceiling={}
    for w,g in (("full","full"),("verification","later")):
        a=stats[BASE][w]["episodes"]
        targeted=grouped[BASE][g]["two_only"]
        # Optimistically exclude only identified target losers and keep all original winners.
        ceiling[w]=dict(pure_known_loser_suppression=a["wins"]/(a["completed"]-targeted["losses"]),
                        all_baseline_unknown_also_wins=(a["wins"]+a["unknown"])/(a["completed"]-targeted["losses"]),
                        exclude_known_losers=targeted["losses"])
    write(output/"comparison.json",dict(accounts=stats,gates=gates,interaction=interaction,
          group_counts=grouped,archived_base_parity=parity,source_pins=pins,fixed_comparison=fixed,
          pure_entry_oracle_ceiling=ceiling))
    write(output/"drawdown-and-winners.json",dict(baseline=bridge,candidates=winners))
    print(gates,fixed,flush=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("freeze","replay","calibrate","analyse"))
    parser.add_argument("labels",nargs="*",choices=(*FIRST,FIXED))
    args=parser.parse_args()
    folder=TASK/"EVIDENCE"
    folder.mkdir(parents=True,exist_ok=True)
    with localcontext() as ctx:
        ctx.prec=60
        if args.stage=="replay":
            replay(Path.cwd(),folder,args.labels or FIRST)
        elif args.stage=="analyse":
            analyse(Path.cwd(),folder,args.labels or (*FIRST,FIXED))
        else:
            {"freeze":freeze,"calibrate":calibrate}[args.stage](Path.cwd(),folder)


if __name__=="__main__":
    main()
