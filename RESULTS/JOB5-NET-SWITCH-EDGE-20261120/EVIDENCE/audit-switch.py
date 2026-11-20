"""Reconcile final switch trials and evaluate the frozen shadow calls without replay."""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from pathlib import Path
from statistics import mean
import gzip
import json

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior
from CODE.job5 import net_switch_edge_research as research

FRONTIER_EVIDENCE = frontier.TASK/"EVIDENCE"
PRIOR = prior.TASK/"EVIDENCE"
FIRST_TEST = research.FIRST_TEST


def read_pinned(path):
    index=json.loads((path.parent/"artifact-index.json").read_bytes())["files"]
    if research.sha(path)!=index[path.name]["sha256"]:
        raise ValueError(f"archive bytes changed: {path}")
    return research.read_zip(path)


def known_winner(row):
    return not row["unknown"] and Decimal(row["net"])>Decimal(".000001")


def retained_2020(base, rows):
    winners=[r for r in base if r["first"].startswith("2020") and known_winner(r)]
    new={(r["code"],r["first"]):r for r in rows if known_winner(r)}
    matched=[r for r in winners if (r["code"],r["first"]) in new]
    original_2609=sum(Decimal(r["net"]) for r in winners if r["code"]=="2609")
    new_2609=sum(Decimal(r["net"]) for r in new.values() if r["code"]=="2609" and r["first"].startswith("2020"))
    return dict(baseline_known_winners=len(winners),still_positive_exact_entries=len(matched),
                preserved_baseline_positive_share=float(sum(Decimal(r["net"]) for r in matched)/
                                                        sum(Decimal(r["net"]) for r in winners)),
                baseline_2609_positive_pnl_opened_2020_ntd=str(original_2609),
                this_2609_positive_pnl_opened_2020_ntd=str(new_2609))


def annual_audit(ledger):
    result={}
    by_date=defaultdict(list)
    for row in ledger["ledger"]:
        by_date[row["date"][:4]].append(row)
    preceding=1_000_000.
    for year,rows in sorted(by_date.items()):
        effects=prior.window_path([preceding,*[r["nav"] for r in rows]],1)
        effects.update(starting_nav=preceding,ending_nav=rows[-1]["nav"],
                       average_open_exposure=mean(r["open_stock_fraction"] or 0 for r in rows),
                       actual_total_fees=sum(row["fees"] for row in rows))
        preceding=rows[-1]["nav"]
        result[year]=effects
    return result


def pair_price_evidence(bundles, dates):
    from CODE.research.job4_opportunity_book import load_book

    indices={d:i for i,d in enumerate(dates)}
    needed=defaultdict(set)
    for ledger in bundles.values():
        for row in ledger["policy_records"]:
            ix=indices[row["date"]]+research.HORIZON
            for trade_day in (row["date"],dates[ix] if ix<len(dates) else None):
                if trade_day:
                    needed[trade_day].update(p[k] for p in row["pairs"] for k in ("incoming","outgoing"))
    quotes={}
    for year in range(2017,2026):
        keys=set().union(*(codes for day,codes in needed.items() if day.startswith(str(year))))
        if not keys:
            continue
        frame=load_book(Path.cwd(),year)[["date","code","open"]]
        for row in frame.loc[frame.code.isin(keys)].itertuples(index=False):
            day=row.date.date().isoformat()
            if row.code in needed.get(day,()) and row.open>0:
                quotes[day,row.code]=float(row.open)
    events,capital,*_=frontier.source_inputs(Path.cwd())
    unavailable=defaultdict(set,{day:set(codes) for day,codes in events.items()})
    for day,rows in capital.items():
        unavailable[day].update(str(x["code"]) for x in rows)
    summaries, evidence={}, {}
    for name,ledger in bundles.items():
        marks=[]
        actual_buys,actual_sales=defaultdict(float),defaultdict(float)
        for ticket in ledger["actions"]:
            key=ticket["execution_date"],ticket["code"]
            if ticket.get("direction")=="BUY" and ticket["reason"]=="NEW_ENTRY":
                actual_buys[key]+=ticket["notional"]
            elif ticket.get("direction")!="BUY" and ticket["reason"]=="REPLACEMENT":
                actual_sales[key]+=ticket["notional"]
        for row in ledger["policy_records"]:
            i=indices[row["date"]]
            block=(dates[i:i+research.HORIZON+1] if i+research.HORIZON<len(dates) else [])
            for p in row["pairs"]:
                value=None
                symbol=p["incoming"],p["outgoing"]
                if (block and (block[-1]<FIRST_TEST)==(block[0]<FIRST_TEST) and
                    all(not any(c in unavailable.get(day,()) for day in block) for c in symbol)):
                    values=[quotes.get((day,code)) for code in symbol for day in (block[0],block[-1])]
                    if all(v is not None for v in values):
                        value=research.expected_edge(values[1]/values[0]-1,values[3]/values[2]-1)
                buy=actual_buys[row["date"],p["incoming"]]
                sale=actual_sales[row["date"],p["outgoing"]]
                if not p["approved"]:
                    assert buy == 0, "an unapproved paired entry was funded"
                detail={**p,"actual_buy_ntd":buy,"actual_sale_ntd":sale,"matched_actual_ntd":min(buy,sale)}
                marks.append(dict(date=row["date"], signal=row["signal"],maturity=block[-1] if block else None,
                                  **detail,paper_five_session_net_edge=value))
        evidence[name]=marks
        window={}
        for key,select in (("development",lambda day:day<FIRST_TEST),("historical_recheck",lambda day:day>=FIRST_TEST)):
            rows=[row for row in marks if select(row["date"])]
            paper=[r["paper_five_session_net_edge"] for r in rows if r["paper_five_session_net_edge"] is not None]
            settled=[r for r in rows if r["approved"]]
            window[key]=dict(
                pairs=len(rows), positive_estimate=sum(r["edge"]>0 for r in rows),
                expected_approved=len(settled), positive_nominal_both_legs=sum(r["matched_actual_ntd"]>0 for r in settled),
                approved_without_buy=sum(r["actual_buy_ntd"]<=0 for r in settled),
                achieved_matched_sale_buy_ntd=sum(r["matched_actual_ntd"] for r in settled),
                shadow_selection_different_days=len({r["date"] for r in rows if r["edge_choice"]!=r["rank_choice"]}),
                nominal_approved_weight_sum=sum(r["weight"] for r in settled),
                same_state_budget_max_abs_delta=max((abs(sum(p["weight"]*(int(p["rank_choice"])-int(p["edge_choice"]))
                    for p in rec["pairs"])) for rec in ledger["policy_records"] if select(rec["date"])),default=0.),
                quoted_horizon=len(paper),unobserved_horizon=len(rows)-len(paper),
                average_paper_net_edge=mean(paper) if paper else None,
                paper_net_edge_positive=sum(p>0 for p in paper))
        summaries[name]=window
    return summaries,evidence


def run():
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research.job4_rotation_metrics import _benchmark

    root=Path.cwd()
    out=root/research.LOCAL
    dates,settlement=calendars(root)
    maturity=dict(zip(settlement,settlement[2:]))
    benchmark=_benchmark(root,dates)
    first=read_pinned(root/FRONTIER_EVIDENCE/"weak_market_entry_top20-ledger.json.gz")
    joint=read_pinned(root/FRONTIER_EVIDENCE/"entry_and_winner_add-ledger.json.gz")
    base_results=read_pinned(root/PRIOR/"attribution-summary.json.gz")["variants"]
    base_rows=read_pinned(root/PRIOR/"attributed-episodes.json.gz")["v5"]
    snapshots=json.loads((out/"frozen-model.json").read_bytes())
    assert snapshots["locked"]["available_through"]<FIRST_TEST
    assert all(v["available_through"]<=day for day,v in snapshots["walk_forward"].items())
    assert snapshots["source_sha"]==research.sha(root/"CODE/job5/net_switch_edge_research.py")
    assert snapshots["opportunity_book_index_sha"]==research.sha(root/research.BOOK_INDEX)
    accounts={k:research.read_zip(out/k/"ledger.json.gz") for k in (research.EDGE,research.CONTROL)}
    sources,close=prior.read_sources(root,accounts.values(),dates)
    auditor=prior.verifier(root)
    base_score=json.loads((root/PRIOR/"development-decision.json").read_bytes())["development_score_median"]
    result={key:dict(base_results[key],annual_account=annual_audit(ledger))
            for key,ledger in (("v5",first),("joint",joint))}
    episodes={}
    cap=[row["g_cap"] for row in first["ledger"]]
    for name,acct in accounts.items():
        assert len(acct["ledger"])==2194 and [r["g_cap"] for r in acct["ledger"]]==cap
        assert len(acct["carries"])==8 and not any(r["cash_injections"] for r in acct["carries"])
        rows,details,opened=prior.rebuild(auditor,acct,dates,maturity,sources,close,None)
        assert details["cap_exceedance_at_open_days"]==0
        summary=prior.summarize(rows,acct,benchmark,details,opened,float(base_score))
        summary.update(annual_account=annual_audit(acct),winner_retention_2020=retained_2020(base_rows,rows),
                       order_statuses=Counter(row["status"] for row in acct["orders"]),
                       policy_counts=acct["policy_counts"],
                       zero_band_fallbacks=[r["date"] for r in acct["policy_records"]
                                          if r["counts"].get("zero_band_capacity_fallback")])
        episodes[name]=rows
        result[name]=summary
        print("Audited",name,len(rows),flush=True)
    same_paths=all(accounts[research.EDGE][key]==accounts[research.CONTROL][key]
                   for key in ("ledger","actions","orders","positions"))
    pair_stats,pairs=pair_price_evidence(accounts,dates)
    for name in accounts:
        result[name]["pair_audit"]=pair_stats[name]
    write(out/"account-summary.json",dict(
        accounts=result,identical_trial_account_paths=same_paths,calendar_sessions=len(dates),
        baseline_artifacts={str(path):research.sha(root/path) for path in (
            FRONTIER_EVIDENCE/"weak_market_entry_top20-ledger.json.gz",
            FRONTIER_EVIDENCE/"entry_and_winner_add-ledger.json.gz",
            PRIOR/"attribution-summary.json.gz",PRIOR/"attributed-episodes.json.gz")},
        calibration_max_group_spread=max(snapshots["locked"]["means"].values())-min(snapshots["locked"]["means"].values()),
        uses_2026_outcomes=False))
    # The common writer supports Decimal values without changing closed-episode bookkeeping.
    path=out/"closed-episodes.json"
    write(path,episodes)
    (out/"closed-episodes.json.gz").write_bytes(gzip.compress(path.read_bytes(),mtime=0))
    research.save(out/"paper-switches.json.gz",pairs)
    print("Identical paths",same_paths,pair_stats,flush=True)


if __name__=="__main__":
    with localcontext() as ctx:
        ctx.prec=60
        run()
