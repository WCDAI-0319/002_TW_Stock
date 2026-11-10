"""Run the authorized paired V5 custody scenario from the immutable 440-day checkpoint."""
from argparse import ArgumentParser
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal as D, localcontext
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math

from CODE.job5 import native_v5_t2_paired_fullwindow as paired
from CODE.job5 import native_v5_t2_proxy_fullwindow as proxy

TASK = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-CUSTODY-FULLWINDOW-20261110")
LOCAL = Path("DATA/local/job5-native-v5-t2-custody-fullwindow")
CHECKPOINT = "fe78f57c40ac77e105fd3845476462b1c98a22f0d4c20e57311ff356c85d2bbf"
LEDGER = "67bba6b86be959096d595928196704184a043fc7a9552cbeaae32af9a00c339b"
EX = "2018-08-24"
CREDIT = "2018-10-18"
CONVERSION = "2018-11-08"
CODE = "2027"
ZERO = D(0)


def json_bytes(value):
    from CODE.job5.replay_v5_preopen_35bps import write
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=LOCAL) as tmp:
        path = Path(tmp) / "check.json"
        write(path, value)
        return json.loads(path.read_bytes())


def verify_prefix(repo):
    from CODE.job5.native_v5_t2_continuation import read_checkpoint

    folder = repo / proxy.TASK / "EVIDENCE"
    packed = (folder / "paired-ledger.json.gz").read_bytes()
    if sha256(packed).hexdigest() != LEDGER:
        raise ValueError("predecessor ledger digest")
    saved = json.loads(gzip.decompress(packed))
    state = read_checkpoint(folder / "paired-checkpoint.pkl.gz", CHECKPOINT)
    snapshot = dict(ledger=state["ledger"],positions=state["positions"],
        actions={arm:chain["actions"] for arm,chain in state["chains"].items()},
        rights={arm:book["journal"] for arm,book in state["rights"].items()},
        orders=state["funding"]["orders"],postings=state["funding"]["postings"],
        terminal_trade_buckets=state["funding"]["pending"],
        terminal_rights={arm:book["open"] for arm,book in state["rights"].items()},
        terminal_options={arm:book["options"] for arm,book in state["rights"].items()})
    if (state["through"] != "2018-10-17" or any(len(rows)!=440 for rows in state["ledger"].values())
            or json_bytes(snapshot) != {key:saved[key] for key in snapshot}):
        raise ValueError("predecessor snapshot, journals, or coverage changed")
    return state


def certificate_lineage(chain, book):
    """Reconstruct only the two immutable cum-right 2027 inventories, not a replay."""
    lots = {}
    for trade in chain["actions"]:
        day = trade["execution_date"]
        if day >= EX:
            break
        if trade["code"] != CODE:
            continue
        if trade.get("reason") == "EXIT" and "lot_id" in trade:
            lot = lots.pop(trade["lot_id"])
            if abs(lot["quantity"]-D(str(trade["quantity"])))>D("1e-7"):
                raise ValueError("2027 historical Exit quantity")
        elif trade["direction"] == "BUY":
            identity, fill, _ = trade["lot_ids"][0].rsplit("::",2)
            metadata = chain["known"][identity]
            lots[trade["lot_ids"][0]] = dict(lot_id=trade["lot_ids"][0],fill_date=fill,
                accepted=metadata,quantity=D(str(trade["delta_quantity"])),
                current_pool=metadata["origin_pool"],lifecycle_state="OPEN")
        else:
            before = sum((lot["quantity"] for lot in lots.values()), ZERO)
            if set(trade["lot_ids"]) != set(lots):
                raise ValueError("2027 proportional reduction lineage")
            remaining = before + D(str(trade["delta_quantity"]))
            for lot in lots.values():
                lot["quantity"] *= remaining/before
            lots = {key:lot for key,lot in lots.items() if lot["quantity"]>D("1e-10")}
    if any(row["lot_id"] in lots and row["execution_date"]<EX for row in chain["promotion_events"]):
        raise ValueError("2027 prefix promotion requires exact reconstruction")
    units = book.options[CODE]["units"]
    recognition, = [r for r in book.journal if r.get("code")==CODE and r["kind"]=="OPTION_RECOGNIZE"]
    quantity = sum((lot["quantity"] for lot in lots.values()), ZERO)
    if abs(quantity-D(recognition["eligible_qty"]))>D("1e-7") or units!=recognition["units"]:
        raise ValueError("2027 cum-right inventory does not match entitlement")
    allocated = []
    remaining = float(units)
    for i, lot in enumerate(lots.values()):
        amount = remaining if i == len(lots)-1 else float(D(units)*lot["quantity"]/quantity)
        remaining -= amount
        allocated.append((dict(lot,lot_id=lot["lot_id"]+"::PAID_RIGHT::"+EX,quantity=amount,
                               fill_date=CONVERSION,cost_basis=42.),None))
    return allocated


def observed_positive(value):
    return value is not None and math.isfinite(value) and value > 0


class CustodyRights(paired.Rights):
    def __init__(self):
        super().__init__()
        self.pending = {}
        self.restricted_daily = []
        self.lineage = []
        self.capital_events = {}

    def apply_capital_events(self, day, chain):
        for event in self.capital_events.get(day, ()):
            code = event["code"]
            lots = [lot for lot in chain.wallet["lots"] if lot["accepted"]["code"]==code]
            if not lots:
                continue
            old = sum((D(str(lot["quantity"])) for lot in lots), ZERO)
            detail = event["detail"]
            ratio = D(detail["ratio"]) if detail else None
            exact = old*ratio if ratio is not None else None
            whole = int(exact) if exact is not None else 0
            key = day+"/"+code+"/CAPITAL"
            fraction = exact-whole if exact is not None else None
            cash_rate = D(detail["refund_per_old_share"]) if detail else None
            self._hold_claim(key,day,code,old,cash_rate,None,
                             "CAPITAL_FRACTION_OR_REFUND" if detail else "CAPITAL_CONVERSION_UNVERIFIED",
                             event,fraction)
            pending = self.pending[key]
            if detail is None:
                pending["frozen_mark"] = chain.marks.get(code)
                pending["frozen_mark_date"] = chain.mark_dates.get(code)
                pending["old_lots"] = deepcopy(lots)
            allocations = []
            remaining = float(whole)
            for i, lot in enumerate(lots):
                amount = remaining if i == len(lots)-1 else float(whole*D(str(lot["quantity"]))/old)
                remaining -= amount
                allocations.append(dict(lot_id=lot["lot_id"],old_qty=lot["quantity"],new_qty=amount))
                lot["quantity"] = amount
            chain.wallet["lots"] = [lot for lot in chain.wallet["lots"] if lot["quantity"]>0]
            chain.last_wallet_hash = chain._wallet_hash()
            self.journal.append(dict(date=day,key=key,kind="CAPITAL_CONVERSION_PREOPEN",
                code=code,old_quantity=str(old),new_quantity=whole,ratio=ratio,
                fraction=fraction,allocations=allocations))

    def _hold_claim(self, key, day, code, quantity, cash_rate, stock_ratio, reason, source,
                    fractional_units=None):
        if not quantity:
            return
        cash_claim = D(int(cash_rate*quantity)) if cash_rate is not None and cash_rate>0 else None
        shares = int(stock_ratio*quantity) if stock_ratio is not None and stock_ratio>0 else None
        self.pending[key] = dict(ex=day,code=code,eligible_qty=str(quantity),cash=cash_claim,
            shares=shares,unvalued=True,reason=reason,source=source,fractional_units=fractional_units)
        self.journal.append(dict(date=day,key=key,kind="PENDING_SOURCE_GAP",
                                 eligible_qty=str(quantity),cash=cash_claim,whole=shares))

    @staticmethod
    def _quantity(chain, code):
        return sum((D(str(lot["quantity"])) for lot in chain.wallet["lots"]
                    if lot["accepted"]["code"]==code), ZERO)

    def recognize_missing(self, day, code, event, chain):
        # Positive raw venue terms identify economic components only. Never treat an
        # unscreened zero field as complete coverage of the event.
        cash = D(event["cash_rate"].strip()) if event.get("cash_rate") else None
        stock = D(event["free_per_1000"].strip())/1000 if event.get("free_per_1000") else None
        self._hold_claim(day+"/"+code,day,code,self._quantity(chain,code),cash,stock,
                         "UNVERIFIED_TERMS_OR_DELIVERY",event)

    def recognize(self, day, code, term, chain):
        super().recognize(day,code,term,chain)
        if not term.get("custody_partial"):
            return
        key = day+"/"+code
        quantity = self._quantity(chain,code)
        if not quantity:
            return
        cash_rate = D(term["restricted_cash_rate"]) if term["restricted_cash_rate"] else None
        stock_ratio = D(term["restricted_stock_ratio"]) if term["restricted_stock_ratio"] else None
        fraction = None
        if term["fraction_treatment"]:
            fraction = quantity*D(term["stock"]) % 1
            self.open[key]["fraction"] = ZERO
            self.journal[-1]["fraction_cash"] = None
        if cash_rate or stock_ratio or fraction:
            self._hold_claim(key+"/RESTRICTED",day,code,quantity,cash_rate,stock_ratio,
                             "FRACTION_OR_UNADMITTED_CLOCK",term,fraction)

    def boundary(self, day, current_prices, extensions, paid_halts=()):
        # The custody branch records missing marks or identity at close. A missing
        # prior open still cannot produce a subscription election or an order.
        return None

    def _record(self, day, key, code, units, value, mark, mark_date, status, **details):
        self.restricted_daily.append(dict(date=day,key=key,code=code,units=units,value=value,
            mark=mark,mark_date=mark_date,stale=mark_date is not None and mark_date!=day,
            status=status,**details))

    def close(self, day, chain, funding):
        certificate = self.options.get(CODE)
        if certificate and certificate.get("original_2027"):
            if day == CREDIT:
                self.journal.append(dict(date=day,code=CODE,kind="CERTIFICATE_CUSTODY_CREDIT",
                                         units=certificate["units"]))
            if day == CONVERSION:
                units = certificate["units"]
                self.open[EX+"/"+CODE+"/PAID"] = dict(code=CODE,cash=ZERO,fraction=ZERO,shares=units,
                    pay=None,delivery=day,allocations=self.lineage)
                del self.options[CODE]
                self.journal.append(dict(date=day,code=CODE,kind="CERTIFICATE_CONVERT_CLOSE",units=units))
        options = self.options
        # Marks for restricted claims are handled independently of the wallet and
        # remain out of G sizing and bank cash, including when quotes are missing.
        self.options = {}
        try:
            paid,released,cash_claim,stock_claim = super().close(day,chain,funding)
        finally:
            self.options = options
        for code, row in options.items():
            mark = chain.marks.get(code)
            mark_date = chain.mark_dates.get(code)
            active = row["paid"] or day<=row.get("valuation_through",row["term"]["through"])
            value = None
            if active and observed_positive(mark):
                quote = D(str(mark))
                value = row["units"] * (quote if row["paid"] else max(ZERO,quote-D(row["term"]["strike"])))
                stock_claim += value
            status = ("PAID_CERTIFICATE_RESTRICTED" if row["paid"] else
                      "UNPAID_OPTION_PENDING" if active else "OPTION_DISPOSITION_UNVERIFIED")
            self._record(day,row["term"]["certificate_listing"]+"/"+code,code,row["units"],value,
                         mark,mark_date,status)
        for key,row in self.pending.items():
            code = row["code"]
            unresolved_capital = row["reason"]=="CAPITAL_CONVERSION_UNVERIFIED"
            mark = row.get("frozen_mark") if unresolved_capital else chain.marks.get(code)
            mark_date = row.get("frozen_mark_date") if unresolved_capital else chain.mark_dates.get(code)
            units = D(row["eligible_qty"]) if unresolved_capital else row["shares"]
            value = None
            if units is not None and observed_positive(mark):
                value = D(units)*D(str(mark))
                stock_claim += value
            if row["cash"] is not None:
                cash_claim += row["cash"]
            self._record(day,key,code,units,value,mark,mark_date,
                         "SOURCE_GAP_RESTRICTED",cash_claim=row["cash"],unvalued=True)
        for key,row in self.open.items():
            if key.endswith("/PAID") and row["shares"]:
                code = row["code"]
                mark = chain.marks[code]
                self._record(day,key,code,row["shares"],D(row["shares"])*D(str(mark)),mark,
                             chain.mark_dates.get(code),"CONVERTED_CAPACITY_RESTRICTED")
        return paid,released,cash_claim,stock_claim

    def evidence(self):
        return dict(pending=self.pending,restricted_daily=self.restricted_daily,lineage=self.lineage)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=LOCAL/"run")
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(LOCAL.resolve()):
        raise ValueError("use isolated custody output")
    out.mkdir(parents=True,exist_ok=True)
    repo = Path.cwd()
    state = verify_prefix(repo)
    folder = repo/proxy.TASK/"EVIDENCE"
    terms = json.loads((folder/"additional-terms.json").read_bytes())
    supplement = repo/TASK/"EVIDENCE/supplement.json"
    if supplement.exists():
        terms.extend(json.loads(supplement.read_bytes()))
    halts = json.loads((folder/"paid-right-halts.json").read_bytes())
    capital = defaultdict(list)
    capital_screen = json.loads((repo/TASK/"EVIDENCE/capital-event-screen.json").read_bytes())
    for event in capital_screen["events"]:
        capital[event["date"]].append(event)

    def continuation(resume, events, extensions, rights):
        for arm, expected in (("legacy",438),("t2",442)):
            book = rights[arm]
            option = book.options[CODE]
            paid, = [r for r in book.journal if r.get("code")==CODE and r["kind"]=="OPTION_PAID"]
            if (option["units"],option["paid"],option["term"]["certificate_listing"],paid["cost"]) != (
                    expected,True,CREDIT,str(expected*42)):
                raise ValueError("2027 paid checkpoint identity")
            book.capital_events = capital
            book.lineage = certificate_lineage(resume["chains"][arm],book)
            option["original_2027"] = True

    with localcontext() as context:
        context.prec = 60
        paired.run(repo,out,resume=state,continuation=continuation,additional_terms=terms,
                   paid_halts={(r["date"],r["code"]) for r in halts},rights_factory=CustodyRights)


if __name__=="__main__":
    main()
