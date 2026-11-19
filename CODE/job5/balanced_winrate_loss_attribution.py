"""Reconcile the three sealed-through-2025 V5 paths and attribute closed holding losses."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import isfinite, prod
from pathlib import Path
from statistics import mean, median
from unittest.mock import patch
import gzip
import json

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5.balanced_strategy_frontier import ADD, ENTRY_TOP20, JOINT, TASK as PREVIOUS

TASK = Path("RESULTS/JOB5-WINRATE-LOSS-ATTRIBUTION-20261119")
LOCAL = Path("DATA/local/job5-winrate-loss-attribution")
CARRIERS = {"v5": ENTRY_TOP20, "winner_add": ADD, "joint": JOINT}
SPLIT = "2022-01-01"
ZERO = D(0)
EPS = D(".000001")
MILLION = 1_000_000
VOLUME = "new_entry_volume_confirmation"
CASH_CONTROL = "same_planned_entry_budget_control"
PROBES = {
    "two_day_negative": ("ret2_direction", "nonpositive"),
    "five_day_negative": ("ret5_direction", "nonpositive"),
    "ten_day_negative": ("ret10_direction", "nonpositive"),
    "weak_relative_strength": ("relative_strength", "nonpositive"),
    "liquidity_below_20m": ("liquidity", "under_20m"),
    "volume_below_recent_average": ("volume_ratio", "below_one"),
}
SELECTION = {
    "minimum_development_episodes_per_side": 100,
    "minimum_win_lower_gap_pp": 5,
    "minimum_development_years_same_direction": 3,
    "minimum_retained_known_positive_pnl": .85,
    "require_negative_net_profit_on_flagged_completed_v5_episodes": True,
    "confirmation_carriers": "At least one other carrier has same direction and sample support. They share market paths.",
    "first_choice": "Largest development V5 lower-win gap across eligible probes, then lexicographic",
    "policy": "Block only the flagged new stock admission. Preserve existing holdings, G and obligatory exits.",
}


def number(value):
    return D(str(value))


def zipped(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def is_number(value):
    return value is not None and isfinite(value)


def level(value, cutoff, lower, higher, inclusive=False):
    if not is_number(value):
        return "unknown"
    return lower if (value <= cutoff if inclusive else value < cutoff) else higher


def decision_state(row, g_cap):
    return {
        **{f"ret{n}_direction": level(row.get(f"ret{n}"), 0, "nonpositive", "positive", True)
           for n in (2, 5, 10)},
        "ret20_rank": level(row.get("ret20_percentile"), .95, "below_top05", "top05"),
        "relative_strength": level(row.get("relative_strength20"), 0, "nonpositive", "positive", True),
        "liquidity": level(row.get("liquidity_notional20"), 20 * MILLION, "under_20m", "at_least_20m"),
        "volume_ratio": level(row.get("volume_ratio_5_20"), 1, "below_one", "at_least_one"),
        "market": level(g_cap, 1, "capped", "fully_deployable"),
        "revenue_confirmation": str(bool(row["i_revenue_confirmed"])).lower()
        if row.get("i_revenue_confirmed") in (True, False) else "unknown",
    }


def components(trades, net, corporate):
    purchases = [r for r in trades if r.get("direction") == "BUY"]
    sales = [r for r in trades if r.get("direction") != "BUY"]
    buy_gross = sum((number(r["notional"]) for r in purchases), ZERO)
    sell_gross = sum((number(r["notional"]) for r in sales), ZERO)
    fees = -sum((number(r["fees"]) for r in trades), ZERO)
    trade_before_fees = sell_gross - buy_gross
    residual = net - trade_before_fees - fees
    entry = added = trimmed = None
    if not corporate:
        opening, exit_trade = purchases[0], sales[-1]
        exit_price = number(exit_trade["price"])
        entry = number(opening["delta_quantity"]) * (exit_price - number(opening["price"]))
        added = sum((number(r["delta_quantity"]) * (exit_price - number(r["price"])) for r in purchases[1:]), ZERO)
        trimmed = sum((number(r["quantity"] if "quantity" in r else abs(r["delta_quantity"])) *
                       (number(r["price"]) - exit_price) for r in sales[:-1]), ZERO)
        tolerance = max(EPS, buy_gross * D("1e-11"))
        if abs(entry + added + trimmed - trade_before_fees) > tolerance or abs(residual) > tolerance:
            raise ValueError("no-rights holding price and cash bridges disagree")
    return dict(net=net, buy_gross=buy_gross, sell_gross=sell_gross, fees=fees,
                trade_before_fees=trade_before_fees, rights_and_transfers=residual,
                entry_price_carry=entry, later_buy_price_carry=added, earlier_sell_price_timing=trimmed)


def cohort(rows):
    values = [(r, number(r["net"])) for r in rows]
    known = [v for r, v in values if not r["unknown"]]
    wins = sum(v > EPS and set(r["unknown"]).issubset(r["nonnegative_gaps"]) for r, v in values)
    losses = sum(v < -EPS for v in known)
    ties = sum(abs(v) <= EPS for v in known)
    unknown = len(rows) - wins - losses - ties
    positives = [v for v in known if v > EPS]
    negative = [v for v in known if v < -EPS]
    bridge = [r for r in rows if r.get("entry_price_carry") is not None]
    clean_loss = [r for r in bridge if not r["unknown"] and r["net"] < -EPS]
    by_code = defaultdict(lambda: ZERO)
    for r, v in values:
        if not r["unknown"] and "code" in r:
            by_code[r["code"]] += v
    symbol_profits = sorted((v for v in by_code.values() if v > EPS), reverse=True)
    return dict(
        completed=len(rows), wins=wins, losses=losses, ties=ties, unknown=unknown,
        lower=wins / len(rows) if rows else None, upper=(wins + unknown) / len(rows) if rows else None,
        median_known_pnl_ntd=median(known) if known else None, known_net_ntd=sum(known, ZERO),
        known_positive_pnl_ntd=sum(positives, ZERO), known_negative_pnl_ntd=sum(negative, ZERO),
        median_known_win_ntd=median(positives) if positives else None,
        median_known_loss_ntd=median(negative) if negative else None,
        mean_first_buy_nav=mean(r["first_buy_nav"] for r in rows if r.get("first_buy_nav") is not None)
            if any(r.get("first_buy_nav") is not None for r in rows) else None,
        close_exposure_nav_session_sum=sum(r.get("close_exposure_nav_session_sum", 0.) for r in rows),
        fees_ntd=-sum((r.get("fees", ZERO) for r in rows), ZERO),
        fees_per_opening_nav_sum=sum(r.get("fees_to_opening_nav", 0.) for r in rows),
        gross_positive_net_nonpositive=sum(v < -EPS and v-r.get("fees", ZERO) > EPS
                                           for r, v in values if not r["unknown"]),
        no_corporate_price_bridge_episodes=len(bridge),
        no_corporate_loss_price_bridge_count=len(clean_loss),
        no_corporate_loss_price_bridge={
            field: sum((r[field] for r in clean_loss), ZERO) for field in
            ("entry_price_carry", "later_buy_price_carry", "earlier_sell_price_timing", "fees", "net")},
        rights_and_transfers_known_ntd=sum((r.get("rights_and_transfers", ZERO)
                                            for r, _ in values if not r["unknown"]), ZERO),
        top3_share_positive_symbol_net=float(sum(symbol_profits[:3], ZERO) / sum(symbol_profits, ZERO))
            if symbol_profits else None,
    )


def window_path(navs, years):
    opening, peak, drawdown = navs[0], navs[0], 0.
    for value in navs:
        peak = max(value, peak)
        drawdown = min(drawdown, value / peak - 1)
    multiple = navs[-1] / opening
    return dict(cagr=multiple ** (1 / years) - 1, terminal_multiple=multiple,
                return_fraction=multiple - 1, mdd=drawdown)


def partition(row):
    if row["first"] >= SPLIT:
        return "verification"
    if row["last"] < SPLIT:
        return "development"
    return "boundary_carried"


def read_sources(repo, bundles, dates):
    import pandas as pd

    from CODE.research.job4_opportunity_book import load_book

    signals, releases = set(), set()
    for data in bundles:
        signals.update((r["decision_date"], r["code"]) for r in data["actions"] if r.get("direction") == "BUY")
        releases.update((r["date"], r["key"].split("/")[1]) for r in data["rights"]
                        if r["kind"] == "STOCK_RELEASE_CLOSE")
    indices = {day: index for index, day in enumerate(dates)}
    requested_codes = {code for _, code in signals | releases}
    feature_cols = ["ret10", "ret20_percentile", "relative_strength20", "liquidity_notional20",
                    "volume_ratio_5_20", "i_revenue_confirmed", "native_signal_score",
                    "G_deployable_cap", "G_state", "ca_quarantine_clean"]
    keep = ["date", "code", "close", *feature_cols]
    history = pd.DataFrame()
    lookup, closing = {}, defaultdict(dict)
    for year in range(2017, 2026):
        current = load_book(repo, year)
        current = current.loc[current.code.isin(requested_codes), keep]
        current = current.assign(session=current.date.dt.strftime("%Y-%m-%d").map(indices))
        current = current.loc[current.session.notna()]
        current = pd.concat([history, current], ignore_index=True).sort_values(["code", "date"])
        for n in (2, 5):
            grouped = current.groupby("code", sort=False)
            prior = grouped.close.shift(n)
            prior_session = grouped.session.shift(n)
            current[f"ret{n}"] = (current.close / prior - 1).where(
                current.session.sub(prior_session).eq(n) & prior.gt(0) &
                current.close.gt(0) & current.ca_quarantine_clean.eq(True))
        history = current.groupby("code", sort=False).tail(5)[keep + ["session"]]
        for r in current.loc[current.date.dt.year.eq(year)].itertuples(index=False):
            day = r.date.date().isoformat()
            key = (day, r.code)
            if key in signals:
                lookup[key] = r._asdict()
            if key in releases and is_number(r.close) and r.close > 0:
                closing[day][r.code] = r.close
    return lookup, closing


def verifier(repo):
    path = repo / PREVIOUS / "EVIDENCE/verify-frontier.py"
    spec = spec_from_file_location("previous_frontier_audit", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rebuild(auditor, data, dates, maturity, signals, closing, pinned):
    class TradeEpisodes(auditor.Episodes):
        def trade(self, day, trade):
            previous = self.active.get(trade["code"])
            super().trade(day, trade)
            row = self.active[trade["code"]] if trade.get("direction") == "BUY" else previous
            row.setdefault("trades", []).append(trade)

        def observe_open(self, event):
            code = event["code"] if "code" in event else event["key"].split("/")[1]
            if code in self.active:
                self.active[code]["corporate"] = True
            super().observe_open(event)

        def observe_close(self, event, marks):
            super().observe_close(event, marks)
            code = event["key"].split("/")[1]
            if code in self.active and event["kind"] == "STOCK_RELEASE_CLOSE":
                self.active[code]["corporate"] = True

    with patch.object(auditor, "Episodes", TradeEpisodes):
        periods, accounting, _ = auditor.audit(data, dates, maturity, closing)

    # Recomputed episodes must match the separately pinned reconstruction, including open rows.
    if pinned is not None:
        for actual, expected in ((periods.completed, pinned["closed"]), (list(periods.active.values()), pinned["open"])):
            clean = [{k: v for k, v in r.items() if k not in {"trades", "corporate"}} for r in actual]
            if json.loads(json.dumps(clean, default=str)) != expected:
                raise ValueError("archived episode identity drift")

    nav = {r["date"]: r["nav"] for r in data["ledger"]}
    positions = {r["date"]: r for r in data["positions"]}
    offsets = {day: i for i, day in enumerate(dates)}
    rows = []
    for episode in periods.completed:
        first, last, code = (episode[k] for k in ("first", "last", "code"))
        trades = episode.pop("trades", [])
        purchase = next((r for r in trades if r.get("direction") == "BUY"), None)
        if purchase and episode["opening_source"] != "CORPORATE_STOCK":
            source = signals.get((purchase["decision_date"], code), {})
            opening_nav = nav[purchase["decision_date"]]
        else:
            source = {}
            opening_nav = nav[first]
        first_index, last_index = offsets[first], offsets[last]
        held_dates = dates[first_index:last_index]
        marks = [positions[day]["marks"].get(code) for day in held_dates]
        exposure = sum(positions[day]["positions"].get(code, 0.) * positions[day]["marks"].get(code, 0.) / nav[day]
                       for day in held_dates)
        decision = decision_state(source, source.get("G_deployable_cap"))
        buy_reasons = Counter(r["reason"] for r in trades if r.get("direction") == "BUY")
        sales = [r for r in trades if r.get("direction") != "BUY"]
        sell_reasons = Counter(r["reason"] for r in sales)
        categories = dict(
            hold_slices="0_to_5" if last_index-first_index <= 5 else "6_to_20"
            if last_index-first_index <= 20 else "21_plus",
            adds="with_add" if episode["add_count"] else "no_add",
            partial_sells="with_partial" if len(sales) > 1 else "no_partial",
            total_fills="2_to_4" if len(trades) < 5 else "5_plus",
            exit_reason=sales[-1]["reason"] if sales else "corporate_close",
            entry_source=episode["opening_source"],
        )
        for n in (1, 3, 5):
            mark = marks[n-1] if len(marks) >= n else None
            categories[f"held_close_{n}"] = level(mark / purchase["price"] - 1 if mark and purchase else None,
                                                   0, "nonpositive", "positive", True)
        corporate = (episode.pop("corporate", False) or bool(episode["corporate_stock_transfers"])
                     or episode["opening_source"] == "CORPORATE_STOCK" or not sales)
        attribution = components(trades, episode["net"], corporate)
        rows.append(dict(episode, **{k: v for k, v in attribution.items() if k != "net"},
                         decision_date=purchase["decision_date"] if purchase and source else None,
                         decision=decision, diagnostic=categories, market_state=source.get("G_state") if isinstance(source.get("G_state"), str) else None,
                         native_signal_score=source.get("native_signal_score")
                         if is_number(source.get("native_signal_score")) else None,
                         closing_exposure_days=len(held_dates), close_exposure_nav_session_sum=exposure,
                         first_buy_nav=purchase["notional"] / opening_nav if purchase else None,
                         fees_to_opening_nav=float(-attribution["fees"]) / opening_nav,
                         buy_reasons=buy_reasons, sell_reasons=sell_reasons,
                         corporate=corporate))
    return rows, accounting, len(periods.active)


def cells(rows, key):
    groups = defaultdict(list)
    for row in rows:
        for field, value in row[key].items():
            groups[field, value].append(row)
    return {f"{field}:{value}": cohort(group) for (field, value), group in sorted(groups.items())}


def cross_cells(rows):
    groups = defaultdict(list)
    for r in rows:
        d, h = r["decision"], r["diagnostic"]
        for group in (
            ("score_liquidity_market", r["score_band"], d["liquidity"], d["market"]),
            ("early_direction_holding", h["held_close_3"], h["adds"], h["hold_slices"]),
            ("turnover_exit", h["total_fills"], h["exit_reason"], h["partial_sells"]),
        ):
            groups[group].append(r)
    return {"|".join(key): cohort(group) for key, group in sorted(groups.items())}


def probe(rows, flag):
    field, label = PROBES[flag]
    flagged = [r for r in rows if r["decision"][field] == label]
    comparison = [r for r in rows if r["decision"][field] not in {label, "unknown"}]
    a, b = cohort(flagged), cohort(comparison)
    years = {}
    for year in sorted({r["first"][:4] for r in rows}):
        left = cohort([r for r in flagged if r["first"].startswith(year)])
        right = cohort([r for r in comparison if r["first"].startswith(year)])
        years[year] = {"flagged": left["completed"], "unflagged": right["completed"],
                       "win_gap_pp": 100*(right["lower"]-left["lower"])
                       if left["completed"] and right["completed"] else None}
    total_positive = cohort(rows)["known_positive_pnl_ntd"]
    return dict(flagged=a, unflagged=b, observed_years=years,
                unknown_feature=len(rows)-len(flagged)-len(comparison),
                win_gap_pp=100*(b["lower"]-a["lower"]) if a["completed"] and b["completed"] else None,
                retained_positive_pnl=float(1-a["known_positive_pnl_ntd"]/total_positive)
                if total_positive else None)


def supported(evidence):
    return (min(evidence["flagged"]["completed"], evidence["unflagged"]["completed"])
            >= SELECTION["minimum_development_episodes_per_side"]
            and evidence["win_gap_pp"] >= SELECTION["minimum_win_lower_gap_pp"]
            and sum(y["win_gap_pp"] is not None and y["win_gap_pp"] > 0
                    for y in evidence["observed_years"].values())
            >= SELECTION["minimum_development_years_same_direction"])


def select_probe(development):
    scores = {}
    for name in PROBES:
        base = development["v5"][name]
        if (supported(base) and base["flagged"]["known_net_ntd"] < 0
                and base["retained_positive_pnl"] is not None
                and base["retained_positive_pnl"] >= SELECTION["minimum_retained_known_positive_pnl"]
                and any(supported(development[key][name]) for key in ("winner_add", "joint"))):
            scores[name] = base["win_gap_pp"]
    return min(scores, key=lambda name: (-scores[name], name), default=None)


def retained_winners(base, comparison, window):
    source = {(r["code"], r["first"]): r for r in base
              if partition(r) == window and not r["unknown"] and r["net"] > EPS}
    winners = {(r["code"], r["first"]): r for r in comparison
               if not r["unknown"] and r["net"] > EPS}
    common = source.keys() & winners.keys()
    total = sum((r["net"] for r in source.values()), ZERO)
    return dict(total=len(source), same_code_entry_date_still_win=len(common),
                share_known_positive_pnl_on_exact_retained_winners=
                float(sum((source[key]["net"] for key in common), ZERO) / total) if total else None)


def summarize(rows, data, benchmark, execution, open_count, score_boundary):
    from CODE.job5.replay_v5_preopen_35bps import metrics

    for r in rows:
        r["score_band"] = level(r["native_signal_score"], score_boundary, "below_development_median",
                                "at_least_development_median")
        r["decision"]["native_signal_score"] = r["score_band"]
    path = metrics(data["ledger"], benchmark)
    annual = path["annual_or_partial"]
    strongest = max(annual, key=lambda year: annual[year]["return"])
    values = [r["nav"] for r in data["ledger"]]
    prior = max(i for i, r in enumerate(data["ledger"]) if r["date"] < SPLIT)
    windows = {}
    for name in ("development", "verification", "boundary_carried"):
        group = [r for r in rows if partition(r) == name]
        windows[name] = dict(all=cohort(group), decision=cells(group, "decision"),
                             diagnostics=cells(group, "diagnostic"), crossings=cross_cells(group))
    annual_cohorts = {year: cohort([r for r in rows if r["first"].startswith(year)]) for year in annual}
    funds = {}
    for name, ledger in (("full", data["ledger"]), ("verification", data["ledger"][prior+1:])):
        funds[name] = dict(
            stock_and_claim_exposure=mean((r["stocks"]+float(r["stock_claim"]))/r["nav"] for r in ledger),
            preopen_confirmed_buying_power_nav=mean(float(r["funding"]["confirmed_power"])/r["nav"] for r in ledger),
            bank_cash_close_nav=mean(float(r["funding"]["bank_close"])/r["nav"] for r in ledger),
            economic_cash_close_nav=mean(float(r["economic_cash"])/r["nav"] for r in ledger),
            one_way_turnover_annualized=sum(float(r["fees"])/.0035/r["nav"] for r in ledger)
            / (8 if name == "verification" else 18),
        )
    return dict(full_path=path, full_episodes=cohort(rows), open_at_end=open_count, funding_exposure=funds,
                verification_path=window_path(values[prior:], 4),
                development_path=window_path([MILLION, *values[:prior+1]], 5),
                relative_gap_pp={y: 100*(annual[y]["return"]-annual[y]["0050_return"]) for y in ("2019","2024")},
                fixed_path_strongest_year=strongest,
                fixed_path_cagr_excluding_strongest_year=prod(1+item["return"] for year,item in annual.items()
                                                             if year != strongest)**(1/8)-1,
                annual_entry_cohorts=annual_cohorts, windows=windows, execution=execution)


def run(repo):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research.job4_rotation_metrics import _benchmark

    auditor = verifier(repo)
    prev = repo / PREVIOUS / "EVIDENCE"
    pinned = json.loads((prev / "artifact-index.json").read_bytes())
    file_pins = {name: item["sha256"] for name, item in pinned["files"].items()}
    dates, settlement = calendars(repo)
    maturity = dict(zip(settlement, settlement[2:]))
    benchmark = _benchmark(repo, dates)
    data, original = {}, {}
    for name, carrier in CARRIERS.items():
        for suffix, store in (("ledger", data), ("episodes", original)):
            path = prev / f"{carrier}-{suffix}.json.gz"
            if file_pins[path.name] != digest(path):
                raise ValueError(f"prior artifact digest drift: {path.name}")
            store[name] = zipped(path)
    if any([r["g_cap"] for r in bundle["ledger"]] != [r["g_cap"] for r in data["v5"]["ledger"]]
           for bundle in data.values()):
        raise ValueError("incumbent G path drift")
    parity = auditor.baseline_match(data["v5"])
    signals, closing = read_sources(repo, data.values(), dates)
    rows, accounting, open_counts = {}, {}, {}
    for name in CARRIERS:
        rows[name], accounting[name], open_counts[name] = rebuild(
            auditor, data[name], dates, maturity, signals, closing, original[name])
        print("Reconciled", name, len(rows[name]), flush=True)
    development = {name: [r for r in group if partition(r) == "development"] for name, group in rows.items()}
    scores = [r["native_signal_score"] for r in development["v5"] if r["native_signal_score"] is not None]
    score_boundary = median(scores)
    dev_probes = {name: {flag: probe(group, flag) for flag in PROBES} for name, group in development.items()}
    chosen = select_probe(dev_probes)
    out = repo / LOCAL
    out.mkdir(parents=True, exist_ok=True)
    write(out / "development-decision.json", dict(probes=dev_probes, selected_probe=chosen,
                                                criteria=SELECTION, development_score_median=score_boundary))
    report = {name: summarize(group, data[name], benchmark, accounting[name], open_counts[name], score_boundary)
              for name, group in rows.items()}
    verification = {name: [r for r in group if partition(r) == "verification"] for name, group in rows.items()}
    verification_probes = {name: {flag: probe(group, flag) for flag in PROBES} for name, group in verification.items()}
    winners = {name: {window: retained_winners(rows["v5"], group, window) for window in ("development", "verification")}
               for name, group in rows.items() if name != "v5"}
    write(out / "summary.json", dict(
        baseline_archive_parity=parity, input_sha256={key: value for key,value in file_pins.items()
                                                     if any(key.startswith(f"{label}-") for label in CARRIERS.values())},
        selected_probe=chosen, variants=report, verification_probes=verification_probes, paired_winner_retention=winners))
    episodes = out / "attributed-episodes.json"
    write(episodes, rows)
    (out / "attributed-episodes.json.gz").write_bytes(gzip.compress(episodes.read_bytes(), mtime=0))
    print("Development-selected probe:", chosen, flush=True)


def entry_changes(new_targets, flagged_codes, match_cash):
    flagged = new_targets.keys() & flagged_codes
    if not flagged:
        return {}
    if not match_cash:
        return {code: 0. for code in sorted(flagged)}
    factor = 1 - sum(new_targets[code] for code in sorted(flagged)) / sum(new_targets.values())
    return {code: weight * factor for code, weight in new_targets.items()}


def volume_flags(repo, dates):
    import pandas as pd

    from CODE.research.job4_opportunity_book import load_book

    following = dict(zip(dates, dates[1:]))
    result = defaultdict(set)
    for year in range(2017, 2026):
        book = load_book(repo, year)
        columns = ["date", "code", "earliest_executable_date", "volume_ratio_5_20"]
        masks = book.volume_ratio_5_20.ge(0) & book.volume_ratio_5_20.lt(1)
        for signal_date, code, earliest, ratio in book.loc[masks, columns].itertuples(index=False, name=None):
            day = signal_date.date().isoformat()
            if day in following and pd.notna(earliest) and earliest.date().isoformat() == following[day] and isfinite(ratio):
                result[day].add(code)
    return result


def read_volume_policy(flags):
    class VolumeEntryPolicy(frontier.ExecutionPolicy):
        def preview(self, chain, ranks, native, funding, wallet, targets, prices, parameters):
            from CODE.job5.native_v5_t2_only import wallet_quantities

            signal = parameters["decision_date"].date().isoformat()
            held = wallet_quantities(wallet)
            entries = {str(r.code): r.target_weight for r in targets.itertuples(index=False)
                       if r.reason == "NEW_ENTRY" and r.tradable and r.target_weight > 0
                       and held.get(str(r.code), 0) <= 0}
            changes = entry_changes(entries, flags.get(signal, set()), self.label == CASH_CONTROL)
            planned = dict(flagged_count=len(entries.keys() & flags.get(signal, set())),
                           withheld=sum(entries[key]-value for key, value in changes.items()))
            return changes, planned

        def execute(self, chain, ranks, native, funding, wallet, targets, prices, **parameters):
            try:
                return super().execute(chain, ranks, native, funding, wallet, targets, prices, **parameters)
            except ValueError as error:
                if str(error) != frontier.CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                    raise
                # The shared executor already rolled back the unbooked preview's funding.
                # Preserve the entry policy and retry only this band/holding conflict.
                result, (changes, planned) = super().execute(
                    chain, ranks, native, funding, wallet, targets, prices,
                    **{**parameters, "no_trade_band_bps": 0.})
                return result, (changes, dict(planned, capacity_fallback=True))

        def commit(self, day, receipt, actions):
            changes, planned = receipt
            super().commit(day, (changes, None), actions)
            if changes:
                self.counts["entry_policies_applied"] += 1
                self.counts["flagged_entry_targets"] += planned["flagged_count"]
                self.counts["planned_budget_withheld_micro_nav_sum"] += round(planned["withheld"] * 1e6)
            if planned.get("capacity_fallback"):
                self.counts["capacity_zero_band_fallback"] += 1
            if changes or planned.get("capacity_fallback"):
                # The preceding base record contains only changed targets.
                record = {"date": day, "planned": planned}
                if changes:
                    self.records[-1].update(record)
                else:
                    self.records.append(record)
    return VolumeEntryPolicy


def replay_selected(repo, only_evaluate=False):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research.job4_rotation_metrics import _benchmark

    out = repo / LOCAL
    decision = json.loads((out / "development-decision.json").read_bytes())
    if decision["selected_probe"] != "volume_below_recent_average":
        raise ValueError("the volume policy requires the recorded development selection")
    dates, settlement = calendars(repo)
    if not only_evaluate:
        policy = read_volume_policy(volume_flags(repo, dates))
        with patch.object(frontier, "ExecutionPolicy", policy), patch.object(frontier, "LOCAL", out):
            frontier.run(repo, [VOLUME, CASH_CONTROL])
    data = {name: zipped(out / name / "ledger.json.gz") for name in (VOLUME, CASH_CONTROL)}
    pinned_baseline = repo / PREVIOUS / "EVIDENCE" / f"{ENTRY_TOP20}-ledger.json.gz"
    base_pins = json.loads((repo / PREVIOUS / "EVIDENCE/artifact-index.json").read_bytes())["files"]
    if digest(pinned_baseline) != base_pins[pinned_baseline.name]["sha256"]:
        raise ValueError("baseline digest drift")
    baseline_data = zipped(pinned_baseline)
    baseline_caps = [r["g_cap"] for r in baseline_data["ledger"]]
    if any([r["g_cap"] for r in bundle["ledger"]] != baseline_caps for bundle in data.values()):
        raise ValueError("candidate changed the incumbent G envelope")
    maturity = dict(zip(settlement, settlement[2:]))
    benchmark = _benchmark(repo, dates)
    signals, closing = read_sources(repo, data.values(), dates)
    auditor = verifier(repo)
    baseline = zipped(out / "attributed-episodes.json.gz")["v5"]
    for r in baseline:
        r["net"] = number(r["net"])
    all_rows, outputs = {}, {}
    for name, bundle in data.items():
        rows, execution, open_count = rebuild(auditor, bundle, dates, maturity, signals, closing, None)
        if execution["cap_exceedance_at_open_days"]:
            raise ValueError("actual preopen exposure exceeds G")
        outputs[name] = summarize(rows, bundle, benchmark, execution, open_count, decision["development_score_median"])
        outputs[name]["policy_counts"] = bundle["policy_counts"]
        outputs[name]["retained_v5_winners"] = {window: retained_winners(baseline, rows, window)
                                              for window in ("development", "verification")}
        all_rows[name] = rows
        print("Reconciled challenger/control", name, len(rows), flush=True)
    outputs[VOLUME]["retained_cash_control_winners"] = {
        window: retained_winners(all_rows[CASH_CONTROL], all_rows[VOLUME], window)
        for window in ("development", "verification")}
    write(out / "challenger-summary.json", outputs)
    episode_path = out / "challenger-episodes.json"
    write(episode_path, all_rows)
    (out / "challenger-episodes.json.gz").write_bytes(gzip.compress(episode_path.read_bytes(), mtime=0))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--replay-selected", action="store_true")
    parser.add_argument("--audit-challenger", action="store_true")
    args = parser.parse_args()
    with localcontext() as context:
        context.prec = 60
        if args.replay_selected or args.audit_challenger:
            replay_selected(Path.cwd(), only_evaluate=args.audit_challenger)
        else:
            run(Path.cwd())


if __name__ == "__main__":
    main()
