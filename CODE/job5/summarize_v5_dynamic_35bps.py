"""Compare V5 dynamic legacy fills with their matched archive and audit T+2 liabilities."""

import argparse
from bisect import bisect_right
from collections import defaultdict
from decimal import Decimal
import json
from math import isclose
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.job5.audit_2018_v5_funding import buying_power, money, post_due
from CODE.job5.replay_v5_dynamic_35bps import OUTPUT, REFERENCE, archived_reference, digest, read
from CODE.job5.run_2018_common_ledger_pilot import PREP, build_calendar
from CODE.research.job4_rotation_metrics import _benchmark, matched_benchmark_summary, performance_summary


ZERO = Decimal(0)
RATE = Decimal("0.0035")
TOL = Decimal("0.001")


def side(action):
    if "direction" in action and pd.notna(action["direction"]):
        return action["direction"]
    if action["reason"] == "EXIT":
        return "SELL"
    raise ValueError("legacy action lacks an observed side")


def grouped_actions(actions):
    result = {}
    for action in actions:
        direction = side(action)
        qty = action.get("delta_quantity")
        if qty is None or pd.isna(qty):
            qty = action["quantity"]
        key = (action["execution_date"], action["code"], direction)
        totals = result.setdefault(key, {"quantity": 0., "notional": 0., "fees": 0.})
        totals["quantity"] += abs(qty)
        totals["notional"] += action["notional"]
        totals["fees"] += action["fees"]
    return result


def compare_actions(reference, replay):
    old, new = grouped_actions(reference), grouped_actions(replay)
    changes = []
    counts = defaultdict(int)
    for key in sorted(old.keys() | new.keys()):
        base, candidate = old.get(key), new.get(key)
        if base and candidate and np.isclose(base["quantity"], candidate["quantity"], atol=1e-8, rtol=1e-10):
            continue
        day, code, direction = key
        if base is None:
            change = "ONLY_35_BPS"
        elif candidate is None:
            change = "ONLY_10_BPS"
        else:
            change = "LOWER_35_BPS" if candidate["quantity"] < base["quantity"] else "HIGHER_35_BPS"
        counts[f"{direction}_{change}"] += 1
        changes.append({"date": day, "symbol": code, "side": direction, "change": change,
                        "10_bps": base, "35_bps": candidate})
    return changes, dict(counts)


def position_difference(old, new, recorded):
    by_day = defaultdict(list)
    for label, actions in (("10", old), ("35", new)):
        for (date, code, direction), values in grouped_actions(actions).items():
            quantity = values["quantity"] * (1 if direction == "BUY" else -1)
            by_day[date].append((label, code, quantity))
    quantities = {"10": defaultdict(float), "35": defaultdict(float)}
    counts, first = 0, None
    for row in recorded:
        date = row["date"]
        for label, code, quantity in by_day.pop(date, []):
            quantities[label][code] += quantity
        codes = set(quantities["35"]) | set(row["positions"])
        for code in codes:
            if not isclose(quantities["35"][code], row["positions"].get(code, 0.), rel_tol=1e-10, abs_tol=1e-7):
                raise ValueError(f"35 bps fill quantities do not recover {date}/{code}")
        changed = [code for code in set(quantities["10"]) | codes
                   if not isclose(quantities["10"][code], quantities["35"][code], rel_tol=1e-10, abs_tol=1e-7)]
        if changed:
            counts += 1
            if first is None:
                first = {"date": date, "positions": [
                    {"symbol": code, "quantity_10": quantities["10"][code], "quantity_35": quantities["35"][code]}
                    for code in sorted(changed)]}
    if by_day:
        raise ValueError("position evidence does not span every fill")
    return {"days_with_changed_positions": counts, "first": first}


def settlement_shadow(daily, actions, calendar):
    """Post the frozen legacy fills, and test a lower bound on preopen cash needed."""
    bank, pending = Decimal(1000000), {}
    by_day = defaultdict(list)
    for action in actions:
        by_day[action["execution_date"]].append(action)
    rows, funding_cases = [], {"confirmed_net": [], "settled_cash": []}
    first_buy = None
    for day in daily:
        date = day["date"]
        before = [due for due in pending if due < date]
        if before:
            bank = post_due(pending, bank, max(before))
        due = calendar[bisect_right(calendar, date) + 1]
        net = buying_power(bank, pending, due)
        settled = buying_power(bank, pending, due, settled=True)
        debit, credit = ZERO, ZERO
        fills = by_day.pop(date, [])
        for action in fills:
            notional = money(action["notional"])
            fee = money(action["fees"])
            if abs(notional * RATE - fee) > TOL:
                raise ValueError(f"35 bps fee differs on {date}")
            if side(action) == "BUY":
                debit += notional + fee
                if first_buy is None:
                    first_buy = {k: action[k] for k in ("execution_date", "decision_date", "code", "price",
                                                       "notional", "fees", "delta_quantity", "reason")}
            else:
                credit += notional - fee
        observation = {"date": date, "due": due, "preopen_bank": str(bank),
                       "legacy_filled_buy_cash": str(debit), "legacy_filled_sell_cash": str(credit),
                       "confirmed_net": str(net), "settled_cash": str(settled)}
        for name, power in (("confirmed_net", net), ("settled_cash", settled)):
            if debit > power + TOL:
                funding_cases[name].append(observation | {"minimum_shortfall": str(debit - power)})
        if fills:
            prior_credit, prior_debit = pending.get(due, (ZERO, ZERO))
            pending[due] = (prior_credit + credit, prior_debit + debit)
        bank = post_due(pending, bank, date)
        receivable = sum((r for r, _ in pending.values()), ZERO)
        payable = sum((p for _, p in pending.values()), ZERO)
        economic = bank + receivable - payable
        if abs(economic - money(day["cash"])) > TOL:
            raise ValueError(f"settlement shadow cash does not reconcile on {date}")
        rows.append(observation | {"bank_at_close": str(bank), "receivable": str(receivable),
                                   "payable": str(payable), "economic_cash": str(economic)})
    if by_day:
        raise ValueError("legacy fills outside matched daily clock")
    return rows, {
        "status": "T2_ORDER_REPLAY_UNVERIFIED",
        "basis": "Settled accounting of legacy fills only; actual buy cash is a lower bound for preopen reservation.",
        "first_affected_order": first_buy,
        "first_affected_input": "Legacy V5 uses execution-day open to determine tradability, mark holdings and size fractional fills. Retained carrier has no independently frozen preopen limit, eligibility, integer quantity or complete rejected/unfilled order tape.",
        "confirmed_net_scope": "Credits are modeled from prior matched fills only. A broker confirmation time is not established.",
        "lower_bound_failures": {name: {"sessions": len(items), "first": items[0] if items else None}
                                 for name, items in funding_cases.items()},
        "cutoff": rows[-1],
        "outstanding_by_due": {date: {"receivable": str(r), "payable": str(p)}
                               for date, (r, p) in sorted(pending.items())},
        "first_required_change": "Provide preopen executable inputs before computing positions under either funding policy.",
    }


def stats(daily, benchmark):
    source = performance_summary(daily, {}, initial=1000000.)
    keep = ("terminal_wealth", "mdd", "sessions", "annual", "fees", "two_sided_turnover_notional",
            "actions", "max_daily_actions", "mean_holdings", "max_holdings", "capital_utilization")
    metrics = {key: source[key] for key in keep}
    metrics["terminal_multiple"] = source["terminal_wealth"] / 1000000.
    paired = matched_benchmark_summary(daily, benchmark)
    full = len(daily) == 2194 and daily.date.iloc[-1] == "2025-12-31"
    metrics["cagr"] = source["same_chain_cagr"] if full else None
    metrics["benchmark"] = {"annual": paired["annual"], "terminal_multiple": paired["terminal_factor"],
                            "cagr": paired["same_chain_cagr"] if full else None,
                            "mdd": float((benchmark.normalized_nav / benchmark.normalized_nav.cummax() - 1).min()),
                            "basis": "Canonical gross reinvested 0050 total-return index on identical sessions; five verified suspension carries on the full calendar."}
    metrics["annual_difference"] = {year: value - paired["annual"][year]
                                    for year, value in source["annual"].items()}
    return metrics


def save(path, obj):
    data = json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"
    path.write_text(data, encoding="utf-8", newline="\n")
    return digest(path)


def summarize(repo, out):
    if not out.is_relative_to(repo / "DATA/local"):
        raise ValueError("research evidence output must stay under DATA/local")
    raw_path = out / "legacy-replay.json"
    raw = read(raw_path)
    archive = read(repo / REFERENCE)
    reference = archived_reference(repo, archive, 10)
    dates = reference["daily"].date
    if len(dates) != 2194 or dates.iloc[0] != "2017-01-03" or dates.iloc[-1] != "2025-12-31":
        raise ValueError("archived V5 clock differs")
    actual = pd.DataFrame(raw["daily"])
    old = reference["daily"].iloc[:len(actual)].reset_index(drop=True)
    if not actual.date.equals(old.date):
        raise ValueError("legacy replays differ in their shared dates")
    old_actions = reference["actions"].loc[reference["actions"].execution_date.le(actual.date.iloc[-1])]
    benchmark = _benchmark(repo, dates).iloc[:len(actual)].reset_index(drop=True)
    calendar = build_calendar(dates, read(repo / PREP)["settlement_calendar"])
    previous_fills = old_actions.to_dict("records")
    changes, counts = compare_actions(previous_fills, raw["actions"])
    positions = position_difference(previous_fills, raw["actions"], raw["positions_by_date"])
    shadow_rows, funding = settlement_shadow(raw["daily"], raw["actions"], calendar)
    files = {"legacy-replay.json": digest(raw_path),
             "action-path-difference.json": save(out / "action-path-difference.json", changes),
             "t2-settlement-shadow.json": save(out / "t2-settlement-shadow.json", shadow_rows)}
    altered = actual.loc[actual.holdings.ne(old.holdings) | actual.stock_fraction.sub(old.stock_fraction).abs().gt(1e-9)]
    evidence = {"uses_2026_outcomes": False, "qualification": "RETAINED_JOB4_PIT_PROXY_RESEARCH_ONLY",
                "cell": raw["cell"], "35_bps_failure": raw["failure"], "10_bps_parity": raw["parity_10"],
                "shared_window": {"first": actual.date.iloc[0], "last": actual.date.iloc[-1], "sessions": len(actual)},
                "10_bps_archived": stats(old, benchmark), "35_bps_legacy_dynamic": stats(actual, benchmark),
                "trade_rows": {"10_bps_archived": len(old_actions), "35_bps_legacy_dynamic": len(raw["actions"])},
                "path_difference": {"changed_groups": len(changes), "counts": counts,
                                    "changed_holdings_or_exposure_days": len(altered),
                                    "first_changed_holdings_or_exposure": None if altered.empty else altered.date.iloc[0],
                                    "first_changed_fills": changes[:10]},
                "positions_from_fills": positions,
                "t2": funding, "source_sha256": raw["source_sha256"], "output_sha256": files,
                "archived_reference_hashes": {item["path"]: item["sha256"] for item in archive["artifacts"]
                                              if Path(item["path"]).name in ("daily.csv.gz", "actions.csv.gz")},
                "formal_2018_start": "BLOCKED_ORIGINAL_MAIN_AND_SELECT075_AT_2017-12-29",
                "formal_paired_path_break": "2023-05-25_UNKNOWN",
                "prior_funding_and_gap_audit": "d4ff669cf4b1d74a0b410e7b16db368c58f1f12d"}
    save(out / "dynamic-replay-summary.json", evidence)
    print(json.dumps({k: evidence[k] for k in ("shared_window", "35_bps_failure", "10_bps_parity",
                                               "10_bps_archived", "35_bps_legacy_dynamic", "trade_rows",
                                               "path_difference", "t2")}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    repo = args.repo.resolve()
    summarize(repo, (repo / args.out).resolve())


if __name__ == "__main__":
    main()
