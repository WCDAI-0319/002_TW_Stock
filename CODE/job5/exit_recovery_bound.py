"""Reconcile the joint V5 account and bound fee-positive earlier liquidations."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from hashlib import sha256
from pathlib import Path
from statistics import mean
from unittest.mock import patch
import gzip
import json
import math

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior

TASK = Path("RESULTS/JOB5-EXIT-RECOVERY-BOUND-20261120")
LOCAL = Path("DATA/local/job5-exit-recovery")
LABEL = "joint_profit_fade_exit"
CAUSE = "DEVELOPMENT_FROZEN_FEE_POSITIVE_FADE"
FEE = D(".0035")
EPS = prior.EPS
ZERO = D(0)
BEFORE_OPEN = {
    "RECOGNIZE", "PENDING_SOURCE_GAP", "OPTION_RECOGNIZE", "OPTION_PAID",
    "OPTION_EXPIRED", "CAPITAL_CONVERSION_PREOPEN",
}
AFTER_OPEN = {"CASH_CLOSE", "FRACTION_CASH_CLOSE", "STOCK_RELEASE_CLOSE"}
DEVELOPMENT = dict(max_sessions=5, minimum_net_return=.005, minimum_fade=.01)


def episode_key(row):
    return row["code"], row["first"], row["last"]


def certified_status(row):
    net = D(row["net"])
    if net > EPS and set(row["unknown"]).issubset(row["nonnegative_gaps"]):
        return "winner"
    if row["unknown"]:
        return "original_unknown"
    return "loser" if net < -EPS else "tie"


def archive(repo):
    previous = repo / frontier.TASK / "EVIDENCE"
    index = frontier.read(previous / "artifact-index.json")["files"]
    names = [frontier.JOINT + suffix for suffix in ("-ledger.json.gz", "-episodes.json.gz")]
    names += ["verify-frontier.py"]
    pins = {}
    for name in names:
        path = previous / name
        pins[path.relative_to(repo).as_posix()] = sha256(path.read_bytes()).hexdigest()
        assert pins[path.relative_to(repo).as_posix()] == index[name]["sha256"]
    ledger, pinned = [prior.zipped(previous / name) for name in names[:2]]
    return ledger, pinned, pins


def quotes(repo, data, dates):
    from CODE.research.job4_opportunity_book import load_book

    wanted = defaultdict(set)
    for i, row in enumerate(data["positions"]):
        wanted[row["date"]].update(row["positions"])
        if i + 1 < len(dates):
            wanted[dates[i+1]].update(row["positions"])
    for event in data["rights"]:
        if event["kind"] == "STOCK_RELEASE_CLOSE":
            wanted[event["date"]].add(event["key"].split("/")[1])
    result = {}
    for year in range(2017, 2026):
        book = load_book(repo, year)
        frame = book[["date", "code", "open", "close", "volume"]]
        for date, rows in frame.groupby("date", sort=False):
            day = date.date().isoformat()
            for r in rows.loc[rows.code.isin(wanted[day])].itertuples(index=False):
                result[day, r.code] = tuple(prior.number(p) if math.isfinite(p) and p > 0 else None
                                            for p in (r.open, r.close, r.volume))
    return result


def trace(repo, data, dates, maturity, market, pinned=None):
    """Record the actual owned inventory and cash flow at each possible sell open."""
    auditor = prior.verifier(repo)
    releases = defaultdict(dict)
    cash_payments = {}
    for row in data["rights"]:
        if row["kind"] == "STOCK_RELEASE_CLOSE":
            code = row["key"].split("/")[1]
            price = market.get((row["date"], code), (None, None, None))[1]
            if price is not None:
                releases[row["date"]][code] = float(price)
        if row["kind"] == "CASH_CLOSE":
            cash_payments[row["key"]] = D(row["cash"])
    verified, accounting, _ = auditor.audit(data, dates, maturity, releases)
    if pinned is not None:
        comparisons = ((verified.completed, pinned["closed"]), (list(verified.active.values()), pinned["open"]))
        for actual, saved in comparisons:
            for b, a in zip(saved, json.loads(json.dumps(actual, default=str)), strict=True):
                # Decimal zero exponents are serialization details, not accounting values.
                numeric = {"net", "notional", "quantity"}
                assert all(D(a[k]) == D(b[k]) if k in numeric else a[k] == b[k] for k in b), (a, b)

    episodes = auditor.Episodes()
    trades = auditor.group(data["actions"], "execution_date")
    events = auditor.group(data["rights"], "date")
    gaps = data["custody"]["pending"]
    for i, day in enumerate(dates):
        prior_positions = data["positions"][i-1]["positions"] if i else {}
        for event in events[day]:
            kind = event["kind"]
            if kind not in BEFORE_OPEN:
                continue
            key = event.get("key")
            code = event["code"] if "code" in event else key.split("/")[1]
            row = episodes.active.get(code)
            if row is not None:
                ordinary = (kind == "RECOGNIZE" and not event["whole"] and
                            event["fraction_cash"] == "0" and key in cash_payments and key not in gaps)
                if ordinary and D(event["cash"]) == cash_payments[key]:
                    row.setdefault("vested_cash", {})[key] = cash_payments[key]
                else:
                    row["complex_rights"] = True
            episodes.observe_open(event)

        for code, row in episodes.active.items():
            if i == 0 or code not in prior_positions:
                continue
            assert row["first"] < day and row["quantity"] > 0
            if not row.get("complex_rights"):
                assert abs(row["quantity"] - prior.number(prior_positions[code])) < EPS
            row.setdefault("snapshots", []).append(dict(
                decision=dates[i-1], day=day, quantity=row["quantity"],
                net=row["net"] + sum(row.get("vested_cash", {}).values(), ZERO),
                buys=row.get("buys", ZERO), complex_rights=row.get("complex_rights", False)))

        for trade in trades[day]:
            code = trade["code"]
            old = episodes.active.get(code)
            episodes.trade(day, trade)
            buy = trade.get("direction") == "BUY"
            row = episodes.active[code] if buy else old
            if buy:
                row["buys"] = row.get("buys", ZERO) + prior.number(trade["notional"])
            row.setdefault("actions", []).append(trade)
        for event in events[day]:
            if event["kind"] not in AFTER_OPEN:
                continue
            code = event["key"].split("/")[1]
            origin = episodes.origin.get(event["key"])
            if origin is not None:
                origin.get("vested_cash", {}).pop(event["key"], None)
            episodes.observe_close(event, releases[day])
            if event["kind"] == "STOCK_RELEASE_CLOSE" and code in episodes.active:
                episodes.active[code]["complex_rights"] = True

    episodes.finalize(data)
    episodes.screen_nonnegative(gaps)
    for actual, audited in ((episodes.completed, verified.completed),
                            (episodes.active.values(), verified.active.values())):
        for a, b in zip(actual, audited, strict=True):
            assert {k:a[k] for k in b} == b
    return episodes, accounting


def liquidation_net(net, quantity, quote):
    return net + quantity * quote * (1 - FEE)


def evaluate_episode(row, market, maturity):
    """Count each earlier holding once, and keep unresolved dates outside the lower bound."""
    code, first, last = episode_key(row)
    opportunities = []
    uncertainty = Counter()
    no_open = 0
    for snap in row.get("snapshots", []):
        day, signal = snap["day"], snap["decision"]
        if not first < day < last:
            continue
        quote, _, volume = market.get((day, code), (None, None, None))
        prior_close = market.get((signal, code), (None, None, None))[1]
        if quote is None:
            no_open += 1
            if (day, code) not in market or volume is not None:
                uncertainty["unresolved_open_source"] += 1
            continue
        if snap["complex_rights"]:
            uncertainty["corporate_rights"] += 1
            continue
        net = liquidation_net(snap["net"], snap["quantity"], quote)
        if prior_close is None:
            if net > EPS:
                uncertainty["positive_open_without_valid_prior_close"] += 1
            continue
        opportunities.append(dict(
            decision=signal, open=day, due=maturity[day], quantity=snap["quantity"], quote=quote,
            prior_cash_flow_with_known_rights=snap["net"], net=net,
            reported_session_volume=volume))
    positive = [r for r in opportunities if r["net"] > EPS]
    status = "modeled_flip" if positive else "unresolved" if uncertainty else "never_flipped"
    best = max(opportunities, key=lambda r: r["net"], default=None)
    return dict(code=code, first=first, last=last, original_net=row["net"], status=status,
                first_positive=positive[0] if positive else None, best_open=best,
                volume_supported_flip=any(r["reported_session_volume"] is not None and
                    r["quantity"] <= r["reported_session_volume"] for r in positive),
                unresolved=dict(uncertainty), valid_opens=len(opportunities), no_native_open=no_open)


def summarize_bound(rows):
    losses = [row for row in rows if row["original_status"] == "loser"]
    counts = Counter(row["status"] for row in losses)
    lower = counts["modeled_flip"]
    upper = lower + counts["unresolved"]
    return dict(completed=len(rows), wins=sum(r["original_status"] == "winner" for r in rows),
                original_losses=len(losses), original_unknown=sum(r["original_status"] == "original_unknown"
                                                                 for r in rows),
                lower=lower, upper=upper, never_flipped=counts["never_flipped"],
                volume_supported=sum(r["volume_supported_flip"] for r in losses),
                unresolved_reasons=dict(Counter(reason for r in losses if r["status"] == "unresolved"
                                               for reason in r["unresolved"])))


def compare_development(episodes, market, maturity):
    """Evaluate the single fee-positive fade pre-specified for the development stage."""
    results = defaultdict(Counter)
    gains = Counter()
    for row in episodes:
        code, first, last = episode_key(row)
        if last >= "2022-01-01":
            continue
        status = certified_status(row)
        results[status]["episodes"] += 1
        peak = -math.inf
        triggers = []
        for age, snap in enumerate(row.get("snapshots", []), 1):
            signal, day = snap["decision"], snap["day"]
            if day >= last or snap["complex_rights"] or not snap["buys"]:
                break
            close = market.get((signal, code), (None, None, None))[1]
            quote = market.get((day, code), (None, None, None))[0]
            if close is None:
                continue
            value = float(liquidation_net(snap["net"], snap["quantity"], close) / snap["buys"])
            if should_exit(age, value, peak) and quote is not None:
                triggers.append(liquidation_net(snap["net"], snap["quantity"], quote))
                break
            peak = max(peak, value)
        if triggers:
            results[status]["triggers"] += 1
            results[status]["positive"] += int(triggers[0] > EPS)
            gains[status] += triggers[0] - row["net"]
    return dict(through="2021-12-31", rule=DEVELOPMENT, cohort=dict(results), delta_ntd=dict(gains))


def should_exit(age, value, peak):
    return (1 <= age <= DEVELOPMENT["max_sessions"] and value >= DEVELOPMENT["minimum_net_return"]
            and peak - value >= DEVELOPMENT["minimum_fade"])


def run_bound(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write

    ledger, pinned, pins = archive(repo)
    dates, settle = calendars(repo)
    maturity = dict(zip(settle, settle[2:]))
    market = quotes(repo, ledger, dates)
    episodes, accounting = trace(repo, ledger, dates, maturity, market, pinned)
    all_rows = []
    for row in episodes.completed:
        code, first, last = episode_key(row)
        original = certified_status(row)
        evaluated = evaluate_episode(row, market, maturity) if original == "loser" else {}
        all_rows.append(dict(evaluated, code=code, first=first, last=last, original_status=original))
    total = summarize_bound(all_rows)
    assert (total["completed"], total["wins"], total["original_losses"], total["original_unknown"],
            len(episodes.active)) == (2173, 911, 1245, 17, 1)
    required = (3 * total["completed"] + 4) // 5 - total["wins"]
    by_year = {year: summarize_bound([r for r in all_rows if r["first"].startswith(str(year))])
               for year in range(2017, 2026)}
    later = summarize_bound([r for r in all_rows if r["first"] >= prior.SPLIT])
    carry = summarize_bound([r for r in all_rows if r["first"] < prior.SPLIT <= r["last"]])
    development = compare_development(episodes.completed, market, maturity)
    bound = dict(total=total, required_flips=required, by_open_year=by_year, later=later, carried=carry,
                 development=development, source_sha256=pins, audited_original=accounting, terminal_open=1)
    write(output / "bound.json", bound)
    write_gzip(output / "original-episodes-and-bounds.json.gz", all_rows)
    print(json.dumps(bound, ensure_ascii=True, default=str), flush=True)


def action_cash(row):
    gross, fee = prior.number(row["notional"]), prior.number(row["fees"])
    if row.get("direction") == "BUY":
        return prior.number(row["delta_quantity"]), -gross - fee, gross
    quantity = row["delta_quantity"] if "delta_quantity" in row else -row["quantity"]
    return prior.number(quantity), gross - fee, ZERO


def same_quantity(a, b):
    return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-7)


class ProfitFadePolicy(frontier.ExecutionPolicy):
    def __init__(self, offsets, ca_dates):
        super().__init__(frontier.JOINT)
        self.offsets = offsets
        self.ca_dates = ca_dates
        self.held = {}

    def execute(self, chain, ranks, native, funding, wallet, targets, prices, **parameters):
        from CODE.job5.native_v5_t2_only import wallet_quantities

        signal = parameters["decision_date"].date().isoformat()
        today = parameters["execution_date"].date().isoformat()
        now = self.offsets[today]
        optional, next_peaks = {}, {}
        inventory = wallet_quantities(wallet)
        for row in targets.itertuples(index=False):
            code = str(row.code)
            watch = self.held.get(code)
            if watch is None or watch["complex"] or code in self.ca_dates[signal] | self.ca_dates[today]:
                continue
            age = now - watch["first"]
            if age > DEVELOPMENT["max_sessions"] or chain.mark_dates.get(code) != signal:
                continue
            if not same_quantity(inventory.get(code, 0.), watch["quantity"]):
                # Mandatory lot exits and pre-open capital changes have priority.
                continue
            mark = prior.number(chain.marks[code])
            value = float(liquidation_net(watch["net"], watch["quantity"], mark) / watch["buys"])
            next_peaks[code] = max(watch["peak"], value)
            if (row.reason not in frontier.PROTECTED | {"RISK_EXIT"} and row.tradable
                    and row.target_weight > 0. and should_exit(age, value, watch["peak"])):
                optional[code] = dict(decision=signal, code=code, age=age, close_net_return=value,
                                      peak_net_return=watch["peak"], decision_quantity=watch["quantity"])

        changes, _ = super().preview(chain, ranks, native, funding, wallet, targets, prices, parameters)
        changes.update({code:0. for code in optional})
        adjusted = targets
        if changes:
            adjusted = targets.copy()
            mapped = adjusted.code.astype(str).map(changes)
            adjusted["target_weight"] = mapped.where(mapped.notna(), adjusted.target_weight)
            mask = adjusted.code.astype(str).isin(optional)
            adjusted.loc[mask, "reason"] = "EXIT"
            adjusted.loc[mask, "routing_cause"] = CAUSE
            adjusted.loc[mask, "causal_facts"] = CAUSE
        remaining, count = funding.remaining, len(funding.orders)
        try:
            try:
                result = native(wallet, adjusted, prices, **parameters)
            except ValueError as error:
                if str(error) != frontier.CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                    raise
                # Roll back unfunded previews before the existing zero-band recovery.
                funding.remaining = remaining
                del funding.orders[count:]
                result = native(wallet, adjusted, prices, **{**parameters, "no_trade_band_bps":0.})
                next_peaks["capacity_fallback"] = True
        except Exception:
            funding.remaining = remaining
            del funding.orders[count:]
            raise
        after = wallet_quantities(result["wallet"])
        return result, (changes, optional, next_peaks, after)

    def commit(self, day, receipt, actions):
        changes, optional, peaks, after = receipt
        if peaks.pop("capacity_fallback", False):
            self.counts["capacity_fallback"] += 1
        for code, watch in self.held.items():
            watch["peak"] = peaks.get(code, watch["peak"])
            if code in self.ca_dates[day]:
                watch["complex"] = True
        fills = {}
        for action in actions:
            code = action["code"]
            quantity, cash, buys = action_cash(action)
            watch = self.held.get(code)
            if watch is None and quantity > 0:
                watch = dict(first=self.offsets[day], quantity=ZERO, net=ZERO, buys=ZERO,
                             complex=code in self.ca_dates[day], peak=-math.inf)
                self.held[code] = watch
            if watch is not None:
                watch["quantity"] += quantity
                watch["net"] += cash
                watch["buys"] += buys
                if watch["quantity"] <= 0 or same_quantity(watch["quantity"], 0.):
                    self.held.pop(code)
            if action.get("routing_cause") == CAUSE:
                assert code not in after and code in optional
                fills[code] = dict(optional[code], quantity=-quantity, net_sale=cash,
                                   fee=action["fees"], open=action["price"])
        for code, watch in list(self.held.items()):
            if code not in after:
                del self.held[code]
            elif not same_quantity(watch["quantity"], after[code]):
                watch["complex"] = True
                watch["quantity"] = prior.number(after[code])
        assert set(fills) == set(optional)
        super().commit(day, (changes, None), actions)
        if fills:
            self.records[-1]["fade_exits"] = list(fills.values())
            self.counts["fade_exits"] += len(fills)


def replay(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import calendars

    bound = frontier.read(output / "bound.json")
    if bound["total"]["lower"] < bound["required_flips"]:
        raise ValueError("cannot replay unless supported headroom reaches the flip requirement")
    frozen = frontier.read(output / "frozen-rule.json")
    assert frozen["parameters"] == DEVELOPMENT
    assert frozen["policy_source_sha256"] == sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()
    dates, _ = calendars(repo)
    offsets = {day:i for i, day in enumerate(dates)}
    ca_dates = defaultdict(set)
    source_inputs = frontier.source_inputs

    def inputs(root):
        events, capital, grace, clock, case = source_inputs(root)
        for day, codes in events.items():
            ca_dates[day].update(codes)
        for day, rows in capital.items():
            ca_dates[day].update(row["code"] for row in rows)
        return events, capital, grace, clock, case

    # The inherited runner still obtains prior-date ranks and uses the joint
    # policy's weak-market and winner-add controls for the candidate.
    with patch.object(frontier, "LOCAL", LOCAL), patch.object(frontier, "source_inputs", inputs), \
            patch.object(frontier, "ExecutionPolicy", lambda _: ProfitFadePolicy(offsets, ca_dates)), \
            patch.dict(frontier.ENTRY_CUTS, {LABEL:frontier.ENTRY_CUTS[frontier.JOINT]}):
        frontier.run(repo, [LABEL])


def episode_metrics(rows):
    counts = Counter(map(certified_status, rows))
    completed = len(rows)
    wins, unknown = counts["winner"], counts["original_unknown"]
    fees = sum((prior.number(trade["fees"]) for row in rows for trade in row.get("actions", ())), ZERO)
    return dict(completed=completed, wins=wins, losses=counts["loser"], ties=counts["tie"],
                unknown=unknown, lower=wins / completed if completed else None,
                upper=(wins + unknown)/completed if completed else None, completed_episode_fees_ntd=fees)


def snapshot_metrics(data, episodes, benchmark, auditor_metrics):
    from CODE.job5.replay_v5_preopen_35bps import metrics

    rows = episodes.completed
    ledger = data["ledger"]
    i = next(i for i, row in enumerate(ledger) if row["date"] >= prior.SPLIT)
    performance = metrics(ledger, benchmark)
    periods = {}
    for name, group, led, path in (
        ("full", rows, ledger, performance),
        ("verification", [r for r in rows if r["first"] >= prior.SPLIT], ledger[i:],
         prior.window_path([r["nav"] for r in ledger[i-1:]], 4)),
    ):
        stats = episode_metrics(group)
        periods[name] = dict(path=path, episodes=stats,
                             fees_ntd=sum(r["fees"] for r in led),
                             mean_preopen_power_nav=mean(float(r["funding"]["confirmed_power"])/r["nav"] for r in led),
                             mean_bank_close_nav=mean(float(r["funding"]["bank_close"])/r["nav"] for r in led),
                             mean_exposure_nav=mean((r["stocks"] + float(r["stock_claim"]))/r["nav"] for r in led),
                             gaps_pp=dict(cagr=(.50-path["cagr"])*100, lower_win=(.60-stats["lower"])*100),
                             wins_missing=(3*len(group)+4)//5-stats["wins"])
    periods["terminal_open"] = len(episodes.active)
    periods["boundary_carried"] = episode_metrics([r for r in rows if r["first"] < prior.SPLIT <= r["last"]])
    periods["accounting"] = auditor_metrics
    periods["t2_terminal"] = data["terminal_trade_buckets"]
    periods["policy_counts"] = data["policy_counts"]
    return periods


def paired_exits(original, trial, offsets, tolerance):
    """Match a sale to the same-code original position, without reusing any original."""
    base = defaultdict(list)
    for r in original:
        base[r["code"]].append(r)
    pairs, missing = [], []
    used = set()
    for new in sorted(trial, key=lambda r: (r["first"], r["last"], r["code"])):
        fill = next((a for a in new.get("actions", ()) if a.get("routing_cause") == CAUSE), None)
        if fill is None:
            continue
        code, first, last = episode_key(new)
        matches = [(abs(offsets[first]-offsets[r["first"]]), r["first"], r)
                   for r in base[code] if 0 <= offsets[first]-offsets[r["first"]] <= tolerance
                   and r["first"] <= first < r["last"] and episode_key(r) not in used]
        if not matches:
            missing.append(dict(code=code, first=first, last=last))
            continue
        _, _, old = min(matches, key=lambda x: x[:2])
        used.add(episode_key(old))
        pairs.append(dict(code=code, original_first=old["first"], original_exit=old["last"],
                          trial_first=first, trial_exit=last, early=last<old["last"],
                          original_status=certified_status(old), trial_status=certified_status(new),
                          original_net_ntd=old["net"], trial_net_ntd=new["net"],
                          net_change_ntd=new["net"]-old["net"], gross_sale_ntd=fill["notional"]))
    return pairs, missing


def summarize_pairs(pairs):
    early = [r for r in pairs if r["early"]]
    result = dict(matched=len(pairs), early=len(early))
    for key, rows in (
        ("rescued_original_losers", [r for r in early if r["original_status"] == "loser"
                                    and r["trial_status"] == "winner"]),
        ("exited_original_winners", [r for r in early if r["original_status"] == "winner"]),
        ("original_winners_turned_losers", [r for r in early if r["original_status"] == "winner"
                                           and r["trial_status"] == "loser"]),
    ):
        result[key] = dict(count=len(rows), original_net_ntd=sum((r["original_net_ntd"] for r in rows), ZERO),
                           trial_net_ntd=sum((r["trial_net_ntd"] for r in rows), ZERO),
                           net_change_ntd=sum((r["net_change_ntd"] for r in rows), ZERO))
    return result


def validate_trial(repo, output):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research.job4_rotation_metrics import _benchmark

    data_path = repo / LOCAL / LABEL / "ledger.json.gz"
    data = prior.zipped(data_path)
    orig, pinned, _ = archive(repo)
    dates, settle = calendars(repo)
    maturity = dict(zip(settle, settle[2:]))
    benchmark = _benchmark(repo, dates)
    o, accounting = trace(repo, orig, dates, maturity, quotes(repo, orig, dates), pinned)
    t, trial_audit = trace(repo, data, dates, maturity, quotes(repo, data, dates))
    assert trial_audit["cap_exceedance_at_open_days"] == 0
    assert data["policy_counts"]["fade_exits"] == sum(a.get("routing_cause") == CAUSE for a in data["actions"])
    assert [r["g_cap"] for r in orig["ledger"]] == [r["g_cap"] for r in data["ledger"]]
    o_stats = snapshot_metrics(orig, o, benchmark, accounting)
    t_stats = snapshot_metrics(data, t, benchmark, trial_audit)
    offsets = {day:i for i, day in enumerate(dates)}
    pairing, detail = {}, {}
    for tolerance in (0, 3):
        pairs, missing = paired_exits(o.completed, t.completed, offsets, tolerance)
        pairing[tolerance] = dict(full=summarize_pairs(pairs),
                                  verification=summarize_pairs([r for r in pairs if r["original_first"] >= prior.SPLIT]),
                                  unmatched=len(missing))
        detail[tolerance] = dict(pairs=pairs, unmatched=missing)
    repeat = defaultdict(set)
    for action in data["actions"]:
        if action.get("direction") == "BUY":
            repeat[action["code"]].add(offsets[action["execution_date"]])
    rebuys = sum(any(offsets[row["execution_date"]]+i in repeat[row["code"]] for i in (1, 2))
                 for row in data["actions"] if row.get("routing_cause") == CAUSE)
    later_start = next(i for i, day in enumerate(dates) if day >= prior.SPLIT)
    values = benchmark.normalized_nav.tolist()
    out = dict(original=o_stats, trial=t_stats, pairing=pairing, repurchased_within_two_sessions=rebuys,
               benchmark=dict(full=o_stats["full"]["path"]["0050_cagr"],
                              later=prior.window_path(values[later_start-1:], 4)),
               ledger_sha256=sha256(data_path.read_bytes()).hexdigest())
    (output / "trial-ledger.json.gz").write_bytes(data_path.read_bytes())
    write_gzip(output / "trial-episodes-and-pairs.json.gz", dict(
        closed=[{k:v for k,v in r.items() if k != "snapshots"} for r in t.completed],
        open=[{k:v for k,v in r.items() if k != "snapshots"} for r in t.active.values()],
        pairing=detail))
    write(output / "trial-summary.json", out)
    print("Trial accounting PASS", out["ledger_sha256"], flush=True)


def write_gzip(path, value):
    raw = json.dumps(value, default=str, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    path.write_bytes(gzip.compress(raw, mtime=0))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("bound", "replay", "audit-trial"))
    parser.add_argument("--output", type=Path, default=TASK / "EVIDENCE")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with localcontext() as ctx:
        ctx.prec = 60
        stages = {"bound":run_bound, "replay":replay, "audit-trial":validate_trial}
        stages[args.stage](Path.cwd(), args.output)


if __name__ == "__main__":
    main()
