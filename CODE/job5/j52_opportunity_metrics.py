"""Build paired J5.2 tables from pinned controls and completed candidate journals."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from pathlib import Path

from CODE.job5.bounded_checkpoint import PAIR_END
from CODE.job5.bounded_market import precision_quotes
from CODE.job5.full_window_attribution import archive_cases, group, pinned_json
from CODE.job5.isolated_source_gate import check
from CODE.job5.j51_factorial_summary import metrics
from CODE.job5.j51_robustness_metrics import details, money, mix
from CODE.job5.j52_opportunity_pool import MODES, ROOT, VERSIONS
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.replay_v5_preopen_35bps import calendars, frames, read, write

ZERO = D(0)
START = D(1000000)
ACCOUNTS = tuple(f"{arm}/{funding}" for arm in ("v5-rule", "held250-rule")
                 for funding in ("confirmed_preopen", "settled_cash"))


def observed_tape(records, dates):
    wanted, ordered = defaultdict(set), defaultdict(set)
    for record in records.values():
        prior = {}
        for r in record["daily"]:
            wanted[r["date"]].update(prior.keys() | r["holdings"].keys())
            prior = r["holdings"]
        for t in record["tickets"]:
            if t["status"] != "DEFERRED" and t["reason"] in {"FILLED", "VOLUME_CAP"}:
                ordered[t["date"]].add(t["symbol"])
            if t["filled"]:
                wanted[t["date"]].add(t["symbol"])
    all_dates, _ = calendars(ROOT)
    marks, volumes, current = {}, {}, {}
    for day, frame in frames(ROOT, all_dates, first_index=all_dates.index(dates[0])):
        daily_volumes = {}
        for code, close, volume in zip(frame.code, frame.close, frame.volume, strict=True):
            if close > 0:
                current[code] = D(str(close))
            if code in ordered[day] and volume > 0:
                daily_volumes[code] = D(str(volume))
        marks[day] = {code: current[code] for code in wanted[day]}
        volumes[day] = daily_volumes
    return marks, volumes


def fixed_ticket_capacity(record, dates, volumes, funding):
    """Vary capacity on already route-and-price-eligible fixed submissions only."""
    days = set(dates)
    orders = group((t for t in record["tickets"] if t["date"] in days
                    and t["status"] != "DEFERRED" and t["reason"] in {"FILLED", "VOLUME_CAP"}), "date")
    outcomes = defaultdict(Counter)
    unsupported = Counter()
    for day, rows in orders.items():
        quotes = {code: {"volume": volume} for code, volume in volumes[day].items()}
        if day > PAIR_END[funding]:
            quotes = precision_quotes(day, quotes)
        for cap in (D(".005"), D(".01"), D(".02")):
            used = Counter()
            counts = Counter()
            for t in rows:
                code = t["symbol"]
                if code not in quotes:
                    unsupported[day] += int(cap == D(".01"))
                    continue
                raw_volume = D(str(quotes[code]["volume"]))
                available = max(0,int(raw_volume * cap)-used[code])
                if t["lot"] == "ROUND":
                    available = available//1000*1000
                qty = min(t["shares"],available)
                if cap == D(".01"):
                    check(qty == t["filled"], f"fixed-ticket 1% capacity parity {day}/{code}")
                used[code] += qty
                side = t["side"]
                counts[f"{side}_submitted"] += 1
                counts[f"{side}_full"] += int(qty == t["shares"])
                counts[f"{side}_positive"] += int(qty > 0)
                counts[f"{side}_shares"] += qty
            outcomes[str(cap)].update(counts)
    return dict(capacity=outcomes, missing_quote_rows=unsupported,
                scope="Fixed archived price and route-eligible tickets. Does not recompute holding cap, funding, orders or later portfolio state. No alternate P&L.",
                fixed_price_path="Board open and odd close are path-order invariant under the same fixed price/limit/adverse-lock rules; alternative intraday fill timing UNKNOWN.")


def contribution_by_day(record, marks):
    """Reconcile cash and marked contributions with a separately shown claims line."""
    orders = group(record["tickets"], "date")
    deliveries = group(record["deliveries"], "day")
    elections = group(record["elections"], "day")
    rights = group((r for r in record["rights"] if r["kind"] == "EX_DATE_RECEIVABLE"), "date")
    prior = {"nav":START,"holdings":{}}
    results = {}
    for row in record["daily"]:
        day = row["date"]
        tape = marks[day]
        gains = defaultdict(lambda: ZERO)
        for code, qty in prior["holdings"].items():
            gains[code] += qty * (tape[code] - marks[prior["date"]][code])
        for t in orders[day]:
            if t["filled"]:
                signed = t["filled"] * (1 if t["side"] == "BUY" else -1)
                gains[t["symbol"]] += signed*(tape[t["symbol"]] - money(t, "price")) - money(t, "fees")
        for d in deliveries[day]:
            if d["kind"] == "RELEASE_AFTER_CLOSE":
                gains[d["code"]] += d["whole"] * tape[d["code"]]
        for r in elections[day]:
            if r["result"] == "ELECT":
                gains[r["code"]] -= money(r, "cost")
        for r in rights[day]:
            gains[r["symbol"]] += money(r, "amount")
        claim = sum((money(row,k)-money(prior,k)
                     for k in ("nonspendable_stock_claim","nonspendable_fraction_claim")), ZERO)
        exact(sum(gains.values(),ZERO)+claim, money(row,"nav")-money(prior,"nav"), f"{day} named P&L and claims")
        weights = {c:tape[c]*n for c,n in row["holdings"].items()}
        hhi = mix(weights)["hhi"]
        results[day] = (gains, claim, 1/hhi if hhi else ZERO)
        prior = row
    return results


def top(values):
    return sorted(values.items(), key=lambda r: (-r[1], r[0]))


def period_risk(record, marks, dates, pnl):
    detail = details(record, marks, dates)
    count = len(dates)
    by_code = defaultdict(lambda: ZERO)
    unallocated, effective = ZERO, ZERO
    for day in dates:
        values, claims, names = pnl[day]
        for code, value in values.items():
            by_code[code] += value
        unallocated += claims
        effective += names
    concentration = detail["concentration"]
    average = concentration["all_day_average"]
    leading = top(by_code)
    return dict(defense={k:v for k,v in detail["defense"].items() if k!="causal_pending_by_lot"},
                concentration=dict(mean_effective_holdings_all_days=effective/count,
                    mean_effective_holdings_invested=effective/max(concentration["holding_days"],1),
                    mean_hhi=average.get("hhi",ZERO), top1_share=average.get("top1",ZERO),
                    top3_share=average.get("top3",ZERO), top1_nav=average.get("top1_nav",ZERO),
                    top3_nav=average.get("top3_nav",ZERO), by_code=concentration["by_code"]),
                tickets=detail["ticket_constraints"], gross_by_side=concentration["gross_by_side"],
                pnl=dict(by_code=by_code, unmatched_stock_and_fraction_claim=unallocated,
                         top1=leading[:1], top3=leading[:3]))


def accounting_dependence(challenger, base, delta):
    a = challenger["pnl"]["by_code"]
    b = base["pnl"]["by_code"]
    differences = {c:a.get(c,ZERO)-b.get(c,ZERO) for c in a.keys()|b.keys()}
    ordered = top(differences)
    leaders = [row for row in ordered if row[1] > ZERO][:3]
    return dict(top1_positive_named_pnl_difference=leaders[:1], top3_positive_named_pnl_difference=leaders,
                top3_absolute_named_pnl_difference=sorted(differences.items(), key=lambda x:(-abs(x[1]),x[0]))[:3],
                original_nav_difference=delta,
                subtract_largest_positive_named_difference_from_delta=delta-(leaders[0][1] if leaders else ZERO),
                scope="Arithmetic removal from observed accounting contribution, not an exclusion replay")


def decision_summary(ledger):
    decisions = ledger.get("decisions", [])
    states = Counter()
    annual = defaultdict(Counter)
    outcomes = defaultdict(Counter)
    for r in decisions:
        state = r["state"]
        states[state] += 1
        annual[r["day"][:4]][state] += 1
        outcome = "fill_difference" if r["fill_diff"] else "ticket_difference_only" if r["order_diff"] else "same_ticket"
        outcomes[state][outcome] += 1
    liquidity = [r for r in decisions if "prior_capacity_shares" in r and r["quality_edge"] > .007]
    capacity_diag = {}
    for divisor in (200,100,50):
        rate = D(1)/divisor
        capacity_diag[str(rate)] = sum(any(q > int(rate*D(str(v))) for q,v in
            zip(r["shares_required"],(r["seller_prior_shares"],r["buyer_prior_shares"]),strict=True)) for r in liquidity)
    return dict(states=states, annual=annual, outcomes=outcomes,
                first_pair=next((r for r in decisions if "quality_edge" in r),None),
                first_target=next((r for r in decisions if r["target_changed"]),None),
                first_ticket=next((r for r in decisions if r["order_diff"]),None),
                first_fill=next((r for r in decisions if r["fill_diff"]),None),
                liquidity_eligible_pairs=len(liquidity), same_state_liquidity_threshold_diagnostic=capacity_diag,
                liquidity_diagnostic_scope="Prior volume in already observed decisions, not an alternate replay",
                risk_only=sum(r["state"]=="RISK_ONLY" for r in decisions))


def paired_study(source, out):
    base, _, _, _ = archive_cases()
    records, receipts = {}, {}
    for account in ACCOUNTS:
        folder = source/account.replace("/","-")
        ref = read(folder/"receipts.json")
        for version in VERSIONS:
            prefix = account+"/"+version
            records[prefix+"/00"] = base[account]
            for mode in MODES:
                entry = ref.get(version+"/"+mode)
                check(entry is not None and entry["attempted_through"]=="2025-12-31",f"incomplete run receipt {prefix}/{mode}")
                item = entry["artifact"]
                label = prefix+"/"+mode
                records[label] = pinned_json(folder/item["file"], item)
                receipts[label] = entry
    dates = [r["date"] for r in base[ACCOUNTS[0]]["daily"]]
    check(len(dates)==1948,"matched TPEx dates")
    _, settle = calendars(ROOT)
    audit = {}
    for label, record in records.items():
        ds = [r["date"] for r in record["daily"]]
        check(ds==dates[:len(ds)],f"common date alignment {label}")
        due = {d:settle[bisect_right(settle,d)+1] for d in ds[1:]}
        for r in record["daily"][1:]:
            check(r["due"]==due[r["date"]],f"T+2 day {label}")
        for t in record["tickets"]:
            if t["filled"]:
                check(t["due"]==due[t["date"]],f"T+2 executed ticket {label}")
        audit[label] = dict(days=len(ds),through=ds[-1],tplus2_verified=True,
                            native_record_reused=label.endswith("/00"), boundary=record.get("boundary"))
    marks, volume = observed_tape(records,dates)
    pnl = {k:contribution_by_day(record,marks) for k,record in records.items()}
    report = {}
    with (out/"matched-big-table.csv").open("w",encoding="utf8",newline="") as handle:
        table = csv.writer(handle,lineterminator="\n")
        table.writerow(("account","threshold","variant","period","sessions","through","complete",
                        "nav_twd","return_fraction","mdd_fraction","fee_twd","g_excess_days",
                        "g_max_excess_pp","g_max_excess_twd","g_excess_pp_days","g_excess_twd_days",
                        "g_longest_run","effective_holdings","top1_stock","top3_stock","nav_delta_vs_00_twd"))
        for account in ACCOUNTS:
            for version in VERSIONS:
                prefix=account+"/"+version
                keys={mode:prefix+"/"+mode for mode in ("00",*MODES)}
                through=min(len(records[k]["daily"]) for k in keys.values())
                windows=defaultdict(list)
                for d in dates[:through]:
                    windows[d[:4]].append(d)
                windows["common"]=dates[:through]
                results={}
                for period, ds in windows.items():
                    start=dates.index(ds[0])
                    full=len(ds)==(len(dates) if period=="common" else sum(d.startswith(period) for d in dates))
                    by_mode={}
                    for mode,label in keys.items():
                        record=records[label]
                        daily=record["daily"]
                        value=metrics(daily[start:start+len(ds)],record["tickets"],ds,
                                      money(daily[start-1],"nav") if start else START)
                        risk=period_risk(record,marks,ds,pnl[label])
                        g,con=risk["defense"],risk["concentration"]
                        delta=value["nav"]-(by_mode["00"]["performance"]["nav"] if mode!="00" else value["nav"])
                        if mode!="00":
                            risk["observed_contribution_dependence"]=accounting_dependence(risk,by_mode["00"],delta)
                        by_mode[mode]=dict(performance=value,**risk)
                        table.writerow((account,version,mode,period,len(ds),ds[-1],full,value["nav"],value["return_"],
                                        value["mdd"],value["fees"],g["excess_days"],g["max_excess_pp"],g["max_excess_twd"],
                                        g["excess_pp_days"],g["excess_twd_days"],g["longest_run_sessions"],
                                        con["mean_effective_holdings_invested"],con["top1_share"],con["top3_share"],delta))
                    results[period]=dict(complete=full,variants=by_mode)
                dependence={}
                for mode in MODES:
                    years={y:r["variants"][mode]["performance"]["log_wealth"]-
                           r["variants"]["00"]["performance"]["log_wealth"] for y,r in results.items() if y.isdecimal()}
                    common=results["common"]["variants"]
                    total=common[mode]["performance"]["log_wealth"]-common["00"]["performance"]["log_wealth"]
                    check(abs(total-sum(years.values()))<1e-10,"annual log telescoping")
                    dependence[mode]=dict(annual_log_advantage=years,wins=sum(v>1e-12 for v in years.values()),
                                          strongest_year=max(years,key=years.get),
                                          log_advantage_without_strongest_year=total-max(years.values()))
                report[prefix]=dict(windows=results,full_window="EVALUATED" if through==1948 else "UNKNOWN",
                                    annual_dependence=dependence,
                                    fixed_ticket_capacity={m:fixed_ticket_capacity(records[k],dates[:through],
                                       volume,account.split("/")[1]) for m,k in keys.items()})
    write(out/"matched-metrics.json",dict(strata=report,audit=audit,
          decisions={k:decision_summary(records[k]) for k in receipts},
          benchmark="UNKNOWN", formal_same_chain="UNKNOWN"))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--runs",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    check(a.out.resolve().is_relative_to(ROOT/"DATA/local"),"local output required")
    a.out.mkdir(exist_ok=True,parents=True)
    paired_study(a.runs,a.out)
