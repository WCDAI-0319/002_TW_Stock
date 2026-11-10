"""Continue the original V5 paired replay using explicitly admitted timing proxies."""
from argparse import ArgumentParser
from decimal import Decimal as D, localcontext
from hashlib import sha256
from pathlib import Path
import gzip
import json

from CODE.job5 import native_v5_t2_paired_fullwindow as paired

TASK = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-PROXY-FULLWINDOW-20261110")
LOCAL = Path("DATA/local/job5-native-v5-t2-proxy-fullwindow")
PREFIX = paired.TASK / "EVIDENCE"
PINS = {
    "paired-checkpoint.pkl.gz": "d4ff24865e5ac1e76eda69a36c19008ddeb53a4f8e4bd4c2fead866f86cc7e1d",
    "paired-ledger.json.gz": "209abeb2b751595d7f92dc762d9056cc969bcb33aeb958fccb0351a338bb86f7",
    "event-batch.json.gz": "4b128c3dd7d46851e592a8de8b8a97ff47d0596fb0215526798f952d865c77c9",
}
CLAIM = "2017-08-16/2049"


def verified_prefix(repo):
    from CODE.job5.native_v5_t2_continuation import read_checkpoint

    folder = repo / PREFIX
    for name, expected in PINS.items():
        if sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"predecessor bytes changed: {name}")
    state = read_checkpoint(folder / "paired-checkpoint.pkl.gz", PINS["paired-checkpoint.pkl.gz"])
    saved = json.loads(gzip.decompress((folder / "paired-ledger.json.gz").read_bytes()))
    if state["through"] != "2017-08-30" or len(saved["ledger"]["t2"]) != 161:
        raise ValueError("predecessor coverage changed")
    from CODE.job5.replay_v5_preopen_35bps import write
    from tempfile import TemporaryDirectory

    with TemporaryDirectory(dir=repo / LOCAL) as tmp:
        path = Path(tmp) / "prefix.json"
        rebuilt = dict(ledger=state["ledger"], positions=state["positions"],
            actions={arm:chain["actions"] for arm,chain in state["chains"].items()},
            rights={arm:book["journal"] for arm,book in state["rights"].items()},
            orders=state["funding"]["orders"], postings=state["funding"]["postings"],
            terminal_trade_buckets=state["funding"]["pending"],
            terminal_rights={arm:book["open"] for arm,book in state["rights"].items()},
            terminal_options={arm:book["options"] for arm,book in state["rights"].items()})
        write(path, rebuilt)
        if json.loads(path.read_bytes()) != {key:saved[key] for key in rebuilt}:
            raise ValueError("predecessor account journals or open state changed")
    return state


def apply_2049(rights, policy):
    anchor = policy["stock_credit_and_proxy_cash"]
    for arm, amount in (("legacy",0), ("t2",9)):
        row = rights[arm].open[CLAIM]
        if (row["fraction"], row["delivery"], row["pay"], row["fraction_pay"]) != (
                D(amount), anchor, policy["ordinary_cash"], None):
            raise ValueError(f"2049 predecessor claim changed: {arm}")
        row.update(fraction_pay=anchor, fraction_boundary=None)


def main():
    args = ArgumentParser(description=__doc__)
    args.add_argument("--out", type=Path, default=LOCAL/"run")
    args.add_argument("--resume", type=Path)
    args.add_argument("--resume-sha")
    options = args.parse_args()
    out = options.out.resolve()
    if not out.is_relative_to(LOCAL.resolve()):
        raise ValueError("use isolated proxy output")
    out.mkdir(parents=True, exist_ok=True)
    repo = Path.cwd()
    policy = json.loads((repo / TASK / "EVIDENCE/proxy-policy.json").read_bytes())
    state = verified_prefix(repo)
    if bool(options.resume) != bool(options.resume_sha):
        raise ValueError("trusted continuation checkpoint path and SHA required together")
    if options.resume is not None:
        from CODE.job5.native_v5_t2_continuation import read_checkpoint

        suffix = read_checkpoint(options.resume, options.resume_sha)
        for arm in state["ledger"]:
            if (suffix["ledger"][arm][:161] != state["ledger"][arm]
                    or suffix["positions"][arm][:161] != state["positions"][arm]):
                raise ValueError("resumed proxy prefix changed")
        state = suffix
    terms = json.loads((repo / TASK / "EVIDENCE/additional-terms.json").read_bytes())

    def continuation(resume, events, extensions, rights):
        if resume["through"] == "2017-08-30":
            apply_2049(rights, policy["exception_2049"])

    halts = json.loads((repo / TASK / "EVIDENCE/paid-right-halts.json").read_bytes())
    with localcontext() as context:
        context.prec = 60
        paired.run(repo, out, resume=state, continuation=continuation, additional_terms=terms,
                   paid_halts={(r["date"],r["code"]) for r in halts})


if __name__ == "__main__":
    main()
