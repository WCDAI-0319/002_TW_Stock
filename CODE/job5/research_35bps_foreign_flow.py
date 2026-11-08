"""Reprice saved Job 4/4.5 fills and model a separate 2018 0050 benchmark."""

import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from CODE.job5.execution import ExecutionPolicy, Order, observe_tickets, plan_tickets
from CODE.research.job4_rotation_benchmark import align_benchmark
from tools.job_authority import markdown_contract


INITIAL = 1_000_000.0
ARCHIVE_SHA = "701c7f5282247d481e60e51f26b4f3ab89aecca1548fc82af4434f69a7b44e81"
BOOK = "DATA/derived/job4_capital_rotation_20261002/w13_feasible_band"
HELD = "DATA/derived/job45_execution_efficiency_20261005/r5_held_routine_normal10"
BENCH = "DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_daily_2017_2025.csv"
BENCH_DEF = "RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w2-benchmark-definition.json"
ODD_0050 = "RESULTS/JOB5-35BPS-FOREIGN-FLOW-20261108/EVIDENCE/twse-0050-odd-2018-01-02.json"
CELLS = {
    "V5": (BOOK, "BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1::HYBRID_M70_I_B25_V2::G_FEASIBLE_V3"),
    "held250": (HELD, "JOB45_FIXED_V5::HELD_ROUTINE_GROSS_DELTA_250::V1"),
}


def require_close(actual, expected, label):
    if not np.allclose(actual, expected, rtol=1e-12, atol=1e-5):
        raise ValueError(f"archived {label} does not reconcile")


def fixed_path(daily, actions):
    """Reconcile original cash and marks before reapplying 35 bps to exact fills."""
    d = daily.set_index("date").copy()
    dates = pd.DatetimeIndex(pd.to_datetime(d.index, errors="raise"))
    if (d.empty or not d.index.is_unique or not dates.is_monotonic_increasing
            or not dates.equals(dates.normalize())
            or not dates.year.isin(range(2017, 2026)).all()
            or not d.cash_injections.eq(0).all()):
        raise ValueError("unsupported archive calendar or cash injections")
    a = actions.copy()
    if (not a.execution_date.isin(d.index).all()
            or not a.execution_date.is_monotonic_increasing
            or not (a.notional > 0).all()):
        raise ValueError("invalid fill date or notional")
    side = a.direction.map({"BUY": -1, "SELL": 1})
    exits = a.direction.isna() & a.reason.eq("EXIT") & a.lot_id.notna() & a.quantity.gt(0)
    side.loc[exits] = 1
    if side.isna().any():
        raise ValueError("unidentified archived fill side")
    require_close(a.fees, a.notional * 0.001, "10 bps fill fees")
    a["cash_delta"] = side * a.notional - a.fees
    a["fee_35"] = a.notional * 0.0035
    a["cash_delta_35"] = side * a.notional - a.fee_35
    totals = a.groupby("execution_date")[["fees", "notional", "cash_delta", "fee_35", "cash_delta_35"]].sum()
    totals = totals.reindex(d.index, fill_value=0)
    require_close(totals.fees, d.fees, "daily fees")
    require_close(totals.notional, d.turnover_notional, "daily notional")
    require_close(INITIAL + totals.cash_delta.cumsum(), d.cash, "daily cash")
    require_close(d.stocks + d.cash, d.nav, "daily marked NAV")
    d["fee_35"] = totals.fee_35
    d["cash_35"] = INITIAL + totals.cash_delta_35.cumsum()
    d["nav_35"] = d.stocks + d.cash_35
    # Saved fill order supports a cash boundary, not a T+2 buying-power proof.
    a["running_cash_35"] = INITIAL + a.cash_delta_35.cumsum()
    d["intraday_cash_min_35"] = a.groupby("execution_date").running_cash_35.min().reindex(d.index)
    d["fill_count"] = a.groupby("execution_date").size().reindex(d.index, fill_value=0)
    return d


def metrics(nav, annualize_years=9):
    nav = nav.astype(float)
    years = pd.to_datetime(nav.index).year
    ends = nav.groupby(years).last()
    annual = ends / ends.shift(fill_value=INITIAL) - 1
    factor = nav.iloc[-1] / INITIAL
    return {
        "start": nav.index[0], "end": nav.index[-1], "sessions": len(nav),
        "factor": factor,
        "cagr": factor ** (1 / len(ends)) - 1 if len(ends) == annualize_years and factor > 0 else None,
        "mdd": float((nav / nav.cummax() - 1).min()),
        "annual": {str(y): float(value) for y, value in annual.items()},
    }


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def benchmark(root, dates, archive):
    """Use the saved 35 bps purchase and source-backed gross index marks."""
    if sha256(archive) != ARCHIVE_SHA:
        raise ValueError("Job 5 archive identity mismatch")
    with zipfile.ZipFile(archive) as z:
        name = "working-draft/RESULTS/JOB5-GIM-ARCHITECTURE-RESEARCH-20261107/evaluation.json"
        evaluation = json.loads(z.read(name))
    definition = json.loads((root / BENCH_DEF).read_bytes())
    if sha256(root / BENCH) != definition["canonical_source"]["sha256"]:
        raise ValueError("benchmark index identity mismatch")
    index = pd.read_csv(root / BENCH)
    carry = pd.DataFrame({"date": definition["allowed_carry_dates"],
                          "source_quote_date": definition["source_quote_date"]})
    marks = align_benchmark(index, dates, carry)
    values = marks.set_index(marks.date.dt.strftime("%Y-%m-%d")).total_return_index
    purchase = evaluation["benchmark_purchase"]
    entry = purchase["entry_date"]
    close = index.set_index("date").at[entry, "close"]
    notional = INITIAL - purchase["fees"] - purchase["rounding_and_limit_reserve_cash"]
    require_close(purchase["fees"], notional * 0.0035, "saved 0050 fee")
    nav = purchase["rounding_and_limit_reserve_cash"] + purchase["shares"] * close * values / values.loc[entry]
    nav.loc[nav.index < entry] = INITIAL
    stats = metrics(nav)
    require_close(stats["factor"], evaluation["benchmark"]["factor"], "saved 0050 factor")
    require_close(list(stats["annual"].values()), list(evaluation["benchmark"]["annual"].values()), "saved 0050 annual returns")
    return nav, stats | {"entry_fee_35": purchase["fees"], "shares": purchase["shares"],
                         "purchase_notional": notional,
                         "basis": "saved modeled purchase and gross total-return index"}


def benchmark_2018(root):
    """Model a fresh buy-and-hold with separate round and after-hours odd fills."""
    index_path = root / BENCH
    index = pd.read_csv(index_path, dtype={"close": str})
    source_dir = index_path.parent
    first_quote = source_dir / "official_raw/stock_day/0050_201801.json"
    dividends_path = source_dir / "0050_distribution_twt49u_reconciliation.csv"
    definition = json.loads((root / BENCH_DEF).read_bytes())
    if sha256(index_path) != definition["canonical_source"]["sha256"]:
        raise ValueError("benchmark index identity mismatch")
    spec_path = root / "CENTRAL/SPEC.md"
    policy = ExecutionPolicy.from_spec(markdown_contract(spec_path, "project-governance"), "JOB5")
    daily_path = root / BOOK / "daily.csv.gz"
    daily = pd.read_csv(daily_path, usecols=["date", "cost_bps", "cell"])
    calendar = daily.loc[daily.cell.eq(CELLS["V5"][1]) & daily.cost_bps.eq(10), "date"]
    dates = pd.Index(calendar[calendar.ge("2018-01-01")])
    carry = pd.DataFrame({"date": definition["allowed_carry_dates"],
                          "source_quote_date": definition["source_quote_date"]})
    period = index[index.date.ge("2018-01-01")]
    marks = align_benchmark(period, dates, carry)
    if len(dates) != 1948 or (dates[0], dates[-1]) != ("2018-01-02", "2025-12-31"):
        raise ValueError("unexpected common calendar")

    initial = Decimal(str(INITIAL))
    price_tick = Decimal("0.05")
    prior_close = Decimal(index.set_index("date").at["2017-12-29", "close"])
    limit = (prior_close * Decimal("1.10") // price_tick) * price_tick
    qty = int(initial // (limit + policy.fee(limit)))
    plan = plan_tickets(policy, [Order("0050", "BUY", qty, limit, 1000)], initial)
    odd = json.loads((root / ODD_0050).read_bytes())
    if odd["date"] != dates[0] or odd["row"][0] != "0050" or odd["fields"][5] != "成交價":
        raise ValueError("unexpected benchmark odd-lot observation")
    opening = json.loads(first_quote.read_bytes())["data"][0]
    if opening[0] != "107/01/02" or plan.deferred:
        raise ValueError("unexpected benchmark opening or reserved buying power")
    prices = {"ROUND": Decimal(opening[3]), "ODD": Decimal(odd["row"][5])}
    volume = {"ROUND_DAILY_PROXY": int(opening[1].replace(",", "")),
              "ODD": int(odd["row"][2].replace(",", ""))}
    shares_by_ticket = {}
    fills = []
    for number, ticket in enumerate(plan.tickets):
        price = prices[ticket.lot]
        observed_volume = volume["ROUND_DAILY_PROXY" if ticket.lot == "ROUND" else "ODD"]
        capacity = observed_volume // 100
        capacity = capacity // 1000 * 1000 if ticket.lot == "ROUND" else capacity
        shares = min(ticket.shares, capacity) if price <= ticket.limit else 0
        notional = shares * price
        shares_by_ticket[number] = shares
        fills.append({"lot": ticket.lot, "submitted": ticket.shares, "shares": shares,
                      "daily_volume_or_proxy": observed_volume, "price": str(price),
                      "notional": str(notional), "fee": str(policy.fee(notional))})
    observe_tickets(plan, shares_by_ticket)
    shares = sum(shares_by_ticket.values())
    payable = sum((Decimal(f["notional"]) + Decimal(f["fee"]) for f in fills), Decimal(0))
    if shares <= 0 or not (0 < payable <= plan.reserved_buying_power <= initial):
        raise ValueError("benchmark fill exceeds reserved funds or no shares filled")
    settlement = dates[policy.settlement_sessions]
    cash = initial
    receivable = Decimal(0)
    nav = {}
    cash_dividends = []
    payments = {}
    distribution = pd.read_csv(dividends_path, dtype=str).set_index("ex_date")
    quotes = period.set_index("date")
    if (not distribution.index.is_unique
            or set(distribution.index[distribution.index >= dates[0]]) != set(quotes.index[quotes.cash_dividend.gt(0)])):
        raise ValueError("0050 dividend calendar mismatch")
    split_dates = []
    for mark in marks.itertuples():
        day = mark.date.strftime("%Y-%m-%d")
        quoted_day = mark.source_quote_date.strftime("%Y-%m-%d")
        close = Decimal(quotes.at[quoted_day, "close"])
        if day == settlement:
            cash -= payable
        if not mark.is_suspension_carry and quotes.at[day, "split_ratio"] != 1:
            shares *= int(quotes.at[day, "split_ratio"])
            split_dates.append(day)
        if day in distribution.index:
            row = distribution.loc[day]
            amount = shares * Decimal(row.cash_dividend)
            require_close(float(row.cash_dividend), quotes.at[day, "cash_dividend"], "0050 dividend")
            if row.payment_date not in dates or row.payment_date <= day:
                raise ValueError("invalid 0050 payment session")
            receivable += amount
            payments[row.payment_date] = payments.get(row.payment_date, Decimal(0)) + amount
            cash_dividends.append({"ex_date": day, "payment_date": row.payment_date, "cash_twd": str(amount)})
        paid = payments.get(day, Decimal(0))
        receivable -= paid
        cash += paid
        liability = payable if day < settlement else Decimal(0)
        nav[day] = float(cash + receivable + shares * close - liability)
    values = marks.set_index(dates).total_return_index
    initial_mark = sum(shares_by_ticket.values()) * Decimal(quotes.at[dates[0], "close"])
    gross_index_nav = float(initial - payable) + float(initial_mark) * values / values.iloc[0]
    paths = [spec_path, daily_path, index_path, root / BENCH_DEF, dividends_path, first_quote, root / ODD_0050]
    return {
        "status": "STANDALONE_BENCHMARK_MODEL_ONLY", "uses_2026_outcomes": False,
        "initial_twd": int(initial), "start_holdings": 0, "first_session": dates[0],
        "settlement_session": settlement, "fee_bps_each_side": policy.friction_bps_per_side,
        "purchase_limit": str(limit), "buying_power_reserved": str(plan.reserved_buying_power),
        "participation_fraction": 0.01, "fills": fills, "total_purchase_payable": str(payable),
        "cash_dividends": cash_dividends, "split_sessions": split_dates,
        "suspension_carry_sessions": definition["allowed_carry_dates"],
        "cash_dividend_account": metrics(pd.Series(nav), annualize_years=8) | {
            "shares_at_end": shares, "cash_at_end": str(cash), "receivables_at_end": str(receivable)},
        "gross_index_reinvestment_diagnostic": metrics(gross_index_nav, annualize_years=8),
        "input_sha256": {p.relative_to(root).as_posix(): sha256(p) for p in paths},
    }


def calculate(root, archive):
    paths = {}
    inputs = {}
    for label, (directory, cell) in CELLS.items():
        tables = []
        for name in ("daily.csv.gz", "actions.csv.gz"):
            path = root / directory / name
            frame = pd.read_csv(path, low_memory=False)
            tables.append(frame.loc[frame.cell.eq(cell) & frame.cost_bps.eq(10)])
            inputs[f"{directory}/{name}"] = sha256(path)
        paths[label] = fixed_path(*tables)
    dates = paths["V5"].index
    if len(dates) != 2194 or not dates.equals(paths["held250"].index):
        raise ValueError("archive calendars differ")
    nav_0050, benchmark_summary = benchmark(root, dates, archive)
    summaries = {}
    for label, path in paths.items():
        deficit = path.intraday_cash_min_35.lt(-1e-5)
        first = deficit[deficit].index.min() if deficit.any() else None
        s = metrics(path.nav_35)
        s["strict_wins_vs_diagnostic_0050"] = sum(
            ret > benchmark_summary["annual"][year] for year, ret in s["annual"].items())
        summaries[label] = s | {
            "fees_35": float(path.fee_35.sum()), "turnover_twd": float(path.turnover_notional.sum()),
            "saved_fill_rows": int(path.fill_count.sum()), "first_cash_deficit_fill_date": first,
            "first_deficit_day_end_cash_35": float(path.at[first, "cash_35"]) if first else None,
            "first_deficit_day_end_cash_10": float(path.at[first, "cash"]) if first else None,
            "first_deficit_intraday_cash_35": float(path.at[first, "intraday_cash_min_35"]) if first else None,
            "negative_day_end_cash_sessions": int(path.cash_35.lt(-1e-5).sum()),
            "min_cash_35": float(path.cash_35.min()),
        }
    failures = [s["first_cash_deficit_fill_date"] for s in summaries.values()
                if s["first_cash_deficit_fill_date"]]
    prefix = dates[dates < min(failures)] if failures else dates
    prefix_stats = {label: metrics(path.loc[prefix, "nav_35"]) for label, path in paths.items()}
    prefix_stats["0050"] = metrics(nav_0050.loc[prefix])
    return {
        "status": "FIXED_PATH_DIAGNOSTIC_ONLY", "uses_2026_outcomes": False,
        "fee_bps_each_side": 35, "input_sha256": inputs | {BENCH: sha256(root / BENCH), BENCH_DEF: sha256(root / BENCH_DEF)},
        "fixed_paths": summaries, "benchmark": benchmark_summary,
        "prefix_before_first_cash_deficit": prefix_stats,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archive", type=Path)
    mode.add_argument("--benchmark-2018", action="store_true")
    args = parser.parse_args()
    output = benchmark_2018(args.repo) if args.benchmark_2018 else calculate(args.repo, args.archive)
    print(json.dumps(output, indent=2, allow_nan=False))
