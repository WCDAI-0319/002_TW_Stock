"""Reconcile and summarize the matched J5.2 stress ledgers."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict
import csv
from decimal import Decimal as D
from pathlib import Path

from CODE.job5.full_window_attribution import group, pinned_json
from CODE.job5.isolated_source_gate import check
from CODE.job5.j51_factorial_summary import metrics
from CODE.job5.j52_contributor_stress import ARMS, FUNDING, NAMES, ROOT, VERSIONS, archived
from CODE.job5.j52_opportunity_metrics import contribution_by_day, observed_tape, period_risk
from CODE.job5.j52_opportunity_pool import fill_rows, order_rows
from CODE.job5.replay_v5_preopen_35bps import calendars, read, write

START = D(1000000)
ZERO = D(0)


def inspect_record(record, dates, settlement, mask=None):
    rows = record["daily"]
    seen = [r["date"] for r in rows]
    check(seen == dates[:len(seen)] and bool(seen), "matched calendar")
    due = {day: settlement[bisect_right(settlement, day) + 1] for day in seen[1:]}
    for row in rows[1:]:
        check(row["due"] == due[row["date"]], "T+2 day")
        check(D(row["reserved_buying_power"]) <= D(row["confirmed_preopen_buying_power"]), "preopen reserve")
    positive = 0
    for ticket in record["tickets"]:
        check(ticket["date"] in due, "ticket after supported prefix")
        if mask and ticket["symbol"] == mask and ticket["side"] == "BUY":
            check(ticket["status"] == "DEFERRED" and not ticket["filled"], "stress-name buy")
        if ticket["filled"]:
            positive += 1
            check(ticket["due"] == due[ticket["date"]], "T+2 fill")
            check(D(str(ticket["fees"])) == D(str(ticket["price"])) * ticket["filled"] * D(".0035"), "fee identity")
    return dict(sessions=len(seen), through=seen[-1], checked_positive_fills=positive,
                full_window="EVALUATED" if len(seen) == len(dates) else "UNKNOWN",
                boundary=record.get("boundary"))


def arm_metrics(record, dates, marks, pnl, start):
    rows = record["daily"][start:start + len(dates)]
    opening = D(record["daily"][start - 1]["nav"]) if start else START
    performance = metrics(rows, record["tickets"], dates, opening)
    risk = period_risk(record, marks, dates, pnl)
    positive = [t for t in record["tickets"] if dates[0] <= t["date"] <= dates[-1] and t["filled"]]
    returns = performance["return_"]
    return dict(performance=performance, **risk, opening_nav=opening, compound_wealth=1 + returns,
                economic_cash_end=rows[-1]["economic_cash"], bank_end=rows[-1]["bank"],
                pending_receivable_end=rows[-1]["trade_receivable"], pending_payable_end=rows[-1]["trade_payable"],
                minimum_preopen_buying_power=min(D(r["confirmed_preopen_buying_power"]) for r in rows),
                positive_fills=len(positive))



def divergence(base, candidate):
    """Separate first marginal decision, ticket and fill differences on common days."""
    a = group(base["tickets"], "date")
    b = group(candidate["tickets"], "date")
    pairs = zip(base["daily"], candidate["daily"])
    result = {}
    for left, right in pairs:
        day = left["date"]
        check(day == right["date"], "stress pair calendar")
        for label, project in (("first_order", order_rows), ("first_fill", fill_rows)):
            if label not in result and project(a[day]) != project(b[day]):
                result[label] = dict(day=day, signal=left["decision_date"], base_tickets=a[day], candidate_tickets=b[day],
                    base_power=left["confirmed_preopen_buying_power"], candidate_power=right["confirmed_preopen_buying_power"])
    marginal = next((r for r in candidate["decisions"] if r["state"].startswith("RETAIN_")), None)
    return dict(first_marginal_decision=marginal, **result)


def journal_comparison(source, out, references=None):
    if references is None:
        references = {}
        for funding in FUNDING:
            for mask in NAMES:
                folder = source / f"{funding}-{mask}"
                receipts = read(folder / "receipts.json")
                for version in VERSIONS:
                    for arm in ARMS:
                        item = receipts[f"{version}/{arm}"]["artifact"]
                        references[f"{funding}/{mask}/{version}/{arm}"] = pinned_json(folder/item["file"], item)
    paired, threshold = {}, {}
    for funding in FUNDING:
        for mask in NAMES:
            key = f"{funding}/{mask}"
            for version in VERSIONS:
                label = f"{key}/{version}"
                left, right = (references[f"{label}/{arm}"] for arm in ARMS)
                paired[label] = divergence(left, right)
            for arm in ARMS:
                left, right = (references[f"{key}/{version}/{arm}"] for version in VERSIONS)
                a, b = left["decisions"], right["decisions"]
                check(len(a) == len(b), "threshold trace length")
                threshold[f"{key}/{arm}"] = dict(
                    journal_fields_equal={k:left[k] == right[k] for k in ("daily", "tickets", "settlements", "rights",
                        "deliveries", "held_clock", "residuals", "intent_changes", "elections", "outage", "boundary")},
                    source_digest_difference_days=sum(x["source_sha"] != y["source_sha"] for x,y in zip(a,b,strict=True)),
                    risk_only_sessions=sum(r["risk_only"] for r in a),
                    stress_name_deferred_buy_intents=sum(t["symbol"]==mask and t["side"]=="BUY" and t["status"]=="DEFERRED"
                        for t in left["tickets"]))
    write(out/"decision-and-threshold-comparison.json", dict(paired=paired, threshold=threshold))

def run(source, out):
    controls = {funding: archived(funding) for funding in FUNDING}
    dates = [r["date"] for r in controls[FUNDING[0]][VERSIONS[0], "00"]["daily"]]
    check(len(dates) == 1948, "pinned full window")
    _, settlement = calendars(ROOT)
    references, receipts, audit = {}, {}, {}
    for funding in FUNDING:
        for mask in NAMES:
            folder = source / f"{funding}-{mask}"
            entries = read(folder / "receipts.json")
            for version in VERSIONS:
                for arm in ARMS:
                    receipt = entries[version + "/" + arm]
                    label = f"{funding}/{mask}/{version}/{arm}"
                    artifact = receipt["artifact"]
                    references[label] = pinned_json(folder / artifact["file"], artifact)
                    receipts[label] = receipt
                    audit[label] = inspect_record(references[label], dates, settlement, mask)
                    check(audit[label]["boundary"] == receipt["boundary"], "boundary receipt")
    archived_labels = {}
    for funding, versions in controls.items():
        for (version, arm), record in versions.items():
            label = f"{funding}/archived/{version}/{arm}"
            inspect_record(record, dates, settlement)
            archived_labels[label] = record
    records = references | archived_labels
    marks, _ = observed_tape(records, dates)
    pnl = {label: contribution_by_day(record, marks) for label, record in references.items()}
    comparison = {}
    with (out / "matched-stress-table.csv").open("w", newline="", encoding="utf-8") as f:
        csv_out = csv.writer(f, lineterminator="\n")
        csv_out.writerow(["funding", "mask", "threshold", "period", "arm", "sessions", "through", "complete",
                          "return", "wealth", "NAV_TWD", "MDD", "G_days", "G_max_pp", "G_max_TWD",
                          "G_pp_days", "G_TWD_days", "G_longest", "G_exit_residual_name_days",
                          "causal_exit_lot_days", "positive_fills", "fees_TWD", "turnover",
                          "economic_cash_TWD", "top1_stock", "top3_stock", "effective_holdings"])
        for funding in FUNDING:
            for mask in NAMES:
                for version in VERSIONS:
                    pair = f"{funding}/{mask}/{version}"
                    keys = {arm: pair + "/" + arm for arm in ARMS}
                    through = min(audit[k]["sessions"] for k in keys.values())
                    periods = defaultdict(list)
                    for day in dates[:through]:
                        periods[day[:4]].append(day)
                    periods["common"] = dates[:through]
                    windows = {}
                    for period, ds in periods.items():
                        start = dates.index(ds[0])
                        complete = len(ds) == (len(dates) if period == "common" else sum(d.startswith(period) for d in dates))
                        result = {arm: arm_metrics(references[label], ds, marks, pnl[label], start)
                                  for arm, label in keys.items()}
                        for arm, r in result.items():
                            v, g, c = r["performance"], r["defense"], r["concentration"]
                            csv_out.writerow([funding, mask, version, period, arm, len(ds), ds[-1], complete,
                                              v["return_"], r["compound_wealth"], v["nav"], v["mdd"], g["excess_days"],
                                              g["max_excess_pp"], g["max_excess_twd"], g["excess_pp_days"],
                                              g["excess_twd_days"], g["longest_run_sessions"], g["residual_name_days"],
                                              g["causal_exit_lot_days"], r["positive_fills"], v["fees"], v["turnover"],
                                              r["economic_cash_end"], c["top1_share"], c["top3_share"],
                                              c["mean_effective_holdings_invested"]])
                        base, treatment = (result[arm] for arm in ARMS)
                        effects = {
                            k: treatment["performance"][k] - base["performance"][k]
                            for k in ("return_", "log_wealth", "mdd", "nav", "fees", "turnover")
                        }
                        effects.update({
                            k: treatment["defense"][k] - base["defense"][k]
                            for k in ("excess_days", "max_excess_pp", "excess_pp_days", "excess_twd_days",
                                      "longest_run_sessions", "residual_name_days", "causal_exit_lot_days")
                        })
                        windows[period] = dict(arms=result, complete=complete, effects=effects)
                    d = dates[:through]
                    archive_ret = {}
                    for arm in ARMS:
                        record = controls[funding][version, arm]
                        archive_ret[arm] = metrics(record["daily"][:through], record["tickets"], d, START)["return_"]
                    original = archive_ret["COST_LIQUIDITY"] - archive_ret["00"]
                    annual = {y: r["effects"]["log_wealth"] for y, r in windows.items() if y.isdecimal()}
                    total = windows["common"]["effects"]["log_wealth"]
                    check(abs(total - sum(annual.values())) < 1e-10, "annual log wealth reconciliation")
                    strongest = max(annual, key=annual.get)
                    comparison[pair] = dict(windows=windows, archived_matched_uplift=original,
                        full_window="EVALUATED" if through == len(dates) else "UNKNOWN",
                        annual_log_wealth_advantage=annual, strongest_supported_year=strongest,
                        observed_log_advantage_without_strongest_year=total-annual[strongest],
                        uplift_reversed_on_supported_span=original > 0 and windows["common"]["effects"]["return_"] < 0)
    write(out / "matched-stress-metrics.json", dict(strata=comparison, audit=audit, receipts=receipts,
           formal_original_v5="UNKNOWN", fresh_cash_preopen_intent="UNKNOWN", uses_2026_outcomes=False))
    journal_comparison(source, out, references)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--runs", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    check(args.out.resolve().is_relative_to(ROOT / "DATA/local/job5-j52-contributor"), "same-task local output required")
    args.out.mkdir(parents=True, exist_ok=True)
    run(args.runs, args.out)
