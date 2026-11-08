"""Validate Job 5 replay inputs and bounded historical cases without writing source repos."""

import argparse
from bisect import bisect_right
from decimal import Decimal
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

import numpy as np
import pandas as pd

from CODE.job5.execution import ExecutionPolicy, Order, observe_tickets, plan_tickets
from CODE.job5.research_35bps_foreign_flow import BENCH, BOOK, CELLS, sha256
from CODE.rapid20.d46_proxy_replay import replay_d46_candidate
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from tools.job_authority import markdown_contract


PIN = "909e1fab1cdbbdf92f1eddb65a7c78a3ef873487"
ACTIVATION = "c1_execution_activation_20261014"
OLD = "c1_independent_cash"
PRIOR = Path("RESULTS/JOB5-2018-35BPS-COMPARISON-READINESS-20261108/EVIDENCE/comparison-readiness.json")
BENCHMARK = Path("RESULTS/JOB5-35BPS-FOREIGN-FLOW-20261108/EVIDENCE/0050-2018-cash-benchmark.json")
RAPID = Path("DATA/derived/rapid20_job1/job77r_select_entry_20260915/yearly")
G_SOURCE = Path("DATA/derived/job4_capital_rotation_20261002/book_2018.csv.gz")
FIRST = "2018-01-02"
LAST = "2025-12-31"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def array_hash(array):
    return digest(array.tobytes())


def axis_check(actual, expected, name):
    require(actual.ndim == 1 and actual.dtype.kind == "U" and
            len(np.unique(actual)) == len(actual) and np.all(actual != "") and
            np.array_equal(actual, expected), f"missing, duplicate or reordered {name} axis")


def verified_axes(panel, dates, codes):
    axis_check(dates, panel["dates"], "date")
    axis_check(codes, panel["codes"], "code")
    require(np.all(dates[1:] > dates[:-1]) and dates[0] == "2017-01-03" and dates[-1] == LAST,
            "unexpected historical dates")
    require(all(re.fullmatch(r"[0-9]{4}", code) for code in codes), "invalid historical code")


def git_file(root, path):
    return subprocess.check_output(["git", "-C", str(root / "003_AI_Stock"), "show", f"{PIN}:{path}"])


def snapshot_hash(root, path):
    local = (root / path).read_bytes()
    pinned = git_file(root, f"HISTORY/code_snapshots/{path}")
    require(local.replace(b"\r\n", b"\n") == pinned.replace(b"\r\n", b"\n"), f"003 snapshot differs: {path}")
    return digest(local)


def bind_targets(root, out):
    old = root / OLD
    identity_file = old / "INPUT_IDENTITY.json"
    identity = read(identity_file)
    fp = digest(json.dumps(identity, sort_keys=True).encode())
    corrected_file = root / "c1_corrected_20261013/INPUT_IDENTITY.json"
    corrected = read(corrected_file)
    historical_file = root / "cache/history_ca_aligned.npz"
    revenue_file = root / "research_70x/revenue_asof_history.npz"
    require(sha256(historical_file) == identity["historical_panel_sha256"] ==
            corrected["historical_panel_sha256"], "historical panel hash mismatch")
    require(sha256(revenue_file) == identity["revenue_cache_sha256"] ==
            corrected["historical_revenue_sha256"], "revenue cache hash mismatch")
    for path, expected in identity["code_hashes"].items():
        require(sha256(root / path) == expected, f"original input code hash mismatch: {path}")
    for path in (f"{OLD}/research_cash.py", f"{OLD}/signals_cash.py", "src/data.py", "research_70x/revenue_asof.py"):
        require(snapshot_hash(root, path) == identity["code_hashes"][path], f"003 pinned axis lineage differs: {path}")

    manifest = json.loads(git_file(root, f"MODEL/{ACTIVATION}/strategies.json"))
    freeze_file = root / ACTIVATION / "FREEZE.json"
    freeze = read(freeze_file)
    source_manifest_hash = digest(git_file(root, "DATA/SOURCE_MANIFEST.json"))
    require(sha256(freeze_file) == manifest["source_freeze_sha256"] and
            source_manifest_hash == manifest["source_input_manifest_sha256"] and
            read(root / ACTIVATION / "INPUT_IDENTITY.json") == freeze["input_identity"] and
            not freeze["loaded2026"], "003 strategy freeze identity mismatch")
    require(freeze["input_identity"]["panel_sha"] == identity["historical_panel_sha256"] and
            freeze["input_identity"]["target_sha"] == corrected["target_sha256"],
            "003 freeze does not bind the historical inputs")
    original_fp_file = old / "history/Cap15/cost_10bps/delivery_fingerprint.json"
    original_fp = read(original_fp_file)
    target_name = Path(corrected["target_source"]).name
    target_file = old / "targets" / target_name
    metadata_file = target_file.with_suffix(".json")
    metadata = read(metadata_file)
    parameters = metadata["signal_parameters"]
    require(target_file.stem == digest(json.dumps(parameters, sort_keys=True).encode()) and
            all(parameters[k] == corrected["config"][k] == original_fp["config"][k] for k in parameters) and
            metadata["generated_once"] and "source_target_path" not in metadata and
            metadata["input_fingerprint"] == original_fp["input_fingerprint"] == fp,
            "target generator, parameters or input fingerprint mismatch")
    with np.load(target_file, allow_pickle=False) as z:
        require(z.files == ["targets"], "expected original targets-only archive")
        weights = z["targets"]
    require(array_hash(weights) == metadata["target_sha256"] == original_fp["target_sha256"] ==
            corrected["target_sha256"], "target value or order changed")

    # The original target generator loads this exact panel in order, joins a
    # revenue cache whose loader asserts both axes, then emits output[i] into
    # zeros_like(close). Recheck that independent named cache before binding.
    with np.load(historical_file, allow_pickle=False) as z:
        require(z["dates"][-1] == LAST, "only the historical market panel may be loaded")
        panel = dict(z)
    with np.load(revenue_file, allow_pickle=False) as z:
        dates, codes = z["dates"], z["codes"]
    verified_axes(panel, dates, codes)
    require(weights.shape == panel["close"].shape == (len(dates), len(codes)) and
            np.all(np.isfinite(weights)) and np.all(weights >= 0) and
            np.all(weights.sum(axis=1) <= 1 + 1e-8), "invalid historical targets")
    rejects = {}
    for name, wrong_dates, wrong_codes in (
        ("reordered_dates", dates[::-1], codes), ("missing_date", dates[:-1], codes),
        ("reordered_codes", dates, codes[::-1]), ("missing_code", dates, codes[:-1]),
        ("duplicate_code", dates, np.concatenate((codes[:-1], codes[-2:-1]))),
        ("axis_swap", codes, dates),
    ):
        try:
            verified_axes(panel, wrong_dates, wrong_codes)
        except ValueError:
            rejects[name] = True
        else:
            raise AssertionError(f"axis control admitted {name}")
    path = out / "003-targets-bound.npz"
    if not path.exists():
        with path.open("xb") as f:
            np.savez_compressed(f, dates=dates, codes=codes, targets=weights)
    with np.load(path, allow_pickle=False) as z:
        verified_axes(panel, z["dates"], z["codes"])
        bound_weights = z["targets"]
        require(bound_weights.dtype == weights.dtype and array_hash(bound_weights) == array_hash(weights),
                "bound target output changed")
    hashes = (identity_file, corrected_file, original_fp_file, metadata_file, target_file,
              historical_file, revenue_file, freeze_file, root / ACTIVATION / "INPUT_IDENTITY.json")
    evidence = {"pinned_commit": PIN, "generated_input_fingerprint": fp, "pinned_source_manifest_sha256": source_manifest_hash,
                "inputs_sha256": {p.relative_to(root).as_posix(): sha256(p) for p in hashes},
                "generator_code_sha256": identity["code_hashes"], "target_array_sha256": array_hash(weights),
                "dates_sha256": array_hash(dates), "codes_sha256": array_hash(codes),
                "bound_file_sha256": sha256(path), "shape": list(weights.shape), "negative_axis_controls": rejects}
    return panel, bound_weights, manifest, freeze, evidence


def official_source(out, name, url):
    path = out / "sources" / name
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            path.write_bytes(response.read())
    return path.read_bytes()


def official_settlement_days(out, year, expected):
    if year <= 2020:
        url = f"https://www.tpex.org.tw/storage/en-us/web/bulletin/trading_date/trading_date_{year-1911}.htm"
        body = official_source(out, f"tpex-{year}", url)
        source = html.unescape(body.decode("utf-8", errors="replace"))
        rows = list(re.finditer(r"<tr\b[^>]*>(.*?)</tr>", source, flags=re.S | re.I))
        row = next(i for i, value in enumerate(rows) if re.search(r"Last Clearing\s*&\s*Settlement Days", value[0]))
        around = source[rows[row].start():rows[row + 1].end()]
        days = list(re.finditer(r"\b(\d{1,2})\s*\([A-Z][a-z]+\)", around))[:2]
        dated = []
        for day in days:
            months = re.findall(r">\s*(January|February)\b", source[:rows[row].start() + day.start()])
            require(bool(months), f"TPEx month missing in {year}")
            month = {"January": 1, "February": 2}[months[-1]]
            dated.append(f"{year}-{month:02d}-{int(day[1]):02d}")
        require(dated == expected, f"TPEx settlement rows differ in {year}")
    else:
        url = f"https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=json&date={year}0101"
        body = official_source(out, f"twse-{year}.json", url)
        data = json.loads(body)["data"]
        for day in expected:
            require(any(row[0] == day and "僅辦理結算交割" in "".join(row[1:]) for row in data),
                    f"TWSE settlement-only date absent: {day}")
    return {"url": url, "sha256": digest(body), "settlement_only": expected}


def common_calendar(repo, root, out, dates):
    path = root / "c1_corrected_20261013/CALENDAR.json"
    require(sha256(path) == read(root / "c1_corrected_20261013/INPUT_IDENTITY.json")["calendar_sha256"],
            "003 settlement calendar hash mismatch")
    reference = read(path)
    official = {year: official_settlement_days(out, int(year), days)
                for year, days in reference["settlement_only"].items() if 2018 <= int(year) <= 2025}
    require(len(official) == 8, "annual settlement records missing")
    tail_url = "https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=json&date=20260101"
    body = official_source(out, "twse-2026.json", tail_url)
    early = [row for row in json.loads(body)["data"] if row[0] <= "2026-01-05"]
    require([row[0] for row in early] == ["2026-01-01", "2026-01-02"] and
            "新年開始交易" in "".join(early[1][1:]), "TWSE year-end settlement tail changed")
    tail = ["2026-01-02", "2026-01-05"]
    sessions = dates.tolist()
    base_path = repo / BOOK / "daily.csv.gz"
    daily = pd.read_csv(base_path, usecols=["date", "cell", "cost_bps"])
    require(daily.loc[daily.cell.eq(CELLS["V5"][1]) & daily.cost_bps.eq(10), "date"].tolist() == sessions,
            "002 and 003 trading sessions differ")
    calendar = sorted(set(sessions) | set(tail) |
                      {day for row in official.values() for day in row["settlement_only"]})
    evaluation = [d for d in sessions if FIRST <= d <= LAST]
    require(len(evaluation) == 1948, "unexpected evaluation calendar")
    previous = read(repo / PRIOR)["003"]["due_date_differences"]
    mismatches = []
    for index, day in enumerate(evaluation[:-2]):
        due = calendar[bisect_right(calendar, day) + 1]
        if due != evaluation[index + 2]:
            mismatches.append({"trade_date": day, "trade_sessions_plus_2": evaluation[index + 2],
                               "003_settlement_plus_2": due})
    require(mismatches == previous and len(mismatches) == 16, "prior settlement differences do not reconcile")
    changes = [row | {"classification": "OFFICIAL_SPRING_FESTIVAL_SETTLEMENT_ONLY",
                      "source_year": row["trade_date"][:4]} for row in mismatches]
    tail_due = {day: calendar[bisect_right(calendar, day) + 1] for day in evaluation[-2:]}
    require(list(tail_due.values()) == tail, "unexpected T+2 tail")
    evidence = {"official_settlement_sources": official, "differences": changes,
                "tail": {"url": tail_url, "sha256": digest(body), "due_dates": tail_due,
                         "method": "Published New Year closure and reopening; Jan 5 is next weekday with no published closure."},
                "historical_sessions": len(sessions), "evaluation_sessions": len(evaluation),
                "settlement_dates_sha256": digest("\n".join(calendar).encode()),
                "002_trading_input_sha256": sha256(base_path), "003_settlement_input_sha256": sha256(path)}
    return calendar, evidence


def first_day_profiles(root, panel, weights, manifest, freeze, calendar):
    activation = root / ACTIVATION
    hashes = {}
    for name in ("engine_activation.py", "execution_policy.py", "evaluate_frozen.py"):
        path = f"{ACTIVATION}/{name}"
        hashes[path] = snapshot_hash(root, path)
        if name in freeze["code_hashes"]:
            require(hashes[path] == freeze["code_hashes"][name], f"003 freeze code differs: {name}")
    for name in ("contingent_cash.py", "engine_contingent.py", "engine_cash.py", "execution_cash.py"):
        path = f"{OLD}/{name}"
        hashes[path] = snapshot_hash(root, path)
    sys.path.insert(0, str(activation))
    from engine_activation import SettlementBook, simulate
    from execution_policy import LocalRisk, Planner

    start = int(np.searchsorted(panel["dates"], "2018-01-01")) - 1
    section = slice(start, start + 2)
    window = {k: v if k == "codes" else v[section] for k, v in panel.items()}
    require(window["dates"].tolist() == ["2017-12-29", FIRST], "wrong fresh-wallet anchor")
    risk_folder = root / "c1_risk_2341_20261014"
    feature_file = risk_folder / "historical_features.npz"
    feature_manifest = risk_folder / "FEATURE_CACHE.json"
    feature_identity = read(feature_manifest)
    require(feature_identity["source_sha256"] == freeze["input_identity"]["panel_sha"] and
            feature_identity["target_sha256"] == array_hash(weights), "003 risk feature lineage differs")
    features = {}
    with np.load(feature_file, allow_pickle=False) as z:
        require(set(z.files) == set(feature_identity["array_hashes"]), "003 risk feature set differs")
        for name, expected in feature_identity["array_hashes"].items():
            values = z[name]
            require(array_hash(values) == expected and values.shape[0] == len(panel["dates"]),
                    f"003 risk feature differs: {name}")
            features[name] = values[section]
    anchor_weights = weights[start]
    codes = window["codes"]
    results = {}
    for name, profile in manifest["strategies"].items():
        setting = profile["settings"]
        group = "risk_references" if name.endswith("_risk") else "selected"
        require(any(entry["settings"] == setting for entry in freeze[group]), f"unfrozen profile {name}")
        planner = Planner(codes, setting["policy"])
        planned = {}
        plan = planner.plan

        def capture(qty, marks, cash, target, fee, cfg, budget, confirmed, day):
            planned.update(qty=qty.copy(), cash=cash, target=target.copy(), confirmed=confirmed, day=str(day))
            return plan(qty, marks, cash, target, fee, cfg, budget, confirmed, day)

        planner.plan = capture
        risk = LocalRisk(features, codes, setting["risk"], offset=start) if setting["risk"] else None
        account = simulate(window, weights[section], 0.0035, setting["cfg"], calendar,
                           path=setting["path"], funding=setting["funding"], planner=planner, controller=risk)
        require(account["order_count"][0] == account["fill_count"][0] == 0 and
                account["count"][0] == 0 and account["bank_cash_preopen"][1] == 1_000_000 and
                account["receivables_preopen"][1] == account["payables_preopen"][1] == 0 and
                not np.any(planned["qty"]) and planned["cash"] == planned["confirmed"] == 1_000_000 and
                planned["day"] == FIRST and np.array_equal(planned["target"], anchor_weights) and
                all(order["date"] == FIRST and order["signal_date"] == "2017-12-29" for order in account["orders"]),
                f"{name} did not start with only prior-close targets and fresh cash")
        results[name] = {"id": profile["id"], "funding": setting["funding"], "path": setting["path"],
                         "risk": setting["risk"], "ticket_cap": setting["cfg"]["max_orders"],
                         "initial_qty_nonzero": int(np.count_nonzero(planned["qty"])),
                         "preopen_twd": planned["confirmed"], "preopen_receivable_twd": 0, "preopen_payable_twd": 0,
                         "first_day_tickets": len(account["orders"]), "first_day_fills": len(account["fills"]),
                         "first_day_fee_twd": float(account["fees"][1]),
                         "first_day_payable_twd": float(account["payables"][1])}
    evidence = {"anchor": "2017-12-29", "first_trade_session": FIRST,
                "anchor_target_weights": {str(codes[i]): float(anchor_weights[i]) for i in np.flatnonzero(anchor_weights)},
                "pinned_code_sha256": hashes,
                "feature_cache_sha256": sha256(feature_file), "feature_manifest_sha256": sha256(feature_manifest),
                "pinned_profiles": results}
    return evidence, SettlementBook


def common_cases(repo, calendar, settlement_book, policy):
    benchmark = read(repo / BENCHMARK)
    require(benchmark["settlement_session"] == calendar[bisect_right(calendar, FIRST) + 1],
            "0050 first payable changed under common settlement calendar")
    decimal = Decimal
    buy = Order("9958", "BUY", 1000, decimal("10"), 1000)
    sell = Order("2330", "SELL", 1010, decimal("10"), 1000, forced=True)
    cross = settlement_book(10000, calendar)
    due = cross.due_date("2018-02-09")
    cross.add(due, 1000)
    require(due == "2018-02-13" and cross.can_buy(10035, due, "net") and
            not cross.can_buy(10035, due, "settled") and
            not plan_tickets(policy, [buy], decimal("10000")).tickets,
            "confirmed cash and projected net must give different decisions")
    require(cross.advance("2018-02-12") == [] and cross.bank_cash == 10000 and
            len(cross.advance(due)) == 1 and cross.bank_cash == 11000, "non-trading settlement did not post")
    priority = plan_tickets(policy, [buy, sell], decimal("10000"))
    missed = observe_tickets(priority, {0: 0, 1: 0})
    require(priority.deferred[0][1] == "G_EXIT_PRIORITY" and missed["market_unfilled_g_tickets"] == 2 and
            not plan_tickets(policy, [buy], decimal("10000")).tickets, "unfilled sale incorrectly funds a buy")
    partial = observe_tickets(priority, {0: 1000, 1: 3})
    require(partial["partially_filled_g_tickets"] == 1 and partial["fully_filled_g_tickets"] == 1,
            "board and odd fills must be observed separately")
    # Use the source-backed 0050 events only as small ledger cases; do not recompute the account.
    index = pd.read_csv(repo / BENCH, dtype=str).set_index("date")
    event = benchmark["cash_dividends"][0]
    qty = sum(fill["shares"] for fill in benchmark["fills"])
    amount = qty * decimal(index.at[event["ex_date"], "cash_dividend"])
    require(amount == decimal(event["cash_twd"]), "0050 first dividend entitlement differs")
    cash = decimal(benchmark["initial_twd"]) - decimal(benchmark["total_purchase_payable"])
    entitlement = settlement_book(float(cash), calendar)
    entitlement.add(event["payment_date"], float(amount))
    require(entitlement.advance(event["ex_date"]) == [] and entitlement.bank_cash == float(cash) and
            entitlement.receivables == float(amount), "dividend was credited before payment")
    ex_cash = entitlement.economic_cash
    require(len(entitlement.advance(event["payment_date"])) == 1 and entitlement.receivables == 0 and
            entitlement.economic_cash == ex_cash, "payment must transfer the receivable without changing economic cash")
    pause = benchmark["suspension_carry_sessions"]
    split = benchmark["split_sessions"][0]
    before = index.loc[index.index < pause[0]].index[-1]
    carried = decimal(index.at[before, "close"])
    split_qty = qty * int(decimal(index.at[split, "split_ratio"]))
    terminal_mark = decimal(index.at[LAST, "close"])
    terminal_cash = decimal(benchmark["cash_dividend_account"]["cash_at_end"])
    terminal_nav = terminal_cash + split_qty * terminal_mark
    require(not set(pause) & set(index.index) and split_qty == benchmark["cash_dividend_account"]["shares_at_end"] and
            benchmark["cash_dividend_account"]["receivables_at_end"] == "0.00" and
            abs(terminal_nav / benchmark["initial_twd"] - decimal(str(benchmark["cash_dividend_account"]["factor"]))) < decimal("1e-12"),
            "0050 split or mark identity differs")
    tail = settlement_book(10000, calendar)
    tail.add(tail.due_date("2025-12-30"), -1000)
    tail.add(tail.due_date(LAST), 2500)
    require(tail.advance(LAST) == [] and tail.bank_cash == 10000 and tail.economic_cash == 11500,
            "terminal open obligations were prematurely settled")
    close = decimal(index.at[FIRST, "close"])
    odd = next(fill for fill in benchmark["fills"] if fill["lot"] == "ODD")
    actual = decimal(odd["price"])
    return {"funding": {"trade_date": "2018-02-09", "nontrade_due": due, "prior_confirmed_receivable_twd": 1000,
                        "buy_with_fee_twd": 10035, "net_before_due": 11000, "settled_before_due": 10000,
                        "cash_after_due": 11000, "unfilled_sale_receivable_twd": 0, "unfilled_g_tickets": 2,
                        "g_buy_deferral": priority.deferred[0][1]},
            "terminal_pending_case": {"at": LAST, "bank_cash": tail.bank_cash, "receivables": tail.receivables,
                                      "payables": tail.payables, "economic_cash": tail.economic_cash,
                                      "no_post_cutoff_market_outcomes": True},
            "execution": {"research_ticket_target": policy.daily_ticket_target, "board_submitted": 1000,
                          "board_filled": 1000, "odd_submitted": 10,
                          "odd_partial": 3, "both_unfilled_case": True,
                          "003_bounded_path": "OHLC", "alternative_OLHC": "UNRUN_SENSITIVITY",
                          "003_fill_capacity": "whole-ticket proxy without shared participation or partial fills",
                          "odd_first_session_official": str(actual), "003_round_close_proxy": str(close),
                          "price_test_limit": "82.65", "source_qualifies": actual <= decimal("82.65"),
                          "proxy_qualifies": close <= decimal("82.65"),
                          "29_share_cost_difference_with_fee": str((actual - close) * odd["shares"] * decimal("1.0035"))},
            "rights": {"benchmark_sha256": sha256(repo / BENCHMARK), "price_series_sha256": sha256(repo / BENCH),
                       "first_dividend": event, "shares_entitled": qty, "ex_receivable_twd": str(amount),
                       "payment_receivable_twd": "0", "cash_increase_twd": str(amount),
                       "ex_economic_cash_twd": str(ex_cash), "paid_economic_cash_twd": str(entitlement.economic_cash),
                       "carry_mark_date": before, "carry_mark": str(carried), "carry_days": pause,
                       "split_date": split, "split_shares": split_qty, "terminal_quote": str(terminal_mark),
                       "terminal_nav_twd": str(terminal_nav),
                       "terminal_receivable_twd": benchmark["cash_dividend_account"]["receivables_at_end"]}}


def rapid_checks(repo, market_path, trade_dates, policy, settlement_book, calendar):
    expected_hash = read(repo / PRIOR)["002"]["january_saved_exit_witness"]["market_archive_sha256"]
    require(sha256(market_path) == expected_hash, "unexpected research market archive")
    prior = load_nested_yearly_market_csv(market_path, 2017)
    annual = load_nested_yearly_market_csv(market_path, 2018)
    prior = prior.sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
    through = "2018-01-12"
    opening = annual[annual.date.le(through)]
    market = pd.concat([prior, opening], ignore_index=True)
    event_paths = sorted((repo / "DATA/raw/monster50_pit/TWSE/ex_right").glob("*/*_ex_right_events.csv"))
    events = pd.concat([pd.read_csv(p, usecols=["event_date", "code"], dtype={"code": str})
                        for p in event_paths if p.parent.name in ("2017", "2018")], ignore_index=True)
    events = events.loc[events.event_date.le(through)]
    features = build_proxy_feature_rows(market, events)
    features = features.loc[features.date.ge(FIRST)].assign(pit_valid=True, lane="RAPID_ONLY_V2")
    decisions = generate_frozen_candidates(features)
    keys = ["signal_date", "code"]
    parent = repo / RAPID / "parent_2018.csv.gz"
    saved = pd.read_csv(parent, dtype={"code": str}, parse_dates=["date"])
    saved = saved.loc[saved.date.le(through)].rename(columns={"date": "signal_date"})
    pd.testing.assert_frame_equal(decisions[keys].reset_index(drop=True), saved[keys].reset_index(drop=True),
                                  check_dtype=False)
    require(not decisions.empty, "opening witness contains no candidate")
    label_path = repo / RAPID / "parent_labels_2018.csv.gz"
    labels = pd.read_csv(label_path, dtype={"code": str}, parse_dates=["date"])
    label_columns = [c for c in labels if c not in {"date", "code", "ca_quarantine_clean"}]
    joined = features.merge(labels[["date", "code", *label_columns]], how="left", on=["date", "code"],
                            validate="one_to_one")
    shuffled = joined.copy()
    shuffled[label_columns] = joined[label_columns].sample(frac=1, random_state=19).to_numpy()
    for variation in (joined, shuffled, joined.drop(columns=label_columns)):
        pd.testing.assert_frame_equal(decisions, generate_frozen_candidates(variation))
    early_sessions = sorted(opening.date.unique())
    require(early_sessions == [day for day in trade_dates if FIRST <= day <= through], "missing opening source session")
    counts = []
    for day in early_sessions:
        day_features = features.loc[features.date.eq(day)]
        picks = int(decisions.signal_date.eq(day).sum())
        require(not day_features.empty and np.isfinite(day_features[list(FEATURE_COLUMNS)].to_numpy()).all(),
                f"missing or nonfinite opening features on {day}")
        counts.append({"date": day, "source_rows": int(opening.date.eq(day).sum()),
                       "valid_feature_rows": len(day_features), "ca_clean_feature_rows": int(day_features.ca_quarantine_clean.sum()),
                       "candidates": picks, "status": "CANDIDATES" if picks else "EVALUATED_ZERO_IN_PROXY"})
    candidate = decisions.loc[decisions.code.eq("9958") & decisions.signal_date.eq("2018-01-09"), keys]
    require(len(candidate) == 1, "9958 opening witness missing")
    entries = candidate.rename(columns={"signal_date": "date"}).assign(entry_tier="RAPID20_RADAR_RESEARCH")
    witness_market = annual.loc[annual.code.eq("9958") & annual.date.le("2018-03-01")].copy()
    exit_id = "D46-MAX-T40-20BD"
    generated = replay_d46_candidate(entries, witness_market, exit_id).iloc[0]
    release = causal_exit_records({"new": {"release_date": generated.exit_date}})["new"]["release_date"]
    following = witness_market.loc[witness_market.date.ge(str(release.date()))].sort_values("date")
    first_open = following.iloc[0].date
    simulated_missing = following.iloc[1]
    require(generated.entry_date > generated.signal_date and first_open > generated.exit_date and
            simulated_missing.date > first_open, "exit release must follow observed close")
    # One synthetic absence at the first eligible open must defer rather than
    # credit proceeds there. A later quoted but unfilled ticket also gets zero.
    missing = following.copy()
    missing.loc[missing.date.eq(first_open), "open"] = np.nan
    first_quote = missing.loc[missing.open.gt(0)].iloc[0].date
    require(first_quote == simulated_missing.date, "missing opening price did not defer release")
    blocked = Order("9958", "SELL", 1000, None, 1000, preopen_block_reason="NO_PRICE")
    require(not plan_tickets(policy, [blocked], Decimal(10000)).tickets, "missing quote admitted a sale")
    sell = Order("9958", "SELL", 1000, Decimal(str(simulated_missing.open)), 1000)
    sent = plan_tickets(policy, [sell], Decimal(10000))
    fills = observe_tickets(sent, {0: 0})
    book = settlement_book(10000, calendar)
    require(fills["unfilled_tickets"] == 1 and book.receivables == 0 and
            not plan_tickets(policy, [Order("2330", "BUY", 1000, Decimal(10), 1000)],
                             Decimal(str(book.bank_cash))).tickets, "unfilled candidate Exit funded a buy")
    g_path = repo / G_SOURCE
    g = pd.read_csv(g_path, usecols=["date", "G_state", "G_source_cap", "G_deployable_cap", "source_cutoff"])
    g = g.loc[g.date.eq(generated.signal_date)].drop_duplicates()
    require(len(g) == 1 and g.iloc[0].source_cutoff == "DATE_CLOSE", "incumbent G decision clock unclear")
    return {"candidate": "D93_8_PARENT_UNCAPPED", "tier": "RADAR", "evaluation": counts,
            "candidate_keys": decisions[keys].astype(str).to_dict("records"), "saved_membership_match": True,
            "label_columns_removed_and_shuffled": label_columns, "label_perturbation_invariant": True,
            "warmup": {"max_rows_per_code": 130, "market_2017_sessions": int(prior.date.nunique()),
                       "monster50_requires_strictly_prior_sessions": 252,
                       "monster50_opening": "WARMUP_INSUFFICIENT"},
            "exit_witness": {"code": "9958", "signal": generated.signal_date, "entry": generated.entry_date,
                             "computed_source_exit": generated.exit_date, "source_rule": exit_id,
                             "first_eligible_open": first_open, "open_after_missing_quote": first_quote,
                             "missing_quote_submitted": False, "unfilled_exit_receivable_twd": book.receivables,
                             "G_at_signal_close": g.iloc[0].to_dict()},
            "known_scope": {"opening_scanner_days": [FIRST, through], "retained_candidate_inventory_end": LAST,
                            "2017_12_29": "WARMUP_ONLY_NO_2017_RADAR_THRESHOLD",
                            "raw_first_vintage": "UNKNOWN", "full_evaluated_zero_days": "UNKNOWN",
                            "original_MAIN": "ORIGINAL_SIGNAL_MISSING"},
            "input_sha256": {"market_archive": expected_hash, **{p.relative_to(repo).as_posix(): sha256(p)
                             for p in [parent, label_path, g_path, *[p for p in event_paths
                                       if p.parent.name in ("2017", "2018")]]}}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--003-root", dest="root003", required=True, type=Path)
    parser.add_argument("--run-one-archive", required=True, type=Path)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    repo, root = args.repo.resolve(), args.root003.resolve()
    out = (repo / "DATA/local/job5-replay-prep").resolve()
    require(out.is_relative_to(repo / "DATA/local") and not out.is_relative_to(root), "invalid output scope")
    out.mkdir(parents=True, exist_ok=True)
    panel, weights, manifest, freeze, binding = bind_targets(root, out)
    calendar, due = common_calendar(repo, root, out, panel["dates"])
    profiles, settlement_book = first_day_profiles(root, panel, weights, manifest, freeze, calendar)
    spec = repo / "CENTRAL/SPEC.md"
    policy = ExecutionPolicy.from_spec(markdown_contract(spec, "project-governance"), "JOB5")
    require((policy.friction_bps_per_side, policy.daily_ticket_target, policy.settlement_sessions) == (35, 15, 2),
            "pinned execution policy changed")
    cases = common_cases(repo, calendar, settlement_book, policy)
    candidate = rapid_checks(repo, args.run_one_archive, panel["dates"], policy, settlement_book, calendar)
    result = {"uses_2026_outcomes": False, "bounded_native_profile_replays": 4, "full_account_replays": 0,
              "previous_evidence_sha256": sha256(repo / PRIOR), "spec_sha256": sha256(spec), "target_binding": binding,
              "settlement_calendar": due, "003_first_day": profiles, "common_cases": cases,
              "002_research_candidate": candidate,
              "disposition": {"0050": "DIRECT_REUSE", "002_original": "BLOCKED_ORIGINAL_SIGNAL_AND_PIT_VERSION",
                              "002_rapid20": "PREFERRED_RESEARCH_CANDIDATE_OPENING_ONLY_VERIFIED",
                              "002_monster50": "WARMUP_COMPARATOR", "003": "BOUND_NATIVE_INPUTS_AND_FIRST_DAY_VERIFIED",
                              "paired": "BOUNDED_RESEARCH_CASES_ONLY_NO_FULL_COMMON_ACCOUNT"}}
    data = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    (out / "replay-prep.json").write_text(data, encoding="utf-8", newline="\n")
    print(f"Verified inputs and bounded cases: {digest(data.encode())}")


if __name__ == "__main__":
    main()
