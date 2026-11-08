"""Run the retained Job 4 V5 control at 35 bps without editing its original engine."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_feasible_band import FeasibleBandChain
from CODE.research.job4_rotation_replay import BINDING_PATH, TASK, verified_sources


IDENTITY = "BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1::HYBRID_M70_I_B25_V2::G_FEASIBLE_V3"
DEFINITION = Path("RESULTS") / TASK / "w13-feasible-band-definition.json"
REFERENCE = Path("RESULTS") / TASK / "w13-feasible-band-comparison.json"
PARITY_END = "2017-03-31"
OUTPUT = Path("DATA/local/job5-v5-35bps-dynamic-replay")


def read(path):
    return json.loads(path.read_bytes())


def digest(path, normalize=False):
    data = path.read_bytes()
    return sha256(data.replace(b"\r\n", b"\n") if normalize else data).hexdigest()


def verify_bindings(repo, bindings):
    observed = {}
    for ref in bindings:
        path = ref["path"]
        identity = digest(repo / path, normalize=ref["hash_mode"] == "UTF8_LF")
        if identity != ref["sha256"]:
            raise ValueError(f"bound source differs: {path}")
        observed[path] = identity
    return observed


def archived_reference(repo, archive, cost):
    tables = {}
    for name in ("daily", "actions"):
        suffix = f"/{name}.csv.gz"
        artifact, = [item for item in archive["artifacts"] if item["path"].endswith(suffix)]
        path = repo / artifact["path"]
        if digest(path) != artifact["sha256"]:
            raise ValueError(f"saved V5 reference changed: {path}")
        frame = pd.read_csv(path, dtype={"code": str}, low_memory=False)
        tables[name] = frame.loc[frame.cell.eq(IDENTITY) & frame.cost_bps.eq(cost)].reset_index(drop=True)
    return tables


def parity_check(reference, actual):
    daily = pd.DataFrame(actual["daily"])
    actions = pd.DataFrame(actual["actions"])
    ref_daily = reference["daily"].loc[reference["daily"].date.le(PARITY_END)].reset_index(drop=True)
    ref_actions = reference["actions"].loc[reference["actions"].execution_date.le(PARITY_END)].reset_index(drop=True)
    for left, right, labels, values in (
        (daily, ref_daily, ["date", "routing_phase"], ["nav", "cash", "stocks", "G_cap", "holdings",
                                                     "fees", "turnover_notional", "action_count"]),
        (actions, ref_actions, ["execution_date", "decision_date", "code", "direction", "reason"],
         ["price", "notional", "fees"]),
    ):
        if not left[labels].equals(right[labels]):
            raise ValueError("10 bps reference decision or ordered-action parity failed")
        np.testing.assert_allclose(left[values], right[values], rtol=1e-10, atol=1e-6)
    return {"through": PARITY_END, "days": len(daily), "ordered_action_rows": len(actions),
            "max_nav_abs_difference": float((daily.nav - ref_daily.nav).abs().max())}


def run(repo, out):
    if not out.is_relative_to(repo / "DATA/local"):
        raise ValueError("research replay output must stay under DATA/local")
    definition = read(repo / DEFINITION)
    if definition["uses_2026_outcomes"] or definition["protocol"]["qualification"] != "PIT_PROXY_RESEARCH_ONLY":
        raise ValueError("expected retained Job 4 research-only protocol")
    case, = [item for item in definition["protocol"]["cases"]
             if item["cell"]["identity"] == IDENTITY and item["cost_bps"] == 10]
    reference = read(repo / REFERENCE)
    bindings = read(repo / BINDING_PATH)
    book_refs = [dict(item, hash_mode="RAW_BYTES") for item in bindings["book_partitions"]]
    hashes = verify_bindings(repo, definition["input_references"] + bindings["source_bindings"] + book_refs)
    hashes.update({str(path.as_posix()): digest(repo / path, normalize=True)
                   for path in (DEFINITION, REFERENCE)})
    records, events, books, frames = verified_sources(repo)
    records = causal_exit_records(records)
    old = FeasibleBandChain(case["cell"], records, events, books, cost_bps=10., excluded_codes=case.get("excluded_codes", ()))
    new = FeasibleBandChain(case["cell"], records, events, books, cost_bps=35., excluded_codes=case.get("excluded_codes", ()))
    print("Verified retained engine and source identities; replaying 10 bps prefix and 35 bps path", flush=True)
    prior = failure = None
    holdings = []
    for count, frame in enumerate(frames(), start=1):
        date = frame.date.iloc[0].date().isoformat()
        if prior is None:
            old.start(frame)
            new.start(frame)
        else:
            if date <= PARITY_END:
                old.step(prior, frame)
            try:
                new.step(prior, frame)
            except (ValueError, AssertionError) as exc:
                failure = {"execution_date": date, "decision_date": prior.date.iloc[0].date().isoformat(),
                           "reason": str(exc), "exception": type(exc).__name__}
                print(json.dumps(failure), flush=True)
                break
        positions = {}
        for lot in new.wallet["lots"]:
            code = lot["accepted"]["code"]
            positions[code] = positions.get(code, 0.) + lot["quantity"]
        holdings.append({"date": date, "positions": positions})
        prior = frame
        if count % 150 == 0:
            print(f"35 bps: {count} sessions through {date}", flush=True)
    archive = archived_reference(repo, reference, 10)
    parity = parity_check(archive, old.output())
    result = new.output()
    result.update(positions_by_date=holdings, failure=failure, parity_10=parity, source_sha256=hashes)
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True, allow_nan=False) + "\n"
    (out / "legacy-replay.json").write_text(text, encoding="utf-8", newline="\n")
    print(f"Saved replay through {result['daily'][-1]['date']}; 10 bps parity {parity}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    repo = args.repo.resolve()
    run(repo, (repo / args.out).resolve())


if __name__ == "__main__":
    main()
