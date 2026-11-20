"""Test one history-only suspension of the frozen high-win exit."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from decimal import localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import median
from unittest.mock import patch
import math

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior
from CODE.job5 import exit_recovery_bound as source

TASK = Path("RESULTS/JOB5-HIGH-WIN-EXIT-GATE-20261120")
LOCAL = Path("DATA/local/job5-high-win-exit-gate")
LABEL = "conditional_fade"
PARTIAL = "conditional_half"
PARTIAL_CAUSE = "HIGH_WIN_SUSPENSION_HALF_REALIZATION"
RULE = dict(rank_now=.95, rank_recent=.90, persistence=3, horizon=5,
            minimum_development_sales=20, minimum_development_years=3, minimum_development_names=5)
MODES = ("market_with_persistent_strength", "persistent_strength")
KNOWN_G = {"GREEN","YELLOW","ORANGE","RED"}
FIELDS = ["ret20_percentile","trend_valid","research_feature_eligible"]


def covers(rows):
    return dict(events=len(rows),years=len({r["decision"][:4] for r in rows}),
                names=len({r["code"] for r in rows}))


def choose_mode(rows):
    for mode in MODES:
        count=covers([r for r in rows if can_pause(r,mode)])
        if count["events"]>=RULE["minimum_development_sales"] and count["years"]>=RULE[
                "minimum_development_years"] and count["names"]>=RULE["minimum_development_names"]:
            return mode
    return MODES[-1]


def can_pause(facts, mode):
    if facts["persistent_strength"] is not True or facts["g_support"] is None:
        return False
    return facts["g_support"] if mode==MODES[0] else True


def strength(rows):
    if len(rows)<RULE["persistence"] or any(r is None or not r[2] or not math.isfinite(r[0]) for r in rows):
        return None
    return (rows[-1][0]>=RULE["rank_now"] and all(r[0]>=RULE["rank_recent"] and r[1] for r in rows))


def last_change(values):
    for i in range(len(values)-1,0,-1):
        before,after=values[i-1:i+1]
        if before is not None and after is not None and before!=after:
            return dict(direction="up" if after>before else "down", sessions_ago=len(values)-1-i)
    return None


class Clock:
    def __init__(self):
        self.history=deque(maxlen=RULE["horizon"]+1)

    def push(self, frame):
        columns=frame[["code",*FIELDS]]
        features={r[0]:r[1:] for r in columns.itertuples(index=False,name=None)}
        state=frame.G_state.iloc[0]
        cap=float(frame.G_deployable_cap.iloc[0]) if state in KNOWN_G else None
        date=frame.date.iloc[0].date().isoformat()
        self.history.append((date,state if cap is not None else None,cap,features))

    def facts(self, code, decision):
        if not self.history or self.history[-1][0]!=decision:
            raise ValueError("FEATURE_CLOCK_MISMATCH")
        caps=[v[2] for v in self.history]
        values=[v[3].get(code) for v in self.history]
        recent=caps[-RULE["persistence"]:]
        known=len(recent)==RULE["persistence"] and all(v is not None for v in recent)
        g_support=(recent[-1]>0 and recent[-1]>=max(recent[:-1])) if known else None
        m_states=[None if v is None or not v[2] or not math.isfinite(v[0])
                  else int(v[0]>=RULE["rank_now"] and v[1]) for v in values]
        g_turn=last_change(caps)
        m_turn=last_change(m_states)
        gap=g_turn["sessions_ago"]-m_turn["sessions_ago"] if g_turn and m_turn else None
        return dict(g_support=g_support,g_state=self.history[-1][1],g_cap=caps[-1],
                    g_direction=None if not known else (
                        "up" if recent[-1]>recent[0] else "down" if recent[-1]<recent[0] else "flat"),
                    persistent_strength=strength(values[-RULE["persistence"]:]),
                    latest_rank=values[-1][0] if m_states[-1] is not None else None,
                    g_turn=g_turn,m_turn=m_turn,g_leads_m_by_sessions=gap)


def publication_source(repo):
    path=repo/source.TASK/"EVIDENCE"
    index=frontier.read(path/"artifact-index.json")["files"]
    pins={}
    for name in ("trial-ledger.json.gz","trial-summary.json","trial-episodes-and-pairs.json.gz","frozen-rule.json"):
        file=path/name
        key=file.relative_to(repo).as_posix()
        pins[key]=sha256(file.read_bytes()).hexdigest()
        if pins[key]!=index[key]["sha256"]:
            raise ValueError("FIXED_ON_SOURCE_DRIFT")
    freeze=frontier.read(path/"frozen-rule.json")
    assert freeze["parameters"]==source.DEVELOPMENT
    return prior.zipped(path/"trial-ledger.json.gz"),prior.zipped(path/"trial-episodes-and-pairs.json.gz"),pins


def reference_diagnostics(repo, data, archived, last_year):
    from CODE.research.job4_opportunity_book import load_book

    assert 2017<=last_year<=2025
    cutoff=f"{last_year+1}-01-01"
    events=defaultdict(list)
    action_by_code=defaultdict(set)
    for r in data["actions"]:
        if r.get("direction")=="BUY":
            action_by_code[r["code"]].add(r["execution_date"])
        if r.get("routing_cause")==source.CAUSE and r["execution_date"]<cutoff:
            events[r["decision_date"]].append(r)
    closed={(r["code"],r["last"]):r for r in archived["closed"] if r["last"]<cutoff
            and any(a.get("routing_cause")==source.CAUSE for a in r.get("actions",()))}
    pairs={(r["code"],r["trial_exit"]):r for r in archived["pairing"]["0"]["pairs"]
           if r["trial_exit"]<cutoff and r["original_exit"]<cutoff}
    result,dates=[],[]
    clock=Clock()
    for year in range(2017,last_year+1):
        book=load_book(repo,year)
        for date,frame in book.groupby("date",sort=True):
            clock.push(frame)
            day=date.date().isoformat()
            dates.append(day)
            for row in events[day]:
                code=row["code"]
                exit_day=row["execution_date"]
                key=(code,exit_day)
                pair=pairs.get(key)
                ep=closed.get(key)
                result.append(dict(clock.facts(code,day),code=code,decision=day,execution=exit_day,
                    reason=row["reason"],sale_gross=row["notional"],sale_fee=row["fees"],
                    fixed_on_net=ep["net"] if ep else None, fixed_off_pair=pair))
    offsets={day:i for i,day in enumerate(dates)}
    for r in result:
        j=offsets[r["execution"]]
        r["repurchased_within_two_sessions"]=(
            any(day in action_by_code[r["code"]] for day in dates[j+1:j+3]) if j+2<len(dates) else None)
    assert len(result)==sum(map(len,events.values()))
    return result


def source_sha():
    return sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


def freeze(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import write

    data,archived,pins=publication_source(repo)
    rows=reference_diagnostics(repo,data,archived,2021)
    mode=choose_mode(rows)
    selected=[r for r in rows if can_pause(r,mode)]
    write(output/"development.json",dict(rows=rows,
        coverage={m:covers([r for r in rows if can_pause(r,m)]) for m in MODES},
        signal_order=dict(Counter("unknown" if r["g_leads_m_by_sessions"] is None else
            "G_first" if r["g_leads_m_by_sessions"]>0 else "M_first" if r["g_leads_m_by_sessions"]<0 else
            "same_close" for r in rows)), selected_by_year=dict(Counter(r["decision"][:4] for r in selected)),
        truncated_no_reference_after="2021-12-31"))
    write(output/"frozen-gate.json",dict(
        mode=mode,parameters=RULE,source_sha256=source_sha(),original_policy=source.DEVELOPMENT,
        frozen_on_blob="20df3646b36549934fc797f527e8d1c7f29b6ecc",
        development_ends="2021-12-31",input_blob="5a2abe18458532c83055cd9561379ef2147def77",
        source_pins=pins,different_decision_witness=len(selected),
        unavailable="A missing eligible rank/trend or known G clock cannot suppress the original fade.",
        resumption="Evaluate every new qualifying prior close. When the pause condition clears, the next eligible open can liquidate only if the original fade still qualifies, through the original fifth session.",
        i_eligibility="No additional I override. The existing carrier stays fixed; the revenue proxy does not certify exact historical public release times and versions."))
    print(mode,len(rows),covers(selected),flush=True)


class GatePolicy(source.ProfitFadePolicy):
    def __init__(self, dates, offsets, ca_dates, clock, mode, partial=False):
        super().__init__(offsets,ca_dates)
        self.dates=dates
        self.clock=clock
        self.mode=mode
        self.partial=partial
        self.split=set()

    def execute(self,chain,ranks,native,funding,wallet,targets,prices,**parameters):
        from CODE.job5.native_v5_t2_only import wallet_quantities
        from CODE.research.job4_rotation_execution import wallet_value

        signal=parameters["decision_date"].date().isoformat()
        day=parameters["execution_date"].date().isoformat()
        inventory=wallet_quantities(wallet)
        optional,peaks,paused,half={},{},{},{}
        for row in targets.itertuples(index=False):
            code=str(row.code)
            watch=self.held.get(code)
            if (watch is None or watch["complex"] or code in self.ca_dates[signal] | self.ca_dates[day]
                    or chain.mark_dates.get(code)!=signal
                    or not source.same_quantity(inventory.get(code,0.),watch["quantity"])):
                continue
            age=self.offsets[day]-watch["first"]
            if age>source.DEVELOPMENT["max_sessions"]:
                continue
            mark=prior.number(chain.marks[code])
            value=float(source.liquidation_net(watch["net"],watch["quantity"],mark)/watch["buys"])
            peaks[code]=max(watch["peak"],value)
            if (row.reason in frontier.PROTECTED | {"RISK_EXIT"} or not row.tradable
                    or row.target_weight<=0. or not source.should_exit(age,value,watch["peak"])):
                continue
            note=dict(decision=signal,code=code,age=age,close_net_return=value,
                      peak_net_return=watch["peak"],decision_quantity=watch["quantity"])
            flags=self.clock.facts(code,signal)
            if can_pause(flags,self.mode):
                paused[code]=dict(note,**flags,first=self.dates[watch["first"]])
                if self.partial and (code,watch["first"]) not in self.split:
                    half[code]=row.target_weight
            else:
                optional[code]=note

        changes,_=super().preview(chain,ranks,native,funding,wallet,targets,prices,parameters)
        changes.update({code:0. for code in optional})
        if half:
            nav=wallet_value(wallet,prices)["nav"]
            changes.update({code:min(weight, .5*inventory[code]*prices[code]/nav) for code,weight in half.items()})
        adjusted=targets
        if changes:
            adjusted=targets.copy()
            assigned=adjusted.code.astype(str).map(changes)
            adjusted["target_weight"]=assigned.where(assigned.notna(),adjusted.target_weight)
            mask=adjusted.code.astype(str).isin(optional)
            adjusted.loc[mask,["reason","routing_cause","causal_facts"]]=["EXIT",source.CAUSE,source.CAUSE]
            split_mask=adjusted.code.astype(str).isin(half)
            adjusted.loc[split_mask,["reason","routing_cause","causal_facts"]]=["EXIT",PARTIAL_CAUSE,PARTIAL_CAUSE]
        remaining,count=funding.remaining,len(funding.orders)
        try:
            try:
                result=native(wallet,adjusted,prices,**parameters)
            except ValueError as error:
                funding.remaining=remaining
                del funding.orders[count:]
                if str(error)!=frontier.CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                    raise
                result=native(wallet,adjusted,prices,**{**parameters,"no_trade_band_bps":0.})
                peaks["capacity_fallback"]=True
        except Exception:
            funding.remaining=remaining
            del funding.orders[count:]
            raise
        return result,(changes,optional,peaks,wallet_quantities(result["wallet"]),paused)

    def commit(self, day, receipt, actions):
        changes,optional,peaks,after,paused=receipt
        partial=[r for r in actions if r.get("routing_cause")==PARTIAL_CAUSE]
        if partial:
            self.split.update((r["code"],self.held[r["code"]]["first"]) for r in partial)
            self.counts["half_sales"]+=len(partial)
        super().commit(day,(changes,optional,peaks,after),actions)
        if paused:
            self.counts["paused"]+=len(paused)
            if not changes:
                self.records.append(dict(date=day))
            self.records[-1]["pauses"]=list(paused.values())
            if partial:
                self.records[-1]["half_sales"]=[r["code"] for r in partial]


def replay(repo, output, label=LABEL):
    from CODE.research import job4_rotation_replay as native
    from CODE.job5.replay_v5_preopen_35bps import calendars

    definitions=frontier.read(output/"frozen-gate.json")
    assert definitions["parameters"]==RULE and definitions["source_sha256"]==source_sha()
    dates,_=calendars(repo)
    offsets={day:i for i,day in enumerate(dates)}
    clock=Clock()
    ca_dates=defaultdict(set)
    source_inputs=frontier.source_inputs
    load_sources=native.verified_sources

    def inputs(root):
        original=source_inputs(root)
        events,capital,*_=original
        for day,codes in events.items():
            ca_dates[day].update(codes)
        for day,rows in capital.items():
            ca_dates[day].update(r["code"] for r in rows)
        return original

    def sources(root):
        records,admissions,books,frames=load_sources(root)
        def clocked_frames():
            previous=None
            for frame in frames():
                if previous is not None:
                    clock.push(previous)
                yield frame
                previous=frame
        return records,admissions,books,clocked_frames

    with patch.object(frontier,"LOCAL",LOCAL),patch.object(frontier,"source_inputs",inputs), \
            patch.object(native,"verified_sources",sources), \
            patch.object(frontier,"ExecutionPolicy",lambda _: GatePolicy(dates,offsets,ca_dates,clock,definitions["mode"],partial=(label==PARTIAL))), \
            patch.dict(frontier.ENTRY_CUTS,{label:frontier.ENTRY_CUTS[frontier.JOINT]}):
        frontier.run(repo,[label])


def full_precision_gate(candidate, reference):
    a,b=candidate["episodes"],reference["episodes"]
    return dict(cagr_higher=candidate["path"]["terminal_multiple"]>reference["path"]["terminal_multiple"],
                win_not_lower=Fraction(a["wins"],a["completed"])>=Fraction(b["wins"],b["completed"]))


def paired_pauses(on, off, candidate, ledger, dates):
    original = {(r["code"],r["first"]):r for r in on}
    joined = {(r["code"],r["first"]):r for r in candidate}
    control = {(r["code"],r["first"]):r for r in off}
    offsets={d:i for i,d in enumerate(dates)}
    paused=defaultdict(list)
    for r in ledger["policy_records"]:
        for hit in r.get("pauses",[]):
            paused[hit["code"],hit["first"]].append(dict(hit,execution=r["date"]))
    result=[]
    for k,hits in sorted(paused.items()):
        a,b,c=original.get(k),joined.get(k),control.get(k)
        fade_date=next((x["execution_date"] for x in a.get("actions",[])
                         if x.get("routing_cause")==source.CAUSE),None) if a else None
        first=hits[0]["execution"]
        out=dict(code=k[0],first=k[1],first_pause=first,paused_stock_days=len(hits),pauses=hits,
                 on_exit=a["last"] if a else None,conditional_exit=b["last"] if b else None,
                 off_exit=c["last"] if c else None,matched_same_fade_open=fade_date==first,
                 conditional_outcome=source.certified_status(b) if b else None,
                 on_outcome=source.certified_status(a) if a else None,
                 off_outcome=source.certified_status(c) if c else None,
                 conditional_net=b["net"] if b else None,on_net=a["net"] if a else None,
                 off_net=c["net"] if c else None)
        if a and b:
            out["net_delta"]=b["net"]-a["net"]
            out["extra_held_sessions"]=offsets[b["last"]]-offsets[a["last"]]
        result.append(out)
    return result


def pair_summary(rows):
    exact=[r for r in rows if r["matched_same_fade_open"] and "net_delta" in r]
    out=dict(paused_episodes=len(rows),paused_stock_days=sum(r["paused_stock_days"] for r in rows),
             strict_closed_pairs=len(exact),unmatched=len(rows)-len(exact))
    for label,group in (
        ("additional_net_from_preserved_off_winners",
         [r for r in exact if r["off_outcome"]=="winner" and r["conditional_outcome"]=="winner"
          and r["net_delta"]>source.EPS and r["extra_held_sessions"]>0]),
        ("on_winners_became_known_losses",
         [r for r in exact if r["on_outcome"]=="winner" and r["conditional_outcome"]=="loser"]),
        ("on_winners_became_ties_or_unknown",
         [r for r in exact if r["on_outcome"]=="winner" and r["conditional_outcome"] in ("tie","original_unknown")]),
        ("on_winners_still_winning_with_less_net",
         [r for r in exact if r["on_outcome"]==r["conditional_outcome"]=="winner" and r["net_delta"]<-source.EPS]),
        ("on_losers_became_winners",
         [r for r in exact if r["on_outcome"]=="loser" and r["conditional_outcome"]=="winner"]),
    ):
        out[label]=dict(count=len(group),on_net=sum(r["on_net"] for r in group),
                         conditional_net=sum(r["conditional_net"] for r in group),
                         net_delta=sum(r["net_delta"] for r in group))
    return out


def account_detail(data, periods, benchmark, audit, dates):
    info=source.snapshot_metrics(data,periods,benchmark,audit)
    for window, rows in (
        ("full",periods.completed),
        ("verification",[r for r in periods.completed if r["first"]>=prior.SPLIT]),
    ):
        stats=prior.cohort(rows)
        info[window]["episodes"].update({key:stats[key] for key in (
            "median_known_pnl_ntd","median_known_win_ntd","median_known_loss_ntd",
            "known_positive_pnl_ntd","known_negative_pnl_ntd","top3_share_positive_symbol_net")})
        gains,losses=stats["known_positive_pnl_ntd"],-stats["known_negative_pnl_ntd"]
        known_wins=sum(r["net"]>source.EPS and not r["unknown"] for r in rows)
        known_losses=stats["losses"]
        info[window]["profit_factor"]=gains/losses if losses else None
        info[window]["average_win_loss_ratio"]=((gains/known_wins)/(losses/known_losses)
            if known_wins and known_losses else None)
    annual=info["full"]["path"]["annual_or_partial"]
    year=max(annual,key=lambda y:annual[y]["return"])
    info["strongest_year"]=year
    full=info["full"]["path"]["terminal_multiple"]
    info["cagr_excluding_strongest_year"]=(full/(1+annual[year]["return"]))**(1/8)-1
    offsets={d:i for i,d in enumerate(dates)}
    buys={(r["code"],offsets[r["execution_date"]]) for r in data["actions"] if r.get("direction")=="BUY"}
    sales=[r for r in data["actions"] if r.get("routing_cause") in (source.CAUSE,PARTIAL_CAUSE)]
    info["optional_exit_count"]=sum(r.get("routing_cause")==source.CAUSE for r in sales)
    info["optional_half_count"]=len(sales)-info["optional_exit_count"]
    info["rebought_within_two"]=sum(any((r["code"],offsets[r["execution_date"]]+n) in buys
                                        for n in (1,2)) for r in sales)
    return info


def analyse(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import calendars,write
    from CODE.research.job4_rotation_metrics import _benchmark

    a,archived,on_pins=publication_source(repo)
    b,pinned,off_pins=source.archive(repo)
    trial_path=repo/LOCAL/LABEL/"ledger.json.gz"
    c=prior.zipped(trial_path)
    dates,settle=calendars(repo)
    maturity=dict(zip(settle,settle[2:]))
    benchmark=_benchmark(repo,dates)
    union=dict(positions=[dict(date=d,positions={}) for d in dates],rights=[])
    ledgers=dict(fixed_on=a,fixed_off=b,conditional=c)
    partial_path=repo/LOCAL/PARTIAL/"ledger.json.gz"
    if partial_path.is_file():
        ledgers["partial"]=prior.zipped(partial_path)
    for v in ledgers.values():
        for row,other in zip(union["positions"],v["positions"],strict=True):
            assert row["date"]==other["date"]
            row["positions"].update(other["positions"])
        union["rights"].extend(v["rights"])
    market=source.quotes(repo,union,dates)
    results,closed={},{}
    for k,data in ledgers.items():
        periods,audit=source.trace(repo,data,dates,maturity,market,pinned if k=="fixed_off" else None)
        assert [r["g_cap"] for r in data["ledger"]]==[r["g_cap"] for r in a["ledger"]]
        assert audit["cap_exceedance_at_open_days"]==0 and audit["maximum_held_names"]<=15
        results[k]=account_detail(data,periods,benchmark,audit,dates)
        closed[k]=periods.completed
    reference=frontier.read(repo/source.TASK/"EVIDENCE/trial-summary.json")["trial"]
    for period in ("full","verification"):
        left,right=results["fixed_on"][period],reference[period]
        assert left["path"]==right["path"]
        assert all(left["episodes"][k]==right["episodes"][k] for k in ("wins","completed","unknown","lower","upper"))
    assert results["fixed_on"]["full"]["episodes"]["wins"]==1312
    assert results["fixed_on"]["full"]["episodes"]["completed"]==2690
    pair=paired_pauses(closed["fixed_on"],closed["fixed_off"],closed["conditional"],c,dates)
    assert sum(r["paused_stock_days"] for r in pair)==c["policy_counts"].get("paused",0)
    gates={}
    for w in ("full","verification"):
        current,ref=results["conditional"][w],results["fixed_on"][w]
        gates[w]=dict(full_precision_gate(current,ref),
            cagr_difference_pp=100*(current["path"]["cagr"]-ref["path"]["cagr"]),
            win_lower_difference_pp=100*(current["episodes"]["lower"]-ref["episodes"]["lower"]),
            fees_difference_ntd=current["fees_ntd"]-ref["fees_ntd"])
    use={name:dict(cagr_and_win_gate=period["full"]["path"]["cagr"]>.50 and
                   Fraction(period["full"]["episodes"]["wins"],period["full"]["episodes"]["completed"])>=Fraction(3,5))
         for name,period in results.items()}
    pairs=dict(full=pair_summary(pair),later=pair_summary([r for r in pair if r["first"]>=prior.SPLIT]))
    ledger=output/"conditional-ledger.json.gz"
    ledger.write_bytes(trial_path.read_bytes())
    if "partial" in ledgers:
        asset=output/"partial-ledger.json.gz"
        asset.write_bytes(partial_path.read_bytes())
        results["partial"]["ledger_sha256"]=sha256(asset.read_bytes()).hexdigest()
        half_pairs=paired_pauses(closed["fixed_on"],closed["fixed_off"],closed["partial"],ledgers["partial"],dates)
        source.write_gzip(output/"partial-episode-attribution.json.gz",half_pairs)
        pairs["partial_full"]=pair_summary(half_pairs)
        pairs["partial_later"]=pair_summary([r for r in half_pairs if r["first"]>=prior.SPLIT])
        gates["partial_full"]=full_precision_gate(results["partial"]["full"],results["fixed_on"]["full"])
        gates["partial_verification"]=full_precision_gate(results["partial"]["verification"],results["fixed_on"]["verification"])
    write(output/"comparison.json",dict(accounts=results,gates=gates,j52=use,pairs=pairs,
          ledger_sha256=sha256(ledger.read_bytes()).hexdigest(),source_pins={**on_pins,**off_pins}))
    source.write_gzip(output/"paused-episode-attribution.json.gz",pair)
    reference_rows=reference_diagnostics(repo,a,archived,2025)
    locked=frontier.read(output/"frozen-gate.json")["mode"]
    overlap=[]
    for row in reference_rows:
        matched=row["fixed_off_pair"]
        kind="unpaired"
        if matched and matched["early"]:
            if matched["original_status"]=="loser" and matched["trial_status"]=="winner":
                kind="rescued_original_loss"
            elif matched["original_status"]=="winner":
                kind="shortened_original_winner"
            else:
                kind="other_early_pair"
        row["outcome_class"]=kind
        row["would_suspend_on_fixed_on_path"]=can_pause(row,locked)
    for window, subset in (
        ("full",reference_rows),("verification",[r for r in reference_rows if r["execution"]>=prior.SPLIT]),
    ):
        groups=defaultdict(list)
        for r in subset:
            groups[r["outcome_class"]].append(r)
        overlap.append(dict(window=window,classes={k:dict(n=len(g),suspensions=sum(
            r["would_suspend_on_fixed_on_path"] for r in g),
            repurchases=sum(r["repurchased_within_two_sessions"] is True for r in g),
            post_exit_cost_difference=sum((prior.number(r["fixed_off_pair"]["net_change_ntd"]) for r in g
                                           if r["fixed_off_pair"] is not None),source.ZERO))
            for k,g in groups.items()}))
    write(output/"fixed-on-path-diagnostic.json",dict(rows=reference_rows,outcome_groups=overlap,
             method="Fixed on sales classified at original decision clock. Outcome tags and buybacks only used after signal lock. This is not an alternative account."))
    print(gates,pairs,flush=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("freeze","replay","analyse","replay-partial"))
    args=parser.parse_args()
    output=TASK/"EVIDENCE"
    output.mkdir(parents=True,exist_ok=True)
    with localcontext() as ctx:
        ctx.prec=60
        if args.stage=="replay-partial":
            replay(Path.cwd(),output,PARTIAL)
        else:
            {"freeze":freeze,"replay":replay,"analyse":analyse}[args.stage](Path.cwd(),output)


if __name__=="__main__":
    main()
