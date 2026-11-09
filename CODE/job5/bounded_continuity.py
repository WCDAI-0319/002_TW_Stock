"""Continue both bounded funding pairs from their own verified checkpoint."""
from argparse import ArgumentParser
from copy import deepcopy
from itertools import chain
from pathlib import Path

from CODE.job5.bounded_checkpoint import PAIR_END, load_journals, recover
from CODE.job5.bounded_execution import ContinuityBook
from CODE.job5.bounded_market import ROOT, cash_and_stock, precision_quotes, read_market
from CODE.job5.bounded_source_repair import MISSING, repaired_ranking
from CODE.job5.causal_industry_extension import close_input
from CODE.job5.causal_industry_audit import matched_summary
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_replay import ARMS, MODELS, QUOTES
from CODE.job5.replay_v5_preopen_35bps import (
    DEFINITION, IDENTITY, SPEC, ExecutionPolicy, calendars, frames, markdown_contract, read, write,
)
from CODE.job5.v5_preopen_execution import InputGap
from CODE.research.job4_capital_auction import AuctionInfeasible


def execution_inputs(raw_root,old,runtime):
    branches, ready = repaired_ranking(runtime,raw_root)
    winners = {name:{day:dict(zip(d.code,d.tier,strict=True)) for day,d in result[1].groupby("date")}
               for name,result in branches.items()}
    old_sha = read(old/"causal-source.json")["candidate_sha256"]
    repaired_sha = read(runtime/"causal-source.json")["candidate_sha256"]
    return winners,ready,old_sha,repaired_sha


def context():
    cell, = [row["cell"] for row in read(ROOT/DEFINITION)["protocol"]["cases"]
             if row["cost_bps"] == 10 and row["cell"]["identity"] == IDENTITY]
    policy = ExecutionPolicy.from_spec(markdown_contract(ROOT/SPEC, "project-governance"), "JOB5")
    dates, settle = calendars(ROOT)
    bindings = {}
    for year in range(2018, 2026):
        p = f"DATA/derived/job4_capital_rotation_20261002/book_{year}.csv.gz"
        bindings[year] = p, digest(ROOT/p)
    return cell, policy, dates, settle, bindings


def prepare_pair(pair, signal_frame, day, signal, chosen, source_sha, route, joint):
    frozen = {}
    lengths = {key: (len(book.intent_changes),len(book.elections)) for key,book in pair.items()}
    before = {key: (book.bank, deepcopy(book.options),book.required.copy()) for key,book in pair.items()}
    failed_case = None
    try:
        for key, book in pair.items():
            failed_case = "/".join(key)
            book.validate_day(day, signal_frame, joint)
            frozen[key] = book.prepare(signal_frame, day, signal, chosen, source_sha, route)
    except (InputGap, AuctionInfeasible) as exc:
        for key, book in pair.items():
            intents,elections = lengths[key]
            del book.intent_changes[intents:]
            del book.elections[elections:]
            book.bank,book.options,book.required = before[key]
        return {}, {"day": day, "signal": signal, "reason": str(exc), "case": failed_case}
    return frozen, None


def market_coverage(dates,winners,source_days,events,known,actual,checked,incidence,cash,joint):
    report = {}
    for year in range(2018,2026):
        years = str(year)
        active = [(s,d) for s,d in zip(dates,dates[1:]) if d.startswith(years)]
        event_rows = sum(len(events[d]) for _,d in active)
        potential = [{"day":d,"incident":sorted(set(winners.get(s,{})) & events[d].keys()),
                      "restricted":sorted(set(winners.get(s,{})) & (known[d] | actual[d])),
                      "unadmitted_incident":sorted((set(winners.get(s,{})) & events[d].keys())-
                                                   (cash[d].keys() | joint[d].keys()))}
                     for s,d in active if s in source_days]
        report[years] = dict(scheduled=len(active),
            official_route_days=sum((d,"TWSE") in checked and (d,"TPEx") in checked for _,d in active),
            evaluated_close_days=sum(d.startswith(years) for d in source_days),
            event_venues=sorted(incidence[years]), event_rows=event_rows,
            admitted_cash_rows=sum(len(cash[d]) for _,d in active),
            admitted_joint_rows=sum(len(joint[d]) for _,d in active),
            candidate_event_rows=sum(len(x["incident"]) for x in potential),
            candidate_restricted_rows=sum(len(x["restricted"]) for x in potential),
            candidate_unadmitted_event_rows=sum(len(x["unadmitted_incident"]) for x in potential),
            candidate_source_witnesses=[x for x in potential if any(x[k] for k in ("incident","restricted"))])
    return report


def advance_session(books,stopped,day,signal,current,market,winners,source_days,source_sha,route,right):
    known,actual,events,checked_routes = route
    cash,joint = right
    active = [mode for mode in MODELS if mode not in stopped and day > PAIR_END[mode]]
    if not active:
        return
    check(current.source_cutoff.eq("DATE_CLOSE").all() and
          current.earliest_executable_date.eq(market.date.iloc[0]).all(),"fixed preopen clock")
    if signal not in source_days or not all((day,v) in checked_routes for v in ("TWSE","TPEx")):
        reason = "SOURCE_EVALUATION_GAP" if signal not in source_days else "ROUTE_TABLE_MISSING"
        for mode in active:
            stopped[mode] = dict(day=day,signal=signal,reason=reason)
        return
    chosen = winners.get(signal,{})
    try:
        signal_frame = close_input(current,chosen)
    except InputGap as exc:
        for mode in active:
            stopped[mode] = dict(day=day,signal=signal,reason=str(exc))
        return
    quotes = precision_quotes(day,market.set_index("code")[QUOTES].to_dict("index"))
    supported = cash[day].keys() | joint[day].keys()
    for mode in active:
        pair = {key:books[key] for key in books if key[1]==mode}
        unresolved = {"/".join(key):{c:n for c,n in book.shares().items()
                      if c in events[day] and c not in supported} for key,book in pair.items()}
        if any(unresolved.values()):
            symbols = set().union(*(r.keys() for r in unresolved.values()))
            stopped[mode] = dict(day=day,signal=signal,reason="HELD_RIGHTS_NOT_ADMITTED",
                                 holdings=unresolved,source={c:events[day][c] for c in sorted(symbols)})
            continue
        frozen,stop = prepare_pair(pair,signal_frame,day,signal,chosen,source_sha,known[day],joint[day])
        if stop:
            stopped[mode] = stop
            continue
        for key,book in pair.items():
            book.finish_session(frozen[key],market,quotes,set(events[day]),list(cash[day].values()),joint[day],actual[day])


def save_scenario(runtime,name,books,stopped,saved,recovered,coverage,source_sha,repaired_sha,fork_signal):
    last = {m:books[ARMS[0],m].daily[-1]["date"] if books[ARMS[0],m].daily else PAIR_END[m] for m in MODELS}
    out = {}
    for key,book in books.items():
        label = "/".join(key)
        path = runtime/("continuity-"+name+"-"+"-".join(key)+".json")
        archived = saved[key]
        daily = archived["daily"]+book.daily
        tickets = archived["tickets"]+book.tickets
        result = {"daily":book.daily,"tickets":book.tickets,"settlements":book.settlements,
                  "rights":book.rights,"deliveries":book.deliveries,"held_clock":book.held_journal,
                  "residuals":book.residuals,"intent_changes":book.intent_changes,"elections":book.elections,
                  "pending":book.pending,"checkpoint":book.checkpoint()}
        out[label] = {"ledger":path.name,"sha256":write(path,result),"extension_sessions":len(book.daily),
                      "common":matched_summary(daily,tickets,min(last.values())),
                      "within_mode":matched_summary(daily,tickets,last[key[1]])}
    report = {"last_by_mode":last,"boundary":stopped,"annual_coverage":coverage,"accounts":out,
              "restored_checkpoints":recovered,"first":"2018-01-02","last_expected":"2025-12-31",
              "uses_2026_outcomes":False,"branch":name,"prior_candidate_sha256":source_sha,
              "repaired_candidate_sha256":repaired_sha,"threshold_fork_signal":fork_signal}
    write(runtime/f"continuity-{name}-summary.json",report)
    print(name,last,stopped,flush=True)


def run(runtime,old,overall,raw_root,branch):
    cell,policy,dates,settle,bindings = context()
    winners,source_days,source_sha,repaired_sha = execution_inputs(raw_root,old,runtime)
    known,actual,events,checked_routes,incidence = read_market(runtime,old,overall,dates)
    cash,joint = cash_and_stock(runtime,old,overall,events)
    _,saved = load_journals()
    stream = frames(ROOT,dates,first_index=dates.index("2018-01-02"))
    checkpoint_frames = {}
    for day,market in stream:
        checkpoint_frames[day] = market
        if day == max(PAIR_END.values()):
            break
    main = branch if branch!="both" else "retained"
    books = {key:ContinuityBook(key[1],key[0],cell,bindings,settle,policy) for key in saved}
    recovered = {}
    for key,book in books.items():
        receipt = recover(book,saved[key],checkpoint_frames,winners[main],source_sha)
        label = "/".join(key)
        recovered[label] = receipt
        print("recovered",label,receipt["close"],receipt["nav"],flush=True)
    scenarios = {main:(books,{})}
    fork_signal = None
    if branch == "both":
        a,b = winners["retained"],winners["recovery_anchor"]
        fork_signal = min(d for d in a.keys() | b.keys() if a.get(d,{}) != b.get(d,{}))
        check(fork_signal.startswith("2025"),"threshold variants differ before fixed date")
    previous = None
    route,right = (known,actual,events,checked_routes),(cash,joint)
    for day,market in chain(checkpoint_frames.items(),stream):
        current,previous = previous,market
        if day<=min(PAIR_END.values()):
            continue
        signal = current["date"].iloc[0].date().isoformat()
        if signal == fork_signal and len(scenarios[main][1])<len(MODELS):
            scenarios["recovery_anchor"] = deepcopy(scenarios[main])
        decision_sha = repaired_sha if signal>=min(MISSING.values()) else source_sha
        for name,(accounts,stopped) in scenarios.items():
            advance_session(accounts,stopped,day,signal,current,market,winners[name],source_days,decision_sha,route,right)
        if all(len(stopped)==len(MODELS) for _,stopped in scenarios.values()):
            break
    for name,(accounts,stopped) in scenarios.items():
        coverage = market_coverage(dates,winners[name],source_days,events,known,actual,checked_routes,incidence,cash,joint)
        save_scenario(runtime,name,accounts,stopped,saved,recovered,coverage,source_sha,repaired_sha,
                      fork_signal if len(scenarios)>1 else None)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--raw-root", type=Path, required=True)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--old-runtime", type=Path, required=True)
    p.add_argument("--overall-runtime", type=Path, required=True)
    p.add_argument("--branch", default="both", choices=("both", "retained", "recovery_anchor"))
    args = p.parse_args()
    check(args.runtime.resolve().is_relative_to(ROOT/"DATA/local"), "runtime outside DATA/local")
    run(args.runtime, args.old_runtime, args.overall_runtime, args.raw_root, args.branch)


if __name__ == "__main__":
    main()
