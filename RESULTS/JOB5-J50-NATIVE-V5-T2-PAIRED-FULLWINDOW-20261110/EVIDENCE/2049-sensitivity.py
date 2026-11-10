"""Isolate the two dated 2049 cash-posting alternatives; neither is admitted."""
from copy import deepcopy
from decimal import Decimal as D, localcontext
from pathlib import Path
from sys import argv
from unittest.mock import patch
import json

from CODE.job5 import native_v5_t2_paired_fullwindow as paired
from CODE.job5.native_v5_t2_continuation import read_checkpoint
from CODE.research import job4_rotation_replay as engine

root = paired.LOCAL
cut = "2017-09-20"
folder = root / "final"
checkpoint = folder / "paired-checkpoint.pkl.gz"
identity = json.loads((folder / "checkpoint-receipt.json").read_bytes())["checkpoint_sha256"]
snapshot = read_checkpoint(checkpoint, identity)
native_sources = engine.verified_sources
key = "2017-08-16/2049"
payment_dates = ("2017-08-31", "2017-09-20")

def bounded_sources(repo):
    records, admissions, books, frames = native_sources(repo)
    def bounded():
        for frame in frames():
            if frame.date.iloc[0].date().isoformat() > cut:
                break
            yield frame
    return records, admissions, books, bounded

reuse = argv[1:] == ["--read-existing"]
outputs = []
for pay in payment_dates:
    state = deepcopy(snapshot)
    for book in state["rights"].values():
        book["open"][key].update(fraction_boundary=None, fraction_pay=pay)
    out = root / ("diagnostic-cash-" + pay)
    out.mkdir(exist_ok=True)
    if not reuse:
        with localcontext() as context, patch.object(engine, "verified_sources", bounded_sources):
            context.prec = 60
            paired.run(Path.cwd(), out, resume=state)
    outputs.append(json.loads((out / "paired-ledger.json").read_bytes()))

result = {}
for arm in ("legacy", "t2"):
    early, late = (out["ledger"][arm] for out in outputs)
    assert early[-1]["date"] == late[-1]["date"] == cut
    a, b = ({r["date"]:r for r in rows} for rows in (early, late))
    dates = [d for d in a if d > snapshot["through"]]
    assert early[:len(snapshot["ledger"][arm])] == late[:len(snapshot["ledger"][arm])]
    economic = next((dict(date=d, early=a[d]["economic_cash"], late=b[d]["economic_cash"])
                     for d in dates if a[d]["economic_cash"] != b[d]["economic_cash"]), None)
    power = next((dict(date=d, early=a[d]["funding"]["confirmed_power"], late=b[d]["funding"]["confirmed_power"])
                  for d in dates if arm == "t2" and a[d]["funding"]["confirmed_power"] != b[d]["funding"]["confirmed_power"]), None)
    def trades(out, day):
        return [{k:r[k] for k in ("code", "notional", "fees", "delta_quantity", "quantity") if k in r}
                for r in out["actions"][arm] if r["execution_date"] == day]
    trade = next((dict(date=d, early=trades(outputs[0],d), late=trades(outputs[1],d))
                  for d in dates if trades(outputs[0],d) != trades(outputs[1],d)), None)
    result[arm] = dict(first_cash_difference=economic, first_power_difference=power,
                       first_trade_difference=trade, ending_nav=[early[-1]["nav"], late[-1]["nav"]])

record = dict(status="DIAGNOSTIC_ONLY_NOT_ADMITTED", pay_at_close=list(payment_dates), through=cut,
              starting_checkpoint_sha256=identity, effects=result)
(root / "2049-cash-sensitivity.json").write_bytes((json.dumps(record, indent=2)+"\n").encode())
print(json.dumps(record), flush=True)
