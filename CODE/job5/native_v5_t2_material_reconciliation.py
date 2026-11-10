"""Resume the original V5 pair and compare two sourced corporate-action corrections."""
from argparse import ArgumentParser
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal as D, localcontext
from hashlib import sha256
from pathlib import Path
import gzip
import json

from CODE.job5 import native_v5_t2_custody_fullwindow as custody
from CODE.job5 import native_v5_t2_paired_fullwindow as paired
from CODE.job5 import native_v5_t2_proxy_fullwindow as proxy

TASK = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-MATERIAL-RECONCILIATION-20261110")
LOCAL = Path("DATA/local/job5-native-v5-t2-material-reconciliation")
HALT = "2017-11-16"
RESUME = "2017-11-27"
CAPITAL_CODE = "3071"


class MaterialRights(custody.CustodyRights):
    def __init__(self):
        super().__init__()
        self.old_3071 = None

    def apply_capital_events(self, day, chain):
        if day == HALT:
            self.old_3071 = self._quantity(chain, CAPITAL_CODE)
        if day == RESUME and self.old_3071 is not None:
            if self._quantity(chain,CAPITAL_CODE) != self.old_3071:
                raise ValueError("3071 modeled old lots changed across official halt")
        super().apply_capital_events(day, chain)
        if day != RESUME:
            return
        key = day+"/"+CAPITAL_CODE+"/CAPITAL"
        if key not in self.pending:
            return
        fraction = self.pending[key]
        quantity = D(fraction["eligible_qty"])
        gross = quantity*D(fraction["source"]["detail"]["refund_per_old_share"])
        fraction.update(cash=None,reason="CAPITAL_FRACTION_CLOCK_UNVERIFIED")
        recognition = next(row for row in reversed(self.journal)
                           if row.get("key")==key and row["kind"]=="PENDING_SOURCE_GAP")
        recognition["cash"] = None
        refund = dict(fraction,cash=gross,fractional_units=None,reason="GROSS_REFUND_SPENDABILITY_UNVERIFIED")
        self.pending[key+"/REFUND"] = refund
        self.journal.append(dict(date=day,key=key+"/REFUND",kind="PENDING_SOURCE_GAP",
                                 eligible_qty=str(quantity),cash=gross,whole=None))

    def recognize(self, day, code, term, chain):
        super().recognize(day,code,term,chain)
        if (day,code) != (custody.EX,custody.CODE) or code not in self.options:
            return
        option = self.options[code]
        lots = [lot for lot in chain.wallet["lots"] if lot["accepted"]["code"]==code]
        quantity = self._quantity(chain,code)
        left = float(option["units"])
        for i, lot in enumerate(lots):
            amount = left if i==len(lots)-1 else float(D(option["units"])*D(str(lot["quantity"]))/quantity)
            left -= amount
            new_lot = deepcopy(lot)
            new_lot.update(lot_id=lot["lot_id"]+"::PAID_RIGHT::"+day,quantity=amount,
                           fill_date=custody.CONVERSION,cost_basis=float(option["term"]["strike"]))
            self.lineage.append((new_lot,chain.promotions.get(lot["lot_id"])))

    def close(self, day, chain, funding):
        option = self.options.get(custody.CODE)
        if option and option["paid"] and self.lineage:
            option["original_2027"] = True
        return super().close(day,chain,funding)


def read(path):
    return json.loads(path.read_bytes())


def verified_shared(expected_sha, first):
    from CODE.job5.native_v5_t2_continuation import read_checkpoint

    folder = LOCAL/"shared"
    receipt = read(folder/"checkpoint-receipt.json")
    if receipt["checkpoint_sha256"] != expected_sha:
        raise ValueError("fork receipt differs from pinned shared checkpoint")
    state = read_checkpoint(folder/"paired-checkpoint.pkl.gz",expected_sha)
    raw = gzip.decompress((folder/"paired-ledger.json.gz").read_bytes())
    if sha256(raw).hexdigest() != receipt["ledger_raw_sha256"]:
        raise ValueError("shared ledger bytes changed")
    saved = json.loads(raw)
    snapshot = dict(ledger=state["ledger"],positions=state["positions"],
        actions={arm:chain["actions"] for arm,chain in state["chains"].items()},
        rights={arm:book["journal"] for arm,book in state["rights"].items()},
        orders=state["funding"]["orders"],postings=state["funding"]["postings"],
        terminal_trade_buckets=state["funding"]["pending"],
        terminal_rights={arm:book["open"] for arm,book in state["rights"].items()},
        terminal_options={arm:book["options"] for arm,book in state["rights"].items()})
    if state["through"] != first or custody.json_bytes(snapshot) != {key:saved[key] for key in snapshot}:
        raise ValueError("fork dates, journals or carry do not match")
    return state


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("shared","3071-only","consolidated"))
    parser.add_argument("--shared-sha")
    args = parser.parse_args()
    if (args.phase=="shared")==bool(args.shared_sha):
        parser.error("an exact --shared-sha is required only for either full-window continuation")
    out = LOCAL/args.phase
    out.mkdir(parents=True,exist_ok=True)
    repo = Path.cwd()
    from CODE.job5.replay_v5_preopen_35bps import calendars

    policy = read(repo/TASK/"EVIDENCE/source-policy.json")
    proxy_evidence = repo/proxy.TASK/"EVIDENCE"
    custody_evidence = repo/custody.TASK/"EVIDENCE"
    dates, _ = calendars(repo)
    fork_close = dates[dates.index(policy["fork_before"])-1]
    terms = {(r["date"],r["code"]):r for path in (
        proxy_evidence/"additional-terms.json", custody_evidence/"supplement.json") for r in read(path)}
    if args.phase=="consolidated":
        terms.update({(r["date"],r["code"]):r for r in policy["new_stock_terms"]})
    capital = defaultdict(list)
    for r in read(custody_evidence/"capital-event-screen.json")["events"]:
        capital[r["date"]].append(r)
    prior_policy = read(proxy_evidence/"proxy-policy.json")
    halts = read(proxy_evidence/"paid-right-halts.json")
    initial = args.phase=="shared"
    if initial:
        (repo/proxy.LOCAL).mkdir(parents=True,exist_ok=True)
        state = proxy.verified_prefix(repo)
    else:
        state = verified_shared(args.shared_sha,fork_close)

    def continuation(resume, events, extensions, rights):
        if initial:
            proxy.apply_2049(rights,prior_policy["exception_2049"])
            for book in rights.values():
                if "4976" in book.options:
                    book.options["4976"]["valuation_through"] = extensions["4976"]["grace_through"]
                book.capital_events = capital

    with localcontext() as context:
        context.prec = 60
        paired.run(repo,out,resume=state,continuation=continuation,additional_terms=terms.values(),
                   paid_halts={(r["date"],r["code"]) for r in halts},rights_factory=MaterialRights,
                   stop_after=fork_close if initial else None)


if __name__ == "__main__":
    main()
