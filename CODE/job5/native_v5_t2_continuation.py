"""Continue the original V5 T+2 account from a verified supported checkpoint."""
from argparse import ArgumentParser
from decimal import Decimal as D, localcontext
from hashlib import sha256
from pathlib import Path
import gzip
import json
import pickle

TASK = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-RIGHTS-CONTINUATION-20261110")
PREVIOUS = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-ONLY-20261110/EVIDENCE")
LOCAL = Path("DATA/local/job5-native-v5-t2-continuation")
PREFIX_SHA = "4b3f1ba5bc47e1855f405425832b4cd459f1b75edecd6debc6b62661f738ec54"
JOURNALS = ("daily", "native_daily", "positions", "orders", "actions", "settlement_postings",
            "year_boundary_carries")


def native_cash_only_no_effect(gap, term, treatment, pending_rights):
    """Apply only the task-local cash-only exception to a zero-entitlement treatment."""
    return (gap["date"] == term["ex_date"] and gap["code"] == term["symbol"]
            and term["issuer_confirmed_cash_only"] is True and D(term["cash_per_share"]) > 0
            and term["native_reference_convention"] == "FROZEN_NO_SEPARATE_DIVIDEND"
            and treatment.get(gap["code"], 0.) == 0. and gap["treatment_position"] == 0.
            and not pending_rights)


def check_archive_cash(archive, day):
    rows = archive["daily"]
    i = next(i for i, row in enumerate(rows) if row["date"] == day)
    trade_cash = D(0)
    for action in archive["actions"]:
        if action["execution_date"] == day:
            gross, fee = D(str(action["notional"])), D(str(action["fees"]))
            trade_cash += -gross-fee if action.get("direction") == "BUY" else gross-fee
    delta = D(str(rows[i]["cash"]))-D(str(rows[i-1]["cash"]))-trade_cash
    if abs(delta) > D(".00001"):
        raise ValueError(f"reference native cash contains another effect on {day}")
    return str(delta)


def same_prefix(prior, current):
    for name in JOURNALS:
        if current[name][:len(prior[name])] != prior[name]:
            raise ValueError(f"published prefix differs: {name}")
    return {name:len(prior[name]) for name in JOURNALS}


def read_checkpoint(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("checkpoint digest mismatch")
    return pickle.loads(gzip.decompress(raw))


def main():
    from CODE.job5 import native_v5_t2_only as native
    from CODE.job5.replay_v5_dynamic_35bps import OUTPUT
    from CODE.job5.replay_v5_preopen_35bps import write

    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=LOCAL / "run")
    p.add_argument("--resume", type=Path)
    p.add_argument("--resume-sha")
    args = p.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(LOCAL.resolve()):
        raise ValueError("use the isolated task output")
    if bool(args.resume) != bool(args.resume_sha):
        raise ValueError("checkpoint path and trusted SHA required together")
    out.mkdir(parents=True,exist_ok=True)
    raw = (PREVIOUS / "reconciled.json.gz").read_bytes()
    if sha256(raw).hexdigest() != PREFIX_SHA:
        raise ValueError("prior published ledger drift")
    prior = json.loads(gzip.decompress(raw))
    if len(prior["daily"]) != 116 or prior["daily"][-1]["date"] != "2017-06-28":
        raise ValueError("prior published boundary differs")
    terms = json.loads((TASK / "EVIDENCE/chronological-terms.json").read_bytes())
    term_by_key = {(r["ex_date"],r["symbol"]):r for r in terms}
    if len(term_by_key) != len(terms):
        raise ValueError("duplicate terms")
    archive_path = OUTPUT / "legacy-replay.json"
    if native.digest(archive_path) != native.ARCHIVE:
        raise ValueError("native reference drift")
    archive = native.read(archive_path)
    resume = read_checkpoint(args.resume,args.resume_sha) if args.resume else None
    if resume is not None and resume["prefix_sha256"] != PREFIX_SHA:
        raise ValueError("checkpoint does not bind prior journal")
    reviews = resume["reviews"].copy() if resume else []
    prefix = resume["prefix"].copy() if resume else {}

    def review(gap, chain, funding, snapshots, positions):
        term = term_by_key.get((gap["date"],gap["code"]))
        if term is None or not native_cash_only_no_effect(gap, term, positions[-1]["positions"], False):
            return False
        if not prefix:
            shape = dict(daily=snapshots,native_daily=chain.daily,positions=positions,
                         orders=funding.orders,actions=chain.actions,settlement_postings=funding.postings,
                         year_boundary_carries=chain.carries)
            write(out/"bootstrap-prefix.json",shape)
            restored = json.loads((out/"bootstrap-prefix.json").read_bytes())
            prefix.update(same_prefix(prior,restored))
            if positions[-1]["date"] != "2017-06-28":
                raise ValueError("prefix parity reached at wrong cut")
            if chain.last_wallet_hash != chain._wallet_hash():
                raise ValueError("wallet hash drift")
        cut = positions[-1]["date"]
        if cut != gap["signal"] or not gap["native_position"] > 0:
            raise ValueError("entitlement close or reference position mismatch")
        reference_cash = {d:check_archive_cash(archive,d) for d in (term["ex_date"],term["payment_date"])}
        reviews.append(dict(gap=gap,terms=term,reference_cash_beyond_trades=reference_cash,
                            treatment_shares_at_ex_cut=0,
                            treatment_native_dividend_claims=0, treatment_dividend_cash_postings=0,
                            prior_bank=str(funding.bank), prior_pending_trade_only=funding.pending.copy(),
                            decision="CONTINUE_PRESERVING_NATIVE_PRICE_AND_CASH_CONVENTION"))
        print("Resolved held-rights boundary:",gap["date"],gap["code"],flush=True)
        return True

    def save(state, result):
        if not prefix:
            raise ValueError("missing exact bootstrap proof")
        state.update(prefix_sha256=PREFIX_SHA,reviews=reviews,prefix=prefix)
        raw_checkpoint = gzip.compress(pickle.dumps(state,protocol=5),mtime=0)
        (out/"continuation-checkpoint.pkl.gz").write_bytes(raw_checkpoint)
        write(out/"checkpoint-receipt.json",dict(
            file="continuation-checkpoint.pkl.gz",sha256=sha256(raw_checkpoint).hexdigest(),
            bytes=len(raw_checkpoint),through=state["through"],prior_frame_sha256=state["frame_sha256"],
            prior_prefix_sha256=PREFIX_SHA,prefix_exact_rows=prefix,accepted_rights=reviews,
            bank=str(state["funding"]["bank"]),pending=state["funding"]["pending"],
            lot_count=len(state["chain"]["wallet"]["lots"]),state_fields=sorted(state["chain"]),
            first_unsupported=result["summary"]["boundary"]))

    with localcontext() as ctx:
        ctx.prec=60
        native.run(Path.cwd(), out, review=review, checkpoint=save, resume=resume)


if __name__ == "__main__":
    main()
