"""Compare pinned account journals on identical dates without running execution."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from pathlib import Path

from CODE.job5.full_window_attribution import group, observed_marks, pinned_json
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.j51_factorial import CELLS, VERSIONS
from CODE.job5.j51_factorial_summary import decision_review, paired_windows
from CODE.job5.j51_robustness import ACCOUNT, REG, REG_SHA, load_ledgers
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.replay_v5_preopen_35bps import read, write

ZERO = D(0)
EPS = D(".00001")
MODES = ("confirmed_preopen", "settled_cash")


def money(row, name):
    return D(str(row.get(name, 0)))


def mix(values):
    total = sum(values.values())
    weights = sorted((value / total for value in values.values()), reverse=True) if total else []
    return dict(hhi=sum((w*w for w in weights), ZERO), top1=sum(weights[:1], ZERO),
                top3=sum(weights[:3], ZERO))


def episodes(record, dates):
    index = {d: i for i, d in enumerate(dates)}
    residuals = group((r for r in record["residuals"] if r["day"] in index), "code")
    output = []
    for code, rows in residuals.items():
        by_open = group(rows, "opened")
        for opened, journal in by_open.items():
            first, last = journal[0], journal[-1]
            fills = [r["day"] for r in journal if r["filled"]]
            output.append(dict(code=code, opened=opened, first_record=first["day"], last_record=last["day"],
                               first_fill=fills[0] if fills else None, filled=sum(r["filled"] for r in journal),
                               remaining=last["remaining"], observed_sessions=len(journal),
                               first_fill_delay_sessions=(index[fills[0]] - index[opened]
                                                          if fills and opened in index else None),
                               open_to_last_sessions=(index[last["day"]] - index[opened]
                                                      if opened in index else None),
                               left_censored=opened not in index,
                               right_censored=last["remaining"] > 0))
    return output


def details(record, marks, dates):
    wanted = set(dates)
    all_rows = record["daily"]
    first = next(i for i, row in enumerate(all_rows) if row["date"] == dates[0])
    prior = all_rows[first-1] if first else None
    orders = group((t for t in record["tickets"] if t["date"] in wanted), "date")
    residual = group((r for r in record["residuals"] if r["day"] in wanted), "day")
    stock_concentration = Counter()
    by_code, gross, lot_qty, lot_value = (defaultdict(Counter) for _ in range(4))
    statuses = Counter()
    causal_by_lot, sold_lots = defaultdict(list), defaultdict(list)
    excess_days = []
    excess, excess_pp = [], []
    longest = run = stocks_with_marks = 0
    previous_weights = {}
    residual_lot_days = causal_pending_lot_days = 0
    residual_max_value = ZERO
    route_exposure = Counter()
    for row in all_rows[first:first+len(dates)]:
        day = row["date"]
        nav = money(row, "nav")
        stock = money(row, "marked_holdings") + money(row, "nonspendable_stock_claim")
        target = money(row, "G_cap") * nav
        gap = stock - target if stock - target > EPS else ZERO
        excess.append(gap)
        excess_pp.append(gap / nav * 100)
        if gap:
            excess_days.append(day)
        run = run + 1 if gap else 0
        longest = max(longest, run)
        weight = {c: marks[day][c]*q for c, q in row["holdings"].items()}
        exact(sum(weight.values()), row["marked_holdings"], f"{day} concentration mark")
        if weight:
            stock_concentration.update(mix(weight))
            stock_concentration["top1_nav"] += max(weight.values()) / nav
            stock_concentration["top3_nav"] += sum(sorted(weight.values(), reverse=True)[:3]) / nav
            stocks_with_marks += 1
        for code, value in weight.items():
            stat = by_code[code]
            stat["hold_days"] += 1
            stat["marked_twd_days"] += value
            stat["nav_weight_days"] += value / nav
            stat["max_nav_weight"] = max(stat["max_nav_weight"], value / nav)
        if prior:
            prev_date = prior["date"]
            for code, qty in prior["holdings"].items():
                by_code[code]["opening_lot_mark_change"] += qty * (marks[day][code] - marks[prev_date][code])
        prior = row
        for t in orders[day]:
            side, status = t["side"], t["status"]
            statuses[f"{side}/{status}/{t['reason']}"] += 1
            kind = ("G_REQUIRED" if t["forced"] else "CAUSAL_EXIT" if t.get("intent_reason") == "EXIT"
                    else "ROUTINE_OR_OTHER")
            route_exposure[f"{kind}/{side}/{status}"] += 1
            if t["filled"]:
                gross[side][t["symbol"]] += t["filled"] * money(t, "price")
                for lot, shares in t["lots"]:
                    lot_qty[side][lot] += shares
                    lot_value[side][lot] += shares * money(t, "price")
                    if side == "SELL":
                        sold_lots[lot].append(day)
        carried = [r for r in residual[day] if r["remaining"]]
        residual_lot_days += len(carried)
        residual_max_value = max(residual_max_value, sum((money(r, "marked") for r in carried), ZERO))
        pending = row.get("candidate_exit_pending", [])
        causal_pending_lot_days += len(pending)
        for lot in pending:
            causal_by_lot[lot].append(day)
        previous_weights = weight
    days = len(dates)
    session_index = {day: i for i, day in enumerate(dates)}
    causal_episodes = {}
    for lot, pending in causal_by_lot.items():
        first_fill = next((d for d in sold_lots[lot] if d >= pending[0]), None)
        causal_episodes[lot] = dict(first_pending=pending[0], last_pending=pending[-1],
            pending_sessions=len(pending), first_observed_sale=first_fill,
            observed_sale_delay_sessions=(session_index[first_fill] - session_index[pending[0]]
                                          if first_fill else None),
            left_censored=pending[0] == dates[0] and first > 0,
            right_censored=pending[-1] == dates[-1])
    return dict(
        from_=dates[0], through=dates[-1], sessions=days,
        defense=dict(excess_days=len(excess_days), excess_frequency=len(excess_days)/days,
                     max_excess_twd=max(excess), max_excess_pp=max(excess_pp),
                     excess_twd_days=sum(excess), excess_pp_days=sum(excess_pp), longest_run_sessions=longest,
                     first_excess_at_left_edge=bool(excess[0]), last_excess_at_right_edge=bool(excess[-1]),
                     residual_name_days=residual_lot_days, max_residual_marked_twd=residual_max_value,
                     residual_episodes=episodes(record, dates), causal_exit_lot_days=causal_pending_lot_days,
                     causal_pending_by_lot=causal_episodes),
        concentration=dict(holding_days=stocks_with_marks,
                           all_day_average={k:v/days for k,v in stock_concentration.items()},
                           invested_day_average={k:v/stocks_with_marks for k,v in stock_concentration.items()},
                           close_names=dict(previous_weights),
                           by_code={c:dict(row) for c,row in sorted(by_code.items())},
                           gross_by_side={side:dict(+rows) for side,rows in gross.items()},
                           gross_concentration={side:mix(+rows) for side,rows in gross.items()},
                           lot_gross_by_side={side:dict(rows) for side,rows in lot_value.items()},
                           lot_quantity_by_side={side:dict(rows) for side,rows in lot_qty.items()}),
        ticket_constraints=dict(status_and_reason=dict(statuses), execution_route=dict(route_exposure)),
    )


def simple_effects(window):
    cells = window["cells"]
    return {f"{a}-{b}": {field: cells[a][field]-cells[b][field]
                         for field in ("return_", "log_wealth", "mdd", "fees", "mean_exposure",
                                       "turnover", "g_excess_days")}
            for a,b in (("10","00"),("11","01"),("01","00"),("11","10"),("11","00"))}


def compare(ledgers, dates, marks, *, extended):
    # The archival 00 has no mechanism-decision trace by design.
    grouped, details_out, reviews = {}, {}, {}
    for key, ledger in ledgers.items():
        account, version, cell = key
        grouped.setdefault((account, version), {})[cell] = ledger
        if cell != "00":
            baseline = ledgers[account, version, "00"]
            reviews["/".join(key)] = decision_review(ledger, baseline, {"full_window":
                "EVALUATED" if len(ledger["daily"]) == len(dates) else "UNKNOWN"})["coverage"]
    result, blocks = {}, {}
    for (account, version), records in grouped.items():
        windows = paired_windows(records)
        for name, window in windows.items():
            if name == "full" or window == "UNKNOWN":
                continue
            window["simple_effects"] = simple_effects(window)
        years = {k: v["contrasts"]["log_wealth_interaction"] for k,v in windows.items() if k.isdecimal()}
        window_log = windows["common"]["contrasts"]["log_wealth_interaction"]
        check(abs(sum(years.values()) - window_log) < 1e-11, "annual log interaction telescopes")
        label = account + "/" + version
        result[label] = dict(windows=windows, annual_interaction=years,
                             common_without_year_log_interaction={year:window_log-val for year,val in years.items()})
        blocks[label] = {cell: record.get("boundary") for cell,record in records.items() if record.get("boundary")}
        if not extended:
            continue
        for name, window in windows.items():
            if name == "full":
                continue
            from_date = dates[0] if name == "common" else next(day for day in dates if day.startswith(name))
            through = window["cells"]["00"]["through"]
            window_dates = [day for day in dates if from_date <= day <= through]
            for cell, record in records.items():
                details_out[label + "/" + cell + "/" + name] = details(record, marks, window_dates)
    return result, blocks, reviews, details_out


def funding_pairs(ledgers, dates, marks, detail):
    rows = {}
    for arm in ("v5-rule", "held250-rule"):
        for version in VERSIONS:
            inputs = {m:{f:ledgers[f"{arm}/{m}", version, f] for f in CELLS} for m in MODES}
            common = min(len(r["daily"]) for cells in inputs.values() for r in cells.values())
            output = {}
            for mode, records in inputs.items():
                # Keep the full archival 00 calendar as the date anchor for paired_windows.
                truncated = {f: r if f == "00" else r | {"daily":r["daily"][:common]}
                             for f,r in records.items()}
                output[mode] = paired_windows(truncated)
            for period, left in output[MODES[0]].items():
                if period == "full":
                    continue
                right = output[MODES[1]][period]
                same_period = left["cells"]["00"]["through"] == right["cells"]["00"]["through"]
                check(same_period, "cross-funding compared on unequal dates")
                key = "/".join((arm,version,period))
                rows[key] = dict(
                    through=left["cells"]["00"]["through"], sessions=left["cells"]["00"]["days"],
                    interactions={m:output[m][period]["contrasts"]["log_wealth_interaction"] for m in MODES},
                    confirmed_minus_settled={f:{field:left["cells"][f][field]-right["cells"][f][field]
                                                for field in ("return_", "log_wealth", "mdd", "fees", "turnover",
                                                              "mean_exposure", "g_excess_days")} for f in CELLS},
                    confirmed_minus_settled_effects={name:{field:value-simple_effects(right)[name][field]
                                                        for field,value in stats.items()}
                                                    for name,stats in simple_effects(left).items()})
                if detail:
                    first = dates[0] if period == "common" else next(d for d in dates if d.startswith(period))
                    shared = [d for d in dates if first <= d <= rows[key]["through"]]
                    pairs = {}
                    for factor in CELLS:
                        matched = []
                        for mode in MODES:
                            existing = detail[f"{arm}/{mode}/{version}/{factor}/{period}"]
                            matched.append(existing if existing["through"] == shared[-1]
                                           else details(inputs[mode][factor], marks, shared))
                        left_def, right_def = (row["defense"] for row in matched)
                        left_mix, right_mix = (row["concentration"]["all_day_average"] for row in matched)
                        pairs[factor] = dict(
                            defense={name:left_def[name]-right_def[name] for name in
                                     ("excess_frequency", "max_excess_pp", "max_excess_twd", "excess_twd_days",
                                      "excess_pp_days", "longest_run_sessions", "residual_name_days",
                                      "causal_exit_lot_days")},
                            concentration={name:left_mix.get(name,ZERO)-right_mix.get(name,ZERO) for name in
                                           ("hhi", "top1", "top3", "top1_nav", "top3_nav")})
                    rows[key]["confirmed_minus_settled_defense_and_concentration"] = pairs
    return rows


def write_table(path, study, details_out):
    with path.open("w", encoding="utf-8", newline="") as handle:
        csv_rows = csv.writer(handle, lineterminator="\n")
        csv_rows.writerow(("account", "version", "period", "factor", "sessions", "through", "complete",
                           "terminal_nav_twd", "return_fraction", "max_drawdown_fraction", "fees_twd",
                           "g_excess_days", "g_max_excess_pp", "g_max_excess_twd", "g_excess_pp_days",
                           "g_excess_twd_days", "g_longest_run", "required_exit_name_days", "causal_exit_lot_days",
                           "holdings_hhi_all_days", "top3_stock_weight_all_days",
                           "joint_log_wealth_interaction"))
        for label, row in study.items():
            account, version = label.rsplit("/", 1)
            for period, window in row["windows"].items():
                if period == "full":
                    continue
                for factor, metric in window["cells"].items():
                    entry = details_out[f"{label}/{factor}/{period}"]
                    d = entry["defense"]
                    mix = entry["concentration"]["all_day_average"]
                    csv_rows.writerow((account, version, period, factor, metric["days"], metric["through"],
                                       window["complete"], metric["nav"], metric["return_"], metric["mdd"],
                                       metric["fees"], metric["g_excess_days"], d["max_excess_pp"],
                                       d["max_excess_twd"], d["excess_pp_days"], d["excess_twd_days"],
                                       d["longest_run_sessions"], d["residual_name_days"], d["causal_exit_lot_days"],
                                       mix.get("hhi", ZERO), mix.get("top3", ZERO),
                                       window["contrasts"]["log_wealth_interaction"]))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--continuation", type=Path)
    p.add_argument("--quick", action="store_true")
    args = p.parse_args()
    check(digest(REG) == REG_SHA, "metric preregistration")
    ledgers, _ = load_ledgers()
    if args.continuation:
        receipt = read(args.continuation / "continuation-receipts.json")
        for label, row in receipt.items():
            key = tuple(label.rsplit("/", 2))
            check(key[0] == ACCOUNT and key[2] in ("10", "11"), "allowed continuation")
            if row["new_archive"]:
                ledgers[key] = pinned_json(args.continuation / row["new_archive"]["file"], row["new_archive"])
            else:
                ledgers[key]["boundary"] = row["summary"]["boundary"]
    first = ledgers[ACCOUNT, VERSIONS[0], "00"]["daily"]
    dates = [r["date"] for r in first]
    marks = dict(observed_marks(ledgers, dates)) if not args.quick else None
    args.out.mkdir(parents=True, exist_ok=True)
    summary, blocks, reviews, detail = compare(ledgers, dates, marks, extended=not args.quick)
    write(args.out / "matched-contrasts.json", dict(preregistration_sha256=REG_SHA, strata=summary,
          cross_funding=funding_pairs(ledgers, dates, marks, detail), boundary=blocks, decision_identification=reviews,
          benchmark="UNKNOWN", formal="UNKNOWN"))
    if detail:
        path = args.out / "defense-concentration.json"
        write(path, detail)
        write_table(args.out / "matched-big-table.csv", summary, detail)


if __name__ == "__main__":
    main()
