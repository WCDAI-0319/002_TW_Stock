import csv
from decimal import Decimal as D, localcontext
import gzip
import json
from pathlib import Path
import sys

task = Path(sys.argv[1])
add_path = Path(sys.argv[2])
archive = Path("RESULTS/JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121/EVIDENCE/risk_cap_only-ledger.json.gz")
with gzip.open(archive, "rt", encoding="utf-8") as f:
    native = json.load(f, parse_float=D)
with add_path.open(encoding="utf-8-sig", newline="") as f:
    add = {r["date"]: D(r["nav"]) for r in csv.DictReader(f)}
with gzip.open(task / "daily-bridge.csv.gz", "rt", encoding="utf-8", newline="") as f:
    checked = list(csv.DictReader(f))
source = {r["date"]: D(r["nav"]) for r in native["ledger"]}
active_by_day = {r["date"]: r["limit"]["risk_active"] for r in native["policy_records"]}
f = D("0.0035")
quarter = D("0.25")
start = D(1000000)
observed_error = D(0)
fee_error = D(0)
switches = {}
with localcontext() as ctx:
    ctx.prec = 48
    for arm in ("add", "defense", "cash"):
        add_units, other_units = D(1), D(0)
        previous = False
        counts = [0, 0]
        for row in checked:
            day = row["date"]
            add_mark = add[day]
            other_mark = source[day] if arm == "defense" else start
            active = active_by_day.get(day, False) and arm != "add"
            a = add_mark * add_units
            b = other_mark * other_units
            before_a, before_b = a, b
            other_fee = f if arm == "defense" else D(0)
            if active and not previous:
                # Solve directly for post-fee total from target ADD and defense fractions.
                target_total = a * (1-f) / (1 - (1-quarter)*f + quarter*other_fee)
                a, b = (1-quarter)*target_total, quarter*target_total
                counts[0] += 1
            elif previous and not active:
                a, b = a + b * (1-other_fee) / (1+f), D(0)
                counts[1] += 1
            add_units, other_units = a/add_mark, b/other_mark
            previous = active
            observed_error = max(observed_error, abs((a+b) - D(row[f"{arm}_nav"])))
            fee_error = max(fee_error, abs(abs(a-before_a)*f - D(row[f"{arm}_add_cost"])),
                            abs(abs(b-before_b)*other_fee - D(row[f"{arm}_other_cost"])))
        switches[arm] = counts
    assert observed_error < D("0.00002") and fee_error < D("0.000001")
assert switches == {"add": [0, 0], "defense": [251, 251], "cash": [251, 251]}
assert len(checked) == 2194 and list(add) == list(source) == [r["date"] for r in checked]
print(json.dumps({"decimal_nav_checks": len(checked)*3, "max_abs_nav_diff_ntd": float(observed_error),
                  "max_abs_fee_diff_ntd": float(fee_error), "switches": switches}))
