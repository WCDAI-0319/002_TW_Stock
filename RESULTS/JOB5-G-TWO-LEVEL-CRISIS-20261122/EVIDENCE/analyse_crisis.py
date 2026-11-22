"""Audit the native crisis overlay and compare the two exact archived controls."""
from collections import Counter, defaultdict
from itertools import groupby
from math import expm1, fsum
from shutil import copyfile
from statistics import mean

from replay_crisis import END, LOCAL, NAME, OUT, ROOT, SPLIT, calendars, original_inputs, read, source_sha, write
from analyse_warning import drawdown, pair_window, sensitivity, zipped
from CODE.job5 import exit_recovery_bound as recovery, win_drawdown_entry_exposure as parent
from CODE.job5.high_win_exit_gate import account_detail
from CODE.research.job4_rotation_metrics import _benchmark
from warning_signal import digest

CONTROLS = ("fixed_on_check","risk_cap_only")


def crisis_episodes(native, controls, records, *, control_name="risk_cap_only"):
    current=native["ledger"]
    by_day=defaultdict(Counter)
    for trade in native["actions"]:
        if trade.get("direction") in ("BUY","SELL"):
            sums=by_day[trade["execution_date"]]
            sums[trade["direction"]]+=trade["notional"]
            if trade.get("reason")=="G_REDUCTION":
                sums["G_REDUCTION"]+=trade["notional"]
    episodes=[]
    for enabled, group in groupby(range(1,len(current)),key=lambda i: records[i-1]["binary_active"]):
        if not enabled:
            continue
        days=list(group)
        lo,last=days[0],days[-1]
        hi=min(last+1,len(current)-1)
        block=records[lo-1:hi]
        first=block[0]
        base=controls[control_name]
        matched_open_caps={r["date"]:r["g_cap"] for r in controls[control_name][lo:hi+1]} if control_name=="strict_red_only" else {}
        first_binding=next((r for r in block if r["requested_cap"] <
                            matched_open_caps.get(r["date"],r["original_cap"])-1e-9),None)
        first_sale=next((r for r in block if by_day[r["date"]]["G_REDUCTION"]>0),None)
        refill=block[-1] if hi>last else None
        adverse=[r["nav"] for r in base[lo:hi+1]]
        resolved=refill is not None
        no_adverse=resolved and min(adverse)>=base[lo-1]["nav"] and base[hi]["nav"]>base[lo-1]["nav"]
        episodes.append(dict(
            event=len(episodes)+1,_begin=lo,_end=hi,
            decision=first["decision"],first_open=first["date"],first_state=first["g_state"],
            first_requested_cap=first["requested_cap"],first_effective_cap=first["effective_cap"],
            first_achieved_open_exposure=first["open_exposure"],first_G_sell_ntd=by_day[first["date"]]["G_REDUCTION"],
            first_extra_binding_open=first_binding["date"] if first_binding else None,
            first_observed_G_sale=first_sale["date"] if first_sale else None,
            episode_G_sales_ntd=fsum(by_day[r["date"]]["G_REDUCTION"] for r in block),
            extra_cut_fills_ntd=fsum(r["extra_sell_gross"] for r in block),
            release_signal=refill["decision"] if refill else None,
            release_open=refill["date"] if refill else None,
            release_gross_buy_ntd=by_day[refill["date"]]["BUY"] if refill else None,
            marked_through=block[-1]["date"],binary_closed=resolved,
            retrospectively_no_adverse_original_g_path=no_adverse,
            drawdown=drawdown(current,lo-1,hi),
            against={key:pair_window(current,other,lo-1,hi) for key,other in controls.items()}))
    return episodes


def main():
    dates,settlement=calendars(ROOT)
    end=len(dates)-1
    dev=next(i for i,d in enumerate(dates) if d>SPLIT)
    ledgers,pins=original_inputs()
    saved={name:zipped(path) for name,path in zip(CONTROLS,ledgers[:2],strict=True)}
    control_paths={a:b["ledger"] for a,b in saved.items()}
    candidate_path=LOCAL/NAME/"ledger.json.gz"
    candidate=zipped(candidate_path)
    records=[r for r in candidate["policy_records"] if "binary_active" in r]
    assert len(records)==2193
    assert dates[-1]==END and all(b["ledger"][end]["date"]==END for b in saved.values())
    for prev,day,r in zip(dates[:-1],dates[1:],records,strict=True):
        assert r["decision"]==prev and r["date"]==day
        assert r["open_exposure"]<=r["effective_cap"]+1e-9<=r["original_cap"]+2e-9
        assert r["binary_active"] or abs(r["original_cap"]-r["requested_cap"])<1e-9
        if r["g_state"]=="RED":
            assert r["original_cap"]==r["effective_cap"]==r["open_exposure"]==0
    assert all([r["g_cap"] for r in c["ledger"]]==[r["g_cap"] for r in candidate["ledger"]]
               for c in saved.values())
    market=recovery.quotes(ROOT,candidate,dates)
    lots,audit=recovery.trace(ROOT,candidate,dates,dict(zip(settlement,settlement[2:])),market)
    assert audit["audit"]=="PASS" and audit["cap_exceedance_at_open_days"]==0
    assert audit["maximum_held_names"]<=15
    stats=account_detail(candidate,lots,_benchmark(ROOT,dates),audit,dates)
    stats["drawdown"]=dict(full=drawdown(candidate["ledger"],0,end),
                            verification=drawdown(candidate["ledger"],dev-1,end))
    old=read(ledgers[0].parent/"comparison.json")["accounts"]
    metrics={k:old[k] for k in CONTROLS}
    metrics[NAME]=stats
    episodes=crisis_episodes(candidate, control_paths,records)
    baskets={}
    for name,lo in (("full",0),("verification",dev-1)):
        baskets[name]=sensitivity(candidate["ledger"],control_paths,dates,episodes,lo)
        for label,account in metrics.items():
            path=candidate if label==NAME else saved[label]
            sample=[a for a in path["actions"] if a.get("direction") in ("BUY","SELL")
                    and a["execution_date"]>dates[lo]]
            account[name]["gross_turnover_ntd"]=fsum(a["notional"] for a in sample)
            dates_weights=[r["nav"] for r in path["ledger"][lo+1:]]
            account[name]["gross_turnover_nav_multiple"]=account[name]["gross_turnover_ntd"]/mean(dates_weights)
    interventions=dict(
        episodes=len(episodes),closed=sum(e["binary_closed"] for e in episodes),
        retrospective_no_adverse=sum(e["retrospectively_no_adverse_original_g_path"] for e in episodes),
        staged_opens=Counter(r["phase"] for r in records),
        native_red_opens=sum(r["g_state"]=="RED" for r in records),
        originally_unavailable_opens=sum(r["g_state"]=="NA" for r in records),
        extra_cap_target_days=sum(r["requested_cap"]<r["original_cap"]-1e-9 for r in records),
        implemented_lower_cap_days=sum(r["effective_cap"]<r["original_cap"]-1e-9 for r in records),
        above_requested_after_locked_feasibility_days=sum(r["open_exposure"]>r["requested_cap"]+1e-9 for r in records),
        episodes_with_extra_g_fills=sum(e["extra_cut_fills_ntd"]>0 for e in episodes),
        episodes_with_native_G_sale=sum(e["first_observed_G_sale"] is not None for e in episodes),
        observed_release_with_buys=sum((e["release_gross_buy_ntd"] or 0)>0 for e in episodes))
    for event in episodes:
        event.pop("_begin")
        event.pop("_end")
    target=OUT/"two-level-ledger.json.gz"
    copyfile(candidate_path,target)
    write(OUT/"historical-comparison.json",dict(accounts=metrics,attribution=baskets,
          interventions=interventions,events=episodes,sessions=len(dates),source_pins=pins,
          frozen_source_sha256=source_sha(OUT/"frozen.json"),ledger_sha256=digest(target)))
    print("Reconciled",len(dates),"sessions",dict(interventions),flush=True)


if __name__=="__main__":
    main()
