"""Reproduce the fixed-input, next-close G-defense comparison with cash."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import sys
from collections import Counter
from datetime import date
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIOR = ROOT / "RESULTS/JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121/EVIDENCE"
LEDGER = PRIOR / "risk_cap_only-ledger.json.gz"
RULE = PRIOR / "frozen-rules.json"
G = ROOT / ("DATA/derived/job4_corrective_gcond_jev_20260927/"
            "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv")
FEE = 0.0035
WEIGHT = 0.25
SEED = 1_000_000.0
ARMS = ("add", "defense", "cash")
INPUT_BLOB = "9382d5c9613324dcdb9c214d992812752cf55806"
PINNED = {
    "ledger": "023e9639f462bdad882fe414502bd085e579616088176c0c1e6a5f0f69921811",
    "rules": "98175e6f09f5081065c850e0cc18df068d4d575549a747c2f4e240a083413149",
    "add": "ff65d9b8dfc50b1654cd033345a83d8028b5be3f5a849c480a38b00a12def7f8",
    "g_blob": "c4cb9616df463bb9dc7e019e6d6ca66259571dfa",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b):
    return math.isclose(a, b, rel_tol=2e-12, abs_tol=1e-8)


def git_blob(payload):
    return hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()


def sources(add_path):
    # Reuse the archived 002 state machine without invoking a strategy replay.
    sys.path.insert(0, str(ROOT))
    from CODE.job5.win_drawdown_entry_exposure import risk_clock

    observed = {name: hashlib.sha256(path.read_bytes()).hexdigest()
                for name, path in (("ledger", LEDGER), ("rules", RULE), ("add", add_path))}
    observed["g_blob"] = git_blob(G.read_bytes().replace(b"\r\n", b"\n"))
    require(observed == PINNED, "fixed source digest mismatch")
    with gzip.open(LEDGER, "rt", encoding="utf-8") as file:
        ledger = json.load(file)
    with add_path.open(encoding="utf-8-sig", newline="") as file:
        add = [(row["date"], float(row["nav"])) for row in csv.DictReader(file)]
    native = ledger["ledger"]
    dates = [row["date"] for row in native]
    require(dates == sorted(set(dates)) == [day for day, _ in add], "calendar mismatch")
    require((len(dates), dates[0], dates[-1]) == (2194, "2017-01-03", "2025-12-31"),
            "sealed or incomplete history")
    clocks = risk_clock(ROOT, dates)
    policy = ledger["policy_records"]
    require([row["date"] for row in policy] == dates[1:], "policy calendar mismatch")
    rows = []
    for i, (day, add_nav) in enumerate(add):
        native_row = native[i]
        nav = native_row["nav"]
        require(all(math.isfinite(v) and v > 0 for v in (nav, add_nav)), day)
        row = dict(date=day, signal=None, g_state=None, active=False, original_cap=None,
                   effective_cap=None, open_stock=None,
                   close_stock=(native_row["stocks"] + float(native_row["stock_claim"])) / nav,
                   add_ratio=add_nav / add[i - 1][1] if i else 1.0,
                   defense_ratio=nav / native[i - 1]["nav"] if i else 1.0)
        if i:
            signal = clocks[day]
            record = policy[i - 1]["limit"]
            require(record["signal"] == signal["decision"] == dates[i - 1]
                    and record["g_state"] == signal["state"]
                    and record["risk_active"] == signal["active"]
                    and (signal["cap"] is None or close(signal["cap"], record["original_cap"])),
                    f"G clock mismatch at {day}")
            require(0 <= record["effective_cap"] <= record["original_cap"]
                    and 0 <= record["open_exposure"] <= record["effective_cap"] + 1e-9,
                    f"G cap mismatch at {day}")
            row.update(signal=signal["decision"], g_state=signal["state"],
                       active=signal["active"], original_cap=signal["cap"],
                       effective_cap=record["effective_cap"], open_stock=record["open_exposure"])
        rows.append(row)
    require(close(native[0]["nav"], SEED) and close(add[0][1], SEED), "unequal origin")
    return rows


def book(rows, arm, fee):
    add = SEED
    other = 0.0
    previously_active = False
    other_is_stock = arm == "defense"
    other_fee = fee if other_is_stock else 0.0
    daily = []
    for row in rows:
        active = row["active"] and arm != "add"
        add_pnl = add * (row["add_ratio"] - 1)
        other_pnl = other * (row["defense_ratio"] - 1) if other_is_stock else 0.0
        previous_nav = add + other
        add += add_pnl
        other += other_pnl
        pre_nav = add + other
        add_trade = other_trade = 0.0
        if active and not previously_active:
            # The ADD sale funds the receiving principal and both commissions.
            fee_per_received = (fee + other_fee) / (1 - fee)
            other_trade = WEIGHT * pre_nav / (1 + WEIGHT * fee_per_received)
            add_trade = -other_trade * (1 + other_fee) / (1 - fee)
        elif previously_active and not active:
            other_trade = -other
            add_trade = other * (1 - other_fee) / (1 + fee)
        add_cost = abs(add_trade) * fee
        other_cost = abs(other_trade) * other_fee
        require(close(add_trade + other_trade + add_cost + other_cost, 0.0),
                f"unfunded switch {row['date']}/{arm}")
        add += add_trade
        other += other_trade
        nav = add + other
        reconciled = math.fsum((previous_nav, add_pnl, other_pnl, -add_cost, -other_cost))
        rounding = max(1e-8, 8 * math.ulp(previous_nav))
        require(close(nav, pre_nav - add_cost - other_cost)
                and abs(nav - reconciled) <= rounding
                and add > 0 and other >= 0, f"wealth bridge {row['date']}/{arm}")
        if active and not previously_active:
            require(close(other / nav, WEIGHT), f"entry weight {row['date']}/{arm}")
        if not active:
            require(other == 0, f"residual defense leg {row['date']}/{arm}")
        daily.append(dict(nav=nav, add=add, other=other, add_pnl=add_pnl, other_pnl=other_pnl,
                          add_trade=add_trade, other_trade=other_trade, add_cost=add_cost,
                          other_cost=other_cost, daily_return=nav / previous_nav - 1))
        previously_active = active
    return daily


def stats(dates, daily, start, end):
    values = [r["nav"] for r in daily]
    high = peak = trough = start
    drawdown = 0.0
    for i in range(start + 1, end + 1):
        if values[i] > values[high]:
            high = i
        decline = values[i] / values[high] - 1
        if decline < drawdown:
            drawdown, peak, trough = decline, high, i
    recovery = next((i for i in range(trough + 1, end + 1) if values[i] >= values[peak]), None)
    later = next((i for i in range(trough + 1, len(values)) if values[i] >= values[peak]), None)
    sample = daily[start + 1:end + 1]
    elapsed = (date.fromisoformat(dates[end]) - date.fromisoformat(dates[start])).days
    multiple = values[end] / values[start]
    sums = {k: math.fsum(row[k] for row in sample)
            for k in ("add_pnl", "other_pnl", "add_cost", "other_cost")}
    require(close(values[end] - values[start],
                  sums["add_pnl"] + sums["other_pnl"] - sums["add_cost"] - sums["other_cost"]),
            "window attribution mismatch")
    return dict(**sums, first_close=dates[start], last_close=dates[end], return_sessions=end-start,
                start_nav=values[start], end_nav=values[end], multiple=multiple,
                cagr=multiple ** (365.25 / elapsed) - 1,
                mdd=drawdown, peak=dates[peak] if drawdown else None,
                trough=dates[trough] if drawdown else None,
                recovery=dates[recovery] if drawdown and recovery is not None else None,
                recovery_by_archive_end=dates[later] if drawdown and later is not None else None,
                underwater_sessions=(recovery - peak if recovery is not None else end - peak)
                if drawdown else 0,
                trough_to_recovery_sessions=later - trough if drawdown and later is not None else None,
                downside_vol=math.sqrt(252 * math.fsum(min(r["daily_return"], 0) ** 2
                                                       for r in sample) / len(sample)),
                positive_defense_return_sessions=sum(daily[i - 1]["other"] > 0
                                                     for i in range(start + 1, end + 1)),
                entry_switches=sum(r["other_trade"] > 0 for r in sample),
                exit_switches=sum(r["other_trade"] < 0 for r in sample),
                stock_add_turnover=math.fsum(abs(r["add_trade"]) for r in sample),
                defense_leg_transfers=math.fsum(abs(r["other_trade"]) for r in sample))


def event_ranges(rows):
    for active, run in groupby(range(len(rows)), key=lambda i: rows[i]["active"]):
        if active:
            dates = list(run)
            exit_index = dates[-1] + 1
            require(exit_index < len(rows), "active event right censored")
            yield dates[0], exit_index


def summarize(dates, rows, books):
    windows = {"full": (0, len(dates) - 1)}
    for label, first, last in (("late", "2022", "2025"), ("2018", "2018", "2018"),
                               ("2022", "2022", "2022")):
        lo = next(i for i, day in enumerate(dates) if day.startswith(first))
        hi = max(i for i, day in enumerate(dates) if day.startswith(last))
        windows[label] = lo - 1, hi
    events = []
    for number, (entry, exit_index) in enumerate(event_ranges(rows), 1):
        metrics = {a: stats(dates, books[a], entry - 1, exit_index) for a in ARMS}
        log_gap = math.log(metrics["defense"]["multiple"] / metrics["cash"]["multiple"])
        events.append(dict(event=number, entry=dates[entry], exit=dates[exit_index],
                           last_active=dates[exit_index - 1], decision=rows[entry]["signal"],
                           exit_decision=rows[exit_index]["signal"],
                           exit_state=rows[exit_index]["g_state"], held_returns=exit_index-entry,
                           log_gap=log_gap, net_gap=metrics["defense"]["multiple"] -
                           metrics["cash"]["multiple"], arms=metrics))
    indexes = {day: i for i, day in enumerate(dates)}
    fixed = {}
    for label, (start, end) in windows.items():
        sample = rows[start + 1:end + 1]
        metrics = {a: stats(dates, books[a], start, end) for a in ARMS}
        period_gap = math.log(metrics["defense"]["multiple"] / metrics["cash"]["multiple"])
        contributions = []
        for event in events:
            lo = max(start, indexes[event["entry"]] - 1)
            hi = min(end, indexes[event["exit"]])
            if hi > lo:
                log_gap = math.log((books["defense"][hi]["nav"] / books["defense"][lo]["nav"]) /
                                   (books["cash"][hi]["nav"] / books["cash"][lo]["nav"]))
                contributions.append((event["event"], log_gap))
        require(close(period_gap, math.fsum(gap for _, gap in contributions)),
                f"event attribution mismatch {label}")
        top = max(contributions, key=lambda pair: abs(pair[1]))
        biggest_win = max(contributions, key=lambda pair: pair[1])
        biggest_loss = min(contributions, key=lambda pair: pair[1])
        # Realized look-through for the 002 sleeve only, per dollar of whole mixed account.
        stock_weight = [r["close_stock"] * b["other"] / b["nav"]
                        for r, b in zip(sample, books["defense"][start + 1:end + 1]) if b["other"] > 0]
        fixed[label] = dict(arms=metrics, clock_active=sum(r["active"] for r in sample),
                            overlapped_events=len(contributions), log_gap=period_gap,
                            event_wins=sum(gap > 0 for _, gap in contributions),
                            event_losses=sum(gap < 0 for _, gap in contributions),
                            largest_abs_event=top, best_event=biggest_win, worst_event=biggest_loss,
                            log_gap_without_largest=period_gap - top[1],
                            largest_share_of_absolute=abs(top[1]) /
                            math.fsum(abs(y) for _, y in contributions),
                            mean_002_stock_weight=sum(stock_weight) / len(stock_weight))
    return windows, fixed, events


def sensitivity(rows, dates, windows):
    def outcomes(fee):
        arms = {a: book(rows, a, fee) for a in ("defense", "cash")}
        result = {}
        for label, (start, end) in windows.items():
            defense, cash = (stats(dates, arms[a], start, end) for a in arms)
            result[label] = dict(cagr_gap=defense["cagr"] - cash["cagr"],
                                 mdd_gap=defense["mdd"] - cash["mdd"],
                                 terminal_relative=defense["multiple"] / cash["multiple"] - 1)
        return result

    grid = {str(bps): outcomes(bps / 10000) for bps in (0, 17.5, 35, 70, 100)}
    roots = {}
    for label in windows:
        lo, hi = 0.0, 0.01
        before = grid["0"][label]["terminal_relative"]
        after = grid["100"][label]["terminal_relative"]
        if before * after >= 0:
            roots[label] = None
            continue
        for _ in range(23):
            mid = (lo + hi) / 2
            trial = outcomes(mid)[label]["terminal_relative"]
            if trial * before > 0:
                lo = mid
            else:
                hi = mid
        roots[label] = 10000 * (lo + hi) / 2
    return dict(common_stock_side_bps=grid, terminal_crossing_bps_in_0_to_100=roots)


def fixture():
    rows = [
        dict(date="day0", active=False, add_ratio=1.0, defense_ratio=1.0),
        dict(date="day1", active=True, add_ratio=1.0, defense_ratio=1.0),
        dict(date="day2", active=True, add_ratio=0.9, defense_ratio=1.1),
        dict(date="day3", active=False, add_ratio=1.0, defense_ratio=1.0),
    ]
    values = {}
    for arm, fee_sides in (("defense", 2), ("cash", 1)):
        # Solve for net funding from the ADD sale, whose own fee is also paid.
        result = book(rows, arm, FEE)
        received = WEIGHT * SEED / (1 + WEIGHT * fee_sides * FEE / (1 - FEE))
        require(close(result[1]["other"], received), f"front fee fixture {arm}")
        require(result[1]["other_pnl"] == 0.0 and result[2]["add_cost"] == 0.0
                and result[2]["other_cost"] == 0.0, f"clock/drift fixture {arm}")
        expected_drift = 0.25 * (1.1 if arm == "defense" else 1)
        require(close(result[2]["other"] / result[2]["nav"],
                      expected_drift / (0.75 * 0.9 + expected_drift)), f"drift fixture {arm}")
        require(close(result[3]["add"], result[2]["add"] +
                      result[2]["other"] * (1 - FEE * (fee_sides - 1)) / (1 + FEE)),
                f"return fee fixture {arm}")
        values[arm] = result
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--add-nav", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    rows = sources(args.add_nav)
    dates = [row["date"] for row in rows]
    books = {a: book(rows, a, FEE) for a in ARMS}
    windows, metrics, events = summarize(dates, rows, books)
    active_years = dict(sorted(Counter(r["date"][:4] for r in rows if r["active"]).items()))
    rules = json.loads(RULE.read_text(encoding="utf-8"))
    require(all(active_years[y] == expected for y, expected in rules["active_by_execution_year"].items()),
            "development coverage mismatch")
    stock_002 = [r for r in rows if r["active"]]
    results = dict(
        input_blob=INPUT_BLOB, source_digests=PINNED, fee_per_stock_side=FEE, target=WEIGHT,
        initial_capital=SEED, history=[dates[0], dates[-1]], matched_daily_closes=len(rows),
        compared_policy_rows=len(rows) - 1, g_clock_mismatches=0,
        closed_events=len(events), active_by_execution_year=active_years,
        unknown_closes=sum(r["original_cap"] is None for r in rows[1:]),
        hard_zero_closes=sum(r["original_cap"] == 0 for r in rows[1:]),
        event_exit_state=dict(Counter(r["exit_state"] for r in events)),
        mean_002_stock_open_on_g_clock=math.fsum(r["open_stock"] for r in stock_002) / len(stock_002),
        mean_002_stock_close_on_g_clock=math.fsum(r["close_stock"] for r in stock_002) / len(stock_002),
        windows=metrics, events=events, sensitivity=sensitivity(rows, dates, windows),
        fee_and_drift_fixture=fixture())
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "summary.json").open("w", encoding="utf-8", newline="\n") as file:
        json.dump(results, file, indent=2, sort_keys=True, allow_nan=False)
        file.write("\n")
    with (args.out / "daily-bridge.csv.gz").open("wb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as packed:
            with io.TextIOWrapper(packed, encoding="utf-8", newline="") as file:
                header = list(rows[0]) + [f"{a}_{k}" for a in ARMS for k in books[a][0]]
                writer = csv.DictWriter(file, fieldnames=header, lineterminator="\n")
                writer.writeheader()
                for i, row in enumerate(rows):
                    writer.writerow({**row, **{f"{a}_{k}": v for a in ARMS
                                               for k, v in books[a][i].items()}})
    print(json.dumps(dict(closes=len(rows), events=len(events), active=sum(active_years.values()),
                          unknown=results["unknown_closes"], hard_zero=results["hard_zero_closes"])))


if __name__ == "__main__":
    main()
