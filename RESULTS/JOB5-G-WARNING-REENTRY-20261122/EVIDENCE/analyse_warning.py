"""Reconcile new native accounts and attribute every G risk and recovery episode."""
import csv
import gzip
from itertools import groupby
from math import expm1, fsum, log
from shutil import copyfile
from statistics import mean

from replay_warning import (
    BASE, CANDIDATE, END, LOCAL, OUTPUT, ROOT, RULE, SPLIT, STATIC, calendars,
    digest, original_inputs, parent, read, recovery, write, zipped,
)
from CODE.job5.high_win_exit_gate import account_detail
from CODE.research.job4_rotation_metrics import _benchmark


def drawdown(ledger, lo, hi):
    peak, trough, high = lo, lo, lo
    worst = 0.0
    for i in range(lo + 1, hi + 1):
        if ledger[i]["nav"] > ledger[high]["nav"]:
            high = i
        depth = ledger[i]["nav"] / ledger[high]["nav"] - 1
        if depth < worst:
            worst, peak, trough = depth, high, i
    recovery_day = next((row["date"] for row in ledger[trough + 1:] if row["nav"] >= ledger[peak]["nav"]), None)
    return dict(mdd=worst, peak=ledger[peak]["date"], trough=ledger[trough]["date"],
                recovery_by_archive_end=recovery_day if worst else None)


def pair_day(candidate, comparator, day):
    new, old = candidate[day], comparator[day]
    old_net = old["nav"] / comparator[day - 1]["nav"]
    new_net = new["nav"] / candidate[day - 1]["nav"]
    old_gross = (old["nav"] + old["fees"]) / comparator[day - 1]["nav"]
    new_gross = (new["nav"] + new["fees"]) / candidate[day - 1]["nav"]
    gross_diff = log(new_gross / old_gross)
    fees = log(new_net / old_net) - gross_diff
    avoided = max(0.0, gross_diff) if old_gross < 1 else 0.0
    missed = min(0.0, gross_diff) if old_gross > 1 else 0.0
    return dict(log_net=log(new_net / old_net), log_avoided=avoided, log_missed=missed,
                log_other=gross_diff-avoided-missed, log_fees=fees)


def pair_window(candidate, comparator, lo, hi):
    sample = [pair_day(candidate, comparator, day) for day in range(lo + 1, hi + 1)]
    fields = {key: fsum(row[key] for row in sample) for key in sample[0]}
    if abs(fields["log_net"] - sum(v for k, v in fields.items() if k != "log_net")) > 1e-10:
        raise ValueError("paired daily attribution mismatch")
    init = comparator[lo]["nav"]
    candidate_growth = candidate[hi]["nav"] / candidate[lo]["nav"]
    comparison_growth = comparator[hi]["nav"] / init
    if abs(log(candidate_growth / comparison_growth) - fields["log_net"]) > 1e-10:
        raise ValueError("paired wealth bridge mismatch")
    return dict(**fields, normalized_net_ntd=init * (candidate_growth - comparison_growth),
                net_relative_wealth=expm1(fields["log_net"]),
                normalized_fee_ntd=sum(row["fees"] for row in candidate[lo+1:hi+1]) *
                init/candidate[lo]["nav"] - sum(row["fees"] for row in comparator[lo+1:hi+1]))


def episodes(dates, records, candidate, base, static):
    result = []
    for active, group in groupby(range(1, len(dates)),
                                 key=lambda index: records[index-1]["factor"] < 1):
        if not active:
            continue
        run = list(group)
        first, last = run[0], run[-1]
        end = min(last + 1, len(dates) - 1)
        window = records[first - 1:end]
        confirmed = next((row for row in window if row["confirmation"]), None)
        leading = next((row for row in window if row["phase"] == "EARLY_WARNING"
                        and (confirmed is None or row["date"] < confirmed["date"])), None)
        earlier = next((row for row in window if row["factor"] < 1 and row["extra_sell_gross"] > 0), None)
        refill = [(row["decision"], row["date"], row["factor"], row["buy_gross"])
                  for i, row in enumerate(window, first) if i > 1
                  and row["factor"] > records[i-2]["factor"] and row["native_cap"] is not None]
        result.append(dict(
            event=len(result)+1, start_signal=window[0]["decision"], first_eligible_open=dates[first],
            first_overlay_sell_open=earlier["date"] if earlier else None,
            early_warning_signal=leading["decision"] if leading else None,
            early_warning_open=leading["date"] if leading else None,
            first_confirmed_signal=confirmed["decision"] if confirmed else None,
            first_confirmed_open=confirmed["date"] if confirmed else None,
            unconfirmed_warning=bool(leading and confirmed is None and end > last),
            last_active_open=dates[last], end_open=dates[end] if end > last else None,
            marked_through=dates[end], unfinished=end == last, planned_refill_opens=refill,
            first_refill_buy_open=next((entry[1] for entry in refill if entry[3] > 0), None),
            actual_overlay_sales_ntd=sum(row["extra_sell_gross"] for row in window),
            candidate_drawdown=drawdown(candidate, first-1, end),
            legacy_drawdown=drawdown(base, first-1, end),
            vs_legacy=pair_window(candidate, base, first-1, end),
            vs_static=pair_window(candidate, static, first-1, end),
            _begin=first, _end=end))
    return result


def sensitivity(candidate, others, dates, events, start):
    metrics = {}
    for label, control in others.items():
        total = pair_window(candidate, control, start, len(dates)-1)
        covered = [(e["event"], pair_window(candidate, control, max(start, e["_begin"]-1), e["_end"]))
                   for e in events if e["_end"] > start]
        worst = min(covered,key=lambda item: item[1]["log_net"])
        best = max(covered,key=lambda item: item[1]["log_net"])
        largest = max(covered,key=lambda item: abs(item[1]["log_net"]))
        included = fsum(x["log_net"] for _, x in covered)
        metrics[label] = dict(total=total, event_sums={k: fsum(r[k] for _,r in covered)
                                                      for k in ("log_net","log_avoided","log_missed","log_fees")},
                              outside_event_log_net=total["log_net"]-included,
                              event_wins=sum(x["log_net"] > 0 for _, x in covered),
                              event_losses=sum(x["log_net"] < 0 for _, x in covered),
                              largest_event=largest,
                              relative_without_largest=expm1(total["log_net"] - largest[1]["log_net"]),
                              relative_without_worst=expm1(total["log_net"] - worst[1]["log_net"]),
                              relative_without_best=expm1(total["log_net"] - best[1]["log_net"]),
                              worst_event=worst,best_event=best,paired_events=len(covered),
                              leave_one=[dict(event=n, log_net=x["log_net"],
                                              relative_wealth_without_event=expm1(total["log_net"]-x["log_net"]))
                                         for n,x in covered])
    return metrics


def main():
    dates, settlement = calendars(ROOT)
    maturity = dict(zip(settlement, settlement[2:]))
    paths, _ = original_inputs()
    book_paths = {a: LOCAL / a / "ledger.json.gz" for a in (CANDIDATE, STATIC)}
    books = {a: zipped(p) for a,p in book_paths.items()}
    reference = read(paths[0].parent / "comparison.json")["accounts"]
    controls = {a: zipped(path) for a,path in zip(BASE[:2], paths[:2], strict=True)}
    market_data = dict(positions=[dict(date=d, positions={}) for d in dates], rights=[])
    for book in books.values():
        for row, native in zip(market_data["positions"], book["positions"], strict=True):
            assert row["date"] == native["date"]
            row["positions"].update(native["positions"])
        market_data["rights"].extend(book["rights"])
    market = recovery.quotes(ROOT, market_data, dates)
    benchmark = _benchmark(ROOT, dates)
    with (LOCAL / "inference/g-signals.csv").open(encoding="utf-8", newline="") as file:
        g_signals = list(csv.DictReader(file))
    assert [row["decision"] for row in g_signals] == dates
    rebuilt = g_signals[:-1]
    schedules = {name:[row for row in book["policy_records"] if "phase" in row]
                 for name, book in books.items()}
    for native, source in zip(schedules[CANDIDATE], rebuilt, strict=True):
        assert native["decision"] == source["decision"] and native["phase"] == source["phase"]
        assert abs(native["candidate_factor"] - float(source["candidate_factor"])) < 1e-12
    stats = {}
    n = next(i for i,day in enumerate(dates) if day > SPLIT)
    expected = [row["g_cap"] for row in controls["risk_cap_only"]["ledger"]]
    for name, book in books.items():
        assert expected == [row["g_cap"] for row in book["ledger"]]
        for signal, day, row in zip(dates[:-1], dates[1:], schedules[name], strict=True):
            assert row["decision"] == signal and row["date"] == day
            assert 0 <= row["open_exposure"] <= row["effective_cap"] + 1e-9 <= row["original_cap"] + 2e-9
        lots, audit = recovery.trace(ROOT, book, dates, maturity, market)
        assert audit["audit"] == "PASS" and audit["cap_exceedance_at_open_days"] == 0
        assert audit["maximum_held_names"] <= 15
        stats[name] = account_detail(book, lots, benchmark, audit, dates)
        stats[name]["drawdown"] = dict(full=drawdown(book["ledger"],0,len(dates)-1),
                                      verification=drawdown(book["ledger"],n-1,len(dates)-1))
        stats[name]["dev_mean_exposure"] = mean(parent.exposure(row) for row in book["ledger"][:n])
        print("Reconciled", name, stats[name]["dev_mean_exposure"], flush=True)
    ledgers = {name: book["ledger"] for name, book in {**controls,**books}.items()}
    candidate = ledgers[CANDIDATE]
    events = episodes(dates, schedules[CANDIDATE], candidate,
                      ledgers["risk_cap_only"], ledgers[STATIC])
    comparisons = {k: v for k,v in ledgers.items() if k != CANDIDATE}
    sensitivities = {label:sensitivity(candidate, comparisons, dates, events, start)
                     for label,start in (("full",0),("verification",n-1))}
    for event in events:
        event.pop("_begin")
        event.pop("_end")
    exposure_delta = 100*(stats[STATIC]["dev_mean_exposure"]-stats[CANDIDATE]["dev_mean_exposure"])
    source_files = {}
    for label, path in book_paths.items():
        target = OUTPUT / f"{label}-ledger.json.gz"
        copyfile(path,target)
        source_files[target.name] = digest(target)
    csv_text = (LOCAL / "inference/g-signals.csv").read_bytes()
    with (OUTPUT / "historical-signals.csv.gz").open("wb") as out:
        with gzip.GzipFile(fileobj=out, filename="", mode="wb",mtime=0) as archive:
            archive.write(csv_text)
    source_files["historical-signals.csv.gz"] = digest(OUTPUT / "historical-signals.csv.gz")
    write(OUTPUT / "comparison.json", dict(
        source_files=source_files, native_signal_parity=len(rebuilt), dates=[dates[0],END], sessions=len(dates), accounts=stats,
        reused={a:{w:{k:reference[a][w][k] for k in ("path","episodes","mean_exposure_nav","fees_ntd")}
                    for w in ("full","verification")} for a in BASE[:2]},
        static_minus_dynamic_dev_pp=exposure_delta,
        dev_exposure_within_target=abs(exposure_delta)<=RULE["match_closing_exposure_tolerance_pp"],
        attribution=sensitivities, events=events))
    print("EVENTS",len(events),"EXPOSURE_MATCH_PP",exposure_delta,flush=True)


if __name__ == "__main__":
    main()
