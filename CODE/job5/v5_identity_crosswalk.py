"""Read-only reconciliation of archived legacy, derivative and bounded V5 identities."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from pathlib import Path

from CODE.job5.entitlement_control_ledger import listed_quotes, otc_quotes
from CODE.job5.full_window_attribution import pinned_json
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.overall_market_sources import LISTED, LOCAL
from CODE.job5.replay_v5_dynamic_35bps import REFERENCE, archived_reference
from CODE.job5.replay_v5_preopen_35bps import read, write
from CODE.job5.summarize_v5_dynamic_35bps import side

TASK = "JOB5-V5-BASELINE-IDENTITY-RECONCILIATION-20261109"
LEGACY = "JOB5-V5-35BPS-DYNAMIC-REPLAY-20261109"
OVERALL = "JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109"
ATTR = "JOB5-J50-FULL-WINDOW-BASELINE-ATTRIBUTION-20261109"
J51 = "JOB5-J51-FULL-WINDOW-FACTORIAL-ROBUSTNESS-20261109"
J52 = "JOB5-J52-INDEPENDENT-OPPORTUNITY-POOL-20261109"
REG = "e5f603fe4eac184114549c2e16cd6c2fdb66eefa62ad9d381de94e0cf4da8b6b"
V5 = "BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1::HYBRID_M70_I_B25_V2::G_FEASIBLE_V3"
BOUNDED = "J50-RISK-ONLY-REFERENCE-OUTAGE-SPLIT-UNIT-V1"
START = D(1000000)
ZERO = D(0)


def decimal(v):
    return D(str(v))


def close(a, b, limit=D(".00001")):
    return abs(decimal(a) - decimal(b)) <= limit


def checked(path, expected):
    check(digest(path) == expected, f"archived bytes differ: {path}")
    return read(path)


def metric(end, starting, years):
    multiple = decimal(end)/decimal(starting)
    return dict(start_nav=starting,end_nav=end,multiple=multiple,total_return=multiple-1,
                annualized_return=float(multiple)**(1/years)-1, nominal_years=years)


def window(rows, initial, years):
    peak, drawdown = decimal(initial), ZERO
    by_year, previous = {}, decimal(initial)
    for r in rows:
        day, nav = r["date"], decimal(r["nav"])
        year = by_year.setdefault(day[:4],dict(start=previous, through=day, end=nav))
        year.update(through=day,end=nav)
        peak = max(peak,nav)
        drawdown = min(drawdown,nav/peak-1)
        previous = nav
    for year in by_year.values():
        year["return"] = year["end"]/year["start"]-1
    return dict(metric(previous,initial,years),mdd=drawdown,sessions=len(rows),
                first=rows[0]["date"],last=rows[-1]["date"],annual=by_year)


def row(label, identity, origin, status, start, first, last, sessions, end, years, mdd, cost, funding, evidence):
    return dict(label=label,identity=identity,opening_state=origin,trust_and_reproduction=status,opening_asof=start,
                first=first,last=last,sessions=sessions,mdd=mdd,cost_bps_each_side=cost,funding=funding,evidence=evidence,
                **metric(end, START, years))


def stage_windows(repo, evidence, legacy, raw, derivative):
    base = raw["daily"]
    ten = archived_reference(repo, read(repo/REFERENCE),10)["daily"].to_dict("records")
    old_dates = [r["date"] for r in base]
    check(len(old_dates)==2194 and [r["date"] for r in ten]==old_dates, "legacy matched calendar")
    check(raw["cell"]==legacy["cell"] and raw["cell"]["identity"]==V5, "legacy identity")
    out = []
    for label,cost,rows in (("legacy-v5-archive",10,ten),("legacy-v5-dynamic",35,base)):
        n = legacy["10_bps_archived" if cost==10 else "35_bps_legacy_dynamic"]
        m = window(rows,START,9)
        check(close(m["end_nav"],n["terminal_wealth"]) and close(m["mdd"],n["mdd"])
              and close(m["annualized_return"],n["cagr"]), "legacy performance archive")
        out.append(row(label,V5,"fresh NT$1m continuous from 2017","Retained PIT proxy, legacy engine only",
                       "2017-01-03",m["first"],m["last"],m["sessions"],m["end_nav"],9,m["mdd"],cost,
                       "legacy instant economic cash",evidence(LEGACY,"dynamic-replay-summary.json")))
    for label,r in derivative["paths"].items():
        m=r["matched"]
        check(m["days"]==2194 and close(m["terminal_multiple"],m["terminal_wealth"]/1e6),label)
        out.append(row(label,"V5-derived execution-assumption ledger","NT$1m, preserved original assumption prefix",
                       "Conservative 35 bps proxy; 1143 preserved + 1051 verified extension",
                       m["first"],m["first"],m["last"],m["days"],m["terminal_wealth"],9,m["mdd"],35,
                       label.split("-")[-1],evidence(OVERALL,"continuation-receipt.json")))
    j51=read(repo/evidence(J51,"matched-contrasts.json"))
    for label,s in j51["strata"].items():
        for cell,m in s["windows"]["full"]["cells"].items():
            status="Bounded J50 reference-outage control" if cell=="00" else "Bounded J5.1 factorial variant"
            out.append(row(f"J51/{label}/{cell}",f"{BOUNDED}/{label}/{cell}","Fresh NT$1m; 2017 features only",
                          status,"2018-01-02","2018-01-02",m["through"],m["days"],m["nav"],8,m["mdd"],35,
                          label.split("/")[1],evidence(J51,"matched-contrasts.json")))
    j52=read(repo/evidence(J52,"paired-summary.json"))
    for label,s in j52["full_windows"].items():
        for cell,r in s["variants"].items():
            m=r["performance"]
            status="Alias to exact J51/00 control; do not count twice" if cell=="00" else "Bounded J5.2 variant"
            out.append(row(f"J52/{label}/{cell}",f"{BOUNDED}/{label}/{cell}","Fresh NT$1m; 2017 features only",
                          status,"2018-01-02","2018-01-02",m["through"],m["days"],m["nav"],8,m["mdd"],35,
                          label.split("/")[1],evidence(J52,"paired-summary.json")))
    for item in out:
        if item["label"].startswith("J52/") and item["label"].endswith("/00"):
            original=next(r for r in out if r["label"]==item["label"].replace("J52/","J51/",1))
            check(item["end_nav"]==original["end_nav"] and item["mdd"]==original["mdd"], "00 alias parity")
    idx=old_dates.index("2018-01-02")
    normalized={}
    for label, rows in (("10_bps",ten),("35_bps",base)):
        normalized[label]=dict(
            prior_close_carried=window(rows[idx:],rows[idx-1]["nav"],8),
            first_session_close_carried=window(rows[idx:],rows[idx]["nav"],8),
            prior_close_date=rows[idx-1]["date"], first_session_close_date=rows[idx]["date"],
            state="Carried original lots/cash; no fresh-cash replay. First-session-close ratio excludes that day's P&L. Its MDD starts on that close.")
    return out, normalized, old_dates[idx:]


def venue_count(repo, paths, dates, groups):
    pins=paths["listed_archive"]["sha256_by_day"]
    reports=paths["reports"]
    results=defaultdict(Counter)
    audit=[]
    for day in dates:
        mapped=False
        if day in pins and "sha256" in reports.get("otc-daily-"+day,{}):
            listed=set(listed_quotes(repo/LISTED/("mi_index_"+day.replace("-","")+".html"),pins[day],
                       benchmark_halted="2025-06-11"<=day<="2025-06-17"))
            key="otc-daily-"+day
            otc=set(otc_quotes(repo/LOCAL/(key+".json"),reports[key]["sha256"]))
            check(not listed & otc,f"venue collision {day}")
            mapped=True
        for label,by_day in groups.items():
            codes=by_day.get(day)
            if codes is None:
                continue
            counts=Counter((("TWSE" if c in listed else "TPEx" if c in otc else "UNMAPPED")
                            if mapped else "UNCOVERED_DATE") for c in codes)
            counts["assessed_code_days"]=len(codes)
            counts["observed_days"]=1
            counts["dual_source_days"]=int(mapped)
            for k in (label,label+"/"+day[:4]):
                results[k].update(counts)
            audit.append(dict(day=day,group=label,**counts))
    return results,audit


def observed(repo, raw, shadow, summaries, attr, dates):
    base={r["date"]:r for r in raw["daily"]}
    legacy_hold={r["date"]:set(r["positions"]) for r in raw["positions_by_date"] if r["date"]>=dates[0]}
    buys={day:set() for day in dates}
    for t in raw["actions"]:
        day=t["execution_date"]
        if day in buys and side(t)=="BUY":
            buys[day].add(t["code"])
    groups={"legacy-35/close-held":legacy_hold,"legacy-35/positive-buy":buys}
    t2={}
    for mode in ("confirmed_net","settled_cash"):
        failed=[r for r in shadow if decimal(r["legacy_filled_buy_cash"])>decimal(r[mode])+D(".001")]
        check(len(failed)==summaries["t2"]["lower_bound_failures"][mode]["sessions"],mode)
        t2[mode]=dict(days=len(failed),first=failed[0],comparison="Observed filled buy cash is only a lower bound")
    reports={}
    for key in sorted(attr["accounts"]):
        receipt=attr["evidence"][key]
        p=repo/"RESULTS"/ATTR/"EVIDENCE"/receipt["file"]
        items=pinned_json(p,receipt)
        check([r["day"] for r in items]==dates,"bounded exact date alignment")
        groups[key+"/close-held"]={r["day"]:set(r["holdings"]) for r in items}
        groups[key+"/positive-buy"]={r["day"]:{t[0] for t in r["orders"] if t[1]=="BUY" and t[9]>0} for r in items}
        carry=[r for r in items if r["required_carry"]]
        positive=[r for r in carry if decimal(r["g_cap"])>0]
        check(all(decimal(r["sizing"].get("BUY_gross",0))==0 for r in positive),f"positive G buy in carry: {key}")
        residual=defaultdict(list)
        for r in carry:
            for o in r["required_carry"]:
                if o["code"] in ("3219","5205"):
                    residual[o["code"]].append(o)
        details={}
        for code,j in residual.items():
            details[code]=dict(rows=len(j),first=j[0]["day"],last=j[-1]["day"],first_filled=next((r["day"] for r in j if r["filled"]),None),
                               filled_shares=sum(r["filled"] for r in j),ending_residual=j[-1]["remaining"],
                               tail_rows=sum(r["day"]>"2025-06-11" for r in j))
        mismatches=[r["day"] for r in items[1:] if not close(r["g_cap"],base[r["day"]]["G_cap"])]
        summary=attr["accounts"][key]["full"]
        bounded_close_ordinary=sum((decimal(r["exposure"])-decimal(r["stock_claim"])/decimal(r["nav"])
                                    for r in items),ZERO)/len(items)
        reports[key]=dict(carry_days=len(carry),positive_g_carry_days=len(positive),positive_g_carry_buy_gross=0,
             first_carry=carry[0]["day"],first_positive_g_carry=positive[0]["day"],
             g_cap_compared_dates_excluding_seed=len(items)-1,g_cap_mismatch_dates=mismatches,
             bounded_stock_plus_stock_claims_close_mean=summary["mean_exposure"],
             bounded_ordinary_stock_close_mean=bounded_close_ordinary,mean_preopen_power=summary["mean_preopen_power"],
             mean_reserved=summary["mean_reserved"],mean_unreserved=summary["mean_unreserved_power"],
             funding_clip_intents=summary["funding_clip_intents"], mean_bank=summary["mean_bank"],
             required_by_code=details,tail=attr["accounts"][key]["tail_witness"],
             first_positive_buy=next(r["day"] for r in items if r["counts"]["filled_buy_codes"]>0),
             first_close_holdings=items[0]["holdings"],account_nav_bridge=summary["bridge"])
    funnel=attr["evidence"]["source"]
    decisions=pinned_json(repo/"RESULTS"/ATTR/"EVIDENCE"/funnel["file"],funnel)
    coverage=[]
    for r in decisions:
        if r["selected"] is not None:
            groups.setdefault("bounded-selected/"+r["version"],{})[r["signal"]]=set(r["selected"])
        coverage.append(dict(day=r["day"],signal=r["signal"],version=r["version"],state=r["source_state"],
            selected_codes=None if r["selected"] is None else len(r["selected"]),
            ranking_rows=None if r["ranked_code_tier_rows"] is None else len(r["ranked_code_tier_rows"])))
    return dict(legacy_funding_shadow=t2, bounded=reports,
           legacy_35_ordinary_stock_close_mean=sum(decimal(base[d]["stock_fraction"]) for d in dates)/len(dates),
           legacy_35_open_stock_mean=sum(decimal(base[d]["open_stock_fraction"]) for d in dates)/len(dates),
           legacy_native_candidate_tape="UNKNOWN; realized actions and accepted metadata cannot provide denominator"), groups,coverage


def retained_rank_overlap(repo, out):
    """Compare observed retained admission flags to bounded selection, never infer native intent."""
    import pandas as pd

    results=repo/"RESULTS"
    formal=read(results/OVERALL/"EVIDENCE/formal-control-coverage.json")
    attr=read(results/ATTR/"EVIDENCE/attribution-summary.json")
    receipt=attr["evidence"]["source"]
    funnel=pinned_json(results/ATTR/"EVIDENCE"/receipt["file"],receipt)
    source={r["signal"]:r for r in funnel if r["version"]=="retained" and r["signal"] is not None}
    data=[]
    first=None
    annual=defaultdict(Counter)
    for year, pin in sorted(formal["annual"].items()):
        if int(year) < 2018:
            continue
        path=repo/pin["source"]
        check(digest(path)==pin["sha256"],f"native retained book {year}")
        frame=pd.read_csv(path,usecols=["date","code","main_entry_eligible"],dtype={"code":str,"date":str})
        check(len(frame)==pin["rows"] and int(frame.main_entry_eligible.sum())==pin["native_main_entry_eligible"],
              f"native retained inventory {year}")
        for date, rows in frame.groupby("date",sort=True):
            native=set(rows.loc[rows.main_entry_eligible,"code"])
            r=source.get(date)
            bounded=set(r["selected"]) if r and r["selected"] is not None else None
            record=dict(signal_close=date,native_retained_rows=len(rows),
                        native_retained_flagged_codes=sorted(native),
                        bounded_selected_codes=None if bounded is None else sorted(bounded),
                        common_flagged_codes=None if bounded is None else sorted(native & bounded),
                        bounded_state=r["source_state"] if r else "NO_NEXT_IN_WINDOW_PREOPEN")
            data.append(record)
            annual[year].update(native_retained_book_days=1,native_retained_book_rows=len(rows),
                                native_flagged_code_days_all=len(native))
            if bounded is not None:
                annual[year].update(paired_evaluated_days=1,native_flagged_code_days_paired=len(native),
                                    bounded_selected_code_days=len(bounded),intersection_code_days=len(native&bounded),
                                    identity_difference_days=int(native!=bounded))
                if first is None and native!=bounded:
                    first=record
            else:
                annual[year]["bounded_unassessed_or_out_of_window_days"]+=1
    write(out/"retained-selection-overlap.json",dict(annual=annual,first_difference=first,days=data,
        scope="Native-retained main-entry flag compared to bounded selected code, on the same close. The layers are not identical and a retained zero does not prove native historical zero. Complete emitted, rejected and suppressed native intent remains UNKNOWN."))
    print("Verified retained and bounded decision-source overlap",len(data),"closes")


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path.cwd())
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--selection-only",action="store_true")
    args=p.parse_args()
    repo=args.repo.resolve()
    out=args.out.resolve()
    check(out.is_relative_to(repo/"DATA/local"),"local output required")
    out.mkdir(exist_ok=True,parents=True)
    def evidence(task,file):
        return f"RESULTS/{task}/EVIDENCE/{file}"
    check(digest(repo/evidence(TASK,"preregistered-crosswalk.json"))==REG,"preregistration drift")
    if args.selection_only:
        retained_rank_overlap(repo,out)
        return
    old=read(repo/evidence(LEGACY,"dynamic-replay-summary.json"))
    local=repo/"DATA/local/job5-v5-35bps-dynamic-replay"
    raw=checked(local/"legacy-replay.json",old["output_sha256"]["legacy-replay.json"])
    shadow=checked(local/"t2-settlement-shadow.json",old["output_sha256"]["t2-settlement-shadow.json"])
    overall=read(repo/evidence(OVERALL,"coverage-matrix.json"))
    receipt=read(repo/evidence(OVERALL,"continuation-receipt.json"))
    for name,sha in receipt["ledger_sha256"].items():
        check(digest(repo/receipt["out"]/(name+".json"))==sha, f"derivative extension {name}")
    attr=read(repo/evidence(ATTR,"attribution-summary.json"))
    identities, overlap, dates=stage_windows(repo,evidence,old,raw,overall)
    obs, groups, coverage=observed(repo,raw,shadow,old,attr,dates)
    write(out/"identity-crosswalk.json",dict(rows=identities,legacy_overlap=overlap,
         exponent="CAGR = (end NAV/start NAV)^(1/N)-1 for N=9 or 8 nominal calendar years",
         ordinary_native_replay_2018_fresh_cash="UNKNOWN", benchmark="UNKNOWN for executable paired control"))
    with (out/"identity-crosswalk.csv").open("w",encoding="utf8",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(identities[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(identities)
    write(out/"observed-path-audit.json",dict(observations=obs,controlled_legacy_cost={
        "archive_parity":old["10_bps_parity"],"legacy_10":old["10_bps_archived"]["terminal_wealth"],
        "legacy_35":old["35_bps_legacy_dynamic"]["terminal_wealth"],"effects":old["path_difference"],
        "positions":old["positions_from_fills"],"interpretation":"Isolates friction input within legacy assumptions, including downstream state; not executable."}))
    manifest=receipt["market"]
    market=checked(repo/manifest["path"],manifest["sha256"])
    summary,days=venue_count(repo,market,dates,groups)
    write(out/"venue-coverage.json",dict(aggregate=summary,source_sha256=manifest["sha256"],
          rule="Only positive dated rows from both exchange tapes, 1051 dates. Unmapped includes absent from both; cannot infer eligibility or route. Earlier dates are uncovered by this comparison."))
    write(out/"daily-source-coverage.json",dict(bounded_decision_funnel=coverage,venue_counts=days))
    print(f"Reconciled {len(identities)} rows, {len(dates)} common dates, {len(days)} venue coverage rows")


if __name__=="__main__":
    main()
