"""Job 5 bounded common ledger and source-coverage audit (no full account replay)."""

import argparse
from copy import deepcopy
from dataclasses import asdict
from datetime import date, timedelta
from decimal import Decimal
import json
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from CODE.job5.execution import ExecutionPolicy, Order, observe_tickets, plan_tickets
from CODE.job5.prepare_2018_comparison_inputs import (
    ACTIVATION, BENCHMARK, FIRST, PIN, RAPID, digest, git_file, read, require, sha256,
)
from CODE.job5.research_35bps_foreign_flow import BENCH
from CODE.rapid20.d46_proxy_replay import _CANDIDATES
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from tools.job_authority import markdown_contract


ANCHOR = "2017-12-29"
SIGNAL_END = "2018-01-12"
END = "2018-02-21"
EXTENSION_END = "2018-03-30"
Q1_END = "2018-05-07"
FY_SIGNAL_END = "2018-12-28"
FY_END = "2019-02-13"
PILOT_EVIDENCE = Path("RESULTS/JOB5-2018-35BPS-COMMON-LEDGER-PILOT-20261109/EVIDENCE")
EXTENSION_EVIDENCE = Path("RESULTS/JOB5-2018-35BPS-COMMON-LEDGER-EXTENSION-20261109/EVIDENCE")
Q1_EVIDENCE = Path("RESULTS/JOB5-2018-35BPS-COMMON-LEDGER-Q1-20261109/EVIDENCE")
CAPACITY = 0.01
PREP = "RESULTS/JOB5-2018-35BPS-REPLAY-PREP-20261108/EVIDENCE/replay-prep.json"
EARLY_ARCHIVE = "01_Raw_Market_2017_2021.zip"
LATE_ARCHIVE = "02_Raw_Market_2022_2025.zip"
FEE = 0.0035
INITIAL = 1_000_000
EXIT_RULE = "D46-MAX-T40-20BD"


def previous_civil_day(day):
    return (date.fromisoformat(day) - timedelta(days=1)).isoformat()


def money(value):
    return Decimal(str(value))


def near(actual, expected, note):
    require(math.isclose(actual, expected, rel_tol=0, abs_tol=1e-6), note)


def json_value(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value))


def build_calendar(dates, evidence):
    sources = evidence["official_settlement_sources"]
    calendar = sorted(set(dates) | {d for source in sources.values() for d in source["settlement_only"]}
                      | set(evidence["tail"]["due_dates"].values()))
    require(digest("\n".join(calendar).encode()) == evidence["settlement_dates_sha256"],
            "PREP settlement calendar differs")
    return calendar


def load_inputs(repo, root, prep, end=END):
    binding = prep["target_binding"]
    bound = repo / "DATA/local/job5-replay-prep/003-targets-bound.npz"
    require(sha256(bound) == binding["bound_file_sha256"], "PREP target copy differs")
    panel_path = root / "cache/history_ca_aligned.npz"
    require(sha256(panel_path) == binding["inputs_sha256"]["cache/history_ca_aligned.npz"], "003 panel changed")
    with np.load(bound, allow_pickle=False) as z:
        dates = z["dates"].tolist()
        codes = z["codes"]
        left, right = dates.index(ANCHOR), dates.index(end) + 1
        weights = z["targets"][left:right]
    with np.load(panel_path, allow_pickle=False) as z:
        require(z["dates"].tolist() == dates and np.array_equal(z["codes"], codes), "PREP-bound axes differ")
        actions = z["actions"][left:right]
        native_bars = np.stack([z[k][left:right] for k in ("open", "high", "low", "close")], axis=-1)
        native_volume = z["volume"][left:right]
    profiles = json.loads(git_file(root, f"MODEL/{ACTIVATION}/strategies.json"))["strategies"]
    first_day = prep["003_first_day"]
    require({key: val["id"] for key, val in profiles.items()} ==
            {key: val["id"] for key, val in first_day["pinned_profiles"].items()}, "003 profile identity differs")
    for path, expected in first_day["pinned_code_sha256"].items():
        require(sha256(root / path) == expected, f"003 executable changed: {path}")
    cache = root / "c1_risk_2341_20261014/historical_features.npz"
    require(sha256(cache) == first_day["feature_cache_sha256"], "003 risk cache changed")
    with np.load(cache, allow_pickle=False) as z:
        features = {k: z[k][left:right] for k in z.files}
    calendar = build_calendar(dates, prep["settlement_calendar"])
    sys.path.insert(0, str(root / ACTIVATION))
    import engine_activation
    import execution_policy

    return (dates[left:right], codes, weights, actions, native_bars, native_volume, profiles, features,
            calendar, left, engine_activation, execution_policy)


def build_bars(market, days, codes):
    columns = ["open", "high", "low", "close", "volume"]
    frame = market.loc[market.date.between(days[0], days[-1]) & market.code.isin(codes), ["date", "code", *columns]]
    require(not frame.duplicated(["date", "code"]).any(), "duplicated common-market quote")
    axes = pd.MultiIndex.from_product([days, codes], names=["date", "code"])
    values = frame.set_index(["date", "code"]).reindex(axes)[columns].to_numpy(float)
    return values.reshape(len(days), len(codes), len(columns))


def g_by_date(repo, days):
    years = sorted({day[:4] for day in days})
    paths = [repo / f"DATA/derived/job4_capital_rotation_20261002/book_{year}.csv.gz" for year in years]
    columns = ["date", "G_state", "G_source_cap", "G_deployable_cap", "G_missing_fail_closed", "source_cutoff"]
    frames = [pd.read_csv(p, usecols=columns, dtype={"G_state": str}).drop_duplicates() for p in paths]
    rows = pd.concat(frames, ignore_index=True).loc[lambda f: f.date.isin(days)]
    require(not rows.date.duplicated().any() and set(rows.date) == set(days) and
            rows.source_cutoff.eq("DATE_CLOSE").all(), "incumbent G decision coverage incomplete")
    return rows.set_index("date").to_dict("index"), paths


def market_actions(repo):
    folder = repo / "DATA/raw/monster50_pit/TWSE/ex_right"
    paths = sorted(folder.glob("*/*_ex_right_events.csv"))
    require(len(paths) == 9, "2017–2025 event isolation sources missing")
    events = pd.concat([pd.read_csv(p, usecols=["event_date", "code"], dtype=str) for p in paths], ignore_index=True)
    require(events.event_date.max() <= "2025-12-31", "sealed events")
    return events, paths


def audit_coverage(repo, archives, events, old, first_market):
    """Read annual denominators once; stop at the first actual replay discontinuity."""
    results, hashes = [], {}
    expected_last = "2025-12-31"
    for year in range(2018, 2026):
        current = first_market if year == 2018 else load_nested_yearly_market_csv(archives[year >= 2022], year)
        prior = old.sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
        old = current
        context = pd.concat([prior, current], ignore_index=True)
        session_path = repo / RAPID / f"sessions_{year}.csv"
        parent_path = repo / RAPID / f"parent_{year}.csv.gz"
        sessions = sorted(pd.read_csv(session_path, dtype=str)["date"].tolist())
        saved = pd.read_csv(parent_path, usecols=["date", "code"], dtype=str)
        saved_by_day = {day: sorted(x.code.tolist()) for day, x in saved.groupby("date")}
        features = build_proxy_feature_rows(context, events.loc[events.event_date.le(f"{year}-12-31")])
        features = features.loc[features.date.dt.year.eq(year)].copy()
        features["pit_valid"] = np.isfinite(features[list(FEATURE_COLUMNS)]).all(axis=1)
        features["lane"] = "RAPID_ONLY_V2"
        signals = generate_frozen_candidates(features)
        signals["date"] = signals.signal_date.dt.strftime("%Y-%m-%d")
        found = {day: sorted(x.code.tolist()) for day, x in signals.groupby("date")}
        sources = current.date.value_counts().to_dict()
        feature_counts = features.assign(date=features.date.dt.strftime("%Y-%m-%d")).groupby("date").agg(
            features=("code", "size"), valid=("pit_valid", "sum"))
        clean = features.loc[features.pit_valid & features.ca_quarantine_clean, "date"].dt.strftime("%Y-%m-%d").value_counts()
        hashes.update({p.relative_to(repo).as_posix(): sha256(p) for p in (session_path, parent_path)})
        for day in sorted(set(sessions) | set(sources) | set(saved_by_day)):
            count = int(clean.get(day, 0))
            row = {"date": day, "raw_rows": int(sources.get(day, 0)), "ca_clean_valid": count,
                   "features": int(feature_counts.loc[day, "features"]) if day in feature_counts.index else 0,
                   "candidate_count": len(found.get(day, [])), "historical_version": "UNKNOWN"}
            if day not in sessions or not row["raw_rows"] or not count:
                row["status"] = "UNCOVERED_OR_NO_EVALUABLE_DENOMINATOR"
                row["candidate_count"] = None
            elif found.get(day, []) != saved_by_day.get(day, []):
                row.update(status="PARENT_MEMBERSHIP_MISMATCH", regenerated=found.get(day, []), saved=saved_by_day.get(day, []))
            else:
                row["status"] = "CANDIDATES" if row["candidate_count"] else "EVALUATED_ZERO_IN_PROXY"
            results.append(row)
            if row["status"] in ("UNCOVERED_OR_NO_EVALUABLE_DENOMINATOR", "PARENT_MEMBERSHIP_MISMATCH"):
                expected_last = results[-2]["date"] if len(results) > 1 else None
                current_codes = set(current.loc[current.date.eq(day), "code"])
                prior_codes = set(current.loc[current.date.eq(expected_last), "code"])
                next_day = next((value for value in sessions if value > day), None)
                next_codes = set(current.loc[current.date.eq(next_day), "code"])
                row["denominator_diagnosis"] = {
                    "current_codes": len(current_codes), "previous_session": expected_last,
                    "previous_codes": len(prior_codes), "missing_vs_previous": len(prior_codes - current_codes),
                    "new_vs_previous": len(current_codes - prior_codes), "next_session": next_day,
                    "next_raw_codes": len(next_codes),
                    "0050_raw": "OBSERVED" if "0050" in current_codes else "MISSING",
                    "2330_raw": "OBSERVED" if "2330" in current_codes else "MISSING",
                    "0050_independent_benchmark_row_available": day in set(pd.read_csv(repo / BENCH, usecols=["date"])["date"]),
                }
                return results, hashes, expected_last
    require(results[-1]["date"] == expected_last and len(results) == 1948, "coverage end or denominator changed")
    return results, hashes, expected_last


class Ledger:
    def __init__(self, name, engine, calendar, codes, policy):
        self.name = name
        self.book = engine.SettlementBook(INITIAL, calendar)
        self.engine = engine
        self.policy = policy
        self.codes = codes.tolist()
        self.index = {code: i for i, code in enumerate(codes)}
        self.qty = np.zeros(len(codes), dtype=int)
        self.marks = np.full(len(codes), np.nan)
        self.seen = np.full(len(codes), "", dtype="<U10")
        self.dividends = {}
        self.daily, self.tickets, self.settlements, self.rights, self.gaps = [], [], [], [], []
        self.nav = INITIAL

    def marked(self):
        return float(np.nansum(self.qty * self.marks))

    def economic(self):
        return self.book.economic_cash + sum(self.dividends.values())

    def advance(self, day, phase):
        self.settlements.extend(row | {"phase": phase} for row in self.book.advance(day))

    def record_fill(self, day, signal, ticket, filled, price, price_source, reason):
        i = self.index[ticket.symbol]
        due = self.book.due_date(day)
        fee = 0.0
        if filled:
            require(price is not None and (price <= float(ticket.limit) + 1e-8 if ticket.side == "BUY"
                                          else price >= float(ticket.limit) - 1e-8), "fill crossed frozen limit")
            fee = float(self.policy.fee(money(price) * filled))
            signed = filled if ticket.side == "BUY" else -filled
            self.qty[i] += signed
            require(self.qty[i] >= 0, "sell exceeds held shares")
            self.book.add(due, -signed * price - fee)
        row = asdict(ticket) | {"date": day, "signal_date": signal, "filled": filled,
                                "price": price if filled else None, "fee": fee,
                                "due": due if filled else None, "price_source": price_source,
                                "status": "FILLED" if filled == ticket.shares else "PARTIAL" if filled else "UNFILLED",
                                "reason": reason}
        self.tickets.append(row)
        return row

    def record_dividend(self, day, event):
        count = int(self.qty[self.index["0050"]])
        if event and count:
            amount = float(event["per_share"] * count)
            pay = event["payment_date"]
            self.dividends[pay] = self.dividends.get(pay, 0.0) + amount
            self.rights.append({"date": day, "payment_date": pay, "symbol": "0050", "shares": count,
                                "amount": amount, "event": "EX_DATE_RECEIVABLE"})
            return amount
        return 0.0

    def record_unknown_rights(self, day, code, shares, **evidence):
        self.gaps.append({"date": day, "symbol": code, "shares": shares,
                          "status": "RIGHTS_UNKNOWN", "amount": None} | evidence)
        return self.gaps[-1]

    def close(self, day, prev_qty, prev_mark, prev_economic, old_tickets, quotes, entitled, cutoff, g):
        self.advance(day, "CLOSE")
        paid = self.dividends.pop(day, 0.0)
        if paid:
            self.book.bank_cash += paid
            self.rights.append({"date": day, "amount": paid, "event": "DIVIDEND_PAYMENT"})
        observed = np.isfinite(quotes) & (quotes > 0)
        self.marks[observed] = quotes[observed]
        self.seen[observed] = day
        trades = self.tickets[old_tickets:]
        trade_cash = sum((1 if t["side"] == "SELL" else -1) * t["filled"] * (t["price"] or 0) - t["fee"] for t in trades)
        near(self.economic(), prev_economic + trade_cash + entitled, f"{self.name}/{day} cash does not reconcile")
        near(self.book.economic_cash, self.book.bank_cash + self.book.receivables - self.book.payables,
             f"{self.name}/{day} T+2 does not reconcile")
        expected_qty = prev_qty.copy()
        for t in trades:
            expected_qty[self.index[t["symbol"]]] += t["filled"] * (1 if t["side"] == "BUY" else -1)
        require(np.array_equal(self.qty, expected_qty), f"{self.name}/{day} inventory does not reconcile")
        marks = np.nan_to_num(self.marks, nan=0.0)
        price_move = float(np.sum(prev_qty * (marks - np.nan_to_num(prev_mark, nan=0.0))))
        trade_mark = float(np.sum((self.qty - prev_qty) * marks))
        nav = self.economic() + self.marked()
        near(nav, self.nav + trade_cash + entitled + price_move + trade_mark, f"{self.name}/{day} NAV does not reconcile")
        self.nav = nav
        self.daily.append({"date": day, "nav_proxy": nav, "bank": self.book.bank_cash,
                           "trade_receivable": self.book.receivables, "trade_payable": self.book.payables,
                           "dividend_receivable": sum(self.dividends.values()), "marked_holdings": self.marked(),
                           "holdings": {self.codes[i]: {"shares": int(self.qty[i]), "mark": float(self.marks[i]),
                                                       "mark_date": str(self.seen[i])} for i in np.flatnonzero(self.qty)},
                           "fees": sum(t["fee"] for t in trades), "cutoff_buy_intents": cutoff, "G": g})


def safe_mark(book, index, signal):
    return book.seen[index] == signal and np.isfinite(book.marks[index]) and book.marks[index] > 0


def price_orders(book, day, signal, batch, meta, bars, funding, path, capacity, benchmark, odd_proxy=False):
    """Price the frozen common tickets on native event clocks; settle only clipped fills."""
    before = deepcopy(book.book)
    shadow = book.qty.astype(float)
    engine = book.engine
    raw = []
    for ordinal, ticket in enumerate(batch.tickets):
        i = book.index[ticket.symbol]
        if not safe_mark(book, i, signal) or meta.get(ticket.symbol, {}).get("action_block"):
            continue
        mark = book.marks[i]
        raw.append({"index": i, "code": ticket.symbol, "side": ticket.side, "quantity": ticket.shares,
                    "limit_price": float(ticket.limit), "lower_limit": engine.round_price(mark * .9, "SELL", ticket.symbol),
                    "upper_limit": engine.round_price(mark * 1.1, "BUY", ticket.symbol),
                    "integer_ticket_proxy": True, "preopen_funded": True, "ordinal": ordinal,
                    "ticket_id": ordinal, "venue": "BOARD" if ticket.lot == "ROUND" else "ODD_AFTERHOURS"})
    dry = engine.execute_batch(raw, bars[:, :4], bars[:, 4], shadow, before, day, FEE, path, funding)
    quotes = {x["ticket_id"]: (float(x["price"]), x["price_source"], x["event_time"]) for x in dry}
    status = {x["ticket_id"]: x["status"] for x in raw}
    observed_odd = next(row for row in benchmark["fills"] if row["lot"] == "ODD")
    for ordinal, ticket in enumerate(batch.tickets):
        if (day == FIRST and ticket.symbol == "0050" and ticket.lot == "ODD" and
                not odd_proxy and status.get(ordinal) not in (None, "INVALID_BAR", "LOCKED_LIMIT")):
            odd = float(observed_odd["price"])
            if (ticket.side == "BUY" and odd <= float(ticket.limit)) or (ticket.side == "SELL" and odd >= float(ticket.limit)):
                quotes[ordinal] = (odd, "OBSERVED_0050_ODD_AUCTION", 4.0)
            else:
                quotes.pop(ordinal, None)
                status[ordinal] = "ODD_LIMIT"
    fills = {}
    used = {}
    for ordinal in sorted(range(len(batch.tickets)), key=lambda i: (quotes.get(i, (0, "", math.inf))[2], i)):
        ticket = batch.tickets[ordinal]
        price, source, _ = quotes.get(ordinal, (None, None, None))
        filled = ticket.shares if price is not None else 0
        if filled and capacity is not None:
            volume = int(observed_odd["daily_volume_or_proxy"]) if source == "OBSERVED_0050_ODD_AUCTION" else bars[book.index[ticket.symbol], 4]
            key = (ticket.symbol, source == "OBSERVED_0050_ODD_AUCTION")
            available = max(0, math.floor(volume * capacity) - used.get(key, 0))
            if ticket.lot == "ROUND":
                available = available // 1000 * 1000
            filled = min(filled, available)
            used[key] = used.get(key, 0) + filled
        fills[ordinal] = (filled, price, source,
                          "CAPACITY" if price is not None and filled < ticket.shares else
                          status.get(ordinal, "STALE_MARK_OR_ACTION"))
    checks = observe_tickets(batch, {i: row[0] for i, row in fills.items()})
    for i, ticket in enumerate(batch.tickets):
        book.record_fill(day, signal, ticket, *fills[i])
    return checks


class Radar:
    """A pilot sizing and causal D46 adapter for the retained Radar signals."""

    def __init__(self, signals, g):
        self.signals = signals
        self.g = g
        self.lots = {}
        self.exit = _CANDIDATES[EXIT_RULE]

    def orders(self, ledger, signal, confirmed):
        g = self.g[signal]
        cap = float(g["G_deployable_cap"])
        if g["G_missing_fail_closed"] or not np.isfinite(cap):
            cap = 0.0
        room = ledger.nav * cap
        excess = max(0., ledger.marked() - room)
        orders = []
        held = sorted(np.flatnonzero(ledger.qty), key=lambda i: (-ledger.qty[i] * ledger.marks[i], ledger.codes[i]))
        for i in held:
            code = ledger.codes[i]
            qty = int(ledger.qty[i])
            mark = float(ledger.marks[i])
            g_exit = excess > 1e-6
            due = self.lots[code]["release"] is not None
            if not due and not g_exit:
                continue
            # Once a D46 event is released it stays due until the shares sell.
            shares = qty if due else min(qty, math.ceil(excess / mark))
            excess -= shares * mark
            valid = safe_mark(ledger, i, signal)
            limit = money(ledger.engine.round_price(mark * .9, "SELL", code)) if valid else None
            orders.append(Order(code, "SELL", shares, limit, 1000, forced=g_exit,
                                preopen_block_reason=None if valid else "STALE_PRIOR_MARK"))
        available = min(float(confirmed), max(0., room - ledger.marked()))
        picks = self.signals.get(signal, ())
        unavailable = []
        for code in picks:
            if code not in ledger.index:
                unavailable.append({"symbol": code, "status": "OUTSIDE_VERIFIED_EXECUTION_AXIS"})
                continue
            i = ledger.index[code]
            if ledger.qty[i]:
                continue
            if not safe_mark(ledger, i, signal):
                unavailable.append({"symbol": code, "status": "NO_OBSERVED_SIGNAL_CLOSE"})
                continue
            limit = money(ledger.engine.round_price(ledger.marks[i] * 1.10, "BUY", code))
            shares = int(money(available / len(picks)) // (limit + ledger.policy.fee(limit)))
            if shares:
                orders.append(Order(code, "BUY", shares, limit, 1000))
        state = {"state": g["G_state"], "effective_cap": cap, "source_day": signal}
        if unavailable:
            state["unavailable_signal_keys"] = unavailable
        return orders, state

    def observe_close(self, ledger, day, bar, trades):
        for code in list(self.lots):
            if not ledger.qty[ledger.index[code]]:
                del self.lots[code]
        for code in sorted({t["symbol"] for t in trades if t["side"] == "BUY" and t["filled"]}):
            entries = [t for t in trades if t["symbol"] == code and t["side"] == "BUY" and t["filled"]]
            count = sum(t["filled"] for t in entries)
            self.lots[code] = {"entry": day, "price": sum(t["filled"] * t["price"] for t in entries) / count,
                               "observed_sessions": 0, "release": None}
        for code, lot in self.lots.items():
            i = ledger.index[code]
            if not np.all(np.isfinite(bar[i])) or np.any(bar[i] <= 0) or lot["release"]:
                continue
            lot["observed_sessions"] += 1
            target = day > lot["entry"] and bar[i, 1] >= lot["price"] * (1 + self.exit["target"])
            if target or lot["observed_sessions"] >= self.exit["max_hold"]:
                lot["release"] = day
                ledger.rights.append({"date": day, "event": "D46_RELEASE_AFTER_CLOSE", "symbol": code,
                                      "trigger": "TARGET" if target else "MAX_OBSERVED_SESSIONS",
                                      "entry": lot["entry"], "entry_price": lot["price"],
                                      "observed_sessions": lot["observed_sessions"]})


def profile_orders(ledger, planner, risk, setting, target, step, signal, day, confirmed, signal_end=SIGNAL_END):
    cfg = setting["cfg"]
    if risk is not None:
        target, cfg, _ = risk.decide(step, target, ledger.nav, cfg)
    budget = int(cfg.get("action_budget", cfg["max_orders"]))
    config = cfg | {"max_orders": budget, "outer_ticket_cap": cfg["max_orders"]}
    raw = planner.plan(ledger.qty, ledger.marks, ledger.economic(), target, FEE, config, budget, confirmed, day)
    allowed = []
    cutoff = []
    for item in raw:
        code, side, i = item["code"], item["side"], item["index"]
        if side == "BUY" and signal > signal_end:
            cutoff.append({"symbol": code, "shares": int(item["quantity"]), "held_add": bool(ledger.qty[i])})
        elif int(item["quantity"]) > 0:
            valid = safe_mark(ledger, i, signal)
            limit = money(item["limit_price"]) if valid else None
            allowed.append(Order(code, side, int(item["quantity"]), limit, 1000,
                                 preopen_block_reason=None if valid else "STALE_PRIOR_MARK"))
    return allowed, cutoff


def actual_events(repo, benchmark, actions, end=END):
    index = pd.read_csv(repo / BENCH, dtype=str).set_index("date")
    dividends = {}
    for event in benchmark["cash_dividends"]:
        day = event["ex_date"]
        if FIRST <= day <= end:
            dividends[day] = {"per_share": money(index.at[day, "cash_dividend"]),
                              "payment_date": event["payment_date"]}
    day_groups = actions.loc[actions.event_date.between(FIRST, end)].groupby("event_date")
    event_codes = {day: set(frame.code) for day, frame in day_groups}
    require(index.loc[FIRST:end, "split_ratio"].astype(float).eq(1).all(),
            "unexpected 0050 split requires an explicit ledger event")
    return index, dividends, event_codes


def benchmark_fills(ledger, day, signal, benchmark, plan):
    by_lot = {row["lot"]: row for row in benchmark["fills"]}
    fills = {}
    for i, ticket in enumerate(plan.tickets):
        source = by_lot[ticket.lot]
        require(ticket.shares == source["submitted"], "benchmark ticket count changed")
        row = ledger.record_fill(day, signal, ticket, source["shares"], float(source["price"]),
                                 "REUSED_0050_BENCHMARK", "PREP_REUSE")
        near(row["fee"], float(source["fee"]), "benchmark ticket fee changed")
        fills[i] = source["shares"]
    near(ledger.book.payables, float(benchmark["total_purchase_payable"]), "benchmark payable changed")
    require(ledger.book.due_date(day) == benchmark["settlement_session"], "benchmark due date changed")
    return observe_tickets(plan, fills)


def replay(name, inputs, policy, raw, prep, events, g, benchmark, setting=None,
           capacity=CAPACITY, path="OHLC", settled_sensitivity=False, odd_proxy=False,
           signal_end=SIGNAL_END):
    days, codes, weights, actions, native_bars, _, _, features, calendar, offset, engine, execution = inputs
    index, dividends, event_codes = events
    ledger = Ledger(name, engine, calendar, codes, policy)
    radar = None
    planner = risk = None
    native_funding = "preopen"
    if name == "Rapid20":
        signals = {}
        for key in prep["002_research_candidate"]["candidate_keys"]:
            require(FIRST <= key["signal_date"] <= signal_end, "Rapid20 signal out of scope")
            signals.setdefault(key["signal_date"], []).append(key["code"])
        radar = Radar(signals, g)
    elif setting is not None:
        planner = execution.Planner(codes, setting["policy"])
        native_funding = setting["funding"]
        if setting["risk"]:
            risk = execution.LocalRisk(features, codes, setting["risk"], offset=offset)
            risk.decide(0, np.zeros(len(codes)), INITIAL, setting["cfg"])
    funding = "settled" if settled_sensitivity else native_funding
    bars = raw.copy()
    # 0050 is the one official mark series here. Exchange volume is retained.
    etf = ledger.index["0050"]
    for k, day in enumerate(days):
        bars[k, etf, 3] = float(index.at[day, "close"])
    at_anchor = np.isfinite(bars[0, :, 3]) & (bars[0, :, 3] > 0)
    ledger.marks[at_anchor] = bars[0, at_anchor, 3]
    ledger.seen[at_anchor] = ANCHOR
    comparisons = []
    for k, day in enumerate(days[1:], start=1):
        signal = days[k - 1]
        before = previous_civil_day(day)
        ledger.advance(before, "BEFORE_OPEN")
        due = ledger.book.due_date(day)
        confirmed = money(ledger.book.available(due, "settled" if funding == "settled" else "net"))
        prev_qty, prev_mark = ledger.qty.copy(), ledger.marks.copy()
        prev_economic, offset_ticket = ledger.economic(), len(ledger.tickets)
        cutoff, state, orders = [], None, []
        if name == "0050" and day == FIRST:
            qty = sum(row["submitted"] for row in benchmark["fills"])
            orders = [Order("0050", "BUY", qty, money(benchmark["purchase_limit"]), 1000)]
        elif radar is not None:
            orders, state = radar.orders(ledger, signal, confirmed)
        elif planner is not None:
            orders, cutoff = profile_orders(ledger, planner, risk, setting, weights[k - 1], k,
                                             signal, day, float(confirmed), signal_end)
        plan = plan_tickets(policy, orders, confirmed)
        require(plan.reserved_buying_power <= confirmed, "reserved more than preopen confirmed buying power")
        factor = actions[k]
        flagged = ~np.isclose(factor, 1.0, rtol=1e-12, atol=0.)
        require(np.isfinite(factor).all() and np.all(factor > 0), "unknown action factor must not default to one")
        observed_events = event_codes.get(day, set())
        meta = {ticket.symbol: {"action_block": (flagged[ledger.index[ticket.symbol]] or ticket.symbol in observed_events)}
                for ticket in plan.tickets}
        for i in np.flatnonzero(prev_qty):
            code = ledger.codes[i]
            if code == "0050" and day in dividends:
                # Isolated same-start comparison. The native factor changes
                # synthetic units; do not also pay a cash dividend to them.
                mark = bars[k, i, 3]
                amount = float(dividends[day]["per_share"] * int(prev_qty[i]))
                native_mark = native_bars[k, i, 3]
                comparisons.append({"date": day, "symbol": code, "prior_integer_shares": int(prev_qty[i]),
                                    "cash_receivable": amount, "synthetic_factor": float(factor[i]),
                                    "common_mark": mark, "native_mark": native_mark,
                                    "cash_rights_value": prev_qty[i] * mark + amount,
                                    "synthetic_value_without_cash": prev_qty[i] * factor[i] * native_mark})
            elif flagged[i] or code in observed_events:
                ledger.record_unknown_rights(day, code, int(prev_qty[i]), action_factor=float(factor[i]),
                                             twse_event_row=code in observed_events)
        entitled = ledger.record_dividend(day, dividends.get(day))
        if name == "0050" and day == FIRST:
            execution_check = benchmark_fills(ledger, day, signal, benchmark, plan)
        else:
            execution_check = price_orders(ledger, day, signal, plan, meta, bars[k], funding, path, capacity,
                                           benchmark, odd_proxy=odd_proxy)
        if radar is not None:
            radar.observe_close(ledger, day, bars[k], ledger.tickets[offset_ticket:])
        ledger.close(day, prev_qty, prev_mark, prev_economic, offset_ticket, bars[k, :, 3], entitled, cutoff, state)
        ledger.daily[-1].update(signal_date=signal, confirmed_buying_power=float(confirmed),
                                reserved_buying_power=float(plan.reserved_buying_power), settlement_due=due,
                                ticket_checks=execution_check,
                                deferred=[asdict(ticket) | {"reason": reason} for ticket, reason in plan.deferred])
    if name == "0050":
        ex = [row for row in ledger.rights if row["event"] == "EX_DATE_RECEIVABLE"]
        paid = [row for row in ledger.rights if row["event"] == "DIVIDEND_PAYMENT"]
        expected = [row for row in benchmark["cash_dividends"] if FIRST <= row["ex_date"] <= days[-1]]
        require([(row["date"], row["payment_date"], money(row["amount"])) for row in ex] ==
                [(row["ex_date"], row["payment_date"], money(row["cash_twd"])) for row in expected],
                "benchmark slice dividend identity changed")
        near(sum(row["amount"] for row in paid),
             sum(float(row["cash_twd"]) for row in expected if row["payment_date"] <= days[-1]),
             "benchmark dividend payment differs")
        near(ledger.daily[-1]["dividend_receivable"],
             sum(float(row["cash_twd"]) for row in expected if row["payment_date"] > days[-1]),
             "benchmark dividend receivable differs")
    return {"funding": funding, "original_funding": native_funding, "capacity": capacity, "path": path,
            "first_0050_odd_price": "ROUND_CLOSE_PROXY" if odd_proxy else "OFFICIAL_ODD",
            "daily": ledger.daily, "tickets": ledger.tickets, "settlements": ledger.settlements,
            "rights_and_exit_events": ledger.rights, "known_rights_gaps": ledger.gaps,
            "synthetic_vs_cash_0050": comparisons,
            "equity_coverage": ("0050_SOURCE_RECONCILED" if name == "0050" else
                                "TWSE_EVENT_SCREEN_AND_003_FACTOR_CHECK; FULL_ISSUER_TERMS_UNVERIFIED")}


def summarize(run):
    last = run["daily"][-1]
    tickets = run["tickets"]
    cutoff = [ticket for row in run["daily"] for ticket in row["cutoff_buy_intents"]]
    closed_dates = {row["date"] for row in run["daily"]}
    return {"nav_proxy": last["nav_proxy"], "bank": last["bank"], "trade_receivable": last["trade_receivable"],
            "trade_payable": last["trade_payable"], "dividend_receivable": last["dividend_receivable"],
            "end_holdings": last["holdings"], "tickets": len(tickets),
            "fills": sum(t["filled"] > 0 for t in tickets), "partial": sum(t["status"] == "PARTIAL" for t in tickets),
            "unfilled": sum(t["filled"] == 0 for t in tickets),
            "fees": sum(t["fee"] for t in tickets), "blocked_new_buys": sum(not t["held_add"] for t in cutoff),
            "blocked_held_adds": sum(t["held_add"] for t in cutoff),
            "settlement_only_posts": [x for x in run["settlements"] if x["date"] not in closed_dates],
            "rights_gap_count": len(run["known_rights_gaps"])}


def reconcile_export(run, policy):
    """Independently rebuild cumulative trade cash and inventory from exported tickets."""
    cash = INITIAL
    quantities = {}
    signed_settlements = []
    ex = {r["date"]: r["amount"] for r in run["rights_and_exit_events"] if r["event"] == "EX_DATE_RECEIVABLE"}
    for row in run["daily"]:
        day = row["date"]
        cash += ex.get(day, 0)
        trades = [t for t in run["tickets"] if t["date"] == day]
        for t in trades:
            if not t["filled"]:
                require(t["due"] is None and t["price"] is None and t["fee"] == 0, "unfilled ticket credited cash")
                continue
            require(t["due"] == row["settlement_due"], "ticket due date differs from common calendar")
            fee = float(policy.fee(money(t["price"]) * t["filled"]))
            near(t["fee"], fee, "exported fee differs")
            signed = t["filled"] if t["side"] == "BUY" else -t["filled"]
            cash -= signed * t["price"] + fee
            signed_settlements.append((t["due"], -signed * t["price"] - fee))
            quantities[t["symbol"]] = quantities.get(t["symbol"], 0) + signed
        require({k: v for k, v in quantities.items() if v} ==
                {k: v["shares"] for k, v in row["holdings"].items()}, "exported inventory differs")
        value = sum(v["shares"] * v["mark"] for v in row["holdings"].values())
        near(row["marked_holdings"], value, "exported holding values differ")
        receivable = sum(amount for due, amount in signed_settlements if due > day and amount > 0)
        payable = -sum(amount for due, amount in signed_settlements if due > day and amount < 0)
        near(row["trade_receivable"], receivable, "exported T+2 receivable differs")
        near(row["trade_payable"], payable, "exported T+2 payable differs")
        near(row["bank"] + row["dividend_receivable"] + receivable - payable, cash, "exported bank bridge differs")
        near(cash + value, row["nav_proxy"], "exported NAV differs")


def negative_controls(inputs, policy, benchmark):
    _, codes, _, _, _, _, _, _, calendar, _, engine, _ = inputs
    ledger = Ledger("CONTROL", engine, calendar, codes, policy)
    i = ledger.index["0050"]
    ledger.qty[i] = 1100
    ledger.marks[i] = 80.
    ledger.seen[i] = ANCHOR
    ledger.book.bank_cash = 10_000
    ledger.nav = ledger.economic() + ledger.marked()
    sell = Order("0050", "SELL", 1100, money(79), 1000, forced=True)
    buy = Order("9958", "BUY", 1000, money(10), 1000)
    plan = plan_tickets(policy, [sell, buy], money(10_000))
    require(plan.deferred[0][1] == "G_EXIT_PRIORITY", "forced exit priority not enforced")
    bars = np.full((len(codes), 5), np.nan)
    price_orders(ledger, FIRST, ANCHOR, plan, {}, bars, "preopen", "OHLC", CAPACITY, benchmark)
    require(ledger.book.receivables == 0 and ledger.qty[i] == 1100 and
            not plan_tickets(policy, [buy], money(ledger.book.bank_cash)).tickets, "unfilled sale funded a buy")
    # The same ledger now sees a priced lot with only 50 shares of proxy
    # capacity. Use a non-benchmark date so the official odd auction does not override it.
    priced = "2018-01-03"
    ledger.seen[i] = FIRST
    bars[i] = (80, 81, 79, 80, 5000)
    prior_qty, prior_marks, previous_cash, count = ledger.qty.copy(), ledger.marks.copy(), ledger.economic(), len(ledger.tickets)
    outcome = price_orders(ledger, priced, FIRST, plan, {}, bars, "preopen", "OHLC", CAPACITY, benchmark)
    require(outcome["partially_filled_g_tickets"] == 1 and outcome["market_unfilled_g_tickets"] == 1 and
            ledger.qty[i] == 1050, "partial-fill ledger control failed")
    ledger.close(priced, prior_qty, prior_marks, previous_cash, count, bars[:, 3], 0.0, [], None)
    amount = ledger.record_dividend("2018-01-29", {"per_share": money("2.2"), "payment_date": "2018-01-30"})
    near(amount, 2310., "entitlement must use only held shares")
    # An unknown terms record is an explicit unresolved liability/asset, not
    # a zero-valued event and never passed to the cash-posting method.
    unresolved = ledger.record_unknown_rights("2018-01-29", "0050", int(ledger.qty[i]), fixture=True)
    require(unresolved["amount"] is None and amount > 0 and ledger.dividends["2018-01-30"] == amount,
            "unknown entitlement and cash dividend were conflated")
    for day, dividend in (("2018-01-29", amount), ("2018-01-30", 0.0)):
        ledger.advance(previous_civil_day(day), "BEFORE_OPEN")
        ledger.close(day, ledger.qty.copy(), ledger.marks.copy(), ledger.economic() - dividend,
                     len(ledger.tickets), bars[:, 3], dividend, [], None)
    ex_day, payment_day = ledger.daily[-2:]
    near(payment_day["bank"] - ex_day["bank"], amount, "cash dividend did not post on payment day")
    near(payment_day["nav_proxy"], ex_day["nav_proxy"], "dividend paid twice")
    require(payment_day["dividend_receivable"] == 0, "paid dividend remains outstanding")
    pre_shares, pre_mark, factor = 1000, Decimal(80), 4
    split_value = (pre_shares * factor) * (pre_mark / factor)
    require(split_value == pre_shares * pre_mark, "split must preserve mark value without dividend cash")
    return {"missing_quote_unfilled": ledger.tickets[:2], "partial_and_unfilled": ledger.tickets[2:],
            "cash_dividend_receivable": amount, "cash_dividend_paid": payment_day["bank"] - ex_day["bank"],
            "ex_and_payment_nav_reconciled": True, "unknown_rights": unresolved,
            "unknown_market_quote": {"status": "UNOBSERVED", "cash_credit": None, "fill": False},
            "synthetic_split_invariance": {"integer_pre_shares": pre_shares, "factor": factor, "pre_mark": pre_mark,
                                           "post_shares": pre_shares * factor, "post_mark": pre_mark / factor,
                                           "cash_credit": None, "value_before": pre_shares * pre_mark, "value_after": split_value}}


def quote_parity(inputs, raw, run):
    days, codes, _, _, bars, volume = inputs[:6]
    time = {day: i for i, day in enumerate(days)}
    index = {code: i for i, code in enumerate(codes)}
    pairs = {(ticket["date"], ticket["symbol"]) for ticket in run["tickets"]}
    matching_ohlc, matching_volume, unobserved = 0, 0, []
    for day, code in sorted(pairs):
        k, i = time[day], index[code]
        if not np.isfinite(raw[k, i]).all():
            unobserved.append({"date": day, "code": code})
            continue
        matching_ohlc += bool(np.allclose(raw[k, i, :4], bars[k, i], rtol=0, atol=1e-8))
        matching_volume += bool(np.isclose(raw[k, i, 4], volume[k, i], rtol=0, atol=1e-8))
    return {"submitted_day_code_pairs": len(pairs), "raw_native_OHLC_equal": matching_ohlc,
            "raw_native_volume_equal": matching_volume, "raw_unobserved": unobserved}


def run_accounts(inputs, policy, raw, prep, events, g, benchmark, signal_end=SIGNAL_END):
    profiles = {name: profile["settings"] for name, profile in inputs[6].items()}
    branches = {"0050": None, "Rapid20": None} | profiles
    account_results, sensitivity, variants = {}, {}, {}
    for name, setting in branches.items():
        args = (name, inputs, policy, raw, prep, events, g, benchmark, setting)
        primary = replay(*args, signal_end=signal_end)
        reconcile_export(primary, policy)
        account_results[name] = primary
        if name == "0050":
            continue
        base = summarize(primary)
        dimensions = {"unlimited_ticket_quantity": {"capacity": None}, "OLHC": {"path": "OLHC"},
                      "settled_buying_power": {"settled_sensitivity": True}}
        if setting is not None:
            dimensions["odd_close_proxy"] = {"odd_proxy": True}
        sensitivity[name] = {}
        variants[name] = {}
        for dimension, settings in dimensions.items():
            variant = replay(*args, signal_end=signal_end, **settings)
            reconcile_export(variant, policy)
            small = summarize(variant)
            sensitivity[name][dimension] = {"terminal_nav_proxy_delta": small["nav_proxy"] - base["nav_proxy"],
                                            "submitted_delta": small["tickets"] - base["tickets"],
                                            "fills_delta": small["fills"] - base["fills"],
                                            "fee_delta": small["fees"] - base["fees"],
                                            "rights_gap_count": small["rights_gap_count"]}
            variants[name][dimension] = variant
    return account_results, sensitivity, variants


def normalized_hash(path):
    return digest(path.read_bytes().replace(b"\r\n", b"\n"))


def read_pilot(repo):
    folder = repo / PILOT_EVIDENCE
    summary_path = folder / "pilot-summary.json"
    require(normalized_hash(summary_path) ==
            "d61fc77563fe1bc23f1f88c6317999fed9cfa4298fce8a65d6cfff9646485afd", "PILOT summary differs")
    summary = read(summary_path)
    paths = {name: folder / name for name in ("primary-ledgers.json", "rapid-coverage.json")}
    variants_path = repo / "DATA/local/job5-common-ledger-pilot/sensitivity-ledgers.json"
    if variants_path.exists():
        paths["sensitivity-ledgers.json"] = variants_path
    for name, path in paths.items():
        require(normalized_hash(path) == summary["ledger_outputs_sha256"][name], f"PILOT evidence differs: {name}")
    primary = read(paths["primary-ledgers.json"])
    require(sum(len(run["tickets"]) for run in primary.values()) == 493 and
            sum(len(run["daily"]) for run in primary.values()) == 186, "PILOT ledger anchors differ")
    return summary, primary, read(paths["rapid-coverage.json"]), variants_path


def extend_signals(repo, prep, summary, coverage, dates, *, after=SIGNAL_END, through=END, days=22, count=34):
    parent_path = repo / RAPID / "parent_2018.csv.gz"
    require(sha256(parent_path) == summary["inputs_sha256"][parent_path.relative_to(repo).as_posix()],
            "PILOT parent source changed")
    dates_expected = [day for day in dates if after < day <= through]
    selected = [row for row in coverage if after < row["date"] <= through]
    require([row["date"] for row in selected] == dates_expected and len(selected) == days,
            "extension dates differ from the audited denominator")
    parents = pd.read_csv(parent_path, usecols=["date", "code", "training_end"], dtype=str)
    parents = parents.loc[parents.date.isin(dates_expected)].sort_values(["date", "code"])
    require(not parents.duplicated(["date", "code"]).any() and parents.training_end.lt(parents.date).all(),
            "candidate keys or information clock changed")
    counts = parents.date.value_counts().to_dict()
    require(len(parents) == count and all(
        row["status"] in ("CANDIDATES", "EVALUATED_ZERO_IN_PROXY") and
        row["candidate_count"] == counts.get(row["date"], 0) for row in selected), "extension parent counts differ")
    added = parents.rename(columns={"date": "signal_date"}).to_dict("records")
    source = prep["002_research_candidate"]
    return prep | {"002_research_candidate": source | {"candidate_keys": source["candidate_keys"] + added}}, added


def read_extension(repo):
    folder = repo / EXTENSION_EVIDENCE
    summary_path = folder / "extension-summary.json"
    require(normalized_hash(summary_path) ==
            "414a8cbf617bc30f5d7a91287bac04cf5c81275924d544c142a3e4b2404e0627", "extension summary differs")
    summary = read(summary_path)
    paths = [folder / name for name in ("primary-ledgers.json", "capacity-attribution.json")]
    for path in paths:
        require(normalized_hash(path) == summary["ledger_outputs_sha256"][path.name], f"extension evidence differs: {path.name}")
    accounts = read(paths[0])
    require(sum(len(run["tickets"]) for run in accounts.values()) == 1226 and
            sum(len(run["daily"]) for run in accounts.values()) == 342, "extension ledger anchors differ")
    return summary, accounts, read(paths[1]), [summary_path, *paths]


def read_q1(repo):
    folder = repo / Q1_EVIDENCE
    summary_path = folder / "q1-summary.json"
    require(normalized_hash(summary_path) ==
            "4363d3da228ee83d1004364c9c8b806dfa60e13e372dcb4864289ed783cc20fb", "Q1 summary differs")
    summary = read(summary_path)
    paths = [folder / name for name in ("primary-ledgers.json", "capacity-attribution.json",
                                        "signal-execution.json", "pending-at-cutoff.json")]
    for path in paths:
        require(normalized_hash(path) == summary["ledger_outputs_sha256"][path.name], f"Q1 evidence differs: {path.name}")
    accounts = read(paths[0])
    require(sum(len(run["tickets"]) for run in accounts.values()) == 2174 and
            sum(len(run["daily"]) for run in accounts.values()) == 480, "Q1 ledger anchors differ")
    return summary, accounts, read(paths[1]), [summary_path, *paths]


def regression_prefix(original, extended, through):
    results = {}
    for name, before in original.items():
        after = extended[name]
        counts = {}
        for key in ("daily", "tickets", "settlements", "rights_and_exit_events", "known_rights_gaps"):
            def prefix(run):
                return [row for row in run[key] if row.get("observed_on", row["date"]) <= through]

            left = prefix(before)
            right = prefix(after)
            require(json.dumps(left, default=json_value, sort_keys=True) ==
                    json.dumps(right, default=json_value, sort_keys=True), f"{name}/{key} diverged before extension")
            counts[key] = len(left)
        results[name] = counts
    return results


def capacity_attribution(capped, uncapped):
    """Bridge uncapped minus capped NAV by exact tickets, daily marks and fees."""
    def keyed(run):
        result = {(row["date"], row["symbol"], row["side"], row["lot"]): row for row in run["tickets"]}
        require(len(result) == len(run["tickets"]), "capacity bridge found duplicate ticket keys")
        return result

    def leg(row):
        if row is None:
            return {"filled": 0, "gross": 0, "fee": 0, "reason": "NO_TICKET", "forced": False}
        return {"filled": row["filled"], "gross": row["filled"] * (row["price"] or 0),
                "fee": row["fee"], "reason": row["reason"], "forced": row["forced"],
                "submitted": row["shares"], "price": row["price"], "due": row["due"]}

    left, right = keyed(capped), keyed(uncapped)
    changes = []
    for key in sorted(set(left) | set(right)):
        limited, unlimited = leg(left.get(key)), leg(right.get(key))
        if limited != unlimited:
            day, symbol, side, lot = key
            changes.append({"date": day, "symbol": symbol, "side": side, "lot": lot,
                            "limited": limited, "unlimited": unlimited})
    daily, old_stock_delta, old_nav_delta = [], 0., 0.
    totals = dict(buy_cash=0., G_sell_cash=0., other_sell_cash=0., fees=0., marked_holdings=0., dividend_accrual=0.)
    ex_dates = [{r["date"]: r["amount"] for r in run["rights_and_exit_events"] if r["event"] == "EX_DATE_RECEIVABLE"}
                for run in (capped, uncapped)]
    for limited, unlimited in zip(capped["daily"], uncapped["daily"], strict=True):
        day = limited["date"]
        require(unlimited["date"] == day, "capacity dates differ")
        subtotal = dict.fromkeys(totals, 0.)
        for ticket in changes:
            if ticket["date"] != day:
                continue
            for label, sign in (("limited", -1), ("unlimited", 1)):
                row = ticket[label]
                if ticket["side"] == "BUY":
                    subtotal["buy_cash"] -= sign * row["gross"]
                else:
                    bucket = "G_sell_cash" if row["forced"] else "other_sell_cash"
                    subtotal[bucket] += sign * row["gross"]
                subtotal["fees"] -= sign * row["fee"]
        stock_delta = unlimited["marked_holdings"] - limited["marked_holdings"]
        subtotal["marked_holdings"] = stock_delta - old_stock_delta
        subtotal["dividend_accrual"] = ex_dates[1].get(day, 0.) - ex_dates[0].get(day, 0.)
        nav_delta = unlimited["nav_proxy"] - limited["nav_proxy"]
        near(sum(subtotal.values()), nav_delta - old_nav_delta, f"{day}: capacity bridge does not close")
        for key, value in subtotal.items():
            totals[key] += value
        daily.append({"date": day, **subtotal, "nav_delta": nav_delta,
                      "limited_marked_exposure": limited["marked_holdings"],
                      "unlimited_marked_exposure": unlimited["marked_holdings"],
                      "required_G_tickets_limited": limited["ticket_checks"]["required_g_tickets"],
                      "required_G_tickets_unlimited": unlimited["ticket_checks"]["required_g_tickets"],
                      "limited_holdings": limited["holdings"], "unlimited_holdings": unlimited["holdings"]})
        old_stock_delta, old_nav_delta = stock_delta, nav_delta
    near(sum(totals.values()), old_nav_delta, "cumulative capacity bridge does not close")
    exits = [[row for row in run["rights_and_exit_events"] if row["event"] == "D46_RELEASE_AFTER_CLOSE"]
             for run in (capped, uncapped)]
    return {"direction": "UNLIMITED_MINUS_1_PERCENT", "total_nav_delta": old_nav_delta, "components": totals,
            "daily": daily, "changed_tickets": changes, "exit_events": {"limited": exits[0], "unlimited": exits[1]}}


def extension_evidence(inputs, raw, prep, events, g, benchmark, policy, accounts, variants,
                       pilot_summary, pilot_primary, coverage, old_variants_path):
    prefix = regression_prefix(pilot_primary, accounts, "2018-01-15")
    if old_variants_path.exists():
        pilot_unlimited = read(old_variants_path)["Rapid20"]["unlimited_ticket_quantity"]
        pilot_unlimited_identity = "EXACT_SAVED_VARIANT_SHA256"
    else:
        length = inputs[0].index(END) + 1
        days, codes, weights, factors, bars, volume, profiles, features, calendar, offset, engine, execution = inputs
        original = (days[:length], codes, weights[:length], factors[:length], bars[:length], volume[:length],
                    profiles, {k: v[:length] for k, v in features.items()}, calendar, offset, engine, execution)
        pilot_unlimited = replay("Rapid20", original, policy, raw[:length], prep, events, g, benchmark, capacity=None)
        reconcile_export(pilot_unlimited, policy)
        pilot_unlimited_identity = "REPRODUCED_FROM_PILOT_RULES_AND_MATCHED_TERMINAL"
    previous = capacity_attribution(pilot_primary["Rapid20"], pilot_unlimited)
    near(previous["total_nav_delta"], pilot_summary["sensitivity"]["Rapid20"]["unlimited_ticket_quantity"]
         ["terminal_nav_proxy_delta"], "PILOT capacity sensitivity no longer matches")
    extended = capacity_attribution(accounts["Rapid20"], variants["Rapid20"]["unlimited_ticket_quantity"])
    next_window = [row for row in coverage if END < row["date"] <= EXTENSION_END]
    require([row["date"] for row in next_window] == [day for day in inputs[0] if day > END] and
            all(row["status"] in ("CANDIDATES", "EVALUATED_ZERO_IN_PROXY") for row in next_window),
            "next bounded denominator does not match the settlement window")
    unavailable = [{"signal_date": day["signal_date"], "execution_date": day["date"], **item}
                   for day in accounts["Rapid20"]["daily"] for item in day["G"].get("unavailable_signal_keys", [])]
    return {"pilot_regression": {"published_tickets": 493, "published_daily": 186, "through": "2018-01-15",
                                 "per_account": prefix, "unlimited_variant": pilot_unlimited_identity},
            "next_bounded_signal_window": [next_window[0]["date"], next_window[-1]["date"]],
            "next_bounded_days": len(next_window), "next_bounded_candidates": sum(row["candidate_count"] for row in next_window),
            "first_break": pilot_summary["coverage"]["first_break"],
            "unavailable_candidate_keys": unavailable,
            "capacity_attribution": {"pilot": previous, "extension": extended}}


def existing_break_alternatives(repo, root, prep):
    panel_path = root / "cache/history_ca_aligned.npz"
    with np.load(panel_path, allow_pickle=False) as z:
        pos = z["dates"].tolist().index("2023-05-25")
        close, volume = z["close"][pos], z["volume"][pos]
        observed = np.isfinite(close) & (close > 0) & np.isfinite(volume) & (volume > 0)
        codes = set(z["codes"][observed])
    return {"003_readonly_historical_panel": {
                "sha256": prep["target_binding"]["inputs_sha256"]["cache/history_ca_aligned.npz"],
                "priced_positive_volume_codes": len(codes), "0050_observed": "0050" in codes, "2330_observed": "2330" in codes,
                "admission": "NO_COMPLETE_REPLACEMENT"},
            "002_T86": {"catalog_path": "DATA/derived/job3_t86_rebuild_20260925/historical_capture_manifest.json",
                        "present": (repo / "DATA/cleaned/job3_t86_rebuild_20260925/2023-05-25_494505e3c2bdf05e.csv.gz").exists(),
                        "admission": "FOREIGN_FLOW_NOT_OHLCV"},
            "continuation_requires": "Versioned whole-session stock and benchmark OHLCV with matched universe and causal feature parity."}


def signal_execution(run, added, coverage, days, codes, raw, *, after=END, through=EXTENSION_END):
    """Account for every new candidate key, including keys with no order."""
    positions = {code: i for i, code in enumerate(codes)}
    daily = {row["date"]: row for row in run["daily"]}
    buys = {}
    for ticket in run["tickets"]:
        if ticket["side"] == "BUY":
            buys.setdefault((ticket["date"], ticket["symbol"]), []).append(ticket)
    candidates = {}
    for key in added:
        candidates.setdefault(key["signal_date"], []).append(key["code"])
    result = []
    for row in coverage:
        signal = row["date"]
        if not after < signal <= through:
            continue
        offset = days.index(signal)
        day = days[offset + 1]
        execution = daily[day]
        prior = daily[signal]
        headroom = max(0., prior["nav_proxy"] * execution["G"]["effective_cap"] - prior["marked_holdings"])
        unavailable = {item["symbol"]: item["status"] for item in execution["G"].get("unavailable_signal_keys", [])}
        entries = []
        for code in candidates.get(signal, []):
            i = positions.get(code)
            mark = float(raw[offset, i, 3]) if i is not None else None
            observed = mark is not None and math.isfinite(mark) and mark > 0
            tickets = buys.get((day, code), [])
            deferred = [item["reason"] for item in execution["deferred"]
                        if item["symbol"] == code and item["side"] == "BUY"]
            held = code in prior["holdings"]
            filled = sum(ticket["filled"] for ticket in tickets)
            if code in unavailable:
                status = unavailable[code]
            elif tickets:
                status = "FILLED_OR_PARTIAL" if filled else "SUBMITTED_UNFILLED"
            elif deferred:
                status = "DEFERRED"
            elif held:
                status = "ALREADY_HELD"
            else:
                status = "NO_SIZED_ORDER"
            entries.append({"symbol": code, "on_axis": i is not None, "signal_close": mark if observed else None,
                            "status": status, "submitted_tickets": len(tickets), "filled_shares": filled,
                            "deferred_reasons": deferred})
        require(len(entries) == row["candidate_count"], "candidate execution denominator differs")
        result.append({"signal_date": signal, "execution_date": day, "source_status": row["status"],
                       "source_rows": row["raw_rows"], "candidate_count": len(entries),
                       "axis_with_close": sum(item["signal_close"] is not None for item in entries),
                       "submitted_candidates": sum(bool(item["submitted_tickets"]) for item in entries),
                       "filled_candidates": sum(bool(item["filled_shares"]) for item in entries),
                       "confirmed_buying_power": execution["confirmed_buying_power"], "G_headroom": headroom,
                       "candidates": entries})
    return result


def capacity_bridges(accounts, variants):
    bridges = {}
    for name, case in variants.items():
        limited, unlimited = accounts[name], case["unlimited_ticket_quantity"]
        bridge = capacity_attribution(limited, unlimited)
        if bridge["changed_tickets"]:
            for row, base_day, variant_day in zip(bridge["daily"], limited["daily"], unlimited["daily"], strict=True):
                for label, ledger in (("limited", base_day), ("unlimited", variant_day)):
                    row[f"{label}_confirmed_buying_power"] = ledger["confirmed_buying_power"]
                    row[f"{label}_reserved_buying_power"] = ledger["reserved_buying_power"]
            bridges[name] = bridge
        else:
            bridges[name] = {"direction": bridge["direction"], "total_nav_delta": bridge["total_nav_delta"],
                             "changed_tickets": []}
    return bridges


def q1_evidence(inputs, raw, added, coverage, accounts, variants, previous, previous_accounts, previous_bridges):
    prefix = regression_prefix(previous_accounts, accounts, "2018-02-22")
    capped = accounts["Rapid20"]
    bridges = capacity_bridges(accounts, variants)
    comparisons = {name: previous_bridges[name]["total_nav_delta"] for name in ("pilot", "extension")}
    near(comparisons["extension"], previous["sensitivity"]["Rapid20"]["unlimited_ticket_quantity"]
         ["terminal_nav_proxy_delta"], "previous capacity bridge differs")
    next_year = [row for row in coverage if EXTENSION_END < row["date"] <= "2018-12-31"]
    require(next_year and all(row["status"] in ("CANDIDATES", "EVALUATED_ZERO_IN_PROXY") for row in next_year),
            "remaining 2018 source window is not contiguous")
    pending = {}
    unavailable = {}
    for name, run in accounts.items():
        last = run["daily"][-1]
        unsettled = [ticket for ticket in run["tickets"] if ticket["due"] and ticket["due"] > Q1_END]
        pending[name] = {"as_of": Q1_END, "holdings": last["holdings"], "future_due_tickets": unsettled,
                         "dividend_receivable": last["dividend_receivable"],
                         "unpaid_dividends": [row for row in run["rights_and_exit_events"]
                                              if row["event"] == "EX_DATE_RECEIVABLE" and row["payment_date"] > Q1_END],
                         "final_deferred_sells": [row for row in last["deferred"] if row["side"] == "SELL"],
                         "last_day_unfilled_sells": [row for row in run["tickets"]
                                                    if row["date"] == Q1_END and row["side"] == "SELL"
                                                    and row["filled"] < row["shares"]],
                         "known_rights_gaps": run["known_rights_gaps"]}
        if name == "Rapid20":
            unavailable = [{"signal_date": day["signal_date"], "execution_date": day["date"], **item}
                           for day in run["daily"] for item in day["G"].get("unavailable_signal_keys", [])]
    require(all(item in unavailable for item in previous["unavailable_candidate_keys"]),
            "previously unadmitted candidate keys changed")
    days, codes = inputs[:2]
    execution = signal_execution(capped, added, coverage, days, codes, raw)
    return {
        "extension_regression": {"published_tickets": 1226, "published_daily": 342, "through": "2018-02-22",
                                 "per_account": prefix},
        "capacity_prior_windows": comparisons,
        "next_source_window": {"signal_dates": [next_year[0]["date"], next_year[-1]["date"]],
                               "days": len(next_year), "candidate_keys": sum(row["candidate_count"] for row in next_year),
                               "source_ceiling": previous["coverage"]["reconciled_until"],
                               "execution_conditions": ["Pin exit and settlement tail with annual G and OHLCV continuity",
                                                        "Screen held security rights and outside-axis instruments before valuing",
                                                        "Reconcile the prefix and keep capacity, path and funding controls"]},
        "first_break": previous["first_break"],
        "first_break_existing_alternatives": previous["first_break_existing_alternatives"],
        "unavailable_candidate_keys": unavailable,
        "signal_execution": execution, "pending_at_cutoff": pending, "capacity_attribution": bridges,
    }


def check_fy_sources(repo, inputs, market, g, events, prep):
    days, _, _, factors, _, _, _, _, calendar, _, engine, _ = inputs
    index, dividends, observed_actions = events
    cross = [day for day in days if day >= FY_SIGNAL_END]
    require(len(cross) == 25 and cross[:2] == [FY_SIGNAL_END, "2019-01-02"] and cross[-1] == FY_END,
            "FY trading and settlement boundary differs")
    require(not any(FY_SIGNAL_END < day <= "2018-12-31" for day in calendar),
            "year-end requires a nontrading settlement update")
    require(set(days[1:]) <= set(market.date) and set(days) <= set(index.index),
            "raw market or 0050 price has a missing common session")
    counts = market.date.value_counts()
    book = engine.SettlementBook(INITIAL, calendar)
    dates = []
    for day in cross:
        require(day in g and not g[day]["G_missing_fail_closed"] and
                math.isfinite(float(g[day]["G_deployable_cap"])), f"cross-year G unavailable on {day}")
        factor = factors[days.index(day)]
        require(np.isfinite(factor).all() and np.all(factor > 0), f"action factors unavailable on {day}")
        dates.append({"date": day, "raw_rows": int(counts[day]), "0050_close": index.at[day, "close"],
                      "G_state": g[day]["G_state"], "G_cap": g[day]["G_deployable_cap"],
                      "due_date": book.due_date(day), "TWSE_event_rows": len(observed_actions.get(day, ())),
                      "003_flagged_action_codes": int(np.count_nonzero(~np.isclose(factor, 1.0, rtol=1e-12, atol=0.)))})
    special = prep["settlement_calendar"]["official_settlement_sources"]["2019"]
    require(all(day in calendar and day not in days for day in special["settlement_only"]),
            "settlement-only sessions differ")
    require(book.due_date(FY_SIGNAL_END) == "2019-01-03" and book.due_date("2019-01-02") == "2019-01-04",
            "cross-year T+2 mapping differs")
    action_sources = {}
    for year in (2018, 2019):
        base = repo / f"DATA/raw/monster50_pit/TWSE/ex_right/{year}/TWSE_{year}-{year}"
        manifest = read(base.with_name(base.name + "_source_manifest.json"))
        raw = base.with_name(base.name + "_TWT49U.json")
        require(sha256(raw) == manifest["source_sha256"], f"TWSE action event source changed for {year}")
        action_sources[str(year)] = {"sha256": manifest["source_sha256"], "url": manifest["source_url"],
                                     "event_count": manifest["row_count"], "scope": manifest["price_convention"]}
    return {"trading_days": dates, "settlement_only_source": special, "known_0050_events": dividends,
            "action_source_versions": action_sources,
            "non_etf_rights_scope": "TWSE event screen and 003 action flags; no assumed missing cash or units"}


def fy_security_transitions(run):
    """Flag the observed held 3068 transition without booking synthetic units."""
    last_trading_close = "2018-06-06"
    conversion = "2018-06-13"
    rows = {row["date"]: row for row in run["daily"]}
    holding = rows[last_trading_close]["holdings"].get("3068")
    if not holding:
        return []
    require("3068" in rows[conversion]["holdings"] and holding["mark_date"] == last_trading_close,
            "3068 transition holding cannot be bridged")
    require(not any(t["symbol"] == "3068" and t["date"] > last_trading_close and t["filled"]
                    for t in run["tickets"]), "unverified 3068 fill after its last quote")
    source_url = ("https://www.taifex.com.tw/chinese/11/attach/"
                  "%E4%B8%8A%E6%AB%83%E5%85%AC%E5%8F%B8%E7%B5%82%E6%AD%A2%E4%B8%8A%E6%AB%83"
                  "%E7%9B%B8%E9%97%9C%E8%B3%87%E8%A8%8A%281%29.pdf")
    return [{"symbol": "3068", "first_missing_mark_date": "2018-06-07", "last_observed_mark_date": last_trading_close,
             "conversion_and_delisting_date": conversion, "old_shares": holding["shares"],
             "last_observed_mark": holding["mark"], "status": "UNBOOKED_SHARE_CONVERSION", "amount": None,
             "source_url": source_url, "source_sha256": "61d34342bc78549168a535a878f15c0469f1531c206548490438c06c1a79836f",
             "pending": "Book replacement shares and fractional settlement on verified dates; old mark remains a proxy placeholder."}]


def ledger_checkpoint(run, cutoff, transitions):
    rows = [row for row in run["daily"] if row["date"] <= cutoff]
    last = rows[-1]
    past_gaps = [item for item in run["known_rights_gaps"] if item["date"] <= cutoff]
    observed_rights_gap = min((item["date"] for item in past_gaps), default=None)
    pending_transitions = [item for item in transitions if item["first_missing_mark_date"] <= cutoff]
    first_gap = min([item["date"] for item in past_gaps] +
                    [item["first_missing_mark_date"] for item in pending_transitions], default=None)
    last_rights_accounted = max((row["date"] for row in rows if not first_gap or row["date"] < first_gap), default=None)
    tickets = [t for t in run["tickets"] if t["date"] <= cutoff]
    pending = [t for t in tickets if t["due"] and t["due"] > cutoff]
    require(not any(last["date"] < item["date"] <= cutoff for item in run["settlements"]),
            "checkpoint needs settlement outside the last market close")
    for side, field in (("BUY", "trade_payable"), ("SELL", "trade_receivable")):
        amount = sum(t["price"] * t["filled"] + (t["fee"] if side == "BUY" else -t["fee"])
                     for t in pending if t["side"] == side)
        near(amount, last[field], "checkpoint obligations differ")
    unpaid = [row for row in run["rights_and_exit_events"] if row["event"] == "EX_DATE_RECEIVABLE" and
              row["date"] <= cutoff < row["payment_date"]]
    near(sum(row["amount"] for row in unpaid), last["dividend_receivable"], "checkpoint dividend differs")
    return {"as_of": cutoff, "last_market_date": last["date"], "operational_nav_proxy": last["nav_proxy"],
            "nav_with_all_detected_rights_resolved": last["nav_proxy"] if not first_gap else None,
            "first_detected_unresolved_rights": observed_rights_gap, "first_value_gap": first_gap,
            "last_mark_before_detected_gap": last_rights_accounted, "unbooked_security_transitions": pending_transitions,
            "bank": last["bank"], "trade_receivable": last["trade_receivable"], "trade_payable": last["trade_payable"],
            "dividend_receivable": last["dividend_receivable"], "holdings": last["holdings"],
            "future_due_tickets": pending, "unpaid_dividends": unpaid, "unresolved_rights": past_gaps,
            "final_deferred_sells": [row for row in last["deferred"] if row["side"] == "SELL"],
            "final_unfilled_sells": [t for t in tickets if t["date"] == last["date"] and
                                     t["side"] == "SELL" and t["filled"] < t["shares"]]}


def fy_audit(run, transitions):
    daily = []
    gaps = [item["date"] for item in run["known_rights_gaps"]]
    gaps.extend(item["first_missing_mark_date"] for item in transitions)
    first_gap = min(gaps, default=None)
    for row in run["daily"]:
        observed = row["ticket_checks"]
        deferred = row["deferred"]
        daily.append({k: row[k] for k in ("date", "signal_date", "nav_proxy", "bank", "trade_receivable",
                       "trade_payable", "dividend_receivable", "marked_holdings", "confirmed_buying_power",
                       "reserved_buying_power", "fees")} | {
                           "tickets": observed["submitted_tickets"], "required_G": observed["required_g_tickets"],
                           "submitted_G": observed["submitted_g_tickets"], "market_unfilled_G": observed["market_unfilled_g_tickets"],
                           "fillable_G_beyond_target": observed["fillable_g_tickets_beyond_target"],
                           "deferred_at_target": sum(t["reason"] == "TICKET_TARGET" for t in deferred),
                           "forced_deferred_at_target": sum(t["forced"] and t["reason"] == "TICKET_TARGET" for t in deferred),
                           "valuation_scope": "PROXY_WITH_UNRESOLVED_VALUE" if first_gap and first_gap <= row["date"]
                           else "PROXY_WITH_NO_DETECTED_UNRESOLVED_VALUE",
                           "carried_marks": {code: lot for code, lot in row["holdings"].items()
                                             if lot["mark_date"] < row["date"]}})
    tickets = run["tickets"]
    sample = [t for t in tickets if t["date"] >= "2018-12-26" or t["forced"] or t["status"] == "PARTIAL"]
    return {"daily": daily, "ticket_samples": sample, "rights_and_exit_events": run["rights_and_exit_events"],
            "required_G_count": sum(row["required_G"] for row in daily),
            "market_unfilled_G_count": sum(row["market_unfilled_G"] for row in daily),
            "discretionary_target_deferrals": sum(row["deferred_at_target"] for row in daily),
            "actual_required_G_blocked_by_target": sum(row["forced_deferred_at_target"] for row in daily),
            "fillable_G_beyond_target": sum(len(row["fillable_G_beyond_target"]) for row in daily)}


def fy_audit_sample(audit, bridges, variants):
    audit_dates = {"2018-06-07", "2018-06-26", FY_SIGNAL_END, "2019-01-02", "2019-01-03",
                   "2019-01-30", "2019-02-01", "2019-02-11", FY_END}
    sample = {}
    for name, run in audit.items():
        cases = {}
        for label, variant in variants.get(name, {}).items():
            variant_audit = fy_audit(variant, [])
            cases[label] = {key: value for key, value in variant_audit.items() if isinstance(value, int)}
        g_tickets = [ticket for ticket in run["ticket_samples"] if ticket["forced"]]
        tail_buys = [ticket for ticket in run["ticket_samples"]
                     if ticket["date"] > FY_SIGNAL_END and ticket["side"] == "BUY"]
        sample[name] = {
            "primary_counts": {key: value for key, value in run.items() if isinstance(value, int)},
            "sensitivity_counts": cases,
            "selected_daily": [row for row in run["daily"] if row["date"] in audit_dates],
            "required_G_samples": g_tickets[:4] + g_tickets[max(4, len(g_tickets) - 4):],
            "market_unfilled_G": [ticket for ticket in g_tickets if ticket["filled"] < ticket["shares"]],
            "prior_year_signal_buy_tickets": tail_buys,
        }
        if name in bridges:
            bridge = bridges[name]
            sample[name]["capacity"] = {
                "direction": bridge["direction"], "components": bridge.get("components", {}),
                "changed_ticket_count": len(bridge["changed_tickets"]),
                "selected_tickets": bridge["changed_tickets"][:4] + bridge["changed_tickets"][-4:]
                if len(bridge["changed_tickets"]) > 8 else bridge["changed_tickets"],
                "selected_daily": [row for row in bridge.get("daily", []) if row["date"] in audit_dates],
                "2018_year_end_nav_delta": bridge["2018_year_end_nav_delta"],
                "2019_tail_incremental_nav_delta": bridge["2019_tail_incremental_nav_delta"],
                "total_nav_delta": bridge["total_nav_delta"],
            }
    return sample


def fy_evidence(inputs, raw, added, coverage, accounts, variants, q1, q1_accounts, q1_bridges, sources):
    prefix = regression_prefix(q1_accounts, accounts, "2018-03-31")
    bridges = capacity_bridges(accounts, variants)
    prior_bridges = q1["capacity_prior_windows"] | {"q1": q1_bridges["Rapid20"]["total_nav_delta"]}
    transitions = {name: fy_security_transitions(run) for name, run in accounts.items()}
    audit = {name: fy_audit(run, transitions[name]) for name, run in accounts.items()}
    require(not any(run["actual_required_G_blocked_by_target"] for run in audit.values()),
            "an executable mandatory exit was blocked by the ticket target")
    require(not any(run["fillable_G_beyond_target"] for run in audit.values()),
            "required-G overflow must be studied under the SPEC")
    year_end = "2018-12-31"
    checkpoints = {}
    for name, run in accounts.items():
        closed = ledger_checkpoint(run, year_end, transitions[name])
        tail = ledger_checkpoint(run, FY_END, transitions[name])
        tail_tickets = [t for t in run["tickets"] if t["date"] > year_end]
        checkpoints[name] = {"2018_year_end": closed, "2019_exit_tail_end": tail,
                             "2018_nav_change_proxy": closed["operational_nav_proxy"] - INITIAL,
                             "2019_tail_nav_change_proxy": tail["operational_nav_proxy"] - closed["operational_nav_proxy"],
                             "2019_tail_tickets": len(tail_tickets),
                             "prior_year_signal_executions": [t for t in tail_tickets if t["side"] == "BUY"]}
        require(all(t["signal_date"] <= FY_SIGNAL_END for t in checkpoints[name]["prior_year_signal_executions"]),
                "new signal entered the tail")
    for bridge in bridges.values():
        rows = bridge.get("daily", [])
        year_row = next((row for row in rows if row["date"] == FY_SIGNAL_END), None)
        bridge["2018_year_end_nav_delta"] = year_row["nav_delta"] if year_row else 0.
        bridge["2019_tail_incremental_nav_delta"] = bridge["total_nav_delta"] - bridge["2018_year_end_nav_delta"]
    signal = signal_execution(accounts["Rapid20"], added, coverage, inputs[0], inputs[1], raw,
                              after=EXTENSION_END, through=FY_SIGNAL_END)
    unavailable = [{"signal_date": day["signal_date"], "execution_date": day["date"], **item}
                   for day in accounts["Rapid20"]["daily"] for item in day["G"].get("unavailable_signal_keys", [])]
    require(all(item in unavailable for item in q1["unavailable_candidate_keys"]), "Q1 exclusions changed")
    next_rows = [row for row in coverage if year_end < row["date"] <= "2019-12-31"]
    require(next_rows and all(row["status"] in ("CANDIDATES", "EVALUATED_ZERO_IN_PROXY") for row in next_rows),
            "2019 source window is not contiguous")
    return {"q1_regression": {"published_tickets": 2174, "published_daily": 480, "through": "2018-03-31",
                             "per_account": prefix},
            "capacity_prior_windows": prior_bridges, "first_break": q1["first_break"],
            "first_break_existing_alternatives": q1["first_break_existing_alternatives"],
            "unavailable_candidate_keys": unavailable,
            "next_source_window": {"signal_dates": [next_rows[0]["date"], next_rows[-1]["date"]],
                                   "days": len(next_rows), "candidate_keys": sum(row["candidate_count"] for row in next_rows),
                                   "source_ceiling": q1["coverage"]["reconciled_until"]},
            "cross_year_sources": sources, "year_end_and_tail": checkpoints, "daily_ticket_audit": audit,
            "fy_audit_sample": fy_audit_sample(audit, bridges, variants),
            "signal_execution": signal, "capacity_attribution": bridges}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--003-root", dest="root003", type=Path, required=True)
    parser.add_argument("--run-one-source", type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    window = parser.add_mutually_exclusive_group()
    window.add_argument("--extension", action="store_true", help="run the authorized window through 2018-03-30")
    window.add_argument("--q1", action="store_true", help="run first-quarter signals with an exit tail through 2018-05-07")
    window.add_argument("--fy", action="store_true", help="run 2018 signals with an exit tail through 2019-02-13")
    args = parser.parse_args()
    repo = args.repo.resolve()
    root = args.root003.resolve()
    if args.fy:
        end, signal_end, subdir = FY_END, FY_SIGNAL_END, "job5-common-ledger-fy"
    elif args.q1:
        end, signal_end, subdir = Q1_END, EXTENSION_END, "job5-common-ledger-q1"
    elif args.extension:
        end, signal_end, subdir = EXTENSION_END, END, "job5-common-ledger-extension"
    else:
        end, signal_end, subdir = END, SIGNAL_END, "job5-common-ledger-pilot"
    out = (repo / "DATA/local" / subdir).resolve()
    require(out.is_relative_to(repo / "DATA/local") and not out.is_relative_to(root), "invalid output scope")
    out.mkdir(parents=True, exist_ok=True)
    prep_path = repo / PREP
    require(digest(prep_path.read_bytes().replace(b"\r\n", b"\n")) ==
            "3dacc0f7f65f7891ed6259dd00320df98f1933a677ee77ee238d8c84f7933b94", "wrong PREP evidence")
    prep = read(prep_path)
    bench_path = repo / BENCHMARK
    require(sha256(bench_path) == prep["common_cases"]["rights"]["benchmark_sha256"] and
            sha256(repo / BENCH) == prep["common_cases"]["rights"]["price_series_sha256"], "0050 benchmark source changed")
    benchmark = read(bench_path)
    archives = [args.run_one_source / name for name in (EARLY_ARCHIVE, LATE_ARCHIVE)]
    archive_hash = {p.name: sha256(p) for p in archives}
    require(archive_hash[EARLY_ARCHIVE] == prep["002_research_candidate"]["input_sha256"]["market_archive"],
            "2017–2021 proxy archive changed")
    inputs = load_inputs(repo, root, prep, end)
    days, codes = inputs[:2]
    require(days[0] == ANCHOR and days[1] == FIRST and days[-1] == end, "unexpected replay dates")
    old = load_nested_yearly_market_csv(archives[0], 2017)
    market = load_nested_yearly_market_csv(archives[0], 2018)
    if args.fy:
        tail = load_nested_yearly_market_csv(archives[0], 2019)
        market = pd.concat([market, tail.loc[tail.date.le(end)]], ignore_index=True)
    raw = build_bars(pd.concat([old.loc[old.date.eq(ANCHOR)], market.loc[market.date.le(end)]], ignore_index=True), days, codes)
    g, g_paths = g_by_date(repo, days if args.fy else days[:-1])
    official, event_paths = market_actions(repo)
    events = actual_events(repo, benchmark, official, end)
    if args.fy:
        cross_year_sources = check_fy_sources(repo, inputs, market, g, events, prep)
        print("Verified 2018 year-end and 2019 tail inputs", flush=True)
    spec = repo / "CENTRAL/SPEC.md"
    policy = ExecutionPolicy.from_spec(markdown_contract(spec, "project-governance"), "JOB5")
    require((policy.friction_bps_per_side, policy.daily_ticket_target, policy.settlement_sessions) == (35, 15, 2),
            "wrong research policy")
    if args.extension or args.q1 or args.fy:
        pilot_summary, pilot_primary, coverage, old_variants_path = read_pilot(repo)
        replay_prep, added = extend_signals(repo, prep, pilot_summary, coverage, days)
        if args.q1 or args.fy:
            previous, previous_accounts, previous_bridges, previous_paths = read_extension(repo)
            require(added == previous["added_signal_keys"], "prior extension signal keys changed")
            replay_prep, added = extend_signals(repo, replay_prep, pilot_summary, coverage, days,
                                                after=END, through=EXTENSION_END, days=26, count=98)
            if args.fy:
                q1, q1_accounts, q1_bridges, q1_paths = read_q1(repo)
                require(added == q1["added_signal_keys"], "Q1 signal keys changed")
                replay_prep, added = extend_signals(repo, replay_prep, pilot_summary, coverage, days,
                                                    after=EXTENSION_END, through=FY_SIGNAL_END, days=190, count=154)
    else:
        replay_prep = prep
    accounts, sensitivity, variants = run_accounts(inputs, policy, raw, replay_prep, events, g, benchmark, signal_end)
    controls = negative_controls(inputs, policy, benchmark)
    print("Reconciled six primary accounts and one-factor cases", flush=True)
    if args.extension or args.q1 or args.fy:
        coverage_summary = pilot_summary["coverage"] | {"reused_exact_pilot": True}
        coverage_paths = [repo / PILOT_EVIDENCE / name
                          for name in ("pilot-summary.json", "primary-ledgers.json", "rapid-coverage.json")]
        coverage_hashes = {p.relative_to(repo).as_posix(): normalized_hash(p) for p in coverage_paths}
        parent = RAPID / "parent_2018.csv.gz"
        coverage_hashes[parent.as_posix()] = sha256(repo / parent)
        if args.fy:
            extension = fy_evidence(inputs, raw, added, coverage, accounts, variants,
                                    q1, q1_accounts, q1_bridges, cross_year_sources)
            coverage_hashes.update({p.relative_to(repo).as_posix(): normalized_hash(p) for p in previous_paths + q1_paths})
        elif args.q1:
            extension = q1_evidence(inputs, raw, added, coverage, accounts, variants,
                                    previous, previous_accounts, previous_bridges)
            coverage_hashes.update({p.relative_to(repo).as_posix(): normalized_hash(p) for p in previous_paths})
        else:
            extension = extension_evidence(inputs, raw, prep, events, g, benchmark, policy, accounts, variants,
                                           pilot_summary, pilot_primary, coverage, old_variants_path)
    else:
        coverage, coverage_hashes, covered_to = audit_coverage(repo, archives, official, old, market)
        first_gap = next((row for row in coverage if row["status"] not in ("CANDIDATES", "EVALUATED_ZERO_IN_PROXY")), None)
        coverage_summary = {"reconciled_until": covered_to, "first_break": first_gap, "days": len(coverage),
                            "next_bounded_signal_window": ["2018-01-15", END] if covered_to and covered_to >= END else None,
                            "2017": "WARMUP_ONLY", "historical_vintage": "UNKNOWN", "annual_source_parity_only": True}
    paths = [prep_path, bench_path, repo / BENCH, spec, *g_paths, *event_paths]
    input_hashes = {p.relative_to(repo).as_posix(): sha256(p) for p in paths} | coverage_hashes
    summary = {"uses_2026_outcomes": False, "full_replay": False, "003_pin": PIN,
               "scope": {"anchor": ANCHOR, "entry_decisions_through": signal_end, "mark_through": end,
                         "starting_cash": INITIAL, "fee_bps": 35, "trading_sessions": len(days) - 1,
                         "post_cutoff": "No new buys or adds; retain held sells and risk/exit clocks. No liquidation."},
               "inputs_sha256": input_hashes, "archives_sha256": archive_hash,
               "bound_copy_sha256": prep["target_binding"]["bound_file_sha256"],
               "calendar_sha256": prep["settlement_calendar"]["settlement_dates_sha256"],
               "primary": {name: summarize(run) for name, run in accounts.items()},
               "003_quote_parity": {name: quote_parity(inputs, raw, accounts[name]) for name in inputs[6]},
               "sensitivity": sensitivity, "controls": controls, "coverage": coverage_summary}
    evidence = {"primary-ledgers.json": accounts, "rapid-coverage.json": coverage, "sensitivity-ledgers.json": variants}
    summary_name = "pilot-summary.json"
    if args.extension or args.q1 or args.fy:
        separate = {"capacity_attribution", "signal_execution", "pending_at_cutoff"}
        if args.fy:
            separate.update(("cross_year_sources", "year_end_and_tail", "daily_ticket_audit", "fy_audit_sample"))
        summary.update({k: v for k, v in extension.items() if k not in separate})
        summary["added_signal_keys"] = added
        evidence.pop("rapid-coverage.json")
        evidence["capacity-attribution.json"] = extension["capacity_attribution"]
        if args.fy:
            for key in ("signal_execution", "cross_year_sources", "year_end_and_tail",
                        "daily_ticket_audit", "fy_audit_sample"):
                evidence[f"{key.replace('_', '-')}.json"] = extension[key]
            summary_name = "fy-summary.json"
        elif args.q1:
            evidence["signal-execution.json"] = extension["signal_execution"]
            evidence["pending-at-cutoff.json"] = extension["pending_at_cutoff"]
            summary_name = "q1-summary.json"
        else:
            summary["first_break_existing_alternatives"] = existing_break_alternatives(repo, root, prep)
            summary_name = "extension-summary.json"
    output_hashes = {}
    for name, body in evidence.items():
        data = json.dumps(body, ensure_ascii=False, indent=2, allow_nan=False, default=json_value) + "\n"
        (out / name).write_text(data, encoding="utf-8", newline="\n")
        output_hashes[name] = digest(data.encode())
        print(name, output_hashes[name])
    summary["ledger_outputs_sha256"] = output_hashes
    data = json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False, default=json_value) + "\n"
    (out / summary_name).write_text(data, encoding="utf-8", newline="\n")
    print(summary_name, digest(data.encode()))


if __name__ == "__main__":
    main()
