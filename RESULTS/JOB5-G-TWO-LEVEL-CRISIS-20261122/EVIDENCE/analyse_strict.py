"""Audit strict native arms and compare the unchanged supplemental controls."""
from collections import Counter, defaultdict
from math import fsum
from shutil import copyfile
from statistics import mean

from replay_strict import ARMS, RED_ONLY, STRICT, strict_caps
from replay_crisis import END, LOCAL, NAME, OUT, ROOT, SPLIT, calendars, load_archived, original_inputs, parent, read, write
from analyse_warning import drawdown, sensitivity, zipped
from analyse_crisis import CONTROLS, crisis_episodes
from warning_signal import digest
from CODE.job5 import exit_recovery_bound as recovery
from CODE.job5.high_win_exit_gate import account_detail
from CODE.research.job4_rotation_metrics import _benchmark


def checked_schedule(name, bundle, signal, dates):
    records=[r for r in bundle["policy_records"] if "binary_active" in r]
    parameter="control_cap" if name==RED_ONLY else "strict_cap"
    buys=defaultdict(Counter)
    for trade in bundle["actions"]:
        if trade.get("direction") in ("BUY","SELL"):
            buys[trade["execution_date"]][(trade["direction"],trade.get("reason"))]+=trade["notional"]
    regime=[]
    first_value=float(bundle["ledger"][0]["g_cap"])
    assert first_value==(signal[dates[0]]["native_cap"] or 0.0)
    for prior,day,r,l in zip(dates[:-1],dates[1:],records,bundle["ledger"][1:],strict=True):
        s=signal[prior]
        arch=s["native_cap"]
        cap=s[parameter]
        assert r["decision"]==prior and r["date"]==l["date"]==day
        assert r["archived_native_cap"]==arch and r["g_state"]==s["g_state"]
        assert r["requested_cap"]==r["original_cap"]==l["g_cap"]==cap
        assert r["open_exposure"]<=r["effective_cap"]+1e-9<=cap+2e-9
        assert r["g_state"]!="RED" or (cap==0 and r["open_exposure"]==0)
        if not r["binary_active"] and r["g_state"] in ("GREEN","YELLOW"):
            assert cap==1.0
        regime.append(dict(date=day,signal=prior,lamp=s["g_state"],cap=cap,
                           actual_open=r["open_exposure"],native_cap=arch,active=s["binary_active"],
                           transition=s["transition"],sale_reason_G=buys[day][("SELL","G_REDUCTION")]))
    pairs=[(a,b) for a,b in zip(regime,regime[1:])
           if {a["lamp"],b["lamp"]}=={"YELLOW","GREEN"} and not a["active"] and not b["active"]]
    assert all(a["cap"]==b["cap"]==1 for a,b in pairs)
    return records, regime, dict(
        cap_days=Counter(str(r["cap"]) for r in regime),
        ordinary_green_yellow_switches=len(pairs),
        ordinary_switch_G_reduction_gross=fsum(b["sale_reason_G"] for _,b in pairs),
        hard_red_days=sum(r["lamp"]=="RED" for r in regime),
        unknown_lamp_days=sum(r["native_cap"] is None for r in regime),
        active_days=sum(r["active"] for r in regime))


def main():
    dates,settlement=calendars(ROOT)
    dev=next(i for i,d in enumerate(dates) if d>SPLIT)
    assert dates[-1]==END and len(dates)==2194
    signal={r["decision"]:r for r in strict_caps(load_archived(ROOT,END))}
    book_paths={a:LOCAL/a/"ledger.json.gz" for a in ARMS}
    books={a:zipped(p) for a,p in book_paths.items()}
    original_paths,pins=original_inputs()
    baselines={a:zipped(p)["ledger"] for a,p in zip(CONTROLS,original_paths[:2],strict=True)}
    baselines[NAME]=zipped(OUT/"two-level-ledger.json.gz")["ledger"]
    market_data=dict(positions=[dict(date=d,positions={}) for d in dates],rights=[])
    for book in books.values():
        for row,native in zip(market_data["positions"],book["positions"],strict=True):
            assert row["date"]==native["date"]
            row["positions"].update(native["positions"])
        market_data["rights"].extend(book["rights"])
    market=recovery.quotes(ROOT,market_data,dates)
    benchmark=_benchmark(ROOT,dates)
    maturity=dict(zip(settlement,settlement[2:]))
    accounts, records, regimes, rules, sources = {}, {}, {}, {}, {}
    for label,b in books.items():
        records[label],regimes[label],rules[label]=checked_schedule(label,b,signal,dates)
        lots,audit=recovery.trace(ROOT,b,dates,maturity,market)
        assert audit["audit"]=="PASS" and audit["cap_exceedance_at_open_days"]==0
        assert audit["maximum_held_names"]<=15 and len(b["carries"])==8
        stats=account_detail(b,lots,benchmark,audit,dates)
        stats["drawdown"]=dict(full=drawdown(b["ledger"],0,len(dates)-1),
                               verification=drawdown(b["ledger"],dev-1,len(dates)-1))
        for label_window,lo in (("full",0),("verification",dev-1)):
            gross=fsum(a["notional"] for a in b["actions"] if a.get("direction") in ("BUY","SELL")
                       and a["execution_date"]>dates[lo])
            stats[label_window]["gross_turnover_ntd"]=gross
            stats[label_window]["gross_turnover_nav_multiple"]=gross/mean(r["nav"] for r in b["ledger"][lo+1:])
        accounts[label]=stats
        dest=OUT/f"{label}-ledger.json.gz"
        copyfile(book_paths[label],dest)
        sources[label]=digest(dest)
        print("Reconciled",label,rules[label],flush=True)
    origins={**baselines,RED_ONLY:books[RED_ONLY]["ledger"]}
    strict=books[STRICT]
    bouts=crisis_episodes(strict, origins,records[STRICT],control_name=RED_ONLY)
    results={phase:sensitivity(strict["ledger"],origins,dates,bouts,start)
             for phase,start in (("full",0),("verification",dev-1))}
    for event in bouts:
        event.pop("_begin")
        event.pop("_end")
    write(OUT/"strict-comparison.json",dict(accounts=accounts,cap_validation=rules,
          regimes=regimes,events=bouts,attribution=results,source_pins=pins,ledger_sha256=sources,
          sessions=len(dates),archived_scope="2017-01-03 through 2025-12-31; event scenarios excluded."))
    print("Strict events",len(bouts),flush=True)


if __name__=="__main__":
    main()
