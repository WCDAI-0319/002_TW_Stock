"""Focused fail-closed and prior-close clock checks for the frozen overlay."""
import json
from pathlib import Path
import sys
import unittest

from warning_signal import POOLS, ROOT, signals

sys.path.insert(0, str(ROOT))


def row(n, risk=(10, 10), velocity=(80, 80), cover=(0.8, 0.8), cap=1, state="GREEN"):
    record = {"decision_date": f"2017-01-{n+1:02d}", "current_cap": cap, "g_state": state}
    for p in POOLS:
        prefix = p.lower()
        r, v, c = (risk[int(p[-1])-1], velocity[int(p[-1])-1], cover[int(p[-1])-1]) if p in ("P1", "P2") else (None,None,None)
        record.update({f"{prefix}_risk":r,f"{prefix}_velocity_percentile":v,
                       f"{prefix}_valid_weight_coverage":c})
    return record


class StagedClock(unittest.TestCase):
    def test_pre_warning_confirmation_and_recovery(self):
        source = [row(0), row(1, (15,17)), row(2,(18,20),cap=.8,state="YELLOW")]
        source.extend(row(n, (18,20), cap=1, state="GREEN") for n in range(3,8))
        assert [r["candidate_factor"] for r in signals(source)] == [1.0,.9,.8,.8,.9,.95,1.0,1.0]
        assert [r["candidate_cap"] for r in signals(source)][2] == .8 * .8

    def test_gap_never_refills_and_red_is_zero(self):
        source = [row(0),row(1,(15,17)),row(2,cap=None,state="NA"),
                  row(3,cap=0,state="RED"),row(4,cap=1),row(5,cap=1),row(6,cap=1)]
        rows = list(signals(source))
        assert rows[2]["candidate_cap"] is None
        assert rows[2]["additional_factor"] == .9 and not rows[2]["quiet"]
        assert rows[3]["candidate_cap"] == 0 and not rows[3]["quiet"]
        assert [r["candidate_factor"] for r in rows[4:]] == [.8,.9,.95]

    def test_low_coverage_does_not_arm_overlay(self):
        source = [row(0),row(1,(15,17),cover=(.4,.8)),row(2,cap=.8,state="YELLOW",cover=(.4,.8)),
                  row(3,cover=(.4,.8))]
        rows = list(signals(source))
        assert not any(r["warning"] is True for r in rows)
        assert rows[2]["candidate_factor"] == .8
        assert rows[3]["candidate_factor"] == 1.0

    def test_prefix_invariance(self):
        raw = [row(n, (10+n,10+n)) for n in range(8)]
        full = list(signals(raw))
        for n in range(1,8):
            assert list(signals(raw[:n])) == full[:n]


if __name__ == "__main__":
    unittest.main()
