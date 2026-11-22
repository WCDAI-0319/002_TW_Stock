"""Frozen binary G overlay on the existing 002 native account."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
LOCAL = ROOT / "DATA/local/job5-g-two-level-crisis"
PREVIOUS = ROOT / "RESULTS/JOB5-G-WARNING-REENTRY-20261122/EVIDENCE"
sys.path[:0] = [str(PREVIOUS), str(ROOT)]

from replay_warning import Overlay, calendars, original_inputs, parent, read, write
from warning_signal import END, SPLIT, cap_of, load_archived
from CODE.research.job4_rotation_replay import G_PATH

INPUT = "60e90fd652d655f35f9c5a03136235df0c1bf715"
NAME = "two_level_crisis"
FIXED_G = "c4cb9616df463bb9dc7e019e6d6ca66259571dfa"
RULE = dict(defensive_cap=.5, recovery_closes=3, crisis_states=["ORANGE","RED"],
            retain_native_red=True, side_fee_bps=35, execution="next_native_open")


class Crisis:
    def __init__(self):
        self.latched = False
        self.previous = None
        self.calm = 0

    def step(self, state, cap):
        was_active = self.latched
        if cap is None:
            self.calm=0
        elif state in RULE["crisis_states"]:
            self.latched, self.calm = True, 0
        elif self.latched:
            stable = cap > RULE["defensive_cap"] and self.previous is not None and cap >= self.previous
            self.calm = self.calm + 1 if stable else 0
            if self.calm >= RULE["recovery_closes"]:
                self.latched = False
        target = None if cap is None else min(cap,RULE["defensive_cap"]) if self.latched else cap
        step = "ARM" if self.latched and not was_active else "RELEASE" if was_active and not self.latched else "HOLD"
        self.previous = cap
        factor = target / cap if cap else 1.0
        return dict(native_cap=cap, binary_active=self.latched, binary_target=target,
                    candidate_factor=factor, calm_closes=self.calm, transition=step,
                    phase="UNKNOWN_G" if cap is None else "CRISIS" if self.latched else "NORMAL")


def schedule(rows):
    state = Crisis()
    for row in rows:
        yield dict(decision=row["decision_date"], g_state=row["g_state"],
                   **state.step(row["g_state"],cap_of(row)))


def source_sha(path):
    return sha256(path.read_text(encoding="utf-8").encode()).hexdigest()


def freeze():
    LOCAL.mkdir(parents=True, exist_ok=True)
    raw=(ROOT/G_PATH).read_bytes().replace(b"\r\n",b"\n")
    if sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()!=FIXED_G:
        raise ValueError("archived G blob changed")
    dev=list(schedule(load_archived(ROOT,SPLIT)))
    _, pins=original_inputs()
    assert len(dev)==1224
    write(OUT/"frozen.json",dict(input_blob=INPUT,source_sha256=source_sha(Path(__file__)),
          source_g_git_blob=FIXED_G,controls=pins,rule=RULE,design_cutoff=SPLIT,
          design_decisions=len(dev),design_transitions=Counter(r["transition"] for r in dev),
          incumbent="archived risk_cap_only; extras on any previous-close cap decline",
          no_additional="archived fixed_on_check; original V5 G retained",
          candidate="Only original ORANGE or RED latches the 50% absolute extra overlay. Exit in one step after three known non-crisis nondecreasing closes above 50%. Native hard limits and I/M remain.",
          unknown="Keep latch, break recovery streak, preserve original zero-cap fallback."))
    write(LOCAL/"frozen-rules.json",dict(parameters=parent.RULE,source_sha256=parent.digest()))
    print("FROZEN",source_sha(OUT/"frozen.json"),flush=True)


def run():
    lock=read(OUT/"frozen.json")
    if lock["rule"]!=RULE or lock["source_sha256"]!=source_sha(Path(__file__)):
        raise ValueError("frozen binary rule or implementing source changed")
    dates,_=calendars(ROOT)
    all_signals={r["decision"]:r for r in schedule(load_archived(ROOT,END))}
    trading={today:all_signals[previous] for previous,today in zip(dates[:-1],dates[1:],strict=True)}

    def overlay(label,offsets,ca_dates,risk,fixed):
        # Reuse the audited cap overlay, including native exits, capacity and funding.
        from replay_warning import CANDIDATE
        return Overlay(CANDIDATE,offsets,ca_dates,risk,fixed,trading,None)

    with patch.object(parent,"LOCAL",LOCAL), patch.object(parent,"Policy",overlay):
        parent.replay(ROOT,LOCAL,[NAME])


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("step",choices=("freeze","replay"))
    if cli.parse_args().step=="freeze":
        freeze()
    else:
        run()
