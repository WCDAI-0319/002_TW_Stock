"""G/I/M entry and exit ablation on the pinned research wallet."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from decimal import localcontext
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import math

from CODE.job5 import balanced_strategy_frontier as frontier
from CODE.job5 import balanced_winrate_loss_attribution as prior
from CODE.job5 import exit_recovery_bound as recovery

TASK = Path("RESULTS/JOB5-GIM-ENTRY-EXIT-SWITCH-20261120")
LOCAL = Path("DATA/local/job5-gim-entry-exit")
PRIMARY = ("entry_switch", "exit_switch", "joint_switch")
SPARE = ("spare_turn", "spare_strength")
PARTIAL = "partial_release"
PARTIAL_CAUSE = "GIM_PARTIAL_RISK_REDUCTION"
ENTRY_CAUSE = "GIM_NEW_FUNDED_ENTRY"
RULE = dict(rank_min=.75, rank_max=.90, rank_gain=.04, rank_strong=.95,
            exit_rank=.85, exit_rank_drop=.08, lookback=3, spare_weight=.03)


def rank_rotation(row, older):
    return (older is not None and math.isfinite(older.ret20_percentile)
            and RULE["rank_min"] <= row.ret20_percentile < RULE["rank_max"]
            and row.ret20_percentile - older.ret20_percentile >= RULE["rank_gain"])


def market_transition(recent, older):
    if recent is None or older is None:
        return False, False
    return (recent > 0 and recent >= older, recent < older)


def revenue_supported(row):
    return (row.i_revenue_available and row.i_revenue_confirmed
            and row.revenue_available_at < row.date)


def clean_candidate(row):
    return row.research_feature_eligible and row.trend_valid and revenue_supported(row)


class Clock:
    def __init__(self):
        self.history = deque(maxlen=RULE["lookback"]+1)
        self.development = Counter()

    def record(self, frame):
        trade = frame.date.iloc[0]
        self.opens = set(frame.loc[frame.open.gt(0), "code"])
        self.today = trade.date().isoformat()
        self.turning, self.strong, self.weakened, self.recovered = [], [], set(), set()
        self.healthy = self.degrading = False
        if len(self.history) == self.history.maxlen:
            previous, recent = self.history[-1]
            older, old = self.history[0]
            self.healthy, self.degrading = market_transition(recent, old)
            signal = next(iter(previous.values())).date
            develop = signal.year <= 2021 and trade.year <= 2021
            if develop:
                self.development["sessions"] += 1
                self.development["healthy_sessions"] += self.healthy
                self.development["degrading_sessions"] += self.degrading
            for code, r in previous.items():
                p = older.get(code)
                supported = clean_candidate(r)
                if develop and r.research_feature_eligible:
                    self.development["feature_rows"] += 1
                    self.development["revenue_missing"] += not r.i_revenue_available
                    self.development["revenue_supported_strict_date"] += revenue_supported(r)
                if self.healthy and supported:
                    if (p is not None and r.ret20_percentile >= RULE["exit_rank"]
                            and r.ret20_percentile > p.ret20_percentile):
                        self.recovered.add(code)
                    if rank_rotation(r, p):
                        self.turning.append((code, r.ret20_percentile-p.ret20_percentile, r.ret20_percentile))
                    if r.ret20_percentile >= RULE["rank_strong"]:
                        self.strong.append((code, r.ret20_percentile, r.ret20_percentile))
                if (self.degrading and r.research_feature_eligible and p is not None
                        and math.isfinite(p.ret20_percentile) and math.isfinite(r.ret20_percentile)
                        and r.ret20_percentile < RULE["exit_rank"] and
                        (not r.trend_valid or p.ret20_percentile-r.ret20_percentile >= RULE["exit_rank_drop"])):
                    self.weakened.add(code)
            for group in (self.turning, self.strong):
                group.sort(key=lambda t:(-t[1], -t[2], t[0]))
            if develop:
                self.development["turning_rows"] += len(self.turning)
                self.development["strong_rows"] += len(self.strong)
                self.development["weakened_rows"] += len(self.weakened)
        cols = ["date","code","ret20_percentile","i_revenue_available","i_revenue_confirmed",
                "revenue_available_at","research_feature_eligible","trend_valid"]
        d = {r.code:r for r in frame[cols].itertuples(index=False)}
        g_state = frame.G_state.iloc[0]
        cap = float(frame.G_deployable_cap.iloc[0]) if g_state in ("GREEN","YELLOW","ORANGE","RED") else None
        self.history.append((d, cap))


def substitute(targets, incumbent, incoming, weight, signal, today, chain, parameters):
    path, pin = chain.book_bindings[signal.year]
    day = signal.date().isoformat()
    end = today.date().isoformat()
    identity = "GIM_PIT_BOOK::"+pin+"::"+day+"::"+incoming
    meta = dict(identity=identity,code=incoming,signal_date=day,accepted_entry_date=end,
                entry_tier="GIM_RESEARCH",repeat_key=incoming+"::GIM",origin_pool="ACTIVATION",
                source_path=path,source_sha256=pin,lifecycle_rule="DAILY_ACTIVATION_QUALITY_AND_MAIN_RETURN",
                repeat_ordinal=0)
    parameters["accepted_identities"] = dict(parameters["accepted_identities"], **{incoming:meta})
    if incumbent is not None:
        targets.loc[targets.code.eq(incumbent),"target_weight"] = 0.
    mask = targets.code.eq(incoming)
    if not mask.any():
        template = targets.iloc[0].copy()
        template["code"], template["current_weight"], template["delta"] = incoming, 0., weight
        targets.loc[len(targets)] = template
        mask = targets.code.eq(incoming)
    targets.loc[mask,["target_weight","tradable","target_pool","reason","causal_facts","routing_cause"]] = [
        weight, True, "ACTIVATION", "NEW_ENTRY", ENTRY_CAUSE, ENTRY_CAUSE]


class GimPolicy(recovery.ProfitFadePolicy):
    def __init__(self, label, offsets, ca_dates, clock):
        super().__init__(offsets, ca_dates)
        self.variant = label
        self.clock = clock
        self.restrictions = set()

    def _exits(self, chain, wallet, targets, signal, today, holdings):
        changes, peaks = {}, {}
        for row in targets.itertuples(index=False):
            code = row.code
            watch = self.held.get(code)
            if (watch is None or watch["complex"] or code in self.ca_dates[signal] | self.ca_dates[today]
                    or chain.mark_dates.get(code) != signal or
                    not recovery.same_quantity(holdings.get(code, 0.), watch["quantity"])):
                continue
            age = self.offsets[today]-watch["first"]
            if age > recovery.DEVELOPMENT["max_sessions"]:
                continue
            mark = prior.number(chain.marks[code])
            value = float(recovery.liquidation_net(watch["net"],watch["quantity"],mark)/watch["buys"])
            peaks[code] = max(watch["peak"], value)
            if (row.reason not in frontier.PROTECTED | {"RISK_EXIT"} and row.tradable
                    and row.target_weight > 0. and recovery.should_exit(age,value,watch["peak"])):
                if code in self.clock.weakened:
                    changes[code] = dict(decision=signal, code=code, age=age, close_net_return=value,
                                         peak_net_return=watch["peak"])
                else:
                    self.held_exit_checks.append(code)
        return changes, peaks

    def _entry(self, ranks, targets, holdings, cap, ca, opening):
        # Find only new, unowned names with an actual next-open quote.
        planned = set(targets.loc[targets.target_weight.gt(0), "code"])
        forbidden = set(holdings)|opening|planned|ca
        pool = [r for r in self.clock.turning if r[0] not in forbidden and r[0] in self.clock.opens]
        if not pool:
            return None
        if self.variant in SPARE:
            if len(planned | set(holdings)) >= 15:
                return None
            weight = min(RULE["spare_weight"], cap-float(targets.target_weight.sum()))
            control = next((r for r in self.clock.strong if r[0] not in forbidden and
                           r[0] in self.clock.opens), None)
            if weight <= .0001 or control is None:
                return None
            selected = pool[0] if self.variant == SPARE[0] else control
            return dict(incoming=selected[0], incumbent=None,
                        equal_budget_peer=control[0] if self.variant == SPARE[0] else pool[0][0],
                        weight=weight, rank=selected[2], observed_pool=len(pool))
        donors = [r for r in targets.itertuples(index=False) if r.code not in holdings and r.code not in opening
                  and r.reason=="NEW_ENTRY" and r.tradable and r.target_weight > 0.
                  and ranks.get(r.code, 0.) >= RULE["rank_strong"]]
        if not donors:
            return None
        donor = min(donors,key=lambda r:(ranks[r.code],r.code))
        return dict(incoming=pool[0][0], incumbent=donor.code, weight=float(donor.target_weight),
                    rank=pool[0][2], observed_pool=len(pool), incumbent_rank=ranks[donor.code])

    def execute(self, chain, ranks, native, funding, wallet, targets, prices, **parameters):
        from CODE.job5.native_v5_t2_only import wallet_quantities
        from CODE.research.job4_rotation_execution import wallet_value

        signal = parameters["decision_date"].date().isoformat()
        today = parameters["execution_date"].date().isoformat()
        assert today == self.clock.today
        holdings = wallet_quantities(wallet)
        opening = {code for code,row in self.held.items() if row["quantity"]>0}
        self.held_exit_checks = []
        optional, peaks = self._exits(chain,wallet,targets,signal,today,holdings) if self.variant in (
            "exit_switch","joint_switch",PARTIAL) else ({},{})
        changes, _ = super().preview(chain,ranks,native,funding,wallet,targets,prices,parameters)
        adjusted = targets.copy()
        if changes:
            mapped = adjusted.code.map(changes)
            adjusted["target_weight"] = mapped.where(mapped.notna(),adjusted.target_weight)
        entry = self._entry(ranks,adjusted,holdings,parameters["cap"],self.ca_dates[today],opening) if (
            self.variant in {"entry_switch","joint_switch",*SPARE} and self.clock.healthy) else None
        if entry:
            substitute(adjusted,entry["incumbent"],entry["incoming"],entry["weight"],
                       parameters["decision_date"],parameters["execution_date"],chain,parameters)
            if entry["incumbent"] is not None:
                changes[entry["incumbent"]] = 0.
            changes[entry["incoming"]] = entry["weight"]
        partial = {}
        if self.variant == PARTIAL:
            nav = wallet_value(wallet,prices)["nav"]
            for row in adjusted.itertuples(index=False):
                if (row.code in holdings and row.tradable and row.reason not in frontier.PROTECTED | {"RISK_EXIT"}
                        and row.target_weight > 0):
                    current = holdings[row.code]*prices[row.code]/nav
                    if row.code in optional and row.code not in self.restrictions:
                        partial[row.code] = min(current/2.,row.target_weight)
                    elif row.code in self.restrictions - self.clock.recovered and row.target_weight>current:
                        changes[row.code] = current
                        adjusted.loc[adjusted.code.eq(row.code),"target_weight"] = current
            for code, weight in partial.items():
                selected = adjusted.code.eq(code)
                adjusted.loc[selected,["target_weight","reason","routing_cause","causal_facts"]] = [
                    weight, "EXIT", PARTIAL_CAUSE, PARTIAL_CAUSE]
            changes.update(partial)
            optional = {}
        if optional:
            selected = adjusted.code.isin(optional)
            adjusted.loc[selected,["target_weight","reason","routing_cause","causal_facts"]] = [
                0., "EXIT", recovery.CAUSE, recovery.CAUSE]
            changes.update({code:0. for code in optional})
        remaining, count = funding.remaining,len(funding.orders)
        try:
            result = native(wallet,adjusted,prices,**parameters)
        except ValueError as e:
            funding.remaining = remaining
            del funding.orders[count:]
            if str(e) != frontier.CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                raise
            result = native(wallet,adjusted,prices,**{**parameters,"no_trade_band_bps":0.})
            peaks["capacity_fallback"] = True
        return result,(changes,optional,peaks,wallet_quantities(result["wallet"]),entry,
                       len(self.held_exit_checks),partial)

    def commit(self, day, receipt, actions):
        changes,optional,peaks,after,entry,skipped,partial = receipt
        super().commit(day,(changes,optional,peaks,after),actions)
        self.counts["fade_held_by_gim"] += skipped
        if self.variant == PARTIAL:
            actual = {r["code"] for r in actions if r.get("routing_cause")==PARTIAL_CAUSE}
            assert actual <= set(partial)
            self.restrictions.difference_update(self.clock.recovered)
            self.restrictions.update(actual)
            self.restrictions.intersection_update(after)
            self.counts["partially_reduced"] += len(actual)
        if entry:
            rows = [r for r in actions if r.get("routing_cause")==ENTRY_CAUSE]
            assert len(rows)<=1
            entry.update(actual_notional=rows[0]["notional"] if rows else 0., decision_date=(
                rows[0]["decision_date"] if rows else None))
            self.records[-1]["entry"] = entry
            self.counts["new_entry_target"] += 1
            self.counts["new_entry_fill"] += bool(rows)


def replay(repo, labels, folder):
    from CODE.research import job4_rotation_replay as native
    from CODE.job5.replay_v5_preopen_35bps import calendars,write

    dates,_ = calendars(repo)
    offsets = {day:i for i,day in enumerate(dates)}
    clock = Clock()
    ca_dates = defaultdict(set)
    source_inputs = frontier.source_inputs
    stock_sources = native.verified_sources

    def inputs(root):
        result = source_inputs(root)
        events, capital, *_ = result
        for day, codes in events.items():
            ca_dates[day].update(codes)
        for day, rows in capital.items():
            ca_dates[day].update(r["code"] for r in rows)
        return result

    def sources(root):
        records, admissions, books, frames = stock_sources(root)

        def clocked_frames():
            for frame in frames():
                clock.record(frame)
                yield frame

        return records, admissions, books, clocked_frames

    freeze=frontier.read(folder/"frozen-rules.json")
    assert RULE==freeze["parameters"] and freeze["source_sha256"]==source_sha()
    mapping={label:frontier.ENTRY_CUTS[frontier.JOINT] for label in labels}
    with patch.object(frontier,"LOCAL",LOCAL), patch.object(frontier,"source_inputs",inputs), \
            patch.object(native,"verified_sources",sources), patch.dict(frontier.ENTRY_CUTS,mapping), \
            patch.object(frontier,"ExecutionPolicy",lambda label:GimPolicy(label,offsets,ca_dates,clock)):
        frontier.run(repo,labels)
    write(folder/"development-state-coverage.json",clock.development)


def concentration(rows):
    values = defaultdict(lambda:recovery.ZERO)
    for row in rows:
        if not row["unknown"]:
            values[row["code"]] += row["net"]
    positive = sorted((v for v in values.values() if v > 0), reverse=True)
    return float(sum(positive[:3])/sum(positive)) if positive else None


def aligned_entry_rows(base, trial, data):
    original = {(r["first"],r["code"]):r for r in base if r.get("opening_source") != "CORPORATE_STOCK"}
    new = {(r["first"],r["code"]):r for r in trial}
    result = []
    for event in data["policy_records"]:
        if "entry" not in event:
            continue
        row = event["entry"]
        day = event["date"]
        displaced = original.get((day,row["incumbent"]))
        incoming = new.get((day,row["incoming"])) if row["actual_notional"] else None
        result.append(dict(row, date=day,
            baseline_same_stock_date=(day,row["incoming"]) in original,
            donor_confirmed_baseline_entry=displaced is not None,
            donor_status=recovery.certified_status(displaced) if displaced else None,
            donor_net_ntd=displaced["net"] if displaced else None,
            trial_status=recovery.certified_status(incoming) if incoming else None,
            trial_net_ntd=incoming["net"] if incoming else None))
    return result


def entry_counts(rows):
    displaced = [r for r in rows if r["donor_status"]=="winner"]
    executed = [r for r in rows if r["actual_notional"]]
    return dict(targets=len(rows), funded=len(executed),
        new_stock_count=len({r["incoming"] for r in executed}),
        exact_baseline_overlap=sum(r["baseline_same_stock_date"] for r in executed),
        donor_baseline_found=sum(r["donor_confirmed_baseline_entry"] for r in rows),
        displaced_baseline_winners=len(displaced),
        displaced_baseline_win_net_ntd=sum(r["donor_net_ntd"] for r in displaced),
        funded_ntd=sum(r["actual_notional"] for r in executed),
        incoming_episode_net_ntd=sum(r["trial_net_ntd"] for r in executed if r["trial_net_ntd"] is not None),
        incoming_episode_wins=sum(r["trial_status"]=="winner" for r in executed))


def analyse(repo, labels, folder):
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research.job4_rotation_metrics import _benchmark

    dates, settle = calendars(repo)
    maturity = dict(zip(settle,settle[2:]))
    offsets = {d:i for i,d in enumerate(dates)}
    base, pinned, pins = recovery.archive(repo)
    fade_path = repo/recovery.TASK/"EVIDENCE/trial-ledger.json.gz"
    fade_index = frontier.read(fade_path.with_name("artifact-index.json"))["files"]
    fade_key = fade_path.relative_to(repo).as_posix()
    assert sha256(fade_path.read_bytes()).hexdigest() == fade_index[fade_key]["sha256"]
    paths = {label:repo/LOCAL/label/"ledger.json.gz" for label in labels}
    ledgers = dict(original=base, all_fades=prior.zipped(fade_path))
    ledgers.update({label:prior.zipped(p) for label,p in paths.items()})
    both = dict(positions=[dict(date=d,positions={}) for d in dates],rights=[])
    for data in ledgers.values():
        for target, actual in zip(both["positions"],data["positions"],strict=True):
            assert target["date"]==actual["date"]
            target["positions"].update(actual["positions"])
        both["rights"].extend(data["rights"])
    market = recovery.quotes(repo,both,dates)
    benchmark = _benchmark(repo,dates)
    result, detail, originals = {}, {}, None
    for label,data in ledgers.items():
        periods,audit = recovery.trace(repo,data,dates,maturity,market,pinned if label=="original" else None)
        assert [r["g_cap"] for r in data["ledger"]] == [r["g_cap"] for r in base["ledger"]]
        assert len(data["carries"])==8 and all(row["cash_injections"]==0 for row in data["carries"])
        assert audit["cap_exceedance_at_open_days"]==0
        stats = recovery.snapshot_metrics(data,periods,benchmark,audit)
        if label=="original":
            originals = periods.completed
        closed = periods.completed
        stats["concentration"] = dict(full_top_three_of_stock_positive=concentration(closed),
             later_top_three_of_stock_positive=concentration([r for r in closed if r["first"]>=prior.SPLIT]))
        for name, subset in (
            ("full",closed),("verification",[r for r in closed if r["first"]>=prior.SPLIT])
        ):
            cohort = prior.cohort(subset)
            stats[name]["episodes"].update({k:cohort[k] for k in
                ("median_known_pnl_ntd","median_known_win_ntd","median_known_loss_ntd")})
        entries = aligned_entry_rows(originals,closed,data)
        stats["entries"] = entry_counts(entries)
        stats["later_entries"] = entry_counts([r for r in entries if r["date"]>=prior.SPLIT])
        if label != "original":
            pairs, missing = recovery.paired_exits(originals,closed,offsets,0)
            stats["paired_exits"] = recovery.summarize_pairs(pairs)
            stats["paired_exits_later"] = recovery.summarize_pairs([p for p in pairs if p["original_first"]>=prior.SPLIT])
            stats["unmatched_optional_exits"] = len(missing)
            buys = {(r["code"],offsets[r["execution_date"]]) for r in data["actions"] if r.get("direction")=="BUY"}
            optional = [r for r in data["actions"] if r.get("routing_cause")==recovery.CAUSE]
            stats["rebought_within_two"] = sum(any((r["code"],offsets[r["execution_date"]]+d) in buys
                                                     for d in (1,2)) for r in optional)
            detail[label] = dict(entry_comparison=entries,exit_pairs=pairs,exit_unmatched=missing)
        result[label] = stats
        if label in paths:
            target = folder/(label+"-ledger.json.gz")
            target.write_bytes(paths[label].read_bytes())
            result[label]["ledger_sha256"] = sha256(target.read_bytes()).hexdigest()
    interaction = {}
    if set(PRIMARY) <= set(result):
        for window in ("full","verification"):
            output = {}
            a,b,c,d = [result[name][window] for name in ("original",*PRIMARY)]
            for field, getter in dict(log_wealth=lambda v:math.log(v["path"]["terminal_multiple"]),
                                      lower_win_pp=lambda v:100*v["episodes"]["lower"],
                                      mdd_pp=lambda v:100*v["path"]["mdd"]).items():
                output[field] = getter(d)-getter(b)-getter(c)+getter(a)
            interaction[window] = output
    spare_common = {}
    if set(SPARE) <= set(detail):
        left,right = ({r["date"]:r for r in detail[label]["entry_comparison"]} for label in SPARE)
        common = left.keys() & right.keys()
        spare_common = dict(count=len(common),
            exact_budget_days=sum(abs(left[d]["weight"]-right[d]["weight"])<1e-12 for d in common),
            exact_pair_identity_days=sum(left[d]["incoming"]==right[d]["equal_budget_peer"] and
                                         right[d]["incoming"]==left[d]["equal_budget_peer"] for d in common),
            both_funded_days=sum(bool(left[d]["actual_notional"] and right[d]["actual_notional"]) for d in common))
    payload = dict(accounts=result, interaction=interaction, spare_common_dates=spare_common,
                   source_sha256={**pins,fade_key:fade_index[fade_key]["sha256"]},
                   benchmark_later=prior.window_path(list(benchmark.normalized_nav.iloc[
                       next(i for i,d in enumerate(dates) if d>=prior.SPLIT)-1:]),4))
    write(folder/"comparison.json",payload)
    recovery.write_gzip(folder/"decision-and-pair-evidence.json.gz",detail)
    print({label:(round(row["full"]["path"]["cagr"],5),round(row["full"]["episodes"]["lower"],5),
                  row["policy_counts"]) for label,row in result.items()},flush=True)


def source_sha():
    return sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("labels",nargs="+",choices=PRIMARY+SPARE+(PARTIAL,))
    parser.add_argument("--analyse",action="store_true")
    args=parser.parse_args()
    with localcontext() as ctx:
        ctx.prec=60
        run = analyse if args.analyse else replay
        run(Path.cwd(),args.labels,TASK/"EVIDENCE")


if __name__=="__main__":
    main()
