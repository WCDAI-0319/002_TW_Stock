"""Reconcile archived and stress pairs on supported common sessions."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from pathlib import Path

from CODE.job5.full_window_attribution import pinned_json
from CODE.job5.isolated_source_gate import check
from CODE.job5.j52_contributor_metrics import arm_metrics, divergence, inspect_record
from CODE.job5.j52_dynamic_capacity import ARMS, END, FUNDING, LOCAL, ROOT, VERSIONS, archived
from CODE.job5.j52_opportunity_metrics import contribution_by_day, observed_tape
from CODE.job5.replay_v5_preopen_35bps import calendars, read, write

TRACK = ("daily", "tickets", "settlements", "rights", "deliveries", "held_clock",
         "residuals", "intent_changes", "elections", "outage", "boundary")


def effects(a, b):
    result = {}
    for group, fields in (
        ("performance", ("return_", "nav", "mdd", "log_wealth", "turnover", "fees")),
        ("defense", ("excess_days", "max_excess_pp", "excess_pp_days", "excess_twd_days",
                     "longest_run_sessions", "residual_name_days", "causal_exit_lot_days")),
    ):
        result.update({k: b[group][k] - a[group][k] for k in fields})
    return result


def ticket_counts(record, dates):
    values = Counter()
    for row in record["tickets"]:
        if dates[0] <= row["date"] <= dates[-1]:
            status = row["status"]
            values[status] += 1
            if row["reason"] == "VOLUME_CAP":
                values["CAPACITY_" + status] += 1
    return dict(values)


def run(source, out):
    control = {f: archived(f) for f in FUNDING}
    calendar = [r["date"] for r in control[FUNDING[0]][VERSIONS[0], "00"]["daily"]]
    check(len(calendar) == 1948 and calendar[-1] == END, "full archived calendar")
    _, settle = calendars(ROOT)
    records, receipts, audit = {}, {}, {}
    for funding in FUNDING:
        folder = source / funding
        entries = read(folder / "receipts.json")
        for (version, arm), archive in control[funding].items():
            prefix = funding + "/" + version + "/" + arm
            entry = entries[version + "/" + arm]
            check(entry["capacity"] == ".005" and entry["prior_session_liquidity_screen"] == ".01"
                  and entry["no_symbol_mask"], "fixed assumptions")
            item = entry["artifact"]
            records[prefix + "/0.5"] = pinned_json(folder / item["file"], item)
            records[prefix + "/1.0"] = archive
            receipts[prefix] = entry
            audit[prefix] = inspect_record(records[prefix + "/0.5"], calendar, settle)
            check(audit[prefix]["boundary"] == entry["boundary"], "boundary receipt identity")
    marks, _ = observed_tape(records, calendar)
    pnl = {key: contribution_by_day(value, marks) for key, value in records.items()}
    comparisons, threshold = {}, {}
    with (out / "matched-capacity-table.csv").open("w", encoding="utf8", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        table.writerow(("funding", "threshold", "fill_capacity_pct", "period", "arm", "days", "through", "complete",
                       "NAV", "return", "MDD", "G_excess_days", "G_max_pp", "G_excess_pp_days", "G_excess_TWD_days",
                       "longest_G_excess", "required_exit_name_days", "causal_exit_lot_days", "positive_fills",
                       "partials", "unfilled", "deferred", "capacity_partials", "capacity_unfilled", "fees",
                       "turnover", "economic_cash", "minimum_preopen_power", "effective_holdings", "top3_stock_share"))
        for funding in FUNDING:
            for version in VERSIONS:
                pair = funding + "/" + version
                end = min(audit[pair + "/" + arm]["sessions"] for arm in ARMS)
                periods = defaultdict(list)
                for day in calendar[:end]:
                    periods[day[:4]].append(day)
                periods["common"] = calendar[:end]
                windows = {}
                for period, days in periods.items():
                    complete = len(days) == (len(calendar) if period == "common" else sum(d.startswith(period) for d in calendar))
                    by_rate = {}
                    for rate in ("1.0", "0.5"):
                        arms = {}
                        for arm in ARMS:
                            label = pair + "/" + arm + "/" + rate
                            record = records[label]
                            r = arm_metrics(record, days, marks, pnl[label], calendar.index(days[0]))
                            counts = ticket_counts(record, days)
                            r["status_counts"] = counts
                            p, g, c = r["performance"], r["defense"], r["concentration"]
                            table.writerow((funding, version, rate, period, arm, len(days), days[-1], complete,
                                p["nav"], p["return_"], p["mdd"], g["excess_days"], g["max_excess_pp"],
                                g["excess_pp_days"], g["excess_twd_days"], g["longest_run_sessions"],
                                g["residual_name_days"], g["causal_exit_lot_days"], r["positive_fills"],
                                counts.get("PARTIAL",0), counts.get("UNFILLED",0), counts.get("DEFERRED",0),
                                counts.get("CAPACITY_PARTIAL",0), counts.get("CAPACITY_UNFILLED",0),
                                p["fees"], p["turnover"], r["economic_cash_end"], r["minimum_preopen_buying_power"],
                                c["mean_effective_holdings_invested"], c["top3_share"]))
                            arms[arm] = r
                        by_rate[rate] = dict(arms=arms, matched_effect=effects(arms["00"], arms["COST_LIQUIDITY"]))
                    windows[period] = dict(complete=complete, rates=by_rate)
                a = windows["common"]["rates"]
                old_full = [D(control[funding][version, arm]["daily"][-1]["nav"]) for arm in ARMS]
                comparisons[pair] = dict(windows=windows, archive_1pct_full_uplift=(old_full[1]-old_full[0])/D(1000000),
                    full_window="EVALUATED" if end == len(calendar) else "UNKNOWN",
                    uplift_reversed_on_common_window=a["1.0"]["matched_effect"]["return_"] > 0 > a["0.5"]["matched_effect"]["return_"],
                    paired_first_differences=divergence(*(records[pair + "/" + arm + "/0.5"] for arm in ARMS)))
            for arm in ARMS:
                a, b = (records[funding + "/" + version + "/" + arm + "/0.5"] for version in VERSIONS)
                threshold[funding + "/" + arm] = dict(journal_fields_equal={k:a.get(k)==b.get(k) for k in TRACK},
                    common_source_digest_difference_days=sum(x["source_sha"]!=y["source_sha"] for x,y in zip(a["decisions"],b["decisions"])),
                    risk_only_sessions=[len(a["outage"]),len(b["outage"])])
    write(out / "matched-capacity-metrics.json", dict(label="MODEL_INTERNAL_CAPACITY_STRESS / FILL_ASSUMPTION",
        comparisons=comparisons, audit=audit, receipts=receipts, threshold_comparison=threshold,
        formal_original_v5="UNKNOWN", formal_pit="UNKNOWN", uses_2026_outcomes=False))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--runs", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    check(a.out.resolve().is_relative_to(LOCAL), "isolated same-task output required")
    a.out.mkdir(exist_ok=True, parents=True)
    run(a.runs, a.out)
