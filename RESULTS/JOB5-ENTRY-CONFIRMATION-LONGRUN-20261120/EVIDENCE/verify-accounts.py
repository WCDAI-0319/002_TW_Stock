"""Independently audit the packaged meters and match delayed entries to V5 winners."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from math import isclose
from pathlib import Path
import gzip
import json
import subprocess

FOLDER = Path("RESULTS/JOB5-ENTRY-CONFIRMATION-LONGRUN-20261120/EVIDENCE")
PRIOR = Path("RESULTS/JOB5-WINRATE-LOSS-ATTRIBUTION-20261119/EVIDENCE/attributed-episodes.json.gz")
BOUND = "2022-01-01"
EPS = Decimal(".000001")


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes())


def winner(row):
    return Decimal(row["net"]) > EPS and not (set(row["unknown"]) - set(row["nonnegative_gaps"]))


def match(baseline, candidates, index):
    by_code = defaultdict(list)
    for row in candidates:
        by_code[row["code"]].append(row)
    outputs = {}
    for period in ("development", "verification"):
        original = [r for r in baseline if not r["unknown"] and winner(r)
                    and (r["last"] < BOUND if period == "development" else r["first"] >= BOUND)]
        captured, successful, used = [], [], set()
        for r in sorted(original,key=lambda a:(a["first"],a["code"],a["last"])):
            for possible in sorted(by_code[r["code"]],key=lambda a:(a["first"],a["last"])):
                ident = (possible["code"],possible["first"],possible["last"])
                gap = index[possible["first"]]-index[r["first"]]
                if not 0 <= gap <= 8 or ident in used:
                    continue
                used.add(ident)
                captured.append(r)
                if winner(possible):
                    successful.append(r)
                break
        total = sum(Decimal(r["net"]) for r in original)
        outputs[period] = dict(original_winners=len(original), captured=len(captured),
                               still_positive=len(successful), unmatched=len(original)-len(captured),
                               captured_positive_share=float(sum(Decimal(r["net"]) for r in captured)/total),
                               still_positive_share=float(sum(Decimal(r["net"]) for r in successful)/total))
    return outputs


def check_evidence(path, verify_git):
    index = read(path/"artifact-index.json")
    for name,pin in index["files"].items():
        target = path/name
        bytes_ = (subprocess.check_output(["git","show",f"HEAD:{target.as_posix()}"])
                  if verify_git else target.read_bytes().replace(b"\r\n",b"\n") if target.suffix != ".gz"
                  else target.read_bytes())
        if (len(bytes_),sha256(bytes_).hexdigest()) != (pin["bytes"],pin["sha256"]):
            raise ValueError(f"evidence drift: {target}")


def run(path, verify_git=False):
    report = read(path/"comparison.json.gz")
    plan = read(path/"frozen-protocol.json")
    episodes = read(path/"trial-episodes.json.gz")
    archived = read(PRIOR)["v5"]
    result = {}
    for name in plan["branches"]:
        payload = read(path/f"{name}-ledger.json.gz")
        history = payload["ledger"]
        assert len(history)==2194 and history[0]["date"]=="2017-01-03" and history[-1]["date"]=="2025-12-31"
        assert len(payload["carries"])==8 and all(r["cash_injections"]==0 for r in payload["carries"])
        assert all((r["open_stock_fraction"] or 0) <= r["g_cap"]+1e-8 for r in history)
        assert all(len(r["positions"]) <= 15 for r in payload["positions"])
        assert all(item["third"] < rec["date"] for rec in payload["policy_records"]
                   for item in rec.get("evidence",[]) if item["third"] is not None)
        if name.startswith(("delayed_","staged_")):
            assert payload["policy_counts"]["qualified_native_targets"] > 0
            assert payload["policy_counts"]["qualified_fills"] > 0
        assert all(Decimal(r["funding"]["reserved"]) <= Decimal(r["funding"]["confirmed_power"]) for r in history)
        assert isclose((history[-1]["nav"]/1_000_000)**(1/9)-1,report[name]["full_path"]["cagr"])
        prior_nav = next(r["nav"] for r in reversed(history) if r["date"] < BOUND)
        assert isclose((history[-1]["nav"]/prior_nav)**.25-1,report[name]["verification_path"]["cagr"])
        rows = episodes[name]
        for group,stats in ((rows,report[name]["full_episodes"]),
                            ([r for r in rows if r["first"] >= BOUND],report[name]["windows"]["verification"]["all"])):
            assert len(group)==stats["completed"] and sum(winner(r) for r in group)==stats["wins"]
        indices = {row["date"]:i for i,row in enumerate(history)}
        result[name] = match(archived,rows,indices)
    if verify_git:
        check_evidence(path,True)
    return result


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--git", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(FOLDER,args.git),indent=2,sort_keys=True))
