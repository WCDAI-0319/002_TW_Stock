"""Run two original V5 books with one rights policy and different funding clocks."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP, localcontext
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import gzip
import json
import pickle

TASK = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110")
LOCAL = Path("DATA/local/job5-native-v5-t2-paired-fullwindow")
PREVIOUS = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-RIGHTS-CONTINUATION-20261110/EVIDENCE")
CHECKPOINT = "eb9c2e5db0296e78012ca3c09237dfdd7ecea9cbe569c838f150ad725610de37"
ZERO = D(0)


def claims(quantity, term):
    cash = D(int(quantity * D(term["cash"])))
    shares = quantity * D(term["stock"])
    whole = int(shares)
    rounding = ROUND_HALF_UP if term.get("fraction_round") == "HALF_UP" else ROUND_DOWN
    fraction_cash = (shares-whole)*D(term.get("face","0"))
    fraction_cash = fraction_cash.to_integral_value(rounding=rounding)
    return cash, whole, fraction_cash


class Rights:
    def __init__(self):
        self.open = {}
        self.journal = []
        self.options = {}

    def recognize(self, day, code, term, chain):
        eligible = [lot for lot in chain.wallet["lots"] if lot["accepted"]["code"] == code]
        qty = sum((D(str(lot["quantity"])) for lot in eligible), ZERO)
        if not qty:
            return
        standalone = term.get("kind") == "PAID_SUBSCRIPTION"
        option = term if standalone else term.get("subscription")
        if option is not None:
            units = int(qty * D(option["ratio"]))
            if units:
                if code in self.options:
                    raise ValueError(f"overlapping subscription: {code}")
                self.options[code] = dict(term=option,units=units,paid=False)
                self.journal.append(dict(date=day,code=code,kind="OPTION_RECOGNIZE",
                                         eligible_qty=str(qty),units=units))
        if standalone:
            return
        cash, whole, fraction = claims(qty, term)
        allocations = []
        left = float(whole)
        for i, lot in enumerate(eligible):
            if not whole:
                break
            amount = left if i == len(eligible)-1 else float(D(whole)*D(str(lot["quantity"]))/qty)
            left -= amount
            issued = deepcopy(lot)
            issued["quantity"] = amount
            issued["lot_id"] = lot["lot_id"] + "::RIGHT::" + day
            issued["fill_date"] = term["delivery"]
            issued["cost_basis"] = float(term["face"])
            if amount:
                allocations.append((issued,chain.promotions.get(lot["lot_id"])))
        key = day + "/" + code
        self.open[key] = dict(code=code,cash=cash,fraction=fraction,shares=whole,
                              pay=term["pay"],delivery=term["delivery"],allocations=allocations,
                              fraction_pay=term.get("fraction_pay",term["delivery"]),
                              fraction_boundary=term.get("fraction_boundary"))
        self.journal.append(dict(date=day,key=key,kind="RECOGNIZE",eligible_qty=str(qty),
                                 cash=str(cash),whole=whole,fraction_cash=str(fraction)))

    def boundary(self, day, current_prices, extensions, paid_halts=()):
        for code, row in self.options.items():
            term = row["term"]
            grace = extensions.get(code)
            if not row["paid"] and day > term["through"] and grace is None:
                return dict(code=code,reason="UNPAID_RIGHT_AFTER_REGULAR_WINDOW",option=row)
            credit = grace["grace_credit"] if row.get("cohort") == "GRACE" else term["certificate_listing"]
            if row["paid"] and day >= credit:
                return dict(code=code,reason="CERTIFICATE_CREDIT_AND_EXECUTION_UNRESOLVED",option=row)
            if code not in current_prices or current_prices[code] <= 0:
                if row["paid"] and (day,code) in paid_halts:
                    continue
                return dict(code=code,reason="NO_CURRENT_OPTION_MARK",option=row)
        for key, row in self.open.items():
            if row.get("fraction_boundary") and row["fraction"] and day >= row["fraction_boundary"]:
                return dict(code=row["code"],reason="FRACTION_CASH_CLOCK_UNRESOLVED",
                            claim=key,cash=str(row["fraction"]),
                            first_candidate_close=row["fraction_boundary"],stock_credit=row["delivery"])
        return None

    def elect(self, day, signal, chain, settled_less_commitments, extensions):
        spent = ZERO
        for code, row in sorted(self.options.copy().items()):
            term = row["term"]
            price = D(term["strike"])
            cost = row["units"] * price
            grace = extensions.get(code)
            if not row["paid"] and grace and day > grace["grace_through"]:
                del self.options[code]
                self.journal.append(dict(date=day,code=code,kind="OPTION_EXPIRED",units=row["units"]))
                continue
            regular = term["from"] <= day <= term["through"]
            grace_open = grace and grace["first_modeled_grace_preopen"] <= day <= grace["grace_through"]
            if (not row["paid"] and (regular or grace_open)
                    and str(chain.mark_dates.get(code))[:10] == signal
                    and D(str(chain.marks[code])) > price
                    and cost <= settled_less_commitments-spent):
                row["paid"] = True
                row["cohort"] = "REGULAR" if regular else "GRACE"
                spent += cost
                self.journal.append(dict(date=day,code=code,kind="OPTION_PAID",
                                         units=row["units"],cost=str(cost),cohort=row["cohort"],
                                         prior_close=chain.marks[code]))
        if spent:
            chain.wallet["cash"] -= float(spent)
        return spent

    def close(self, day, chain, funding):
        paid = ZERO
        released = {}
        for key, row in list(self.open.items()):
            if day == row["pay"] and row["cash"]:
                paid += row["cash"]
                self.journal.append(dict(date=day,key=key,kind="CASH_CLOSE",cash=str(row["cash"])))
                row["cash"] = ZERO
            delivery = row["delivery"]
            if day == row.get("fraction_pay",delivery) and row["fraction"]:
                paid += row["fraction"]
                self.journal.append(dict(date=day,key=key,kind="FRACTION_CASH_CLOSE",cash=str(row["fraction"])))
                row["fraction"] = ZERO
            if delivery and day == delivery and row["shares"]:
                self.journal.append(dict(date=day,key=key,kind="TDCC_CREDIT_CLOSE",whole=row["shares"]))
            if delivery and day >= delivery and row["shares"]:
                active = {lot["accepted"]["code"] for lot in chain.wallet["lots"]}
                if row["code"] in active or len(active) < 15:
                    released[row["code"]] = released.get(row["code"],0)+row["shares"]
                    for lot, promotion in row["allocations"]:
                        chain.wallet["lots"].append(lot)
                        if promotion:
                            chain.promotions[lot["lot_id"]] = promotion
                    self.journal.append(dict(date=day,key=key,kind="STOCK_RELEASE_CLOSE",whole=row["shares"]))
                    row.update(shares=0,allocations=[])
            if not (row["cash"] or row["shares"] or row["fraction"]):
                del self.open[key]
        if paid:
            chain.wallet["cash"] += float(paid)
            if funding is not None:
                funding.bank += paid
        chain.last_wallet_hash = chain._wallet_hash()
        cash_claim = sum((row["cash"]+row["fraction"] for row in self.open.values()),ZERO)
        stock_claim = sum((D(row["shares"])*D(str(chain.marks[row["code"]]))
                           for row in self.open.values() if row["shares"]),ZERO)
        option_claim = sum((D(row["units"])*(
            D(str(chain.marks[code])) if row["paid"] else max(ZERO,D(str(chain.marks[code]))-D(row["term"]["strike"])))
            for code,row in self.options.items()),ZERO)
        return paid, released, cash_claim, stock_claim+option_claim


def verify_positions(before, after, trades, released):
    net = defaultdict(float,before)
    for action in trades:
        net[action["code"]] += action["delta_quantity"] if "delta_quantity" in action else -action["quantity"]
    for code,count in released.items():
        net[code] += count
    if any(abs(net[c]-after.get(c,0.))>1e-7 for c in net.keys()|after.keys()):
        raise AssertionError("native lot and corporate release reconciliation")


def run(repo, out, resume=None, *, continuation=None, additional_terms=(), paid_halts=(), rights_factory=Rights,
        stop_after=None):
    from CODE.job5 import native_v5_t2_only as native
    from CODE.job5.native_v5_t2_continuation import read_checkpoint
    from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, OUTPUT, REFERENCE, verify_bindings
    from CODE.job5.replay_v5_preopen_35bps import calendars, write
    from CODE.research import job4_rotation_replay as engine
    from CODE.research.job4_rotation_execution import rebalance_wallet, wallet_value
    from CODE.research.job4_rotation_exit_clock import causal_exit_records
    from CODE.research.job4_rotation_feasible_band import FeasibleBandChain

    folder = repo / TASK / "EVIDENCE"
    event_raw = gzip.decompress((folder/"event-batch.json.gz").read_bytes())
    expected = native.read(folder/"source-coverage.json")["event_batch_raw_sha256"]
    if sha256(event_raw).hexdigest() != expected:
        raise ValueError("rights batch digest drift")
    sources = json.loads(event_raw)
    events = sources["events"]
    for row in additional_terms:
        event = events[row["date"]][row["code"]]
        if "term" in event:
            raise ValueError("additional terms cannot replace admitted terms")
        event["term"] = row["term"]
    grace = native.read(folder/"4976-grace.json")
    extensions = {grace["symbol"]:grace}
    archive_path = repo / OUTPUT / "legacy-replay.json"
    if native.digest(archive_path) != native.ARCHIVE:
        raise ValueError("original archive drift")
    archive = native.read(archive_path)
    original = native.read(repo / "RESULTS/JOB5-J50-NATIVE-V5-T2-ONLY-20261110/EVIDENCE/source-pins.json")
    definition = native.read(repo/DEFINITION)
    binding = native.read(repo/engine.BINDING_PATH)
    refs = [dict(r,hash_mode="RAW_BYTES") for r in binding["book_partitions"]]
    pins = verify_bindings(repo,definition["input_references"]+binding["source_bindings"]+refs)
    pins.update({p.as_posix():native.digest(repo/p,normalize=True) for p in (DEFINITION,REFERENCE)})
    if pins != original["legacy_source_sha256"] or pins != archive["source_sha256"]:
        raise ValueError("original source set drift")
    previous_raw = (repo/PREVIOUS/"reconciled.json.gz").read_bytes()
    predecessor = json.loads(gzip.decompress(previous_raw))
    checkpoint = read_checkpoint(repo/PREVIOUS/"continuation-checkpoint.pkl.gz",CHECKPOINT)
    if checkpoint["through"] != "2017-07-25" or len(checkpoint["snapshots"]) != 135:
        raise ValueError("predecessor state identity")
    if checkpoint["positions"] != predecessor["positions"] or checkpoint["chain"]["daily"] != predecessor["native_daily"]:
        raise ValueError("checkpoint and saved journals differ")
    case, = [x for x in definition["protocol"]["cases"] if x["cell"]["identity"]==IDENTITY and x["cost_bps"]==10]
    dates, settlement = calendars(repo)
    due = {day:settlement[i+2] for i,day in enumerate(settlement[:-2])}
    records, admissions, books, frames = engine.verified_sources(repo)
    records = causal_exit_records(records)
    chains = {arm:FeasibleBandChain(case["cell"],records,admissions,books,cost_bps=35.,
                 excluded_codes=case.get("excluded_codes",())) for arm in ("legacy","t2")}
    rights = {arm:rights_factory() for arm in chains}
    funding = native.Funding()
    t2 = native.funded_rebalance(funding)
    ledger = {arm:[] for arm in chains}
    positions = {arm:[] for arm in chains}
    native_actions = defaultdict(list)
    for action in archive["actions"]:
        native_actions[action["execution_date"]].append(action)
    previous = boundary = first_right = first_funding_trade = first_bridge_order = None
    prefix_days = 0
    if resume is not None:
        for arm in chains:
            chains[arm].__dict__.update(resume["chains"][arm])
            rights[arm].__dict__.update(resume["rights"][arm])
        funding.__dict__.update(resume["funding"])
        ledger, positions = resume["ledger"], resume["positions"]
        if dates[len(ledger["legacy"])-1] != resume["through"]:
            raise ValueError("resumed paired coverage drift")
        prefix_days, first_right, first_funding_trade, first_bridge_order = resume["bridge"]
        for key, term in resume["applied_terms"].items():
            day, code = key.split("/")
            if events[day][code]["term"] != term:
                raise ValueError(f"revised previously applied term {key}")
    if continuation is not None:
        if resume is None:
            raise ValueError("continuation requires an admitted checkpoint")
        continuation(resume, events, extensions, rights)
    applied_terms = resume["applied_terms"].copy() if resume is not None else {}
    legacy_pending = defaultdict(lambda:(ZERO,ZERO))
    if resume is not None:
        for trade in chains["legacy"].actions:
            trade_due = due[trade["execution_date"]]
            if trade_due > resume["through"]:
                _book_trade(legacy_pending,trade_due,trade)
    resume_days = len(ledger["legacy"])
    # Bind the two functions in this process only; each step retains native order generation.
    for i,frame in enumerate(frames()):
        day=frame.date.iloc[0].date().isoformat()
        if day != dates[i]:
            raise ValueError("original session order drift")
        if i < resume_days:
            if i == resume_days - 1:
                if native.frame_fingerprint(frame) != resume["prior_frame_sha256"]:
                    raise ValueError("resumed source frame drift")
                previous = frame
            continue
        if day > sources["last_screened"]:
            boundary=dict(date=day,reason="NO_BOUND_EVENT_SCREEN",supported_through=sources["last_screened"])
            break
        if rights_factory is not Rights:
            for arm, chain in chains.items():
                rights[arm].apply_capital_events(day, chain)
        held={arm:native.wallet_quantities(chain.wallet) for arm,chain in chains.items()}
        required={code:event for code,event in events.get(day,{}).items()
                  if any(pos.get(code,0.)>0. for pos in held.values())}
        missing={code:dict(evidence=event,positions={a:p.get(code,0.) for a,p in held.items()})
                 for code,event in required.items() if not event.get("term")}
        if (missing and rights_factory is Rights) or day not in due:
            boundary=dict(date=day,reason="HELD_RIGHTS_NOT_ADMITTED" if missing else "UNBOUND_T2_DATE",
                          affected=missing)
            break
        if any(book.options or any(row.get("fraction_boundary") for row in book.open.values())
               for book in rights.values()):
            current_prices = dict(zip(frame.code,frame.close,strict=True))
            gaps={arm: gap for arm,book in rights.items() if (gap:=book.boundary(day,current_prices,extensions,paid_halts))}
            if gaps:
                boundary=dict(date=day,reason="MATERIAL_RIGHTS_CLOCK_OR_EXECUTION",affected=gaps)
                break
        legacy_pending = defaultdict(lambda:(ZERO,ZERO),{d:bucket for d,bucket in legacy_pending.items() if d>=day})
        for code, event in required.items():
            if event.get("term"):
                applied_terms[day+"/"+code] = event["term"]
        if required and first_right is None:
            first_right=dict(date=day, positions=held, required=sorted(required))
        before= {arm:len(chain.actions) for arm,chain in chains.items()}
        for arm,chain in chains.items():
            book = rights[arm]
            for code,event in sorted(required.items()):
                if event.get("term"):
                    book.recognize(day,code,event["term"],chain)
                else:
                    book.recognize_missing(day,code,event,chain)
            spent = ZERO
            if arm=="t2":
                funding.open(day,due[day])
            if book.options:
                prior_day=dates[i-1]
                if arm=="t2":
                    settled_less_commitments=funding.bank-sum((p for _,p in funding.pending.values()),ZERO)
                else:
                    settled_less_commitments=D(str(chain.wallet["cash"]))-sum((r for r,_ in legacy_pending.values()),ZERO)
                spent=book.elect(day,prior_day,chain,settled_less_commitments,extensions)
                if spent:
                    if arm=="t2":
                        funding.bank -= spent
                        funding.open(day,due[day])
                    chain.last_wallet_hash=chain._wallet_hash()
            if previous is None:
                chain.start(frame)
            else:
                with patch.object(engine,"rebalance_wallet",t2 if arm=="t2" else rebalance_wallet):
                    chain.step(previous,frame)
            trades=chain.actions[before[arm]:]
            native_day=chain.daily[-1]
            audited=None
            if arm=="t2":
                audited=funding.close(day,trades,native_day["cash"],D(str(max(1e-5,native_day["nav"]*1e-9))))
            else:
                cash_before=(D(str(ledger[arm][-1]["economic_cash"])) if ledger[arm] else D(1000000))-spent
                for action in trades:
                    _book_trade(legacy_pending,due[day],action)
                    gross, fee = D(str(action["notional"])),D(str(action["fees"]))
                    if abs(fee-gross*D(".0035")) > D(".0000001"):
                        raise AssertionError("legacy fee identity")
                    cash_before += -gross-fee if action.get("direction")=="BUY" else gross-fee
                if abs(cash_before-D(str(native_day["cash"])))>D(str(max(1e-5,native_day["nav"]*1e-9))):
                    raise AssertionError("legacy trade cash identity")
            paid,released,cash_claim,stock_claim=book.close(day,chain,funding if arm=="t2" else None)
            value=wallet_value(chain.wallet,chain.marks)
            verify_positions(held[arm],value["quantities"],trades,released)
            cash=D(str(chain.wallet["cash"]))
            if audited is not None and abs(cash-D(audited["economic_cash"])-paid)>D(".000001"):
                raise AssertionError("cash posting changed T+2 bridge")
            ledger[arm].append(dict(date=day,nav=value["nav"]+float(cash_claim+stock_claim),stocks=value["stocks"],
                economic_cash=str(cash),corporate_payment=str(paid),subscription_debit=str(spent),stock_release=released,
                cash_claim=str(cash_claim),stock_claim=str(stock_claim),fees=native_day["fees"],
                g_cap=native_day["G_cap"],open_stock_fraction=native_day.get("open_stock_fraction"),funding=audited))
            positions[arm].append(dict(date=day,positions=value["quantities"]))
        if first_right is None:
            if chains["legacy"].daily[-1]!=archive["daily"][i] or chains["legacy"].actions[before["legacy"]:]!=native_actions[day] \
              or positions["legacy"][-1]!=archive["positions_by_date"][i] or chains["t2"].daily[-1]!=predecessor["native_daily"][i] \
              or positions["t2"][-1]!=predecessor["positions"][i] or ledger["t2"][-1]["funding"]!={k:v for k,v in _decimal_pending(predecessor["daily"][i]).items() if k in ledger["t2"][-1]["funding"]}:
                raise AssertionError(f"paired predecessor bridge {day}")
            prefix_days += 1
        current={arm:chain.actions[before[arm]:] for arm,chain in chains.items()}
        if first_funding_trade is None and current["legacy"]!=current["t2"]:
            first_funding_trade=dict(date=day,actions=current)
        if first_right is not None and first_bridge_order is None and current["legacy"]!=native_actions[day]:
            first_bridge_order=dict(date=day,frozen=native_actions[day],revised=current["legacy"])
        previous=frame
        if (i+1)%100==0:
            print("Reconciled paired",i+1,day,flush=True)
        if day == stop_after:
            break
    n=len(ledger["legacy"])
    if stop_after is not None and dates[n-1] != stop_after:
        raise ValueError("requested fork checkpoint was not reached")
    summary=dict(label=("MODEL_INTERNAL_CUSTODY_SCENARIO" if rights_factory is not Rights
                        else "MODEL_INTERNAL_PROXY_SCENARIO" if continuation is not None
                        else "MODEL_INTERNAL_PAIRED_RIGHTS_T2"),coverage=n,excluded=len(dates)-n,boundary=boundary,
                 identical_prior_prefix_sessions=prefix_days,first_right=first_right,
                 first_funding_trade=first_funding_trade,first_frozen_bridge_order=first_bridge_order,
                 arms={arm:native.metrics(rows) for arm,rows in ledger.items()},
                 frozen_full=native.metrics(archive["daily"]),frozen_matched=native.metrics(archive["daily"][:n]),
                 prior_checkpoint_sha256=CHECKPOINT,prior_checkpoint_reused_for_new_run=False,
                 t2_orders=Counter(r["status"] for r in funding.orders),uses_2026_outcomes=False)
    result=dict(summary=summary,ledger=ledger,positions=positions,orders=funding.orders,postings=funding.postings,
                actions={a:x.actions for a,x in chains.items()},rights={a:x.journal for a,x in rights.items()},
                terminal_trade_buckets=funding.pending,terminal_rights={a:x.open for a,x in rights.items()},
                terminal_options={a:x.options for a,x in rights.items()})
    if rights_factory is not Rights:
        summary["resumed_paired_sessions"] = resume_days
        result["custody"] = {arm:book.evidence() for arm,book in rights.items()}
    write(out/"summary.json",summary)
    write(out/"paired-ledger.json",result)
    raw=(out/"paired-ledger.json").read_bytes()
    (out/"paired-ledger.json.gz").write_bytes(gzip.compress(raw,mtime=0))
    state=dict(through=dates[n-1],prior_frame_sha256=native.frame_fingerprint(previous),
               bridge=(prefix_days,first_right,first_funding_trade,first_bridge_order),applied_terms=applied_terms,
               chains={a:{k:v for k,v in vars(c).items() if k not in {"records","events","book_bindings"}} for a,c in chains.items()},
               funding=vars(funding),rights={a:vars(x) for a,x in rights.items()}, ledger=ledger,positions=positions)
    checkpoint=gzip.compress(pickle.dumps(state,protocol=5),mtime=0)
    (out/"paired-checkpoint.pkl.gz").write_bytes(checkpoint)
    write(out/"checkpoint-receipt.json",dict(through=state["through"],prior_frame_sha256=state["prior_frame_sha256"],
        checkpoint_sha256=sha256(checkpoint).hexdigest(),ledger_raw_sha256=sha256(raw).hexdigest(),
        state_fields=sorted(state),first_unsupported=boundary))
    print("Matched",n,"sessions; boundary",boundary,flush=True)


def _book_trade(pending, due, trade):
    credit, debit = pending[due]
    gross, fee = D(str(trade["notional"])),D(str(trade["fees"]))
    pending[due]=(credit,debit+gross+fee) if trade.get("direction")=="BUY" else (credit+gross-fee,debit)


def _decimal_pending(row):
    result=row.copy()
    for key in ("preopen_pending","closing_pending"):
        result[key]={d:tuple(D(v) for v in pair) for d,pair in row[key].items()}
    return result


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=LOCAL/"run")
    p.add_argument("--resume",type=Path)
    p.add_argument("--resume-sha")
    args=p.parse_args()
    if bool(args.resume)!=bool(args.resume_sha):
        raise ValueError("trusted checkpoint path and SHA required together")
    resume=None
    if args.resume is not None:
        from CODE.job5.native_v5_t2_continuation import read_checkpoint

        resume=read_checkpoint(args.resume,args.resume_sha)
    out=args.out.resolve()
    if not out.is_relative_to(LOCAL.resolve()):
        raise ValueError("use isolated output")
    out.mkdir(exist_ok=True,parents=True)
    with localcontext() as context:
        context.prec=60
        run(Path.cwd(),out,resume=resume)


if __name__=="__main__":
    main()
