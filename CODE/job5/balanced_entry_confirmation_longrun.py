"""Native V5 research on third observed close and staged entry."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from decimal import Decimal, localcontext
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import median
from unittest.mock import patch
import gzip
import json

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior

TASK = Path("RESULTS/JOB5-ENTRY-CONFIRMATION-LONGRUN-20261120")
LOCAL = Path("DATA/local/job5-entry-confirmation-longrun")
BASE = "native_shadow"
TRIM = "third_close_trim"
TRIM_CONTROL = "same_budget_trim"
WAIT = "delayed_confirmed"
WAIT_CONTROL = "delayed_control"
STAGE = "staged_confirmed"
STAGE_CONTROL = "staged_control"
INTERACTION = "trim_with_low_volume"
HALF = .5
MAX_AGE = 8
SPLIT = "2022-01-01"
EPS = 1e-12
MANDATORY = {"EXIT", "G_REDUCTION", "RISK_EXIT"}


@dataclass
class Watch:
    first: int
    opening: float
    observations: list = field(default_factory=list)
    checked_through: int = -1
    contaminated: bool = False
    third: int | None = None
    third_price: float | None = None
    direction: str | None = None
    consumed: bool = False

    def observe(self, day, mark, corporate=False):
        if day < self.first or day <= self.checked_through or self.third is not None:
            return
        self.checked_through = day
        self.contaminated |= corporate
        if mark is None or not isfinite(mark) or mark <= 0:
            return
        self.observations.append((day, mark))
        if len(self.observations) == 3:
            self.third = day
            self.third_price = mark
            self.direction = ("unknown" if self.contaminated else
                              "positive" if mark > self.opening else "nonpositive")

    def eligible(self, index):
        return self.third is not None and self.third < index <= self.first + MAX_AGE


def first_entry_target(watch, index, native, current, neutral, trial_share):
    if watch.eligible(index) and (neutral and watch.direction != "unknown" or watch.direction == "positive"):
        return native
    if index == watch.first:
        return native * trial_share
    return min(native, current)


def reduction_targets(targets, current, flags, neutral):
    selective = {code: min(targets[code], current[code]*HALF) for code in sorted(flags)
                 if code in targets and targets[code] > current[code]*HALF}
    if not neutral or not selective:
        return selective
    withheld = sum(targets[code]-v for code,v in selective.items())
    factor = 1 - withheld / sum(targets.values())
    return {code: target*factor for code,target in targets.items()}


def zipped(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        return json.load(stream)


class Capture(frontier.ExecutionPolicy):
    def preview(self, chain, ranks, native, funding, wallet, targets, prices, parameters):
        proposal = {}
        for row in targets.itertuples(index=False):
            if row.current_weight > EPS or row.target_weight <= EPS or row.reason in MANDATORY:
                continue
            code = str(row.code)
            meta = parameters["accepted_identities"][code]
            proposal[code] = dict(target=float(row.target_weight), open=prices.get(code) if row.tradable else None,
                                  source_signal=meta["signal_date"], origin=meta["origin_pool"],
                                  identity=meta["identity"], reason=row.reason)
        return {}, dict(signal=parameters["decision_date"].date().isoformat(),
                        raw_proposals=proposal, cap=parameters["cap"])

    def commit(self, day, receipt, actions):
        _, pending = receipt
        if not pending["raw_proposals"]:
            return
        buys = {r["code"]: dict(gross=r["notional"], price=r["price"])
                for r in actions if r.get("direction") == "BUY"}
        for code, row in pending["raw_proposals"].items():
            row["actual"] = buys.get(code)
        self.records.append(dict(date=day, **pending))


def capture(repo):
    with patch.object(frontier, "ExecutionPolicy", Capture), patch.object(frontier, "LOCAL", repo / LOCAL):
        frontier.run(repo, [BASE])


def valid_open(row, prices):
    value = prices.get(str(row.code))
    return bool(row.tradable and value is not None and isfinite(value) and value > 0)


def observe_previous(watch, chain, code, day, index, events):
    mark = chain.marks.get(code) if chain.mark_dates.get(code) == day else None
    watch.observe(index, mark, code in events.get(day, ()))


def trial_policy(dates, events, low_volume):
    from CODE.job5.native_v5_fidelity import wallet_quantities

    index = {day: i for i, day in enumerate(dates)}

    class Trial(frontier.ExecutionPolicy):
        def __init__(self, label):
            super().__init__(label)
            self.watches = {}

        def preview(self, chain, ranks, native, funding, wallet, targets, prices, parameters):
            today = parameters["execution_date"].date().isoformat()
            signal = parameters["decision_date"].date().isoformat()
            now = index[today]
            before = wallet_quantities(wallet)
            watches = deepcopy({code: w for code,w in self.watches.items()
                                if now <= w.first + MAX_AGE})
            for code,watch in watches.items():
                if watch.third is not None and code in events.get(signal, ()) and not watch.consumed:
                    watch.direction = "unknown"
                observe_previous(watch, chain, code, signal, index[signal], events)
            nominal = {str(row.code): row for row in targets.itertuples(index=False)}
            pending = dict(watches=watches, raw={}, attribution=[], counts=Counter(),
                           before=before, origin_signal=signal, day_index=now)
            protected = {code for code,row in nominal.items() if row.reason in MANDATORY or not row.tradable}
            if self.label in (TRIM, TRIM_CONTROL, INTERACTION):
                same_day = {}
                flags = set()
                for code,watch in sorted(watches.items()):
                    if code not in before or watch.consumed or not watch.eligible(now):
                        continue
                    row = nominal.get(code)
                    if row is not None and code not in protected and row.target_weight > EPS:
                        watch.consumed = True
                        if watch.direction != "unknown":
                            same_day[code] = row.target_weight
                        eligible_volume = watch.first in low_volume.get(code, ())
                        if watch.direction == "nonpositive" and (self.label != INTERACTION or eligible_volume):
                            flags.add(code)
                        pending["counts"][f"third_{watch.direction}"] += 1
                    elif row is not None and row.tradable:
                        watch.consumed = True
                        pending["counts"]["protected_or_flat_at_decision"] += 1
                current = {code: nominal[code].current_weight for code in same_day}
                changes = reduction_targets(same_day,current,flags,self.label == TRIM_CONTROL)
                pending["raw"] = same_day
                pending["attribution"] = [dict(code=code, first=dates[watches[code].first],
                                               third=dates[watches[code].third],
                                               direction=watches[code].direction)
                                          for code in changes]
            else:
                changes = {}
                neutral = self.label in (WAIT_CONTROL, STAGE_CONTROL)
                trial_share = HALF if self.label in (STAGE, STAGE_CONTROL) else 0.
                for code,row in nominal.items():
                    if code in protected or row.target_weight <= EPS:
                        continue
                    current = row.current_weight
                    watch = watches.get(code)
                    if watch is None:
                        if code in before or not valid_open(row,prices):
                            continue
                        watch = watches[code] = Watch(now, prices[code])
                        pending["counts"]["paper_watches"] += 1
                    ready = watch.eligible(now)
                    if watch.consumed:
                        continue
                    proposed = first_entry_target(watch,now,row.target_weight,current,neutral,trial_share)
                    if ready and proposed == row.target_weight:
                        pending["counts"]["qualified_native_targets"] += 1
                    if row.target_weight - proposed > EPS:
                        changes[code] = proposed
                        pending["raw"][code] = row.target_weight
                        key = "trial" if now == watch.first and trial_share else ("screened" if ready else "awaiting")
                        pending["counts"][key] += 1
                        pending["attribution"].append(dict(
                            code=code,first=dates[watch.first],third=dates[watch.third] if ready else None,
                            direction=watch.direction,kind=key))
                        if now == watch.first:
                            pending["counts"]["original_first_targets_withheld"] += 1
            return changes, pending

        def execute(self, chain, ranks, native, funding, wallet, targets, prices, **parameters):
            try:
                result,receipt = super().execute(chain,ranks,native,funding,wallet,targets,prices,**parameters)
            except ValueError as error:
                if str(error) != frontier.CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                    raise
                result,receipt = super().execute(chain,ranks,native,funding,wallet,targets,prices,
                                                 **{**parameters,"no_trade_band_bps":0.})
                receipt[1]["counts"]["capacity_fallback"] += 1
            receipt[1]["after"] = wallet_quantities(result["wallet"])
            return result,receipt

        def commit(self, day, receipt, actions):
            changes,pending = receipt
            after = pending["after"]
            watches = pending["watches"]
            fills = {}
            for row in actions:
                code = row["code"]
                if row.get("direction") == "BUY":
                    fills[code] = row["price"]
                    if self.label in (TRIM, TRIM_CONTROL, INTERACTION) and code not in pending["before"]:
                        watches[code] = Watch(pending["day_index"], row["price"],
                                              contaminated=code in events.get(day, ()))
                    elif self.label not in (TRIM, TRIM_CONTROL, INTERACTION) and code in watches:
                        watch = watches[code]
                        if watch.eligible(pending["day_index"]) and (
                            watch.direction == "positive"
                            or self.label in (WAIT_CONTROL, STAGE_CONTROL) and watch.direction != "unknown"
                        ):
                            watch.consumed = True
                            pending["counts"]["qualified_fills"] += 1
            # Fully exited actual episodes cannot trigger a future post-entry trim.
            # Paper episodes intentionally survive an early actual exit until expiry.
            self.watches = ({code:w for code,w in watches.items() if code in after}
                            if self.label in (TRIM,TRIM_CONTROL,INTERACTION) else watches)
            self.counts.update(pending["counts"])
            super().commit(day,(changes,None),actions)
            if pending["counts"].get("capacity_fallback") or changes or pending["counts"].get("qualified_fills"):
                info = dict(date=day, changes=changes,
                            plan_withheld=sum(pending["raw"].get(k,v)-v for k,v in changes.items()),
                            evidence=pending["attribution"], buys=fills, counts=dict(pending["counts"]))
                if changes:
                    self.records[-1].update(info)
                else:
                    self.records.append(info)

    return Trial


def run_trials(repo, names):
    from CODE.job5.replay_v5_preopen_35bps import calendars
    from CODE.job5.balanced_winrate_loss_attribution import volume_flags

    dates,_ = calendars(repo)
    original = frontier.source_inputs
    fields = defaultdict(set)
    positions = {day:i for i,day in enumerate(dates)}
    for day,codes in volume_flags(repo, dates).items() if INTERACTION in names else ():
        for code in codes:
            if positions[day]+1 < len(dates):
                fields[code].add(positions[day]+1)
    events = defaultdict(set)

    def inputs(root):
        base = original(root)
        screening, capital, *_ = base
        for day,codes in screening.items():
            events[day].update(codes)
        for day,items in capital.items():
            events[day].update(str(item["code"]) for item in items)
        return base

    policy = trial_policy(dates, events, fields)
    with patch.object(frontier,"ExecutionPolicy",policy), patch.object(frontier,"source_inputs",inputs), \
            patch.object(frontier,"LOCAL",repo/LOCAL):
        frontier.run(repo,names)


def archived_prior(repo, name):
    folder = repo / prior.TASK / "EVIDENCE"
    manifest = prior.zipped(folder/"attribution-summary.json.gz")["input_sha256"]
    current = json.loads((folder/"artifact-index.json").read_bytes())["files"]
    path = folder/name
    pin = current.get(name) or {"sha256":manifest[name]}
    if sha256(path.read_bytes()).hexdigest() != pin["sha256"]:
        raise ValueError(f"prior evidence digest altered: {name}")
    return zipped(path)


def derive_shadow(repo, bundle, dates, funded_episodes):
    from CODE.research.job4_opportunity_book import load_book

    positions = {day:i for i,day in enumerate(dates)}
    current = {}
    groups = []
    requested = defaultdict(set)
    for day in bundle["policy_records"]:
        at = positions[day["date"]]
        for code, row in day["raw_proposals"].items():
            group = current.get(code)
            if group is None or at - group["start"] > MAX_AGE:
                group = dict(code=code,start=at,first=day["date"],signal=day["signal"],proposals=[])
                current[code] = group
                groups.append(group)
            group["proposals"].append(dict(row,date=day["date"],signal=day["signal"],cap=day["cap"]))
            for i in range(group["start"],min(group["start"]+MAX_AGE+1,len(dates))):
                requested[dates[i]].add(code)

    screening, capital, *_ = frontier.source_inputs(repo)
    events = defaultdict(set, {date:set(codes) for date,codes in screening.items()})
    for day, records in capital.items():
        events[day].update(str(r["code"]) for r in records)
    quotes = {}
    for year in range(2017, 2026):
        frame = load_book(repo,year)
        chosen = frame[["date","code","open","close"]].copy()
        chosen["day"] = chosen.date.dt.strftime("%Y-%m-%d")
        codes = set().union(*(v for day,v in requested.items() if day.startswith(str(year))))
        chosen = chosen.loc[chosen.code.isin(codes)]
        for row in chosen.itertuples(index=False):
            if row.code in requested.get(row.day, ()):
                quotes[row.day,row.code] = (row.open,row.close)

    known = {(r["code"],r["first"]):r for r in funded_episodes if r["opening_source"] != "CORPORATE_STOCK"}
    for group in groups:
        code,start = group["code"],group["start"]
        actual = [p["date"] for p in group["proposals"] if p["actual"]]
        matched = [known[(code,day)] for day in actual if (code,day) in known]
        group["account_first_fills"] = actual
        group["matched_closed_episodes"] = [
            {k:r[k] for k in ("first","last","net","unknown","nonnegative_gaps")} for r in matched]
        opening = group["proposals"][0]["open"]
        if opening is None:
            group["direction"] = "missing_open"
            continue
        watch = Watch(start,opening,contaminated=code in events.get(dates[start], ()))
        for i in range(start,min(start+MAX_AGE+1,len(dates))):
            day = dates[i]
            watch.observe(i,quotes.get((day,code),(None,None))[1],code in events.get(day,()))
        group["observations"] = [(dates[i],price) for i,price in watch.observations]
        group["direction"] = watch.direction or "missing_third_close"
        if watch.third is not None:
            group["third"] = dates[watch.third]
            group["exited_by_third"] = sum(r["last"] <= dates[watch.third] for r in matched)
            group["crossed_year_to_third"] = dates[watch.third][:4] != group["first"][:4]
            for i in range(watch.third+1,min(start+MAX_AGE+1,len(dates))):
                day=dates[i]
                if code in events.get(day, ()):
                    break
                price=quotes.get((day,code),(None,None))[0]
                if price is not None and isfinite(price) and price > 0:
                    group["first_open_after_third"] = day
                    group["delay_price_change"] = price/opening - 1
                    break
    return groups


def summarize_shadow(groups):
    subsets = {
        "development": [r for r in groups if r["first"] < SPLIT and
                        r.get("first_open_after_third","") < SPLIT and r.get("third","") < SPLIT],
        "verification": [r for r in groups if r["first"] >= SPLIT],
        "cross_period": [r for r in groups if r["first"] < SPLIT and
                         max(r.get("first_open_after_third",""),r.get("third","")) >= SPLIT],
    }
    result={}
    for name, rows in subsets.items():
        positive = [r["delay_price_change"] for r in rows if r["direction"] == "positive"
                    and "delay_price_change" in r]
        result[name]=dict(groups=len(rows),raw_proposals=sum(len(r["proposals"]) for r in rows),
                          directions=Counter(r["direction"] for r in rows),
                          groups_without_v5_fill=sum(not r["account_first_fills"] for r in rows),
                          v5_initial_fills=sum(len(r["account_first_fills"]) for r in rows),
                          v5_closed_by_third=sum(r.get("exited_by_third",0) for r in rows),
                          third_crossed_year=sum(r.get("crossed_year_to_third",False) for r in rows),
                          confirmed_delayed_open_count=len(positive),
                          confirmed_median_delayed_price_change=median(positive) if positive else None)
    return result


def freeze(repo):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write

    out = repo/LOCAL
    dates,_ = calendars(repo)
    original = archived_prior(repo,"attributed-episodes.json.gz")["v5"]
    bundle = zipped(out/BASE/"ledger.json.gz")
    parity = prior.verifier(repo).baseline_match(bundle)
    if parity["max_abs_nav_difference_ntd"] != 0.:
        raise ValueError("shadow carrier NAV differs from exact prior baseline")
    groups = derive_shadow(repo,bundle,dates,original)
    cohorts = summarize_shadow(groups)
    dev = [r for r in original if r["last"] < SPLIT]
    verified = [r for r in original if r["first"] >= SPLIT]
    prior_groups = {}
    for key in ("nonpositive","positive","unknown"):
        group = [r for r in verified if r["diagnostic"]["held_close_3"] == key]
        prior_groups[key] = dict(count=len(group), exposure_days=Counter(r["closing_exposure_days"] for r in group),
                                 unknown_rights=sum(bool(r["unknown"]) for r in group),
                                 winnings=sum(Decimal(r["net"])>Decimal(".000001") and
                                              set(r["unknown"]).issubset(r["nonnegative_gaps"]) for r in group))
    assert [prior_groups[key]["count"] for key in ("nonpositive","positive","unknown")] == [437,405,146]
    weak = [r for r in dev if r["diagnostic"]["held_close_3"] == "nonpositive"]
    interaction = [r for r in weak if r["decision"]["volume_ratio"] == "below_one"]
    positive = lambda rows: sum((Decimal(r["net"]) for r in rows if not r["unknown"]
                                 and Decimal(r["net"]) > 0),Decimal(0))
    harmed = positive(weak)/positive(dev)
    targeted = positive(interaction)/positive(dev)
    gross_price_delay = cohorts["development"]["confirmed_median_delayed_price_change"]
    branches = [TRIM,TRIM_CONTROL,WAIT,WAIT_CONTROL]
    if gross_price_delay is not None and gross_price_delay > 0:
        branches.extend((STAGE,STAGE_CONTROL))
    if harmed*Decimal(".5") > Decimal(".15") and len(interaction) >= 50 and targeted < Decimal(".15"):
        branches.append(INTERACTION)
    policy_pin = sha256(Path(__file__).read_bytes()).hexdigest()
    plan = dict(uses_2026_outcomes=False, measured_late_is_historical_recheck=True,
                development="2017–2021 with only closed episodes and observed delayed opens by 2021",
                historical_recheck="2022–2025",
                source_sha256=policy_pin, branches=branches, fractional_change=HALF,
                maximum_watch_sessions_after_first=MAX_AGE, partial_confirmation_threshold="third observed close > paper first open",
                selection_condition="Stage if delayed median confirmed opening price rises in development. "
                                    "Interaction if half the early weak known positive contribution exceeds 15% of winners, "
                                    "with at least 50 prior-low-volume cases accounting for less than 15%.",
                development_inputs=dict(delayed_median_positive=gross_price_delay,
                                        development_early_weak_positive_share=harmed,
                                        early_weak_low_volume_positive_share=targeted,
                                        early_weak_low_volume_count=len(interaction)))
    write(out/"frozen-protocol.json",plan)
    write(out/"shadow-summary.json",dict(counts=cohorts, prior_held_cohorts=prior_groups, parity=parity,
                                        baseline_cross_split_count=sum(prior.partition(r)=="boundary_carried" for r in original)))
    shadows = out/"shadow-opportunities.json"
    write(shadows,groups)
    (out/"shadow-opportunities.json.gz").write_bytes(gzip.compress(shadows.read_bytes(),mtime=0))
    print("Frozen development protocol",branches,plan["development_inputs"],flush=True)


def evaluate(repo):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research.job4_rotation_metrics import _benchmark

    out = repo/LOCAL
    plan = json.loads((out/"frozen-protocol.json").read_bytes())
    dates,settlement = calendars(repo)
    maturity = dict(zip(settlement,settlement[2:]))
    benchmark = _benchmark(repo,dates)
    auditor = prior.verifier(repo)
    shadow = zipped(out/BASE/"ledger.json.gz")
    source_cap = [r["g_cap"] for r in shadow["ledger"]]
    prior_rows = archived_prior(repo,"attributed-episodes.json.gz")["v5"]
    for row in prior_rows:
        row["net"] = Decimal(row["net"])
    original = archived_prior(repo,"attribution-summary.json.gz")
    output = {k: original["variants"][k] for k in ("v5","winner_add","joint")}
    alternatives = archived_prior(repo,"challenger-summary.json.gz")
    output["low_volume_existing"] = alternatives["new_entry_volume_confirmation"]
    candidate_rows = {}
    ledgers = {name:zipped(out/name/"ledger.json.gz") for name in plan["branches"]}
    signals, close = prior.read_sources(repo,ledgers.values(),dates)
    score = float(json.loads((repo/prior.TASK/"EVIDENCE/development-decision.json").read_bytes())
                  ["development_score_median"])
    for name,ledger in ledgers.items():
        if [r["g_cap"] for r in ledger["ledger"]] != source_cap:
            raise ValueError("incumbent G calendar mismatch")
        rows, account, open_count = prior.rebuild(auditor, ledger, dates, maturity, signals, close, None)
        assert account["cap_exceedance_at_open_days"] == 0
        summary = prior.summarize(rows,ledger,benchmark,account,open_count,score)
        summary["policy_counts"] = ledger["policy_counts"]
        summary["capacity_recovery_dates"] = [r["date"] for r in ledger["policy_records"]
                                             if r.get("counts",{}).get("capacity_fallback")]
        summary["native_g_fallbacks"] = ledger["native_g_fallbacks"]
        fills = defaultdict(list)
        for row in ledger["actions"]:
            if row.get("direction") == "BUY":
                fills[row["code"]].append(row["execution_date"])
        index = {date:i for i,date in enumerate(dates)}
        altered = [(r["date"],item["code"]) for r in ledger["policy_records"]
                   for item in r.get("evidence",[])]
        summary["changed_code_days_rebought_within_two_sessions"] = sum(
            any(0 < index[after]-index[day] <= 2 for after in fills[code]) for day,code in altered)
        summary["changed_code_days"] = len(altered)
        summary["account_total_fees_ntd"] = sum(r["fees"] for r in ledger["ledger"])
        summary["protected_exit_events"] = sum(r["reason"] in MANDATORY and r.get("direction") != "BUY"
                                               for r in ledger["actions"])
        summary["order_statuses"] = Counter(row["status"] for row in ledger["orders"])
        summary["retained_baseline_winners"] = {
            window:prior.retained_winners(prior_rows,rows,window)
            for window in ("development","verification")}
        candidate_rows[name] = rows
        output[name] = summary
        print("Audited",name,len(rows),flush=True)
    write(out/"comparison.json",output)
    detail = out/"trial-episodes.json"
    write(detail,candidate_rows)
    (out/"trial-episodes.json.gz").write_bytes(gzip.compress(detail.read_bytes(),mtime=0))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=("shadow","freeze","replay","audit"))
    p.add_argument("arms", nargs="*")
    args = p.parse_args()
    with localcontext() as context:
        context.prec = 60
        repo=Path.cwd()
        if args.phase == "shadow":
            capture(repo)
        elif args.phase == "freeze":
            freeze(repo)
        elif args.phase == "audit":
            evaluate(repo)
        else:
            path=repo/LOCAL/"frozen-protocol.json"
            frozen=json.loads(path.read_bytes())
            if frozen["source_sha256"] != sha256(Path(__file__).read_bytes()).hexdigest():
                raise ValueError("policy source differs from frozen protocol")
            selected=args.arms or frozen["branches"]
            if not set(selected).issubset(frozen["branches"]):
                raise ValueError("arm outside frozen protocol")
            run_trials(repo,selected)



if __name__ == "__main__":
    main()
