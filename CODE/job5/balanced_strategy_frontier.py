"""Matched original-V5 research accounts with explicit native execution controls."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import gzip
import json
import math

TASK = Path("RESULTS/JOB5-BALANCED-CAGR50-WIN60-20261119")
LOCAL = Path("DATA/local/job5-balanced-strategy-frontier")
ARCHIVE = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-MATERIAL-RECONCILIATION-20261110/EVIDENCE")
COOLDOWN = "routine_cooldown_2"
ENTRY_TOP20 = "weak_market_entry_top20"
ENTRY = "weak_market_entry_top05"
ADD = "winner_add_confirmation"
JOINT = "entry_and_winner_add"
CELLS = ("native_reproduction", COOLDOWN, ENTRY_TOP20, ENTRY, ADD, JOINT)
ENTRY_CUTS = {ENTRY_TOP20:.80,ENTRY:.95,JOINT:.95}
ADD_CELLS = {ADD, JOINT}
ZERO = D(0)
PROTECTED = {"EXIT", "G_REDUCTION"}
CAPACITY_CONFLICT = "actual simultaneous holdings exceed fifteen"


def allow_entry(cap, ret20_rank, cutoff=.95):
    return not (0 < cap < 1 and ret20_rank is not None and ret20_rank < cutoff)


def allow_winner_add(prior_close, lot_cost, confirmed):
    return prior_close is None or prior_close <= lot_cost or confirmed


def read(path):
    return json.loads(path.read_bytes())


def unbooked_preview(native, funding, *args, **kwargs):
    remaining, count = funding.remaining, len(funding.orders)
    try:
        return native(*args, **kwargs)
    finally:
        funding.remaining = remaining
        del funding.orders[count:]


class ExecutionPolicy:
    def __init__(self, label):
        from CODE.research.job45_execution_compression import CompressionPolicy
        self.label = label
        self.cooldown = CompressionPolicy({"name":"ROUTINE_COOLDOWN_2","cooldown_sessions":2}) if label==COOLDOWN else None
        self.counts = Counter()
        self.records = []

    def preview(self, chain, ranks, native, funding, wallet, targets, prices, parameters):
        if self.cooldown:
            from functools import partial
            from CODE.research import job45_execution_compression as compression

            with patch.object(compression,"native_rebalance",partial(unbooked_preview,native,funding)):
                _, pending = self.cooldown.rebalance(wallet, targets, prices, **parameters)
            rows = json.loads(pending["diagnostic"]["target_vector_json"])
            changes = {r["code"]:r["executed_target_weight"] for r in rows
                       if r["target_weight"]!=r["executed_target_weight"]}
            return changes, pending
        changes = {}
        if self.label not in ENTRY_CUTS and self.label not in ADD_CELLS or not parameters["no_trade_band_bps"]:
            return changes, None
        from CODE.research.job4_rotation_execution import wallet_value

        value = wallet_value(wallet, prices)
        quantities = value["quantities"]
        cost = defaultdict(float)
        if self.label in ADD_CELLS:
            for lot in wallet["lots"]:
                cost[lot["accepted"]["code"]] += lot["quantity"]*lot["cost_basis"]
        signal = parameters["decision_date"].date().isoformat()
        for row in targets.itertuples(index=False):
            if row.reason in PROTECTED or not row.tradable or row.target_weight<=0:
                continue
            code = str(row.code)
            qty = quantities.get(code,0.)
            current = qty*prices[code]/value["nav"]
            if self.label in ENTRY_CUTS and not qty and not allow_entry(
                    parameters["cap"],ranks.get(code),ENTRY_CUTS[self.label]):
                changes[code] = 0.
            if self.label in ADD_CELLS and qty and row.reason=="ADD" and row.target_weight>current:
                mark = chain.marks.get(code) if chain.mark_dates.get(code)==signal else None
                confirmed = row.i_confirmation_changed or row.rank_promoted or row.g_recovered
                if not allow_winner_add(mark,cost[code]/qty,confirmed):
                    changes[code] = current
        return changes, None

    def execute(self, chain, prior_ranks, native, funding, wallet, targets, prices, **parameters):
        remaining, count = funding.remaining, len(funding.orders)
        try:
            changes, pending = self.preview(chain,prior_ranks,native,funding,wallet,targets,prices,parameters)
            adjusted = targets
            if changes:
                adjusted = targets.copy()
                mapped = adjusted.code.astype(str).map(changes)
                adjusted["target_weight"] = mapped.where(mapped.notna(),adjusted.target_weight)
            result = native(wallet,adjusted,prices,**parameters)
        except ValueError as error:
            funding.remaining = remaining
            del funding.orders[count:]
            if not self.cooldown or str(error)!=CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                raise
            # Native band retention can leave an outgoing name open after a
            # replacement is funded. Remove the band for this epoch; the same
            # unmodified native quantity guard must then admit the actual fills.
            zero_band = {**parameters,"no_trade_band_bps":0.}
            changes,pending = self.preview(chain,prior_ranks,native,funding,wallet,targets,prices,zero_band)
            result = native(wallet,targets,prices,**zero_band)
            pending["diagnostic"]["compression_bypass"] = CAPACITY_CONFLICT
        return result,(changes,pending)

    def commit(self, day, receipt, actions):
        changes,pending = receipt
        if pending is not None:
            pending["actual_actions"] = [r for r in actions if "direction" in r]
            self.cooldown.commit(pending)
            if pending["diagnostic"]["compression_bypass"]:
                self.counts["cooldown_native_bypass"] += 1
            if pending["diagnostic"]["compression_bypass"]==CAPACITY_CONFLICT:
                self.counts["capacity_zero_band_fallback"] += 1
                self.records.append({"date":day,"fallback":CAPACITY_CONFLICT})
        if changes:
            self.counts["changed_sessions"] += 1
            self.counts["changed_target_rows"] += len(changes)
            self.records.append({"date":day,"targets":changes})


def source_inputs(repo):
    from CODE.job5 import native_v5_t2_custody_fullwindow as custody
    from CODE.job5 import native_v5_t2_only as native
    from CODE.job5 import native_v5_t2_paired_fullwindow as paired
    from CODE.job5 import native_v5_t2_proxy_fullwindow as proxy
    from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, OUTPUT, REFERENCE, verify_bindings
    from CODE.research import job4_rotation_replay as replay

    folder = repo/paired.TASK/"EVIDENCE"
    batch = gzip.decompress((folder/"event-batch.json.gz").read_bytes())
    assert sha256(batch).hexdigest()==read(folder/"source-coverage.json")["event_batch_raw_sha256"]
    packet = json.loads(batch)
    assert packet["last_screened"]=="2025-12-31"
    events = packet["events"]
    terms = {(r["date"],r["code"]):r["term"] for path in (
        repo/proxy.TASK/"EVIDENCE/additional-terms.json",
        repo/custody.TASK/"EVIDENCE/supplement.json") for r in read(path)}
    terms.update({(r["date"],r["code"]):r["term"] for r in read(ARCHIVE/"source-policy.json")["new_stock_terms"]})
    for (day,code),term in terms.items():
        assert "term" not in events[day][code]
        events[day][code]["term"] = term
    capital = defaultdict(list)
    for row in read(repo/custody.TASK/"EVIDENCE/capital-event-screen.json")["events"]:
        capital[row["date"]].append(row)
    grace = read(folder/"4976-grace.json")
    clock = read(repo/proxy.TASK/"EVIDENCE/proxy-policy.json")["exception_2049"]
    definition,binding = read(repo/DEFINITION),read(repo/replay.BINDING_PATH)
    refs = [dict(r,hash_mode="RAW_BYTES") for r in binding["book_partitions"]]
    pins = verify_bindings(repo,definition["input_references"]+binding["source_bindings"]+refs)
    pins.update({p.as_posix():native.digest(repo/p,normalize=True) for p in (DEFINITION,REFERENCE)})
    original = read(repo/"RESULTS/JOB5-J50-NATIVE-V5-T2-ONLY-20261110/EVIDENCE/source-pins.json")
    assert pins==original["legacy_source_sha256"]
    assert native.digest(repo/OUTPUT/"legacy-replay.json")==native.ARCHIVE
    case, = [x for x in definition["protocol"]["cases"] if x["cell"]["identity"]==IDENTITY and x["cost_bps"]==10]
    return events,capital,grace,clock,case


def run(repo, names):
    from CODE.job5 import native_v5_t2_only as native
    from CODE.job5 import native_v5_t2_paired_fullwindow as paired
    from CODE.job5.native_v5_t2_material_reconciliation import MaterialRights
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research import job4_rotation_replay as replay
    from CODE.research.job4_rotation_execution import wallet_value
    from CODE.research.job4_rotation_exit_clock import causal_exit_records
    from CODE.research.job4_rotation_feasible_band import FeasibleBandChain

    events, capital, grace, clock, case = source_inputs(repo)
    dates, settlement = calendars(repo)
    due = dict(zip(settlement,settlement[2:]))
    records, admissions, books, frames = replay.verified_sources(repo)
    records = causal_exit_records(records)
    states = {}
    for name in names:
        rights = MaterialRights()
        rights.capital_events = capital
        funding = native.Funding()
        chain = FeasibleBandChain(case["cell"], records, admissions, books, cost_bps=35.,
                                  excluded_codes=case.get("excluded_codes",()))
        states[name] = (chain,rights,funding,native.funded_rebalance(funding),ExecutionPolicy(name),[],[])
    previous = None
    for index, frame in enumerate(frames()):
        day = frame.date.iloc[0].date().isoformat()
        assert day==dates[index] and day in due
        ranks = {str(row.code):row.ret20_percentile for row in previous.itertuples()
                 if math.isfinite(row.ret20_percentile)} if previous is not None and ENTRY_CUTS.keys() & states.keys() else {}
        for chain, rights, funding, funded, policy, ledger, positions in states.values():
            rights.apply_capital_events(day,chain)
            held = native.wallet_quantities(chain.wallet)
            for code,event in sorted(events.get(day,{}).items()):
                if held.get(code,0.)<=0:
                    continue
                if event.get("term"):
                    rights.recognize(day,code,event["term"],chain)
                    if (day,code)==("2017-08-16","2049"):
                        rights.open[day+"/"+code].update(fraction_pay=clock["stock_credit_and_proxy_cash"],
                                                          fraction_boundary=None)
                    if code=="4976" and code in rights.options:
                        rights.options[code]["valuation_through"] = grace["grace_through"]
                else:
                    rights.recognize_missing(day,code,event,chain)
            funding.open(day,due[day])
            spent = ZERO
            if rights.options:
                capacity = funding.bank-sum((p for _,p in funding.pending.values()),ZERO)
                spent = rights.elect(day,dates[index-1],chain,capacity,{"4976":grace})
                if spent:
                    funding.bank -= spent
                    funding.open(day,due[day])
                    chain.last_wallet_hash = chain._wallet_hash()
            before = len(chain.actions)
            if previous is None:
                chain.start(frame)
            else:
                pending = None
                def seam(wallet, targets, prices, **parameters):
                    nonlocal pending
                    result,pending = policy.execute(chain,ranks,funded,funding,wallet,targets,prices,**parameters)
                    return result
                with patch.object(replay,"rebalance_wallet",seam):
                    chain.step(previous,frame)
                policy.commit(day,pending,chain.actions[before:])
            native_day = chain.daily[-1]
            booked = funding.close(day,chain.actions[before:],native_day["cash"],
                                   D(str(max(1e-5,native_day["nav"]*1e-9))))
            paid, shares, cash_claim, stock_claim = rights.close(day,chain,funding)
            value = wallet_value(chain.wallet,chain.marks)
            paired.verify_positions(held,value["quantities"],chain.actions[before:],shares)
            cash = D(str(chain.wallet["cash"]))
            assert abs(cash-D(booked["economic_cash"])-paid)<=D(".000001")
            ledger.append(dict(date=day,nav=value["nav"]+float(cash_claim+stock_claim),stocks=value["stocks"],
                g_cap=native_day["G_cap"], economic_cash=str(cash),corporate_payment=str(paid),
                subscription_debit=str(spent),stock_release=shares,cash_claim=str(cash_claim),
                stock_claim=str(stock_claim),fees=native_day["fees"],funding=booked,
                open_stock_fraction=native_day.get("open_stock_fraction")))
            marks = {code:chain.marks[code] for code in value["quantities"]}
            positions.append(dict(date=day,positions=value["quantities"],marks=marks))
        previous = frame
        if (index+1)%200==0:
            print("Matched",index+1,day,flush=True)
    for name, (chain,rights,funding,_,policy,ledger,positions) in states.items():
        assert len(ledger)==2194 and ledger[-1]["date"]=="2025-12-31"
        assert len(chain.carries)==8 and all(r["cash_injections"]==0 for r in chain.carries)
        assert max(r.get("max_holdings_during_execution",0) for r in chain.daily)<=15
        bundle = dict(ledger=ledger,positions=positions,actions=chain.actions,rights=rights.journal,
            custody=rights.evidence(),orders=funding.orders,postings=funding.postings,
            terminal_trade_buckets=funding.pending,terminal_rights=rights.open,terminal_options=rights.options,
            policy_counts=dict(policy.counts),policy_records=policy.records,carries=chain.carries,
            native_g_fallbacks=[r["date"] for r in chain.daily if r.get("g_band_fallback")])
        out = LOCAL/name
        out.mkdir(parents=True,exist_ok=True)
        path = out/"ledger.json"
        write(path,bundle)
        (out/"ledger.json.gz").write_bytes(gzip.compress(path.read_bytes(),mtime=0))
        print("Saved",name,len(ledger),flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cells",nargs="+",choices=CELLS)
    args = parser.parse_args()
    with localcontext() as ctx:
        ctx.prec = 60
        run(Path.cwd(),args.cells)


if __name__=="__main__":
    main()
