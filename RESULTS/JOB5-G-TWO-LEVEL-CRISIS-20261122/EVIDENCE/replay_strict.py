"""Supplemental strict binary and red-only native arms under the same Writer."""
from argparse import ArgumentParser
from collections import Counter
from unittest.mock import patch

from replay_crisis import (
    END, INPUT, LOCAL, OUT, ROOT, RULE, SPLIT, Overlay, calendars, load_archived,
    original_inputs, parent, read, schedule, source_sha, write,
)
from CODE.research import job4_rotation_feasible_band as feasible

RED_ONLY = "strict_red_only"
STRICT = "strict_two_level"
ARMS = (RED_ONLY, STRICT)


def strict_caps(rows):
    for noted in schedule(rows):
        native = noted["native_cap"]
        red_or_missing = native is None or native == 0
        equal = 0.0 if red_or_missing else 1.0
        binary = min(equal, RULE["defensive_cap"]) if noted["binary_active"] else equal
        yield dict(**noted, strict_cap=binary, control_cap=equal)


def freeze():
    initial = read(OUT / "frozen.json")
    assert initial["rule"] == RULE and initial["input_blob"] == INPUT
    assert initial["source_sha256"] == source_sha(OUT / "replay_crisis.py")
    first = list(strict_caps(load_archived(ROOT,SPLIT)))
    _,pins=original_inputs()
    write(OUT/"strict-frozen.json",dict(fixed_input=INPUT,development_through=SPLIT,
        original_frozen_sha256=source_sha(OUT/"frozen.json"),strict_source_sha256=source_sha(OUT/"replay_strict.py"),
        archived_controls=pins,design_decisions=len(first),
        dev_strict_cap_counts=Counter(str(r["strict_cap"]) for r in first),
        dev_red_only_cap_counts=Counter(str(r["control_cap"]) for r in first),
        basis="Same already frozen crisis onset and release. The strict sleeve substitutes the research exposure cap in a verified copy of the native decision frame before allocation. Official Red and missing remain 0. No overlay changes the model's input market rows, frozen I/M scores or rankings, rights, trading prices or native guard.",
        strict_positive_caps_for_normal_crisis=[1.0,RULE["defensive_cap"]],
        control_positive_cap=1.0))
    print("STRICT LOCK",source_sha(OUT/"strict-frozen.json"),flush=True)


def run():
    lock=read(OUT/"strict-frozen.json")
    assert lock["strict_source_sha256"]==source_sha(OUT/"replay_strict.py")
    assert lock["original_frozen_sha256"]==source_sha(OUT/"frozen.json")
    dates,_=calendars(ROOT)
    prior = {r["decision"]:r for r in strict_caps(load_archived(ROOT,END))}
    frames={}
    for name,field in ((RED_ONLY,"control_cap"),(STRICT,"strict_cap")):
        frames[name]={}
        for day in dates:
            source=prior[day]
            status={**source,"archived_native_cap":source["native_cap"],
                    "native_cap":source[field],"candidate_factor":1.0}
            frames[name][day]=status

    class StrictBanded(feasible.FeasibleBandChain):
        def step(self, decision_frame, execution_frame):
            day=decision_frame.date.iloc[0].date().isoformat()
            row=frames[self.policy.variant][day]
            source=float(decision_frame.G_deployable_cap.iloc[0])
            assert abs(source-(row["archived_native_cap"] or 0.0))<1e-9
            # Only the exposure budget changes. All frozen source/feature fields,
            # including raw lamp classification and I/M inputs, remain intact.
            work=decision_frame.assign(G_deployable_cap=row["native_cap"])
            return super().step(work,execution_frame)

    def build(label,offsets,ca_dates,risk,fixed):
        mapping={day:frames[label][previous] for previous,day in zip(dates[:-1],dates[1:],strict=True)}
        # Existing overlay auditing work runs at factor 1 throughout. The strict
        # budget already reached native target construction and cash execution.
        policy=Overlay(label,offsets,ca_dates,risk,fixed,mapping,1.0)
        return policy

    with patch.object(feasible,"FeasibleBandChain",StrictBanded), \
         patch.object(parent,"LOCAL",LOCAL),patch.object(parent,"Policy",build):
        parent.replay(ROOT,LOCAL,list(ARMS))


if __name__=="__main__":
    args=ArgumentParser(description=__doc__)
    args.add_argument("step",choices=("freeze","replay"))
    freeze() if args.parse_args().step=="freeze" else run()
