"""Count archived, decision-time entry ranks in the fixed diagnostic interval."""
from collections import Counter
from pathlib import Path
import gzip
import json
import pandas as pd

from CODE.job5.balanced_strategy_frontier import ARCHIVE, TASK, read
from CODE.job5.replay_v5_preopen_35bps import write
from CODE.research.job4_opportunity_book import load_book

source = ARCHIVE/"consolidated-ledger.json.gz"
data = json.loads(gzip.decompress(source.read_bytes()))
caps = {r["date"]:r["g_cap"] for r in data["ledger"]["t2"]}
rows = [(r["decision_date"],r["code"]) for r in data["actions"]["t2"]
        if r["reason"]=="NEW_ENTRY" and 0<caps[r["execution_date"]]<1 and r["decision_date"]<"2021"]
entries = pd.DataFrame(rows,columns=["date","code"])
entries["date"] = pd.to_datetime(entries["date"])
fields = ["date","code","ret20_percentile","i_revenue_confirmed"]
report = {}
for year in range(2017,2021):
    book = load_book(Path.cwd(),year)[fields]
    group = entries[entries.date.dt.year==year].merge(book,on=["date","code"],how="left",validate="many_to_one")
    rank = group.ret20_percentile
    report[str(year)] = dict(observed=len(group), missing=int(rank.isna().sum()),
        below_80=int(rank.lt(.80).sum()), below_95=int(rank.lt(.95).sum()),
        min=float(rank.min()), median=float(rank.median()),
        revenue_confirmation=Counter(map(str,group.i_revenue_confirmed)))
assert sum(r["observed"] for r in report.values())==598
write(TASK/"EVIDENCE/entry-support.json",dict(archive=source.as_posix(),years=report,
    decision_clock="Previous decision date, no return or next-open inputs used to choose cutoff"))
