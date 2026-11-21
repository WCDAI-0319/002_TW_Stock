"""Risk-window new-entry rank change with an unchanged planned slot budget."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import localcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior
from CODE.job5 import exit_recovery_bound as old
from CODE.job5 import high_win_exit_gate as high
from CODE.job5 import win_drawdown_entry_exposure as parent

TASK = Path("RESULTS/JOB5-DRAWDOWN-ENTRY-RANKING-20261121")
LOCAL = Path("DATA/local/job5-drawdown-entry-ranking")
INDUSTRY = Path("RESULTS/JOB5-J50-CAUSAL-INDUSTRY-PAIRED-CONTROLS-20261109/EVIDENCE")
LABEL = "relative_industry_ranking"
RULE = dict(min_peer_quotes=6,sector_weight=.5,min_signal_edge=.02,weak_rank=.95)
MORE = ("ret20","relative_strength20")
INPUT = "59c8cb8b6003954b5379303d271c008b987ea889"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def code_sha():
    return sha256(Path(__file__).read_text(encoding="utf8").encode()).hexdigest()


def read_inputs(repo):
    path=repo/parent.TASK/"EVIDENCE"
    index=frontier.read(path/"artifact-index.json")["files"]
    files=[path/f for f in (parent.CAP+"-ledger.json.gz","comparison.json","frozen-rules.json")]
    pins={f.relative_to(repo).as_posix():digest(f) for f in files}
    assert all(index[p]["sha256"]==v for p,v in pins.items())
    frozen=frontier.read(files[2])
    assert frozen["parameters"]==parent.RULE and frozen["source_sha256"]==parent.digest()
    return prior.zipped(files[0]),frontier.read(files[1]),pins


def load_groups(repo, last_year):
    import pandas as pd

    source=repo/INDUSTRY/"causal-membership.csv.gz"
    witness=frontier.read(repo/INDUSTRY/"causal-source.json")
    assert digest(source)==witness["row_lineage_sha256"]
    names=["date","code","industry_code","snapshot_available","grade","announcement_date","effective_date"]
    raw=pd.read_csv(source,dtype=str,usecols=names)
    assert not raw.duplicated(["date","code"]).any()
    assert raw.date.max()<"2026-01-01"
    eligible=(raw.date.lt(f"{last_year+1}-01-01") &
              raw.snapshot_available.lt(raw.date) &
              (raw.grade.eq("SNAPSHOT") | (raw.grade.eq("NOTICE_FORWARD") &
                raw.announcement_date.lt(raw.date) & raw.effective_date.le(raw.date))))
    known=raw.loc[eligible,["date","code","industry_code"]].dropna()
    return {day:dict(zip(frame.code,frame.industry_code))
            for day,frame in known.groupby("date",sort=False)},digest(source)


def peer_scores(frame, groups):
    valid=frame.loc[frame.research_feature_eligible,["code",*MORE]].copy()
    valid["sector"]=valid.code.map(groups)
    valid=valid.dropna()
    if valid.empty:
        return {}
    gp=valid.groupby("sector",sort=False)["ret20"]
    valid["peer_n"]=gp.transform("size")
    valid["peer_return"]=gp.transform("median")
    valid=valid.loc[valid["peer_n"].ge(RULE["min_peer_quotes"])]
    # The published relative-strength field is stock ret20 minus its matched market median.
    med=valid.ret20-valid.relative_strength20
    valid["strength"]=valid.relative_strength20+RULE["sector_weight"]*(valid.peer_return-med)
    return {r.code:dict(score=r.strength,sector=r.sector,peers=int(r.peer_n),
                        relative=r.relative_strength20,sector_residual=r.peer_return-(r.ret20-r.relative_strength20))
            for r in valid.itertuples(index=False)}


def better_pair(donors, replacements, scores):
    rows=[(k,w,p) for k,w,p in donors if k in scores]
    buys=[(k,p) for k,p in replacements if k in scores]
    if not rows or not buys:
        return None
    best=None
    for code,weight,lane in rows:
        others=[c for c,p in buys if p==lane]
        if not others:
            continue
        recipient=min(others,key=lambda c:(-scores[c]["score"],c))
        gap=scores[recipient]["score"]-scores[code]["score"]
        if gap<RULE["min_signal_edge"]:
            continue
        current=(gap,code,recipient,weight,lane)
        if best is None or (-gap,code,recipient)<(-best[0],best[1],best[2]):
            best=current
    return best


def native_pool(frame, route, args):
    if route["true_main_empty"]:
        activation=args.get("activation","off")
        eligible=frame.research_feature_eligible & frame.trend_valid
        if activation=="m65":
            eligible &= frame.ret20_percentile.ge(.65)
        elif activation=="m70_i":
            eligible &= frame.ret20_percentile.ge(.70) & frame.i_revenue_confirmed
        else:
            eligible &= False
        pool="ACTIVATION"
    else:
        eligible=frame.main_entry_eligible.copy()
        pool="MAIN"
    eligible &= frame.legal & frame.tradable & frame.current_weight.le(0) & frame.final_score.gt(1)
    return frame.loc[eligible],pool


def ordinary_frame(chain,frame,args,execution,released):
    from CODE.research.job4_rotation_execution import derive_add_facts

    prior_rows=derive_add_facts(frame,chain.previous_facts,cap=args["cap"],
                    previous_cap=chain.previous_cap,released_capital=float(released))
    other=prior_rows.new_signal | prior_rows.i_confirmation_changed | prior_rows.g_recovered | prior_rows.capital_released
    two=prior_rows.momentum_strength_changed & prior_rows.rank_promoted & ~other
    today=chain.policy.offsets[execution]
    known=set(prior_rows.loc[~two,"code"].astype(str))
    return {c for c in known if c not in chain.held_before_mandatory and
            not parent.fast_reentry(today,chain.policy.last_fade.get(c))}


def swap_vector(targets, frame, incoming, donor, weight):
    before=float(targets.target_weight.sum())
    count=int(targets.target_weight.gt(0.).sum())
    adjusted=targets.copy()
    donor_mask=adjusted.code.astype(str).eq(donor)
    new=adjusted.loc[donor_mask].iloc[0].copy()
    for column in adjusted.columns.intersection(frame.index):
        new[column]=frame[column]
    new["code"]=incoming
    new["current_weight"]=0.
    new["target_weight"]=weight
    new["delta"]=weight
    new["reason"]="NEW_ENTRY"
    adjusted.loc[donor_mask,"target_weight"]=0.
    recipient=adjusted.code.astype(str).eq(incoming)
    if recipient.any():
        assert not adjusted.loc[recipient,"target_weight"].gt(0).any()
        adjusted.loc[recipient,new.index]=new.to_numpy()
    else:
        adjusted.loc[len(adjusted)]=new
    assert abs(float(adjusted.target_weight.sum())-before)<1e-12
    assert int(adjusted.target_weight.gt(0.).sum())==count
    return adjusted


def selector(groups):
    def select(chain,frame,args,choose,execution,released):
        original=choose(frame,**args)
        record=dict(screened=[],replacements=[])
        chain.research_entry=record
        risk=chain.policy.risk[execution]
        if not risk["active"]:
            return original
        signal=risk["decision"]
        t=original["targets"]
        allowed=ordinary_frame(chain,frame,args,execution,released)
        if args["cap"]<1.:
            # Inherit the exact weak-market new-buy screen of the joint parent.
            eligible=frame.ret20_percentile.isna() | frame.ret20_percentile.ge(RULE["weak_rank"])
            allowed &= set(frame.loc[eligible,"code"].astype(str))
        seen={str(r.code) for r in t.itertuples() if r.target_weight>0. or r.current_weight>0.}
        proposed=[(str(r.code),float(r.target_weight),r.target_pool) for r in t.itertuples()
                  if r.reason=="NEW_ENTRY" and r.tradable and r.current_weight<=0. and r.target_weight>0.
                  and str(r.code) in allowed]
        if not proposed:
            return original
        pool,lane=native_pool(frame,original,args)
        other=sorted(set(pool.code.astype(str)) & (allowed-seen))
        record["eligible_unused_count"]=len(other)
        scores=peer_scores(frame,groups.get(signal,{}))
        record["covered_donors"]=sum(c in scores for c,_,_ in proposed)
        record["covered_unused"]=sum(c in scores for c in other)
        move=better_pair(proposed,[(c,lane) for c in other],scores)
        if move is None:
            return original
        gap,donor,recipient,weight,lane=move
        witness=frame.loc[frame.code.astype(str).eq(recipient)].iloc[0]
        adjusted=swap_vector(t,witness,recipient,donor,weight)
        record.update(swap=dict(decision=signal,removed=donor,incoming=recipient,planned_weight=weight,
                                group=lane,gap=gap,removed_features=scores[donor],
                                incoming_features=scores[recipient]))
        return {**original,"targets":adjusted}
    return select


def analysis_coverage(repo, output):
    from CODE.research.job4_opportunity_book import load_book
    from CODE.job5.replay_v5_preopen_35bps import write

    base,_,pins=read_inputs(repo)
    groups,sha=load_groups(repo,2021)
    signals={r["limit"]["signal"]:r for r in base["policy_records"] if
             r["date"]<prior.SPLIT and r["limit"]["risk_active"]}
    by_year=defaultdict(Counter)
    for year in range(2017,2022):
        source=load_book(repo,year)
        for date,part in source.groupby("date",sort=True):
            day=date.date().isoformat()
            if day not in signals:
                continue
            count=by_year[str(year)]
            count["risk_sessions"]+=1
            scores=peer_scores(part,groups.get(day,{}))
            entries=signals[day]["proposals"]
            for r in entries:
                if r["group"]=="other":
                    count["ordinary_new_targets"]+=1
                    count["funded"]+=r["funded_gross"]>0.
                    count["unsubmitted"]+=r["order_status"]=="UNSUBMITTED"
                    count["zero_fill_order"]+=r["order_status"]=="SKIPPED"
                    if r["code"] in scores:
                        count["observable_sector_pair_source"]+=1
                        better=sum(x["score"]>=scores[r["code"]]["score"]+RULE["min_signal_edge"]
                                   for c,x in scores.items() if c!=r["code"])
                        count["covered_targets_with_unconstrained_alternative"]+=int(better>0)
    years={y:dict(v) for y,v in by_year.items()}
    write(output/"frozen-rank.json",dict(parameters=RULE,source_sha256=code_sha(),input_blob=INPUT,
          development_end="2021-12-31",coverage=years,membership_sha256=sha,baseline_pins=pins,
          signal="Parent G extra cap active; one ordinary new slot reassigned to same native pool if its close score improves by 0.02. Score = ret20 minus market median + one half of the difference between the causal industry and market medians. At least six usable causal peers. Unknown uses native choice.",
          budget="Exact same positive new target weight transferred, same-slot and frozen parent exposure overlay; T+2 and fill differences remain measurable.",
          coverage_scope="Development source and unrestricted score alternatives only; replay checks exact native eligibility, slot availability and funded fills.",
          failure_path="Use the observed realized G-risk loss coverage, matched winner retention and pure-loss omission oracle on the same baseline episodes if first result fails. No threshold sweep."))
    print(years,flush=True)


def replay(repo, output):
    from CODE.research import job4_rotation_replay as native

    lock=frontier.read(output/"frozen-rank.json")
    assert lock["source_sha256"]==code_sha() and lock["parameters"]==RULE
    groups,sha=load_groups(repo,2025)
    assert sha==lock["membership_sha256"]
    read_inputs(repo)
    original=parent.Policy

    class Policy(original):
        def __init__(self, label, *args):
            super().__init__(parent.CAP,*args)

        def execute(self,chain,ranks,engine,funding,wallet,targets,prices,**parameters):
            result,receipt=super().execute(chain,ranks,engine,funding,wallet,targets,prices,**parameters)
            _,proposals,_,selection=receipt
            swap=selection.get("swap")
            if swap:
                new=next((r for r in proposals if r["code"]==swap["incoming"]),None)
                assert new is not None
                swap.update(funded_gross=new["funded_gross"],order_status=new["order_status"],
                            actual_final_weight=new["final_weight"],
                            planned_ntd=swap["planned_weight"]*result["nav_before"])
            return result,receipt

    with patch.object(parent,"Policy",Policy),patch.object(parent,"LOCAL",LOCAL), \
            patch.object(parent,"native_entry_selection",selector(groups)), \
            patch.object(native,"FEATURE_FIELDS",[*native.FEATURE_FIELDS,*MORE]):
        parent.replay(repo,repo/parent.TASK/"EVIDENCE",[LABEL])


def gates(candidate, reference):
    result={}
    for w in ("full","verification"):
        a,b=(r[w] for r in (candidate,reference))
        x,y=a["episodes"],b["episodes"]
        result[w]=dict(win_higher=Fraction(x["wins"],x["completed"])>Fraction(y["wins"],y["completed"]),
            mdd_no_worse=a["path"]["mdd"]>=b["path"]["mdd"],
            cagr_higher=a["path"]["terminal_multiple"]>b["path"]["terminal_multiple"],
            win_pp=(x["lower"]-y["lower"])*100,mdd_pp=(a["path"]["mdd"]-b["path"]["mdd"])*100,
            cagr_pp=(a["path"]["cagr"]-b["path"]["cagr"])*100,
            exposure_pp=(a["mean_exposure_nav"]-b["mean_exposure_nav"])*100)
    result["passes_both"]=all(x["win_higher"] and x["mdd_no_worse"] and x["cagr_higher"] for x in result.values())
    return result


def matched_winners(reference, candidate, start):
    wins=[r for r in reference if r["first"]>=start and old.certified_status(r)=="winner"]
    by={(r["code"],r["first"]):r for r in candidate}
    total=sum((r["net"] for r in wins),old.ZERO)
    matched=[(r,by[r["code"],r["first"]]) for r in wins if (r["code"],r["first"]) in by]
    retained=[(a,b) for a,b in matched if old.certified_status(b)=="winner"]
    share=sum((a["net"] for a,_ in retained),old.ZERO)
    return dict(original_winners=len(wins),original_winner_net=total,
                exact_same_open=len(matched),exact_still_winning=len(retained),
                original_net_of_retained=share,matched_retained_new_net=sum((b["net"] for _,b in retained),old.ZERO),
                retained_original_net_share=share/total if total else None)


def swap_evidence(base, trial, ledger):
    by=lambda universe:{(r["code"],r["first"]):r for r in universe}
    original=by(base)
    new=by(trial)
    evidence=[]
    for event in ledger["policy_records"]:
        selection=event["selection"]
        choice=selection.get("swap")
        if not choice:
            continue
        day=event["date"]
        a=original.get((choice["removed"],day))
        b=new.get((choice["incoming"],day)) if choice["funded_gross"]>0. else None
        evidence.append(dict(choice,date=day,eligible_unused_count=selection["eligible_unused_count"],
            donor_status=old.certified_status(a) if a else None,donor_net=a["net"] if a else None,
            incoming_status=old.certified_status(b) if b else None,incoming_net=b["net"] if b else None))
    return evidence


def summarize_swaps(rows):
    count=Counter(r["order_status"] for r in rows)
    funded=[r for r in rows if r["funded_gross"]>0.]
    donors=[r for r in rows if r["donor_status"]=="winner"]
    recipients=[r for r in funded if r["incoming_status"]=="winner"]
    return dict(proposed=len(rows),funded=len(funded),status=dict(count),names=len({r["incoming"] for r in funded}),
                planned_ntd=sum(r["planned_ntd"] for r in rows),funded_ntd=sum(r["funded_gross"] for r in funded),
                matched_original_winners=len(donors),original_winner_net=sum(r["donor_net"] for r in donors),
                incoming_known_winners=len(recipients),
                incoming_known_net=sum(r["incoming_net"] for r in funded if r["incoming_net"] is not None))


def loss_coverage(reference, closed, memberships, draw, start=None):
    decisions={(r["date"],p["code"]):r["limit"]["signal"]
               for r in reference["policy_records"] if r["limit"]["risk_active"]
               for p in r["proposals"] if p["group"]=="other" and p["funded_gross"]>0}
    traded=[(r,decisions.get((r["first"],r["code"]))) for r in closed if not start or r["first"]>=start]
    scoped=[(r,s) for r,s in traded if s is not None]
    observed=[r for r,s in scoped if r["code"] in memberships.get(s,{})]
    statuses=Counter(old.certified_status(r) for r,_ in traded)
    wins,n,unknown=statuses["winner"],len(traded),statuses["original_unknown"]
    def ideal(rows):
        pessimistic=[r for r in rows if old.certified_status(r)=="loser"]
        return dict(episodes=len(rows),losers=len(pessimistic),known_loser_net=sum(r["net"] for r in pessimistic),
                    optimistic_all_base_unknown_wins=(wins+unknown)/(n-len(pessimistic)),
                    baseline_winners=wins,baseline_complete=n,baseline_unknown=unknown)
    interval=[r for r in observed if draw["peak"]<=r["first"]<=draw["trough"]]
    return dict(any_risk_ordinary=ideal([r for r,_ in scoped]),with_causal_membership=ideal(observed),
                worst_drawdown_observed_new_openings=len(interval),
                worst_drawdown_observed_new_opening_episodes_net=sum(r["net"] for r in interval),
                design="Delete only known losers in an otherwise fixed baseline, retain all winners, count all existing unknown as wins. Membership coverage omits minimum peers and alternative-entry constraints, so the set is a generous scope diagnostic. Drawdown cohort nets run to episode close, not contributions inside drawdown.")


def analyse(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import calendars,write
    from CODE.research.job4_rotation_metrics import _benchmark

    base,old_stats,pins=read_inputs(repo)
    original,_,reserved_pins=high.publication_source(repo)
    candidate_path=repo/LOCAL/LABEL/"ledger.json.gz"
    candidate=prior.zipped(candidate_path)
    dates,settle=calendars(repo)
    due=dict(zip(settle,settle[2:]))
    benchmark=_benchmark(repo,dates)
    data=dict(g_only=base,fixed_on=original,ranking=candidate)
    union=dict(positions=[dict(date=d,positions={}) for d in dates],rights=[])
    for book in data.values():
        for r,new in zip(union["positions"],book["positions"],strict=True):
            assert r["date"]==new["date"]
            r["positions"].update(new["positions"])
        union["rights"].extend(book["rights"])
    market=old.quotes(repo,union,dates)
    periods={}
    metrics={}
    layouts={}
    cut=next(i for i,d in enumerate(dates) if d>=prior.SPLIT)
    risk=parent.risk_clock(repo,dates)
    for label,book in data.items():
        eps,audit=old.trace(repo,book,dates,due,market)
        assert audit["audit"]=="PASS" and audit["cap_exceedance_at_open_days"]==0
        assert audit["maximum_held_names"]<=15
        assert [r["g_cap"] for r in base["ledger"]]==[r["g_cap"] for r in book["ledger"]]
        if label!="fixed_on":
            assert all(r["limit"]["open_exposure"]<=r["limit"]["effective_cap"]+parent.TINY<=
                       r["limit"]["original_cap"]+2*parent.TINY for r in book["policy_records"])
        stats=high.account_detail(book,eps,benchmark,audit,dates)
        stats["traded_ntd"]={w:sum(r["notional"] for r in book["actions"] if
            w=="full" or r["execution_date"]>=prior.SPLIT) for w in ("full","verification")}
        stats["drawdown"]=dict(full=parent.peak_trough(book["ledger"]),
                               verification=parent.peak_trough(book["ledger"][cut-1:]))
        cycles=parent.episode_groups(eps.completed,book,dates)
        stats["entry_cohorts"]=dict(full=parent.group_summary(cycles),verification=parent.group_summary(
            [(r,g) for r,g in cycles if r["first"]>=prior.SPLIT]))
        if label!="fixed_on":
            stats["proposals"]=dict(full=parent.proposal_summary(book,dates[0],dates[-1]),
                                    verification=parent.proposal_summary(book,prior.SPLIT,dates[-1]))
            stats["risk_ordinary_proposals"]={}
            for w in ("full","verification"):
                observed=Counter()
                for row in book["policy_records"]:
                    if not row["limit"]["risk_active"] or (w=="verification" and row["date"]<prior.SPLIT):
                        continue
                    for rec in row["proposals"]:
                        if rec["group"]=="other":
                            observed[rec["order_status"]]+=1
                stats["risk_ordinary_proposals"][w]=dict(observed)
        metrics[label]=stats
        periods[label]=eps
        if label=="g_only":
            reference=old_stats["accounts"][parent.CAP]
            for w in ("full","verification"):
                assert stats[w]["path"]==reference[w]["path"]
                assert all(stats[w]["episodes"][k]==reference[w]["episodes"][k] for k in (
                    "wins","completed","unknown","lower","upper"))
                layouts[w]=parent.stock_bridge(book,eps,dates,stats["drawdown"][w],risk)
    observed=swap_evidence(periods["g_only"].completed,periods["ranking"].completed,candidate)
    assert all(risk[r["date"]]["active"] for r in observed)
    assert len({r["date"] for r in observed})==len(observed)
    coverage={}
    groups,sha=load_groups(repo,2025)
    for w,start in (("full",dates[0]),("verification",prior.SPLIT)):
        coverage[w]=dict(swaps=summarize_swaps([r for r in observed if r["date"]>=start]),
            retained=matched_winners(periods["g_only"].completed,periods["ranking"].completed,start),
            limit=loss_coverage(base,periods["g_only"].completed,groups,
                                metrics["g_only"]["drawdown"][w],start))
    trial=output/"ranking-ledger.json.gz"
    trial.write_bytes(candidate_path.read_bytes())
    write(output/"comparison.json",dict(accounts=metrics,gate=gates(metrics["ranking"],metrics["g_only"]),
              results_by_window=coverage,ledger_sha256=digest(trial),
              baseline_source_sha256={**pins,**reserved_pins},membership_sha256=sha))
    write(output/"swap-and-drawdown-attribution.json",dict(swaps=observed,base_drawdown=layouts))
    print(gates(metrics["ranking"],metrics["g_only"]),coverage,flush=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("freeze","replay","analyse"))
    args=parser.parse_args()
    e=TASK/"EVIDENCE";e.mkdir(exist_ok=True)
    with localcontext() as ctx:
        ctx.prec=60
        {"freeze":analysis_coverage,"replay":replay,"analyse":analyse}[args.stage](Path.cwd(),e)


if __name__=="__main__":
    main()
